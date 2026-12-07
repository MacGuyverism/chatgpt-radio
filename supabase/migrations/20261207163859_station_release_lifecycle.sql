alter table public.briefsona_jobs
    add column available_at timestamptz not null default now(),
    add column attempts integer not null default 0 check (attempts >= 0);

create or replace function public.claim_station_edition()
returns setof public.briefsona_jobs language plpgsql security invoker set search_path = '' as $$
declare policy public.briefsona_production_policy%rowtype;
begin
    -- Serialize capacity decisions across independent workers.
    select * into strict policy from public.briefsona_production_policy where singleton for update;
    update public.briefsona_jobs
    set state = 'failed', lease_token = null, lease_until = null
    where kind = 'scheduled' and state in ('queued','running','awaiting_release')
      and release_at + interval '1 hour' <= clock_timestamp();
    if not policy.production_enabled then return; end if;
    if (select count(*) from public.briefsona_jobs
        where state = 'running' and lease_until > clock_timestamp()) >= policy.global_concurrency
        then return; end if;
    return query
    with candidate as (
        select j.id, s.profile from public.briefsona_jobs j join public.briefsona_station_backups s
          on (s.owner_id,s.id) = (j.owner_id,j.station_id)
        where j.reporter_settings is not null
          and j.available_at <= clock_timestamp()
          and (j.kind = 'manual' or j.release_at - interval '45 minutes' <= clock_timestamp())
          and (j.kind = 'manual' or s.profile->>'mode' = 'SCHEDULED')
          and (j.state = 'queued' or (j.state = 'running' and j.lease_until <= clock_timestamp()))
          and not coalesce((s.profile->>'suspended')::boolean,false)
          and (select count(*) from public.briefsona_jobs active where active.owner_id = j.owner_id
            and active.state = 'running' and active.lease_until > clock_timestamp()) < policy.owner_concurrency
        order by case
          when j.kind = 'scheduled' and j.release_at <= clock_timestamp() + interval '10 minutes' then 0
          when j.created_at < clock_timestamp() - interval '30 minutes' then 1
          when j.attempts > 0 then policy.retry_priority + 2
          when j.kind = 'scheduled' then policy.scheduled_priority + 2
          else policy.manual_priority + 2
        end, j.created_at,j.id limit 1 for update of j skip locked
    )
    update public.briefsona_jobs j set state = 'running',
        snapshot = coalesce(j.snapshot,c.profile || j.reporter_settings),
        attempts = j.attempts + 1, lease_token = gen_random_uuid(), lease_until = clock_timestamp() + interval '2 minutes'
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
          and (j.kind = 'manual' or (s.profile->>'mode' = 'SCHEDULED'
            and j.release_at + interval '1 hour' > clock_timestamp()))
        returning j.id
    ) select exists(select from renewed)
$$;

create function public.complete_briefsona_job(job uuid, token uuid, stage_early boolean)
returns text language plpgsql security definer set search_path = '' as $$
declare
    candidate public.briefsona_jobs%rowtype;
    station public.briefsona_station_backups%rowtype;
    enabled boolean;
    prefix text;
begin
    select production_enabled into enabled from public.briefsona_production_policy where singleton for share;
    if enabled is distinct from true then return null; end if;
    -- Lock the station before its job, matching queue requests and station edits.
    select s.* into station from public.briefsona_station_backups s join public.briefsona_jobs j
      on (s.owner_id,s.id) = (j.owner_id,j.station_id)
      where j.id = job for share of s;
    if not found or coalesce((station.profile->>'suspended')::boolean,false) then return null; end if;
    select * into candidate from public.briefsona_jobs where id = job for update;
    if not found or candidate.lease_token is distinct from token or token is null
        or candidate.state not in ('running','awaiting_release')
        or (candidate.state = 'running' and candidate.lease_until <= clock_timestamp())
        then return null; end if;
    if candidate.kind = 'scheduled' and (station.profile->>'mode' is distinct from 'SCHEDULED'
        or candidate.release_at is null or candidate.release_at + interval '1 hour' <= clock_timestamp())
        then return null; end if;
    if candidate.release_at > clock_timestamp() and
        (not stage_early or candidate.kind <> 'scheduled' or candidate.state <> 'running')
        then return null; end if;
    if exists (select from public.briefsona_jobs where owner_id = candidate.owner_id
        and station_id = candidate.station_id
        and published_at > greatest(clock_timestamp(), candidate.release_at) - interval '6 hours')
        then return null; end if;
    prefix := concat_ws('/',candidate.owner_id,candidate.station_id,job,token);
    if (select count(distinct name) from storage.objects where bucket_id = 'briefsona-editions'
        and name in (prefix || '/edition.mp3',prefix || '/chapters.json')) <> 2
        then raise exception 'Edition upload incomplete'; end if;
    if candidate.release_at > clock_timestamp() then
        update public.briefsona_jobs set state = 'awaiting_release', asset_prefix = prefix, lease_until = null
        where id = job;
        return 'awaiting_release';
    end if;
    update public.briefsona_jobs set state = 'published',published_at = clock_timestamp(),
        asset_prefix = prefix,lease_until = null,lease_token = null where id = job;
    return 'published';
end $$;

revoke all on function public.complete_briefsona_job(uuid,uuid,boolean) from public, anon, authenticated;
grant execute on function public.complete_briefsona_job(uuid,uuid,boolean) to service_role;

create or replace function public.publish_briefsona_job(job uuid, token uuid)
returns boolean language sql security invoker set search_path = '' as $$
    select coalesce(public.complete_briefsona_job(job, token, false) = 'published', false)
$$;

create function public.due_briefsona_releases()
returns table(id uuid, lease_token uuid) language sql stable security invoker set search_path = '' as $$
    select j.id,j.lease_token from public.briefsona_jobs j
    join public.briefsona_station_backups s on (s.owner_id,s.id) = (j.owner_id,j.station_id)
    where j.state = 'awaiting_release' and j.release_at <= now()
        and j.release_at + interval '1 hour' > now()
        and s.profile->>'mode' = 'SCHEDULED'
        and not coalesce((s.profile->>'suspended')::boolean,false)
    order by j.release_at,j.id limit 25
$$;
revoke all on function public.due_briefsona_releases() from public, anon, authenticated;
grant execute on function public.due_briefsona_releases() to service_role;

create function public.retry_briefsona_job(job uuid, token uuid)
returns boolean language sql security invoker set search_path = '' as $$
    with retried as (
        update public.briefsona_jobs
        set state = 'queued', available_at = clock_timestamp() + interval '5 minutes',
            lease_token = null, lease_until = null
        where id = job and lease_token = token and state = 'running' and kind = 'scheduled'
          and lease_until > clock_timestamp()
          and clock_timestamp() + interval '5 minutes' < release_at + interval '1 hour'
        returning id
    ) select exists(select from retried)
$$;
revoke all on function public.retry_briefsona_job(uuid,uuid) from public, anon, authenticated;
grant execute on function public.retry_briefsona_job(uuid,uuid) to service_role;

create table public.briefsona_station_schedules (
    owner_id uuid not null,
    station_id uuid not null,
    schedule_version uuid not null default gen_random_uuid(),
    frequency text not null check (frequency in ('daily','twice_daily','alternate','weekly','monthly')),
    local_time time not null check (local_time < time '24:00'),
    zone text not null,
    anchor date not null check (isfinite(anchor)),
    weekdays integer[] not null default '{}',
    month_day integer check (month_day between 1 and 31),
    reporter_settings jsonb not null,
    effective_at timestamptz not null default clock_timestamp(),
    primary key (owner_id, station_id),
    foreign key (owner_id, station_id) references public.briefsona_station_backups(owner_id,id) on delete cascade
);
alter table public.briefsona_station_schedules enable row level security;
revoke all on public.briefsona_station_schedules from public, anon, authenticated;
grant select (station_id, frequency, local_time, zone, anchor, weekdays, month_day)
    on public.briefsona_station_schedules to authenticated;
grant select on public.briefsona_station_schedules to service_role;
create policy "Owners read station schedules"
on public.briefsona_station_schedules for select to authenticated using (owner_id = (select auth.uid()));

create function public.save_briefsona_schedule(station uuid, schedule_frequency text,
    schedule_time time, schedule_zone text, schedule_anchor date, schedule_weekdays integer[],
    schedule_month_day integer, reporters jsonb, default_reporter text)
returns void language plpgsql security definer set search_path = '' as $$
declare saved_owner uuid := auth.uid();
begin
    perform from public.briefsona_station_backups
    where owner_id = saved_owner and id = station for update;
    if not found then raise exception 'Station synchronization required'; end if;
    if not exists (select from pg_catalog.pg_timezone_names where name = schedule_zone)
        or schedule_weekdays is null or array_position(schedule_weekdays, null) is not null
        or not schedule_weekdays <@ array[0,1,2,3,4,5,6]
        or (schedule_frequency = 'daily' and cardinality(schedule_weekdays) not between 1 and 7)
        or (schedule_frequency = 'weekly' and cardinality(schedule_weekdays) <> 1)
        or (schedule_frequency = 'monthly' and schedule_month_day is null)
        or jsonb_typeof(reporters) is distinct from 'object' or default_reporter is null
        or not reporters ? default_reporter or octet_length(reporters::text) > 524288
        then raise exception 'Invalid station schedule'; end if;
    insert into public.briefsona_station_schedules as prior
        (owner_id, station_id, frequency, local_time, zone, anchor, weekdays, month_day, reporter_settings)
    values (saved_owner, station, schedule_frequency, schedule_time, schedule_zone, schedule_anchor,
        schedule_weekdays, schedule_month_day, jsonb_build_object('reporters',reporters,'default_reporter',default_reporter))
    on conflict (owner_id, station_id) do update set
        schedule_version = gen_random_uuid(),
        frequency = excluded.frequency, local_time = excluded.local_time, zone = excluded.zone,
        anchor = excluded.anchor, weekdays = excluded.weekdays, month_day = excluded.month_day,
        reporter_settings = excluded.reporter_settings,
        effective_at = case when
          (prior.frequency,prior.local_time,prior.zone,prior.anchor,prior.weekdays,prior.month_day)
          is distinct from
          (excluded.frequency,excluded.local_time,excluded.zone,excluded.anchor,excluded.weekdays,excluded.month_day)
          then clock_timestamp() else prior.effective_at end;
end $$;
revoke all on function public.save_briefsona_schedule(uuid,text,time,text,date,integer[],integer,jsonb,text)
    from public, anon;
grant execute on function public.save_briefsona_schedule(uuid,text,time,text,date,integer[],integer,jsonb,text)
    to authenticated;

create function public.active_briefsona_schedules(after_owner uuid default null, after_station uuid default null)
returns table(owner_id uuid, station_id uuid, schedule_version uuid, frequency text, local_time time,
    zone text, anchor date, weekdays integer[], month_day integer, effective_at timestamptz)
language sql stable security invoker set search_path = '' as $$
    select r.owner_id,r.station_id,r.schedule_version,r.frequency,r.local_time,r.zone,r.anchor,
        r.weekdays,r.month_day,r.effective_at
    from public.briefsona_station_schedules r join public.briefsona_station_backups s
        on (s.owner_id,s.id) = (r.owner_id,r.station_id)
    where s.profile->>'mode' = 'SCHEDULED' and not coalesce((s.profile->>'suspended')::boolean,false)
      and exists (select from public.briefsona_production_policy where singleton and production_enabled)
      and (after_owner is null or (r.owner_id,r.station_id) > (after_owner,after_station))
    order by r.owner_id,r.station_id limit 200
$$;
revoke all on function public.active_briefsona_schedules(uuid,uuid) from public, anon, authenticated;
grant execute on function public.active_briefsona_schedules(uuid,uuid) to service_role;

create function public.enqueue_briefsona_occurrence(schedule_owner uuid, station uuid,
    expected_schedule uuid, release_instant timestamptz)
returns uuid language plpgsql security definer set search_path = '' as $$
declare
    saved public.briefsona_station_backups%rowtype;
    settings public.briefsona_station_schedules%rowtype;
    result uuid;
begin
    if release_instant is null or release_instant > clock_timestamp() + interval '45 minutes'
        or release_instant + interval '1 hour' <= clock_timestamp()
        or not exists (select from public.briefsona_production_policy where singleton and production_enabled)
        then return null; end if;
    select * into saved from public.briefsona_station_backups
    where owner_id = schedule_owner and id = station for update;
    if not found or saved.profile->>'mode' is distinct from 'SCHEDULED'
        or coalesce((saved.profile->>'suspended')::boolean,false) then return null; end if;
    select * into settings from public.briefsona_station_schedules
    where owner_id = schedule_owner and station_id = station and schedule_version = expected_schedule;
    if not found or release_instant < settings.effective_at then return null; end if;
    if exists(select from public.briefsona_jobs where owner_id = schedule_owner and station_id = station
        and published_at > greatest(clock_timestamp(),release_instant) - interval '6 hours')
        then return null; end if;
    insert into public.briefsona_jobs
        (owner_id,station_id,request_key,kind,release_at,snapshot,reporter_settings)
    values (schedule_owner,station,'scheduled:' || extract(epoch from release_instant)::text,
        'scheduled',release_instant,saved.profile || settings.reporter_settings
          || jsonb_build_object('schedule_zone',settings.zone),settings.reporter_settings)
    on conflict do nothing returning id into result;
    return result;
end $$;
revoke all on function public.enqueue_briefsona_occurrence(uuid,uuid,uuid,timestamptz)
    from public, anon, authenticated;
grant execute on function public.enqueue_briefsona_occurrence(uuid,uuid,uuid,timestamptz) to service_role;

-- A resumed schedule starts at the resume time rather than reviving missed slots.
create function public.briefsona_schedule_state_changed()
returns trigger language plpgsql security definer set search_path = '' as $$
declare
    old_active boolean := coalesce(old.profile->>'mode' = 'SCHEDULED',false)
        and not coalesce((old.profile->>'suspended')::boolean,false);
    new_active boolean := coalesce(new.profile->>'mode' = 'SCHEDULED',false)
        and not coalesce((new.profile->>'suspended')::boolean,false);
begin
    if old_active and not new_active or
        (not coalesce((old.profile->>'suspended')::boolean,false)
         and coalesce((new.profile->>'suspended')::boolean,false)) then
        update public.briefsona_jobs set state = 'cancelled', lease_token = null, lease_until = null
        where owner_id = new.owner_id and station_id = new.id
          and state in ('queued','running','awaiting_release')
          and (kind = 'scheduled' or coalesce((new.profile->>'suspended')::boolean,false));
    end if;
    if new_active and not old_active then
        update public.briefsona_station_schedules set effective_at = clock_timestamp(),
            schedule_version = gen_random_uuid()
        where owner_id = new.owner_id and station_id = new.id;
    end if;
    return new;
end $$;
revoke all on function public.briefsona_schedule_state_changed() from public, anon, authenticated;
create trigger briefsona_schedule_state_changed
after update of profile on public.briefsona_station_backups
for each row execute function public.briefsona_schedule_state_changed();
