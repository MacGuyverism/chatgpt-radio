create index briefsona_provider_usage_retention_idx on public.briefsona_provider_usage
    (recorded_at, attempt_id, call_id, unit_type);

create function public.prune_briefsona_provider_usage()
returns integer language sql security invoker set search_path = '' as $$
    with expired as (
        select attempt_id, call_id, unit_type
        from public.briefsona_provider_usage
        where recorded_at < statement_timestamp() - interval '2160 hours'
        order by recorded_at, attempt_id, call_id, unit_type
        limit 1000 for update skip locked
    ), removed as (
        delete from public.briefsona_provider_usage as usage
        using expired
        where (usage.attempt_id, usage.call_id, usage.unit_type) =
              (expired.attempt_id, expired.call_id, expired.unit_type)
        returning 1
    )
    select count(*)::integer from removed
$$;

revoke all on function public.prune_briefsona_provider_usage() from public, anon, authenticated;
grant execute on function public.prune_briefsona_provider_usage() to service_role;
