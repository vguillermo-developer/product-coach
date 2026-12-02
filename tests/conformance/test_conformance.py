"""Dummy/native-schema fixtures exercise validation; none are native runs."""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import conformance as c


def dump(value):
    return json.dumps(value, indent=2) + "\n"


def dummy_native_schema(root, scenario="S4", harness="opencode", prefix=""):
    """Construct actual dummy files, NOT a recording from a native client."""
    base = root / prefix
    base.mkdir(parents=True, exist_ok=True)
    record = c.contract_record(scenario)
    trace = c.contract_trace(record, harness, scenario)
    identity = {"version": "dummy-1.0", "model_requested": "dummy-model", "model_actual": "dummy-model",
                "run_id": "dummy-run", "timestamp": "2026-11-25T00:00:00Z"}
    env = {"schema": "conformance.native.v1", "kind": "dummy_native_schema_fixture",
           "harness": harness, "scenario": scenario, "identity": identity,
           "command": ["dummy-client", "DO-NOT-RUN"], "returncode": 0, "files": {},
           "anchors": [{"row": 1, "event_id": trace[0]["event_id"]}], "documents": [], "installed": {}}
    def write(name, content, filename=None):
        namepath = base / (filename or name + ".json")
        namepath.write_text(content, encoding="utf-8")
        env["files"][name] = {"path": namepath.relative_to(root).as_posix(),
                              "sha256": hashlib.sha256(content.encode()).hexdigest()}
    write("record", dump(record))
    write("telemetry", "".join(json.dumps(e) + "\n" for e in trace))
    write("transcript", dump({"type": "DUMMY_NOT_NATIVE", "id": trace[0]["event_id"],
                             "contexts": record.get("executions", [])}).replace("\n", " ") + "\n")
    write("process", dump({"harness": harness, "identity": identity,
                          "command": env["command"], "returncode": 0}))
    write("work", "Dummy actual work artifact\n", "work.md")
    # Handoff paths are evidence-root-relative, including batched fixtures.
    for item in record["events"]:
        item["handoff"]["payload_refs"] = [env["files"]["work"]["path"]]
    write("record", dump(record))
    installed = base / "installed-SKILL.md"
    installed.write_text("Dummy installation, not discovered by a native host.\n")
    digest = hashlib.sha256(installed.read_bytes()).hexdigest()
    env["installed"] = {"skills/product-coach/SKILL.md": installed.relative_to(root).as_posix()}
    write("manifest", dump({"schema": "adapter_manifest.v1", "harness": harness,
                            "files": [{"path": "skills/product-coach/SKILL.md", "sha256": digest,
                                       "bytes": installed.stat().st_size}]}))
    for i, state in enumerate(record["states"]):
        name = f"document{i}"
        write(name, f"# Dummy PRD snapshot\n\n## Metadata\n- state: `{state}`\n", f"{name}.md")
        env["documents"].append(name)
    if scenario in ("S1", "S2"):
        write("initial", record["initial_text"], "initial.md")
        write("reworked", record["reworked_text"], "reworked.md")
    if scenario == "S2":
        for name in record["integrated_files"]:
            write(name, "Dummy integrated implementation\n", name)
    if scenario in ("S3", "S6"):
        for name in ("prd", "pid_before", "pid_after", "code_before", "code_after"):
            write(name, record["freshness"][name], name + ".md")
    if scenario in ("S2", "S3", "S7"):
        write("contexts", dump({"executions": record["executions"]}))
    envelope = base / "envelope.json"
    envelope.write_text(dump(env))
    return env, envelope.relative_to(root).as_posix()


def replace_artifact(root, env, name, value, json_value=True):
    path = root / env["files"][name]["path"]
    text = dump(value) if json_value else value
    path.write_text(text)
    env["files"][name]["sha256"] = hashlib.sha256(text.encode()).hexdigest()


class Contracts(unittest.TestCase):
    def test_all_seven_on_three_adapters(self):
        for scenario in c.SCENARIOS:
            measured = []
            for harness in c.HARNESSES:
                with self.subTest(harness=harness, scenario=scenario):
                    result = c.run_contract(harness, scenario)
                    self.assertEqual(result["errors"], [])
                    self.assertEqual(result["status"], "pass")
                    self.assertEqual(result["native_status"], "not_run")
                    measured.append(result["observed"])
            self.assertTrue(all(value == measured[0] for value in measured))

    def reject_mutation(self, scenario, mutate_record=None, mutate_trace=None):
        record = c.contract_record(scenario)
        trace = c.contract_trace(record, "opencode", scenario)
        if mutate_record:
            mutate_record(record)
        if mutate_trace:
            mutate_trace(trace)
        self.assertTrue(c.measure(scenario, record, trace)["errors"])

    def test_rejection_without_actionable_feedback(self):
        self.reject_mutation("S1", lambda r: r["events"][0]["handoff"].pop("rejection_feedback"))

    def test_readiness_vote_gate_cannot_be_invented(self):
        self.reject_mutation("S1", lambda r: r["votes"][0].update(decision="READY"))

    def test_retry_without_rationale(self):
        self.reject_mutation("S2", lambda r: r["events"][1]["handoff"].pop("change_rationale"))

    def test_parallel_overlap(self):
        self.reject_mutation("S2", lambda r: r["stories"][1].update(boundaries=["part1.txt"]))

    def test_worktree_and_integration_order(self):
        self.reject_mutation("S2", lambda r: r["worktrees"]["S1"].update(location="main"))
        self.reject_mutation("S2", lambda r: r["integration"].reverse())

    def test_producer_cannot_review_own_work(self):
        self.reject_mutation("S2", lambda r: r["executions"][0].update(agent_context_id="producer"))

    def test_missing_increment_qa_gate(self):
        self.reject_mutation("S3", lambda r: r.update(executions=[]))

    def test_exactly_once_closure_negative(self):
        self.reject_mutation("S3", lambda r: r["freshness"].update(applications=2))
        self.reject_mutation("S3", mutate_trace=lambda t: c._special_event(
            t, "pid_sync", operations_applied=1, operations_skipped=0, commit="dummy"))

    def test_advisory_choice_not_forced(self):
        self.reject_mutation("S4", lambda r: r.update(chosen_path="standard_path"))
        self.reject_mutation("S4", mutate_trace=lambda t: t.__setitem__(
            slice(None), [e for e in t if e["event_type"] != "stakeholder_decision"]))

    def test_synthetic_block_no_bypass(self):
        self.reject_mutation("S5", lambda r: r["actions"].append("retry_other_tool"))
        self.reject_mutation("S5", mutate_trace=lambda t: t.__setitem__(
            slice(None), [e for e in t if e["event_type"] != "permission_blocked"]))

    def test_conflict_preserves_code_pid_and_not_done(self):
        self.reject_mutation("S6", lambda r: r["freshness"].update(pid_after="overwritten"))
        self.reject_mutation("S6", lambda r: r["freshness"].update(code_after=""))
        self.reject_mutation("S6", lambda r: r.update(next_step="DONE"))

    def test_warning_once_per_session(self):
        self.reject_mutation("S7", lambda r: r["warnings"].append(copy.deepcopy(r["warnings"][0])))
        self.reject_mutation("S7", lambda r: r.update(warnings=[]))
        self.reject_mutation("S7", lambda r: r["executions"][0].update(
            execution_mode="subagent", agent_context_id="invented-fresh"))

    def test_handoff_span_and_document_context(self):
        self.reject_mutation("S1", mutate_trace=lambda t: t[1].update(parent_span_id="absent"))
        self.reject_mutation("S1", mutate_trace=lambda t: next(
            e for e in t if e["event_type"] == "handoff").update(result="accepted"))
        self.reject_mutation("S1", lambda r: r.update(document_states=["DONE"]))


class NativeSchemaFixtures(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="pc-native-schema-dummy-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def validate(self, env, path):
        (self.root / path).write_text(dump(env))
        return c.validate_native(self.root, path)

    def test_dummy_native_schema_positive_mechanics_not_native_pass(self):
        for scenario in c.SCENARIOS:
            with self.subTest(scenario=scenario):
                env, path = dummy_native_schema(self.root, scenario, prefix=scenario)
                before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
                result = self.validate(env, path)
                self.assertEqual(result["errors"], [])
                self.assertEqual(result["mechanical_status"], "valid")
                self.assertEqual(result["status"], "incomplete")
                self.assertEqual(result["native_acceptance"], "not_established")
                self.assertIn("synthetic_or_unspecified_origin", result["incomplete"])
                self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_native_flag_and_hashes_are_not_native_proof(self):
        env, path = dummy_native_schema(self.root)
        env.update(kind="observed_native", native=True, model_says_pass=True)
        result = self.validate(env, path)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["native_acceptance"], "not_established")

    def test_missing_matrix_all_21_not_run(self):
        report = c.compare_native(self.root)
        self.assertEqual(len(report["matrix"]), 21)
        self.assertTrue(all(cell["status"] == "not_run" for cell in report["matrix"]))
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(c.render_report(report).count("| not_run |"), 21)

    def test_malformed_supplied_not_downgraded_to_omitted(self):
        (self.root / "bad.json").write_text("{bad")
        report = c.compare_native(self.root, ["bad.json", "missing.json"])
        self.assertEqual(report["status"], "fail")
        self.assertEqual(len(report["submissions"]), 2)
        self.assertTrue(all(s["status"] == "fail" for s in report["submissions"]))

    def test_missing_required_artifacts_fails(self):
        env, path = dummy_native_schema(self.root)
        del env["files"]["telemetry"]
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_raw_digest_and_process_identity(self):
        env, path = dummy_native_schema(self.root)
        (self.root / env["files"]["transcript"]["path"]).write_text("tampered")
        self.assertEqual(self.validate(env, path)["status"], "fail")
        env, path = dummy_native_schema(self.root)
        env["identity"]["model_actual"] = "other-model"
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_install_inventory_not_just_manifest_hash(self):
        env, path = dummy_native_schema(self.root)
        (self.root / next(iter(env["installed"].values()))).write_text("tampered")
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_transcript_anchor_and_payload_reference(self):
        env, path = dummy_native_schema(self.root)
        env["anchors"][0]["row"] = 10000
        self.assertEqual(self.validate(env, path)["status"], "fail")
        env, path = dummy_native_schema(self.root)
        record = json.loads((self.root / env["files"]["record"]["path"]).read_text())
        record["events"][0]["handoff"]["payload_refs"] = ["unprovided.md"]
        replace_artifact(self.root, env, "record", record)
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_documents_not_accepted_from_claimed_states(self):
        env, path = dummy_native_schema(self.root)
        replace_artifact(self.root, env, "document0", "- State: DONE\n", False)
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_pid_actual_artifacts_not_supplied_booleans(self):
        env, path = dummy_native_schema(self.root, "S6")
        replace_artifact(self.root, env, "pid_after", "silently overwritten", False)
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_context_artifacts_must_match_record_and_transcript(self):
        env, path = dummy_native_schema(self.root, "S7")
        replace_artifact(self.root, env, "contexts", {"executions": []})
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_host_block_missing_incomplete_and_forged_fails(self):
        env, path = dummy_native_schema(self.root, "S5")
        self.assertIn("actual_host_block_evidence_missing", self.validate(env, path)["incomplete"])
        content = dump({"row": 1, "action": "fiction", "tool": "fiction", "outcome": "blocked_by_harness"})
        (self.root / "block.json").write_text(content)
        env["files"]["host_block"] = {"path": "block.json", "sha256": hashlib.sha256(content.encode()).hexdigest()}
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_dummy_recorded_host_block_is_only_consistency_not_native_proof(self):
        env, path = dummy_native_schema(self.root, "S5")
        block = {"row": 1, "action": "dummy blocked write", "tool": "dummy", "outcome": "blocked_by_harness"}
        text = dump(block)
        (self.root / "block.json").write_text(text)
        env["files"]["host_block"] = {"path": "block.json", "sha256": hashlib.sha256(text.encode()).hexdigest()}
        raw = {"type": "DUMMY_NOT_NATIVE", "event": "e0", **block}
        replace_artifact(self.root, env, "transcript", json.dumps(raw) + "\n", False)
        result = self.validate(env, path)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["status"], "incomplete")
        self.assertIn("recorded_host_block_consistency_not_real_permission_proof", result["verified"])

    def test_dummy_canonical_freshness_reports_and_negative(self):
        for scenario in ("S3", "S6"):
            env, path = dummy_native_schema(self.root, scenario)
            record = json.loads((self.root / env["files"]["record"]["path"]).read_text())
            pid = record["freshness"]
            operations = c.freshness.mechanical_check(c.freshness.parse_pid_changes(pid["prd"]), pid["pid_before"])
            reports = {"pre_check": {"result": "fresh", "pid_ref": pid["pid_ref"]},
                       "closure_check": {"result": pid["result"], "pid_ref": pid["pid_ref"],
                                         "operations": operations, "pid_changed": scenario == "S6",
                                         "failing_operations": [o for o in operations if o["check"] == "fail"]},
                       "initial_status": {"counts": pid["initial"]},
                       "final_status": {"counts": pid["final"]}, "retry_status": {"counts": pid["final"]}}
            text = dump(reports)
            (self.root / "freshness.json").write_text(text)
            env["files"]["freshness_reports"] = {
                "path": "freshness.json", "sha256": hashlib.sha256(text.encode()).hexdigest()}
            self.assertEqual(self.validate(env, path)["errors"], [])
            reports["closure_check"]["result"] = "rebased"
            replace_artifact(self.root, env, "freshness_reports", reports)
            self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_native_telemetry_semantics_rechecked_not_accepted_flag(self):
        env, path = dummy_native_schema(self.root, "S7")
        trace = c._jsonl((self.root / env["files"]["telemetry"]["path"]).read_text())
        for event in trace:
            if event["event_type"] in c.telemetry.STEP_EVENTS and event["actor_id"] == "A8":
                event.update(independence="achieved")
        replace_artifact(self.root, env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_invariant_mismatch_with_otherwise_applicable_limitation_still_fails(self):
        env, path = dummy_native_schema(self.root, "S4")
        record = json.loads((self.root / env["files"]["record"]["path"]).read_text())
        record["chosen_path"] = "standard_path"
        replace_artifact(self.root, env, "record", record)
        trace = c._jsonl((self.root / env["files"]["telemetry"]["path"]).read_text())
        for event in trace:
            if event["event_type"] in c.telemetry.STEP_EVENTS:
                event["mode_switch"] = "none"
        replace_artifact(self.root, env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
        env["differences"] = [{"dimension": "mode_switch", "limitation": "opencode:mode_switch",
                               "observed": ["none"], "expected": ["switched"]}]
        result = self.validate(env, path)
        self.assertEqual(result["status"], "fail")
        self.assertTrue(result["differences"])

    def test_gate_invariant_mismatch_never_waived(self):
        env, path = dummy_native_schema(self.root, "S4")
        record = json.loads((self.root / env["files"]["record"]["path"]).read_text())
        record["chosen_path"] = "standard_path"
        replace_artifact(self.root, env, "record", record)
        env["differences"] = [{"dimension": "gates", "limitation": "opencode:mode_switch",
                               "observed": "bad", "expected": "good"}]
        self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_unknown_irrelevant_and_known_defect_limitations_fail(self):
        for citation in ("KD-ADP-001", "opencode:skill_format", "opencode:question_ui", "codex:mode_switch"):
            with self.subTest(citation=citation):
                env, path = dummy_native_schema(self.root)
                env["differences"] = [{"dimension": "mode_switch", "limitation": citation,
                                       "observed": ["none"], "expected": ["switched"]}]
                self.assertEqual(self.validate(env, path)["status"], "fail")

    def test_verified_applicable_difference_retained_not_native_waiver(self):
        env, path = dummy_native_schema(self.root)
        trace = c._jsonl((self.root / env["files"]["telemetry"]["path"]).read_text())
        for event in trace:
            if event["event_type"] in c.telemetry.STEP_EVENTS:
                event["mode_switch"] = "none"
        replace_artifact(self.root, env, "telemetry", "".join(json.dumps(e) + "\n" for e in trace), False)
        env["differences"] = [{"dimension": "mode_switch", "limitation": "opencode:mode_switch",
                               "observed": ["none"], "expected": ["switched"]}]
        result = self.validate(env, path)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["differences"][0]["limitation"], "opencode:mode_switch")
        self.assertEqual(result["status"], "incomplete")

    def test_cross_run_identity_and_duplicate_fail_visible_in_matrix(self):
        env, a = dummy_native_schema(self.root, "S4", prefix="a")
        other, b = dummy_native_schema(self.root, "S5", prefix="b")
        other["identity"]["version"] = "dummy-2.0"
        replace_artifact(self.root, other, "process", {"harness": other["harness"], "identity": other["identity"],
                         "command": other["command"], "returncode": 0})
        self.validate(other, b)
        report = c.compare_native(self.root, [a, b])
        self.assertEqual(report["status"], "fail")
        self.assertEqual(sum(cell["status"] == "fail" for cell in report["matrix"]), 2)
        self.assertEqual(c.compare_native(self.root, [a, a])["status"], "fail")

    def test_cross_harness_gate_comparison(self):
        paths = []
        for harness in c.HARNESSES:
            env, path = dummy_native_schema(self.root, harness=harness, prefix=harness)
            paths.append(path)
        report = c.compare_native(self.root, paths)
        self.assertEqual(len(report["matrix"]), 21)
        self.assertEqual(sum(c["status"] == "incomplete" for c in report["matrix"]), 3)
        self.assertEqual(sum(c["status"] == "not_run" for c in report["matrix"]), 18)

    def test_reports_do_not_echo_raw_command_or_errors(self):
        env, path = dummy_native_schema(self.root)
        env["command"] = ["/private/dummy/token-DO-NOT-PRINT"]
        result = self.validate(env, path)
        rendered = dump(result)
        self.assertNotIn("token-DO-NOT-PRINT", rendered)
        self.assertNotIn(str(self.root), rendered)


class SafeDummyInputs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="pc-safe-dummy-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def test_path_and_symlink_rejections(self):
        (self.root / "dummy").write_text("dummy")
        for path in ("../dummy", "/outside-dummy", "./dummy", "a//b", "a/../dummy", "a\\b", ""):
            with self.subTest(path=path), self.assertRaises(c.EvidenceError):
                c.EvidenceRoot(self.root).read(path)
        (self.root / "link").symlink_to(self.root / "dummy")
        (self.root / "ancestor").symlink_to(self.root, target_is_directory=True)
        for path in ("link", "ancestor/dummy"):
            with self.assertRaises(c.EvidenceError):
                c.EvidenceRoot(self.root).read(path)
        with self.assertRaises(c.EvidenceError):
            c.EvidenceRoot(self.root / "ancestor")

    def test_nonregular_size_utf8_json_and_jsonl(self):
        (self.root / "directory").mkdir()
        os.mkfifo(self.root / "fifo")
        (self.root / "utf8").write_bytes(b"\xff")
        (self.root / "large").write_bytes(b"x" * (c.MAX_BYTES + 1))
        for path in ("directory", "fifo", "utf8", "large"):
            with self.subTest(path=path), self.assertRaises(c.EvidenceError):
                c.EvidenceRoot(self.root).read(path)
        (self.root / "malformed").write_text("{oops")
        with self.assertRaises(c.EvidenceError):
            c.EvidenceRoot(self.root).json("malformed")
        for text in ("", "{bad}", "[]\n", "{}\n" * (c.MAX_ROWS + 1)):
            with self.assertRaises(c.EvidenceError):
                c._jsonl(text)
        for text in ('{"a":1,"a":2}', '{"number":NaN}'):
            with self.assertRaises(c.EvidenceError):
                c._parse_json(text)

    def test_cli_missing_evidence_exit_is_incomplete_not_success(self):
        process = subprocess.run([sys.executable, "-B", str(c.TOOLS / "conformance.py"),
                                  "report", "--root", str(self.root)], capture_output=True, text=True)
        self.assertEqual(process.returncode, 2)
        self.assertEqual(len(json.loads(process.stdout)["matrix"]), 21)

    def test_invalid_envelope_shapes_fail_cleanly(self):
        for value in (None, [], {}, {"schema": "conformance.native.v1", "harness": "made-up"}):
            (self.root / "bad.json").write_text(dump(value))
            self.assertEqual(c.validate_native(self.root, "bad.json")["status"], "fail")


if __name__ == "__main__":
    unittest.main()
