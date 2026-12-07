-- Research revisions are immutable and never grant production rights.
create table briefsona_research.catalog_revisions (
    source_commit text primary key references briefsona_research.imports,
    staged_at timestamptz not null default now()
);
create table briefsona_research.source_versions (
    source_commit text references briefsona_research.catalog_revisions,
    source_id uuid not null, record jsonb not null,
    primary key (source_commit,source_id)
);
create table briefsona_research.endpoint_versions (
    source_commit text not null, endpoint_id uuid not null, source_id uuid not null,
    policy jsonb not null,
    primary key (source_commit,endpoint_id),
    foreign key (source_commit,source_id) references briefsona_research.source_versions
);
create table briefsona_research.coverage_versions (
    source_commit text not null, coverage_id uuid not null, source_id uuid not null,
    coverage jsonb not null,
    primary key (source_commit,coverage_id),
    foreign key (source_commit,source_id) references briefsona_research.source_versions
);
create function briefsona_research.stage_snapshot(revision text, payload jsonb)
returns void language plpgsql security invoker set search_path=briefsona_research,pg_temp as $$
begin
    insert into imports(source_commit,schema_version) values(revision,2) on conflict do nothing;
    insert into catalog_revisions(source_commit) values(revision) on conflict do nothing;
    if not found then return; end if;
    if jsonb_typeof(payload->'sources') is distinct from 'array'
        or jsonb_typeof(payload->'endpoints') is distinct from 'array'
        or jsonb_typeof(payload->'coverage') is distinct from 'array' then
        raise exception 'Invalid catalog snapshot';
    end if;
    insert into source_versions select revision,(r->>'source_id')::uuid,r
        from jsonb_array_elements(payload->'sources') r;
    insert into endpoint_versions select revision,(r->>'endpoint_id')::uuid,(r->>'source_id')::uuid,r
        from jsonb_array_elements(payload->'endpoints') r;
    insert into coverage_versions select revision,(r->>'coverage_id')::uuid,(r->>'source_id')::uuid,r
        from jsonb_array_elements(payload->'coverage') r;
end $$;
revoke all on function briefsona_research.stage_snapshot(text,jsonb) from public;
grant execute on function briefsona_research.stage_snapshot(text,jsonb) to service_role;
grant select,insert on briefsona_research.catalog_revisions,briefsona_research.source_versions,
    briefsona_research.endpoint_versions,briefsona_research.coverage_versions to service_role;
