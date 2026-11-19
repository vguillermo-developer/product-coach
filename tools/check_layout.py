#!/usr/bin/env python3
"""Layout checker for the Product Coach v4 canonical source.

Verifies the acceptance criteria that can be checked mechanically for
PRD-product-coach-v4-architecture-split-01 (target layout, frontmatter contracts,
`loads` resolution, skill/agent cross-references, forbidden v3 terms) and
PRD-product-coach-v4-agent-roster-01 (roster table, modes, escalation, model tiers,
stakeholder interface, code-review gate, overlays, generated agents/INDEX.md).
Python standard library only.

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

# Roster table of PRD-product-coach-v4-agent-roster-01:
# id -> (slug, team, role skills, default_mode, allowed_modes, escalation_target, model_tier)
ROSTER = {
    "A1": ("product-coach", "stakeholder_interface", ["normalize-input", "clarify-and-brief", "record-telemetry"],
           "ask", ["ask", "plan", "agent(tmp)"], "stakeholder", "balanced"),
    "A2": ("product-owner", "product", ["maintain-pid", "write-prd", "refine-prd", "vote-readiness",
           "validate-functional", "document-change"], "agent(docs)", ["ask", "plan", "agent(docs)"], "A1", "deep-reasoning"),
    "A3": ("ux", "product", ["review-ui-ux", "refine-prd", "vote-readiness"],
           "plan", ["plan", "agent(tmp)"], "A1", "balanced"),
    "A4": ("tech-lead", "development", ["design-architecture", "evaluate-dependency", "decompose-stories",
           "refine-prd", "vote-readiness"], "plan", ["plan", "agent(tmp)"], "A2", "deep-reasoning"),
    "A5": ("software-engineer", "development", ["implement-story"],
           "agent(code)", ["plan", "agent(code)"], "A4", "balanced"),
    "A6": ("qa-engineer", "validation", ["validate-technical"],
           "agent(tmp)", ["plan", "agent(tmp)"], "A1", "balanced"),
    "A7": ("frontend-engineer", "development", ["implement-story", "review-ui-ux"],
           "agent(code)", ["plan", "agent(code)"], "A4", "balanced"),
    "A8": ("code-reviewer", "development", ["review-code"], "plan", ["plan"], "A4", "deep-reasoning"),
}
# Skills every agent may declare on top of its role skills.
CROSS_CUTTING_SKILLS = {"record-telemetry"}
EXPECTED_OVERLAYS = {
    "committee_member": ["A2", "A3", "A4"],
    "proposer_engineer": ["A5", "A7"],
    "qa_security": ["A6"],
}
MODE_RE = re.compile(r"^(ask|plan|agent\((docs|tmp|code)\))$")
STAKEHOLDER_ADDRESS_RE = re.compile(
    r"^\s*-\s*(ask|tell|inform|notify|present|question|address|confirm with|report to)\b[^.]*\bstakeholder\b", re.I)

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


def check_skills(root: Path, rep: Report) -> dict[str, list[str]]:
    keys = required_keys(root, "skill.v1.yaml")
    slugs: dict[str, list[str]] = {}
    for skill_md in sorted((root / "skills").glob("*/SKILL.md")):
        rel = skill_md.relative_to(root).as_posix()
        fm = parse_frontmatter(skill_md.read_text())
        rep.check(fm is not None, f"{rel}: missing frontmatter")
        if not fm:
            continue
        for key in keys:
            rep.check(key in fm, f"{rel}: missing frontmatter key '{key}'")
        slug = skill_md.parent.name
        used_by = fm.get("used_by", [])
        slugs[slug] = used_by if isinstance(used_by, list) else []
        rep.check(fm.get("name") == slug, f"{rel}: name '{fm.get('name')}' != folder '{slug}'")
        if fm.get("status") == "stub":
            rep.check("owner_prd" in fm, f"{rel}: stub without owner_prd")
        check_loads(root, rel, fm, rep)
    rep.check(bool(slugs), "no skills found under skills/")
    return slugs


def check_agents(root: Path, skills: dict[str, list[str]], rep: Report) -> None:
    keys = required_keys(root, "agent.v1.yaml")
    ids, used_skills = set(), set()
    agents: dict[str, dict] = {}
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
        agents[fm.get("id")] = {**fm, "_rel": rel, "_body": FRONTMATTER_RE.sub("", agent_md.read_text(), count=1)}
        for skill in fm.get("skills", []) or []:
            used_skills.add(skill)
            rep.check(skill in skills, f"{rel}: unknown skill '{skill}'")
        check_loads(root, rel, fm, rep)
    rep.check(ids == EXPECTED_AGENTS, f"agents: expected {sorted(EXPECTED_AGENTS)}, found {sorted(i for i in ids if i)}")
    for skill in sorted(set(skills) - used_skills):
        rep.errors.append(f"skills/{skill}: not used by any agent")
    rep.check((root / "agents/overlays.md").is_file(), "missing agents/overlays.md")
    check_roster(root, agents, skills, rep)


def check_roster(root: Path, agents: dict[str, dict], skills: dict[str, list[str]], rep: Report) -> None:
    """PRD-product-coach-v4-agent-roster-01: AC-ROS-001..005, ROS-002..007, ROS-010."""
    for agent_id, (slug, team, role_skills, default_mode, allowed_modes, escalation, tier) in ROSTER.items():
        fm = agents.get(agent_id)
        if fm is None:
            continue  # already reported by the expected-agents check
        rel = fm["_rel"]
        rep.check(fm.get("slug") == slug, f"{rel}: slug '{fm.get('slug')}' != roster '{slug}'")
        rep.check(fm.get("team") == team, f"{rel}: team '{fm.get('team')}' != roster '{team}'")
        rep.check(fm.get("status") != "stub", f"{rel}: agent is still a stub")
        declared = fm.get("skills", []) or []
        role = [s for s in declared if s not in CROSS_CUTTING_SKILLS]
        expected = [s for s in role_skills if s not in CROSS_CUTTING_SKILLS]
        rep.check(sorted(role) == sorted(expected), f"{rel}: role skills {role} != roster {expected}")
        rep.check(len(declared) == len(set(declared)), f"{rel}: duplicated skills")
        modes = fm.get("allowed_modes", []) or []
        rep.check(fm.get("default_mode") == default_mode, f"{rel}: default_mode '{fm.get('default_mode')}' != roster '{default_mode}'")
        rep.check(sorted(modes) == sorted(allowed_modes), f"{rel}: allowed_modes {modes} != roster {allowed_modes}")
        rep.check(fm.get("default_mode") in modes, f"{rel}: default_mode not in allowed_modes")
        for mode in modes:
            rep.check(MODE_RE.match(mode) is not None, f"{rel}: mode '{mode}' must be ask, plan, or agent(docs|tmp|code)")
        rep.check(fm.get("escalation_target") == escalation, f"{rel}: escalation_target '{fm.get('escalation_target')}' != roster '{escalation}'")
        rep.check(fm.get("model_tier") == tier, f"{rel}: model_tier '{fm.get('model_tier')}' != default '{tier}'")
        rights = fm.get("decision_rights", []) or []
        has_gate = "code_review_gate" in rights
        rep.check(has_gate == (agent_id == "A8"), f"{rel}: code_review_gate decision right must belong only to A8")
        if agent_id != "A1":
            rep.check("core/schemas/intake_packet.v1.yaml" not in (fm.get("loads") or []),
                      f"{rel}: only A1 may load intake_packet; other agents consume stakeholder_brief or later artifacts")
            rep.check("address_stakeholder_directly" in (fm.get("must_not_do") or []),
                      f"{rel}: must_not_do lacks address_stakeholder_directly")
            section = ""
            for lineno, line in enumerate(fm["_body"].splitlines(), 1):
                if line.startswith("## "):
                    section = line[3:].strip().lower()
                if section != "must not do" and STAKEHOLDER_ADDRESS_RE.search(line):
                    rep.errors.append(f"{rel}: body line {lineno} instructs addressing the stakeholder: {line.strip()[:100]}")
        for skill in declared:
            if skill in skills:
                rep.check(agent_id in skills[skill], f"skills/{skill}: used_by lacks {agent_id} ({rel} declares it)")
    for skill, used_by in skills.items():
        for user in used_by:
            if user in agents:
                rep.check(skill in (agents[user].get("skills") or []), f"skills/{skill}: used_by lists {user}, which does not declare it")

    overlays_md = root / "agents/overlays.md"
    ov = parse_frontmatter(overlays_md.read_text()) if overlays_md.is_file() else None
    if ov:
        rep.check(sorted(ov.get("overlays", []) or []) == sorted(EXPECTED_OVERLAYS), f"agents/overlays.md: overlays != {sorted(EXPECTED_OVERLAYS)}")
        for name, bases in EXPECTED_OVERLAYS.items():
            declared = ov.get(f"{name}_base_actors", []) or []
            rep.check(sorted(declared) == bases, f"agents/overlays.md: {name} base actors {declared} != {bases}")
            for base in bases:
                if base in agents:
                    rep.check(name in (agents[base].get("allowed_overlays") or []), f"{agents[base]['_rel']}: allowed_overlays lacks {name}")
            for skill in ov.get(f"{name}_skills", []) or []:
                rep.check(name in skills.get(skill, []), f"skills/{skill}: overlay {name} uses it but used_by lacks {name}")

    models_md = root / "core/models.md"
    if models_md.is_file():
        table = dict(re.findall(r"^\| `(A\d)` [^|]*\| `([a-z-]+)` \|$", models_md.read_text(), re.M))
        for agent_id, fm in agents.items():
            rep.check(table.get(agent_id) == fm.get("model_tier"),
                      f"core/models.md: default tier for {agent_id} '{table.get(agent_id)}' != frontmatter '{fm.get('model_tier')}'")

    from build_adapters import INDEX_REL, render_index  # local import: build_adapters imports this module
    index = root / INDEX_REL
    rep.check(index.is_file() and index.read_text() == render_index(root),
              f"{INDEX_REL} is missing or stale (run python3 tools/build_adapters.py)")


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
    skills = check_skills(root, rep) if (root / "skills").exists() else {}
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
