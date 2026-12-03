-- Worker validates playable audio and matching metadata before calling this RPC.
-- Use a token-specific directory so a stale worker cannot replace retry assets.
alter table public.briefsona_jobs add column asset_prefix text;
grant select (asset_prefix,published_at) on public.briefsona_jobs to authenticated;

create function public.publish_briefsona_job(job uuid, token uuid)
returns boolean language plpgsql security invoker set search_path = '' as $$
declare
    candidate public.briefsona_jobs%rowtype;
    prefix text;
begin
    select * into candidate from public.briefsona_jobs where id = job for update;
    if not found or candidate.state <> 'running' or candidate.lease_token is distinct from token
        or token is null or candidate.lease_until <= clock_timestamp() then return false; end if;
    if candidate.release_at > clock_timestamp() then return false; end if;
    if exists (select from public.briefsona_jobs where owner_id = candidate.owner_id
        and station_id = candidate.station_id and published_at > clock_timestamp() - interval '6 hours')
        then return false; end if;
    prefix := concat_ws('/',candidate.owner_id,candidate.station_id,job,token);
    if (select count(distinct name) from storage.objects where bucket_id='briefsona-editions'
        and name in (prefix || '/edition.mp3',prefix || '/chapters.json')) <> 2
        then raise exception 'Edition upload incomplete'; end if;
    update public.briefsona_jobs set state='published',published_at=clock_timestamp(),
        asset_prefix=prefix,lease_until=null,lease_token=null where id=job;
    return true;
end;
$$;
revoke all on function public.publish_briefsona_job(uuid,uuid) from public, anon, authenticated;
grant execute on function public.publish_briefsona_job(uuid,uuid) to service_role;

drop policy "Owners read their edition assets" on storage.objects;
create policy "Owners read published edition assets" on storage.objects for select to authenticated
using (bucket_id='briefsona-editions' and exists (
    select from public.briefsona_jobs j where j.state='published'
      and j.asset_prefix=array_to_string(storage.foldername(name),'/')
));
