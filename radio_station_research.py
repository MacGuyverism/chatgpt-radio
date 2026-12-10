"""Scoped live collection from reviewed, explicitly enabled exact routes."""
import json
from urllib.error import URLError
from urllib.request import build_opener, HTTPRedirectHandler

COOPER_HEWITT = "7a6ec126-2e83-5e9c-9db2-9b27db500bcd"
COLLECTION_ROUTE = (
    "https://raw.githubusercontent.com/cooperhewitt/collection/master/objects/187/042/35/18704235.json"
)
MAX_RECORD_BYTES = 256 * 1024


class ExactRoute(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def refresh_selected_collection_record(service, endpoint):
    if endpoint != COOPER_HEWITT:
        return
    approval = service.rpc("reserve_station_record_refresh", endpoint=endpoint, exact_url=COLLECTION_ROUTE)
    if not approval:
        return
    try:
        with build_opener(ExactRoute()).open(COLLECTION_ROUTE, timeout=10) as response:
            raw = response.read(MAX_RECORD_BYTES + 1)
        if len(raw) > MAX_RECORD_BYTES:
            raise ValueError("Collection record exceeds size limit")
        record = json.loads(raw)
        if not isinstance(record, dict) or record.get("id") != "18704235":
            raise ValueError("Unexpected collection object")
        title, date, accession = (record.get(field) for field in ("title", "date", "accession_number"))
        if any(not isinstance(value, str) or not value.strip() for value in (title, date, accession)):
            raise ValueError("Collection object is missing required metadata")
        if not date.isascii() or len(date) != 4 or not date.isdigit():
            raise ValueError("Unexpected collection object date")
    except (URLError, OSError, ValueError):
        print("Collection refresh unavailable:", endpoint, flush=True)
        return
    service.rpc("cache_station_collection_fact", approval=approval, fact_title=title,
                fact_note=f"Cooper Hewitt catalogs {title} with date {date} and accession number {accession}.")
