"""Load existing approved references through the preview worker database function."""
import json
import os
from pathlib import Path
from uuid import uuid4

import psycopg
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row


PREVIEW_REF = "ajzdjudlckbciipuliyr"


def main():
    params = conninfo_to_dict(os.environ["CATALOG_DATABASE_URL"])
    if (not params.get("host", "").endswith(".pooler.supabase.com")
            or not params.get("user", "").endswith("." + PREVIEW_REF)
            or params.get("port") != "5432" or not params.get("password") or params.get("hostaddr")):
        raise RuntimeError("Expected the Briefsona preview Session pooler")

    endpoints = (
        "763f67c4-e646-5f0d-a949-83928b58f752", "5867dd7a-6796-54dc-a614-208c58fe9e20",
        "7a6ec126-2e83-5e9c-9db2-9b27db500bcd", "cd81fc88-56b2-5c76-83fd-889498668493",
        "f9ee1b9d-327a-527a-982c-efded27f2234",
    )
    with psycopg.connect(host=params["host"], port=5432, user=params["user"],
                         password=params["password"], dbname=params.get("dbname", "postgres"),
                         sslmode="require", connect_timeout=10, row_factory=dict_row) as db:
        db.execute("set transaction read only")
        db.execute("set local role service_role")
        query = "select * from public.read_station_facts(%s, %s)"
        facts = {endpoint: db.execute(query, (uuid4(), endpoint)).fetchall() for endpoint in endpoints}
        if not all(facts.values()):
            raise RuntimeError("A required preview source is missing its fact notes")
    Path(os.environ["RUNNER_TEMP"], "astronomy-history-facts.json").write_text(json.dumps(facts))
    print("Read verified references for astronomy and history from Supabase preview.")


if __name__ == "__main__":
    try:
        main()
    except psycopg.Error as exc:
        raise SystemExit("Preview database operation failed (" + type(exc).__name__ + ").") from None
