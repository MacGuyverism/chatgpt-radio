import {PGlite} from '@electric-sql/pglite';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const db=new PGlite();
await db.exec(`create role anon; create role authenticated; create role service_role bypassrls; create schema auth; create table auth.users(id uuid primary key); create function auth.uid() returns uuid language sql as $$select current_setting('request.jwt.claim.sub')::uuid$$; create schema storage; create table storage.buckets(id text,name text, public boolean,file_size_limit bigint); create table storage.objects(bucket_id text,name text); create function storage.foldername(text) returns text[] language sql as $$select (string_to_array($1,'/'))[1:array_length(string_to_array($1,'/'),1)-1]$$;`);
const dir=new URL('../../supabase/migrations/',import.meta.url).pathname;
for (const file of ['20261126000000_private_station_backups.sql','202612030001_station_production.sql','202612030002_manual_jobs.sql','202612030003_publish_job.sql','202612060002_manual_editions.sql','202612060003_worker_snapshot_access.sql','20261207162908_station_production_controls.sql','20261207163859_station_release_lifecycle.sql','20261209031416_provider_usage_retention.sql']) await db.exec(fs.readFileSync(dir+file,'utf8'));
const owner=crypto.randomUUID(),station=crypto.randomUUID(),key=crypto.randomUUID();
await db.exec(`set request.jwt.claim.sub='${owner}'; insert into auth.users values ('${owner}'); insert into briefsona_station_backups(id,revision,profile) values ('${station}',1,'{"id":"${station}"}'); set role authenticated;`);
let revision=1;
const request=async k=>(await db.query(`select queue_station_edition($1,$3,$2,'{"anchor":{"name":"Test Anchor"}}','anchor') as id`,[station,k,revision])).rows[0].id;
const id=await request(key); assert.equal(await request(key),id);assert.equal(await request(crypto.randomUUID()),id);
await db.exec('reset role');
await db.query("update briefsona_station_backups set revision=2,profile=profile || jsonb_build_object('instructions','Latest saved prompt') where id=$1",[station]);
revision=2;
const claim=async()=>(await db.query('select * from claim_station_edition()')).rows;
await db.exec("set role service_role");
const [job]=await claim();assert.equal(job.id,id);assert.equal(job.snapshot.reporters.anchor.name,"Test Anchor");assert.equal(job.snapshot.instructions,undefined);assert.equal((await claim()).length,0);
await db.exec("reset role");
await db.exec("update briefsona_jobs set lease_until=now()-interval '1 second'");
const [retry]=await claim();assert.notEqual(retry.lease_token,job.lease_token);assert.deepEqual(retry.snapshot,job.snapshot);
assert.equal((await db.query('select heartbeat_briefsona_job($1,$2) as ok',[id,job.lease_token])).rows[0].ok,false);
console.log('PASS duplicate requests, occupied job, expired lease, immutable snapshot, stale heartbeat');

const publish=async token=>(await db.query('select publish_briefsona_job($1,$2) as ok',[id,token])).rows[0].ok;
assert.equal(await publish(job.lease_token),false);
await assert.rejects(publish(retry.lease_token),/upload incomplete/);
for(const file of ['edition.mp3','chapters.json']) await db.query("insert into storage.objects values ('briefsona-editions',$1)",[[owner,station,id,retry.lease_token,file].join('/')]);
assert.equal(await publish(retry.lease_token),true);
assert.equal(await request(key),id);
await assert.rejects(request(crypto.randomUUID()),/Release interval active/);
console.log('PASS publication fencing, partial upload rejection, complete publication and six-hour release restriction');
await db.exec(`grant usage on schema storage, auth to authenticated;
    grant select on storage.objects to authenticated;
    alter table storage.objects enable row level security;
    set role authenticated`);
const assets = async () => (await db.query("select name from storage.objects")).rows;
assert.equal((await assets()).length, 2);
await db.exec(`set request.jwt.claim.sub='${crypto.randomUUID()}'`);
assert.equal((await assets()).length, 0);
await assert.rejects(request(crypto.randomUUID()), /no rows/);
console.log('PASS published objects visible to owner only; other owner cannot queue this station');
await db.exec('reset role');
const other = crypto.randomUUID();
await db.query('insert into auth.users values ($1)',[other]);
for (const [endpoint, who, approved, hours] of [
    ['shared',null,true,1],['mine',owner,true,1],['theirs',other,true,1],
    ['withdrawn',null,false,1],['expired',null,true,-1]
]) {
    await db.query(`insert into briefsona_reviewed_facts
        (endpoint_id,owner_id,title,category,url,fact_note,expires_at,approved_for_production)
        values ($1,$2,'Ferry','Transit','https://example.org','Service resumed',
                now()+make_interval(hours=>$3),$4)`,[endpoint,who,hours,approved]);
}
await db.exec(`set request.jwt.claim.sub='${owner}'; set role authenticated`);
assert.deepEqual((await db.query('select available_station_sources() as sources')).rows[0].sources,['mine','shared']);
await assert.rejects(db.query('select fact_note from briefsona_reviewed_facts'),/permission denied/);
console.log('PASS source selection excludes expired, inactive and other-owner facts');
await db.exec('reset role');
const cancelledStation = crypto.randomUUID();
await db.query("insert into public.briefsona_station_backups values ($1,$2,1,jsonb_build_object('id',$2::uuid::text))", [owner,cancelledStation]);
await db.exec(`set request.jwt.claim.sub='${owner}'; set role authenticated`);
const [{id: cancelledJob}] = (await db.query(
    `select queue_station_edition($1,1,$2,'{"anchor":{"name":"Test Anchor"}}','anchor') as id`,
    [cancelledStation,crypto.randomUUID()]
)).rows;
const secondStation = crypto.randomUUID();
const otherStation = crypto.randomUUID();
await db.exec('reset role');
await db.query("insert into public.briefsona_station_backups values ($1,$2,1,jsonb_build_object('id',$2::uuid::text)), ($3,$4,1,jsonb_build_object('id',$4::uuid::text))",
    [owner,secondStation,other,otherStation]);
await db.exec('set role authenticated');
const queue = async stationId => (await db.query(
    `select queue_station_edition($1,1,$2,'{"anchor":{"name":"Test Anchor"}}','anchor') as id`,
    [stationId,crypto.randomUUID()]
)).rows[0].id;
await queue(secondStation);
await db.exec(`set request.jwt.claim.sub='${other}'`);
const otherJob = await queue(otherStation);
await db.exec('reset role; set role service_role');
const [running] = await claim();
assert.equal(running.id,cancelledJob);
await db.exec('update public.briefsona_production_policy set global_concurrency=1');
assert.deepEqual(await claim(),[]);
await db.exec('update public.briefsona_production_policy set global_concurrency=4');
assert.equal((await claim())[0].id,otherJob);
await db.exec("update public.briefsona_production_policy set production_enabled=false");
assert.equal((await db.query('select heartbeat_briefsona_job($1,$2) as ok',[running.id,running.lease_token])).rows[0].ok,false);
assert.equal((await db.query('select publish_briefsona_job($1,$2) as ok',[running.id,running.lease_token])).rows[0].ok,false);
assert.deepEqual(await claim(),[]);
await db.exec("reset role; update public.briefsona_production_policy set production_enabled=true");
await db.exec(`set request.jwt.claim.sub='${other}'; set role authenticated`);
assert.equal((await db.query('select cancel_briefsona_edition($1) as ok',[cancelledJob])).rows[0].ok,false);
await db.exec(`set request.jwt.claim.sub='${owner}'`);
assert.equal((await db.query('select cancel_briefsona_edition($1) as ok',[cancelledJob])).rows[0].ok,true);
assert.equal((await db.query('select cancel_briefsona_edition($1) as ok',[cancelledJob])).rows[0].ok,false);
console.log('PASS global and owner capacity, emergency stop, owner-scoped cancellation and cancellation idempotence');
await db.exec("reset role; update public.briefsona_jobs set state='cancelled' where state in ('queued','running')");
const scheduledOwner = crypto.randomUUID();
const scheduledStation = crypto.randomUUID();
await db.query('insert into auth.users values ($1)',[scheduledOwner]);
await db.query(`insert into public.briefsona_station_backups values
    ($1,$2,1,jsonb_build_object('id',$2::uuid::text,'mode','SCHEDULED'))`,[scheduledOwner,scheduledStation]);
await db.exec(`set request.jwt.claim.sub='${scheduledOwner}'; set role authenticated`);
await db.query(`select public.save_briefsona_schedule($1,'daily','07:00','America/New_York','2026-01-01',
    array[0,1,2,3,4,5,6],null,'{"anchor":{"name":"Scheduled Anchor","voice":"nova"}}','anchor')`,
    [scheduledStation]);
await assert.rejects(db.query(`select public.save_briefsona_schedule($1,'daily','07:00','America/New_York','2026-01-01',
    array[0,1,2,3,4,5,6],null,'{"anchor":{"name":"Scheduled Anchor","voice":"nova"}}','anchor')`,
    [cancelledStation]), /synchronization required/);
await db.exec('reset role; set role service_role');
const [scheduled] = (await db.query('select * from public.active_briefsona_schedules()')).rows;
assert.equal(scheduled.station_id,scheduledStation);
const release = (await db.query("select now()+interval '30 minutes' as instant")).rows[0].instant;
const enqueue = async version => (await db.query('select public.enqueue_briefsona_occurrence($1,$2,$3,$4) as id',
    [scheduledOwner,scheduledStation,version,release])).rows[0].id;
assert.equal(await enqueue(crypto.randomUUID()),null);
const scheduledId = await enqueue(scheduled.schedule_version);
assert.ok(scheduledId);
assert.equal(await enqueue(scheduled.schedule_version),null);
const [scheduledAttempt] = await claim();
assert.equal(scheduledAttempt.id,scheduledId);
assert.equal(scheduledAttempt.snapshot.schedule_zone,'America/New_York');
assert.equal((await db.query('select public.retry_briefsona_job($1,$2) as ok',[scheduledId,scheduledAttempt.lease_token])).rows[0].ok,true);
assert.deepEqual(await claim(),[]);
await db.exec("update public.briefsona_jobs set available_at=clock_timestamp() where kind='scheduled'");
const [scheduledRetry] = await claim();
const staged = () => db.query('select public.complete_briefsona_job($1,$2,true) as state',[scheduledId,scheduledRetry.lease_token]);
await assert.rejects(staged(),/upload incomplete/);
await db.exec('reset role');
for(const file of ['edition.mp3','chapters.json']) await db.query("insert into storage.objects values ('briefsona-editions',$1)",
    [[scheduledOwner,scheduledStation,scheduledId,scheduledRetry.lease_token,file].join('/')]);
await db.exec('set role service_role');
assert.equal((await staged()).rows[0].state,'awaiting_release');
assert.deepEqual((await db.query('select * from public.due_briefsona_releases()')).rows,[]);
assert.equal((await db.query('select public.publish_briefsona_job($1,$2) as ok',[scheduledId,scheduledRetry.lease_token])).rows[0].ok,false);
await db.exec("update public.briefsona_jobs set release_at=clock_timestamp() where kind='scheduled'");
assert.equal((await db.query('select * from public.due_briefsona_releases()')).rows[0].id,scheduledId);
assert.equal((await db.query('select public.publish_briefsona_job($1,$2) as ok',[scheduledId,scheduledRetry.lease_token])).rows[0].ok,true);
console.log('PASS schedule owner authorization, occurrence idempotence, delayed retry, early staging and due publication');
await db.exec(`reset role; set request.jwt.claim.sub='${owner}';`);
for (const name of ['202612060001_research_geography','202612070001_catalog_staging',
    '202612070002_catalog_v3','202612070003_catalog_fact_access']) {
    await db.exec(fs.readFileSync(dir+name+'.sql','utf8'));
}
const commit='b'.repeat(40), source=crypto.randomUUID(), endpoint=crypto.randomUUID();
const policy={source_id:source,endpoint_id:endpoint,endpoint_url:'https://example.org/feed',
    reporting_scope:{lane:'FACTS',decision:'ALLOW_SCOPED'},
    reporting_decision:{endpoint_id:endpoint,endpoint_url:'https://example.org/feed',reporting_status:'AVAILABLE',
        may_gather_facts_for_original_attributed_report:'YES_WITH_CONDITIONS',credited_as:'Port authority'}};
await db.query('select briefsona_research.stage_snapshot($1,$2)',[commit,JSON.stringify({
    schema_version:3,sources:[{source_id:source}],endpoints:[policy],coverage:[]})]);
const approve=async()=>(await db.query(`insert into briefsona_research.endpoint_approvals
    (source_commit,endpoint_id,control_evidence) values($1,$2,'fixture control test') returning approval_id`,
    [commit,endpoint])).rows[0].approval_id;
const approval=await approve();
await db.query(`insert into briefsona_reviewed_facts
    (endpoint_id,owner_id,title,category,url,fact_note,expires_at,approved_for_production,approval_id)
    values($1,$2,'Transit','Local','https://example.org','Service resumed',now()+interval '1 hour',true,$3)`,
    [endpoint,owner,approval]);
const read=async who=>(await db.query('select * from read_station_facts($1,$2)',[who,endpoint])).rows;
assert.equal((await read(owner)).length,0);
await db.query('insert into briefsona_research.production_catalog(source_commit) values ($1)',[commit]);
await db.exec('set role service_role');
await assert.rejects(db.query('select fact_note from briefsona_reviewed_facts'),/permission denied/);
assert.equal((await read(owner))[0].credit,'Port authority');
assert.equal((await read(other)).length,0);
await db.exec('reset role; set role authenticated');
assert.deepEqual((await db.query('select available_station_sources() as ids')).rows[0].ids,[endpoint]);
await assert.rejects(read(owner),/permission denied/);
await db.exec('reset role');
await db.query('update briefsona_research.endpoint_approvals set revoked_at=now() where approval_id=$1',[approval]);
assert.equal((await read(owner)).length,0);
assert.deepEqual((await db.query('select available_station_sources() as ids')).rows[0].ids,[]);
await approve();
assert.equal((await read(owner)).length,0);
console.log('PASS production revision, approval, revocation, isolated reads and reapproval without reviving old facts');

await db.exec(`reset role; set role service_role;
    insert into public.briefsona_provider_usage
        (attempt_id,call_id,edition_id,stage,model,units,unit_type,recorded_at)
    select gen_random_uuid(),gen_random_uuid(),gen_random_uuid(),'script','fixture',1,'input_token',
        clock_timestamp() - make_interval(days=>age)
    from generate_series(1,1001) crossed(n)
    cross join (values (91),(89)) ages(age);`);
const prune = async () => (await db.query('select public.prune_briefsona_provider_usage() as removed')).rows[0].removed;
assert.equal(await prune(),1000);
assert.equal(await prune(),1);
assert.equal(await prune(),0);
assert.equal((await db.query('select count(*)::int as retained from public.briefsona_provider_usage')).rows[0].retained,1001);
await db.exec('reset role; set role authenticated');
await assert.rejects(prune(),/permission denied/);
console.log('PASS 90-day provider usage retention, bounded cleanup, and worker-only access');
await db.close();
