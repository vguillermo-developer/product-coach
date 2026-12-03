"""Tests for PRD-product-coach-v4-interaction-modes-01 (MODE-001..MODE-009, AC-MODE-001..AC-MODE-005).

Run: python3 -m unittest discover -s tests -t .
"""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from tests.handoffs.test_handoffs import COPY_IGNORE, REPO, ROOT, handoff, run_checker

sys.path.insert(0, str(ROOT / "tools"))

import workflow_rules as wr  # noqa: E402
from yaml_subset import load_frontmatter  # noqa: E402

ALLOW_ALL = {"permissions": "allow_all", "native_ui": True, "model_supports_ui": True, "plan_approval_ui": True}
# Technical Design & Planning (W4) -> go-ahead -> Implementation (W5).
PLAN_AND_IMPLEMENT = [
    {"workflow": "W4", "step_id": "W4.1", "actor": "A4"},
    {"workflow": "W4", "step_id": "W4.4", "actor": "A4"},
    {"workflow": "W4", "step_id": "W4.5", "actor": "A4"},
    {"workflow": "W4", "step_id": "W4.6", "actor": "A2"},
    {"workflow": "W4", "step_id": "W4.6", "actor": "A1", "stakeholder_decision": "go_ahead"},
    {"workflow": "W5", "step_id": "W5.1", "actor": "A5"},
    {"workflow": "W5", "step_id": "W5.2", "actor": "A8"},
]


class ModesDefinitionTest(unittest.TestCase):
    """MODE-001, MODE-002, MODE-009: core/modes.md is canonical and every reference uses its values."""

    def test_core_modes_is_ready(self) -> None:
        fm = load_frontmatter((ROOT / "core/modes.md").read_text())
        self.assertEqual(fm["status"], "ready")
        self.assertEqual(fm["owner_prd"], "PRD-product-coach-v4-interaction-modes-01")
        self.assertEqual(fm["modes"], ["ask", "plan", "agent"])
        self.assertEqual(fm["write_scopes"], ["none", "docs", "tmp", "code", "integration", "config"])
        self.assertEqual(wr.valid_modes(REPO),
                         ["ask", "plan", "agent(docs)", "agent(tmp)", "agent(code)", "agent(integration)",
                          "agent(config)"])

    def test_every_agent_and_step_uses_a_canonical_mode(self) -> None:
        valid = wr.valid_modes(REPO)
        for agent_id, agent in REPO.agents.items():
            self.assertIn(agent["default_mode"], valid, agent_id)
            for mode in agent["allowed_modes"]:
                self.assertIn(mode, valid, agent_id)
        for wid, wf in REPO.workflows.items():
            for step in wf["steps"]:
                self.assertIn(wr.effective_mode(step["required_mode"], step["write_scope"]), valid,
                              f"{wid} {step['step_id']}")

    def test_telemetry_fields(self) -> None:
        fields = REPO.schema("telemetry_event")["fields"]
        modes = REPO.modes
        self.assertEqual(fields["mode_switch"]["values"], modes["mode_switch_values"])
        self.assertEqual(fields["permission_outcome"]["values"], modes["permission_outcomes"])
        self.assertEqual(fields["interaction_channel"]["values"], modes["interaction_channels"])
        self.assertIn("mode", fields)
        self.assertIn("required_mode", fields)
        events = REPO.schema("workflow")["telemetry_event_types"]
        self.assertIn("mode_switch", events)
        self.assertIn("permission_blocked", events)

    def test_runtime_texts(self) -> None:
        coach = (ROOT / "agents/product-coach.md").read_text()
        for needle in ("`native_ui`", "recommended option first", "`interaction_channel`", "plan-approval UI",
                       "Never issue a stakeholder prompt for a mode change"):
            self.assertIn(needle, coach)
        telemetry = (ROOT / "skills/record-telemetry/SKILL.md").read_text()
        for needle in ("`mode`", "`required_mode`", "`mode_switch`", "`permission_outcome`", "`interaction_channel`",
                       "`permission_blocked`", "`pending_events_persisted`"):
            self.assertIn(needle, telemetry)


class ModeRulesTest(unittest.TestCase):
    """MODE-003 (autonomous switch) and MODE-005 (blocked actions)."""

    def test_mode_transition(self) -> None:
        self.assertEqual(wr.mode_transition("plan", "plan", REPO), "none")
        self.assertEqual(wr.mode_transition("plan", "agent(code)", REPO), "switched")
        self.assertEqual(wr.mode_transition("agent(code)", "plan", REPO), "switched")
        self.assertEqual(wr.mode_transition("agent(tmp)", "agent(code)", REPO), "switched")
        with self.assertRaises(ValueError):
            wr.mode_transition("plan", "agent", REPO)
        with self.assertRaises(ValueError):
            wr.mode_transition("execute", "plan", REPO)

    def test_permission_blocked_escalates_to_a1(self) -> None:
        for actor, path in (("A5", ["A4", "A2", "A1", "stakeholder"]), ("A8", ["A4", "A2", "A1", "stakeholder"]),
                            ("A7", ["A1", "stakeholder"]), ("A1", ["stakeholder"])):
            outcome = wr.on_permission_blocked(actor, REPO)
            self.assertEqual(outcome["permission_outcome"], "blocked_by_harness")
            self.assertEqual(outcome["telemetry_event"], "permission_blocked")
            self.assertIs(outcome["retry_via_other_tool"], False)
            self.assertEqual(outcome["action"], "stop")
            self.assertEqual(outcome["escalation_path"], path, actor)
            self.assertEqual(outcome["informs_stakeholder"], "A1")
            self.assertIn("adjust_harness_configuration", outcome["stakeholder_options"])


class ChannelTest(unittest.TestCase):
    """AC-MODE-004, MODE-006, MODE-007."""

    def test_ac_mode_004_selection_order(self) -> None:
        self.assertEqual(wr.select_channel("closed", True, True), "native_ui")
        self.assertEqual(wr.select_channel("short", True, True), "native_ui")
        self.assertEqual(wr.select_channel("closed", True, False), "text")
        self.assertEqual(wr.select_channel("closed", False, True), "text")
        self.assertEqual(wr.select_channel("open", True, True), "ask")
        self.assertEqual(wr.select_channel("long", False, False), "ask")
        self.assertEqual(wr.select_channel("open", True, True, ask_mode_available=False), "text")
        with self.assertRaises(ValueError):
            wr.select_channel("rhetorical", True, True)

    def test_native_ui_turns(self) -> None:
        questions = [{"id": f"Q{i}", "options": ["a", "b", "c"], "recommended": "c"} for i in range(4)]
        turns = wr.native_ui_turns(questions)
        self.assertEqual([len(t) for t in turns], [3, 1])
        self.assertTrue(all(q["options"] == ["c", "a", "b"] for t in turns for q in t))
        with self.assertRaises(ValueError):
            wr.native_ui_turns([{"id": "Q", "options": ["a"], "recommended": "z"}])

    def test_plan_approval(self) -> None:
        self.assertEqual(wr.plan_approval_channel(True, False, False),
                         {"interaction_channel": "native_ui", "form": "plan_approval_ui"})
        self.assertEqual(wr.plan_approval_channel(False, True, True),
                         {"interaction_channel": "native_ui", "form": "yes_no_question"})
        self.assertEqual(wr.plan_approval_channel(False, False, False),
                         {"interaction_channel": "text", "form": "yes_no_question"})


class ModeWalkthroughTest(unittest.TestCase):
    """AC-MODE-001 and AC-MODE-002 at the rules level."""

    def run_scenario(self, harness: dict, steps=None) -> dict:
        return wr.mode_walkthrough({"scenario_id": "plan-and-implement", "harness": harness,
                                    "steps": steps or PLAN_AND_IMPLEMENT}, REPO)

    def test_step_entry_selection(self) -> None:
        repo = wr.Repo()
        with self.assertRaises(ValueError):
            wr._step_mode("W7", "W7.4", "A1", repo)
        self.assertEqual(wr._step_mode("W7", "W7.4", "A1", repo, required_mode="ask"), "ask")
        self.assertEqual(wr._step_mode("W7", "W7.4", "A1", repo, write_scope="tmp"), "agent(tmp)")

    def test_ac_mode_001_allow_all(self) -> None:
        result = self.run_scenario(ALLOW_ALL)
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["outcome"], "completed")
        by_step = {(r["step_id"], r["actor"]): r for r in result["records"]}
        self.assertEqual(by_step[("W4.4", "A4")]["mode"], "plan")
        self.assertEqual(by_step[("W4.5", "A4")]["mode_switch"], "switched")
        self.assertEqual(by_step[("W5.1", "A5")]["mode"], "agent(code)")
        self.assertEqual(by_step[("W5.1", "A5")]["mode_switch"], "none")  # A5 default mode
        self.assertTrue(all(r["permission_outcome"] == "allowed" for r in result["records"]))
        # The only stakeholder prompt is the product go-ahead, through the native plan-approval UI.
        self.assertEqual(result["stakeholder_prompts"],
                         [{"source": "product_coach", "kind": "product_gate", "step_id": "W4.6", "decision": "go_ahead",
                           "interaction_channel": "native_ui", "form": "plan_approval_ui"}])
        self.assertIn({"event": "mode_switch", "step_id": "W4.5", "actor": "A4", "from": "plan", "to": "agent(tmp)"},
                      result["events"])

    def test_ac_mode_002_restricted_harness_prompts(self) -> None:
        harness = {"permissions": "restricted", "rules": {"agent(code)": "prompt"}, "default": "allow"}
        result = self.run_scenario(harness)
        self.assertEqual(result["outcome"], "completed")
        harness_prompts = [p for p in result["stakeholder_prompts"] if p["source"] == "harness"]
        self.assertEqual(harness_prompts, [{"source": "harness", "step_id": "W5.1", "actor": "A5", "mode": "agent(code)"}])
        coach = [p for p in result["stakeholder_prompts"] if p["source"] == "product_coach"]
        self.assertEqual([p["kind"] for p in coach], ["product_gate"])
        # Without native UI, the plan approval falls back to an explicit yes/no question.
        self.assertEqual((coach[0]["interaction_channel"], coach[0]["form"]), ("text", "yes_no_question"))

    def test_ac_mode_002_block_recorded_not_bypassed_escalated(self) -> None:
        for harness in ({"permissions": "restricted", "rules": {"agent(code)": "block"}},
                        {"permissions": "restricted", "rules": {"agent(code)": "prompt"}, "denied": ["W5.1"]}):
            result = self.run_scenario(harness)
            self.assertEqual(result["outcome"], "escalated")
            last = result["records"][-1]
            self.assertEqual((last["step_id"], last["actor"], last["permission_outcome"]),
                             ("W5.1", "A5", "blocked_by_harness"))
            self.assertNotIn(("W5.2", "A8"), [(r["step_id"], r["actor"]) for r in result["records"]])
            self.assertEqual(result["escalation"]["escalation_path"], ["A4", "A2", "A1", "stakeholder"])
            self.assertIs(result["escalation"]["retry_via_other_tool"], False)
            self.assertIn({"event": "permission_blocked", "step_id": "W5.1", "actor": "A5", "mode": "agent(code)"},
                          result["events"])
            self.assertFalse(any(p["source"] == "product_coach" and p["kind"] != "product_gate"
                                 for p in result["stakeholder_prompts"]))

    def test_no_programmatic_switch(self) -> None:
        result = self.run_scenario({**ALLOW_ALL, "programmatic_switch": False, "detected_mode": "agent(code)"})
        self.assertEqual(result["problems"], [])
        self.assertTrue(all(r["mode_switch"] == "none" and r["mode"] == "agent(code)" for r in result["records"]))
        self.assertTrue(all(r["required_mode"] for r in result["records"]))
        undetected = self.run_scenario({**ALLOW_ALL, "programmatic_switch": False})
        self.assertTrue(all(r["mode"] is None for r in undetected["records"]))

    def test_product_gate_is_independent_from_permissions(self) -> None:
        steps = [s for s in PLAN_AND_IMPLEMENT if not s.get("stakeholder_decision")]
        result = self.run_scenario(ALLOW_ALL, steps)
        self.assertIn("W5.1: implementation without the stakeholder go-ahead (product gate)", result["problems"])

    def test_only_a1_uses_a_stakeholder_channel(self) -> None:
        steps = [{"workflow": "W4", "step_id": "W4.6", "actor": "A2", "stakeholder_decision": "go_ahead"}]
        result = self.run_scenario(ALLOW_ALL, steps)
        self.assertIn("W4.6: only A1 uses a stakeholder channel, not A2", result["problems"])


class PendingEventsTest(unittest.TestCase):
    """AC-MODE-005, MODE-008, HO-006."""

    EVENT = {"event": "step_end", "step_id": "W5.2", "actor": "A8", "mode": "plan"}

    def test_handoff_fields_validate(self) -> None:
        ho = handoff(pending_events=[self.EVENT], pending_events_persisted=["ho-0"])
        self.assertEqual(wr.validate("handoff", ho, REPO), [])
        errors = wr.validate("handoff", handoff(pending_events_persisted=["ho-1"]), REPO)
        self.assertTrue(any("HO-006" in e and "own pending_events" in e for e in errors), errors)
        errors = wr.validate("handoff", handoff(pending_events_carried=["ho-0"]), REPO)
        self.assertTrue(any("pending_events_carried without pending_events" in e for e in errors), errors)
        errors = wr.validate("handoff", handoff(pending_events=[self.EVENT], pending_events_persisted=["ho-0"],
                                                pending_events_carried=["ho-0"]), REPO)
        self.assertTrue(any("both persisted and carried" in e for e in errors), errors)

    def test_outstanding(self) -> None:
        h1 = handoff(handoff_id="h1", pending_events=[self.EVENT])
        h2 = handoff(handoff_id="h2", pending_events=[self.EVENT, self.EVENT], pending_events_carried=["h1"])
        h3 = handoff(handoff_id="h3", pending_events_persisted=["h2"])
        self.assertEqual(wr.pending_events_outstanding([h1]), ["h1"])
        self.assertEqual(wr.pending_events_outstanding([h1, h2]), ["h2"])
        self.assertEqual(wr.pending_events_outstanding([h1, h2, h3]), [])
        self.assertEqual(wr.pending_events_outstanding([handoff()]), [])

    def scenario(self, events: list[dict]) -> dict:
        return {"scenario_id": "AC-MODE-005", "workflow": "W5", "terminal": ["W7"], "events": events}

    def events(self, persist: bool) -> list[dict]:
        first = handoff(handoff_id="ho-W5-W6", from_step="W5.4", to_step="W6.1", pending_events=[self.EVENT])
        second = handoff(handoff_id="ho-W6-W7", from_workflow="W6", to_workflow="W7", sender="A7", receiver="A1",
                         from_step="W6.3", to_step="W7.1")
        if persist:
            second["pending_events_persisted"] = ["ho-W5-W6"]
        return [{"handoff": first}, {"handoff": second}]

    def test_ac_mode_005_persisted_by_next_step(self) -> None:
        result = wr.walkthrough(self.scenario(self.events(persist=True)), REPO)
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["outcome"], "completed")
        self.assertEqual(result["pending_events_outstanding"], [])

    def test_ac_mode_005_interrupted_run_reports_missing_events(self) -> None:
        interrupted = wr.walkthrough(self.scenario(self.events(persist=True)[:1]), REPO)
        self.assertEqual(interrupted["outcome"], "in_progress")
        self.assertEqual(interrupted["pending_events_outstanding"], ["ho-W5-W6"])
        never_persisted = wr.walkthrough(self.scenario(self.events(persist=False)), REPO)
        self.assertEqual(never_persisted["pending_events_outstanding"], ["ho-W5-W6"])
        self.assertTrue(any("HO-006" in p for p in never_persisted["problems"]), never_persisted["problems"])


class ModesCheckerTest(unittest.TestCase):
    """AC-MODE-003 and MODE-002 through tools/check_layout.py."""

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

    def assertFails(self, *needles: str) -> None:
        result = run_checker(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        for needle in needles:
            self.assertIn(needle, result.stdout)

    def test_ac_mode_003_permission_request_for_mode_change(self) -> None:
        for rel, line in (("skills/implement-story/SKILL.md", "Ask the stakeholder for permission to switch to agent mode."),
                          ("agents/tech-lead.md", "- Request approval before changing mode."),
                          ("workflows/W5-implementation.md", "- Before switching to `agent(code)` mode, ask the stakeholder."),
                          ("core/invariants.md", "- A mode switch requires stakeholder approval.")):
            with self.subTest(rel=rel):
                self.edit(rel, "\n## ", f"\n{line}\n\n## ")
                self.assertFails(f"{rel}:", "instruction to request permission for a mode change (AC-MODE-003)")
                shutil.rmtree(self.root)
                shutil.copytree(ROOT, self.root, ignore=COPY_IGNORE)

    def test_negated_and_contextual_mentions_are_allowed(self) -> None:
        self.edit("skills/implement-story/SKILL.md", "\n## ",
                  "\n- Never ask the stakeholder for permission to change mode.\n"
                  "- A1 asks for approval of the plan in `ask` mode.\n\n## ")
        result = run_checker(self.root)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_ac_mode_003_phrasings(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        from check_layout import mode_permission_violation, text_blocks
        violations = [
            "Ask the stakeholder for permission before working in `agent(code)` mode.",
            "Ask the stakeholder for approval to run in agent mode.",
            "Before entering agent mode, get the stakeholder's approval.",
            "Request permission to switch modes; if not granted, stop.",
        ]
        allowed = [
            "A1 asks for approval of the plan in `ask` mode.",
            "Never ask for permission to switch modes.",
            "Agents switch modes autonomously, without asking the stakeholder.",
        ]
        for text in violations:
            self.assertTrue(mode_permission_violation(text), text)
        for text in allowed:
            self.assertFalse(mode_permission_violation(text), text)
        wrapped = text_blocks("- Ask the stakeholder for permission\n  before working in agent mode.\n- Next item.")
        self.assertTrue(mode_permission_violation(wrapped[0][1]))

    def test_mode_values_come_from_core_modes(self) -> None:
        self.edit("core/modes.md", "write_scopes: [none, docs, tmp, code, integration, config]",
                  "write_scopes: [none, docs, tmp, code, config]")
        self.assertFails("agents/tech-lead.md: mode 'agent(integration)' must be ask, plan, or agent(docs|tmp|code|config)",
                         "agent mode needs write_scope docs|tmp|code|config (core/modes.md)")

    def test_unknown_required_mode(self) -> None:
        self.edit("workflows/W5-implementation.md", "required_mode: plan", "required_mode: review")
        self.assertFails("required_mode 'review' not in ['ask', 'plan', 'agent'] (core/modes.md)")

    def test_telemetry_enum_in_sync(self) -> None:
        self.edit("core/schemas/telemetry_event.v1.yaml", "values: [native_ui, ask, text]", "values: [native_ui, text]")
        self.assertFails("telemetry_event.v1: interaction_channel values")

    def test_listed_mode_needs_a_table_row(self) -> None:
        self.edit("core/modes.md", "interaction_channels: [native_ui, ask, text]", "interaction_channels: [native_ui, ask, text, voice]")
        self.assertFails("core/modes.md: 'voice' is listed in the frontmatter but has no table row",
                         "telemetry_event.v1: interaction_channel values")


if __name__ == "__main__":
    unittest.main()
