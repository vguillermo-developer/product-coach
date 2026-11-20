"""Tests for PRD-product-coach-v4-engineering-standards-01 (AC-STD-001..004).

Run: python3 -m unittest discover -s tests -t .
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
WALKTHROUGH = ROOT / "tests/handoffs/fixtures/walkthroughs/W5-review-and-replan.json"
sys.path.insert(0, str(ROOT / "tools"))

import standards as std  # noqa: E402
import workflow_rules as wr  # noqa: E402
from yaml_subset import load_frontmatter  # noqa: E402

REPO = wr.Repo(ROOT)


def ids(result: dict, source: str | None = None) -> list[str]:
    return [e["rule_id"] for e in result["standards_effective"] if source is None or e["source"] == source]


def feedback(**overrides) -> dict:
    fb = {
        "failed_criteria": ["AC-S1-2"],
        "evidence": [{"ref": "src/config.py:12", "observation": "API token hard-coded"}],
        "required_change": "read the token from the secret store",
        "prior_attempts": [],
        "rejection_category": "standards_violation",
        "detected_in_step": "W5.2",
        "suspected_origin_step": "W5.2",
        "self_check_result": {"status": "own_step_ruled_out", "notes": "diff re-read"},
    }
    fb.update(overrides)
    return fb


def story(sid: str, refs: list[str]) -> dict:
    return {"story_id": sid, "prd_ref": "PRD-example-feature-01", "requirement_refs": ["FR-1"],
            "description": "d", "owner_role": "A5", "boundaries": [f"src/{sid}.py"], "depends_on": [],
            "parallel_group": "foundation", "standards_refs": refs,
            "acceptance_criteria": [{"id": f"{sid}-AC-1", "criterion": "works", "verification": "pytest"}]}


def review_scenario(failed_criteria: list[str]) -> dict:
    """W4 -> W5 -> W6 where A8 rejects story S1 once as a standards_violation."""
    scenario = json.loads(WALKTHROUGH.read_text())
    scenario["scenario_id"] = "standards-violation-review"
    review = scenario["events"][2]["handoff"]
    review["rejection_feedback"].update(failed_criteria=failed_criteria, rejection_category="standards_violation")
    return scenario


class DefaultStandardsTest(unittest.TestCase):
    """AC-STD-001: the 11 default files exist and validate against the format (STD-REQ-001, STD-REQ-002)."""

    def test_ac_std_001_defaults_valid(self):
        result = std.validate(ROOT)
        self.assertEqual(result["errors"], [])
        self.assertTrue(result["valid"])
        self.assertEqual(sorted(result["defaults"]), sorted(std.DEFAULT_FILES))
        self.assertEqual(len(std.DEFAULT_FILES), 11)

    def test_ac_std_001_rules_complete_and_ids_match_area(self):
        seen = set()
        for name, area in std.DEFAULT_FILES.items():
            path = ROOT / "standards" / f"{name}.md"
            parsed, errors = std.parse_file(path, name, "default")
            self.assertEqual(errors, [], name)
            fm = load_frontmatter(path.read_text())
            self.assertEqual(fm["id"], f"STD-{area}")
            self.assertEqual(fm["stack"], "any")
            self.assertTrue(4 <= len(parsed["rules"]) <= 8, f"{name}: {len(parsed['rules'])} rules")
            for rule in parsed["rules"]:
                self.assertRegex(rule["rule_id"], rf"^STD-{area}-\d{{3}}$")
                self.assertIn(rule["level"], ("must", "should"))
                for key in ("title", "rule", "rationale", "check"):
                    self.assertTrue(rule.get(key), f"{rule['rule_id']}: {key}")
                self.assertNotIn(rule["rule_id"], seen)
                seen.add(rule["rule_id"])

    def test_off_is_not_allowed_in_default_files(self):
        _, errors = std.parse_file(FIXTURES / "no-inherit/eng/standards/testing.md", "t", "default")
        self.assertTrue(any("level 'off'" in e for e in errors), errors)

    def test_seeded_format_errors_are_reported(self):
        result = std.validate(ROOT, FIXTURES / "invalid")
        self.assertFalse(result["valid"])
        joined = "\n".join(result["errors"])
        for expected in ("frontmatter key 'version' is missing", "applies_to must be", "STD-BRK-001: missing check",
                         "level 'could'", "STD-BRK-003: missing rationale", "does not match the file area STD-BRK",
                         "STD-BRK-002: duplicated rule ID", "STD-BRK-4: rule ID does not match",
                         "already defined in standards/broken.md", "must keep its id STD-TST"):
            self.assertIn(expected, joined)

    def test_checker_validates_default_standards(self):
        out = subprocess.run([sys.executable, str(ROOT / "tools/check_layout.py")], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)


class EffectiveStandardsTest(unittest.TestCase):
    """AC-STD-002: override per file and per rule, extension, level off, inherit_defaults (STD-REQ-003)."""

    @classmethod
    def setUpClass(cls):
        cls.defaults = std.effective(ROOT)

    def test_defaults_only_without_project(self):
        self.assertEqual(self.defaults["errors"], [])
        self.assertEqual({e["source"] for e in self.defaults["standards_effective"]}, {"default"})
        self.assertEqual(len(ids(self.defaults)), len(set(ids(self.defaults))))
        self.assertIn("STD-SEC-005", ids(self.defaults))

    def test_missing_config_means_defaults(self):
        result = std.effective(ROOT, FIXTURES / "no-config")
        self.assertFalse(result["config_found"])
        self.assertFalse(result["project_dir_found"])
        self.assertEqual(result["standards_path"], "docs/engineering/standards/")
        self.assertEqual(result["standards_effective"], self.defaults["standards_effective"])

    def test_ac_std_002_override_and_extension(self):
        result = std.effective(ROOT, FIXTURES / "override")
        self.assertEqual(result["errors"], [])
        effective = {e["rule_id"]: e for e in result["standards_effective"]}
        base = "docs/engineering/standards/"
        # Same-name file replaces the whole default file.
        self.assertEqual(result["replaced_files"], [{"default": "standards/testing.md", "project": f"{base}testing.md"}])
        self.assertEqual([r for r in effective if r.startswith("STD-TST-")], ["STD-TST-001", "STD-TST-101"])
        self.assertEqual(effective["STD-TST-001"]["source"], "project")
        # New file extends the set.
        self.assertEqual(effective["STD-TEAM-001"],
                         {"rule_id": "STD-TEAM-001", "level": "must", "source": "project",
                          "file": f"{base}team-conventions.md"})
        # Same rule ID replaces the default rule.
        self.assertEqual(effective["STD-SEC-006"],
                         {"rule_id": "STD-SEC-006", "level": "must", "source": "project",
                          "file": f"{base}security-overrides.md"})
        # level: off disables the rule and is reported.
        self.assertNotIn("STD-SEC-005", effective)
        self.assertEqual([d["rule_id"] for d in result["disabled"]], ["STD-SEC-005"])
        self.assertTrue(result["disabled"][0]["rationale"])
        self.assertEqual(sorted(o["rule_id"] for o in result["overridden_rules"]), ["STD-SEC-005", "STD-SEC-006"])
        # Untouched defaults stay.
        self.assertEqual(effective["STD-ARC-001"]["source"], "default")
        expected = (set(ids(self.defaults)) - {r for r in ids(self.defaults) if r.startswith("STD-TST-")}
                    - {"STD-SEC-005"}) | {"STD-TST-001", "STD-TST-101", "STD-TEAM-001"}
        self.assertEqual(set(effective), expected)

    def test_ac_std_002_inherit_defaults_false(self):
        result = std.effective(ROOT, FIXTURES / "no-inherit")
        self.assertEqual(result["errors"], [])
        self.assertFalse(result["inherit_defaults"])
        self.assertEqual(result["standards_effective"],
                         [{"rule_id": "STD-TST-001", "level": "must", "source": "project",
                           "file": "eng/standards/testing.md"}])
        self.assertEqual([d["rule_id"] for d in result["disabled"]], ["STD-TST-002"])

    def test_cli_outputs_json(self):
        out = subprocess.run([sys.executable, str(ROOT / "tools/standards.py"), "effective", "--project",
                              str(FIXTURES / "override")], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        data = json.loads(out.stdout)
        self.assertEqual(set(data["standards_effective"][0]), {"rule_id", "level", "source", "file"})
        bad = subprocess.run([sys.executable, str(ROOT / "tools/standards.py"), "validate", "--project",
                              str(FIXTURES / "invalid")], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 1)
        self.assertFalse(json.loads(bad.stdout)["valid"])


class ReviewCitationTest(unittest.TestCase):
    """AC-STD-003: a standards_violation cites the rule ID (STD-REQ-005, RF-005)."""

    def test_ac_std_003_without_rule_id_fails(self):
        errors = wr.validate("rejection_feedback", feedback(failed_criteria=["AC-S1-2"]), REPO)
        self.assertTrue(any("RF-005" in e for e in errors), errors)
        errors = wr.validate("rejection_feedback", feedback(failed_criteria=["std:security-01"]), REPO)
        self.assertTrue(any("RF-005" in e for e in errors), errors)

    def test_ac_std_003_with_rule_id_passes(self):
        cited = "STD-SEC-001"
        self.assertIn(cited, ids(std.effective(ROOT)))
        self.assertEqual(wr.validate("rejection_feedback", feedback(failed_criteria=[cited, "AC-S1-2"]), REPO), [])

    def test_other_categories_need_no_rule_id(self):
        self.assertEqual(wr.validate("rejection_feedback", feedback(rejection_category="code_defect"), REPO), [])

    def test_ac_std_003_review_rejection_in_walkthrough(self):
        bad = wr.walkthrough(review_scenario(["AC-S1-2"]), REPO)
        self.assertTrue(any("RF-005" in p for p in bad["problems"]), bad["problems"])
        self.assertEqual(bad["events"][2]["action"], "invalid_rejection")
        good = wr.walkthrough(review_scenario(["STD-SEC-001"]), REPO)
        self.assertEqual(good["problems"], [])
        self.assertEqual(good["outcome"], "completed")


class NoStandardsTest(unittest.TestCase):
    """AC-STD-004: without effective standards W4/W5 still run on A4 decisions (STD-REQ-006)."""

    def test_ac_std_004_none_effective(self):
        result = std.effective(ROOT, FIXTURES / "no-standards")
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["standards_effective"], [])
        self.assertTrue(result["none_effective"])

    def test_ac_std_004_plan_without_standards(self):
        self.assertEqual(wr.check_plan([story("S1", [])], REPO, standards_effective=[]), [])
        errors = wr.check_plan([story("S1", ["STD-TST-001"])], REPO, standards_effective=[])
        self.assertTrue(any("ST-006" in e for e in errors), errors)

    def test_story_refs_must_be_rule_ids(self):
        errors = wr.validate("story", story("S1", ["testing"]), REPO)
        self.assertTrue(any("standards_refs" in e for e in errors), errors)
        effective = std.effective(ROOT)["standards_effective"]
        self.assertEqual(wr.check_plan([story("S1", ["STD-TST-001"])], REPO, standards_effective=effective), [])

    def test_ac_std_004_review_against_a4_decisions(self):
        fb = feedback(failed_criteria=["A4-decision:TD-1"],
                      evidence=[{"ref": "src/S1.py:4", "observation": "uses a second cache, TD-1 chose one"}])
        self.assertEqual(wr.validate("rejection_feedback", fb, REPO), [])
        result = wr.walkthrough(review_scenario(["A4-decision:TD-1"]), REPO)
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["outcome"], "completed")
        self.assertEqual(result["final_workflow"], "W6")

    def test_standards_optional_in_w4(self):
        w4 = REPO.workflows["W4"]
        self.assertIn("Effective engineering standards (optional)", w4["entry_criteria"])
        scenario = copy.deepcopy(json.loads(WALKTHROUGH.read_text()))
        self.assertEqual(wr.walkthrough(scenario, REPO)["problems"], [])


if __name__ == "__main__":
    unittest.main()
