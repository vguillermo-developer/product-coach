"""SPR product cases: explicit contracts and local dummy data, never native/model runs."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import delivery as d
import telemetry as t
import workflow_rules as wr
from tests.handoffs.test_handoffs import feedback, handoff

WORK = "PRD-delivery-example-01"


def agree(story):
    story["planning_agreement"] = {"product_owner": "A2", "tech_lead": "A4", "po_ref": "PO:plan-1",
                                  "tl_ref": "TL:plan-1", "content_ref": wr.story_content_ref(story)}
    return story


def story(sid="S1"):
    return agree({
        "story_id": sid, "prd_ref": WORK, "requirement_refs": ["FR-1", "FR-2"],
        "description": "Export a usable product scenario", "owner_role": "A5", "boundaries": [f"src/{sid}/"],
        "depends_on": [], "parallel_group": f"sequential-{sid}", "standards_refs": [],
        "planning_version": 2, "acceptance_owner": "A2", "product_value": "A user obtains an export",
        "included_behavior": ["Export the requested scenario"], "excluded_behavior": ["Unrequested formats"],
        "technical_contracts": ["Export interface TD-1"], "implementation_steps": ["Implement scenario", "Test it"],
        "escalate_when": ["An interface or requirement is undecided"], "slice_kind": "vertical",
        "acceptance_criteria": [{"id": f"{sid}-AC1", "criterion": "User receives the specified rows",
                                 "verification": "test_export", "requirement_refs": ["FR-1"],
                                 "case": f"Export scenario {sid}", "expected": "CSV contains the requested rows"}]})


def authorize(change, decision="authorize"):
    change["stakeholder_decision"] = decision
    change["authorization_ref"] = "SD:exact-proposal"
    change["approved_content_ref"] = d.scope_content_ref(change)
    return change


def change(**overrides):
    data = {
        "change_id": "CH1", "work_id": WORK, "story_id": "S1", "kind": "standard", "prd_state": "READY",
        "classification": "new_requirement", "blocking": True, "obligations_met": False,
        "delta": {"requirement_refs": ["FR-NEW-1"], "before": "No additional requirement",
                  "after": "Explicitly bounded new behavior", "criteria": ["New scenario yields expected result"],
                  "affected_stories": ["S1", "S2"], "affected_contracts": ["TD-1"],
                  "affected_approvals": ["S1-review"]},
        "bounded_checks": dict.fromkeys(("same_goal", "complete_impact", "resolved_design",
                                         "finite_solution", "invariants_preserved"), True),
        "po_ref": "PO:CH1", "tl_ref": "TL:CH1", "unblocking_story_id": "S2",
        "original_loop_key": "S1-review", "origin_finding_id": "F1",
        "finding_type": "new_requirement", "impact": "Additional format is unavailable",
        "nonblocking_reason": "The committed export scenario remains usable without the additional format",
        "evidence_refs": ["probe:additional-format"],
    }
    data.update(overrides)
    return authorize(data)


def finding(**overrides):
    result = {"id": "F1", "story_id": "S1", "family": "exports", "owner": "reviewer-A",
              "defect_family": "target-recognition", "impact": "Wrong output",
              "obligation_refs": ["S1-AC1"], "evidence_refs": ["probe-1"], "status": "open"}
    result.update(overrides)
    return result


class JointPlanTest(unittest.TestCase):
    def test_joint_roles_on_standard_and_increment_and_qa_stays_separate(self):
        repo = wr.Repo()
        for workflow, step in (("W4", "W4.4"), ("W8", "W8.4")):
            entries = [s for s in repo.workflows[workflow]["steps"]
                       if s["step_id"] == step and s["required_mode"] == "plan"
                       and "decompose-stories" in s.get("skill", [])]
            self.assertEqual(len(entries), 1)
            self.assertEqual(set(entries[0]["actor"]), {"A4", "A2"})
        self.assertTrue(wr.step_requires_independence("W6", "W6.1", "A6", repo))
        self.assertTrue(wr.step_requires_independence("W8", "W8.5", "A6", repo))
        self.assertIn("W4", repo.workflows["W6"]["reject_targets"])

    def test_product_example_replaces_layer_plan_with_demonstrable_scenarios(self):
        for prd in (WORK, "PRD-example-increment-01"):
            layers = []
            for sid, layer in (("S1", "database"), ("S2", "API"), ("S3", "UI")):
                data = story(sid)
                data.update(prd_ref=prd, description=layer)
                data["acceptance_criteria"][0].update(case="Download basic CSV", expected="Requested rows in CSV")
                layers.append(agree(data))
            self.assertTrue(any("duplicate a complete product case" in e
                                for e in wr.check_plan(layers, require_joint=True)))
            basic, filtered = story(), story("S2")
            basic.update(prd_ref=prd, implementation_steps=["Store rows", "Expose export API", "Add download action"])
            basic["acceptance_criteria"][0].update(case="Basic export", expected="All requested rows")
            filtered.update(prd_ref=prd, depends_on=["S1"], implementation_steps=["Apply filter", "Test filtered export"])
            filtered["acceptance_criteria"][0].update(case="Filtered export", expected="Only matching rows")
            self.assertEqual(wr.check_plan([agree(basic), agree(filtered)], require_joint=True,
                                          requirement_ids={"FR-1", "FR-2"}), [])

    def test_joint_plan_accepts_concrete_vertical_slices(self):
        self.assertEqual(wr.check_plan([story(), story("S2")], require_joint=True,
                                      requirement_ids={"FR-1", "FR-2"}), [])
        self.assertTrue(wr.check_plan([], require_joint=True))

    def test_historical_stories_readable_not_implicitly_adopted(self):
        old = {k: story()[k] for k in ("story_id", "prd_ref", "requirement_refs", "description", "owner_role",
                                     "boundaries", "depends_on", "parallel_group", "standards_refs", "acceptance_criteria")}
        for ac in old["acceptance_criteria"]:
            for key in ("case", "expected", "requirement_refs"):
                ac.pop(key)
        self.assertEqual(wr.validate("story", old), [])
        self.assertTrue(wr.check_plan([old], require_joint=True))

    def test_missing_or_unilateral_agreement(self):
        for field in ("product_value", "included_behavior", "implementation_steps", "escalate_when", "planning_agreement"):
            data = story()
            data.pop(field)
            self.assertTrue(wr.validate("story", data), field)
        data = story()
        data["planning_agreement"]["product_owner"] = "A4"
        self.assertTrue(wr.validate("story", data))

    def test_modified_acceptance_needs_new_joint_agreement(self):
        data = story()
        data["acceptance_criteria"][0]["expected"] = "Different behavior"
        self.assertTrue(any("stale" in e for e in wr.validate("story", data)))
        self.assertEqual(wr.validate("story", agree(data)), [])

    def test_runtime_status_does_not_reapprove_product_scope(self):
        data = story()
        data["status"] = "in_review"
        self.assertEqual(wr.validate("story", data), [])

    def test_traceability_and_observable_result(self):
        for field in ("case", "expected", "requirement_refs"):
            data = story()
            data["acceptance_criteria"][0].pop(field)
            self.assertTrue(wr.validate("story", agree(data)), field)
        data = story()
        data["acceptance_criteria"][0]["requirement_refs"] = ["FR-outside"]
        self.assertTrue(wr.validate("story", agree(data)))
        self.assertTrue(wr.check_plan([story()], require_joint=True, requirement_ids={"FR-other"}))

    def test_multiple_facets_and_shared_quality_refs(self):
        data = story()
        data["acceptance_criteria"].append({"id": "AC2", "criterion": "Empty export",
            "case": "No rows", "expected": "Only headers", "requirement_refs": ["FR-1", "FR-2"],
            "verification": "test_empty"})
        self.assertEqual(wr.check_plan([agree(data)], require_joint=True), [])

    def test_layer_slices_cannot_duplicate_a_future_product_case(self):
        first, second = story(), story("S2")
        second["acceptance_criteria"][0]["case"] = first["acceptance_criteria"][0]["case"]
        self.assertTrue(any("duplicate a complete product case" in e
                            for e in wr.check_plan([first, agree(second)], require_joint=True)))

    def test_foundation_needs_own_result_and_enabled_capability(self):
        data = story()
        data["slice_kind"] = "foundation"
        self.assertTrue(wr.validate("story", agree(data)))
        data["foundation_for"] = ["FR-1"]
        self.assertEqual(wr.validate("story", agree(data)), [])

    def test_unblocking_work_preserves_origin(self):
        data = story("S2")
        data["origin_story_id"] = "S1"
        self.assertTrue(wr.validate("story", agree(data)))
        data.update(origin_finding_id="F1", original_loop_key="S1-review")
        self.assertEqual(wr.validate("story", agree(data)), [])

    def test_unblocking_plan_links_dependency_without_cycles(self):
        original, dependency = story(), story("S2")
        dependency.update(origin_story_id="S1", origin_finding_id="F1", original_loop_key="S1-review")
        self.assertTrue(wr.check_plan([original, agree(dependency)], require_joint=True))
        original["depends_on"] = ["S2"]
        self.assertEqual(wr.check_plan([agree(original), dependency], require_joint=True), [])
        dependency["depends_on"] = ["S1"]
        self.assertTrue(any("cycle" in e for e in wr.check_plan([original, agree(dependency)], require_joint=True)))


class ScopeTest(unittest.TestCase):
    def test_bounded_amendment_keeps_original_blocked(self):
        result = d.scope_outcome(change())
        self.assertEqual((result["action"], result["next_step"], result["unblocking_story_id"]),
                         ("amend", "W4.4", "S2"))
        self.assertTrue(result["story_blocked"])
        self.assertFalse(result["apply_pid_changes"])
        self.assertEqual(result["invalidate_approvals"], ["S1-review"])

    def test_qa_returns_to_implementation(self):
        self.assertEqual(d.scope_outcome(change(prd_state="QA"))["transition"], ("QA", "READY"))

    def test_each_bounded_condition_matters(self):
        for key in change()["bounded_checks"]:
            data = change()
            data["bounded_checks"][key] = False
            result = d.scope_outcome(authorize(data))
            self.assertEqual(result["action"], "refine", key)
            self.assertEqual(result["transition"], ("READY", "TO REFINE"))

    def test_pending_rejected_or_missing_approval_never_authorizes(self):
        data = change()
        data["stakeholder_decision"] = "pending"
        self.assertEqual(d.scope_outcome(data)["action"], "blocked")
        data["stakeholder_decision"] = "reject"
        self.assertEqual(d.scope_outcome(data)["action"], "blocked")
        for key in ("po_ref", "tl_ref", "authorization_ref"):
            data = change()
            data.pop(key)
            with self.assertRaises(d.DeliveryError):
                d.scope_outcome(authorize(data) if key != "authorization_ref" else data)

    def test_authorization_is_bound_to_exact_delta(self):
        data = change()
        data["delta"]["after"] = "Different scope"
        with self.assertRaises(d.DeliveryError):
            d.scope_outcome(data)

    def test_unblocking_story_distinct_and_origin_preserved(self):
        for override in ({"unblocking_story_id": "S1"}, {"original_loop_key": ""}):
            with self.assertRaises(d.DeliveryError):
                d.scope_outcome(change(**override))

    def test_expansion_limit_and_w8_are_not_bypassed(self):
        n = wr.Repo().limits["MAX_SCOPE_EXPANSIONS"] + 1
        self.assertEqual(d.scope_outcome(change(scope_expansion_number=n))["action"], "new_work_item")
        result = d.scope_outcome(change(kind="increment", prd_state="QA"))
        self.assertEqual((result["action"], result["next_step"], result["transition"]),
                         ("redefine", "W8.1", ("QA", "DRAFT")))

    def test_closed_prd_cannot_be_amended(self):
        self.assertEqual(d.scope_outcome(change(prd_state="DONE"))["action"], "new_work_item")

    def test_existing_defect_and_technical_replan_are_not_new_scope(self):
        self.assertEqual(d.scope_outcome(change(classification="in_scope"))["action"], "fix")
        self.assertEqual(d.scope_outcome(change(classification="replan"))["action"], "replan")

    def test_increment_fixes_and_replans_stay_on_w8(self):
        for classification in ("in_scope", "replan"):
            result = d.scope_outcome(change(kind="increment", classification=classification, prd_state="QA"))
            self.assertEqual(result["next_step"], "W8.4")
            self.assertEqual(result["transition"], ("QA", "READY"))

    def test_defer_only_after_explicit_safe_disposition(self):
        pending = change(blocking=False, obligations_met=True)
        pending["stakeholder_decision"] = "pending"
        result = d.scope_outcome(pending)
        self.assertEqual(result["action"], "blocked")
        data = authorize(change(blocking=False, obligations_met=True), "defer")
        self.assertEqual(d.scope_outcome(data)["action"], "defer")
        for override in ({"blocking": True}, {"obligations_met": False}, {"critical": True}):
            self.assertNotEqual(d.scope_outcome(authorize(change(**{"blocking": False, "obligations_met": True, **override}),
                                                         "defer"))["action"], "defer")

    def test_known_defect_risk_is_explicit_not_called_fixed(self):
        data = authorize(change(blocking=False, classification="in_scope", risk_override_ref="SD:risk",
                                finding_type="known_defect"), "defer")
        result = d.scope_outcome(data)
        self.assertEqual(result["action"], "defer")
        self.assertTrue(result["accepted_exception"])

    def test_types_are_not_bool_integers(self):
        data = change(scope_expansion_number=True)
        with self.assertRaises(d.DeliveryError):
            d.scope_outcome(data)


class ReviewMemoryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.store = d.ReviewStore(self.root, WORK)

    def assign(self, family="exports", reviewer="reviewer-A", context="review-context", producers=None, **extra):
        return self.store.update(self.store.read()["revision"], "assign", family=family, reviewer_id=reviewer,
                                 context_id=context, producer_context_ids=producers or ["producer-1"], **extra)

    def put(self, item, owner="reviewer-A"):
        return self.store.update(self.store.read()["revision"], "finding", finding=item, reviewer_id=owner)

    def test_persistent_context_and_new_producer_check(self):
        self.assign()
        self.assign()
        self.assertEqual(len(self.store.read()["assignments"]), 1)
        self.assertEqual(self.store.read()["assignments"][0]["independence"], "achieved")
        with self.assertRaises(d.DeliveryError):
            self.assign(producers=["producer-2", "review-context"])
        self.assign(producers=["review-context"], allow_degraded=True)
        self.assertEqual(self.store.read()["assignments"][0]["independence"], "not_achieved")

    def test_context_replacement_requires_reason_and_preserves_findings(self):
        self.assign()
        self.put(finding())
        with self.assertRaises(d.DeliveryError):
            self.assign(context="new-context")
        self.assign(context="new-context", replacement_reason="Context unavailable")
        self.assertEqual(len(self.store.delta()["findings"]), 1)
        self.assertEqual(self.store.read()["assignments"][0]["context_history"][0]["context_id"], "review-context")

    def test_explicit_owner_replacement_can_continue_existing_findings(self):
        self.assign()
        self.put(finding())
        self.assign(reviewer="reviewer-B", context="replacement", replacement_reason="Explicit family reassignment")
        self.put(finding(owner="reviewer-B", status="resolved", resolution_ref="test:fixed",
                         evidence_refs=["probe-2"]), "reviewer-B")
        saved = self.store.read()["findings"][0]
        self.assertEqual(saved["ownership_history"][0]["owner"], "reviewer-A")
        self.assertEqual(saved["evidence_refs"], ["probe-1", "probe-2"])
        with self.assertRaises(d.DeliveryError):
            self.put(finding())

    def test_stale_revision_cannot_overwrite_other_family(self):
        initial = self.store.read()["revision"]
        self.assign()
        with self.assertRaises(d.DeliveryError):
            self.store.update(initial, "assign", family="install", reviewer_id="B",
                              context_id="other", producer_context_ids=["producer-1"])
        self.assertEqual(len(self.store.read()["assignments"]), 1)

    def test_parallel_revision_conflict_is_visible_not_data_loss(self):
        self.assign()
        revision = self.store.read()["revision"]
        def attempt(n):
            try:
                return self.store.update(revision, "finding", reviewer_id="reviewer-A",
                                         finding=finding(id=f"F{n}"))
            except d.DeliveryError:
                return "conflict"
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt, (1, 2)))
        self.assertEqual(results.count("conflict"), 1)
        self.assertEqual(len(self.store.read()["findings"]), 1)

    def test_families_share_registry_and_transversal_owner(self):
        self.assign()
        self.assign("install", "reviewer-B", "context-B")
        self.put(finding(related_families=["install"]))
        with self.assertRaises(d.DeliveryError):
            self.put(finding(owner="reviewer-B"), "reviewer-B")
        self.assertEqual(len(self.store.delta()["assignments"]), 2)
        self.assertEqual(len(self.store.delta()["findings"]), 1)

    def test_resolved_finding_reopens_only_with_new_evidence(self):
        self.assign()
        self.put(finding(status="resolved", resolution_ref="test:fixed"))
        with self.assertRaises(d.DeliveryError):
            self.put(finding())
        self.put(finding(evidence_refs=["probe-1", "new-regression"]))
        self.assertEqual(self.store.read()["findings"][0]["status"], "open")

    def test_conflicting_common_decisions_are_not_overwritten(self):
        decision = {"id": "D1", "ref": "SD:1", "owner": "A2", "po_ref": "PO:1", "tl_ref": "TL:1",
                    "stakeholder_ref": "SD:1", "finding_ids": ["F1"]}
        self.store.update(0, "decision", decision=decision)
        with self.assertRaises(d.DeliveryError):
            self.store.update(1, "decision", decision={**decision, "ref": "different"})
        self.assertEqual(self.store.read()["decisions"][0]["ref"], "SD:1")

    def test_grouped_debt_report_survives_tmp_cleanup(self):
        for n in (1, 2):
            data = authorize(change(change_id=f"CH{n}", origin_finding_id=f"F{n}", blocking=False,
                                    obligations_met=True, defer_group="Export adjustments"), "defer")
            self.store.update(self.store.read()["revision"], "defer", change=data)
        tmp = self.root / ".productcoach/tmp" / WORK
        tmp.mkdir(parents=True)
        tmp.rmdir()
        report = d.ReviewStore(self.root, WORK).summary()
        self.assertEqual(report["pending"], 2)
        self.assertEqual(len(report["increment_proposals"]), 1)
        self.assertFalse(report["implementation_authorized"])
        self.assertTrue(all(not o["fixed"] for o in report["increment_proposals"][0]["origins"]))
        self.assertNotIn("/tmp/", report["durable_ref"])
        self.assertEqual(len(report["pending_findings"]), 2)
        saved = d.ReviewStore(self.root, WORK).read()
        for entry, origin in zip(saved["deferred"], report["increment_proposals"][0]["origins"]):
            for key in ("impact", "nonblocking_reason", "evidence_refs"):
                self.assertEqual(entry[key], change()[key])
                self.assertEqual(origin[key], entry[key])
            self.assertEqual(origin["type"], entry["finding_type"])

    def test_defer_rejects_missing_minimum_record_without_mutation(self):
        complete = change(classification="in_scope", blocking=False, obligations_met=False,
                          finding_type="known_defect", risk_override_ref="SD:risk")
        required = ("origin_finding_id", "finding_type", "impact", "nonblocking_reason", "evidence_refs")
        incomplete_records = []
        for key in required:
            item = copy.deepcopy(complete)
            item.pop(key)
            incomplete_records.append(item)
        original_probe = {k: v for k, v in complete.items() if k not in
                          ("finding_type", "impact", "nonblocking_reason", "evidence_refs")}
        original_probe["finding_type"] = "known_defect"
        incomplete_records.append(original_probe)
        for item in incomplete_records:
            with self.subTest(missing=set(required) - set(item)):
                with self.assertRaises(d.DeliveryError):
                    self.store.update(0, "defer", change=authorize(item, "defer"))
                self.assertEqual(self.store.read()["revision"], 0)
                self.assertFalse(self.store.path.exists())
        self.assign()
        before = self.store.path.read_bytes()
        with self.assertRaises(d.DeliveryError):
            self.store.update(1, "defer", change=authorize(original_probe, "defer"))
        self.assertEqual(self.store.path.read_bytes(), before)

    def test_defer_rejects_empty_or_malformed_minimum_record(self):
        for key, value in (("impact", ""), ("nonblocking_reason", " "), ("evidence_refs", []),
                           ("evidence_refs", [""]), ("evidence_refs", "probe"), ("finding_type", "unknown")):
            with self.subTest(key=key, value=value):
                item = authorize(change(blocking=False, obligations_met=True, **{key: value}), "defer")
                with self.assertRaises(d.DeliveryError):
                    self.store.update(0, "defer", change=item)
                self.assertEqual(self.store.read()["revision"], 0)

    def test_inline_deferral_is_self_contained_without_a_separate_finding(self):
        item = authorize(change(classification="in_scope", blocking=False, obligations_met=False,
                                finding_type="known_defect", risk_override_ref="SD:risk"), "defer")
        self.store.update(0, "defer", change=item)
        self.assertEqual(self.store.read()["findings"], [])
        self.assertEqual(self.store.read()["deferred"], [item])
        self.assertEqual(self.store.summary()["increment_proposals"][0]["origins"][0]["impact"], item["impact"])
        item["impact"] = "Different impact invalidates the exact authorization"
        with self.assertRaises(d.DeliveryError):
            d.scope_outcome(item)

    def test_zero_pending_and_no_automatic_increment(self):
        self.assertEqual(self.store.summary()["pending"], 0)
        self.assertFalse(self.store.path.exists())

    def test_deferred_status_requires_exact_authorized_record(self):
        self.assign()
        with self.assertRaises(d.DeliveryError):
            self.put(finding(status="deferred"))
        self.store.update(1, "defer", change=authorize(change(blocking=False, obligations_met=True), "defer"))
        self.put(finding(status="deferred"))
        with self.assertRaises(d.DeliveryError):
            self.store.update(self.store.read()["revision"], "defer", change=authorize(
                change(change_id="CH-duplicate", blocking=False, obligations_met=True), "defer"))

    def test_loop_history_survives_context_replacement_and_escalates(self):
        self.assign()
        first = handoff(from_workflow="W5", to_workflow="W5", sender="A5", receiver="A8",
                        result="rejected", rejection_feedback=feedback(), attempt=1)
        result = self.store.update(1, "handoff", loop_key="S1-review", handoff=first)
        self.assertEqual(result["result"]["action"], "retry")
        self.assign(context="replacement", replacement_reason="Context lost")
        second = {**first, "handoff_id": "ho-2", "attempt": 2, "change_rationale": "Addressed original case",
                  "rejection_feedback": feedback(prior_attempts=[
                      {"attempt": 1, "change_rationale": "Initial", "outcome": "rejected"}])}
        result = self.store.update(self.store.read()["revision"], "handoff", loop_key="S1-review", handoff=second)
        self.assertEqual(result["result"]["action"], "escalate")
        with self.assertRaises(d.DeliveryError):
            self.store.update(self.store.read()["revision"], "handoff", loop_key="S1-review", handoff=second)
        self.assertEqual(self.store.delta()["loops"][0]["attempts"], 2)
        third = {**second, "handoff_id": "ho-3", "attempt": 3, "rejection_feedback": feedback(prior_attempts=[
            {"attempt": n, "change_rationale": "Fix attempt", "outcome": "rejected"} for n in (1, 2)])}
        revision = self.store.read()["revision"]
        with self.assertRaises(d.DeliveryError):
            self.store.update(revision, "handoff", loop_key="S1-review", handoff=third)
        self.store.update(revision, "handoff", loop_key="S1-review", handoff=third, override_ref="SD:extra-round")
        recovered = d.ReviewStore(self.root, WORK).delta()["loops"][0]
        self.assertEqual(recovered["override_refs"], {"3": "SD:extra-round"})
        self.assertEqual(recovered["last_handoff"]["attempt"], 3)

    def test_unresolved_findings_remain_visible_in_summary_and_cleanup_refs(self):
        self.assign()
        self.put(finding(status="blocking"))
        report = self.store.summary()
        self.assertEqual(report["unresolved_findings"], [{"id": "F1", "status": "blocking"}])
        self.assertEqual(report["pending_findings"][0]["id"], "F1")

    def test_invalid_related_family_and_cross_story_deferral_never_persist(self):
        self.assign()
        with self.assertRaises(d.DeliveryError):
            self.put(finding(related_families=42))
        self.assertEqual(self.store.read()["findings"], [])
        self.store.update(1, "defer", change=authorize(change(blocking=False, obligations_met=True), "defer"))
        with self.assertRaises(d.DeliveryError):
            self.put(finding(status="deferred", story_id="S3"))

    def test_invalid_work_ids_corrupt_or_symlink_memory_fail_closed(self):
        for work in ("../escape", "PRD-x/../../", ""):
            with self.assertRaises(d.DeliveryError):
                d.ReviewStore(self.root, work)
        self.assign()
        self.store.path.write_text('{"work_id":"one","work_id":"two"}')
        with self.assertRaises(d.DeliveryError):
            self.store.read()
        self.store.path.unlink()
        target = self.root / "target.json"
        target.write_text("{}")
        self.store.path.symlink_to(target)
        with self.assertRaises(d.DeliveryError):
            self.store.read()


class EvidenceAndHelpersTest(unittest.TestCase):
    def test_content_uncommitted_changes_requirements_and_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "source.py").write_text("before")
            signature = d.fingerprint(root, ["source.py"], "requirements-1", {"python": "3"}, check_id="unit")
            evidence = {"content_ref": signature, "check_id": "unit", "outcome": "passed",
                        "complete": True, "evidence_ref": "run-1"}
            self.assertTrue(d.evidence_reusable(evidence, signature))
            (root / "source.py").write_text("after")
            after = d.fingerprint(root, ["source.py"], "requirements-1", {"python": "3"}, check_id="unit")
            self.assertFalse(d.evidence_reusable(evidence, after))
            self.assertNotEqual(after, d.fingerprint(root, ["source.py"], "requirements-2", {"python": "3"}, check_id="unit"))
            self.assertNotEqual(after, d.fingerprint(root, ["source.py"], "requirements-1", {"python": "4"}, check_id="unit"))
            self.assertNotEqual(after, d.fingerprint(root, ["source.py"], "requirements-1", {"python": "3"}, check_id="global"))
            for files in (["../source.py"], [str(root / "source.py")], ["source.py", "source.py"]):
                with self.assertRaises(d.DeliveryError):
                    d.fingerprint(root, files, "r", {}, check_id="unit")

    def test_incomplete_unknown_or_failed_evidence_not_reused(self):
        ref = "sha256:" + "a" * 64
        base = {"content_ref": ref, "check_id": "unit", "outcome": "passed", "complete": True, "evidence_ref": "run"}
        for delta in ({"complete": False}, {"outcome": "failed"}, {"content_ref": None}, {"evidence_ref": None},
                      {"check_id": None}):
            self.assertFalse(d.evidence_reusable({**base, **delta}, ref))
        self.assertFalse(d.evidence_reusable(base, None))

    def test_persistent_review_checks_every_producer_and_rejects_unknown_identities(self):
        self.assertEqual(wr.independence_outcome(True, "subagent", reviewer_context_id="review",
            producer_context_ids=["producer-1", "producer-2"]), "achieved")
        self.assertEqual(wr.independence_outcome(True, "subagent", reviewer_context_id="review",
            producer_context_ids=["producer-1", "review"]), "not_achieved")
        self.assertEqual(wr.independence_outcome(True, "subagent", reviewer_context_id="review"), "not_achieved")
        with self.assertRaises(ValueError):
            wr.independence_outcome(True, "subagent", reviewer_context_id="review", producer_context_ids="producer")

    def test_telemetry_rejects_self_review_disguised_as_achieved(self):
        from tests.telemetry.test_telemetry import step_event
        event = step_event("step_start", "review", actor_id="A8", step_id="W5.2",
                           required_mode="plan", independence="achieved", agent_context_id="review",
                           producer_context_ids=["producer", "review"], schema="telemetry_event.v1",
                           work_id=WORK, event_id="e1", write_path="record", ts="2026-11-27T00:00:00Z")
        self.assertTrue(any("producer contexts" in error for error in t.Schema().validate_event(event, WORK)))
        event["producer_context_ids"] = ["producer"]
        self.assertEqual(t.Schema().validate_event(event, WORK), [])

    def test_checks_selected_by_impact_and_global_before_qa(self):
        checks = {"focused": ["unit"], "regressions": ["unit", "regression"],
                  "consumers": ["consumer"], "integration": ["integration"], "global": ["all"]}
        self.assertEqual(d.select_checks(checks)["checks"], ["unit", "regression"])
        self.assertEqual(d.select_checks(checks, "shared")["checks"], ["unit", "regression", "consumer", "integration"])
        self.assertIn("all", d.select_checks(checks, phase="qa")["checks"])
        self.assertEqual(d.select_checks(checks, "unknown")["action"], "consult_tl")
        self.assertEqual(d.select_checks({}, phase="qa")["action"], "consult_tl")

    def test_handoff_defaults_do_not_forge_result_or_identity(self):
        original = handoff()
        self.assertEqual(d.build_handoff({"sender": "A2"}, original), original)
        with self.assertRaises(d.DeliveryError):
            d.build_handoff({"sender": "A5"}, original)
        original.pop("result")
        with self.assertRaises(d.DeliveryError):
            d.build_handoff({}, original)

    def test_cleanup_requires_durable_pending_refs(self):
        base = {"implementation_record_ref": "PRD#record", "technical_decisions_recorded": True,
                "test_refs": ["test"], "validation_report_ref": "report"}
        self.assertTrue(wr.cleanup_allowed(base)[0])
        for ref in (".productcoach/tmp/work/report.md", ".productcoach/exchanges/work/report.md", ""):
            self.assertFalse(wr.cleanup_allowed({**base, "pending_findings": [{"id": "F1", "durable_ref": ref}]})[0])
        self.assertTrue(wr.cleanup_allowed({**base, "pending_findings": [
            {"id": "F1", "durable_ref": ".productcoach/decision-logs/work/review-memory.json#F1"}]})[0])

    def test_progress_derives_names_without_dropping_pending_work(self):
        from yaml_subset import load_frontmatter
        fixture = ROOT / "tests/handoffs/fixtures/progress/W5-in-review.md"
        data = load_frontmatter(fixture.read_text())
        data.pop("workflow_name")
        data.pop("current_step_name")
        result = d.progress_record(data)
        self.assertEqual(result["workflow_name"], "Implementation")
        self.assertEqual(result["active_artifacts"], data["active_artifacts"])

    def test_telemetry_context_keeps_actor_and_unknown_tokens(self):
        context = {"trace_id": WORK, "actor_id": "A8", "model_actual": "observed-model"}
        event = t.with_context({"event_type": "step_end"}, context)
        self.assertEqual(event["token_usage_source"], "unavailable")
        self.assertEqual(event["actor_id"], "A8")
        with self.assertRaises(t.UsageError):
            t.with_context({"event_type": "step_end", "actor_id": "A1"}, context)
        with self.assertRaises(t.UsageError):
            t.with_context({}, {**context, "token_usage_source": "native"})
        with self.assertRaises(t.UsageError):
            t.with_context({"producer_context_ids": ["different"]}, {"producer_context_ids": ["producer"]})

    def test_telemetry_context_preserves_pending_event_ids_and_errors(self):
        context = {"actor_id": "A8"}
        source = {"event_type": "handoff", "event_id": "retained", "pending_event_ids": ["pending-1"]}
        self.assertEqual(t.with_context(source, context)["pending_event_ids"], ["pending-1"])
        self.assertEqual(t.with_context(source, context)["event_id"], "retained")
        with tempfile.TemporaryDirectory() as tmp:
            result = t.record(Path(tmp), WORK, {"event_type": "step_end"}, context=context)
            self.assertTrue(result["errors"])
            self.assertFalse(t.events_path(Path(tmp), WORK).exists())

    def test_telemetry_context_records_complete_unknown_usage_trace(self):
        from tests.telemetry.test_telemetry import step_event
        context = step_event("step_start", "work-span")
        context.pop("event_type")
        with tempfile.TemporaryDirectory() as tmp:
            result = t.record(Path(tmp), WORK, [{"event_type": "step_start"},
                             {"event_type": "step_end", "outcome": "completed"}], context=context)
            self.assertEqual(result["errors"], [])
            self.assertTrue(t.validate(Path(tmp), [WORK])["valid"])
            rows = t.read_lines(t.events_path(Path(tmp), WORK))
            self.assertEqual(rows[-1][1]["token_usage_source"], "unavailable")
            self.assertNotIn("total_tokens", rows[-1][1])

    def test_cli_json_errors_and_scope_result(self):
        for command, request, code in (("scope", change(), 0), ("plan", {"stories": [story()]}, 0),
                                       ("plan", {"stories": [{}]}, 1), ("scope", {}, 1)):
            result = subprocess.run([sys.executable, str(ROOT / "tools/delivery.py"), command],
                                    input=json.dumps(request), text=True, capture_output=True)
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            json.loads(result.stdout or result.stderr)


if __name__ == "__main__":
    unittest.main()
