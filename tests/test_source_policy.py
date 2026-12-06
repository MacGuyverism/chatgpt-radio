import json
import unittest
from radio_catalog import allows


class EndpointControls(unittest.TestCase):
    def setUp(self):
        self.url = "https://example.org/agenda"
        policy = {"endpoint_url": self.url, "fact_gathering_status": "AVAILABLE",
                  "raw_content_retention_limit_seconds": 60, "access": {"retention_period_seconds": 20}}
        self.row = dict(policy=json.dumps(policy), controls=json.dumps({"gather": True, "retain_raw": True,
                        "raw_seconds": 40}), present=1, approved_digest="abc", digest="abc")

    def test_scoped_fact_access(self):
        self.assertTrue(allows(self.row, "gather", self.url))
        self.assertFalse(allows(self.row, "gather", self.url + "/full-text"))
        for operation in ("ai_source", "corroborate", "reproduce"):
            self.assertFalse(allows(self.row, operation, self.url))

    def test_retention_and_changed_review(self):
        self.assertTrue(allows(self.row, "retain_raw", self.url, raw_seconds=20))
        self.assertFalse(allows(self.row, "retain_raw", self.url, raw_seconds=21))
        self.row["digest"] = "changed"
        self.assertFalse(allows(self.row, "gather", self.url))
