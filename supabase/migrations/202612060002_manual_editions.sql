-- Resolve the latest saved station on first claim. Retain the first snapshot on lease recovery.
alter table public.briefsona_jobs add column reporter_settings jsonb;
create function public.queue_station_edition(station uuid, revision bigint, request_id uuid,
    reporters jsonb, default_reporter text) returns uuid
language plpgsql security definer set search_path='' as $$
declare job uuid;
begin
    if jsonb_typeof(reporters) is distinct from 'object' or not reporters ? default_reporter
       or octet_length(reporters::text)>524288 then raise exception 'Invalid reporter library'; end if;
    job := public.request_briefsona_production(station, revision, request_id);
    update public.briefsona_jobs j set reporter_settings=jsonb_build_object('reporters',reporters,'default_reporter',default_reporter)
      from public.briefsona_station_backups s where j.id=job and j.state='queued' and j.request_key=request_id::text
      and j.owner_id=auth.uid() and (s.owner_id,s.id)=(j.owner_id,j.station_id);
    return job;
end $$;
revoke all on function public.queue_station_edition(uuid,bigint,uuid,jsonb,text) from public,anon;
grant execute on function public.queue_station_edition(uuid,bigint,uuid,jsonb,text) to authenticated;

-- Only reviewed factual notes cleared for AI processing enter this worker input.
-- Expiry and withdrawal take effect on subsequent reads. No raw articles here.
create table public.briefsona_reviewed_facts (
    id uuid primary key default gen_random_uuid(),
    endpoint_id text not null,
    owner_id uuid references auth.users(id) on delete cascade,
    title text not null, category text not null, url text not null,
    fact_note text not null, expires_at timestamptz not null,
    approved_for_production boolean not null default false
);
alter table public.briefsona_reviewed_facts enable row level security;
revoke all on public.briefsona_reviewed_facts from public,anon,authenticated;
grant all on public.briefsona_reviewed_facts to service_role;
create index on public.briefsona_reviewed_facts(endpoint_id,expires_at) where approved_for_production;
create function public.fail_station_edition(job uuid, token uuid) returns void
language sql security invoker set search_path='' as $$
update public.briefsona_jobs set state='failed',lease_token=null,lease_until=null
where id=job and lease_token=token and state='running' and lease_until>clock_timestamp()
$$;
revoke all on function public.fail_station_edition(uuid,uuid) from public,anon,authenticated;
grant execute on function public.fail_station_edition(uuid,uuid) to service_role;

create function public.claim_station_edition() returns setof public.briefsona_jobs
language sql security invoker set search_path='' as $$
with candidate as (
    select j.id, s.profile from public.briefsona_jobs j join public.briefsona_station_backups s
        on (s.owner_id,s.id)=(j.owner_id,j.station_id)
    where j.kind='manual' and j.reporter_settings is not null and
        (j.state='queued' or (j.state='running' and j.lease_until<=now()))
        and not coalesce((s.profile->>'suspended')::boolean,false)
    order by j.created_at,j.id limit 1 for update of j skip locked
)
update public.briefsona_jobs j set state='running',snapshot=coalesce(j.snapshot,c.profile || j.reporter_settings),
    lease_token=gen_random_uuid(),lease_until=now()+interval '2 minutes'
from candidate c where j.id=c.id returning j.*
$$;
revoke all on function public.claim_station_edition() from public,anon,authenticated;
grant execute on function public.claim_station_edition() to service_role;

create function public.available_station_sources() returns jsonb
language sql stable security definer set search_path='' as $$
select coalesce(jsonb_agg(endpoint_id order by endpoint_id),'[]'::jsonb) from (
    select distinct endpoint_id from public.briefsona_reviewed_facts
    where approved_for_production and expires_at>now() and (owner_id is null or owner_id=auth.uid())
) eligible
$$;
revoke all on function public.available_station_sources() from public,anon;
grant execute on function public.available_station_sources() to authenticated;
