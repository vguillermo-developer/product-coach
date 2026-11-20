"""Tests for tools/pid_freshness.py (PRD-product-coach-increment-01, AC-1..AC-5, AC-9, AC-10, AC-15).

Each test builds a throwaway git repository with a PID and an increment PRD.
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
TOOL = ROOT / "tools/pid_freshness.py"
sys.path.insert(0, str(ROOT / "tools"))

import pid_freshness as pf  # noqa: E402

PID_PATH = "docs/PID.md"
PRD_PATH = "docs/PRDs/PRD-example-increment-01.md"
PID = """# PID - Example

## Scope included
- CSV export.

## Functional requirements
- `FR-001` Users can export the report as CSV.
- `FR-002` Exports include a header
  row with column names.

## Risks
- `R-001` Large exports are slow.
"""
CHANGES = """| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | `FR-002` | "`FR-002` Exports include a header row with column names." | "`FR-002` Exports include a header row with column names and units." |
| ADD | `FR-NEW-1` | - | Exports can be scheduled \\| weekly or daily. |
| REMOVE | `R-001` | "`R-001` Large exports are slow." | - (exports are streamed) |
| MODIFY | Section "Scope included" | Section summary: CSV export only | Adds scheduled exports |
"""


def prd(pid_ref: str, changes: str = CHANGES) -> str:
    return f"""# PRD Increment - Scheduled exports (example increment 01)

## Metadata
- id: `PRD-example-increment-01`
- kind: `increment`
- state: `READY`
- pid_ref: `{PID_PATH}@{pid_ref}`
- pid_ref_history: []

## Acceptance criteria
- AC-1: exports can be scheduled.

## PID changes
{changes}
## Freshness check record
- None yet.
"""


class RepoCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        (self.repo / "docs/PRDs").mkdir(parents=True)
        self.git("init", "-q")
        self.write(PID_PATH, PID)
        self.pid_commit = self.commit("pid")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=test", "-c", "user.email=test@example.com",
                               "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, check=True).stdout

    def write(self, rel: str, text: str) -> None:
        (self.repo / rel).write_text(text)

    def commit(self, message: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD").strip()

    def write_prd(self, pid_ref: str | None = None, changes: str = CHANGES) -> Path:
        self.write(PRD_PATH, prd(pid_ref or self.pid_commit, changes))
        return self.repo / PRD_PATH

    def edit_pid(self, old: str, new: str) -> None:
        text = (self.repo / PID_PATH).read_text()
        self.assertIn(old, text)
        self.write(PID_PATH, text.replace(old, new, 1))

    def cli(self, *args: str) -> tuple[int, dict]:
        result = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)
        return result.returncode, json.loads(result.stdout)


class ParseTest(RepoCase):
    def test_parse_pid_ref_and_table(self) -> None:
        text = self.write_prd().read_text()
        self.assertEqual(pf.parse_pid_ref(text), (PID_PATH, self.pid_commit))
        ops = pf.parse_pid_changes(text)
        self.assertEqual([o["op"] for o in ops], ["MODIFY", "ADD", "REMOVE", "MODIFY"])
        self.assertEqual([o["id"] for o in ops], ["FR-002", "FR-NEW-1", "R-001", None])
        self.assertEqual(ops[1]["after"], "Exports can be scheduled | weekly or daily.", "escaped pipe")
        self.assertEqual(pf.quoted(ops[0]["before"]), "`FR-002` Exports include a header row with column names.")
        self.assertIsNone(pf.quoted(ops[3]["before"]))

    def test_missing_metadata_is_a_usage_error(self) -> None:
        path = self.write_prd()
        path.write_text(path.read_text().replace("- pid_ref:", "- pid:"))
        code, out = self.cli("check", str(path))
        self.assertEqual(code, 2)
        self.assertIn("pid_ref", out["error"])
        path.write_text(prd(self.pid_commit).replace("## PID changes", "## Changes"))
        self.assertEqual(self.cli("check", str(path))[0], 2)


class CheckTest(RepoCase):
    def test_fresh(self) -> None:
        code, out = self.cli("check", str(self.write_prd()))
        self.assertEqual((code, out["result"], out["pid_changed"], out["semantic_check"]), (0, "fresh", False, "not_required"))
        self.assertEqual(out["current_pid_commit"], self.pid_commit)
        checks = [o["check"] for o in out["operations"]]
        self.assertEqual(checks, ["pass", "pass", "pass", "skipped"])

    def test_pid_at_ref_is_retrievable(self) -> None:
        self.assertEqual(pf.pid_at(self.repo, self.pid_commit, PID_PATH), PID)

    def test_pid_ref_on_a_later_commit_that_did_not_touch_the_pid_is_fresh(self) -> None:
        self.write("docs/notes.md", "notes\n")
        later = self.commit("notes")
        out = pf.check(self.write_prd(later))
        self.assertEqual((out["result"], out["pid_ref_commit"]), ("fresh", self.pid_commit))

    def test_rebased_when_the_pid_changed_elsewhere(self) -> None:
        self.edit_pid("as CSV.", "as CSV or XLSX.")
        current = self.commit("pid change")
        code, out = self.cli("check", str(self.write_prd()))
        self.assertEqual((code, out["result"], out["semantic_check"]), (0, "rebased", "required"))
        self.assertEqual(out["new_pid_ref"], f"{PID_PATH}@{current}")
        self.assertEqual(out["pid_ref_history_entry"], f"{PID_PATH}@{self.pid_commit}")

    def test_ac_15_literal_before_mismatch_is_a_conflict(self) -> None:
        self.edit_pid("header\n  row with column names", "header row with column titles")
        self.commit("pid change")
        code, out = self.cli("check", str(self.write_prd()))
        self.assertEqual((code, out["result"]), (1, "conflict"))
        self.assertEqual([(o["index"], o["id"]) for o in out["failing_operations"]], [(1, "FR-002")])

    def test_add_of_an_existing_id_is_a_conflict(self) -> None:
        changes = CHANGES.replace("| ADD | `FR-NEW-1` |", "| ADD | `FR-003` |")
        self.edit_pid("- `FR-002`", "- `FR-003` Exports are logged.\n- `FR-002`")
        self.commit("pid adds FR-003")
        out = pf.check(self.write_prd(changes=changes))
        self.assertEqual(out["result"], "conflict")
        self.assertIn("FR-003 already exists", out["failing_operations"][0]["reason"])

    def test_literal_before_is_required_for_items_with_an_id(self) -> None:
        changes = CHANGES.replace('"`R-001` Large exports are slow."', "Risk about slow exports")
        out = pf.check(self.write_prd(changes=changes))
        self.assertEqual(out["result"], "conflict")
        self.assertIn("literal_before_required", out["failing_operations"][0]["reason"])

    def test_dirty_worktree_is_reported_and_committed_pid_is_used(self) -> None:
        self.edit_pid("`R-001` Large exports are slow.", "`R-001` Large exports are slow and costly.")
        out = pf.check(self.write_prd())
        self.assertEqual((out["result"], out["pid_worktree_dirty"]), ("fresh", True))


class StatusTest(RepoCase):
    def test_status_pending_then_applied(self) -> None:
        path = self.write_prd()
        before = pf.status(path)
        self.assertEqual([o["status"] for o in before["operations"]], ["pending", "pending", "pending", "unknown"])
        self.edit_pid("header\n  row with column names.", "header row with column names and units.")
        self.edit_pid("- `R-001` Large exports are slow.\n", "")
        self.edit_pid("and units.\n", "and units.\n- `FR-003` Exports can be scheduled | weekly or daily.\n")
        code, after = self.cli("status", str(path))
        self.assertEqual(code, 0)
        self.assertEqual([o["status"] for o in after["operations"]], ["applied", "applied", "applied", "unknown"])
        self.assertEqual(after["counts"], {"applied": 3, "pending": 0, "unknown": 1})

    def test_shortening_modify_is_pending_until_applied(self) -> None:
        changes = """| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | `FR-002` | "`FR-002` Exports include a header row with column names." | "`FR-002` Exports include a header row" |
"""
        path = self.write_prd(changes=changes)
        self.assertEqual(pf.status(path)["operations"][0]["status"], "pending")
        self.edit_pid("header\n  row with column names.", "header row")
        self.assertEqual(pf.status(path)["operations"][0]["status"], "applied")

    def test_extending_modify_is_applied_once_after_is_present(self) -> None:
        changes = """| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | `R-001` | "`R-001` Large exports are slow." | "`R-001` Large exports are slow. Mitigation: streaming." |
"""
        path = self.write_prd(changes=changes)
        self.assertEqual(pf.status(path)["operations"][0]["status"], "pending")
        self.edit_pid("are slow.", "are slow. Mitigation: streaming.")
        self.assertEqual(pf.status(path)["operations"][0]["status"], "applied")


class StandardPrdTest(RepoCase):
    """PRD-product-coach-v4-audit-redirection-01: standard PRDs (no `kind: increment`) use the same tool."""

    def write_standard(self, changes: str = CHANGES) -> Path:
        text = prd(self.pid_commit, changes).replace("# PRD Increment - Scheduled exports (example increment 01)",
                                                      "# PRD - Scheduled exports (01)")
        text = text.replace("- kind: `increment`\n", "").replace("PRD-example-increment-01", "PRD-example-exports-01")
        self.assertNotIn("kind:", text)
        path = self.repo / "docs/PRDs/PRD-example-exports-01.md"
        path.write_text(text)
        return path

    def test_fresh_and_rebased(self) -> None:
        path = self.write_standard()
        code, out = self.cli("check", str(path))
        self.assertEqual((code, out["result"]), (0, "fresh"))
        self.edit_pid("as CSV.", "as CSV or XLSX.")
        current = self.commit("another PRD closed")
        code, out = self.cli("check", str(path))
        self.assertEqual((code, out["result"], out["new_pid_ref"]), (0, "rebased", f"{PID_PATH}@{current}"))

    def test_conflict_and_status(self) -> None:
        path = self.write_standard()
        self.assertEqual([o["status"] for o in pf.status(path)["operations"]], ["pending", "pending", "pending", "unknown"])
        self.edit_pid("header\n  row with column names", "header row with column titles")
        self.commit("pid change")
        self.assertEqual(pf.check(path)["result"], "conflict")

    def test_pid_changes_none(self) -> None:
        path = self.write_standard(changes="none (this PRD implements the target baseline)\n")
        self.assertEqual(pf.parse_pid_changes(path.read_text()), [])
        self.assertEqual(pf.check(path)["result"], "fresh")
        self.assertEqual(pf.status(path)["counts"], {"applied": 0, "pending": 0, "unknown": 0})


if __name__ == "__main__":
    unittest.main()
