"""Process one queued station edition. Invoke periodically as a separate Render job."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from uuid import UUID, uuid4

import radio_production
from radio_production import http, produce
from radio_audio import validate_chapters
from radio_storage import supabase_server_headers


class StationService:
    def __init__(self):
        self.origin = os.environ["SUPABASE_URL"].rstrip("/")
        self.headers = supabase_server_headers(os.environ["SUPABASE_SECRET_KEY"])

    def rpc(self, name, **args):
        data = http(self.origin + "/rest/v1/rpc/" + name, json.dumps(args).encode(),
                    self.headers | {"Content-Type": "application/json"}, "POST")
        return json.loads(data) if data else None

    def facts(self, owner, endpoint):
        return self.rpc("read_station_facts", station_owner=str(UUID(owner)), endpoint=endpoint)

    def cue(self, owner, cue):
        return http(self.origin + f"/storage/v1/object/authenticated/briefsona-station-cues/{UUID(owner)}/{UUID(cue)}",
                    headers=self.headers, limit=47185921)

    def upload(self, path, data, media_type):
        http(self.origin + "/storage/v1/object/briefsona-editions/" + path, data,
             self.headers | {"Content-Type": media_type}, "POST")

    def record_usage(self, rows):
        http(self.origin + "/rest/v1/briefsona_provider_usage", json.dumps(rows).encode(),
             self.headers | {"Content-Type": "application/json"}, "POST")


def process(service):
    jobs = service.rpc("claim_station_edition")
    if not jobs:
        return
    job, = jobs
    args = {"job": job["id"], "token": job["lease_token"]}
    prefix = "/".join(str(UUID(job[k])) for k in ("owner_id", "station_id", "id", "lease_token"))
    stop = Event()
    lease_lost = Event()

    def heartbeat():
        while not stop.wait(30):
            try:
                if service.rpc("heartbeat_briefsona_job", **args):
                    continue
            except (OSError, ValueError):
                pass
            lease_lost.set()
            return

    def require_lease():
        if lease_lost.is_set() or not service.rpc("heartbeat_briefsona_job", **args):
            raise RuntimeError("Station production lease expired or stopped")

    def provider(endpoint, payload):
        require_lease()
        call = {"attempt_id": args["token"], "call_id": str(uuid4()), "edition_id": args["job"],
                "stage": "narration" if endpoint == "audio/speech" else "script", "model": payload["model"]}
        try:
            response = radio_production.ai(endpoint, payload)
        except (OSError, ValueError):
            service.record_usage([call | {"unit_type": "failed_call", "units": 1}])
            raise
        if endpoint == "audio/speech":
            units = {"requested_character": len(payload["input"])}
        else:
            usage = json.loads(response).get("usage") or {}
            units = {kind: usage[field] for kind, field in (
                ("input_token", "prompt_tokens"), ("output_token", "completion_tokens")
            ) if isinstance(usage.get(field), int) and usage[field] >= 0}
        service.record_usage([call | {"unit_type": kind, "units": count}
                              for kind, count in ({"successful_call": 1} | units).items()])
        return response

    thread = Thread(target=heartbeat, daemon=True)
    thread.start()
    try:
        with TemporaryDirectory() as tmp:
            audio, _ = produce(dt.date.fromisoformat(job["created_at"][:10]), station=job["snapshot"],
                               directory=Path(tmp), order_seed=job["id"],
                               read_cue=lambda cue: service.cue(job["owner_id"], cue),
                               read_facts=lambda eid: service.facts(job["owner_id"], eid), provider=provider)
            metadata = validate_chapters(audio)
            data = audio.read_bytes()
            metadata.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            require_lease()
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
