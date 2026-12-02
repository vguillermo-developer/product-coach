"""Tests for PRD-product-coach-v4-agent-roster-01 (AC-ROS-001..006).

Run: python3 -m unittest discover -s tests -t .
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(ROOT / "tools"))

import resolve_models  # noqa: E402

COPY_IGNORE = shutil.ignore_patterns(".git", ".idea", ".productcoach", "docs", "roster", "__pycache__")


def run_checker(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(root / "tools/check_layout.py"), "--root", str(root)],
                          capture_output=True, text=True)


class CanonicalModelRosterTest(unittest.TestCase):
    def test_generic_original_discovery_excludes_only_generated_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'agents').mkdir()
            original = root / 'agents/original-custom-role.md'
            original.write_text('---\nkind: agent\nid: A42\nmodel_tier: balanced\n---\n')
            (root / 'agents/overlays.md').write_text(
                '---\nkind: overlay_registry\noverlays: [custom]\ncustom_base_actors: [A42]\n---\n')
            for index in ('A9', 'A42'):
                (root / 'agents/INDEX.md').write_text(
                    f'---\nkind: agent\nid: {index}\nmodel_tier: fast\n---\n')
                self.assertEqual(resolve_models.load_agent_tiers(root), {'A42': 'balanced'})
                rows = resolve_models.resolve_all(root, None, root / 'adapters', ['opencode'])
                self.assertEqual([(r['agent'], r['tier']) for r in rows],
                                 [('A42', 'balanced'), ('A42:custom', 'balanced')])
            original.write_text(original.read_text().replace('balanced', 'fast'))
            self.assertEqual(resolve_models.load_agent_tiers(root), {'A42': 'fast'})


class CheckerTest(unittest.TestCase):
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

    def test_ac_ros_001_missing_frontmatter_key(self) -> None:
        self.edit("agents/ux.md", "multiplicity: single\n", "")
        self.assertFails("agents/ux.md: missing frontmatter key 'multiplicity'")

    def test_ac_ros_002_skill_outside_roster(self) -> None:
        self.edit("agents/qa-engineer.md", "skills: [validate-technical,", "skills: [validate-functional, validate-technical,")
        self.assertFails("agents/qa-engineer.md: role skills")

    def test_ac_ros_003_stakeholder_address(self) -> None:
        self.edit("agents/software-engineer.md", "## Must not do", "- Ask the stakeholder to confirm the story.\n\n## Must not do")
        self.assertFails("instructs addressing the stakeholder")

    def test_ac_ros_004_code_review_gate_on_a4(self) -> None:
        self.edit("agents/tech-lead.md", "  - replan\n", "  - replan\n  - code_review_gate\n")
        self.assertFails("agents/tech-lead.md: code_review_gate decision right must belong only to A8")

    def test_ac_ros_005_stale_index(self) -> None:
        self.edit("agents/code-reviewer.md", "display_name: Code Reviewer", "display_name: Reviewer")
        self.assertFails("agents/INDEX.md is missing or stale")

    def test_ros_004_intake_packet_only_for_a1(self) -> None:
        self.edit("agents/product-owner.md", "  - core/schemas/stakeholder_brief.v1.yaml\n",
                  "  - core/schemas/stakeholder_brief.v1.yaml\n  - core/schemas/intake_packet.v1.yaml\n")
        self.assertFails("agents/product-owner.md: only A1 may load intake_packet")

    def test_ros_006_mode_without_write_scope(self) -> None:
        self.edit("agents/ux.md", "allowed_modes: [plan, agent(tmp)]", "allowed_modes: [plan, agent]")
        self.assertFails("mode 'agent' must be ask, plan, or agent(docs|tmp|code|integration|config)")

    def test_ros_007_escalation_target(self) -> None:
        self.edit("agents/code-reviewer.md", "escalation_target: A4", "escalation_target: stakeholder")
        self.assertFails("agents/code-reviewer.md: escalation_target 'stakeholder' != roster 'A4'")

    def test_ros_010_model_tier(self) -> None:
        self.edit("agents/code-reviewer.md", "model_tier: deep-reasoning", "model_tier: balanced")
        self.assertFails("model_tier 'balanced' != default 'deep-reasoning'")


class ModelResolutionTest(unittest.TestCase):
    """AC-ROS-006: A5 concrete model and A4 tier override; everyone else stays at defaults."""

    def setUp(self) -> None:
        rows = resolve_models.resolve_all(ROOT, FIXTURES / "project", FIXTURES / "adapters",
                                          resolve_models.HARNESSES)
        self.rows = {(r["agent"], r["harness"]): r for r in rows}

    def test_profile_recorded(self) -> None:
        self.assertTrue(all(r["profile"] == "exp-a5-concrete" for r in self.rows.values()))

    def test_a5_concrete_model_only_on_its_harness(self) -> None:
        row = self.rows[("A5", "copilot")]
        self.assertEqual((row["model"], row["source"]), ("copilot-concrete-a5", "project_model"))
        for harness in ("opencode", "codex"):
            row = self.rows[("A5", harness)]
            self.assertEqual((row["tier"], row["model"], row["source"]), ("balanced", f"{harness}-balanced", "adapter_mapping"))

    def test_a4_tier_override(self) -> None:
        for harness in resolve_models.HARNESSES:
            row = self.rows[("A4", harness)]
            self.assertEqual((row["tier"], row["tier_source"], row["model"]), ("fast", "project_tier", f"{harness}-fast"))
            overlay = self.rows[("A4:committee_member", harness)]
            self.assertEqual(overlay["model"], f"{harness}-fast")

    def test_others_keep_defaults(self) -> None:
        defaults = {"A1": "balanced", "A2": "deep-reasoning", "A3": "balanced", "A6": "balanced",
                    "A7": "balanced", "A8": "deep-reasoning"}
        for agent, tier in defaults.items():
            for harness in resolve_models.HARNESSES:
                row = self.rows[(agent, harness)]
                self.assertEqual((row["tier"], row["tier_source"], row["model"], row["source"]),
                                 (tier, "default_tier", f"{harness}-{tier}", "adapter_mapping"))

    def test_tier_remap_and_session_fallback(self) -> None:
        models = {"tiers": {"balanced": {"codex": "codex-remap"}}}
        tiers = resolve_models.load_agent_tiers(ROOT)
        row = resolve_models.resolve("A1", "codex", tiers, models, FIXTURES / "adapters")
        self.assertEqual((row["model"], row["source"]), ("codex-remap", "project_tier_remap"))
        row = resolve_models.resolve("A1", "codex", tiers, {}, FIXTURES / "missing-adapters")
        self.assertEqual((row["model"], row["source"], row["profile"]), (None, "session_model", "default"))


if __name__ == "__main__":
    unittest.main()
