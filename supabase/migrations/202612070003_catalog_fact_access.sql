-- Staging a snapshot has no effect on production. Operators explicitly select a
-- revision and attest endpoint controls after reviewing the exact catalog policy.
create table briefsona_research.production_catalog (
    singleton boolean primary key default true check(singleton),
    source_commit text not null references briefsona_research.catalog_revisions
);
create table briefsona_research.endpoint_approvals (
    approval_id uuid primary key default gen_random_uuid(),
    source_commit text not null,
    endpoint_id uuid not null,
    control_evidence text not null check(length(trim(control_evidence)) > 0),
    approved_at timestamptz not null default now(),
    revoked_at timestamptz,
    foreign key(source_commit,endpoint_id) references briefsona_research.endpoint_versions
);
create unique index one_current_endpoint_approval on briefsona_research.endpoint_approvals(source_commit,endpoint_id)
    where revoked_at is null;
-- The catalog maintainer manages these tables; the worker can only read them.
grant select on briefsona_research.production_catalog,briefsona_research.endpoint_approvals to service_role;
alter table public.briefsona_reviewed_facts add column approval_id uuid
    references briefsona_research.endpoint_approvals;

create view briefsona_research.usable_station_facts as
select f.*, e.policy->'reporting_decision' as reporting_decision
from public.briefsona_reviewed_facts f
join briefsona_research.endpoint_approvals a on a.approval_id=f.approval_id and a.endpoint_id::text=f.endpoint_id
join briefsona_research.production_catalog c on c.source_commit=a.source_commit
join briefsona_research.endpoint_versions e on (e.source_commit,e.endpoint_id)=(a.source_commit,a.endpoint_id)
where a.revoked_at is null and f.approved_for_production and f.expires_at>now()
    and e.policy#>>'{reporting_decision,reporting_status}'='AVAILABLE'
    and e.policy#>>'{reporting_decision,may_gather_facts_for_original_attributed_report}'='YES_WITH_CONDITIONS'
    and e.policy#>>'{reporting_scope,lane}'='FACTS'
    and e.policy#>>'{reporting_scope,decision}'='ALLOW_SCOPED';
grant select on briefsona_research.usable_station_facts to service_role;

create function public.read_station_facts(station_owner uuid, endpoint text)
returns table(title text,category text,url text,article text,credit text,corroboration text,ai_conditions text)
language sql stable security invoker set search_path='' as $$
    select f.title,f.category,f.url,f.fact_note,
        f.reporting_decision->>'credited_as',f.reporting_decision->>'corroboration_rule',
        f.reporting_decision->>'ai_processing_check'
    from briefsona_research.usable_station_facts f
    where f.endpoint_id=endpoint and (f.owner_id is null or f.owner_id=station_owner)
    order by f.id limit 64
$$;
revoke all on function public.read_station_facts(uuid,text) from public,anon,authenticated;
grant execute on function public.read_station_facts(uuid,text) to service_role;

create or replace function public.available_station_sources() returns jsonb
language sql stable security definer set search_path='' as $$
    select coalesce(jsonb_agg(endpoint_id order by endpoint_id),'[]'::jsonb) from (
        select distinct endpoint_id from briefsona_research.usable_station_facts
        where owner_id is null or owner_id=auth.uid()
    ) eligible
$$;

-- Force older service clients reading raw fact rows to fail closed at cutover.
revoke select on public.briefsona_reviewed_facts from service_role;
