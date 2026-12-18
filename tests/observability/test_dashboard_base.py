"""S2 structural/SQL/URL contracts only. Never visual/UI approval."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("base_dashboard_source",
                                            ROOT / "observability/receiver/dashboard_source.py")
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)


class BaseDashboardTest(unittest.TestCase):
    def setUp(self):
        self.outputs = source.dashboards()

    def test_generated_sources_match_three_fixed_uids(self):
        self.assertEqual(len(self.outputs), 3)
        for rel, raw in self.outputs.items():
            self.assertEqual((ROOT / rel).read_bytes(), raw)
            dashboard = json.loads(raw)
            self.assertIn(dashboard["uid"], ("pc-overview", "pc-coverage", "pc-work-detail"))
            self.assertEqual(dashboard["refresh"], "")
            self.assertEqual(dashboard["timezone"], "utc")
            self.assertEqual(dashboard["time"], {"from": "now-30d", "to": "now"})

    def test_frame_queries_keep_returned_scope_and_asof(self):
        for raw in self.outputs.values():
            dashboard = json.loads(raw)
            for panel in dashboard["panels"]:
                for query in panel.get("targets", []):
                    sql = query["rawSql"]
                    self.assertIn("query_as_of", sql)
                    self.assertTrue("effective_filters" in sql or "requested_filters" in sql)
                    self.assertNotIn(":raw", sql)
                    self.assertNotIn("fill(0)", sql)
                    self.assertNotIn("DELETE ", sql)
            state = dashboard["panels"][0]["targets"][0]["rawSql"]
            self.assertIn("empty_store", state)
            self.assertIn("empty_selection", state)
            self.assertIn("stored_records", state)

    def test_global_selectors_focus_reset_and_history(self):
        for raw in self.outputs.values():
            dashboard = json.loads(raw)
            variables = {x["name"]: x for x in dashboard["templating"]["list"]}
            for name in source.DIMENSIONS:
                self.assertEqual(variables[name]["current"]["value"], "$__all")
                self.assertEqual(variables[name]["allValue"], "__all")
                self.assertTrue(variables[name]["multi"])
            self.assertTrue({"focus_project", "focus_work", "focus_step"} <= set(variables))
            self.assertIn("first_occurrence", variables["first_occurrence_ms"]["query"])
            reset = next(link for link in dashboard["links"] if link["title"].startswith("Reset"))
            self.assertFalse(reset["includeVars"])
            self.assertIn("from=now-30d", reset["url"])
            self.assertIn("timezone=utc", reset["url"])
            for link in dashboard["links"][:2]:
                self.assertTrue(link["includeVars"])
                self.assertTrue(link["keepTime"])

    def test_trace_tables_do_not_infer_edges(self):
        dashboard = json.loads(next(raw for rel, raw in self.outputs.items() if rel.endswith("work-detail.json")))
        queries = [target["rawSql"] for panel in dashboard["panels"] for target in panel.get("targets", [])]
        traces = [query for query in queries if "o.kind='correlation'" in query]
        self.assertEqual(len(traces), 2)
        for query in traces:
            self.assertIn("evidence_id", query)
            self.assertIn("source_id", query)
            self.assertIn("target_id", query)
            self.assertNotIn(" JOIN pc_read.steps", query)
        self.assertIn("o.actor_id,o.role_identity_contract,o.source_kind,o.recorder_id", queries[1])


if __name__ == "__main__":
    unittest.main()
