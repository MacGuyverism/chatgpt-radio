-- Private catalog metadata. Endpoint research availability and activation are independent.
create schema briefsona_research;
revoke all on schema briefsona_research from public, anon, authenticated;
grant usage on schema briefsona_research to service_role;

create table briefsona_research.imports (
    source_commit text primary key check (source_commit ~ '^[a-f0-9]{40}$'),
    schema_version integer not null check (schema_version = 2),
    imported_at timestamptz not null default now()
);
create table briefsona_research.sources (
    source_id uuid primary key,
    slug text not null unique,
    name text not null,
    source_commit text not null references briefsona_research.imports
);
create table briefsona_research.geographic_coverage (
    coverage_id uuid primary key,
    source_id uuid not null references briefsona_research.sources,
    country_code text not null,
    region_code text,
    region_name text,
    county_name text,
    municipality_name text,
    center_postal_code text,
    center_latitude double precision check (center_latitude between -90 and 90),
    center_longitude double precision check (center_longitude between -180 and 180),
    coverage_radius_km double precision check (coverage_radius_km >= 0),
    coverage_type text not null,
    geographic_evidence_url text,
    confidence_level text,
    notes text,
    source_commit text not null references briefsona_research.imports
);
create index coverage_region on briefsona_research.geographic_coverage(country_code,region_code);
create index coverage_postal on briefsona_research.geographic_coverage(country_code,center_postal_code);
create index coverage_source on briefsona_research.geographic_coverage(source_id);
grant select,insert,update on all tables in schema briefsona_research to service_role;
