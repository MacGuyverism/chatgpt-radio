-- Production requests reference the existing owner-scoped synchronized station.
create table public.briefsona_jobs (
    id uuid primary key default gen_random_uuid(),
    owner_id uuid not null,
    station_id uuid not null,
    request_key text not null,
    kind text not null check (kind in ('scheduled', 'manual')),
    release_at timestamptz,
    state text not null default 'queued' check (state in
        ('queued','running','awaiting_release','published','cancelled','failed')),
    snapshot jsonb,
    created_at timestamptz not null default now(),
    unique (owner_id, station_id, request_key),
    foreign key (owner_id, station_id) references public.briefsona_station_backups(owner_id,id) on delete cascade
);
create unique index briefsona_one_active_job on public.briefsona_jobs(owner_id,station_id)
where state in ('queued','running','awaiting_release');
alter table public.briefsona_jobs enable row level security;
revoke all on public.briefsona_jobs from public, anon, authenticated;
grant select (id, station_id, state, release_at, created_at) on public.briefsona_jobs to authenticated;
create policy "Owners see production status" on public.briefsona_jobs for select to authenticated
using (owner_id = (select auth.uid()));

-- Usage survives station deletion for independent diagnostic retention.
create table public.briefsona_provider_usage (
    attempt_id uuid not null,
    call_id uuid not null,
    edition_id uuid not null,
    stage text not null,
    model text not null,
    units numeric not null check (units >= 0),
    unit_type text not null,
    estimated_usd numeric check (estimated_usd >= 0),
    recorded_at timestamptz not null default now(),
    primary key (attempt_id, call_id, unit_type)
);
alter table public.briefsona_provider_usage enable row level security;
revoke all on public.briefsona_provider_usage from public, anon, authenticated;

-- No customer plan limits apply until a plan has been finalized.
create table public.briefsona_production_policy (
    singleton boolean primary key default true check (singleton),
    station_limit integer check (station_limit > 0),
    allowance_minutes integer check (allowance_minutes >= 0),
    scheduled_priority integer not null default 1,
    manual_priority integer not null default 2,
    retry_priority integer not null default 3
);
alter table public.briefsona_production_policy enable row level security;
revoke all on public.briefsona_production_policy from public, anon, authenticated;
insert into public.briefsona_production_policy default values;
grant all on public.briefsona_jobs, public.briefsona_provider_usage, public.briefsona_production_policy to service_role;

insert into storage.buckets (id,name,public) values ('briefsona-editions','briefsona-editions',false);
create policy "Owners read their edition assets" on storage.objects for select to authenticated
using (bucket_id = 'briefsona-editions' and (storage.foldername(name))[1] = (select auth.uid())::text);
