"""S5 review1 regressions. All native-schema observations here are owned dummies."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tools import conformance as c
from tests.conformance.test_conformance import dummy_native_schema, dump, replace_artifact


class ReviewCorrections(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="pc-s5-correction-dummy-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def fixture(self, scenario="S4"):
        return dummy_native_schema(self.root, scenario)

    def validate(self, env, path):
        (self.root / path).write_text(dump(env))
        return c.validate_native(self.root, path)

    def read(self, env, name):
        return (self.root / env["files"][name]["path"]).read_text()

    def replace(self, env, name, value, structured=True):
        replace_artifact(self.root, env, name, value, structured)

    def pending(self, trace):
        event = {key: trace[0][key] for key in (
            "schema", "ts", "write_path", "trace_id", "work_id", "workflow_id", "step_id", "actor_id")}
        event.update(event_type="freshness_check", event_id="unpersisted-freshness",
                     span_id="unpersisted-freshness", parent_span_id="root",
                     checkpoint="closure", result="fresh", pid_ref_from="dummy",
                     pid_ref_to="dummy", failing_operations=[])
        self.assertEqual(c.telemetry.Schema().validate_event(event, event["work_id"]), [])
        return event

    def test_F01_duplicate_story_execution_cannot_replace_final_review(self):
        for native in (False, True):
            record = c.contract_record("S2")
            record["executions"] = [copy.deepcopy(record["executions"][0])] * 2 + [record["executions"][2]]
            trace = c.contract_trace(record, "opencode", "S2")
            self.assertTrue(c.measure("S2", record, trace)["errors"])
            if native:
                env, path = self.fixture("S2")
                supplied = json.loads(self.read(env, "record"))
                supplied["executions"] = record["executions"]
                self.replace(env, "record", supplied)
                self.replace(env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
                self.replace(env, "contexts", {"executions": record["executions"]})
                self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_F01_all_actual_review_spans_and_receiver_steps_checked(self):
        for mutation in ("independence", "relabel", "receiver"):
            record = c.contract_record("S2")
            trace = c.contract_trace(record, "opencode", "S2")
            if mutation == "independence":
                for event in trace:
                    if event["actor_id"] == "A8" and event["step_id"] == "W5.3":
                        event.update(execution_mode="shared_context", independence="not_achieved")
            elif mutation == "relabel":
                record["executions"][1]["step_id"] = "W5.2"
            else:
                next(e for e in trace if e["event_type"] == "handoff"
                     and e["handoff_id"] == "ho-3")["parent_span_id"] = "receive0"
            self.assertTrue(c.measure("S2", record, trace)["errors"], mutation)

    def test_F01_normal_review_and_explicit_S7_fallback_remain_distinct(self):
        for scenario in ("S1", "S2", "S3", "S7"):
            record = c.contract_record(scenario)
            trace = c.contract_trace(record, "opencode", scenario)
            self.assertEqual(c.measure(scenario, record, trace)["errors"], [])
            values = {e["independence"] for e in c.rules.evaluate_executions(record)["executions"]}
            self.assertEqual(values, {"not_achieved" if scenario == "S7" else "achieved"})

    def test_F02_valid_unpersisted_pending_event_prevents_DONE(self):
        record = c.contract_record("S3")
        trace = c.contract_trace(record, "opencode", "S3")
        record["events"][0]["handoff"]["pending_events"] = [self.pending(trace)]
        self.assertTrue(c.measure("S3", record, trace)["errors"])
        env, path = self.fixture("S3")
        supplied = json.loads(self.read(env, "record"))
        supplied["events"][0]["handoff"]["pending_events"] = [self.pending(trace)]
        self.replace(env, "record", supplied)
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def pending_chain(self):
        record = c.contract_record("S1")
        event = self.pending(c.contract_trace(record, "opencode", "S1"))
        hos = [e["handoff"] for e in record["events"]]
        hos[0]["pending_events"] = [event]
        hos[1].update(pending_events_carried=[hos[0]["handoff_id"]], pending_events=[copy.deepcopy(event)])
        hos[2]["pending_events_persisted"] = [hos[1]["handoff_id"]]
        trace = c.contract_trace(record, "opencode", "S1")
        trace.insert(-1, {**event, "write_path": "record"})
        return record, trace

    def test_F02_genuine_carried_then_persisted_chain_passes(self):
        record, trace = self.pending_chain()
        self.assertEqual(c.rules.pending_events_outstanding([e["handoff"] for e in record["events"]]), [])
        self.assertEqual(c.measure("S1", record, trace)["errors"], [])
        env, path = self.fixture("S1")
        self.replace(env, "record", record)
        self.replace(env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
        self.assertEqual(self.validate(env, path)["errors"], [])

    def test_F02_receipt_without_actual_payload_or_lost_carried_payload_fails(self):
        for mutation in ("absent", "changed", "carried", "announcement"):
            record, trace = self.pending_chain()
            if mutation == "absent":
                trace = [e for e in trace if e["event_id"] != "unpersisted-freshness"]
            elif mutation == "changed":
                next(e for e in trace if e["event_id"] == "unpersisted-freshness")["result"] = "conflict"
            elif mutation == "carried":
                record["events"][1]["handoff"]["pending_events"] = []
            else:
                next(e for e in trace if e["event_type"] == "handoff")["pending_event_ids"] = []
            self.assertTrue(c.measure("S1", record, trace)["errors"], mutation)

    def test_F02_existing_trace_event_without_canonical_receipt_is_not_enough(self):
        record, trace = self.pending_chain()
        record["events"][2]["handoff"].pop("pending_events_persisted")
        self.assertTrue(c.measure("S1", record, trace)["errors"])

    def test_F03_substrings_arbitrary_tokens_wrong_rows_are_not_anchors(self):
        for raw in ({"event_id": "not-the-event-e0-suffix"}, {"message": "e0"},
                    {"event_id": "e1"}, {"event_id": "e0", "id": "e1"}):
            env, path = self.fixture()
            self.replace(env, "transcript", json.dumps(raw) + "\n", False)
            self.assertEqual(self.validate(env, path)["status"], "fail")
        env, path = self.fixture()
        env["anchors"][0]["row"] = True
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_F03_raw_identity_and_result_contradictions_fail(self):
        for field, value in (("harness", "codex"), ("model_actual", "wrong-model"),
                             ("model_requested", "wrong-request"), ("run_id", "wrong-run"),
                             ("timestamp", "1999-01-01T00:00:00Z"), ("version", "wrong-version"),
                             ("gate", "rejected"), ("chosen_path", "standard_path"),
                             ("result", "rejected")):
            env, path = self.fixture()
            self.replace(env, "transcript", json.dumps({"event_id": "e0", field: value}) + "\n", False)
            self.assertEqual(self.validate(env, path)["status"], "fail", field)

    def test_F03_missing_semantic_linkage_is_specific_manual_not_verified(self):
        env, path = self.fixture()
        result = self.validate(env, path)
        self.assertEqual(result["mechanical_status"], "valid")
        self.assertIn("raw_identity_model_actual_linkage_missing_manual", result["incomplete"])
        self.assertIn("raw_observations_gates_linkage_missing_manual", result["incomplete"])
        self.assertNotIn("transcript_anchors", result["verified"])
        self.assertEqual(result["linkage_coverage"]["identity"]["model_actual"], "missing_manual")
        env["anchors"] = []
        env["raw_linkage_unavailable"] = "not_exposed_by_native_format"
        self.replace(env, "transcript", json.dumps({"native_message": "Dummy unsupported raw format"}) + "\n", False)
        result = self.validate(env, path)
        self.assertEqual(result["errors"], [])
        self.assertIn("raw_event_id_linkage_missing_manual", result["incomplete"])
        self.assertIn("raw_linkage_not_exposed_by_native_format", result["incomplete"])
        self.assertNotIn("exact_declared_raw_event_ids", result["verified"])
        env["raw_linkage_unavailable"] = "arbitrary excuse"
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def fully_linked_dummy(self):
        env, path = self.fixture()
        record = json.loads(self.read(env, "record"))
        trace = c._jsonl(self.read(env, "telemetry"))
        observed = c.measure("S4", record, trace)["observed"]
        rows = [{"event_id": e["event_id"], **{key: e[key] for key in (
            "result", "decision", "chosen_path", "recommendation", "independence") if key in e}}
                for e in trace]
        rows[0].update(harness=env["harness"], **env["identity"], **observed)
        env["anchors"] = [{"row": i, "event_id": e["event_id"]} for i, e in enumerate(trace, 1)]
        self.replace(env, "transcript", "".join(json.dumps(row) + "\n" for row in rows), False)
        return env, path, rows

    def test_F03_full_dummy_structural_consistency_remains_incomplete_not_origin_proof(self):
        env, path, _ = self.fully_linked_dummy()
        result = self.validate(env, path)
        self.assertEqual(result["errors"], [])
        self.assertTrue(all(v == "linked" for v in result["linkage_coverage"]["identity"].values()))
        self.assertTrue(all(v == "linked" for v in result["linkage_coverage"]["observations"].values()))
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["native_acceptance"], "not_established")

    def test_F03_nested_structural_paths_and_wrong_link_values(self):
        env, path, rows = self.fully_linked_dummy()
        rows[0] = {"native": rows[0]}
        env["anchors"][0]["path"] = ["native"]
        env["linkage"] = [{"row": 1, "path": ["native", "model_actual"],
                          "kind": "identity", "field": "model_actual"}]
        self.replace(env, "transcript", "".join(json.dumps(row) + "\n" for row in rows), False)
        self.assertEqual(self.validate(env, path)["errors"], [])
        env["linkage"][0]["path"] = ["native", "model_requested"]
        rows[0]["native"]["model_requested"] = "different-request"
        self.replace(env, "transcript", "".join(json.dumps(row) + "\n" for row in rows), False)
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_F03_exact_gate_result_bound_to_correct_event(self):
        env, path, rows = self.fully_linked_dummy()
        rows[0] = {"event_id": "e0"}
        index = next(i for i, row in enumerate(rows) if "result" in row)
        rows[index]["result"] = "rejected"
        self.replace(env, "transcript", "".join(json.dumps(row) + "\n" for row in rows), False)
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_F04_invalid_timestamps_types_and_calendar_fail(self):
        for timestamp in ("not-a-timestamp", "2026-02-30T00:00:00Z", "2026-11-25",
                          "2026-11-25T00:00:00+01:00", True, 1):
            env, path = self.fixture()
            env["identity"]["timestamp"] = timestamp
            self.assertEqual(self.validate(env, path)["status"], "fail")
        env, path = self.fixture()
        env["identity"]["timestamp"] = "2026-11-25T00:00:00.123+00:00"
        self.replace(env, "process", {"harness": env["harness"], "identity": env["identity"],
                                      "command": env["command"], "returncode": 0})
        self.assertEqual(self.validate(env, path)["errors"], [])

    def test_F04_preflight_all_references_before_reading_any(self):
        env, path = self.fixture()
        env["files"]["invalid-late-reference"] = {"path": "invalid", "sha256": 1}
        (self.root / path).write_text(dump(env))
        original = c.EvidenceRoot.read
        reads = []
        def read(reader, relative):
            reads.append(relative)
            return original(reader, relative)
        with mock.patch.object(c.EvidenceRoot, "read", read):
            self.assertEqual(c.validate_native(self.root, path)["status"], "fail")
        self.assertEqual(reads, [path])

    def test_F04_duplicate_or_colliding_manifest_paths_fail_before_payload_read(self):
        for extra_path in (None, "SKILLS/product-coach/SKILL.md", "../outside", 1):
            env, path = self.fixture()
            manifest = json.loads(self.read(env, "manifest"))
            entry = copy.deepcopy(manifest["files"][0])
            if extra_path is not None:
                entry["path"] = extra_path
            manifest["files"].append(entry)
            self.replace(env, "manifest", manifest)
            self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_F04_boolean_negative_noninteger_and_incomplete_manifest_entries_fail(self):
        for value in (True, False, -1, 1.0, "1", None):
            env, path = self.fixture()
            manifest = json.loads(self.read(env, "manifest"))
            # Preserve the original one-byte bool==1 reproduction.
            (self.root / next(iter(env["installed"].values()))).write_text("x")
            manifest["files"][0].update(bytes=value, sha256=c.hashlib.sha256(b"x").hexdigest())
            self.replace(env, "manifest", manifest)
            self.assertEqual(self.validate(env, path)["status"], "fail", value)
        for entry in (None, [], {}, {"path": "a", "bytes": 1, "sha256": 1}):
            env, path = self.fixture()
            manifest = json.loads(self.read(env, "manifest"))
            manifest["files"] = [entry]
            self.replace(env, "manifest", manifest)
            self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_F04_inventory_aliases_and_envelope_scalar_types_reject(self):
        for mutate in (lambda e: e.update(returncode=True), lambda e: e.update(command=["a", 1]),
                       lambda e: e["identity"].update(version=True),
                       lambda e: e["files"].update(alias=copy.deepcopy(e["files"]["work"])),
                       lambda e: e["installed"].update(alias=next(iter(e["installed"].values())))):
            env, path = self.fixture()
            mutate(env)
            self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_F04_generated_manifest_entry_structure_is_supported(self):
        # The genuine generated manifest is read-only source; installed data is dummy.
        generated = json.loads((c.ROOT / "dist/opencode/manifest.json").read_text())
        inventory = {item["path"]: f"copies/{i}.txt" for i, item in enumerate(generated["files"])}
        self.assertEqual(c._manifest_files(generated, {"harness": "opencode", "installed": inventory}),
                         generated["files"])

    def test_F05_missing_preferred_partial_and_manual_coverage_are_distinct(self):
        env, path = self.fixture()
        result = self.validate(env, path)
        for dimension in ("question_ui", "mode_switch"):
            self.assertEqual(result["comparison_coverage"][dimension]["status"], "missing")
            self.assertIsNone(result["comparison_coverage"][dimension]["observed"])
            self.assertIn(f"comparison_{dimension}_missing", result["incomplete"])
        self.assertEqual(result["comparison_coverage"]["fresh_context"]["status"], "manual")
        trace = c._jsonl(self.read(env, "telemetry"))
        for event in trace:
            if event["event_type"] in c.telemetry.STEP_EVENTS:
                event["mode_switch"] = "switched"
            if event["event_type"] == "stakeholder_decision":
                event["interaction_channel"] = "native_ui"
        self.replace(env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
        result = self.validate(env, path)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["comparison_coverage"]["mode_switch"]["status"], "measured")
        self.assertEqual(result["comparison_coverage"]["question_ui"]["reason"], "preferred")
        trace[0].pop("mode_switch")
        self.replace(env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
        self.assertEqual(self.validate(env, path)["comparison_coverage"]["mode_switch"]["status"], "partial")
        for event in trace:
            if event["event_type"] in c.telemetry.STEP_EVENTS:
                event["mode_switch"] = "none"
        self.replace(env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
        env["differences"] = [{"dimension": "mode_switch", "limitation": "opencode:mode_switch",
                              "observed": ["none"], "expected": ["switched"]}]
        self.assertEqual(self.validate(env, path)["errors"], [])
        for citation in ("opencode:question_ui", "opencode:skill_format", "codex:mode_switch", "KD-ADP-001"):
            env["differences"][0]["limitation"] = citation
            self.assertEqual(self.validate(env, path)["status"], "fail", citation)

    def test_F05_not_applicable_is_scoped_and_has_reason(self):
        env, path = self.fixture("S5")
        result = self.validate(env, path)
        coverage = result["comparison_coverage"]["question_ui"]
        self.assertEqual(coverage["status"], "not_applicable")
        self.assertTrue(coverage["reason"])
        self.assertTrue(result["comparison_coverage"]["skill_discovery"]["reason"])

    def test_F05_json_markdown_and_CLI_expose_missing_and_manual_coverage(self):
        env, path = self.fixture()
        self.validate(env, path)
        report = c.compare_native(self.root, [path])
        self.assertIn("comparison_scope", report)
        text = c.render_report(report)
        for marker in ("question_ui | missing", "mode_switch | missing", "fresh_context | manual",
                       "Preferred", "Observed", "Structural raw linkage coverage"):
            self.assertIn(marker, text)
        for format in ("json", "md"):
            run = subprocess.run([sys.executable, "-B", str(c.TOOLS / "conformance.py"),
                                  "report", "--root", str(self.root), "--evidence", path,
                                  "--format", format], capture_output=True, text=True, timeout=60)
            self.assertEqual(run.returncode, 2)
            self.assertIn("comparison", run.stdout.lower())
            self.assertIn("missing", run.stdout)
            self.assertIn("manual", run.stdout)


if __name__ == "__main__":
    unittest.main()
