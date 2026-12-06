import unittest
from radio_production import selected_research


class SelectedResearch(unittest.TestCase):
    def test_only_selected_endpoints(self):
        calls = []
        def read(endpoint):
            calls.append(endpoint)
            return [endpoint]
        segments = [{"id":"open"}, {"id":"one","endpoint_ids":["b","a"]},
                    {"id":"two","endpoint_ids":["b"]}, {"id":"off","enabled":False,"endpoint_ids":["c"]},
                    {"id":"close"}]
        self.assertEqual(selected_research({"segments":segments},read), {"one":["b","a"],"two":["b"]})
        self.assertEqual(calls, ["b","a"])
