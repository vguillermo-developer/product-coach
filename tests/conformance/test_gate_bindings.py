"""S5 residual-F01 regressions; every raw/native-schema artifact is an owned dummy."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import conformance as c
from tests.conformance.test_conformance import dummy_native_schema, dump, replace_artifact


def fully_linked_gate_fixture(root, scenario, mutate=None, mutate_trace=None, prefix=""):
    """Retain detached declarations/spans and exact raw links, even for bad gates."""
    env, path = dummy_native_schema(root, scenario, prefix=prefix)
    record = json.loads((root / env["files"]["record"]["path"]).read_text())
    if mutate:
        mutate(record)
    trace = c.contract_trace(record, "opencode", scenario)
    if mutate_trace:
        mutate_trace(trace)
    measured = c.measure(scenario, record, trace)
    rows = [{"type": "DUMMY_NOT_NATIVE", "event_id": event["event_id"],
             **{key: event[key] for key in ("result", "decision", "chosen_path", "recommendation", "independence")
                if key in event}} for event in trace]
    rows[0].update(harness=env["harness"], **env["identity"], **measured["observed"],
                   contexts=record.get("executions", []))
    env["anchors"] = [{"row": i, "event_id": event["event_id"]} for i, event in enumerate(trace, 1)]
    replace_artifact(root, env, "record", record)
    replace_artifact(root, env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
    replace_artifact(root, env, "transcript", "".join(json.dumps(row) + "\n" for row in rows), False)
    if "contexts" in env["files"]:
        replace_artifact(root, env, "contexts", {"executions": record["executions"]})
    (root / path).write_text(dump(env))
    return env, path, record, trace, measured


class ActualGateBindings(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="pc-gate-binding-dummy-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def assert_bad_gate(self, scenario, index, mutate=None, mutate_trace=None, prefix=""):
        env, path, record, trace, measured = fully_linked_gate_fixture(
            self.root, scenario, mutate, mutate_trace, prefix)
        self.assertTrue(measured["errors"])
        self.assertIn("fixed gates mismatch", measured["errors"])
        self.assertEqual(measured["observed"]["gates"][index], "invalid_gate")
        self.assertEqual(measured["gate_bindings"][index]["status"], "invalid")
        native = c.validate_native(self.root, path)
        self.assertEqual(native["status"], "fail")
        self.assertEqual(native["mechanical_status"], "fail")
        self.assertIn("canonical workflow/gate/state/invariant validation failed", native["errors"])
        self.assertTrue(all(v == "linked" for v in native["linkage_coverage"]["identity"].values()))
        self.assertTrue(all(v == "linked" for v in native["linkage_coverage"]["observations"].values()))
        self.assertNotIn("canonical_workflow_states_handoffs_telemetry", native["verified"])
        return env, path, record, trace, measured, native

    def test_wrong_owner_or_relabelled_gate_fails_with_detached_independent_spans_and_full_raw_links(self):
        cases = [
            ("S2", 3, {"receiver": "A5", "to_step": "W5.1"}, "W5.3", "A8"),
            ("S2", 3, {"to_step": "W5.2"}, "W5.3", "A8"),
            ("S2", 1, {"receiver": "A4"}, "W5.2", "A8"),
            ("S2", 2, {"to_step": "W5.3"}, "W5.2", "A8"),
            ("S3", 0, {"receiver": "A4"}, "W8.4", "A8"),
            ("S3", 1, {"receiver": "A5"}, "W8.5", "A7"),
            ("S3", 1, {"to_step": "W8.4"}, "W8.5", "A7"),
            ("S1", 4, {"receiver": "A5"}, "W6.1", "A7"),
        ]
        for i, (scenario, index, fields, step, actor) in enumerate(cases):
            with self.subTest(scenario=scenario, fields=fields):
                def mutate(record):
                    record["events"][index]["handoff"].update(fields)
                _, _, record, trace, _, _ = self.assert_bad_gate(scenario, index, mutate, prefix=f"bad-{i}")
                self.assertTrue(any(e["step_id"] == step and e["actor_id"] == actor
                                    and e["event_type"] == "step_start" and e["independence"] == "achieved"
                                    and e["span_id"].startswith("ex") for e in trace))
                self.assertTrue(all(e["independence"] == "achieved" for e in
                                    c.rules.evaluate_executions(record)["executions"]))

    def test_correctly_owned_gate_positives_and_rejected_story_rework_still_bind(self):
        for scenario in ("S1", "S2", "S3", "S7"):
            with self.subTest(scenario=scenario):
                _, path, _, _, measured = fully_linked_gate_fixture(self.root, scenario, prefix=scenario)
                self.assertEqual(measured["errors"], [])
                self.assertTrue(all(b["status"] == "bound" for b in measured["gate_bindings"]))
                native = c.validate_native(self.root, path)
                self.assertEqual(native["errors"], [])
                self.assertEqual(native["mechanical_status"], "valid")
                self.assertEqual(native["status"], "incomplete")
                self.assertEqual(native["native_acceptance"], "not_established")
                if scenario == "S2":
                    self.assertEqual(measured["gate_bindings"][0]["recorded_result"], "rejected")
                    self.assertEqual(measured["gate_bindings"][1]["recorded_result"], "accepted")

    def test_S7_fallback_changes_independence_not_gate_ownership(self):
        for fields in ({"receiver": "A5"}, {"to_step": "W5.3"}):
            with self.subTest(fields=fields):
                self.assert_bad_gate("S7", 0, lambda r: r["events"][0]["handoff"].update(fields))

    def test_actual_producer_identity_cannot_be_substituted_by_declaration(self):
        for context in ("different-producer", None):
            with self.subTest(context=context):
                self.assert_bad_gate("S2", 3, lambda r: r["events"][3]["handoff"].update(
                    sender_context_id=context))
        def wrong_source_context(trace):
            for event in trace:
                if event["span_id"] == "send3":
                    event["agent_context_id"] = "different-actual-producer"
        self.assert_bad_gate("S2", 3, mutate_trace=wrong_source_context)

    def test_correct_detached_span_cannot_replace_actual_receiver_pair(self):
        for mutation in ("detached", "end_context", "end_aborted", "verdict_actor"):
            with self.subTest(mutation=mutation):
                def mutate_trace(trace):
                    if mutation == "detached":
                        next(e for e in trace if e["event_type"] == "handoff" and
                             e["handoff_id"] == "ho-3")["parent_span_id"] = "ex1"
                    elif mutation == "verdict_actor":
                        next(e for e in trace if e["event_type"] == "handoff" and
                             e["handoff_id"] == "ho-3")["actor_id"] = "A5"
                    else:
                        end = next(e for e in trace if e["event_type"] == "step_end" and
                                   e["span_id"] == "receive3")
                        end.update(**({"agent_context_id": "producer"} if mutation == "end_context"
                                      else {"outcome": "aborted"}))
                self.assert_bad_gate("S2", 3, mutate_trace=mutate_trace)

    def test_duplicate_acknowledgment_cannot_supply_two_scripted_gates(self):
        def mutate(record):
            record["events"][3] = copy.deepcopy(record["events"][2])
        _, _, _, _, measured, _ = self.assert_bad_gate("S2", 3, mutate)
        self.assertIn("duplicate scripted gate acknowledgment", measured["errors"])

    def test_complete_applicable_limitation_does_not_waive_bad_actual_gate(self):
        env, path, record, trace, _ = fully_linked_gate_fixture(
            self.root, "S2", lambda r: r["events"][3]["handoff"].update(receiver="A5"))
        for event in trace:
            if event["event_type"] in c.telemetry.STEP_EVENTS:
                event["mode_switch"] = "none"
        replace_artifact(self.root, env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
        env["differences"] = [{"dimension": "mode_switch", "limitation": "opencode:mode_switch",
                               "observed": ["none"], "expected": ["switched"]}]
        (self.root / path).write_text(dump(env))
        native = c.validate_native(self.root, path)
        self.assertEqual(native["status"], "fail")
        self.assertEqual(native["mechanical_status"], "fail")
        self.assertEqual(native["differences"], env["differences"])
        self.assertEqual(native["gate_bindings"][3]["status"], "invalid")

    def test_full_raw_linked_bad_gate_CLI_is_failure_not_manual_incompleteness(self):
        _, path, _, _, _, _ = self.assert_bad_gate(
            "S3", 0, lambda r: r["events"][0]["handoff"].update(receiver="A4"))
        run = subprocess.run([sys.executable, "-B", str(c.TOOLS / "conformance.py"), "report",
                              "--root", str(self.root), "--evidence", path],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(run.returncode, 1)
        report = json.loads(run.stdout)
        self.assertEqual(report["submissions"][0]["mechanical_status"], "fail")
        self.assertEqual(report["submissions"][0]["gate_bindings"][0]["status"], "invalid")

    def test_N01_markdown_keeps_numeric_missing_event_count(self):
        env, path = dummy_native_schema(self.root)
        trace = c._jsonl((self.root / env["files"]["telemetry"]["path"]).read_text())
        trace[0]["mode_switch"] = "none"
        replace_artifact(self.root, env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
        env["differences"] = [{"dimension": "mode_switch", "limitation": "opencode:mode_switch",
                               "observed": ["none"], "expected": ["switched"]}]
        (self.root / path).write_text(dump(env))
        report = c.compare_native(self.root, [path])
        self.assertEqual(report["submissions"][0]["errors"], [])
        count = report["submissions"][0]["comparison_coverage"]["mode_switch"]["missing_events"]
        text = c.render_report(report)
        self.assertIn("| Missing events |", text)
        line = next(line for line in text.splitlines() if line.startswith("| mode_switch |"))
        self.assertIn(f"| {count} |", line)
        self.assertGreater(count, 0)


if __name__ == "__main__":
    unittest.main()
