"""Import a pinned research/source-catalog checkout into a separate runtime registry."""
import argparse
import csv
import hashlib
import json
from contextlib import closing
from pathlib import Path
import sqlite3


def read_snapshot(root):
    with closing(sqlite3.connect((root / "briefsona_sources.sqlite3").as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        db.row_factory = sqlite3.Row
        if db.execute("pragma user_version").fetchone()[0] != 2:
            raise ValueError("Expected research schema version 2")
        rows = {r["endpoint_id"]: dict(r) for r in db.execute("select * from fact_gathering_endpoints")}
        with (root / "exports/fact-gathering.csv").open(newline="", encoding="utf8") as stream:
            exported = list(csv.DictReader(stream))
        expected = [{k: "" if v is None else str(v) for k, v in r.items()} for r in rows.values()]
        if sorted(exported, key=lambda r: r["endpoint_id"]) != sorted(expected, key=lambda r: r["endpoint_id"]):
            raise ValueError("Research database and export differ")
        for key, row in rows.items():
            row["access"] = dict(db.execute("select * from source_endpoints where endpoint_id=?", (key,)).fetchone())
            row["evidence"] = [dict(r) for r in db.execute(
                "select * from licensing_evidence where source_id=? and (endpoint_id=? or endpoint_id is null) order by evidence_id",
                (row["source_id"], key))]
    return rows


def import_snapshot(root, destination):
    root, destination = root.resolve(), destination.resolve()
    if destination.is_relative_to(root):
        raise ValueError("Runtime registry must be outside the research catalog")
    rows = read_snapshot(root)
    with closing(sqlite3.connect(destination)) as db, db:
        db.execute("begin immediate")
        db.execute("""create table if not exists endpoints (
            id text primary key, digest text not null, policy text not null, present integer not null,
            approved_digest text, controls text)""")
        db.execute("create temp table incoming (id text primary key)")
        for key, row in rows.items():
            policy = json.dumps(row, sort_keys=True)
            digest = hashlib.sha256(policy.encode()).hexdigest()
            db.execute("insert into incoming values (?)", (key,))
            db.execute("""insert into endpoints(id,digest,policy,present) values (?,?,?,1)
                on conflict(id) do update set digest=excluded.digest, policy=excluded.policy,
                present=1, approved_digest=null, controls=null
                where endpoints.digest<>excluded.digest or endpoints.present=0""", (key,digest,policy))
        db.execute("""update endpoints set present=0,approved_digest=null,controls=null
            where present=1 and id not in (select id from incoming)""")


def allows(row, operation, url, *, raw_seconds=0):
    """Runtime review can only narrow catalog scope. Unknown rights default to denied."""
    if not row or not row["present"] or row["approved_digest"] != row["digest"]:
        return False
    policy = json.loads(row["policy"])
    controls = json.loads(row["controls"] or "{}")
    if policy["fact_gathering_status"] != "AVAILABLE" or url != policy["endpoint_url"]:
        return False
    if operation not in {"gather", "corroborate", "retain_raw", "ai_source", "reproduce"}:
        return False
    if operation == "reproduce" or controls.get(operation) is not True:
        return False
    if operation == "retain_raw":
        limits = [controls.get("raw_seconds", 0), policy["raw_content_retention_limit_seconds"],
                  policy["access"]["retention_period_seconds"]]
        return 0 < raw_seconds <= min(v for v in limits if v is not None)
    return True


def reserve_fetch(registry, endpoint_id, url, operation="gather"):
    """Reserve an upstream request across processes sharing this registry."""
    if operation not in {"gather", "corroborate"}:
        return False
    with closing(sqlite3.connect(registry)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("begin immediate")
        row = db.execute("select * from endpoints where id=?", (endpoint_id,)).fetchone()
        if not allows(row, operation, url):
            return False
        policy = json.loads(row["policy"])
        access = policy["access"]
        # Authenticated and quota-bearing routes require dedicated adapters.
        if access["authentication_required"] or access["monthly_free_quota"] is not None:
            return False
        interval = policy["minimum_refresh_seconds"]
        if not isinstance(interval, int) or interval <= 0:
            return False
        if access["rate_limit_count"] is not None:
            if not access["rate_limit_period_seconds"] or access["rate_limit_count"] < 1:
                return False
            # One request per entire published window is conservative.
            interval = max(interval, access["rate_limit_period_seconds"])
        db.execute("create table if not exists fetch_times (url text primary key, last_fetch integer not null)")
        return db.execute("""insert into fetch_times values (?,unixepoch())
            on conflict(url) do update set last_fetch=excluded.last_fetch
            where fetch_times.last_fetch<=excluded.last_fetch-?""", (url, interval)).rowcount == 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("registry", type=Path)
    args = parser.parse_args()
    import_snapshot(args.catalog, args.registry)
