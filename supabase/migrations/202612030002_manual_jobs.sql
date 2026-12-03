alter table public.briefsona_jobs
    add column lease_token uuid,
    add column lease_until timestamptz,
    add column published_at timestamptz;

create function public.request_briefsona_production(station uuid, revision bigint, request_id uuid)
returns uuid language plpgsql security definer set search_path = '' as $$
declare
    owner uuid := auth.uid();
    saved public.briefsona_station_backups%rowtype;
    job uuid;
begin
    select * into strict saved from public.briefsona_station_backups
      where owner_id = owner and id = station for update;
    select id into job from public.briefsona_jobs
      where owner_id = owner and station_id = station and request_key = request_id::text;
    if found then return job; end if;
    if saved.revision is distinct from revision then raise exception 'Station synchronization required'; end if;
    if coalesce((saved.profile->>'suspended')::boolean,false) then raise exception 'Station suspended'; end if;
    select id into job from public.briefsona_jobs where owner_id = owner and station_id = station
      and state in ('queued','running','awaiting_release');
    if found then return job; end if;
    if exists (select from public.briefsona_jobs where owner_id = owner and station_id = station
        and published_at > now() - interval '6 hours') then raise exception 'Release interval active'; end if;
    insert into public.briefsona_jobs(owner_id,station_id,request_key,kind)
      values(owner,station,request_id::text,'manual') returning id into job;
    return job;
end;
$$;
revoke all on function public.request_briefsona_production(uuid,bigint,uuid) from public, anon;
grant execute on function public.request_briefsona_production(uuid,bigint,uuid) to authenticated;

create function public.claim_briefsona_job()
returns setof public.briefsona_jobs language sql security invoker set search_path = '' as $$
    with candidate as (
        select j.id, s.profile from public.briefsona_jobs j
        join public.briefsona_station_backups s on (s.owner_id,s.id)=(j.owner_id,j.station_id)
        where (j.state='queued' or (j.state='running' and j.lease_until <= now()))
          and not coalesce((s.profile->>'suspended')::boolean,false)
        order by j.created_at,j.id limit 1 for update of j skip locked
    )
    update public.briefsona_jobs j set state='running', snapshot=coalesce(j.snapshot,c.profile),
        lease_token=gen_random_uuid(), lease_until=now()+interval '2 minutes'
    from candidate c where j.id=c.id returning j.*;
$$;
revoke all on function public.claim_briefsona_job() from public, anon, authenticated;
grant execute on function public.claim_briefsona_job() to service_role;

create function public.heartbeat_briefsona_job(job uuid, token uuid)
returns boolean language sql security invoker set search_path = '' as $$
    with renewed as (
        update public.briefsona_jobs set lease_until=now()+interval '2 minutes'
        where id=job and lease_token=token and state='running' and lease_until>now() returning id
    ) select exists(select from renewed);
$$;
revoke all on function public.heartbeat_briefsona_job(uuid,uuid) from public, anon, authenticated;
grant execute on function public.heartbeat_briefsona_job(uuid,uuid) to service_role;
