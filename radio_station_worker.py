"""Process one queued station edition. Invoke periodically as a separate Render job."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from urllib.parse import urlencode
from uuid import UUID

from radio_production import http, produce
from radio_audio import validate_chapters


class StationService:
    def __init__(self):
        self.origin = os.environ["SUPABASE_URL"].rstrip("/")
        key = os.environ["SUPABASE_SECRET_KEY"]
        self.headers = {"apikey": key, "Authorization": "Bearer " + key}

    def rpc(self, name, **args):
        data = http(self.origin + "/rest/v1/rpc/" + name, json.dumps(args).encode(),
                    self.headers | {"Content-Type": "application/json"}, "POST")
        return json.loads(data) if data else None

    def facts(self, owner, endpoint):
        query = urlencode({"endpoint_id": "eq." + endpoint, "approved_for_production": "eq.true",
                           "or": f"(owner_id.is.null,owner_id.eq.{UUID(owner)})",
                           "expires_at": "gt." + dt.datetime.now(dt.timezone.utc).isoformat(),
                           "select": "title,category,url,article:fact_note", "order": "id", "limit": 64})
        return json.loads(http(self.origin + "/rest/v1/briefsona_reviewed_facts?" + query,
                               headers=self.headers))

    def cue(self, owner, cue):
        return http(self.origin + f"/storage/v1/object/authenticated/briefsona-station-cues/{UUID(owner)}/{UUID(cue)}",
                    headers=self.headers, limit=47185921)

    def upload(self, path, data, media_type):
        http(self.origin + "/storage/v1/object/briefsona-editions/" + path, data,
             self.headers | {"Content-Type": media_type}, "POST")


def process(service):
    jobs = service.rpc("claim_station_edition")
    if not jobs:
        return
    job, = jobs
    args = {"job": job["id"], "token": job["lease_token"]}
    prefix = "/".join(str(UUID(job[k])) for k in ("owner_id", "station_id", "id", "lease_token"))
    stop = Event()

    def heartbeat():
        while not stop.wait(30):
            if not service.rpc("heartbeat_briefsona_job", **args):
                return

    thread = Thread(target=heartbeat, daemon=True)
    thread.start()
    try:
        with TemporaryDirectory() as tmp:
            audio, _ = produce(dt.date.fromisoformat(job["created_at"][:10]), station=job["snapshot"],
                               directory=Path(tmp), order_seed=job["id"],
                               read_cue=lambda cue: service.cue(job["owner_id"], cue),
                               read_facts=lambda eid: service.facts(job["owner_id"], eid))
            metadata = validate_chapters(audio)
            data = audio.read_bytes()
            metadata.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            if not service.rpc("heartbeat_briefsona_job", **args):
                raise RuntimeError("Station production lease expired")
            service.upload(prefix + "/edition.mp3", data, "audio/mpeg")
            service.upload(prefix + "/chapters.json", json.dumps(metadata).encode(), "application/json")
            if not service.rpc("publish_briefsona_job", **args):
                raise RuntimeError("Station publication declined")
            print("MP3 published to Supabase:", job["station_id"], job["id"], len(data), flush=True)
    except Exception:
        service.rpc("fail_station_edition", **args)
        raise
    finally:
        stop.set()
        thread.join()


if __name__ == "__main__":
    if os.environ.get("RADIO_TEST_ONLY") != "0":
        raise SystemExit("Live station worker requires RADIO_TEST_ONLY=0")
    process(StationService())
