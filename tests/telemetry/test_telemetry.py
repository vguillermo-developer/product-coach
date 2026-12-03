"""Tests for PRD-product-coach-v4-observability-01 (OBS-001..OBS-014, AC-OBS-001..AC-OBS-008).

The fixture under fixtures/report/.productcoach/telemetry/ holds three work items:
- PRD-fx-feature-01: standard path with two Code Reviewer (A8) rejections (one repeated failure, one
  reclassified to W4.4), two A8 steps in sequential_pack, an escape attributed to W5.2, a mode switch,
  a harness-blocked action, a mismatched mode, pending events persisted directly, and an explicit closure (W7);
- PRD-fx-increment-01: increment with a stakeholder override of the standard-path recommendation, a rebased
  freshness check, and a delegated closure (W8);
- PRD-fx-increment-02: open avoidable correction of PRD-fx-increment-01 with an escape pointing to it.

Run: python3 -m unittest discover -s tests -t .
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "report"
TOOL = ROOT / "tools" / "telemetry.py"
sys.path.insert(0, str(ROOT / "tools"))

import check_layout  # noqa: E402
import telemetry  # noqa: E402

SCHEMA = telemetry.Schema(ROOT)
FEATURE, INCREMENT, CORRECTION = "PRD-fx-feature-01", "PRD-fx-increment-01", "PRD-fx-increment-02"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)


def step_event(event_type: str, span: str, **extra) -> dict:
    event = {"event_type": event_type, "trace_id": "t-1", "span_id": span, "workflow_id": "W5", "step_id": "W5.1",
             "actor_id": "A5", "harness": "harness-a", "model_profile": "balanced", "model_tier": "high",
             "model_requested": "model-x", "model_actual": "model-x", "model_source": "default",
             "required_mode": "agent(code)", "execution_mode": "subagent", "independence": "not_required",
             "iteration": 1}
    if event_type == "step_end":
        event.update(outcome="completed", token_usage_source="estimated", total_tokens=10,
                     estimation_method="char_div_4")
    event.update(extra)
    return event


class FixtureCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(FIXTURE / ".productcoach", self.tmp / ".productcoach")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def path(self, work_id: str) -> Path:
        return telemetry.events_path(self.tmp, work_id)

    def rewrite(self, work_id: str, change) -> None:
        """Apply `change(events)` to the events of a work item (in place)."""
        events = [json.loads(line) for line in self.path(work_id).read_text().splitlines()]
        change(events)
        self.path(work_id).write_text("".join(json.dumps(e) + "\n" for e in events))

    @staticmethod
    def find(events: list[dict], event_type: str, span: str) -> dict:
        return next(e for e in events if e["event_type"] == event_type and e["span_id"] == span)

    def errors(self, work_id: str | None = None) -> list[str]:
        ids = [work_id] if work_id else telemetry.work_ids(self.tmp)
        return telemetry.validate(self.tmp, ids, SCHEMA)["errors"]


class SchemaTest(unittest.TestCase):
    """OBS-001, OBS-009, OBS-012, OBS-014: the schema is complete and matches the workflow vocabulary."""

    def test_schema_ready_with_all_event_types(self) -> None:
        data = telemetry.Repo(ROOT).schema("telemetry_event")
        self.assertEqual(data["status"], "ready")
        self.assertEqual(list(data["event_types"]), data["fields"]["event_type"]["values"])
        for event in ("freshness_check", "pid_sync", "closure", "correction"):
            self.assertIn(event, data["event_types"])
        self.assertNotIn("documentation", data["event_types"])
        workflow = telemetry.Repo(ROOT).schema("workflow")["telemetry_event_types"]
        self.assertEqual(sorted(workflow), sorted(data["event_types"]))
        for key in ("model_profile", "model_tier", "model_requested", "model_actual", "model_source",
                    "execution_mode", "independence"):
            self.assertIn(key, data["step_required_keys"])
        for key in ("event_id", "write_path", "execution_mode", "independence", "mode", "required_mode"):
            self.assertIn(key, data["fields"])

    def test_tool_is_stdlib_only(self) -> None:
        """OBS-005: tools/telemetry.py imports only the standard library and sibling tools."""
        text = TOOL.read_text()
        local = {"workflow_rules", "yaml_subset"}
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith(("import ", "from ")) and not stripped.startswith("from __future__"):
                module = stripped.split()[1].split(".")[0]
                self.assertTrue(module in local or module in sys.stdlib_module_names, module)


class ReportTest(unittest.TestCase):
    """AC-OBS-001, AC-OBS-007, AC-OBS-008: exact metrics for the fixture."""

    @classmethod
    def setUpClass(cls) -> None:
        result = run("report", "--all", "--format", "json", "--root", str(FIXTURE))
        assert result.returncode == 0, result.stderr
        cls.report = json.loads(result.stdout)

    def test_fixture_is_valid(self) -> None:
        result = run("validate", "--all", "--root", str(FIXTURE))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(json.loads(result.stdout)["events"], 64)

    def test_ac_obs_001_process_quality(self) -> None:
        groups = self.report["groups"]
        implementation = {k: v for k, v in groups["W5.1"].items() if k != "tokens"}
        self.assertEqual(implementation, {
            "runs": 3, "iterations": {"mean": 2.0, "p50": 2.0, "max": 3, "distribution": {"1": 1, "2": 1, "3": 1}},
            "handoffs_sent": 3, "first_pass_acceptance_rate": 0.0, "rejection_categories": {"code_defect": 2},
            "repeated_failure_rate": 0.5, "handoffs_received": 0, "rejection_rate": None, "escapes": 0,
            "rejections_attributed": 1})
        review = groups["W5.2"]
        self.assertEqual((review["handoffs_received"], review["rejection_rate"], review["escapes"],
                          review["first_pass_acceptance_rate"]), (3, 0.6667, 1, 1.0))
        self.assertEqual(groups["W4.4"]["rejections_attributed"], 1)  # reclassified W5.1 -> W4.4
        self.assertEqual(self.report["summary"]["limits_reached"], {"MAX_REVIEW_CYCLES": 1})
        self.assertEqual(self.report["summary"]["write_path"], {"direct": 2, "record": 62})

    def test_ac_obs_001_escapes_and_gate_signal(self) -> None:
        escapes = self.report["escapes_by_origin_step"]
        self.assertEqual(escapes["W5.2"], {"escapes": 1, "escape_rate": 0.3333, "rejection_rate": 0.6667,
                                           "not_filtering": False})
        self.assertEqual(escapes["W8.5"], {"escapes": 1, "escape_rate": 1.0, "rejection_rate": 0.0,
                                           "not_filtering": True})
        self.assertEqual([k for k, v in escapes.items() if v["not_filtering"]], ["W8.5"])

    def test_ac_obs_001_tokens(self) -> None:
        tokens = self.report["tokens"]
        self.assertEqual(tokens["total"]["known_total_tokens"], 10200)
        self.assertEqual(tokens["total"]["share"], {"native": 0.7895, "estimated": 0.1579, "unavailable": 0.0526})
        self.assertFalse(tokens["total"]["complete"])  # one unavailable span is never counted as 0
        self.assertEqual(tokens["by_actor"]["A8"]["native"]["total_tokens"], 500)
        self.assertEqual(tokens["by_actor"]["A8"]["estimated"]["total_tokens"], 1200)
        self.assertEqual(tokens["by_step"]["W5.1"]["unavailable"], {"spans": 1})
        self.assertEqual(tokens["by_workflow"]["W8"]["known_total_tokens"], 4000)

    def test_ac_obs_001_mode_and_increment_health(self) -> None:
        modes = self.report["mode_health"]
        self.assertEqual(modes["mode_switches"], {"total": 1, "by_step": {"W5.1": 1}, "by_harness": {"harness-a": 1}})
        self.assertEqual(modes["permission_blocked"]["by_step"], {"W6.1": 1})
        self.assertEqual(modes["mode_mismatches"], {"total": 1, "by_step": {"W6.1": 1}, "spans_with_mode": 5,
                                                    "spans_without_mode": 14})
        inc = self.report["increment_health"]
        self.assertEqual((inc["path_decisions"], inc["recommendation_rate"], inc["stakeholder_overrides"]),
                         (2, 0.5, 1))
        self.assertEqual(inc["freshness_results"]["pre_implementation"], {"fresh": 0, "rebased": 1, "conflict": 0})
        self.assertEqual(inc["corrections_of_closed_increments"],
                         {"total": 1, "by_correction_class": {"avoidable": 1, "new_information": 0}})
        self.assertEqual(inc["escapes"], 1)

    def test_model_comparison(self) -> None:
        models = self.report["model_comparison"]
        self.assertEqual(models["model_requested_mismatch"]["harness-b"], {"spans": 1, "mismatched": 1, "rate": 1.0})
        self.assertEqual(models["model_requested_mismatch"]["harness-a"]["rate"], 0.0)
        self.assertEqual(sorted(models["by_profile"]), ["balanced", "budget"])
        self.assertEqual(list(models["by_profile"]["budget"]["by_actor_model"]), ["A8 / model-z"])
        by_profile = json.loads(run("report", "--all", "--by", "profile", "--format", "json", "--root",
                                    str(FIXTURE)).stdout)
        self.assertEqual(by_profile["groups"]["budget"]["runs"], 1)

    def test_ac_obs_007_efficacy(self) -> None:
        eff = self.report["efficacy"]
        self.assertEqual(eff["first_pass_delivery_acceptance"]["explicit"]["rate"], 1.0)
        self.assertEqual(eff["first_pass_delivery_acceptance"]["delegated"],
                         {"closed": 1, "accepted_first_pass": 0, "rate": 0.0,
                          "corrected": {"avoidable": 1, "new_information": 0}, "stakeholder_rejected_in_w7": 0})
        self.assertEqual(eff["stakeholder_correction_count"]["by_correction_class"],
                         {"avoidable": 1, "new_information": 0})
        self.assertEqual(eff["stakeholder_correction_count"]["by_acceptance_basis"]["delegated"]["avoidable"], 1)
        self.assertEqual(eff["stakeholder_correction_count"]["by_acceptance_basis"]["explicit"]["total"], 0)
        self.assertEqual(eff["post_done_defects"], {"explicit": {"escapes": 0, "avoidable_corrections": 0, "total": 0},
                                                    "delegated": {"escapes": 1, "avoidable_corrections": 1,
                                                                  "total": 2}})
        per_basis = eff["tokens_per_accepted_change"]["by_acceptance_basis"]
        self.assertEqual(per_basis["explicit"], {"work_items": 1, "known_total_tokens": 6200, "mean": 6200.0,
                                                 "complete": False})
        self.assertEqual(per_basis["delegated"], {"work_items": 1, "known_total_tokens": 4000, "mean": 4000.0,
                                                  "complete": True})
        self.assertEqual(eff["tokens_per_accepted_change"]["by_work_item"][INCREMENT]["correction_tokens"],
                         {"avoidable": 1000, "new_information": 0})
        rework = eff["rework_tokens"]
        self.assertEqual(rework["retries_after_rejection"], {"spans": 4, "known_total_tokens": 1500,
                                                             "complete": False})
        self.assertEqual(rework["correction_work_items"]["avoidable"],
                         {"work_items": 1, "known_total_tokens": 1000, "complete": True})
        self.assertEqual(rework["known_total_tokens"], 2500)

    def test_ac_obs_008_sequential_pack_not_achieved(self) -> None:
        execution = self.report["execution_health"]
        self.assertEqual(execution["independence_not_achieved"]["A8"], {"spans": 4, "not_achieved": 2, "rate": 0.5})
        self.assertEqual(execution["independence_not_achieved"]["A7"], {"spans": 2, "not_achieved": 0, "rate": 0.0})
        self.assertEqual(execution["execution_mode"]["by_actor"]["A8"], {"sequential_pack": 2, "subagent": 2})
        self.assertEqual(execution["execution_mode"]["by_harness"]["harness-b"], {"subagent": 1})

    def test_ac_obs_003_deterministic(self) -> None:
        for fmt in ("json", "md"):
            first = run("report", "--all", "--format", fmt, "--root", str(FIXTURE))
            second = run("report", "--all", "--format", fmt, "--root", str(FIXTURE))
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(first.stdout, second.stdout)

    def test_markdown_names(self) -> None:
        """Actors, workflows, steps, and limits are shown as Name (code)."""
        text = run("report", "--all", "--root", str(FIXTURE)).stdout
        for needle in ("Story review (`W5.2`)", "Code Reviewer (`A8`)", "Code review cycles (`MAX_REVIEW_CYCLES`)",
                       "Increment (`W8`) health"):
            self.assertIn(needle, text)
        by_workflow = run("report", "--all", "--by", "workflow", "--root", str(FIXTURE)).stdout
        self.assertIn("| Implementation (`W5`) |", by_workflow)

    def test_single_work_item(self) -> None:
        rep = json.loads(run("report", "--work-id", FEATURE, "--format", "json", "--root", str(FIXTURE)).stdout)
        self.assertEqual(rep["summary"]["work_items"], [FEATURE])
        self.assertEqual(rep["summary"]["events"], 36)


    def test_escapes_are_attributed_in_every_grouping(self) -> None:
        by_step = json.loads(run("report", "--all", "--format", "json", "--root", str(FIXTURE)).stdout)
        step_total = sum(g["escapes"] for g in by_step["groups"].values())
        by_workflow = json.loads(run("report", "--all", "--by", "workflow", "--format", "json", "--root",
                                     str(FIXTURE)).stdout)
        self.assertEqual(sum(g["escapes"] for g in by_workflow["groups"].values()), step_total)
        for by in ("actor", "profile"):
            rep = json.loads(run("report", "--all", "--by", by, "--format", "json", "--root", str(FIXTURE)).stdout)
            self.assertEqual(sum(g["escapes"] for g in rep["groups"].values())
                             + rep["summary"]["escapes_unattributed_in_groups"], step_total, by)

    def test_single_work_item_efficacy_sees_other_work_items(self) -> None:
        full = json.loads(run("report", "--all", "--format", "json", "--root", str(FIXTURE)).stdout)["efficacy"]
        one = json.loads(run("report", "--work-id", INCREMENT, "--format", "json", "--root",
                             str(FIXTURE)).stdout)["efficacy"]
        self.assertEqual(one["first_pass_delivery_acceptance"]["delegated"],
                         full["first_pass_delivery_acceptance"]["delegated"])
        self.assertEqual(one["post_done_defects"]["delegated"], full["post_done_defects"]["delegated"])


class ValidateTest(FixtureCase):
    """AC-OBS-002, AC-OBS-006, OBS-006, OBS-011."""

    def assertError(self, needle: str, work_id: str = FEATURE) -> None:
        errors = self.errors(work_id)
        self.assertTrue(any(needle in e for e in errors), errors)

    def test_valid_fixture(self) -> None:
        self.assertEqual(self.errors(), [])

    def test_ac_obs_002_rejection_without_feedback(self) -> None:
        self.rewrite(FEATURE, lambda ev: self.find(ev, "handoff", "h1").update(feedback_complete=False))
        self.assertError("rejected handoff without complete feedback")
        self.rewrite(FEATURE, lambda ev: self.find(ev, "handoff", "h1").pop("feedback_complete"))
        self.assertError("rejected handoff without complete feedback")

    def test_ac_obs_002_unknown_parent(self) -> None:
        self.rewrite(FEATURE, lambda ev: self.find(ev, "step_start", "s4").update(parent_span_id="nope"))
        self.assertError("unknown parent span nope")

    def test_ac_obs_002_invalid_enum(self) -> None:
        self.rewrite(FEATURE, lambda ev: self.find(ev, "step_start", "s3").update(execution_mode="parallel"))
        self.assertError("'execution_mode' value 'parallel' not in")
        result = run("validate", "--work-id", FEATURE, "--root", str(self.tmp))
        self.assertEqual(result.returncode, 1)

    def test_independence_consistent_with_execution(self) -> None:
        achieved = step_event("step_start", "s1", execution_mode="sequential_pack", independence="achieved")
        self.assertIn("independence=achieved requires execution_mode=subagent", SCHEMA.validate_event(
            {**achieved, "schema": "telemetry_event.v1", "ts": "2026-11-20T10:00:00Z", "event_id": "e" * 32,
             "work_id": "PRD-new-01", "write_path": "record"}))
        reviewer = step_event("step_start", "s2", workflow_id="W5", step_id="W5.2", actor_id="A8",
                              required_mode="plan", execution_mode="sequential_pack", independence="not_required")
        errors = SCHEMA.validate_event({**reviewer, "schema": "telemetry_event.v1", "ts": "2026-11-20T10:00:00Z",
                                        "event_id": "f" * 32, "work_id": "PRD-new-01", "write_path": "record"})
        self.assertTrue(any("requires independence" in e for e in errors), errors)

    def test_ac_obs_006_step_start_without_step_end(self) -> None:
        self.rewrite(FEATURE, lambda ev: ev.remove(self.find(ev, "step_end", "s11")))
        self.assertError("loss: step_start without step_end (span s11, W7.3, A2)")

    def test_ac_obs_006_unpersisted_pending_events(self) -> None:
        def drop(events):
            handoff = self.find(events, "handoff", "h4")
            events.remove(next(e for e in events if e["event_id"] == handoff["pending_event_ids"][1]))
        self.rewrite(FEATURE, drop)
        errors = self.errors(FEATURE)
        self.assertTrue(any("loss: pending event t-feature-01-" in e and "never persisted" in e for e in errors),
                        errors)

    def test_orphan_handoff(self) -> None:
        self.rewrite(FEATURE, lambda ev: self.find(ev, "handoff", "h5").update(sender_span_id="ghost"))
        self.assertError("loss: handoff ho-fx-feature-W6-W7-1 without sender span")

    def test_duplicate_event_id_and_direct_writes(self) -> None:
        def duplicate(events):
            copy = dict(self.find(events, "escape", "e1"), span_id="e2", write_path="direct")
            events.append(copy)
        self.rewrite(FEATURE, duplicate)
        self.assertError("duplicate event_id")

    def test_direct_write_validated_like_record(self) -> None:
        self.rewrite(FEATURE, lambda ev: self.find(ev, "step_end", "s7").update(total_tokens=0))
        self.assertError("'total_tokens' must be >= 1")

    def test_truncated_line(self) -> None:
        with open(self.path(CORRECTION), "a") as handle:
            handle.write('{"schema": "telemetry_event.v1", "event_ty')
        self.assertError("invalid JSON line", CORRECTION)


class RecordTest(FixtureCase):
    """OBS-010, AC-OBS-005: validated, locked appends with unique event ids."""

    def test_record_assigns_fields(self) -> None:
        result = run("record", "--work-id", "PRD-new-01", "--root", str(self.tmp),
                     "--event", json.dumps(step_event("step_start", "s1")))
        self.assertEqual(result.returncode, 0, result.stdout)
        (event,) = [json.loads(line) for line in self.path("PRD-new-01").read_text().splitlines()]
        self.assertEqual(event["write_path"], "record")
        self.assertEqual(event["work_id"], "PRD-new-01")
        self.assertRegex(event["event_id"], r"^[0-9a-f]{32}$")
        self.assertRegex(event["ts"], SCHEMA.common["ts"]["pattern"])

    def test_record_rejects_invalid_event(self) -> None:
        bad = step_event("step_end", "s1", total_tokens=0)
        result = run("record", "--work-id", "PRD-new-01", "--root", str(self.tmp), "--event", json.dumps(bad))
        self.assertEqual(result.returncode, 1)
        self.assertIn("total_tokens", result.stdout)
        self.assertFalse(self.path("PRD-new-01").exists())
        missing = step_event("step_end", "s1", token_usage_source="native")
        missing.pop("total_tokens")
        missing.pop("estimation_method")
        errors = telemetry.record(self.tmp, "PRD-new-01", missing, SCHEMA)["errors"]
        self.assertTrue(any("never 0" in e for e in errors), errors)

    def test_record_persists_pending_events_idempotently(self) -> None:
        start = step_event("step_start", "s1", event_id="pending-1", ts="2026-11-20T10:00:00Z")
        first = telemetry.record(self.tmp, "PRD-new-01", [start], SCHEMA)
        again = telemetry.record(self.tmp, "PRD-new-01", [start], SCHEMA)
        self.assertEqual((first["recorded"], again["skipped"]), (["pending-1"], ["pending-1"]))
        changed = telemetry.record(self.tmp, "PRD-new-01", [dict(start, iteration=2)], SCHEMA)
        self.assertTrue(changed["errors"])
        self.assertEqual(len(self.path("PRD-new-01").read_text().splitlines()), 1)

    def test_record_never_extends_a_truncated_line(self) -> None:
        path = self.path("PRD-new-01")
        path.parent.mkdir(parents=True)
        path.write_text('{"truncated": ')
        telemetry.record(self.tmp, "PRD-new-01", step_event("step_start", "s1"), SCHEMA)
        lines = path.read_text().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[1])["span_id"], "s1")

    def test_ac_obs_005_concurrent_record(self) -> None:
        worker = (
            "import json, sys\n"
            f"sys.path.insert(0, {str(ROOT / 'tools')!r})\n"
            "import telemetry\n"
            "from pathlib import Path\n"
            "schema = telemetry.Schema()\n"
            "root, proc = Path(sys.argv[1]), sys.argv[2]\n"
            f"base = {json.dumps(step_event('step_start', 'x'))}\n"
            "for i in range(100):\n"
            "    for kind in ('step_start', 'step_end'):\n"
            "        event = dict(base, event_type=kind, span_id=f'{proc}-{i}', trace_id='t-concurrent')\n"
            "        if kind == 'step_end':\n"
            "            event.update(outcome='completed', token_usage_source='unavailable')\n"
            "        result = telemetry.record(root, 'PRD-concurrent-01', event, schema)\n"
            "        assert not result['errors'], result\n"
        )
        procs = [subprocess.Popen([sys.executable, "-c", worker, str(self.tmp), name]) for name in ("p1", "p2")]
        self.assertEqual([p.wait(timeout=300) for p in procs], [0, 0])
        lines = self.path("PRD-concurrent-01").read_text().split("\n")
        self.assertEqual(lines[-1], "")
        events = [json.loads(line) for line in lines[:-1]]
        self.assertEqual(len(events), 400)
        for event in events:
            self.assertEqual(SCHEMA.validate_event(event, "PRD-concurrent-01"), [])
        self.assertEqual(len({e["event_id"] for e in events}), 400)
        self.assertEqual(self.errors("PRD-concurrent-01"), [])


class LayoutTest(unittest.TestCase):
    """AC-OBS-004: shared canonical path/removed-term policy, with native discovery only."""

    def test_runtime_files_clean(self) -> None:
        rep = check_layout.Report()
        check_layout.check_forbidden_terms(ROOT, rep)
        self.assertEqual([], rep.errors)
        self.assertFalse((ROOT / ".productcoach/tools/token_meter.py").exists())
        self.assertEqual(sorted((ROOT / ".productcoach/metrics").glob("*.template.*")), [])

    def test_checker_flags_seeded_reference(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        (tmp / "skills/demo").mkdir(parents=True)
        (tmp / "skills/demo/SKILL.md").write_text("Run python3 .productcoach/tools/token_meter.py finalize.\n"
                                                  "Global path ~/.codex/skills.\n")
        rep = check_layout.Report()
        check_layout.check_forbidden_terms(tmp, rep)
        self.assertEqual(len(rep.errors), 2, rep.errors)
        (tmp / ".productcoach/tools").mkdir(parents=True)
        (tmp / ".productcoach/tools/token_meter.py").write_text("")
        rep = check_layout.Report()
        check_layout.check_telemetry(tmp, rep)
        self.assertTrue(any("token_meter.py" in e for e in rep.errors), rep.errors)

    def policy_errors(self, relative: str, text: str) -> list[str]:
        """Exercise the actual shared file scanner, not a duplicate path rule."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            rep = check_layout.Report()
            check_layout.check_forbidden_terms(root, rep)
            return rep.errors

    def test_native_codex_agent_discovery_only_is_allowed(self) -> None:
        references = ("~/.codex/agents", "~/.codex/agents/reviewer.toml", "~/.codex/agents/*.toml")
        wrappers = (("", ""), ("'", "'"), ('"', '"'), ("`", "`"), ("(", ")"),
                    ("[", "]"), ("{", "}"), ('("', '")'), ("[`", "`]"))
        for reference in (opening + path + closing + punctuation
                          for path in references for opening, closing in wrappers
                          for punctuation in ("", ".", ",", ";", ":", "!", "?")):
            for relative in ("adapters/codex/capabilities.yaml", "adapters/codex/native.md"):
                with self.subTest(reference=reference, relative=relative):
                    self.assertEqual([], self.policy_errors(relative, f"Native discovery: {reference}\n"))

    @staticmethod
    def residual_native_reference_cases() -> list[str]:
        """Independent review failures plus the whole URI/continued-token class."""
        cases = [
            "https://example.com/(~/.codex/agents)",
            "https://example.com/[~/.codex/agents]",
            "https://example.com/(~/.codex/agents/reviewer.toml)",
            '"~/.codex/agents"/../metrics',
            "'~/.codex/agents/reviewer.toml'/../../metrics",
        ]
        for reference in ("~/.codex/agents", "~/.codex/agents/reviewer.toml", "~/.codex/agents/*.toml"):
            for opening, closing in (("'", "'"), ('"', '"'), ("`", "`"), ("(", ")"),
                                     ("[", "]"), ("{", "}"), ('("', '")'), ("[`", "`]")):
                wrapped = opening + reference + closing
                cases.extend((
                    "https://example.com/" + wrapped,
                    wrapped + "/../metrics",
                    wrapped + "/../../metrics",
                    wrapped + "\\..\\metrics",
                    wrapped + ".legacy",
                    wrapped + "suffix",
                    "prefix" + wrapped,
                    wrapped + "/../metrics.",
                ))
            cases.extend((
                "http://example.com/(" + reference + ")",
                "file://example.com/[" + reference + "]",
                "https://example.com/?path=[" + reference + "]",
                "https://example.com/#(" + reference + ")",
                "(https://example.com/[" + reference + "])",
                '"https://example.com/(' + reference + ')"',
                "`https://example.com/[" + reference + "]`",
                "[" + reference + "](https://example.com)",
                "'" + reference + "\"/../metrics",
            ))
        return list(dict.fromkeys(cases))

    def test_uri_wrappers_and_post_delimiter_continuations_stay_forbidden(self) -> None:
        for reference in self.residual_native_reference_cases():
            for relative in ("adapters/codex/probe.yaml", "core/probe.md", "adapters/opencode/probe.yaml"):
                with self.subTest(reference=reference, relative=relative):
                    errors = self.policy_errors(relative, reference + "\n")
                    self.assertEqual(1, len(errors), errors)
                    self.assertIn("harness-specific path", errors[0])

    def test_quoted_payload_must_be_exact_and_mixed_lines_keep_all_checks(self) -> None:
        for reference in ('"(~/.codex/agents)"', "'[~/.codex/agents/reviewer.toml]'",
                          "`{~/.codex/agents/*.toml}`", '"~/.codex/agents."',
                          "'~/.codex/agents/reviewer.toml,'", "``~/.codex/agents``",
                          "~/.codex/agents.."):
            with self.subTest(reference=reference):
                self.assertEqual(1, len(self.policy_errors("adapters/codex/native.md", reference + "\n")))
        for reference in self.residual_native_reference_cases()[:5]:
            errors = self.policy_errors("adapters/codex/native.md", f"~/.codex/agents {reference} token_meter\n")
            self.assertEqual(2, len(errors), errors)
        errors = self.policy_errors("adapters/codex/native.md", "~/.codex/agents/token_meter.toml\n")
        self.assertEqual(1, len(errors), errors)
        self.assertIn("v3 token meter", errors[0])

    def test_native_path_is_still_forbidden_outside_codex_adapter(self) -> None:
        for relative in ("core/example.md", "skills/demo/SKILL.md", "agents/example.md",
                         "workflows/example.md", "standards/example.md", "tools/example.py",
                         "SKILL.md", "adapters/copilot/capabilities.yaml", "adapters/opencode/native.md",
                         "adapters/codex-lookalike/native.md"):
            with self.subTest(relative=relative):
                errors = self.policy_errors(relative, "Native reference ~/.codex/agents/*.toml\n")
                self.assertEqual(1, len(errors), errors)
                self.assertIn("harness-specific path", errors[0])

    def test_codex_legacy_prefix_and_suffix_lookalikes_stay_forbidden(self) -> None:
        for reference in ("~/.codex", "~/.codex/skills", "~/.codex/metrics", "~/.codex/tools/token.py",
                          "~/.codex/agentsx", "~/.codex/agents-old", "~/.codex/agents.toml",
                          "~/.codex/agents/../skills", "~/.codex/agents/reviewer.py",
                          "~/.codex/agents/reviewer.toml.backup", "~/.codex/agents/reviewer.toml/other",
                          "~/.codex/agents/nested/reviewer.toml", "~/.CODEX/agents",
                          "prefix~/.codex/agents", "./~/.codex/agents", "~~/.codex/agents",
                          "$~/.codex/agents", "@~/.codex/agents", "file:~/.codex/agents",
                          "~/.codex/agents:legacy", "~/.codex/agents/*.toml-extra",
                          "https://example.com/~/.codex/agents"):
            with self.subTest(reference=reference):
                errors = self.policy_errors("adapters/codex/capabilities.yaml", reference + "\n")
                self.assertEqual(1, len(errors), errors)
                self.assertIn("harness-specific path", errors[0])

    def test_native_exception_cannot_hide_mixed_line_legacy_or_removed_terms(self) -> None:
        for removed in ("lite", "full flow", "change-contract", "flow-selection", "build-vs-buy",
                        "library-evaluation-gate", "normalizar-entrada", "internal-skills/old",
                        "token_meter"):
            with self.subTest(removed=removed):
                errors = self.policy_errors("adapters/codex/native.md", f"~/.codex/agents and {removed}\n")
                self.assertEqual(1, len(errors), errors)
                self.assertIn("forbidden term", errors[0])
        for text in ("~/.codex/agents and ~/.codex/skills", "~/.codex/skills then ~/.codex/agents",
                     "~/.codex/agents/*.toml plus ~/.codex/metrics"):
            self.assertEqual(1, len(self.policy_errors("adapters/codex/native.md", text + "\n")))
        errors = self.policy_errors("adapters/codex/native.md", "~/.codex/agents and ~/.codex/skills token_meter\n")
        self.assertEqual(2, len(errors), errors)

    def test_gitignore(self) -> None:
        self.assertIn(".productcoach/telemetry/", (ROOT / ".gitignore").read_text().splitlines())


if __name__ == "__main__":
    unittest.main()
