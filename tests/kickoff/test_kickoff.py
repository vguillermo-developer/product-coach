"""Tests for PRD-product-coach-v4-project-kickoff-01 (KO-001..KO-014, AC-KO-001..AC-KO-008).

Run: python3 -m unittest discover -s tests -t .
Scratch projects live under <root>/.productcoach/tmp/ (gitignored) and are removed after each test.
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
FIXTURES = Path(__file__).resolve().parent / "fixtures"
TOOL = ROOT / "tools" / "project_config.py"
sys.path.insert(0, str(ROOT / "tools"))

import project_config as pc  # noqa: E402
import telemetry  # noqa: E402
from workflow_rules import Repo  # noqa: E402
from yaml_subset import load_frontmatter, loads  # noqa: E402

REPO = Repo(ROOT)
SCRATCH = ROOT / ".productcoach" / "tmp"


def run_tool(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)


def snapshot(base: Path) -> dict[str, tuple[bytes, int]]:
    return {p.relative_to(base).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in sorted(base.rglob("*")) if p.is_file()}


class ScratchCase(unittest.TestCase):
    def setUp(self) -> None:
        SCRATCH.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="test-kickoff-", dir=SCRATCH))
        self.project = self.tmp / "project"
        self.project.mkdir()
        self.adapters = self.tmp / "adapters"  # no models.yaml: tiers only, like the repository today
        self.adapters.mkdir()
        self.ctx = pc.Context(ROOT, self.adapters)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_config(self, text: str) -> Path:
        path = self.project / pc.CONFIG_REL
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def map_harness(self, harness: str, tiers: dict) -> None:
        (self.adapters / harness).mkdir()
        body = "\n".join(f"  {tier}: {model}" for tier, model in tiers.items())
        (self.adapters / harness / "models.yaml").write_text(f"tiers:\n{body}\n")


class WorkflowDefinitionTest(unittest.TestCase):
    """KO-001, KO-002, KO-009, KO-011, KO-013: canonical definitions."""

    def test_ko_001_w0_steps(self) -> None:
        wf = REPO.workflows["W0"]
        self.assertEqual(wf["name"], "Project Kick-off")
        rows = [(s["step_id"], s["name"], tuple(s["actor"]), s["required_mode"], s["write_scope"]) for s in wf["steps"]]
        self.assertEqual(rows, [
            ("W0.1", "Configuration check", ("A1",), "ask", "none"),
            ("W0.2", "Path choice", ("A1",), "ask", "none"),
            ("W0.3", "Models", ("A1",), "ask", "none"),
            ("W0.4", "Technology and standards", ("A4",), "plan", "none"),
            ("W0.5", "Review and approval", ("A1",), "ask", "none"),
            ("W0.6", "Write and validate", ("A4",), "agent", "config"),
            ("W0.6", "Write and validate", ("A1",), "agent", "config"),
        ])
        self.assertEqual(wf["steps"][1]["condition"], "config_state=missing")
        for step in wf["steps"]:
            self.assertTrue(step["skill"] == ["configure-project"] and step["inputs"] and step["outputs"], step)
        self.assertIn("MAX_QUESTION_ROUNDS", wf["limits"])
        self.assertIn("stakeholder_decision", wf["telemetry_events"])

    def test_ko_002_entry_criteria_and_routing(self) -> None:
        for wid in ("W1", "W8"):
            criteria = " ".join(REPO.workflows[wid]["entry_criteria"])
            self.assertIn("Valid project configuration", criteria, wid)
            self.assertIn("routes to W0", criteria, wid)
            self.assertIn("W0", REPO.workflows[wid]["accept_targets"], wid)
        readme = (ROOT / "workflows/README.md").read_text()
        self.assertIn("| `kickoff-request` |", readme)
        self.assertIn("| `W0` · `W0.1` | `edit` mode when a configuration exists", readme)
        self.assertIn("| `W0` | Project Kick-off | `workflows/W0-project-kickoff.md` |", readme)

    def test_ko_009_write_scope_config(self) -> None:
        modes = load_frontmatter((ROOT / "core/modes.md").read_text())
        self.assertIn("config", modes["write_scopes"])
        for agent_id, default in (("A1", "ask"), ("A4", "plan")):
            agent = REPO.agents[agent_id]
            self.assertIn("agent(config)", agent["allowed_modes"], agent_id)
            self.assertEqual(agent["default_mode"], default, agent_id)
            self.assertIn("configure-project", agent["skills"], agent_id)
        others = [a for a, fm in REPO.agents.items() if "agent(config)" in fm["allowed_modes"]]
        self.assertEqual(sorted(others), ["A1", "A4"])
        schema = loads((ROOT / "core/schemas/workflow.v1.yaml").read_text())
        self.assertIn("config", schema["step_fields"]["write_scope"])

    def test_ko_011_schema_rules(self) -> None:
        schema = loads((ROOT / "core/schemas/project_config.v1.yaml").read_text())
        rules = " ".join(schema["rules"])
        self.assertIn("The file is mandatory", rules)
        self.assertIn("Missing keys mean defaults", rules)
        self.assertIn("Unknown keys are errors", rules)
        self.assertNotIn("Missing file or missing keys mean defaults.", schema["rules"])
        self.assertEqual(schema["minimal"] + "\n", pc.MINIMAL_TEXT)

    def test_ko_013_a4_never_addresses_the_stakeholder(self) -> None:
        self.assertIn("address_stakeholder_directly", REPO.agents["A4"]["must_not_do"])
        w0 = (ROOT / "workflows/W0-project-kickoff.md").read_text()
        self.assertIn("`A4` never addresses the stakeholder", w0)

    def test_ko_014_no_new_setting(self) -> None:
        fields = loads((ROOT / "core/schemas/project_config.v1.yaml").read_text())["fields"]
        declared = {key.split(".")[0] for key in fields}
        self.assertEqual(declared, set(pc.TOP_KEYS))
        self.assertEqual({k.split(".")[1] for k in fields if k.startswith("standards.")}, set(pc.STANDARDS_KEYS))
        self.assertEqual({k.split(".")[1] for k in fields if k.startswith("models.")}, set(pc.MODELS_KEYS))


class EntryTest(ScratchCase):
    """AC-KO-001, AC-KO-008: W1 and W8.1 do not start without a valid configuration."""

    def test_ac_ko_001_missing_config_routes_to_w0(self) -> None:
        for wid in ("W1", "W8"):
            result = pc.entry(wid, self.project, self.ctx)
            self.assertFalse(result["start"], wid)
            self.assertEqual((result["route"], result["route_step"], result["kickoff_mode"]), ("W0", "W0.1", "create"))
            self.assertEqual(result["config_state"], "missing")
        self.assertFalse((self.project / pc.CONFIG_REL).exists())
        cli = run_tool("entry", "W1", "--project", str(self.project))
        self.assertEqual(cli.returncode, 1)
        self.assertEqual(json.loads(cli.stdout)["route"], "W0")

    def test_valid_config_starts(self) -> None:
        self.write_config(pc.MINIMAL_TEXT)
        result = pc.entry("W1", self.project, self.ctx)
        self.assertTrue(result["start"])
        self.assertNotIn("route", result)

    def test_ac_ko_008_invalid_config_proposes_edit_without_overwrite(self) -> None:
        path = self.write_config("schema: project_config.v1\nmodels:\n  profle: team\n")
        before = path.read_bytes()
        result = pc.entry("W1", self.project, self.ctx)
        self.assertFalse(result["start"])
        self.assertEqual((result["route"], result["kickoff_mode"], result["config_state"]), ("W0", "edit", "invalid"))
        self.assertFalse(result["overwrite_without_confirmation"])
        self.assertTrue(any(e.startswith("models.profle: unknown key") for e in result["errors"]), result["errors"])
        self.assertEqual(pc.effective(self.project, self.ctx)["kickoff_mode"], "edit")
        refused = pc.write_default(self.project, ctx=self.ctx)
        self.assertFalse(refused["written"])
        self.assertIn("explicit stakeholder confirmation", refused["errors"][0])
        self.assertEqual(path.read_bytes(), before)
        cli = run_tool("write-default", "--project", str(self.project))
        self.assertEqual(cli.returncode, 1)
        self.assertEqual(path.read_bytes(), before)
        confirmed = pc.write_default(self.project, force=True, ctx=self.ctx)
        self.assertTrue(confirmed["written"])
        self.assertEqual(path.read_text(), pc.MINIMAL_TEXT)


class DefaultsPathTest(ScratchCase):
    """AC-KO-002, KO-003: the defaults path writes exactly the minimal configuration."""

    def test_ac_ko_002_minimal_file_byte_identical(self) -> None:
        cli = run_tool("write-default", "--project", str(self.project))
        self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)
        path = self.project / pc.CONFIG_REL
        self.assertEqual(path.read_bytes(), b"schema: project_config.v1\nmodels:\n  profile: default\n")
        self.assertEqual(run_tool("validate", "--project", str(self.project)).returncode, 0)
        values = pc.effective(self.project, self.ctx)["values"]
        self.assertEqual(values["models.profile"], {"value": "default", "source": "project"})
        self.assertEqual(values["standards.path"]["source"], "default")
        self.assertEqual(values["models.agents.A4.tier"], {"value": "deep-reasoning", "source": "default"})


class EditModeTest(ScratchCase):
    """AC-KO-003, KO-004: edit changes only the approved keys; every other value keeps its source."""

    CONFIG = ("schema: project_config.v1\nstandards:\n  inherit_defaults: true\nmodels:\n  profile: team-a\n"
              "  agents:\n    A4: { tier: deep-reasoning }\n")

    def test_ac_ko_003_change_one_agent_model(self) -> None:
        path = self.write_config(self.CONFIG)
        before = pc.effective(self.project, self.ctx)["values"]
        result = pc.set_values(self.project, ["models.agents.A5.tier=fast"], ctx=self.ctx)
        self.assertTrue(result["written"], result)
        self.assertEqual([c["key"] for c in result["changed"]], ["models.agents.A5.tier"])
        after = pc.effective(self.project, self.ctx)["values"]
        self.assertEqual(after.pop("models.agents.A5.tier"), {"value": "fast", "source": "project"})
        self.assertEqual(before.pop("models.agents.A5.tier"), {"value": "balanced", "source": "default"})
        self.assertEqual(after, before)
        old, new = loads(self.CONFIG), loads(path.read_text())
        self.assertEqual(new["models"]["agents"].pop("A5"), {"tier": "fast"})
        self.assertEqual(new, old)
        self.assertTrue(pc.validate(self.project, self.ctx)["valid"])

    def test_invalid_change_is_not_written(self) -> None:
        path = self.write_config(self.CONFIG)
        result = pc.set_values(self.project, ["models.agents.A5.tier=ultra"], ctx=self.ctx)
        self.assertFalse(result["written"])
        self.assertIn("models.agents.A5.tier: unknown tier 'ultra'", result["errors"][0])
        self.assertEqual(path.read_text(), self.CONFIG)

    def test_unset_returns_to_default_and_fixes_a_typo(self) -> None:
        self.write_config("schema: project_config.v1\nmodels:\n  profile: default\n  agents:\n    A9: { tier: fast }\n")
        self.assertFalse(pc.validate(self.project, self.ctx)["valid"])
        result = pc.set_values(self.project, [], ["models.agents.A9"], ctx=self.ctx)
        self.assertTrue(result["written"], result)
        self.assertEqual((self.project / pc.CONFIG_REL).read_text(), pc.MINIMAL_TEXT)

    def test_malformed_tier_is_reported_not_raised(self) -> None:
        self.write_config("schema: project_config.v1\nmodels:\n  profile: default\n  agents:\n    A5:\n      tier: [fast]\n")
        result = pc.validate(self.project, self.ctx)
        self.assertFalse(result["valid"])
        self.assertTrue(any(e.startswith("models.agents.A5.tier: must be a tier name") for e in result["errors"]),
                        result["errors"])
        self.assertEqual(pc.entry("W1", self.project, self.ctx)["route"], "W0")

    def test_set_refuses_a_non_map_config(self) -> None:
        path = self.write_config("- a\n- b\n")
        result = pc.set_values(self.project, ["models.profile=x"], ctx=self.ctx)
        self.assertFalse(result["written"])
        self.assertIn("explicit stakeholder confirmation", result["errors"][0])
        self.assertEqual(path.read_text(), "- a\n- b\n")

    def test_w0_6_new_standards_path_after_a4_writes_files(self) -> None:
        self.write_config(pc.MINIMAL_TEXT)
        refused = pc.set_values(self.project, ["standards.path=docs/eng/"], ctx=self.ctx)
        self.assertFalse(refused["written"])
        std_dir = self.project / "docs/eng"
        std_dir.mkdir(parents=True)
        shutil.copy(FIXTURES / "drafts" / "stack.md", std_dir / "stack.md")
        written = pc.set_values(self.project, ["standards.path=docs/eng/"], ctx=self.ctx)
        self.assertTrue(written["written"], written)
        self.assertTrue(pc.validate(self.project, self.ctx)["valid"])

    def test_create_mode_starts_from_minimal(self) -> None:
        result = pc.set_values(self.project, ["models.profile=experiment-1"], ctx=self.ctx)
        self.assertTrue(result["written"])
        self.assertEqual(result["kickoff_mode"], "create")
        self.assertEqual((self.project / pc.CONFIG_REL).read_text(),
                         "schema: project_config.v1\nmodels:\n  profile: experiment-1\n")

    def test_ko_008_concrete_models_only_from_adapter_mapping(self) -> None:
        offer = self.ctx.offered_models()
        self.assertTrue(all(offer[h]["models"] is None for h in pc.HARNESSES), offer)
        self.map_harness("copilot", {"deep-reasoning": "model-d", "balanced": "model-b", "fast": "model-f"})
        offer = self.ctx.offered_models()
        self.assertEqual(offer["copilot"]["models"], ["model-b", "model-d", "model-f"])
        self.assertIsNone(offer["opencode"]["models"])
        self.write_config(pc.MINIMAL_TEXT)
        ok = pc.set_values(self.project, ["models.agents.A5.model.copilot=model-b",
                                          "models.tiers.balanced.copilot=model-d"], ctx=self.ctx)
        self.assertTrue(ok["written"], ok)
        bad = pc.set_values(self.project, ["models.agents.A5.model.opencode=provider/model-x"], ctx=self.ctx)
        self.assertFalse(bad["written"])
        self.assertIn("adapters/opencode/models.yaml", bad["errors"][0])
        values = pc.effective(self.project, self.ctx)["values"]
        self.assertEqual(values["models.tiers.fast.copilot"], {"value": "model-f", "source": "default"})
        self.assertEqual(values["models.tiers.balanced.copilot"], {"value": "model-d", "source": "project"})


class ValidateTest(ScratchCase):
    """AC-KO-005, KO-010: each rejection names its key path."""

    def test_context_never_accepts_generated_index_as_role_or_tier_override(self):
        source = self.tmp / 'source'
        (source / 'agents').mkdir(parents=True)
        (source / 'agents/original-role.md').write_text(
            '---\nkind: agent\nid: A42\nmodel_tier: balanced\n---\n')
        for generated_id in ('A9', 'A42'):
            (source / 'agents/INDEX.md').write_text(
                f'---\nkind: agent\nid: {generated_id}\nmodel_tier: fast\n---\n')
            ctx = pc.Context(source, self.adapters)
            self.assertEqual(ctx.agent_tiers, {'A42': 'balanced'})
            config = {'schema': pc.SCHEMA_ID, 'models': {'agents': {'A9': {'tier': 'fast'}}}}
            self.assertTrue(pc.validate_data(config, self.project, ctx))
            config['models']['agents'] = {'A42': {'tier': 'fast'}}
            self.assertEqual(pc.validate_data(config, self.project, ctx), [])

    def assertRejects(self, text: str, expected: str) -> None:
        self.write_config(text)
        result = pc.validate(self.project, self.ctx)
        self.assertFalse(result["valid"])
        self.assertEqual(result["config_state"], "invalid")
        self.assertTrue(any(e.startswith(expected) for e in result["errors"]), result["errors"])

    def test_ac_ko_005_rejections(self) -> None:
        base = "schema: project_config.v1\n"
        self.assertRejects(base + "models:\n  profile: default\n  agnets: {}\n", "models.agnets: unknown key")
        self.assertRejects(base + "telemetry:\n  project_id: x\n", "telemetry: unknown key")
        self.assertRejects(base + "standards:\n  inherit: true\n", "standards.inherit: unknown key")
        self.assertRejects(base + "models:\n  agents:\n    A9: { tier: fast }\n", "models.agents.A9: unknown agent id")
        self.assertRejects(base + "models:\n  agents:\n    A4: { tier: ultra }\n", "models.agents.A4.tier: unknown tier")
        self.assertRejects(base + "models:\n  agents:\n    A4: { tier: fast, temperature: 1 }\n",
                           "models.agents.A4.temperature: unknown key")
        self.assertRejects(base + "models:\n  tiers:\n    ultra: { copilot: m }\n", "models.tiers.ultra: unknown tier")
        self.assertRejects(base + "models:\n  agents:\n    A5:\n      model: { copilot: model-x }\n",
                           "models.agents.A5.model.copilot: model 'model-x' cannot be checked")
        self.assertRejects(base + "models:\n  agents:\n    A5:\n      model: { vscode: model-x }\n",
                           "models.agents.A5.model.vscode: unknown harness")
        self.assertRejects("models:\n  profile: default\n", "schema: required key is missing")
        self.assertRejects("schema: project_config.v2\n", "schema: 'project_config.v2'")
        self.assertRejects(base + "standards:\n  path: docs/missing/\n", "standards.path: directory 'docs/missing/'")
        self.assertRejects(base + "standards:\n  inherit_defaults: maybe\n", "standards.inherit_defaults: must be a boolean")

    def test_model_not_in_mapping(self) -> None:
        self.map_harness("copilot", {"balanced": "model-b"})
        self.assertRejects("schema: project_config.v1\nmodels:\n  agents:\n    A5:\n      model: { copilot: model-x }\n",
                           "models.agents.A5.model.copilot: model 'model-x' is not in the adapter mapping")

    def test_overlay_and_valid_config(self) -> None:
        self.write_config("schema: project_config.v1\nmodels:\n  profile: p\n  agents:\n"
                          "    qa_security: { tier: deep-reasoning }\n    A2: { tier: balanced }\n")
        self.assertEqual(pc.validate(self.project, self.ctx)["errors"], [])

    def test_cli_exit_codes(self) -> None:
        self.write_config("schema: project_config.v1\nbogus: 1\n")
        cli = run_tool("validate", "--project", str(self.project))
        self.assertEqual(cli.returncode, 1)
        self.assertIn("bogus: unknown key", cli.stdout)

    def test_ko_007_draft_standards_follow_the_format(self) -> None:
        std_dir = self.project / "docs/engineering/standards"
        std_dir.mkdir(parents=True)
        for name in ("stack.md", "project.md"):
            shutil.copy(FIXTURES / "drafts" / name, std_dir / name)
        self.write_config("schema: project_config.v1\nstandards:\n  path: docs/engineering/standards/\n"
                          "models:\n  profile: default\n")
        self.assertEqual(pc.validate(self.project, self.ctx)["errors"], [])
        import standards as standards_tool
        eff = standards_tool.effective(ROOT, self.project)
        ids = {(r["rule_id"], r["source"]) for r in eff["standards_effective"]}
        self.assertIn(("STD-STK-001", "project"), ids)
        self.assertIn(("STD-PRJ-001", "project"), ids)
        self.assertIn(("STD-TST-001", "default"), ids)  # drafts extend the defaults
        broken = (std_dir / "stack.md").read_text().replace("- rationale: Detected in `package.json`", "- note: x")
        (std_dir / "stack.md").write_text(broken)
        errors = pc.validate(self.project, self.ctx)["errors"]
        self.assertTrue(any(e.startswith("standards: ") and "STD-STK-002: missing rationale" in e for e in errors), errors)


class DetectTest(ScratchCase):
    """AC-KO-004, KO-005: stack facts cite evidence files; the repository is unchanged."""

    EXPECTED = {
        ("language", "TypeScript"), ("runtime", "Node.js"), ("runtime", "Node.js >=20"), ("framework", "React"),
        ("framework", "Express"), ("package_manager", "npm"), ("test", "Jest"), ("lint", "ESLint"),
        ("format", "Prettier"), ("container", "Docker"), ("ci", "GitHub Actions"),
        ("layout", "top-level directory src/"),
    }

    def test_ac_ko_004_stack_facts_with_evidence(self) -> None:
        repo = FIXTURES / "stack-repo"
        before = snapshot(repo)
        result = pc.detect(repo)
        self.assertFalse(result["empty"])
        facts = {(f["area"], f["fact"]): f["evidence"] for f in result["facts"]}
        self.assertEqual(set(facts), self.EXPECTED)
        for fact, evidence in facts.items():
            self.assertTrue(evidence, fact)
            for rel in evidence:
                self.assertTrue((repo / rel).exists(), (fact, rel))
        self.assertEqual(facts[("language", "TypeScript")], ["package.json", "tsconfig.json"])
        self.assertEqual(facts[("ci", "GitHub Actions")], [".github/workflows/ci.yml"])
        self.assertEqual(facts[("lint", "ESLint")], [".eslintrc.json", "package.json"])
        self.assertEqual(snapshot(repo), before)
        cli = run_tool("detect", "--project", str(repo))
        self.assertEqual(cli.returncode, 0)
        self.assertEqual(json.loads(cli.stdout)["facts"], result["facts"])
        self.assertEqual(snapshot(repo), before)

    def test_empty_repository_asks_instead(self) -> None:
        result = pc.detect(self.project)
        self.assertTrue(result["empty"])
        self.assertEqual(result["facts"], [])
        self.assertIn("intended technology", result["next"])

    def test_python_repository(self) -> None:
        (self.project / "pyproject.toml").write_text(
            '[project]\nrequires-python = ">=3.11"\ndependencies = ["fastapi>=0.110"]\n\n[tool.ruff]\nline-length = 100\n')
        facts = {(f["area"], f["fact"]) for f in pc.detect(self.project)["facts"]}
        self.assertTrue({("language", "Python"), ("runtime", "Python >=3.11"), ("framework", "FastAPI"),
                         ("lint", "Ruff")} <= facts, facts)


class TelemetryTest(ScratchCase):
    """AC-KO-007, KO-012: kick-off events use work_id=kickoff and pass telemetry validate."""

    STEPS = [("s1", "W0.1", "A1", "ask"), ("s2", "W0.3", "A1", "ask"), ("s3", "W0.4", "A4", "plan"),
             ("s4", "W0.5", "A1", "ask"), ("s5", "W0.6", "A1", "agent(config)"), ("s6", "W0.6", "A4", "agent(config)")]

    def events(self) -> list[dict]:
        common = {"trace_id": "kickoff-20261120T100000Z", "workflow_id": "W0"}
        model = {"harness": "harness-a", "model_profile": "default", "model_tier": "balanced",
                 "model_requested": "session", "model_actual": "session", "model_source": "default",
                 "execution_mode": "sequential_pack", "independence": "not_required"}
        events = []
        for span, step, actor, mode in self.STEPS:
            base = {**common, **model, "span_id": span, "step_id": step, "actor_id": actor, "required_mode": mode}
            events.append({**base, "event_type": "step_start", "iteration": 1})
            events.append({**base, "event_type": "step_end", "iteration": 1, "outcome": "completed",
                           "token_usage_source": "unavailable"})
        events += [
            {**common, "event_type": "handoff", "span_id": "h1", "parent_span_id": "s3", "step_id": "W0.3",
             "actor_id": "A1", "handoff_id": "ho-1", "from_workflow": "W0", "to_workflow": "W0", "attempt": 1,
             "result": "accepted", "sender_span_id": "s2"},
            {**common, "event_type": "handoff", "span_id": "h2", "parent_span_id": "s4", "step_id": "W0.4",
             "actor_id": "A4", "handoff_id": "ho-2", "from_workflow": "W0", "to_workflow": "W0", "attempt": 1,
             "result": "accepted", "sender_span_id": "s3"},
            {**common, "event_type": "stakeholder_decision", "span_id": "d1", "parent_span_id": "s4",
             "step_id": "W0.5", "actor_id": "A1", "decision": "accept", "ref": "kickoff proposal"},
        ]
        return events

    def test_ac_ko_007_kickoff_events_validate(self) -> None:
        schema = telemetry.Schema(ROOT)
        result = telemetry.record(self.project, "kickoff", self.events(), schema)
        self.assertEqual(result["errors"], [])
        self.assertEqual(len(result["recorded"]), 15)
        lines = (self.project / ".productcoach/telemetry/kickoff/events.jsonl").read_text().splitlines()
        self.assertTrue(all(json.loads(line)["work_id"] == "kickoff" for line in lines))
        self.assertEqual({json.loads(line)["trace_id"] for line in lines}, {"kickoff-20261120T100000Z"})
        report = telemetry.validate(self.project, ["kickoff"], schema)
        self.assertEqual(report["errors"], [])
        cli = subprocess.run([sys.executable, str(ROOT / "tools/telemetry.py"), "validate", "--work-id", "kickoff",
                              "--root", str(self.project)], capture_output=True, text=True)
        self.assertEqual(cli.returncode, 0, cli.stdout + cli.stderr)

    def test_reserved_value_only(self) -> None:
        schema = telemetry.Schema(ROOT)
        for work_id in ("kickoff-2", "Kickoff", "W0"):
            self.assertTrue(telemetry.record(self.project, work_id, self.events()[:1], schema)["errors"], work_id)


class LayoutTest(ScratchCase):
    """AC-KO-006: check_layout passes with W0 and fails when a W0 agent step uses another scope."""

    @staticmethod
    def _ignore(src: str, names: list[str]) -> set[str]:
        path = Path(src)
        if path == ROOT:
            return {".git", ".idea", ".productcoach", "docs"} & set(names)
        if path == ROOT / "tests":
            return {n for n in names if n != "conformance"}
        return {"__pycache__"} & set(names)

    def check(self, root: Path) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(root / "tools/check_layout.py"), "--root", str(root)],
                              capture_output=True, text=True)

    def test_ac_ko_006(self) -> None:
        root = self.tmp / "root"
        shutil.copytree(ROOT, root, ignore=self._ignore)
        ok = self.check(root)
        self.assertEqual(ok.returncode, 0, ok.stdout)
        wf = root / "workflows/W0-project-kickoff.md"
        text = wf.read_text()
        old = "  actor: [A1]\n  skill: [configure-project]\n  required_mode: agent\n  write_scope: config\n"
        self.assertEqual(text.count(old), 1)
        wf.write_text(text.replace(old, old.replace("write_scope: config", "write_scope: tmp")).replace(
            "| `W0.6` | Write and validate | `A1` | `skills/configure-project` | `agent` | `config` |",
            "| `W0.6` | Write and validate | `A1` | `skills/configure-project` | `agent` | `tmp` |"))
        bad = self.check(root)
        self.assertEqual(bad.returncode, 1)
        self.assertIn("agent steps of W0 must declare write_scope config, got tmp (AC-KO-006)", bad.stdout)


if __name__ == "__main__":
    unittest.main()
