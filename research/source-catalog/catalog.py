#!/usr/bin/env python3
"""Build and validate the portable catalog from reviewed, non-content JSON batches."""
import argparse
import csv
import json
import re
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

HERE = Path(__file__).resolve().parent
SOURCE_DB = HERE / "briefsona_sources.sqlite3"
NS = uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/MacGuyverism/chatgpt-radio/tree/research/source-catalog")
MAP = {"sources":"sources", "source_endpoints":"endpoints", "categories":"categories",
       "source_categories":"source_categories", "geographic_coverage":"geographic_coverage",
       "licensing_evidence":"licensing_evidence", "source_topics":"source_topics",
       "verification_history":"verification_history", "research_progress":"research_progress"}
ENUM = {"source_class","coverage_level","licensing_status","verification_status","endpoint_type",
        "authentication_type","publication_frequency","coverage_type","confidence_level",
        "commercial_use_allowed","automated_access_allowed","caching_allowed","ai_processing_allowed",
        "summary_distribution_allowed","attribution_required","review_conclusion","check_type","result","status"}
BOOL = {"production_eligible", "authentication_required", "supports_etag", "supports_last_modified",
        "full_content_available", "is_primary_category", "compliance_requirements_implemented"}
COVERAGE_KEYS = ("country_code", "region_code", "county_name", "municipality_name",
                 "center_postal_code", "coverage_type")

def utcnow():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")

def uid(*parts):
    return str(uuid.uuid5(NS, "\x1f".join(str(x or "") for x in parts)))

def slugify(value):
    return re.sub(r"[^a-z0-9]+","-",value.lower()).strip("-")

def norm_url(url, full=True):
    p = urlsplit(url.strip())
    if p.scheme.lower() not in {"http","https"} or not p.hostname or p.username or p.password:
        raise ValueError(f"Malformed/unsafe URL {url!r}")
    if any(k.lower() in {"api_key","apikey","key","access_token","token","password","client_secret"}
           for k,v in parse_qsl(p.query) if v):
        raise ValueError(f"Credential-like query parameter: {p.hostname}")
    # Preserve exact functional endpoint paths and parameter encoding/order.
    pairs = [q for q in p.query.split("&") if q and not q.split("=")[0].lower().startswith("utm_")
             and q.split("=")[0].lower() not in {"fbclid","gclid","mc_cid","mc_eid"}]
    return urlunsplit((p.scheme.lower(),p.netloc.lower(),p.path or "/","&".join(pairs), "" if full else p.fragment))

def adapt(table, d):
    dest = {}
    for k,v in d.items():
        if v is None or v == "":
            continue
        if k.endswith("_url"):
            v = norm_url(v, full=k in {"homepage_url","endpoint_url"})
        if k in ENUM:
            v = re.sub("[^A-Z0-9]+","_",v.upper()).strip("_")
            if k in {"source_class"} and v in {"NEWS_MEDIA","NEWS_ORGANIZATION"}:
                v="NEWS"
            if k == "endpoint_type" and v == "API":
                v="REST_API"
            if k == "authentication_type" and v == "API_KEY":
                v="FREE_API_KEY"
        if k in BOOL and isinstance(v,str):
            v = {"TRUE":1,"YES":1,"FALSE":0,"NO":0,"UNKNOWN":None}.get(v.upper(), v)
        if isinstance(v, (list,dict)):
            v = json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"))
        dest[k]=v
    return dest

def insert(db, table, row, key=(), update=True):
    if not row: return
    keys=list(row)
    sql=f"INSERT INTO {table} ({','.join(keys)}) VALUES ({','.join('?' for _ in keys)})"
    if key:
        cols=[x for x in keys if x not in key]
        sql+=f" ON CONFLICT ({','.join(key)}) "
        sql+=("DO UPDATE SET "+','.join(f"{x}=excluded.{x}" for x in cols)) if update and cols else "DO NOTHING"
    try:
        db.execute(sql,[row[k] for k in keys])
    except sqlite3.Error as e:
        raise ValueError(f"{table}: {e}; row: {row}") from e

def ingest(db, record, stamp):
    s=adapt("sources",record["source"])
    key=s.get("slug") or slugify(s["name"])
    source_id=uid("source",key)
    raw_checks=record.get("checks",[])
    checktimes=[x.get("checked_at",stamp) for x in raw_checks]
    stamp=max(checktimes,default=stamp)
    verified=s.get("verification_status")=="VERIFIED"
    s.setdefault("next_review_at",(datetime.fromisoformat(stamp)+timedelta(days=90 if verified else 30)).isoformat(timespec="seconds").replace("+00:00","Z"))
    if verified: s.setdefault("last_verified_at",stamp)
    s.setdefault("description","")
    s.setdefault("source_class","OTHER")
    s.setdefault("country_code","US")
    s.setdefault("language_code","en")
    s.setdefault("coverage_level","NATIONAL")
    s.setdefault("licensing_status","REVIEW_REQUIRED")
    s.setdefault("verification_status","PENDING")
    s.setdefault("canonical_domain",urlsplit(s["homepage_url"]).hostname.removeprefix("www."))
    s.update(source_id=source_id,slug=key,updated_at=stamp,production_eligible=0)
    s.setdefault("created_at",stamp)
    insert(db,"sources",s,("source_id",))
    endpoint_ids={}
    for e0 in record.get("endpoints",[]):
        e=adapt("source_endpoints",e0)
        url=e["endpoint_url"]
        eid=uid(source_id,url)
        endpoint_ids[url]=eid
        e.update(source_id=source_id,endpoint_id=eid)
        e.setdefault("authentication_type","NONE"); e.setdefault("authentication_required",e["authentication_type"]!="NONE")
        insert(db,"source_endpoints",e,("endpoint_id",))
    for table, collection, col in (("geographic_coverage","coverage","coverage_id"),
                                  ("licensing_evidence","evidence","evidence_id"),
                                  ("verification_history","checks","verification_id")):
        for r0 in record.get(collection,[]):
            r=adapt(table,r0)
            r["source_id"]=source_id
            if "endpoint_url" in r:
                endpoint_url=r.pop("endpoint_url")
                if endpoint_url not in endpoint_ids:
                    raise ValueError(f"{key}: evidence/check references unknown endpoint: {endpoint_url}")
                r["endpoint_id"]=endpoint_ids[endpoint_url]
            if cl:=r0.get("reviewed_at",r0.get("checked_at")):
                when=cl
            else: when=stamp
            if table=="geographic_coverage":
                r.setdefault("country_code",s["country_code"])
                vals=[r.get(x) for x in COVERAGE_KEYS]
            elif table=="licensing_evidence":
                r.setdefault("reviewed_at",when)
                vals=[r.get("endpoint_id"),r.get("evidence_url"),when,r.get("review_conclusion")]
            else:
                r.setdefault("checked_at",when)
                vals=[r.get("endpoint_id"),r.get("check_type"),when,r.get("result"),r.get("evidence_url"),r.get("http_status"),r.get("sample_item_count"),r.get("newest_item_date"),r.get("error_description"),r.get("notes")]
            r[col]=uid(source_id,table,*vals)
            if table=="verification_history" and db.execute("SELECT 1 FROM verification_history WHERE verification_id=?", (r[col],)).fetchone():
                continue
            insert(db,table,r,(col,),update=table!="verification_history")
    for table,collection,col in (("source_categories","categories","category_id"),("source_topics","topics","topic")):
        for a0 in record.get(collection,[]):
            a=adapt(table,a0)
            a["source_id"]=source_id
            if col=="topic": a[col]=a[col].strip().lower()
            insert(db,table,a,("source_id",col))

def write_csv(path, cur):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow([c[0] for c in cur.description])
        w.writerows(tuple(v if v is not None else "" for v in row) for row in cur)

def validate(db):
    assert db.execute("PRAGMA foreign_keys").fetchone()[0]==1
    assert db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
    assert not list(db.execute("PRAGMA foreign_key_check"))
    for sql in (
        "SELECT slug FROM sources WHERE production_eligible!=0",
        "SELECT slug FROM sources s WHERE verification_status='VERIFIED' AND NOT EXISTS (SELECT 1 FROM source_endpoints e WHERE e.source_id=s.source_id AND e.verification_status='VERIFIED')",
        "SELECT slug FROM sources s WHERE licensing_status IN ('APPROVED','APPROVED_WITH_CONDITIONS') AND NOT EXISTS (SELECT 1 FROM licensing_evidence l WHERE l.source_id=s.source_id AND l.review_conclusion=s.licensing_status)",
        "SELECT slug FROM sources s JOIN geographic_coverage g USING(source_id) WHERE g.center_latitude NOT BETWEEN -90 AND 90 OR g.center_longitude NOT BETWEEN -180 AND 180",
    ):
        bad=list(db.execute(sql))
        if bad: raise ValueError(f"Catalog QA failed: {sql}; {bad}")

def exports(db):
    for table,base in MAP.items():
        write_csv(HERE/"exports"/(base+".csv"),db.execute(f"SELECT * FROM {table} ORDER BY 1,2"))
    write_csv(HERE/"licensing-review.csv",db.execute("""
        SELECT s.slug,s.name,s.licensing_status,le.evidence_url,le.review_notes
        FROM sources s LEFT JOIN licensing_evidence le USING(source_id)
        WHERE s.licensing_status='REVIEW_REQUIRED' ORDER BY s.slug, le.evidence_url"""))
    write_csv(HERE/"coverage-gaps.csv",db.execute("""
        SELECT country_code,region_code,area,gap,verified_count AS verified_candidate_ownership_groups,next_action
        FROM (
          SELECT 'US' country_code,upper(code) region_code, name area,
            CASE WHEN size=0 THEN 'No endpoint-verified local candidate without a known prohibition'
              WHEN size=1 THEN 'Second ownership group not represented by current candidates'
              ELSE 'Municipality/county-level ownership and qualification still need audit' END gap,
            size verified_count,'Audit municipality/county sources and ownership; check postal and coverage evidence' next_action
          FROM (
            SELECT lower(json_extract(value,'$[0]')) code,json_extract(value,'$[1]') name,
               (SELECT count(DISTINCT lower(coalesce(s.parent_organization,s.publisher))) FROM geographic_coverage g JOIN sources s USING(source_id)
                JOIN source_categories sc USING(source_id) WHERE g.country_code='US'
                 AND g.region_code IN (upper(json_extract(value,'$[0]')), 'US-'||upper(json_extract(value,'$[0]')))
                 AND s.verification_status='VERIFIED' AND s.licensing_status NOT IN ('PROHIBITED','PAID_ONLY','UNAVAILABLE') AND sc.category_id='local-news') size FROM json_each(?)
          )
          UNION ALL
          SELECT '','','Category: '||c.category_name,'No verified mapped source',0,'Identify primary providers'
          FROM categories c WHERE NOT EXISTS (SELECT 1 FROM source_categories sc JOIN sources s USING(source_id)
            WHERE sc.category_id=c.category_id AND s.verification_status='VERIFIED')
        ) ORDER BY country_code,region_code,area""",(json.dumps(STATES),)))
    n=lambda sql: db.execute(sql).fetchone()[0]
    counts=[("Unique sources cataloged",n("SELECT count(*) FROM sources")),
            ("Endpoint-verified sources",n("SELECT count(*) FROM sources WHERE verification_status='VERIFIED'"))]
    for status,name in [("APPROVED","Commercially approved"),("APPROVED_WITH_CONDITIONS","Conditionally approved"),
            ("REVIEW_REQUIRED","Licensing review required"),("PROHIBITED","Prohibited"),
            ("PAID_ONLY","Paid only"),("UNAVAILABLE","Unavailable")]:
        counts.append((name,n(f"SELECT count(*) FROM sources WHERE licensing_status='{status}'")))
    counts.append(("Endpoint verified, excluding known prohibited/paid/unavailable",n("SELECT count(*) FROM sources WHERE verification_status='VERIFIED' AND licensing_status NOT IN ('PROHIBITED','PAID_ONLY','UNAVAILABLE')")))
    counts.append(("Production eligible",n("SELECT count(*) FROM sources WHERE production_eligible=1")))
    lines=["# Research progress","","Counts are from the SQLite snapshot. Verified means usable data was checked, not clearance to use it commercially.","",
        "| Metric | Count |","|---|---:|",*(f"| {k} | {v} |" for k,v in counts),
        "","## Verified source coverage","","Category counts overlap. Geographic counts reflect explicit submitted coverage records, not inferred coverage.","","| Segment | Verified sources |","|---|---:|"]
    for row in db.execute("""SELECT c.category_name,COUNT(DISTINCT s.source_id) FROM categories c LEFT JOIN source_categories sc USING(category_id)
                         LEFT JOIN sources s ON s.source_id=sc.source_id AND s.verification_status='VERIFIED' GROUP BY c.category_id ORDER BY c.category_name"""):
        lines.append(f"| {row[0]} | {row[1]} |")
    lines+=["","| Country / subdivision | Verified sources |","|---|---:|"]
    for row in db.execute("""SELECT g.country_code,coalesce(g.region_code,'(no subdivision)'),COUNT(DISTINCT g.source_id) FROM geographic_coverage g
                         JOIN sources s USING(source_id) WHERE s.verification_status='VERIFIED' GROUP BY g.country_code,g.region_code ORDER BY 1,2"""):
        lines.append(f"| {row[0]} / {row[1]} | {row[2]} |")
    lines+=["","## Structured endpoints","","| Provider | Endpoint | Status |","|---|---|---|"]
    for row in db.execute("""SELECT s.name, e.endpoint_url,e.verification_status FROM source_endpoints e JOIN sources s USING(source_id)
                          WHERE e.endpoint_type IN ('REST_API','JSON','DATASET') ORDER BY s.slug LIMIT 30"""):
        lines.append(f"| {row[0]} | <{row[1]}> | {row[2]} |")
    lines+=["","## Coverage gaps, blockers, next batch","", "See [coverage-gaps.csv](coverage-gaps.csv) and [licensing-review.csv](licensing-review.csv).",
             "Local ZIP and radius need evidence of an editorial footprint. Do not estimate these from the publisher’s office.",
             "Start with rural and smaller municipalities in Rhode Island and nearby states, classify actual editorial ownership, then continue across the United States.",
             "Before production use, implement evidenced conditions and validate them separately. No source in this research snapshot is production-enabled.",""]
    (HERE/"research-progress.md").write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps(dict(counts),ensure_ascii=False))

STATES=[tuple(x.split(":",1)) for x in """AK:Alaska|AL:Alabama|AR:Arkansas|AZ:Arizona|CA:California|CO:Colorado|CT:Connecticut|DC:District of Columbia|DE:Delaware|FL:Florida|GA:Georgia|HI:Hawaii|IA:Iowa|ID:Idaho|IL:Illinois|IN:Indiana|KS:Kansas|KY:Kentucky|LA:Louisiana|MA:Massachusetts|MD:Maryland|ME:Maine|MI:Michigan|MN:Minnesota|MO:Missouri|MS:Mississippi|MT:Montana|NC:North Carolina|ND:North Dakota|NE:Nebraska|NH:New Hampshire|NJ:New Jersey|NM:New Mexico|NV:Nevada|NY:New York|OH:Ohio|OK:Oklahoma|OR:Oregon|PA:Pennsylvania|RI:Rhode Island|SC:South Carolina|SD:South Dakota|TN:Tennessee|TX:Texas|UT:Utah|VA:Virginia|VT:Vermont|WA:Washington|WI:Wisconsin|WV:West Virginia|WY:Wyoming""".split("|")]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--validate-only",action="store_true")
    args=parser.parse_args()
    if args.validate_only:
        db=sqlite3.connect(SOURCE_DB)
        db.execute("PRAGMA foreign_keys=ON")
        validate(db)
        return
    dest=SOURCE_DB.with_suffix(".tmp")
    dest.unlink(missing_ok=True)
    db=sqlite3.connect(dest)
    db.executescript((HERE/"schema.sql").read_text(encoding="utf-8"))
    db.execute("PRAGMA foreign_keys=ON")
    seen=set()
    for f in sorted((HERE/"inputs").glob("*.json")):
        document=json.loads(f.read_text(encoding="utf-8"))
        records = document if isinstance(document,list) else document["records"]
        for record in records:
            slug=record["source"].get("slug") or slugify(record["source"]["name"])
            if slug in seen: raise ValueError(f"Duplicate source: {slug} (in {f})")
            seen.add(slug)
            stamp=record.get("as_of") or (document.get("as_of") if isinstance(document,dict) else None)
            if not stamp: raise ValueError(f"{slug}: missing batch or record as_of timestamp")
            ingest(db,record,stamp)
        if records and isinstance(document,dict):
            research_area=document.get("research_area",f.stem)
            decisions=[r["source"].get("licensing_status","REVIEW_REQUIRED").upper() for r in records]
            insert(db,"research_progress",{"task_id":uid("research",research_area),
                    "research_area":research_area,"priority":document.get("priority",1),
                    "status":document.get("status","IN_PROGRESS"),
                    "sources_discovered":len(records),
                    "sources_verified":sum(r["source"].get("verification_status","").upper()=="VERIFIED" for r in records),
                    "sources_approved":sum(v in {"APPROVED","APPROVED_WITH_CONDITIONS"} for v in decisions),
                    "sources_requiring_review":decisions.count("REVIEW_REQUIRED"),
                    "last_updated_at":document["as_of"],
                    "next_action":document.get("next_action","Verify the next identified coverage gaps."),
                    "blocker":document.get("blocker")}, ("task_id",))
    validate(db)
    db.commit()
    exports(db)
    db.close()
    dest.replace(SOURCE_DB)

if __name__=="__main__":
    main()
