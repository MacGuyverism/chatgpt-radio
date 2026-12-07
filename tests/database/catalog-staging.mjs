// Run with node tests/database/catalog-staging.mjs <research checkout> <v2 or v3 revision>.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {PGlite} from '@electric-sql/pglite';

const root = fileURLToPath(new URL('../../', import.meta.url));
const [repo, revision] = process.argv.slice(2);
assert.ok(repo && revision, 'Provide a research checkout and revision');
const [id, data] = JSON.parse(execFileSync('python', ['-c',
    'import json,sys; from radio_catalog_stage import snapshot; print(json.dumps(snapshot(*sys.argv[1:])))',
    repo, revision], {cwd: root, maxBuffer: 128 * 1024 * 1024}));
const db = new PGlite();
try {
    await db.exec('create role anon; create role authenticated; create role service_role');
    for (const migration of ['202612060001_research_geography','202612070001_catalog_staging','202612070002_catalog_v3']) {
        await db.exec(readFileSync(root + 'supabase/migrations/' + migration + '.sql', 'utf8'));
    }
    await db.exec('set role service_role');
    const stage = (commit, payload) => db.query('select briefsona_research.stage_snapshot($1,$2::jsonb)',
        [commit, JSON.stringify(payload)]);
    await stage(id, data);
    await stage(id, data);
    const expected = new Map(data.endpoints.map(row => [row.endpoint_id, row]));
    const stored = await db.query('select endpoint_id,policy from briefsona_research.endpoint_versions');
    assert.equal(stored.rows.length, expected.size);
    for (const row of stored.rows) assert.deepEqual(row.policy, expected.get(row.endpoint_id));
    assert.equal((await db.query('select schema_version from briefsona_research.imports')).rows[0].schema_version,
        data.schema_version);
    if (data.schema_version === 3) {
        const malformed = structuredClone(data);
        delete malformed.endpoints[0].reporting_decision;
        await assert.rejects(stage('a'.repeat(40), malformed), /reporting decision/);
    }
    console.log('Passed catalog staging and policy round trip for', id);
} finally {
    await db.close();
}
