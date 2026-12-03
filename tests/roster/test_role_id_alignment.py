"""Role identity v2 regressions. All traces/models are synthetic, never native."""

import copy
from pathlib import Path
import unittest

from tools import conformance, resolve_models, standards, telemetry, workflow_rules


ROOT = Path(__file__).resolve().parents[2]
REPO = workflow_rules.Repo(ROOT)
ADAPTERS = ROOT / "tests/roster/fixtures/adapters"


class RoleIdentityTest(unittest.TestCase):
    def test_workflow_bindings_and_readable_roster_agree(self):
        for wid, step in (("W5", "W5.1"), ("W8", "W8.4")):
            implementation = next(s for s in REPO.workflows[wid]["steps"]
                                  if s["step_id"] == step and "implement-story" in s["skill"])
            self.assertEqual(implementation["actor"], ["A5", "A6"])
        self.assertEqual(REPO.workflows["W6"]["owner"], "A7")
        for wid, step in (("W6", "W6.1"), ("W8", "W8.5")):
            qa = next(s for s in REPO.workflows[wid]["steps"]
                      if s["step_id"] == step and "validate-technical" in s["skill"])
            self.assertEqual(qa["actor"], ["A7"])
            self.assertEqual(qa["independence"], "required")
        self.assertIn("one `A5` or `A6`, `A8`, `A7`",
                      (ROOT / "workflows/W8-increment.md").read_text())

    def test_roles_keep_slugs_functions_and_defaults(self):
        frontend, qa = REPO.agents["A6"], REPO.agents["A7"]
        self.assertEqual((frontend["slug"], frontend["display_name"], frontend["team"]),
                         ("frontend-engineer", "Frontend Engineer", "development"))
        self.assertEqual((qa["slug"], qa["display_name"], qa["team"]),
                         ("qa-engineer", "QA Engineer", "validation"))
        self.assertEqual(frontend["default_mode"], "agent(code)")
        self.assertEqual(qa["default_mode"], "agent(tmp)")
        self.assertIn("implement-story", frontend["skills"])
        self.assertIn("validate-technical", qa["skills"])
        self.assertEqual(frontend["model_tier"], "balanced")
        self.assertEqual(qa["model_tier"], "balanced")
        self.assertEqual(resolve_models.load_overlay_bases(ROOT)["proposer_engineer"], ["A5", "A6"])
        self.assertEqual(resolve_models.load_overlay_bases(ROOT)["qa_security"], ["A7"])
        self.assertEqual(standards.APPLIES_TO, {"A4", "A5", "A6", "A8"})

    def test_dependency_votes_reject_inverse_overlay_actors(self):
        for proposer in ("A5", "A6"):
            record = {
                "vote_record_id": "identity-dependency",
                "work_id": "PRD-identity-test-01", "committee": "dependency",
                "iteration": 1, "visual_slice": False,
                "votes": [{"voter": actor, "role": role, "vote": "approve", "rationale": "synthetic"}
                          for actor, role in ((proposer, "proposer_engineer"),
                                              ("A4", "TL"), ("A7", "qa_security"))],
                "weighted_result": "3/3", "unanimity_result": "pass", "decision": "adopt-third-party",
            }
            self.assertEqual(workflow_rules.validate("vote", record, REPO), [])
            for index, wrong in ((0, "A7"), (2, "A6")):
                with self.subTest(proposer=proposer, index=index):
                    bad = copy.deepcopy(record)
                    bad["votes"][index]["voter"] = wrong
                    self.assertTrue(workflow_rules.validate("vote", bad, REPO))

    def test_qa_gate_rejects_frontend_even_with_detached_correct_spans(self):
        for scenario, slot in (("S1", 4), ("S3", 1)):
            with self.subTest(scenario=scenario):
                record = conformance.contract_record(scenario)
                trace = conformance.contract_trace(record, "opencode", scenario)
                measured = conformance.measure(scenario, record, trace)
                self.assertEqual(measured["errors"], [])
                self.assertEqual(measured["gate_bindings"][slot]["owner"], "A7")
                bad = copy.deepcopy(record)
                bad["events"][slot]["handoff"]["receiver"] = "A6"
                result = conformance.measure(scenario, bad, trace)
                self.assertTrue(result["errors"])
                self.assertEqual(result["observed"]["gates"][slot], "invalid_gate")

    def test_qa_independence_stays_with_validator_not_frontend(self):
        schema = telemetry.Schema(ROOT)
        event = {
            "schema": "telemetry_event.v1", "event_type": "step_start",
            "event_id": "identity-qa-start", "ts": "2026-12-02T00:00:00Z",
            "write_path": "record", "trace_id": "identity", "span_id": "qa",
            "work_id": "PRD-identity-test-01", "workflow_id": "W6", "step_id": "W6.1",
            "actor_id": "A7", "harness": "synthetic", "iteration": 1,
            "model_profile": "default", "model_tier": "balanced",
            "model_requested": "synthetic-model", "model_actual": "synthetic-model",
            "model_source": "default", "required_mode": "agent(tmp)",
            "execution_mode": "subagent", "independence": "achieved",
            "agent_context_id": "qa-fresh", "producer_context_ids": ["producer"],
        }
        self.assertEqual(schema.validate_event(event), [])
        self.assertTrue(schema.validate_event(dict(event, agent_context_id="producer")))
        self.assertTrue(schema.validate_event(dict(event, independence="not_required")))
        self.assertTrue(workflow_rules.step_requires_independence("W6", "W6.1", "A7", REPO))
        self.assertTrue(workflow_rules.step_requires_independence("W8", "W8.5", "A7", REPO))
        self.assertFalse(workflow_rules.step_requires_independence("W5", "W5.1", "A6", REPO))
        frontend = dict(event, workflow_id="W5", step_id="W5.1", actor_id="A6",
                        required_mode="agent(code)", independence="not_required",
                        agent_context_id="producer")
        self.assertEqual(schema.validate_event(frontend), [])

    def test_unequal_model_overrides_follow_new_role_and_overlay(self):
        tiers = resolve_models.load_agent_tiers(ROOT)
        models = {"profile": "identity-test", "agents": {
            "A6": {"tier": "fast"},
            "A7": {"model": {"opencode": "synthetic-qa-model"}},
        }}
        frontend = resolve_models.resolve("A6", "opencode", tiers, models, ADAPTERS)
        qa = resolve_models.resolve("A7", "opencode", tiers, models, ADAPTERS)
        self.assertEqual((frontend["tier"], frontend["model"]), ("fast", "opencode-fast"))
        self.assertEqual((qa["tier"], qa["model"]), ("balanced", "synthetic-qa-model"))
        proposer = resolve_models.resolve("A6", "opencode", tiers, models, ADAPTERS,
                                          overlay="proposer_engineer")
        security = resolve_models.resolve("A7", "opencode", tiers, models, ADAPTERS,
                                          overlay="qa_security")
        self.assertEqual(proposer["model"], frontend["model"])
        self.assertEqual(security["model"], qa["model"])
        for actor in ("A6", "A7"):
            default = resolve_models.resolve(actor, "opencode", tiers, {}, ADAPTERS)
            self.assertEqual((default["tier"], default["model"]), ("balanced", "opencode-balanced"))
        models["agents"]["qa_security"] = {"tier": "deep-reasoning"}
        explicit = resolve_models.resolve("A7", "opencode", tiers, models, ADAPTERS,
                                          overlay="qa_security")
        self.assertEqual((explicit["tier"], explicit["model"]),
                         ("deep-reasoning", "opencode-deep-reasoning"))

    def test_historical_anchors_and_general_actor_enums_are_not_swapped(self):
        for slug, original in (("frontend-engineer", "A7"), ("qa-engineer", "A6")):
            text = (ROOT / f"agents/{slug}.md").read_text()
            self.assertIn(f"references/agent-catalog.yaml#canonical_actors.{original}", text)
        actors = [f"A{i}" for i in range(1, 9)]
        self.assertEqual(REPO.schema("telemetry_event")["fields"]["actor_id"]["values"], actors)
        self.assertEqual(REPO.schema("progress")["fields"]["updated_by"]["values"], actors)
        self.assertEqual(REPO.schema("handoff")["fields"]["sender"]["values"][:8], actors)
        self.assertEqual(REPO.schema("story")["fields"]["owner_role"]["values"], ["A5", "A6"])

    def test_current_labels_and_explicit_breaking_transition(self):
        names = telemetry.Names(ROOT)
        self.assertEqual(names("A6"), "Frontend Engineer (`A6`)")
        self.assertEqual(names("A7"), "QA Engineer (`A7`)")
        index = (ROOT / "agents/INDEX.md").read_text()
        self.assertIn("| `A6` | [Frontend Engineer](frontend-engineer.md)", index)
        self.assertIn("| `A7` | [QA Engineer](qa-engineer.md)", index)
        naming = (ROOT / "core/naming.md").read_text()
        self.assertIn("RID-D01", naming)
        for rel in ("core/naming.md", "docs/product/v4/migration/role-id-alignment-v2.md"):
            text = (ROOT / rel).read_text()
            self.assertIn("role-id-alignment-v1", text)
            self.assertIn("role-id-alignment-v2", text)
            self.assertIn("provenance", text)
            self.assertIn("reports separate", text)


if __name__ == "__main__":
    unittest.main()
