#!/usr/bin/env python3
"""Layout checker for the Product Coach v4 canonical source.

Verifies PRD-product-coach-v4-architecture-split-01 acceptance criteria that can be
checked mechanically: target layout, frontmatter contracts, `loads` resolution,
skill/agent cross-references, and forbidden v3 terms. Python standard library only.

Usage: python3 tools/check_layout.py [--root PATH]
Exit code 0 when every check passes, 1 otherwise.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED_PATHS = [
    "SKILL.md",
    "MANIFEST.md",
    "core/principles.md",
    "core/invariants.md",
    "core/document-model.md",
    "core/limits.md",
    "core/modes.md",
    "core/models.md",
    "core/operational-artifacts.md",
    "core/schemas",
    "skills",
    "agents",
    "workflows",
    "standards",
    "tools",
    "adapters",
    "tests/conformance",
    "dist",
]

REQUIRED_SCHEMAS = [
    "intake_packet.v1.yaml",
    "stakeholder_brief.v1.yaml",
    "handoff.v1.yaml",
    "rejection_feedback.v1.yaml",
    "vote.v1.yaml",
    "story.v1.yaml",
    "change_brief.v1.yaml",
    "telemetry_event.v1.yaml",
    "project_config.v1.yaml",
    "skill.v1.yaml",
    "agent.v1.yaml",
    "workflow.v1.yaml",
]

REMOVED_V3_PATHS = ["internal-skills", "references", "agents/openai.yaml"]

EXPECTED_AGENTS = {f"A{i}" for i in range(1, 9)}
EXPECTED_WORKFLOWS = {f"W{i}" for i in range(1, 9)}

# Directories that make up the v4 runtime (scanned for forbidden terms).
RUNTIME_DIRS = ["core", "skills", "agents", "workflows", "standards", "adapters", "tools"]
RUNTIME_FILES = ["SKILL.md"]

FORBIDDEN_PATTERNS = [
    (r"\blite\b", "v3 lite flow"),
    (r"\bfull\s+(flow|path)\b|`full`", "v3 full flow"),
    (r"change[ -]contract", "v3 Change Contract"),
    (r"flow[-_ ]selection", "v3 flow selection"),
    (r"build[-_ ]vs[-_ ]buy", "renamed to dependency evaluation"),
    (r"library-evaluation-gate", "renamed to dependency-evaluation-gate"),
    (r"normalizar-entrada|analizar-ui-ux|definir-pid|definir-prd|refinar-pid-prd|implementar-prd", "v3 Spanish module name"),
    (r"internal-skills/|references/policies|references/agent-|references/orchestration|references/prompt-presets", "deleted v3 path"),
    (r"~/\.codex", "harness-specific path"),
]

# Files allowed to mention removed concepts because they document the removal.
FORBIDDEN_ALLOWLIST = {
    "tools/check_layout.py",
    "core/operational-artifacts.md",
    "core/document-model.md",
}

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def parse_frontmatter(text: str) -> dict | None:
    """Parse the restricted YAML subset used in frontmatter.

    Supports top-level `key: scalar`, `key: [a, b]`, and block lists of `- scalar`.
    Nested structures are recorded as raw strings (key presence is what matters).
    """
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    data: dict = {}
    current_key = None
    for raw in match.group(1).splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if not raw.startswith((" ", "-")) and ":" in raw:
            key, _, value = raw.partition(":")
            key, value = key.strip(), value.strip()
            current_key = key
            if value.startswith("[") and value.endswith("]"):
                inner = value[1:-1].strip()
                data[key] = [v.strip().strip("'\"") for v in inner.split(",")] if inner else []
            elif value == "":
                data[key] = []
            else:
                data[key] = value.strip("'\"")
        elif raw.lstrip().startswith("- ") and current_key is not None:
            if not isinstance(data.get(current_key), list):
                data[current_key] = []
            data[current_key].append(raw.lstrip()[2:].strip().strip("'\""))
    return data


def strip_frontmatter_list(text: str, key: str) -> str:
    """Remove a frontmatter block list (e.g. migrated_from) before scanning terms."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return text
    lines, out, skipping = match.group(1).splitlines(), [], False
    for line in lines:
        if line.startswith(f"{key}:"):
            skipping = True
            out.append("")
            continue
        if skipping and line.lstrip().startswith("- "):
            out.append("")  # keep line numbers stable
            continue
        skipping = False
        out.append(line)
    return "---\n" + "\n".join(out) + "\n---\n" + text[match.end():]


def required_keys(root: Path, schema: str) -> list[str]:
    fm = parse_frontmatter("---\n" + (root / "core/schemas" / schema).read_text() + "\n---\n")
    keys = fm.get("required_keys") if fm else None
    if not isinstance(keys, list) or not keys:
        raise SystemExit(f"cannot read required_keys from core/schemas/{schema}")
    return keys


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.checks = 0

    def check(self, ok: bool, message: str) -> None:
        self.checks += 1
        if not ok:
            self.errors.append(message)


def check_layout(root: Path, rep: Report) -> None:
    for rel in REQUIRED_PATHS:
        rep.check((root / rel).exists(), f"missing required path: {rel}")
    for schema in REQUIRED_SCHEMAS:
        rep.check((root / "core/schemas" / schema).is_file(), f"missing schema: core/schemas/{schema}")
    for rel in REMOVED_V3_PATHS:
        rep.check(not (root / rel).exists(), f"v3 path still present: {rel}")


def check_loads(root: Path, rel: str, fm: dict, rep: Report) -> None:
    loads = fm.get("loads", [])
    if isinstance(loads, list):
        for target in loads:
            rep.check((root / target).is_file(), f"{rel}: loads target not found: {target}")


def check_skills(root: Path, rep: Report) -> set[str]:
    keys = required_keys(root, "skill.v1.yaml")
    slugs = set()
    for skill_md in sorted((root / "skills").glob("*/SKILL.md")):
        rel = skill_md.relative_to(root).as_posix()
        fm = parse_frontmatter(skill_md.read_text())
        rep.check(fm is not None, f"{rel}: missing frontmatter")
        if not fm:
            continue
        for key in keys:
            rep.check(key in fm, f"{rel}: missing frontmatter key '{key}'")
        slug = skill_md.parent.name
        slugs.add(slug)
        rep.check(fm.get("name") == slug, f"{rel}: name '{fm.get('name')}' != folder '{slug}'")
        if fm.get("status") == "stub":
            rep.check("owner_prd" in fm, f"{rel}: stub without owner_prd")
        check_loads(root, rel, fm, rep)
    rep.check(bool(slugs), "no skills found under skills/")
    return slugs


def check_agents(root: Path, skills: set[str], rep: Report) -> None:
    keys = required_keys(root, "agent.v1.yaml")
    ids, used_skills = set(), set()
    for agent_md in sorted((root / "agents").glob("*.md")):
        rel = agent_md.relative_to(root).as_posix()
        fm = parse_frontmatter(agent_md.read_text())
        if fm and fm.get("kind") != "agent":
            continue  # overlays.md, INDEX.md
        rep.check(fm is not None, f"{rel}: missing frontmatter")
        if not fm:
            continue
        for key in keys:
            rep.check(key in fm, f"{rel}: missing frontmatter key '{key}'")
        rep.check(fm.get("slug") == agent_md.stem, f"{rel}: slug '{fm.get('slug')}' != file name")
        ids.add(fm.get("id"))
        for skill in fm.get("skills", []) or []:
            used_skills.add(skill)
            rep.check(skill in skills, f"{rel}: unknown skill '{skill}'")
        check_loads(root, rel, fm, rep)
    rep.check(ids == EXPECTED_AGENTS, f"agents: expected {sorted(EXPECTED_AGENTS)}, found {sorted(i for i in ids if i)}")
    for skill in sorted(skills - used_skills):
        rep.errors.append(f"skills/{skill}: not used by any agent")
    rep.check((root / "agents/overlays.md").is_file(), "missing agents/overlays.md")


def check_workflows(root: Path, rep: Report) -> None:
    keys = required_keys(root, "workflow.v1.yaml")
    ids = set()
    for wf_md in sorted((root / "workflows").glob("W*.md")):
        rel = wf_md.relative_to(root).as_posix()
        fm = parse_frontmatter(wf_md.read_text())
        rep.check(fm is not None, f"{rel}: missing frontmatter")
        if not fm:
            continue
        for key in keys:
            rep.check(key in fm, f"{rel}: missing frontmatter key '{key}'")
        ids.add(fm.get("id"))
    rep.check(ids == EXPECTED_WORKFLOWS, f"workflows: expected {sorted(EXPECTED_WORKFLOWS)}, found {sorted(i for i in ids if i)}")


def iter_runtime_files(root: Path):
    for rel in RUNTIME_FILES:
        if (root / rel).is_file():
            yield root / rel
    for d in RUNTIME_DIRS:
        base = root / d
        if base.exists():
            yield from (p for p in sorted(base.rglob("*")) if p.is_file() and p.suffix in {".md", ".yaml", ".yml", ".py"})


def check_forbidden_terms(root: Path, rep: Report) -> None:
    for path in iter_runtime_files(root):
        rel = path.relative_to(root).as_posix()
        if rel in FORBIDDEN_ALLOWLIST:
            continue
        text = strip_frontmatter_list(path.read_text(), "migrated_from")
        for lineno, line in enumerate(text.splitlines(), 1):
            for pattern, reason in FORBIDDEN_PATTERNS:
                if re.search(pattern, line, re.I):
                    rep.errors.append(f"{rel}:{lineno}: forbidden term ({reason}): {line.strip()[:100]}")
                    rep.checks += 1


def check_manifest(root: Path, rep: Report) -> None:
    text = (root / "MANIFEST.md").read_text() if (root / "MANIFEST.md").is_file() else ""
    rep.check("4.0.0" in text, "MANIFEST.md does not declare version 4.0.0")
    rep.check(re.search(r"breaking", text, re.I) is not None, "MANIFEST.md does not list breaking changes")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    rep = Report()
    check_layout(root, rep)
    skills = check_skills(root, rep) if (root / "skills").exists() else set()
    if (root / "agents").exists():
        check_agents(root, skills, rep)
    if (root / "workflows").exists():
        check_workflows(root, rep)
    check_forbidden_terms(root, rep)
    check_manifest(root, rep)
    if rep.errors:
        print(f"FAIL: {len(rep.errors)} problem(s)")
        for err in rep.errors:
            print(f"  - {err}")
        return 1
    print(f"OK: {rep.checks} checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
