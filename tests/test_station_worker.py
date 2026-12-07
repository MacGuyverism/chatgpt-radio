import json
import subprocess
import unittest
from datetime import datetime, timezone
from unittest.mock import call
from unittest.mock import Mock, patch
from uuid import uuid4

from radio_station_worker import dispatch_station_editions, process
from radio_storage import supabase_server_headers


class ManualStationProduction(unittest.TestCase):
    def setUp(self):
        self.service = Mock()
        self.job = {k: str(uuid4()) for k in ("id", "owner_id", "station_id", "lease_token")}
        self.job.update(created_at="2026-12-06T12:00:00Z", snapshot={
            "minutes": 5, "name": "Harbor", "instructions": "Focus on transit.",
            "segments": [{"id": "open", "name": "Opening"}, {"id": "ports", "name": "Ports",
                          "endpoint_ids": ["port-authority"], "duration_seconds": 90},
                         {"id": "close", "name": "Closing"}],
            "reporters": {"anchor": {"name": "Lee", "voice": "nova"}}, "default_reporter": "anchor"})
        self.service.rpc.side_effect = lambda name, **args: [self.job] if name == "claim_station_edition" else True

    def test_render_and_publish_matching_audio_and_chapters(self):
        self.service.facts.return_value = [{"title": "Ferry service resumes", "category": "Transit",
                                            "article": "The ferry resumed service.", "url": "https://example.org/report"}]
        sample = subprocess.check_output(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                                          "sine=duration=0.5", "-f", "mp3", "pipe:1"])

        def provider(endpoint, payload):
            if endpoint == "audio/speech":
                self.assertEqual(payload["voice"], "nova")
                return sample
            self.assertIn("Focus on transit.", payload["messages"][1]["content"])
            return json.dumps({"choices": [{"message": {"content": "The ferry resumed service."}}],
                               "usage": {"prompt_tokens": 10, "completion_tokens": 5}})

        with patch("radio_production.ai", provider), patch("radio_production.collect_feeds", side_effect=AssertionError):
            process(self.service)
        self.service.facts.assert_called_once_with(self.job["owner_id"], "port-authority")
        audio, metadata = [c.args for c in self.service.upload.call_args_list]
        self.assertTrue(audio[0].endswith("/edition.mp3"))
        chapters = json.loads(metadata[1])
        self.assertEqual(chapters["bytes"], len(audio[1]))
        self.assertEqual([c["title"] for c in chapters["chapters"]], ["Opening", "Ports", "Closing"])
        self.assertTrue(all(c["reporter"] == "Lee" for c in chapters["chapters"]))
        self.assertIn("The ferry resumed service.", chapters["transcript"])
        self.assertTrue(chapters["captions"])
        self.assertTrue(all(0 <= c["start_ms"] < c["end_ms"] <= chapters["duration_ms"]
                            for c in chapters["captions"]))
        usage = [row for call in self.service.record_usage.call_args_list for row in call.args[0]]
        self.assertEqual(sum(row["units"] for row in usage if row["unit_type"] == "input_token"), 30)
        self.assertEqual(sum(row["units"] for row in usage if row["unit_type"] == "output_token"), 15)
        self.assertTrue(any(row["unit_type"] == "requested_character" and row["units"] > 0 for row in usage))
        self.assertTrue(all(row["attempt_id"] == self.job["lease_token"] for row in usage))
        self.assertEqual(self.service.rpc.call_args.args, ("publish_briefsona_job",))

    def test_cancelled_lease_stops_before_provider_cost_or_upload(self):
        self.service.rpc.side_effect = [[self.job], False, None]
        self.service.facts.return_value = [{"title": "Ferry resumes", "category": "Transit",
                                            "article": "The ferry resumed.", "url": "https://example.org/report"}]
        with patch("radio_production.ai") as provider, self.assertRaisesRegex(RuntimeError, "lease expired or stopped"):
            process(self.service)
        provider.assert_not_called()
        self.service.upload.assert_not_called()
        args = {"job": self.job["id"], "token": self.job["lease_token"]}
        self.assertEqual(self.service.rpc.call_args_list, [call("claim_station_edition"),
                         call("heartbeat_briefsona_job", **args), call("fail_station_edition", **args)])

    def test_supabase_server_key_headers(self):
        self.assertEqual(supabase_server_headers("sb_secret_example"), {"apikey": "sb_secret_example"})
        self.assertEqual(supabase_server_headers("legacy.jwt"),
                         {"apikey": "legacy.jwt", "Authorization": "Bearer legacy.jwt"})

    def test_dispatch_sends_occurrence_and_paginates(self):
        schedule = {"owner_id": self.job["owner_id"], "station_id": self.job["station_id"],
                    "schedule_version": str(uuid4()), "frequency": "daily", "local_time": "07:00:00",
                    "zone": "America/New_York", "anchor": "2026-01-01", "weekdays": list(range(7)),
                    "month_day": None, "effective_at": "2026-12-06T12:00:00Z"}
        self.service.rpc.side_effect = [[schedule], None, []]
        dispatch_station_editions(self.service, datetime(2026, 12, 7, 11, 15, tzinfo=timezone.utc))
        self.assertEqual(self.service.rpc.call_args_list, [call("active_briefsona_schedules"),
                         call("enqueue_briefsona_occurrence", schedule_owner=schedule["owner_id"],
                              station=schedule["station_id"], expected_schedule=schedule["schedule_version"],
                              release_instant="2026-12-07T12:00:00+00:00"),
                         call("active_briefsona_schedules", after_owner=schedule["owner_id"],
                              after_station=schedule["station_id"])])

    def test_no_evidence_fails_before_provider_or_upload(self):
        self.service.facts.return_value = []
        with patch("radio_production.ai", side_effect=AssertionError), self.assertRaisesRegex(RuntimeError, "No verified"):
            process(self.service)
        self.service.upload.assert_not_called()
        self.assertEqual(self.service.rpc.call_args.args, ("fail_station_edition",))
