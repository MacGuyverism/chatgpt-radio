alter table public.briefsona_production_policy
    add column production_enabled boolean not null default true,
    add column maintenance_message text check (length(maintenance_message) <= 500),
    add column global_concurrency integer not null default 4 check (global_concurrency > 0),
    add column owner_concurrency integer not null default 1 check (owner_concurrency > 0);

create function public.briefsona_production_status()
returns jsonb language sql stable security definer set search_path = '' as $$
    select jsonb_build_object('production_enabled', production_enabled, 'maintenance_message', maintenance_message)
    from public.briefsona_production_policy where singleton
$$;
revoke all on function public.briefsona_production_status() from public, anon;
grant execute on function public.briefsona_production_status() to authenticated;

create function public.cancel_briefsona_edition(job uuid)
returns boolean language sql security definer set search_path = '' as $$
    with cancelled as (
        update public.briefsona_jobs
        set state = 'cancelled', lease_token = null, lease_until = null
        where id = job and owner_id = auth.uid() and state in ('queued','running','awaiting_release')
        returning id
    ) select exists(select from cancelled)
$$;
revoke all on function public.cancel_briefsona_edition(uuid) from public, anon;
grant execute on function public.cancel_briefsona_edition(uuid) to authenticated;

create or replace function public.queue_station_edition(station uuid, revision bigint, request_id uuid,
    reporters jsonb, default_reporter text) returns uuid
language plpgsql security definer set search_path = '' as $$
declare job uuid;
begin
    if jsonb_typeof(reporters) is distinct from 'object' or default_reporter is null
        or not reporters ? default_reporter or octet_length(reporters::text) > 524288
        then raise exception 'Invalid reporter library'; end if;
    if not (select production_enabled from public.briefsona_production_policy where singleton)
        then raise exception 'Station production is temporarily disabled'; end if;
    job := public.request_briefsona_production(station, revision, request_id);
    update public.briefsona_jobs j
    set reporter_settings = jsonb_build_object('reporters',reporters,'default_reporter',default_reporter),
        snapshot = s.profile || jsonb_build_object('reporters',reporters,'default_reporter',default_reporter)
    from public.briefsona_station_backups s
    where j.id = job and j.state = 'queued' and j.request_key = request_id::text
      and j.snapshot is null and j.owner_id = auth.uid()
      and (s.owner_id,s.id) = (j.owner_id,j.station_id);
    return job;
end $$;

create or replace function public.claim_station_edition()
returns setof public.briefsona_jobs language plpgsql security invoker set search_path = '' as $$
declare policy public.briefsona_production_policy%rowtype;
begin
    -- Serialize capacity decisions across independent workers.
    select * into strict policy from public.briefsona_production_policy where singleton for update;
    if not policy.production_enabled then return; end if;
    if (select count(*) from public.briefsona_jobs
        where state = 'running' and lease_until > clock_timestamp()) >= policy.global_concurrency
        then return; end if;
    return query
    with candidate as (
        select j.id, s.profile from public.briefsona_jobs j join public.briefsona_station_backups s
          on (s.owner_id,s.id) = (j.owner_id,j.station_id)
        where j.kind = 'manual' and j.reporter_settings is not null
          and (j.state = 'queued' or (j.state = 'running' and j.lease_until <= clock_timestamp()))
          and not coalesce((s.profile->>'suspended')::boolean,false)
          and (select count(*) from public.briefsona_jobs active where active.owner_id = j.owner_id
            and active.state = 'running' and active.lease_until > clock_timestamp()) < policy.owner_concurrency
        order by j.created_at,j.id limit 1 for update of j skip locked
    )
    update public.briefsona_jobs j set state = 'running',
        snapshot = coalesce(j.snapshot,c.profile || j.reporter_settings),
        lease_token = gen_random_uuid(), lease_until = clock_timestamp() + interval '2 minutes'
    from candidate c where j.id = c.id returning j.*;
end $$;

create or replace function public.heartbeat_briefsona_job(job uuid, token uuid)
returns boolean language sql security invoker set search_path = '' as $$
    with renewed as (
        update public.briefsona_jobs j set lease_until = clock_timestamp() + interval '2 minutes'
        from public.briefsona_station_backups s, public.briefsona_production_policy p
        where j.id = job and j.lease_token = token and j.state = 'running'
          and j.lease_until > clock_timestamp() and p.singleton and p.production_enabled
          and (s.owner_id,s.id) = (j.owner_id,j.station_id)
          and not coalesce((s.profile->>'suspended')::boolean,false)
        returning j.id
    ) select exists(select from renewed)
$$;

-- Only the service role can invoke this function. It locks the station without granting workers station edits.
create or replace function public.publish_briefsona_job(job uuid, token uuid)
returns boolean language plpgsql security definer set search_path = '' as $$
declare
    candidate public.briefsona_jobs%rowtype;
    station public.briefsona_station_backups%rowtype;
    enabled boolean;
    prefix text;
begin
    select production_enabled into enabled from public.briefsona_production_policy where singleton for share;
    if enabled is distinct from true then return false; end if;
    -- Lock the station before its job, matching queue requests and station edits.
    select s.* into station from public.briefsona_station_backups s join public.briefsona_jobs j
      on (s.owner_id,s.id) = (j.owner_id,j.station_id)
      where j.id = job for share of s;
    if not found or coalesce((station.profile->>'suspended')::boolean,false) then return false; end if;
    select * into candidate from public.briefsona_jobs where id = job for update;
    if not found or candidate.state <> 'running' or candidate.lease_token is distinct from token
        or token is null or candidate.lease_until <= clock_timestamp() then return false; end if;
    if candidate.release_at > clock_timestamp() then return false; end if;
    if exists (select from public.briefsona_jobs where owner_id = candidate.owner_id
        and station_id = candidate.station_id and published_at > clock_timestamp() - interval '6 hours')
        then return false; end if;
    prefix := concat_ws('/',candidate.owner_id,candidate.station_id,job,token);
    if (select count(distinct name) from storage.objects where bucket_id = 'briefsona-editions'
        and name in (prefix || '/edition.mp3',prefix || '/chapters.json')) <> 2
        then raise exception 'Edition upload incomplete'; end if;
    update public.briefsona_jobs set state = 'published',published_at = clock_timestamp(),
        asset_prefix = prefix,lease_until = null,lease_token = null where id = job;
    return true;
end $$;
