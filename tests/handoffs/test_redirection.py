"""Tests for PRD-product-coach-v4-audit-redirection-01 (AC-RED-001..AC-RED-011).

Run: python3 -m unittest discover -s tests -t .
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.handoffs.test_handoffs import COPY_IGNORE, FIXTURES, REPO, ROOT, run_checker

sys.path.insert(0, str(ROOT / "tools"))

import workflow_rules as wr  # noqa: E402
from yaml_subset import load_frontmatter  # noqa: E402


def story(sid: str, group: str, owner: str = "A5", boundaries=None, depends_on=None, resources=None) -> dict:
    data = {
        "story_id": sid, "prd_ref": "PRD-example-feature-01", "requirement_refs": ["FR-001"],
        "description": f"story {sid}", "owner_role": owner, "boundaries": boundaries or [f"src/{sid.lower()}/"],
        "depends_on": depends_on or [], "parallel_group": group, "standards_refs": [],
        "acceptance_criteria": [{"id": f"{sid}-AC-1", "criterion": "works", "verification": "pytest"}],
        "local_planner": "mandatory" if group != "foundation" else "optional",
    }
    if resources:
        data["shared_resources"] = resources
    return data


class NamingTest(unittest.TestCase):
    """AC-RED-001 (names exist) and AC-RED-002 (Product Coach presents Name (code))."""

    def test_every_named_element_has_a_name(self) -> None:
        for wid, wf in REPO.workflows.items():
            self.assertTrue(wf["name"], wid)
            names: dict[str, str] = {}
            for step in wf["steps"]:
                self.assertTrue(step.get("name"), f"{wid} {step['step_id']}")
                self.assertEqual(names.setdefault(step["step_id"], step["name"]), step["name"])
        for agent_id, agent in REPO.agents.items():
            self.assertTrue(agent["display_name"], agent_id)
        overlays = load_frontmatter((ROOT / "agents/overlays.md").read_text())
        for name in overlays["overlays"]:
            self.assertTrue(overlays[f"{name}_display_name"], name)
        limits_text = (ROOT / "core/limits.md").read_text()
        rows = re.findall(r"^\| `(MAX_[A-Z_]+)` \| \d+ \| ([^|]+) \|", limits_text, re.M)
        self.assertEqual({k for k, _ in rows}, set(REPO.limits))
        self.assertEqual(dict(rows)["MAX_QA_FIX_CYCLES"].strip(), "Validation fix cycles")

    def test_ac_red_002_product_coach_requires_name_code(self) -> None:
        text = (ROOT / "agents/product-coach.md").read_text()
        for section in ("## Stakeholder interaction", "## Output format"):
            start = text.index(section)
            body = text[start: text.find("\n## ", start + 1)]
            self.assertIn("Name (code)", body, section)
            self.assertIn("short description", body, section)
        self.assertIn("core/naming.md", load_frontmatter(text)["loads"])


class FreshnessRoutingTest(unittest.TestCase):
    """RED-005 and AC-RED-004 on the standard path."""

    def test_standard_path_outcomes(self) -> None:
        before = wr.freshness_outcome("conflict", "W4.6")
        self.assertEqual((before["next_step"], before["transition"], before["keep_code"], before["apply_pid_changes"]),
                         ("W2", ("READY", "TO REFINE"), False, False))
        closure = wr.freshness_outcome("conflict", "W7.2")
        self.assertEqual((closure["next_step"], closure["transition"], closure["keep_code"], closure["apply_pid_changes"]),
                         ("W2", ("QA", "TO REFINE"), True, False))
        self.assertEqual(wr.freshness_outcome("fresh", "W4.6")["next_step"], "W4.6")
        rebased = wr.freshness_outcome("rebased", "W7.2")
        self.assertTrue(rebased["update_pid_ref"] and rebased["semantic_check"] and rebased["apply_pid_changes"])
        self.assertFalse(wr.freshness_outcome("fresh", "W4.6")["apply_pid_changes"])

    def test_prd_transitions(self) -> None:
        self.assertTrue(wr.prd_transition_allowed("QA", "TO REFINE"))
        self.assertTrue(wr.prd_transition_allowed("READY", "TO REFINE"))
        self.assertFalse(wr.prd_transition_allowed("QA", "DRAFT"))
        self.assertFalse(wr.prd_transition_allowed("DONE", "TO REFINE"))
        self.assertTrue(wr.prd_transition_allowed("QA", "DRAFT", kind="increment"))

    def test_ac_red_004_conflict_walkthroughs(self) -> None:
        for name, step, keep in (("W4-freshness-conflict-back-to-w2.json", "W4.6", False),
                                 ("W7-freshness-conflict-keeps-code.json", "W7.2", True)):
            scenario = json.loads((FIXTURES / "walkthroughs" / name).read_text())
            result = wr.walkthrough(scenario, REPO)
            self.assertEqual(result["problems"], [], name)
            first = scenario["events"][0]
            self.assertEqual((first["handoff"]["result"], first["handoff"]["to_step"], first["next_workflow"]),
                             ("rejected", step, "W2"), name)
            self.assertEqual(result["events"][0]["effective_origin"], "W2", name)
            self.assertEqual(wr.freshness_outcome("conflict", step)["keep_code"], keep)

    def test_freshness_steps_exist_in_workflows(self) -> None:
        for wid, sid in (("W4", "W4.6"), ("W7", "W7.2"), ("W8", "W8.3"), ("W8", "W8.6")):
            steps = [s for s in REPO.workflows[wid]["steps"] if s["step_id"] == sid]
            self.assertTrue(any("check-pid-freshness" in s["skill"] and s["actor"] == ["A2"] for s in steps), sid)

    def test_ac_red_003_no_ready_pid_edit_outside_closure(self) -> None:
        for wid, wf in REPO.workflows.items():
            for step in wf["steps"]:
                if "maintain-pid" in step["skill"] and step["write_scope"] == "docs":
                    allowed = step["step_id"] in ("W7.2", "W8.6") or "PID in DRAFT or TO REFINE" in step.get("condition", "")
                    self.assertTrue(allowed, step["step_id"])


class ExecutionTest(unittest.TestCase):
    """RED-006/RED-007: AC-RED-005 and AC-RED-006."""

    def run_fixture(self, name: str) -> None:
        scenario = json.loads((FIXTURES / "executions" / name).read_text())
        result = wr.evaluate_executions(scenario, REPO)
        self.assertEqual([e["independence"] for e in result["executions"]], scenario["expect"]["independence"])
        self.assertEqual(result["stakeholder_warnings"], scenario["expect"]["stakeholder_warnings"])

    def test_ac_red_005_sequential_review_warns_once(self) -> None:
        self.run_fixture("AC-RED-005-sequential-review.json")

    def test_ac_red_006_shared_context(self) -> None:
        self.run_fixture("AC-RED-006-shared-context.json")

    def test_independence_outcome(self) -> None:
        self.assertEqual(wr.independence_outcome(True, "subagent", "p", "r"), "achieved")
        self.assertEqual(wr.independence_outcome(True, "subagent", "p", "p"), "not_achieved")
        self.assertEqual(wr.independence_outcome(True, "sequential_pack", "p", "r"), "not_achieved")
        self.assertEqual(wr.independence_outcome(False, "shared_context"), "not_required")
        with self.assertRaises(ValueError):
            wr.independence_outcome(True, "parallel")

    def test_required_steps(self) -> None:
        self.assertTrue(wr.step_requires_independence("W5", "W5.3", "A8", REPO))
        self.assertFalse(wr.step_requires_independence("W5", "W5.3", "A4", REPO))
        self.assertTrue(wr.step_requires_independence("W6", "W6.4", "A6", REPO))
        self.assertFalse(wr.step_requires_independence("W6", "W6.3", "A2", REPO))


class GitPolicyTest(unittest.TestCase):
    """RED-008/RED-009: AC-RED-007 and AC-RED-008."""

    def stories(self) -> list[dict]:
        return [story("S1", "foundation"), story("S2", "g1", depends_on=["S1"]),
                story("S3", "g1", owner="A7", depends_on=["S1"])]

    def test_ac_red_008_two_parallel_stories(self) -> None:
        self.assertEqual(wr.check_plan(self.stories(), REPO), [])
        plan = wr.worktree_plan("PRD-x-01", self.stories())
        self.assertEqual(plan["S1"], {"location": "main", "branch": None})
        self.assertEqual(plan["S2"], {"location": ".productcoach/worktrees/PRD-x-01/S2/", "branch": "pc/PRD-x-01/S2"})
        actions = wr.integration_sequence("PRD-x-01", self.stories())
        self.assertEqual(actions[0]["action"], "create_base")
        created = [a for a in actions if a["action"] == "create_worktree"]
        self.assertEqual([a["story"] for a in created], ["S2", "S3"])
        self.assertTrue(all(a["base"] == "pc/PRD-x-01/base" for a in created))
        integrated = [a for a in actions if a["action"] == "integrate"]
        self.assertEqual([(a["story"], a["target"], a["staged"], a["commit"]) for a in integrated],
                         [("S2", "main", False, None), ("S3", "main", False, None)])
        self.assertTrue(all(a["command"].endswith("| git apply") for a in integrated))
        removed = [a["branch"] for a in actions if a["action"] in ("remove_worktree_and_branch", "remove_base")]
        self.assertEqual(removed, ["pc/PRD-x-01/S2", "pc/PRD-x-01/S3", "pc/PRD-x-01/base"])
        self.assertEqual((actions[-1]["action"], actions[-1]["actor"], actions[-1]["target"]), ("integrated_review", "A8", "main"))
        last_removal = max(i for i, a in enumerate(actions) if a["action"].startswith("remove_"))
        self.assertLess(max(i for i, a in enumerate(actions) if a["action"] == "integrate"), last_removal)
        self.assertLess(last_removal, len(actions) - 1)
        # Commits: only the parallel implementers, each on its own temporary branch; never the main working tree.
        commits = {a["story"]: a["commit"]["branch"] for a in actions if a.get("commit")}
        self.assertEqual(commits, {"S2": "pc/PRD-x-01/S2", "S3": "pc/PRD-x-01/S3"})
        for a in actions:
            if a.get("commit"):
                self.assertEqual((a["action"], a["path"]), ("implement", plan[a["story"]]["location"]))
                self.assertNotEqual(a["path"], "main")
        self.assertIsNone(next(a for a in actions if a.get("story") == "S1" and a["action"] == "implement")["commit"])
        for s in self.stories():
            if plan[s["story_id"]]["branch"]:
                self.assertEqual(wr.validate("story", {**s, "worktree": plan[s["story_id"]]["location"],
                                                      "branch": plan[s["story_id"]]["branch"]}, REPO), [])

    def test_sequential_plan_has_no_git_actions(self) -> None:
        actions = wr.integration_sequence("PRD-x-01", [story("S1", "foundation"), story("S2", "g1", depends_on=["S1"])])
        self.assertEqual([a["action"] for a in actions], ["implement", "story_review", "implement", "story_review",
                                                          "integrated_review"])
        self.assertFalse(any(a.get("commit") for a in actions))

    def test_temporary_base_snapshots_untracked_files_in_a_temporary_index(self) -> None:
        clean = wr.integration_sequence("PRD-x-01", self.stories())[0]["commands"]
        self.assertEqual(clean, ["git branch pc/PRD-x-01/base HEAD"])
        dirty = "\n".join(wr.integration_sequence("PRD-x-01", self.stories(), clean_main_tree=False)[0]["commands"])
        self.assertIn('GIT_INDEX_FILE="$idx" git add -A', dirty)
        self.assertIn("git commit-tree", dirty)
        self.assertNotIn("stash", dirty)
        for a in wr.integration_sequence("PRD-x-01", self.stories(), clean_main_tree=False):
            if a["action"] == "integrate":
                self.assertNotRegex(a["command"], r"--index|--3way|--cached|merge")


@unittest.skipIf(shutil.which("git") is None, "git not available")
class GitPolicyEndToEndTest(unittest.TestCase):
    """AC-RED-008 executed in a scratch repository with the commands of `integration_sequence`."""

    WORK = "PRD-x-01"

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
        self.sh("git init -q -b main")
        self.write(".gitignore", ".productcoach/worktrees/\n")
        for name in ("a.txt", "b.txt", "c.txt", "shared.txt"):
            self.write(name, f"{name}\n")
        self.sh("git add -A && git commit -q -m init")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def sh(self, cmd: str, cwd: Path | None = None) -> str:
        result = subprocess.run(["bash", "-c", "set -euo pipefail\n" + cmd], cwd=cwd or self.repo, env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, f"{cmd}\n{result.stderr}")
        return result.stdout

    def write(self, rel: str, text: str, root: Path | None = None, append: bool = False) -> None:
        path = (root or self.repo) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a" if append else "w") as handle:
            handle.write(text)

    def state(self) -> tuple[str, str, str]:
        return (self.sh("git rev-parse HEAD"), self.sh("git symbolic-ref HEAD"), self.sh("git ls-files -s"))

    def run_plan(self, clean_main_tree: bool) -> list[dict]:
        stories = [story("S1", "foundation"), story("S2", "g1", depends_on=["S1"]),
                   story("S3", "g1", owner="A7", depends_on=["S1"])]
        actions = wr.integration_sequence(self.WORK, stories, clean_main_tree=clean_main_tree)
        edits = {"S2": ("b.txt", "s2/new.txt"), "S3": ("c.txt", "s3/new.txt")}
        for a in actions:
            if a["action"] == "create_base":
                self.sh("\n".join(a["commands"]))
            elif a["action"] == "create_worktree":
                self.sh(a["command"])
            elif a["action"] == "implement" and a["commit"]:
                worktree = self.repo / a["path"]
                changed, new = edits[a["story"]]
                self.write(changed, f"{a['story']} edit\n", worktree, append=True)
                self.write(new, f"{a['story']} new\n", worktree)
                self.sh(a["commit"]["command"] + f" -q -m '{a['story']}'", cwd=worktree)
                self.assertEqual(self.sh("git rev-parse --abbrev-ref HEAD", cwd=worktree).strip(), a["commit"]["branch"])
                self.assertEqual(self.sh("git status --porcelain", cwd=worktree), "")
            elif a["action"] == "integrate":
                diff = self.sh(a["command"].split(" | ")[0])
                self.assertIn(f"{a['story']} edit", diff, "the story branch has content to integrate")
                self.sh(a["command"])
            elif a["action"] in ("remove_worktree_and_branch", "remove_base"):
                self.sh("\n".join(a["commands"]))
        return actions

    def assert_integrated(self, before: tuple[str, str, str]) -> None:
        self.assertEqual(self.state(), before, "HEAD, branch, and the stakeholder's index are unchanged")
        self.assertEqual(self.sh("git branch --list 'pc/*'"), "")
        self.assertEqual(len(self.sh("git worktree list").splitlines()), 1)
        self.assertIn("S2 edit", (self.repo / "b.txt").read_text())
        self.assertIn("S3 edit", (self.repo / "c.txt").read_text())
        self.assertTrue((self.repo / "s2/new.txt").is_file() and (self.repo / "s3/new.txt").is_file())
        status = self.sh("git status --porcelain")
        for line in (" M b.txt", " M c.txt", "?? s2/", "?? s3/"):
            self.assertIn(line, status)

    def test_clean_main_tree(self) -> None:
        before = self.state()
        self.run_plan(clean_main_tree=True)
        self.assert_integrated(before)

    def test_uncommitted_foundation_in_main_tree(self) -> None:
        self.write("a.txt", "foundation\n", append=True)
        self.write("lib/foundation.txt", "foundation new\n")
        self.write("shared.txt", "staged by stakeholder\n", append=True)
        self.sh("git add shared.txt")
        before = self.state()
        self.run_plan(clean_main_tree=False)
        self.assert_integrated(before)
        self.assertIn("foundation", (self.repo / "a.txt").read_text())
        self.assertTrue((self.repo / "lib/foundation.txt").is_file())
        self.assertIn("M  shared.txt", self.sh("git status --porcelain"))

    def test_conflict_is_atomic_and_worktree_with_uncommitted_work_is_kept(self) -> None:
        stories = [story("S2", "g1"), story("S3", "g1", owner="A7")]
        actions = wr.integration_sequence(self.WORK, stories)
        self.sh("\n".join(actions[0]["commands"]))
        self.sh(actions[1]["command"])
        worktree = self.repo / actions[1]["path"]
        self.write("a.txt", "story\n", worktree)
        self.write("z.txt", "story new\n", worktree)
        self.sh("git add -A && git commit -q -m S2", cwd=worktree)
        self.write("a.txt", "main edit\n")
        integrate = next(a for a in actions if a["action"] == "integrate" and a["story"] == "S2")
        result = subprocess.run(["bash", "-c", f"set -o pipefail; {integrate['command']}"], cwd=self.repo,
                                env=self.env, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.repo / "a.txt").read_text(), "main edit\n")
        self.assertFalse((self.repo / "z.txt").exists(), "nothing applied on failure")
        self.write("b.txt", "uncommitted\n", worktree, append=True)
        removal = subprocess.run(["git", "worktree", "remove", actions[1]["path"]], cwd=self.repo, env=self.env,
                                 capture_output=True, text=True)
        self.assertNotEqual(removal.returncode, 0, "uncommitted story work is never deleted")

    def test_shared_resources_run_sequentially(self) -> None:
        stories = [story("S1", "g1", resources=["postgres:test-db"]), story("S2", "g1", resources=["postgres:test-db"])]
        self.assertTrue(any(e.startswith("ST-005") for e in wr.check_plan(stories, REPO)))

    def test_integration_steps_belong_to_a4(self) -> None:
        for wid, wf in REPO.workflows.items():
            for step in wf["steps"]:
                if step["write_scope"] == "integration":
                    self.assertEqual(step["actor"], ["A4"], f"{wid} {step['step_id']}")


class RecoveryAndCleanupTest(unittest.TestCase):
    """RED-010/RED-011: AC-RED-009 and AC-RED-010."""

    def progress(self) -> dict:
        return wr.parse_progress((FIXTURES / "progress/W5-in-review.md").read_text())

    def test_ac_red_009_resume_at_recorded_step(self) -> None:
        result = wr.resume_point(self.progress(), REPO)
        self.assertEqual(result["errors"], [])
        self.assertEqual((result["workflow"], result["step"], result["step_name"]), ("W5", "W5.2", "Story review"))
        self.assertEqual(result["skip"], ["W5.1"], "completed steps are not repeated")
        self.assertEqual(result["open_handoffs"], ["ho-PRD-example-feature-01-W5-W5-A5-A8-1"])

    def test_completed_current_step_moves_on(self) -> None:
        progress = {**self.progress(), "current_step": "W5.2", "last_completed_step": "W5.2"}
        self.assertEqual(wr.resume_point(progress, REPO)["step"], "W5.3")

    def test_inconsistent_progress_is_rejected(self) -> None:
        behind = {**self.progress(), "current_step": "W5.1", "last_completed_step": "W5.2"}
        self.assertTrue(wr.resume_point(behind, REPO)["errors"])
        foreign = {**self.progress(), "current_step": "W6.1"}
        self.assertTrue(wr.resume_point(foreign, REPO)["errors"])
        incomplete = dict(self.progress())
        del incomplete["next_action"]
        self.assertTrue(wr.resume_point(incomplete, REPO)["errors"])

    def test_ac_red_010_cleanup_blocked_until_check_passes(self) -> None:
        record = {"implementation_record_ref": "PRD-x-01.md#implementation-record", "technical_decisions_recorded": True,
                  "lasting_constraints": "none", "test_refs": ["tests/test_x.py"], "validation_report_ref": "report.md"}
        self.assertEqual(wr.cleanup_allowed(record), (True, []))
        for key, value in (("implementation_record_ref", ""), ("technical_decisions_recorded", False),
                           ("lasting_constraints", "pending_approval"), ("test_refs", []), ("validation_report_ref", None)):
            allowed, missing = wr.cleanup_allowed({**record, key: value})
            self.assertFalse(allowed, key)
            self.assertTrue(missing[0].startswith(key), missing)


class DocumentsTest(unittest.TestCase):
    """AC-RED-011 and the document model."""

    def test_ac_red_011_write_prd(self) -> None:
        text = (ROOT / "skills/write-prd/SKILL.md").read_text()
        for term in ("pid_ref", "PID changes", "corrects", "correction_class", "avoidable", "new_information"):
            self.assertIn(term, text)

    def test_document_model(self) -> None:
        text = (ROOT / "core/document-model.md").read_text()
        for term in ("baseline: target | accepted", "| `QA -> TO REFINE` |", "correction_class", "commit_authorization"):
            self.assertIn(term, text)
        self.assertIn("experimental hypothesis", (ROOT / "core/models.md").read_text())


class RedirectionCheckerTest(unittest.TestCase):
    """AC-RED-001, AC-RED-003, AC-RED-007, RED-007, and write_scope=integration through tools/check_layout.py."""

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

    def test_ac_red_001_missing_names(self) -> None:
        self.edit("agents/code-reviewer.md", "display_name: Code Reviewer", "display_name: ''")
        self.edit("agents/overlays.md", "qa_security_display_name: QA-Security Engineer\n", "")
        self.edit("workflows/W6-validation.md", "  name: Functional validation\n", "")
        self.edit("core/limits.md", "| 2 | Evidence rounds |", "| 2 |  |")
        self.edit("workflows/W3-readiness.md", "name: Readiness\n", "name: ''\n")
        result = run_checker(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        for needle in ("agents/code-reviewer.md: agent has no display name",
                       "overlay qa_security has no display name",
                       "(W6.3): step has no display name",
                       "limit MAX_EVIDENCE_ROUNDS has no display name",
                       "workflows/W3-readiness.md: workflow has no display name"):
            self.assertIn(needle, result.stdout)

    def test_step_names_shared_and_listed(self) -> None:
        self.edit("workflows/W8-increment.md", "- step_id: W8.3\n  name: Freshness check", "- step_id: W8.3\n  name: Freshness gate")
        self.assertFails("Names lacks 'Freshness gate (`W8.3`)'")

    def test_ac_red_003_maintain_pid_outside_closure(self) -> None:
        self.edit("workflows/W2-definition-refinement.md", "condition: PID in DRAFT or TO REFINE (its own definition) and",
                  "condition:")
        self.assertFails("maintain-pid edits the PID outside closure")

    def test_red_007_independence_required(self) -> None:
        self.edit("workflows/W5-implementation.md",
                  "  write_scope: none\n  independence: required\n  inputs:\n  - implemented story and diff",
                  "  write_scope: none\n  inputs:\n  - implemented story and diff")
        self.assertFails("(W5.2): A8 review-code step must declare independence: required")

    def test_ac_red_007_commit_instruction(self) -> None:
        self.edit("skills/implement-story/SKILL.md", "## Outputs", "Commit the code when the story is done.\n\n## Outputs")
        self.assertFails("instruction to commit code without stakeholder authorization")

    def test_ac_red_007_qualified_commit_instruction(self) -> None:
        self.edit("skills/implement-story/SKILL.md", "## Outputs", "Commit the finished story.\n\n## Outputs")
        self.assertFails("instruction to commit code without stakeholder authorization")

    def test_commit_on_temporary_story_branch_is_allowed(self) -> None:
        self.edit("skills/implement-story/SKILL.md", "## Outputs",
                  "Commit the finished story on its temporary branch `pc/<work-id>/<story-id>`.\n"
                  "Commit the PID changes with the closed PRD.\n\n## Outputs")
        result = run_checker(self.root)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_integration_scope_reserved_to_a4(self) -> None:
        self.edit("workflows/W7-review-acceptance.md", "  actor: [A4]\n  skill: []\n  required_mode: agent\n  write_scope: integration",
                  "  actor: [A1]\n  skill: []\n  required_mode: agent\n  write_scope: integration")
        self.assertFails("write_scope integration is reserved to ['A4']")


if __name__ == "__main__":
    unittest.main()
