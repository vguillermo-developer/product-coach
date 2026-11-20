"""Tests for PRD-product-coach-v4-workflows-handoffs-01 (AC-WF-001..006).

Run: python3 -m unittest discover -s tests -t .
"""

from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
WALKTHROUGHS = sorted((FIXTURES / "walkthroughs").glob("*.json"))
sys.path.insert(0, str(ROOT / "tools"))

import workflow_rules as wr  # noqa: E402
from yaml_subset import load_frontmatter, loads  # noqa: E402

COPY_IGNORE = shutil.ignore_patterns(".git", ".idea", ".productcoach", "handoffs", "roster", "__pycache__")
REPO = wr.Repo(ROOT)


def load(name: str):
    return json.loads((FIXTURES / name).read_text())


def run_checker(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(root / "tools/check_layout.py"), "--root", str(root)],
                          capture_output=True, text=True)


def feedback(**overrides) -> dict:
    fb = {
        "failed_criteria": ["AC-1"],
        "evidence": [{"ref": "tests/test_x.py::test_a", "observation": "fails"}],
        "required_change": "make AC-1 pass",
        "prior_attempts": [],
        "rejection_category": "code_defect",
        "detected_in_step": "W6.1",
        "suspected_origin_step": "W6.1",
        "self_check_result": {"status": "own_step_at_fault", "notes": "checked"},
    }
    fb.update(overrides)
    return fb


def handoff(**overrides) -> dict:
    ho = {
        "handoff_id": "ho-1", "trace_id": "PRD-x-01", "from_workflow": "W5", "to_workflow": "W6",
        "sender": "A2", "receiver": "A6", "payload_refs": ["docs/x.md"], "expected_outputs": ["report"],
        "attempt": 1, "result": "accepted",
    }
    ho.update(overrides)
    return ho


class SchemaTest(unittest.TestCase):
    """AC-WF-001 (schemas) and the rules of each shared contract."""

    def test_schemas_parse_and_are_ready(self) -> None:
        for name in wr.DATA_SCHEMAS:
            schema = REPO.schema(name)
            self.assertEqual(schema["status"], "ready", name)
            self.assertTrue(set(schema["required_keys"]) <= set(schema["fields"]), name)

    def test_handoff_example_in_schema_is_valid(self) -> None:
        example = loads(REPO.schema("handoff")["example"])
        self.assertEqual(wr.validate("handoff", example, REPO), [])

    def test_wf_004_rejection_requires_feedback(self) -> None:
        errors = wr.validate("handoff", handoff(result="rejected"), REPO)
        self.assertTrue(any("'rejection_feedback' required" in e for e in errors), errors)

    def test_wf_004_incomplete_feedback_is_invalid(self) -> None:
        fb = feedback()
        del fb["self_check_result"]
        errors = wr.validate("handoff", handoff(result="rejected", rejection_feedback=fb), REPO)
        self.assertTrue(any("self_check_result" in e for e in errors), errors)
        self.assertTrue(wr.validate("rejection_feedback", feedback(failed_criteria=[]), REPO))
        self.assertTrue(wr.validate("rejection_feedback", feedback(rejection_category="unknown"), REPO))

    def test_feedback_forbidden_on_accept(self) -> None:
        errors = wr.validate("handoff", handoff(rejection_feedback=feedback()), REPO)
        self.assertTrue(any("not allowed" in e for e in errors), errors)

    def test_wf_005_retry_requires_change_rationale(self) -> None:
        errors = wr.validate("handoff", handoff(attempt=2), REPO)
        self.assertTrue(any("change_rationale" in e for e in errors), errors)
        self.assertEqual(wr.validate("handoff", handoff(attempt=2, change_rationale="fixed AC-1"), REPO), [])

    def test_other_category_requires_description(self) -> None:
        self.assertTrue(wr.validate("rejection_feedback", feedback(rejection_category="other"), REPO))
        self.assertEqual(wr.validate("rejection_feedback", feedback(rejection_category="other", category_description="x"), REPO), [])

    def test_participants_are_enforced(self) -> None:
        errors = wr.validate("handoff", handoff(sender="A3"), REPO)
        self.assertTrue(any("not a participant of W5" in e for e in errors), errors)

    def test_origin_attribution_needs_self_check_and_evidence(self) -> None:
        blamed = feedback(suspected_origin_step="W5.1")
        self.assertEqual(wr.effective_origin(blamed), "W6.1")
        blamed["self_check_result"]["status"] = "own_step_ruled_out"
        self.assertEqual(wr.effective_origin(blamed), "W6.1")
        blamed["evidence"].append({"ref": "src/x.py:10", "observation": "wrong branch", "origin_step": "W5.1"})
        self.assertEqual(wr.effective_origin(blamed), "W5.1")

    def test_stakeholder_brief_gate(self) -> None:
        brief = {"brief_id": "b1", "intake_packet_id": "i1", "problem": "p", "desired_outcome": "o", "actors": ["user"],
                 "scope_in": ["s"], "scope_out": [], "acceptance_hints": [], "constraints": [], "visual_slice": False,
                 "open_risks": [], "assumptions_accepted_by_stakeholder": [], "brief_completeness_score": 0.9,
                 "scope_freeze_status": "frozen", "critical_unknowns": []}
        self.assertEqual(wr.validate("stakeholder_brief", brief, REPO), [])
        self.assertEqual(wr.brief_gate(brief), (True, []))
        for change in ({"brief_completeness_score": 0.8}, {"scope_freeze_status": "draft"}, {"critical_unknowns": ["actor"]}):
            self.assertFalse(wr.brief_gate({**brief, **change})[0], change)
        self.assertTrue(wr.validate("stakeholder_brief", {**brief, "visual_slice": True}, REPO))

    def test_wf_007_wf_009_story_plan(self) -> None:
        def story(sid, group, boundaries, deps=(), planner="mandatory"):
            return {"story_id": sid, "prd_ref": "PRD-x-01", "requirement_refs": ["REQ-1"], "description": "d",
                    "owner_role": "A5", "boundaries": list(boundaries), "depends_on": list(deps), "parallel_group": group,
                    "standards_refs": [], "acceptance_criteria": [{"id": "AC-1", "criterion": "c", "verification": "pytest"}],
                    "local_planner": planner}
        plan = [story("S0", "foundation", ["src/core.py"], planner="optional"),
                story("S1", "g1", ["src/a.py"], ["S0"]), story("S2", "g1", ["src/b.py"], ["S0"])]
        self.assertEqual(wr.check_plan(plan, REPO), [])
        overlap = copy.deepcopy(plan)
        overlap[2]["boundaries"] = ["src/a.py"]
        self.assertTrue(any("ST-001" in e for e in wr.check_plan(overlap, REPO)))
        cycle = copy.deepcopy(plan)
        cycle[1]["depends_on"] = ["S2"]
        cycle[2]["depends_on"] = ["S1"]
        self.assertTrue(any("cycle" in e for e in wr.check_plan(cycle, REPO)))
        nested = copy.deepcopy(plan)
        nested[1]["boundaries"] = ["src/export/"]
        nested[2]["boundaries"] = ["src/export/csv.py"]
        self.assertTrue(any("ST-001" in e for e in wr.check_plan(nested, REPO)), "directory prefix overlap")
        no_planner = copy.deepcopy(plan)
        no_planner[1]["local_planner"] = "optional"
        self.assertTrue(any("ST-003" in e for e in wr.check_plan(no_planner, REPO)))
        no_ac = copy.deepcopy(plan)
        no_ac[1]["acceptance_criteria"] = []
        self.assertTrue(wr.check_plan(no_ac, REPO))


class YamlSubsetTest(unittest.TestCase):
    def test_quotes_and_comments(self) -> None:
        from yaml_subset import YamlSubsetError
        self.assertEqual(loads("a: 'it''s'\nb: don't stop # note\nc: [x, 'y, z']\nd: '^W\\.[0-9]$'"),
                         {"a": "it's", "b": "don't stop", "c": ["x", "y, z"], "d": "^W\\.[0-9]$"})
        with self.assertRaises(YamlSubsetError):
            loads('p: "^W\\\\."')

    def test_repo_yaml_parses(self) -> None:
        for path in sorted((ROOT / "core/schemas").glob("*.yaml")):
            self.assertIsInstance(loads(path.read_text()), dict, path.name)


class VoteTest(unittest.TestCase):
    """WF-006: W3 sets READY or returns consolidated feedback; weights recorded only (Q-WF-002)."""

    def record(self, ux="approve", visual=False, iteration=1, **overrides) -> dict:
        votes = [{"voter": "A2", "role": "PO", "vote": "approve", "rationale": "r", "weight": 1},
                 {"voter": "A3", "role": "UX", "vote": ux, "rationale": "r", "weight": 1},
                 {"voter": "A4", "role": "TL", "vote": "approve", "rationale": "r", "weight": 2}]
        if ux == "reject":
            votes[1]["rejection_feedback"] = feedback(rejection_category="ux_gap", detected_in_step="W3.1", suspected_origin_step="W3.1")
        computed = wr.consolidate_votes({"committee": "readiness", "votes": votes, "visual_slice": visual, "iteration": iteration}, REPO)
        rec = {"vote_record_id": "v1", "work_id": "PRD-x-01", "committee": "readiness", "iteration": iteration,
               "visual_slice": visual, "votes": votes, "weighted_result": computed["weighted_result"],
               "unanimity_result": computed["unanimity_result"], "decision": computed["decision"]}
        if computed["unanimity_result"] == "fail":
            rec["consolidated_feedback"] = feedback(rejection_category="ux_gap", detected_in_step="W3.2", suspected_origin_step="W3.2")
        rec.update(overrides)
        return rec

    def test_unanimity_sets_ready(self) -> None:
        rec = self.record()
        self.assertEqual((rec["weighted_result"], rec["decision"]), ("4/4", "READY"))
        self.assertEqual(wr.validate("vote", rec, REPO), [])

    def test_dissent_returns_to_refine_with_feedback(self) -> None:
        rec = self.record(ux="reject")
        self.assertEqual((rec["weighted_result"], rec["unanimity_result"], rec["decision"]), ("3/4", "fail", "TO REFINE"))
        self.assertEqual(wr.validate("vote", rec, REPO), [])
        del rec["consolidated_feedback"]
        self.assertTrue(wr.validate("vote", rec, REPO))

    def test_weights_never_decide(self) -> None:
        rec = self.record(ux="reject", decision="READY")
        self.assertTrue(any("VO-004" in e for e in wr.validate("vote", rec, REPO)))

    def test_ux_cannot_be_na_for_visual_slice(self) -> None:
        self.assertEqual(wr.validate("vote", self.record(ux="n/a"), REPO), [])
        self.assertTrue(any("VO-002" in e for e in wr.validate("vote", self.record(ux="n/a", visual=True), REPO)))

    def test_last_iteration_escalates_dissent(self) -> None:
        rec = self.record(ux="reject", iteration=REPO.limits["MAX_VOTE_ITERATIONS"])
        self.assertTrue(wr.consolidate_votes(rec, REPO)["escalate_dissent"])
        self.assertTrue(wr.validate("vote", self.record(iteration=REPO.limits["MAX_VOTE_ITERATIONS"] + 1), REPO))


class WalkthroughTest(unittest.TestCase):
    """AC-WF-002 and AC-WF-003."""

    def test_ac_wf_002_every_workflow_has_a_valid_walkthrough_with_rejection(self) -> None:
        covered = set()
        for path in WALKTHROUGHS:
            scenario = json.loads(path.read_text())
            result = wr.walkthrough(scenario, REPO)
            self.assertEqual(result["problems"], [], path.name)
            if not path.name.startswith("W"):
                continue
            rejections = [e for e in scenario["events"] if e["handoff"]["result"] == "rejected"]
            self.assertTrue(rejections, f"{path.name}: no rejection path")
            for event in scenario["events"]:
                self.assertEqual(wr.validate("handoff", event["handoff"], REPO), [], path.name)
            covered.add(path.name.split("-")[0])
        self.assertEqual(covered, {f"W{i}" for i in range(1, 9)})

    def test_ac_wf_002_w7_routes_each_feedback_class(self) -> None:
        finals = {json.loads(p.read_text())["events"][0]["next_workflow"] for p in WALKTHROUGHS if p.name.startswith("W7-")}
        self.assertEqual(finals, {"W2", "W5", "W1"})

    def test_ac_wf_003_repeated_failure_escalates_before_limit(self) -> None:
        scenario = json.loads((FIXTURES / "walkthroughs/AC-WF-003-repeated-failure.json").read_text())
        result = wr.walkthrough(scenario, REPO)
        self.assertEqual(result["problems"], [])
        last = result["events"][-1]
        self.assertEqual((result["outcome"], last["reason"], last["repeated_failure"]), ("escalated", "repeated_failure", True))
        self.assertLess(last["rejection_count"], REPO.limits["MAX_QA_FIX_CYCLES"] + 1)
        self.assertEqual(len(result["events"]), 2, "events after the escalation must not run")

    def test_limit_reached_without_repetition(self) -> None:
        result = wr.walkthrough(json.loads((FIXTURES / "walkthroughs/limit-reached-without-repetition.json").read_text()), REPO)
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["events"][-1]["rejection_count"], REPO.limits["MAX_REVIEW_CYCLES"] + 1)

    def test_third_failed_vote_escalates(self) -> None:
        result = wr.walkthrough(json.loads((FIXTURES / "walkthroughs/readiness-third-vote-escalates.json").read_text()), REPO)
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["events"][-1]["rejection_count"], REPO.limits["MAX_VOTE_ITERATIONS"])

    def test_escalation_starts_at_origin_actor(self) -> None:
        self.assertEqual(wr.responsible_actor("W5.1", "A2", REPO), "A5")
        self.assertEqual(wr.responsible_actor("W5.1", "A7", REPO), "A7")
        self.assertEqual(wr.responsible_actor("W4", "A1", REPO), "A4")
        self.assertEqual(wr.responsible_actor("W9.9", "A2", REPO), "A2")

    def test_rejection_without_feedback_is_handoff_incomplete(self) -> None:
        result = wr.walkthrough(json.loads((FIXTURES / "walkthroughs/invalid-rejection-without-feedback.json").read_text()), REPO)
        self.assertEqual(result["problems"], [])
        self.assertEqual((result["events"][0]["action"], result["events"][0]["category"]), ("invalid_rejection", "handoff_incomplete"))

    def test_walkthrough_detects_bad_boundaries(self) -> None:
        scenario = json.loads((FIXTURES / "walkthroughs/W2-committee-returns-feedback.json").read_text())
        wrong_target = copy.deepcopy(scenario)
        wrong_target["events"][0]["next_workflow"] = "W5"
        self.assertTrue(any("reject_targets" in p for p in wr.walkthrough(wrong_target, REPO)["problems"]))
        no_rationale = copy.deepcopy(scenario)
        del no_rationale["events"][1]["handoff"]["change_rationale"]
        self.assertTrue(any("change_rationale" in p for p in wr.walkthrough(no_rationale, REPO)["problems"]))
        skipped = copy.deepcopy(scenario)
        skipped["events"][1]["handoff"]["attempt"] = 3
        skipped["events"][1]["handoff"]["change_rationale"] = "x"
        self.assertTrue(any("HO-003" in p for p in wr.walkthrough(skipped, REPO)["problems"]))
        wrong_limit = copy.deepcopy(scenario)
        wrong_limit["events"][0]["limit"] = "MAX_REVIEW_CYCLES"
        self.assertTrue(any("not a limit of W3" in p for p in wr.walkthrough(wrong_limit, REPO)["problems"]))

    def test_repeated_failure_heuristic(self) -> None:
        first = feedback(failed_criteria=["AC-1", "AC-2"])
        self.assertTrue(wr.is_repeated_failure(feedback(failed_criteria=["AC-2"]), [first]))
        self.assertFalse(wr.is_repeated_failure(feedback(failed_criteria=["AC-3"]), [first]))
        self.assertFalse(wr.is_repeated_failure(feedback(rejection_category="test_gap", failed_criteria=["AC-1"]), [first]))

    def test_escalation_chain(self) -> None:
        self.assertEqual(wr.escalation_path("A5", REPO), ["A4", "A2", "A1", "stakeholder"])
        self.assertEqual(wr.escalation_path("A7", REPO), ["A4", "A2", "A1", "stakeholder"])
        self.assertEqual(wr.escalation_path("A1", REPO), ["stakeholder"])


class IncrementTest(unittest.TestCase):
    """PRD-product-coach-increment-01: W8 Increment rules (AC-3, AC-4, AC-6, AC-8, AC-9, AC-14)."""

    def test_path_recommendation_cases(self) -> None:
        for case in load("w8_path.json")["cases"]:
            result = wr.increment_path_recommendation(**case["input"], repo=REPO)
            self.assertEqual(result, case["expected"], case["case_id"])

    def test_size_is_advisory_and_never_forces_the_path(self) -> None:
        limit = REPO.limits["MAX_SMALL_CHANGE_STORIES"]
        self.assertEqual(wr.increment_path_recommendation(limit, repo=REPO)["status"], "stay")
        over = wr.increment_path_recommendation(limit + 1, stakeholder_path_decision="increment", repo=REPO)
        self.assertEqual((over["path"], over["reason"]), ("W8", "stakeholder_override"))
        with self.assertRaises(ValueError):
            wr.increment_path_recommendation(1, stakeholder_path_decision="promote", repo=REPO)

    def test_increment_states(self) -> None:
        self.assertTrue(wr.increment_transition_allowed(None, "DRAFT"))
        self.assertFalse(wr.increment_transition_allowed(None, "DONE"), "never created in DONE")
        for allowed in (("DRAFT", "READY"), ("READY", "QA"), ("QA", "DONE"), ("READY", "DRAFT"), ("QA", "DRAFT"), ("QA", "READY")):
            self.assertTrue(wr.increment_transition_allowed(*allowed), allowed)
        for forbidden in (("DRAFT", "TO REFINE"), ("READY", "DONE"), ("DRAFT", "DONE"), ("DONE", "DRAFT")):
            self.assertFalse(wr.increment_transition_allowed(*forbidden), forbidden)

    def test_freshness_outcomes(self) -> None:
        before = wr.freshness_outcome("conflict", "W8.3")
        self.assertEqual((before["next_step"], before["transition"], before["apply_pid_changes"]), ("W8.1", ("READY", "DRAFT"), False))
        closure = wr.freshness_outcome("conflict", "W8.6")
        self.assertEqual((closure["next_step"], closure["transition"], closure["keep_code"], closure["apply_pid_changes"]),
                         ("W8.1", ("QA", "DRAFT"), True, False))
        self.assertEqual(wr.freshness_outcome("fresh", "W8.3")["next_step"], "W8.4")
        rebased = wr.freshness_outcome("rebased", "W8.6")
        self.assertTrue(rebased["update_pid_ref"] and rebased["semantic_check"] and rebased["apply_pid_changes"])
        with self.assertRaises(ValueError):
            wr.freshness_outcome("conflict", "W8.4")

    def test_scope_changes(self) -> None:
        limit = REPO.limits["MAX_SCOPE_EXPANSIONS"]
        first = wr.scope_change("READY", 1, repo=REPO)
        self.assertEqual((first["next_step"], first["transition"], first["requires_new_stakeholder_ok"]), ("W8.1", ("READY", "DRAFT"), True))
        self.assertEqual(wr.scope_change("QA", limit, repo=REPO)["transition"], ("QA", "DRAFT"))
        self.assertTrue(wr.scope_change("QA", limit + 1, repo=REPO)["new_work_item"])
        self.assertFalse(wr.scope_change("QA", limit + 1, critical=True, repo=REPO)["new_work_item"])

    def test_increment_prd_id(self) -> None:
        self.assertEqual(wr.increment_prd_id("export", 1), "PRD-export-increment-01")

    def test_ac_8_no_removed_contract(self) -> None:
        self.assertNotIn("change" + "_brief", wr.DATA_SCHEMAS)
        self.assertFalse((ROOT / "core/schemas" / ("change" + "_brief.v1.yaml")).exists())
        w8 = REPO.workflows["W8"]
        self.assertIn("W8", w8["reject_targets"], "conflicts return to W8.1")
        self.assertNotIn("A2", {a for s in w8["steps"] if s["step_id"] == "W8.5" for a in s["actor"]},
                         "no functional validation by A2 in W8")
        gate_actors = {a for s in w8["steps"] if s["step_id"] in ("W8.4", "W8.5") and s["skill"] in (["review-code"], ["validate-technical"])
                       for a in s["actor"]}
        self.assertEqual(gate_actors, {"A8", "A6"}, "AC-7: the approval gates are A8 and A6")

    def test_conflict_walkthroughs_return_to_definition(self) -> None:
        for name in ("W8-conflict-before-implementation.json", "W8-conflict-at-closure-keeps-code.json"):
            scenario = json.loads((FIXTURES / "walkthroughs" / name).read_text())
            result = wr.walkthrough(scenario, REPO)
            self.assertEqual(result["problems"], [], name)
            first = scenario["events"][0]
            self.assertEqual((first["handoff"]["result"], first["next_workflow"]), ("rejected", "W8"), name)
            self.assertEqual(first["handoff"]["rejection_feedback"]["suspected_origin_step"], "W8.1", name)
            self.assertEqual(result["events"][0]["effective_origin"], "W8.1", name)


class CheckerTest(unittest.TestCase):
    """AC-WF-001 (workflow files) and AC-WF-006 through tools/check_layout.py."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "pc"
        shutil.copytree(ROOT, self.root, ignore=COPY_IGNORE)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def edit(self, rel: str, old: str, new: str) -> None:
        path = self.root / rel
        text = path.read_text()
        self.assertIn(old, text, f"fixture text not found in {rel}")
        path.write_text(text.replace(old, new, 1))

    def assertFails(self, needle: str) -> None:
        result = run_checker(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(needle, result.stdout)

    def test_repository_passes(self) -> None:
        result = run_checker(self.root)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_ac_wf_001_eight_structured_workflows(self) -> None:
        for path in sorted((ROOT / "workflows").glob("W*.md")):
            fm = load_frontmatter(path.read_text())
            self.assertEqual(fm["status"], "ready", path.name)
            for step in fm["steps"]:
                self.assertTrue({"step_id", "actor", "skill", "required_mode", "write_scope", "inputs", "outputs"} <= set(step))

    def test_wf_002_step_without_write_scope(self) -> None:
        self.edit("workflows/W4-technical-design-planning.md", "  required_mode: agent\n  write_scope: tmp\n", "  required_mode: agent\n  write_scope: none\n")
        self.assertFails("agent mode needs write_scope")

    def test_wf_002_mode_not_allowed_for_actor(self) -> None:
        self.edit("workflows/W5-implementation.md", "- step_id: W5.2\n  name: Story review\n  actor: [A8]\n  skill: [review-code]\n  required_mode: plan\n  write_scope: none",
                  "- step_id: W5.2\n  name: Story review\n  actor: [A8]\n  skill: [review-code]\n  required_mode: agent\n  write_scope: code")
        self.assertFails("A8 cannot run agent(code)")

    def test_step_skill_not_used_by_actor(self) -> None:
        self.edit("workflows/W6-validation.md", "  actor: [A2]\n  skill: [validate-functional]", "  actor: [A2]\n  skill: [validate-technical]")
        self.assertFails("skills/validate-technical used_by lacks A2")

    def test_body_table_out_of_sync(self) -> None:
        self.edit("workflows/W1-intake-discovery.md", "| `W1.3` | Brief gate | `A1` | `skills/clarify-and-brief` | `ask` |",
                  "| `W1.3` | Brief gate | `A1` | `skills/clarify-and-brief` | `plan` |")
        self.assertFails("body Steps table out of sync")

    def test_body_table_name_out_of_sync(self) -> None:
        self.edit("workflows/W1-intake-discovery.md", "| `W1.3` | Brief gate |", "| `W1.3` | Routing |")
        self.assertFails("body Steps table out of sync")

    def test_unknown_limit_and_target(self) -> None:
        self.edit("workflows/W3-readiness.md", "limits: [MAX_VOTE_ITERATIONS,", "limits: [MAX_VOTES,")
        self.edit("workflows/W3-readiness.md", "reject_targets: [W2]", "reject_targets: [W9]")
        self.assertFails("unknown limit MAX_VOTES")
        self.assertFails("unknown target W9")

    def test_minimum_telemetry_events(self) -> None:
        self.edit("workflows/W8-increment.md", ", freshness_check, pid_sync, closure]", ", pid_sync, closure]")
        self.assertFails("telemetry_events lacks 'freshness_check'")

    def test_limits_parity_with_pid(self) -> None:
        self.edit("core/limits.md", "| `MAX_REVIEW_CYCLES` | 2 |", "| `MAX_REVIEW_CYCLES` | 3 |")
        self.assertFails("!= PID anti-loop limits")

    def test_rejection_category_parity(self) -> None:
        self.edit("workflows/README.md", "| `regression` | `W5` |", "| `regression` | `W6` |")
        self.assertFails("default origin of regression")

    def test_stub_of_closed_prd_is_flagged(self) -> None:
        self.edit("skills/validate-functional/SKILL.md", "status: ready", "status: stub")
        prd = self.root / "docs/product/v4/PRDs/PRD-product-coach-v4-workflows-handoffs-01.md"
        prd.write_text(re.sub(r"^- state: `[A-Z ]+`", "- state: `QA`", prd.read_text(), count=1, flags=re.M))
        self.assertFails("skills/validate-functional/SKILL.md: still 'stub'")

    def test_ac_wf_006_no_cost_mode_terms_in_workflows(self) -> None:
        for path in sorted((ROOT / "workflows").glob("*.md")):
            self.assertNotRegex(path.read_text(), r"(?i)\blite\b|\bfull\b|change[ -_]?contract")
        self.edit("workflows/W8-increment.md", "- references/orchestration-playbook.md#route-matrix (small-path row",
                  "- references/prompt-presets.md#change-contract-implement-lite (small-path row")
        self.assertFails("AC-WF-006")

    def test_increment_files_and_removed_w8_concepts(self) -> None:
        removed = "change" + "_brief"
        self.edit("skills/write-prd/SKILL.md", "## Outputs", f"Fold the {removed} into the PRD.\n\n## Outputs")
        self.assertFails("removed W8 concept (replaced by the increment PRD)")

    def test_migration_note_of_w8_is_allowed_but_not_elsewhere(self) -> None:
        result = run_checker(self.root)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.edit("workflows/W8-increment.md", "## Freshness check\n", "## Freshness check\n- No " + "prd" + "_amendment.\n")
        self.assertFails("removed W8 concept (PRD amendments were removed)")

    def test_missing_increment_workflow(self) -> None:
        (self.root / "skills/check-pid-freshness/SKILL.md").unlink()
        (self.root / "skills/check-pid-freshness").rmdir()
        self.assertFails("missing skills/check-pid-freshness/SKILL.md")


if __name__ == "__main__":
    unittest.main()
