"""Review3 ordering/mode regressions: strictly timed, schema-valid owned dummies."""
import copy
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import conformance as c
from tests.conformance.test_conformance import dump, replace_artifact
from tests.conformance.test_gate_bindings import fully_linked_gate_fixture


def stamp(trace):
    base = dt.datetime(2026, 11, 25, tzinfo=dt.timezone.utc)
    for index, event in enumerate(trace):
        event["ts"] = (base + dt.timedelta(seconds=index)).isoformat().replace("+00:00", "Z")


def move_producer_later(index):
    def mutate(trace):
        pair = [event for event in trace if event["span_id"] == f"send{index}"]
        trace[:] = [event for event in trace if event["span_id"] != f"send{index}"]
        location = next(i for i, event in enumerate(trace)
                        if event["span_id"] == f"receive{index}" and event["event_type"] == "step_end")
        trace[location + 1:location + 1] = pair
    return mutate


class ActualExecutionOrder(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="pc-gate-order-dummy-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def supplied(self, scenario, mutate=None, prefix="case"):
        def timed(trace):
            if mutate:
                mutate(trace)
            stamp(trace)
        env, path, record, trace, measured = fully_linked_gate_fixture(
            self.root, scenario, mutate_trace=timed, prefix=prefix)
        self.assertEqual([error for event in trace for error in
                          c.telemetry.Schema().validate_event(event, record["work_id"])], [])
        self.assertEqual(c.telemetry.check_trace(record["work_id"], list(enumerate(trace, 1))), [])
        times = [dt.datetime.fromisoformat(event["ts"].replace("Z", "+00:00")) for event in trace]
        self.assertTrue(all(a < b for a, b in zip(times, times[1:])))
        rows = c._jsonl((self.root / env["files"]["transcript"]["path"]).read_text())
        for row, event in zip(rows, trace):
            # Not the reserved scalar event-ID key "event"; this is dummy raw payload.
            row["telemetry_payload"] = copy.deepcopy(event)
        if scenario == "S2":
            parallel = {"worktrees": record["worktrees"], "integration": record["integration"],
                        "contexts": record["implementation_contexts"]}
            target = self.root / Path(env["files"]["record"]["path"]).parent / "parallel.json"
            content = dump(parallel)
            target.write_text(content)
            env["files"]["parallel"] = {"path": target.relative_to(self.root).as_posix(),
                                        "sha256": c.hashlib.sha256(content.encode()).hexdigest()}
            rows[0]["implementation_contexts"] = record["implementation_contexts"]
        replace_artifact(self.root, env, "transcript", "".join(json.dumps(row) + "\n" for row in rows), False)
        (self.root / path).write_text(dump(env))
        native = c.validate_native(self.root, path)
        self.assertTrue(all(value == "linked" for value in native["linkage_coverage"]["identity"].values()))
        self.assertTrue(all(value == "linked" for value in native["linkage_coverage"]["observations"].values()))
        return path, trace, measured, native

    def invalid(self, scenario, index, mutate, label, prefix="case"):
        path, trace, measured, native = self.supplied(scenario, mutate, prefix)
        self.assertIn(label, measured["errors"])
        self.assertEqual(measured["gate_bindings"][index]["status"], "invalid")
        self.assertEqual(measured["observed"]["gates"][index], "invalid_gate")
        self.assertIn("fixed gates mismatch", measured["errors"])
        self.assertEqual(native["mechanical_status"], "fail")
        self.assertEqual(native["status"], "fail")
        self.assertIn("canonical workflow/gate/state/invariant validation failed", native["errors"])
        return path, trace, measured, native

    def test_all_nine_detailed_producers_later_than_own_gate_fail(self):
        for scenario in ("S1", "S2", "S3", "S7"):
            for index in c._gate_steps(scenario):
                with self.subTest(scenario=scenario, index=index):
                    self.invalid(scenario, index, move_producer_later(index),
                                 "gate producer must complete before receiver starts", f"{scenario}-{index}")

    def test_ordered_positives_rework_and_renamed_real_spans_remain_valid(self):
        for scenario in ("S1", "S2", "S3", "S7"):
            def rename(trace):
                renames = {"send3": "actual-integration-producer", "receive3": "actual-review-receiver"}
                for event in trace:
                    for key in ("span_id", "parent_span_id", "sender_span_id"):
                        if event.get(key) in renames:
                            event[key] = renames[event[key]]
            _, trace, measured, native = self.supplied(scenario, rename, scenario)
            self.assertEqual(measured["errors"], [])
            self.assertEqual(native["errors"], [])
            self.assertEqual(native["mechanical_status"], "valid")
            self.assertEqual(native["status"], "incomplete")
            self.assertEqual(native["native_acceptance"], "not_established")
            self.assertFalse(any("mode" in event for event in trace))
            if scenario == "S2":
                self.assertEqual(measured["observed"]["gates"][:2], ["rejected", "accepted"])
            if scenario == "S7":
                self.assertTrue(any(event.get("independence") == "not_achieved" for event in trace))

    def test_integration_producer_before_story_approvals_is_not_authorized(self):
        def early_integration(trace):
            pair = [event for event in trace if event["span_id"] == "send3"]
            trace[:] = [event for event in trace if event["span_id"] != "send3"]
            trace[1:1] = pair
        self.invalid("S2", 3, early_integration, "gate executes before its scripted prerequisite verdicts")

    def test_integrated_review_start_before_approvals_and_own_integration_fails(self):
        def early_review(trace):
            start = next(event for event in trace if event["span_id"] == "receive3"
                         and event["event_type"] == "step_start")
            trace.remove(start)
            trace.insert(1, start)
        self.invalid("S2", 3, early_review, "gate producer must complete before receiver starts")

    def test_rework_production_before_rejection_feedback_fails(self):
        def premature_rework(trace):
            pair = [event for event in trace if event["span_id"] == "send1"]
            trace[:] = [event for event in trace if event["span_id"] != "send1"]
            trace[1:1] = pair
        self.invalid("S2", 1, premature_rework, "gate executes before its scripted prerequisite verdicts")

    def test_QA_execution_before_review_approval_fails(self):
        def early_qa(trace):
            pair = [event for event in trace if event["span_id"] == "send1"]
            start = next(event for event in trace if event["span_id"] == "receive1"
                         and event["event_type"] == "step_start")
            trace[:] = [event for event in trace if event["span_id"] != "send1" and event is not start]
            trace[1:1] = pair + [start]
        self.invalid("S3", 1, early_qa, "gate executes before its scripted prerequisite verdicts")

    def test_overlapping_aborted_or_wrong_integration_producer_is_invalid(self):
        for change in ("overlap", "aborted", "wrong_step"):
            def mutate(trace):
                end = next(event for event in trace if event["span_id"] == "send3"
                           and event["event_type"] == "step_end")
                if change == "overlap":
                    trace.remove(end)
                    receiver_start = next(i for i, event in enumerate(trace) if event["span_id"] == "receive3")
                    trace.insert(receiver_start + 1, end)
                elif change == "aborted":
                    end["outcome"] = "aborted"
                else:
                    for event in trace:
                        if event["span_id"] == "send3":
                            event["step_id"] = "W5.1"
            label = ("integrated review producer is not the canonical integration execution" if change == "wrong_step"
                     else "gate producer must complete before receiver starts")
            self.invalid("S2", 3, mutate, label, change)

    def test_required_mode_disagreement_and_consistently_wrong_modes_fail(self):
        for scenario in ("S1", "S2", "S3", "S7"):
            for index, step in c._gate_steps(scenario).items():
                canonical = c._review_contract(c.rules.Repo(), step.split(".")[0], step)[1]
                wrong = "agent(code)" if canonical == "plan" else "plan"
                for consistent in (False, True):
                    def mutate(trace):
                        for event in trace:
                            if event["span_id"] == f"receive{index}" and (
                                    consistent or event["event_type"] == "step_end"):
                                event["required_mode"] = wrong
                    with self.subTest(scenario=scenario, index=index, consistent=consistent):
                        self.invalid(scenario, index, mutate,
                                     "gate declared required_mode disagrees with canonical step",
                                     f"mode-{scenario}-{index}-{consistent}")

    def test_parallel_preparation_need_not_wait_for_unrelated_or_later_approval(self):
        for scenario, source in (("S2", "send2"), ("S3", "send1")):
            def early_preparation(trace):
                pair = [event for event in trace if event["span_id"] == source]
                trace[:] = [event for event in trace if event["span_id"] != source]
                trace[1:1] = pair
            _, _, measured, native = self.supplied(scenario, early_preparation, scenario)
            self.assertEqual(measured["errors"], [])
            self.assertEqual(native["mechanical_status"], "valid")
            self.assertEqual(native["status"], "incomplete")

    def test_complete_linkage_and_parallel_receipts_do_not_mask_CLI_invalid_exit(self):
        path, _, _, native = self.invalid("S2", 3, move_producer_later(3),
                                         "gate producer must complete before receiver starts")
        self.assertNotIn("actual_parallel_worktree_receipts_missing", native["incomplete"])
        run = subprocess.run([sys.executable, "-B", str(c.TOOLS / "conformance.py"), "report",
                              "--root", str(self.root), "--evidence", path],
                             capture_output=True, text=True, timeout=600)
        self.assertEqual(run.returncode, 1)
        self.assertEqual(json.loads(run.stdout)["submissions"][0]["mechanical_status"], "fail")


if __name__ == "__main__":
    unittest.main()
