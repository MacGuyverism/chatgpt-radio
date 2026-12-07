alter table briefsona_research.imports drop constraint imports_schema_version_check,
    add constraint imports_schema_version_check check (schema_version in (2,3));

create or replace function briefsona_research.stage_snapshot(revision text, payload jsonb)
returns void language plpgsql security invoker set search_path=briefsona_research,pg_temp as $$
declare
    version integer := coalesce((payload->>'schema_version')::integer,2);
begin
    if version not in (2,3) then raise exception 'Unsupported catalog version'; end if;
    if version=3 and exists (
        select from jsonb_array_elements(payload->'endpoints') r
        where jsonb_typeof(r->'reporting_decision') is distinct from 'object'
           or (r#>>'{reporting_decision,endpoint_id}') is distinct from (r->>'endpoint_id')
           or (r#>>'{reporting_decision,endpoint_url}') is distinct from (r->>'endpoint_url')
    ) then raise exception 'Missing or mismatched reporting decision'; end if;
    insert into imports(source_commit,schema_version) values(revision,version) on conflict do nothing;
    if not exists(select from imports where source_commit=revision and schema_version=version) then
        raise exception 'Conflicting schema version for revision';
    end if;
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
