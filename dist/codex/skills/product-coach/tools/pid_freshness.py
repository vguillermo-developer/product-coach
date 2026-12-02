#!/usr/bin/env python3
"""PID freshness check for PRDs pinned to a PID commit (Product Coach v4).

Implements the deterministic part of `skills/check-pid-freshness`
(PRD-product-coach-increment-01; extended to standard PRDs by
PRD-product-coach-v4-audit-redirection-01). It reads only `pid_ref` and the `PID changes`
table, so standard and increment PRDs (`kind: increment`) are handled alike:
- parse the `pid_ref` metadata (`<PID path>@<commit hash>`) and the `PID changes`
  table (`| Op | Target | Before | After |`) of a PRD;
- `check`: compare `pid_ref` with the last commit that touched the PID and run the
  mechanical check of every operation against the PID at that commit:
  `fresh` (PID unchanged), `rebased` (PID changed, every operation still passes),
  or `conflict` (some operation fails);
- `status`: report, for an idempotent closure (`W7.2`, `W8.6`), whether each operation is
  already `applied` in the PID working tree, still `pending`, or `unknown` (the
  Product Owner decides).

The semantic check (no `after` contradicts PID changes made after `pid_ref`) is the
Product Owner's judgement: `check` returns `semantic_check: required` when the
result is `rebased`.

Python standard library only.

Usage:
  python3 tools/pid_freshness.py check <prd.md> [--pid-path PATH] [--repo DIR]
  python3 tools/pid_freshness.py status <prd.md> [--pid-path PATH] [--repo DIR]
Output is JSON. Exit code: 0 for `fresh`/`rebased` (and for `status`), 1 for
`conflict`, 2 for usage errors.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

OPS = ("ADD", "MODIFY", "REMOVE")
PID_REF_RE = re.compile(r"^\s*-\s*pid_ref:\s*`?([^`@\s]+)@([0-9a-fA-F]{7,40})`?", re.M)
ID_RE = re.compile(r"^`?((UC|FR|NFR|DD|R|P|Q)-(\d+|NEW-\d+))`?$")
PROVISIONAL_RE = re.compile(r"-NEW-\d+$")
CELL_SPLIT_RE = re.compile(r"(?<!\\)\|")
NONE_RE = re.compile(r"^[-*]?\s*`?none`?\b", re.I)


class UsageError(Exception):
    """Invalid input: missing PRD, metadata, table, or git objects."""


# ---------------------------------------------------------------- parsing

def normalize(text: str) -> str:
    return " ".join(text.split())


def quoted(cell: str) -> str | None:
    """Literal text of a cell written as "..." (quotes are the delimiters), else None."""
    cell = cell.strip()
    if len(cell) >= 2 and cell.startswith('"') and cell.endswith('"'):
        return cell[1:-1]
    return None


def target_id(target: str) -> str | None:
    match = ID_RE.match(target.strip())
    return match.group(1) if match else None


def is_provisional(item_id: str) -> bool:
    return bool(PROVISIONAL_RE.search(item_id))


def parse_pid_ref(text: str) -> tuple[str, str]:
    match = PID_REF_RE.search(text)
    if not match:
        raise UsageError("pid_ref metadata not found (expected '- pid_ref: `<path>@<hash>`')")
    return match.group(1), match.group(2)


def _section(text: str, title: str) -> list[str] | None:
    lines, inside, out = text.splitlines(), False, []
    for line in lines:
        if line.startswith("## "):
            if inside:
                break
            inside = line[3:].strip().lower() == title.lower()
            continue
        if inside:
            out.append(line)
    return out if inside else None


def split_row(line: str) -> list[str]:
    cells = CELL_SPLIT_RE.split(line.strip())
    if cells and cells[0].strip() == "":
        cells = cells[1:]
    if cells and cells[-1].strip() == "":
        cells = cells[:-1]
    return [c.strip().replace("\\|", "|") for c in cells]


def parse_pid_changes(text: str) -> list[dict]:
    """Rows of the `## PID changes` table as dicts (index, op, target, id, before, after)."""
    lines = _section(text, "PID changes")
    if lines is None:
        raise UsageError("'## PID changes' section not found")
    rows = [line for line in lines if line.strip().startswith("|")]
    text = [line.strip() for line in lines if line.strip()]
    if not rows and text and NONE_RE.match(text[0]):
        return []  # `PID changes: none` (a PRD that implements a target baseline)
    if len(rows) < 2:
        raise UsageError("'## PID changes' has no table (write 'none' when the PRD changes no PID item)")
    header = [c.lower() for c in split_row(rows[0])]
    if header[:4] != ["op", "target", "before", "after"]:
        raise UsageError(f"PID changes header must be Op | Target | Before | After, got {header}")
    operations = []
    for line in rows[1:]:
        cells = split_row(line)
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        cells += [""] * (4 - len(cells))
        op, target, before, after = cells[:4]
        operations.append({"index": len(operations) + 1, "op": op.upper(), "target": target,
                           "id": target_id(target), "before": before, "after": after})
    return operations


def format_errors(operations: list[dict]) -> dict[int, str]:
    """PRD rules that make an operation uncheckable, by operation index."""
    errors = {}
    for op in operations:
        if op["op"] not in OPS:
            errors[op["index"]] = f"unknown operation '{op['op']}' (expected {'/'.join(OPS)})"
        elif op["op"] in ("MODIFY", "REMOVE") and op["id"] and quoted(op["before"]) is None:
            errors[op["index"]] = "literal_before_required: MODIFY/REMOVE of an item with an ID quotes the PID text"
        elif op["op"] in ("MODIFY", "REMOVE") and op["id"] and is_provisional(op["id"]):
            errors[op["index"]] = "provisional id can only be added"
    return errors


# ---------------------------------------------------------------- git

def git(repo: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise UsageError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def repo_root(start: Path) -> Path:
    return Path(git(start, "rev-parse", "--show-toplevel").strip())


def last_pid_commit(repo: Path, pid_path: str, rev: str = "HEAD") -> str:
    """Last commit at or before `rev` that touched `pid_path`."""
    commit = git(repo, "log", "-1", "--format=%H", rev, "--", pid_path).strip()
    if not commit:
        raise UsageError(f"no commit touches {pid_path} at or before {rev}")
    return commit


def pid_at(repo: Path, commit: str, pid_path: str) -> str:
    return git(repo, "show", f"{commit}:{pid_path}")


def worktree_dirty(repo: Path, pid_path: str) -> bool:
    return bool(git(repo, "status", "--porcelain", "--", pid_path).strip())


# ---------------------------------------------------------------- checks

def id_exists(pid_text: str, item_id: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(item_id)}(?![\w-])", pid_text) is not None


def mechanical_check(operations: list[dict], pid_text: str) -> list[dict]:
    """Per operation: `pass`, `fail` (with reason), or `skipped` (section-level text left to A2)."""
    pid_norm = normalize(pid_text)
    errors = format_errors(operations)
    results = []
    for op in operations:
        entry = {"index": op["index"], "op": op["op"], "target": op["target"], "id": op["id"]}
        literal = quoted(op["before"])
        if op["index"] in errors:
            entry.update(check="fail", reason=errors[op["index"]])
        elif op["op"] == "ADD":
            if op["id"] and not is_provisional(op["id"]) and id_exists(pid_text, op["id"]):
                entry.update(check="fail", reason=f"{op['id']} already exists in the PID")
            elif op["id"]:
                entry.update(check="pass")
            else:
                entry.update(check="skipped", reason="section-level ADD: semantic check only")
        elif literal is not None:
            if normalize(literal) in pid_norm:
                entry.update(check="pass")
            else:
                entry.update(check="fail", reason="quoted before not found literally in the PID")
        else:
            entry.update(check="skipped", reason="section-level operation with a summarized before: semantic check only")
        results.append(entry)
    return results


def _load(prd: Path, pid_path: str | None, repo: Path | None) -> tuple[str, str, str, Path, list[dict]]:
    if not prd.is_file():
        raise UsageError(f"PRD not found: {prd}")
    text = prd.read_text()
    ref_path, ref_hash = parse_pid_ref(text)
    operations = parse_pid_changes(text)
    root = repo_root(repo or prd.resolve().parent)
    return text, pid_path or ref_path, ref_hash, root, operations


def check(prd: Path, pid_path: str | None = None, repo: Path | None = None) -> dict:
    """Freshness check of one PRD (mechanical part)."""
    _, pid_path, ref_hash, root, operations = _load(prd, pid_path, repo)
    git(root, "cat-file", "-e", f"{ref_hash}^{{commit}}")
    ref_commit = last_pid_commit(root, pid_path, ref_hash)
    current = last_pid_commit(root, pid_path)
    results = mechanical_check(operations, pid_at(root, current, pid_path))
    failing = [r for r in results if r["check"] == "fail"]
    changed = ref_commit != current
    if failing:
        result = "conflict"
    else:
        result = "rebased" if changed else "fresh"
    report = {
        "prd": str(prd),
        "pid_path": pid_path,
        "pid_ref": ref_hash,
        "pid_ref_commit": ref_commit,
        "current_pid_commit": current,
        "pid_changed": changed,
        "pid_worktree_dirty": worktree_dirty(root, pid_path),
        "result": result,
        "semantic_check": {"fresh": "not_required", "rebased": "required", "conflict": "not_applicable"}[result],
        "operations": results,
        "failing_operations": failing,
    }
    if result == "rebased":
        report["new_pid_ref"] = f"{pid_path}@{current}"
        report["pid_ref_history_entry"] = f"{pid_path}@{ref_hash}"
    return report


def status(prd: Path, pid_path: str | None = None, repo: Path | None = None) -> dict:
    """Closure status of each operation against the PID working tree (idempotent resume)."""
    _, pid_path, ref_hash, root, operations = _load(prd, pid_path, repo)
    pid_file = root / pid_path
    if not pid_file.is_file():
        raise UsageError(f"PID not found: {pid_file}")
    pid_text = pid_file.read_text()
    pid_norm = normalize(pid_text)
    results = []
    for op in operations:
        entry = {"index": op["index"], "op": op["op"], "target": op["target"], "id": op["id"]}
        before, after = quoted(op["before"]), quoted(op["after"])
        before_present = before is not None and normalize(before) in pid_norm
        if op["op"] == "REMOVE":
            if before is None:
                entry.update(status="unknown", reason="summarized before: A2 confirms")
            else:
                entry.update(status="pending" if before_present else "applied")
            results.append(entry)
            continue
        # ADD afters are plain text (the final ID is assigned when applied); MODIFY afters are quoted.
        literal = after if after is not None else (op["after"] if op["op"] == "ADD" and op["id"] else None)
        after_present = bool(literal and literal.strip()) and normalize(literal) in pid_norm
        if literal is None:
            if op["after"].strip() and normalize(op["after"]) in pid_norm:
                entry.update(status="applied")
            else:
                entry.update(status="unknown", reason="section-level summarized operation: A2 confirms")
        elif before_present and not (after_present and normalize(before) in normalize(literal)):
            entry.update(status="pending")
        else:
            entry.update(status="applied" if after_present else "pending")
        results.append(entry)
    counts = {s: sum(1 for r in results if r["status"] == s) for s in ("applied", "pending", "unknown")}
    return {"prd": str(prd), "pid_path": pid_path, "pid_ref": ref_hash, "operations": results, "counts": counts}


# ---------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("check", "freshness check (fresh / rebased / conflict)"),
                            ("status", "closure status of each PID operation (applied / pending / unknown)")):
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("prd", type=Path)
        cmd.add_argument("--pid-path", help="PID path relative to the repository root (default: from pid_ref)")
        cmd.add_argument("--repo", type=Path, help="git repository (default: the repository containing the PRD)")
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            report = check(args.prd, args.pid_path, args.repo)
            code = 1 if report["result"] == "conflict" else 0
        else:
            report = status(args.prd, args.pid_path, args.repo)
            code = 0
    except UsageError as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 2
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
