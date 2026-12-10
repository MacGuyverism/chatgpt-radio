"""Read the pilot evidence through the preview worker RPC in a rolled-back transaction."""
import json
import os
from pathlib import Path
from uuid import uuid4

import psycopg
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row


PREVIEW_REF = "ajzdjudlckbciipuliyr"
CATALOG_REVISION = "980511d35447c280c11ce6a5cbc11ab26aa5305b"
ENDPOINT = "1ad25a0d-7bff-57c4-96c5-b1bb7960d96c"


def main():
    params = conninfo_to_dict(os.environ["CATALOG_DATABASE_URL"])
    if (not params.get("host", "").endswith(".pooler.supabase.com")
            or not params.get("user", "").endswith("." + PREVIEW_REF)
            or params.get("port") != "5432" or not params.get("password") or params.get("hostaddr")):
        raise RuntimeError("Expected the Briefsona preview Session pooler")

    owner, other = uuid4(), uuid4()
    with psycopg.connect(host=params["host"], port=5432, user=params["user"],
                         password=params["password"], dbname=params.get("dbname", "postgres"),
                         sslmode="require", connect_timeout=10, row_factory=dict_row) as db:
        db.execute("set local statement_timeout = '10s'")
        if not db.execute("select 1 from briefsona_research.production_catalog where source_commit=%s",
                          (CATALOG_REVISION,)).fetchone():
            raise RuntimeError("Expected the pinned preview catalog to be active")
        db.execute("insert into auth.users(id) values (%s), (%s)", (owner, other))
        approval = db.execute("""
            insert into briefsona_research.endpoint_approvals (source_commit, endpoint_id, control_evidence)
            values (%s, %s, 'Rollback-only edition generation pilot') returning approval_id
            """, (CATALOG_REVISION, ENDPOINT)).fetchone()["approval_id"]
        db.execute("""
            insert into public.briefsona_reviewed_facts
                (endpoint_id, owner_id, title, category, url, fact_note, expires_at, approved_for_production, approval_id)
            values (%s, %s, %s, 'History', %s, %s, now() + interval '15 minutes', true, %s)
            """, (ENDPOINT, owner, "Wheat Field with Cypresses",
                  "https://collectionapi.metmuseum.org/public/collection/v1/objects/436535",
                  "The The Metropolitan Museum of Art catalogs Wheat Field with Cypresses as an oil on canvas by Vincent van Gogh, dated 1889.",
                  approval))
        db.execute("set local role service_role")
        query = "select * from public.read_station_facts(%s, %s)"
        facts = db.execute(query, (owner, ENDPOINT)).fetchall()
        if len(facts) != 1 or "The Metropolitan Museum of Art" not in facts[0]["credit"]:
            raise RuntimeError("Expected one scoped fact with The Metropolitan Museum of Art credit")
        if db.execute(query, (other, ENDPOINT)).fetchone():
            raise RuntimeError("The Metropolitan Museum of Art fixture exposed to another owner")
        db.rollback()

    Path(os.environ["RUNNER_TEMP"], "met-facts.json").write_text(json.dumps(facts))
    print("Preview worker RPC returned the scoped fact and credit; fixture transaction rolled back.")


if __name__ == "__main__":
    try:
        main()
    except psycopg.Error as exc:
        raise SystemExit("Preview database operation failed (" + type(exc).__name__ + ").") from None
