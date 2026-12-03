#!/usr/bin/env python3
"""Layout checker for the Product Coach v4 canonical source.

Verifies the acceptance criteria that can be checked mechanically for
PRD-product-coach-v4-architecture-split-01 (target layout, frontmatter contracts,
`loads` resolution, skill/agent cross-references, forbidden v3 terms) and
PRD-product-coach-v4-agent-roster-01 (roster table, modes, escalation, model tiers,
stakeholder interface, code-review gate, overlays, generated agents/INDEX.md), and
PRD-product-coach-v4-workflows-handoffs-01 (structured workflow steps, routing targets,
telemetry events, body tables in sync, shared schemas, limits and rejection-category
parity, no stubs owned by closed PRDs, no v3 cost-mode terms in workflows), and
PRD-product-coach-increment-01 (Increment workflow file, freshness skill and tool, no
references to the removed Small Change artifacts), and
PRD-product-coach-v4-audit-redirection-01 (display names of agents, overlays, workflows,
steps, and limits; independence of A8 reviews and A7 validation; PID edits only at
closure or during the PID's own definition; write_scope=integration for A4 only; no
runtime instruction to commit code without stakeholder authorization), and
PRD-product-coach-v4-interaction-modes-01 (modes, write scopes, and telemetry values taken
from core/modes.md; no runtime instruction to request
permission for a mode change), and
PRD-product-coach-v4-engineering-standards-01 (the 11 default standard files under
standards/ validate against the standard file format, via tools/standards.py), and
PRD-product-coach-v4-observability-01 (telemetry tool and schema present, event types equal to
the workflow vocabulary, telemetry gitignored, no v3 token meter or metric templates, AC-OBS-004), and
PRD-product-coach-v4-project-kickoff-01 (workflow W0, its skill and tool present, write_scope=config for
every agent step of W0, AC-KO-006).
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
    "core/naming.md",
    "core/invariants.md",
    "core/document-model.md",
    "core/limits.md",
    "core/modes.md",
    "core/models.md",
    "core/operational-artifacts.md",
    "core/delivery.md",
    "tools/delivery.py",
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
    "telemetry_event.v1.yaml",
    "project_config.v1.yaml",
    "skill.v1.yaml",
    "agent.v1.yaml",
    "workflow.v1.yaml",
    "progress.v1.yaml",
    "scope_change.v1.yaml",
    "review_memory.v1.yaml",
]

REMOVED_V3_PATHS = ["internal-skills", "references", "agents/openai.yaml"]

EXPECTED_AGENTS = {f"A{i}" for i in range(1, 9)}
EXPECTED_WORKFLOWS = {f"W{i}" for i in range(0, 9)}

# Roster table of PRD-product-coach-v4-agent-roster-01:
# id -> (slug, team, role skills, default_mode, allowed_modes, escalation_target, model_tier)
ROSTER = {
    "A1": ("product-coach", "stakeholder_interface", ["normalize-input", "clarify-and-brief", "configure-project",
           "record-telemetry"], "ask", ["ask", "plan", "agent(tmp)", "agent(config)"], "stakeholder", "balanced"),
    "A2": ("product-owner", "product", ["maintain-pid", "write-prd", "refine-prd", "vote-readiness",
            "validate-functional", "document-change", "check-pid-freshness", "decompose-stories"], "agent(docs)", ["ask", "plan", "agent(docs)"],
           "A1", "deep-reasoning"),
    "A3": ("ux", "product", ["review-ui-ux", "refine-prd", "vote-readiness"],
           "plan", ["plan", "agent(tmp)"], "A1", "balanced"),
    "A4": ("tech-lead", "development", ["design-architecture", "evaluate-dependency", "decompose-stories",
           "refine-prd", "vote-readiness", "configure-project"], "plan",
           ["plan", "agent(tmp)", "agent(integration)", "agent(config)"], "A2", "deep-reasoning"),
    "A5": ("software-engineer", "development", ["implement-story"],
           "agent(code)", ["plan", "agent(code)"], "A4", "balanced"),
    "A7": ("qa-engineer", "validation", ["validate-technical"],
           "agent(tmp)", ["plan", "agent(tmp)"], "A1", "balanced"),
    "A6": ("frontend-engineer", "development", ["implement-story", "review-ui-ux"],
           "agent(code)", ["plan", "agent(code)"], "A4", "balanced"),
    "A8": ("code-reviewer", "development", ["review-code"], "plan", ["plan"], "A4", "deep-reasoning"),
}
# Skills every agent may declare on top of its role skills.
CROSS_CUTTING_SKILLS = {"record-telemetry"}
EXPECTED_OVERLAYS = {
    "committee_member": ["A2", "A3", "A4"],
    "proposer_engineer": ["A5", "A6"],
    "qa_security": ["A7"],
}
INTEGRATION_ACTORS = {"A4"}
STAKEHOLDER_ADDRESS_RE = re.compile(
    r"^\s*-\s*(ask|tell|inform|notify|present|question|address|confirm with|report to)\b[^.]*\bstakeholder\b", re.I)

# Directories that make up the v4 runtime (scanned for forbidden terms).
RUNTIME_DIRS = ["core", "skills", "agents", "workflows", "standards", "adapters", "tools"]
RUNTIME_FILES = ["SKILL.md"]

CODEX_USER_PATH_PATTERN = r"~/\.codex"
# Payload grammar only; callers must validate a complete lexical reference.
CODEX_NATIVE_AGENT_PATH_RE = re.compile(
    r"~/\.codex/agents(?:/(?:[A-Za-z0-9_-]+|\*)\.toml)?")

FORBIDDEN_PATTERNS = [
    (r"\blite\b", "v3 lite flow"),
    (r"\bfull\s+(flow|path)\b|`full`", "v3 full flow"),
    (r"change[ -]contract", "v3 Change Contract"),
    (r"flow[-_ ]selection", "v3 flow selection"),
    (r"build[-_ ]vs[-_ ]buy", "renamed to dependency evaluation"),
    (r"library-evaluation-gate", "renamed to dependency-evaluation-gate"),
    (r"normalizar-entrada|analizar-ui-ux|definir-pid|definir-prd|refinar-pid-prd|implementar-prd", "v3 Spanish module name"),
    (r"internal-skills/|references/policies|references/agent-|references/orchestration|references/prompt-presets", "deleted v3 path"),
    (CODEX_USER_PATH_PATTERN, "harness-specific path"),
    (r"token_meter", "v3 token meter (replaced by tools/telemetry.py)"),
]

# Files allowed to mention removed concepts because they document the removal.
FORBIDDEN_ALLOWLIST = {
    "tools/check_layout.py",
    "core/operational-artifacts.md",
    "core/document-model.md",
}

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)

# PRD-product-coach-v4-workflows-handoffs-01
WORKFLOW_DATA_SCHEMAS = ["handoff", "rejection_feedback", "story", "stakeholder_brief", "vote", "progress",
                         "scope_change", "review_memory"]
WORKFLOW_TARGETS = EXPECTED_WORKFLOWS | {"terminal"}
STEP_ID_RE = re.compile(r"^(W[0-8])\.\d+$")
ACTOR_TOKEN_RE = re.compile(r"`(A[1-8]|committee_member|proposer_engineer|qa_security)`")
WORKFLOW_FORBIDDEN_RE = re.compile(r"\blite\b|\bfull\b|change[ -_]?contract|flow[-_ ]selection", re.I)
PRD_DIR = "docs/product/v4/PRDs"
PID_PATH = "docs/product/v4/PID.md"

# PRD-product-coach-increment-01: the Increment workflow replaces the Small Change workflow.
INCREMENT_PATHS = ["workflows/W8-increment.md", "skills/check-pid-freshness/SKILL.md", "tools/pid_freshness.py"]
REMOVED_W8_PATHS = ["workflows/W8-small-change.md", "core/schemas/change_brief.v1.yaml"]
W8_EVENTS = {"freshness_check", "pid_sync", "closure"}
REMOVED_W8_PATTERNS = [
    (r"change[_-]brief", "replaced by the increment PRD"),
    (r"prd_amendment|delivered_via", "PRD amendments were removed"),
    (r"documentation_(status|target)", "documentation after delivery was removed"),
    (r"\bw8_path\b|\bdocumentation_targets\b", "replaced by increment_path_recommendation"),
    (r"[Ss]mall[ _-][Cc]hange", "renamed to Increment"),
]
# Case-sensitive on purpose: the limit name MAX_SMALL_CHANGE_STORIES is kept.
# Only these may name the removed W8 artifacts: this checker, and the migration note of the W8 file.
REMOVED_W8_ALLOWLIST = {"tools/check_layout.py"}
REMOVED_W8_NOTE = ("workflows/W8-increment.md", "## Migrated from")

# PRD-product-coach-v4-audit-redirection-01
# Steps requiring producer isolation (A8 may retain review context): (actor, skill).
INDEPENDENT_STEPS = {("A8", "review-code"), ("A7", "validate-technical")}
# maintain-pid may edit a READY PID only at closure (RED-002, AC-RED-003); elsewhere only a PID in definition.
PID_CLOSURE_STEPS = {"W7.2", "W8.6"}
PID_DEFINITION_CONDITION = "PID in DRAFT or TO REFINE"
EVENTS_BY_WORKFLOW = {"W4": {"freshness_check"}, "W7": {"freshness_check", "pid_sync", "closure"}}
# AC-RED-007: imperative instructions to commit code ("commit the [finished] story"); one optional qualifier
# word, never PID/PRD (closure commit). Allowed only on a line that names the authorization.
COMMIT_CODE_RE = re.compile(
    r"\b(?:git\s+)?commit\s+(?:the\s+|all\s+|its\s+|their\s+|your\s+)?(?:(?!pid\b|prd\b)[a-z-]+\s+)?"
    r"(?:code|changes|stor(?:y|ies)|implementation|work|diff)\b", re.I)
# A line that names the authorization, a prohibition (negation, "Must not do" section), or the temporary story
# branch of a parallel story (operational, local commit in its worktree, W5 Git policy) is allowed.
COMMIT_ALLOWED_RE = re.compile(
    r"authoriz|\bnever\b|\bnot\b|\bno\b|\bpc/<work-id>/<story-id>|\btemporary\s+(?:story\s+)?branch", re.I)
# PRD-product-coach-v4-observability-01: telemetry tool, schema, and removed v3 metric artifacts (AC-OBS-004).
TELEMETRY_PATHS = ["tools/telemetry.py", "skills/record-telemetry/SKILL.md", "core/schemas/telemetry_event.v1.yaml"]
REMOVED_V3_METRICS = [".productcoach/tools/token_meter.py", ".productcoach/metrics/*.template.*"]
TELEMETRY_GITIGNORE = ".productcoach/telemetry/"
LIMIT_ROW_RE = re.compile(r"^\| `(MAX_[A-Z_]+)` \| (\d+) \|([^|]*)\|", re.M)
# PRD-product-coach-v4-project-kickoff-01: Project Kick-off (W0) writes only with write_scope=config (AC-KO-006).
KICKOFF_PATHS = ["workflows/W0-project-kickoff.md", "skills/configure-project/SKILL.md", "tools/project_config.py"]
KICKOFF_WORKFLOW = "W0"
CONFIG_SCOPE = "config"

# PRD-product-coach-v4-interaction-modes-01: core/modes.md frontmatter lists are the single source (MODE-002).
MODES_REL = "core/modes.md"
NO_WRITE_SCOPE = "none"
MODE_LISTS = ("modes", "write_scopes", "mode_switch_values", "permission_outcomes", "interaction_channels")
# Telemetry enum field -> core/modes.md list (MODE-009).
TELEMETRY_MODE_ENUMS = {"mode_switch": "mode_switch_values", "permission_outcome": "permission_outcomes",
                        "interaction_channel": "interaction_channels"}
MODE_CHECK_DIRS = ["core", "skills", "agents", "workflows"]
# AC-MODE-003: instructions to request permission for (or ask the stakeholder for) a mode change.
# `mode` followed by `-` is a requirement id (MODE-003), not a mode.
MODE_PERMISSION_RES = [
    re.compile(r"\b(?:ask|request|seek|obtain|get|need)\w*\b[^.]{0,60}?"
               r"\b(?:permission|approval|consent|confirmation|authori[sz]ation)\b[^.]{0,60}?\bmodes?\b(?!-)", re.I),
    re.compile(r"\b(?:ask|request|tell|prompt)\w*\s+(?:the\s+)?(?:stakeholder|user|them)\b[^.]{0,40}?"
               r"\b(?:switch|change|enable|turn\s+on)\w*\b[^.]{0,30}?\bmodes?\b(?!-)", re.I),
    re.compile(r"\bmodes?\s+(?:change|switch)\w*\b[^.]{0,40}?\b(?:requires?|needs?)\b[^.]{0,40}?"
               r"\b(?:permission|approval|consent|confirmation)\b", re.I),
    re.compile(r"\b(?:switch|chang)\w*\s+(?:to\s+)?(?:the\s+)?(?:`?\w+(?:\(\w+\))?`?\s+)?modes?\b(?!-)[^.]{0,40}?"
               r"\b(?:ask|request|seek)\w*\b[^.]{0,40}?\b(?:permission|approval|consent|confirmation|stakeholder|user)\b", re.I),
    re.compile(r"\bconfirm\w*\s+(?:the\s+)?modes?\s+(?:change|switch)", re.I),
]
MODE_PERMISSION_RES.append(
    re.compile(r"\b(?:enter|switch|chang|mov)\w*\s+(?:to\s+|into\s+)?(?:the\s+)?`?[\w()]+`?\s+modes?\b(?!-)[^.;]{0,40}?"
               r"\b(?:ask|request|seek|obtain|get)\w*\b[^.;]{0,40}?\b(?:permission|approval|consent|confirmation)\b", re.I))
# Context phrases such as "in `ask` mode" name where a step runs, not what is requested. They are removed before
# matching only when no permission word precedes them in the same clause.
MODE_CONTEXT_RE = re.compile(r"\b(?:in|using|via|over|through)\s+(?:the\s+)?`?[\w()]+`?\s+modes?\b", re.I)
MODE_PERMISSION_WORD_RE = re.compile(r"\b(?:permission|approval|consent|confirmation|authori[sz]ation)\b", re.I)
MODE_PERMISSION_ALLOWED_RE = re.compile(r"\bnever\b|\bnot\b|\bno\b|n't\b|\bwithout\b", re.I)
BLOCK_START_RE = re.compile(r"^\s*(?:[-*+]\s|\d+\.\s|#|\||```|---)")


def text_blocks(text: str) -> list[tuple[int, str]]:
    """Join wrapped lines into paragraphs or list items; returns (first line number, joined text)."""
    blocks: list[tuple[int, list[str]]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            blocks.append((lineno, []))
        elif BLOCK_START_RE.match(line) or not blocks or not blocks[-1][1]:
            blocks.append((lineno, [line.strip()]))
        else:
            blocks[-1][1].append(line.strip())
    return [(n, " ".join(parts)) for n, parts in blocks if parts]


MODE_ACTION_RE = re.compile(r"\b(?:work|run|operat|enter|switch|chang|act|us|mov|go|proceed|continu)\w*\b", re.I)


def _strip_mode_context(clause: str) -> str:
    """Keep "in X mode" when it is what a preceding permission request asks for ("approval to run in X mode")."""
    def repl(match: re.Match) -> str:
        words = list(MODE_PERMISSION_WORD_RE.finditer(clause[:match.start()]))
        if words and MODE_ACTION_RE.search(clause[words[-1].end():match.start()]):
            return match.group(0)
        return " "
    return MODE_CONTEXT_RE.sub(repl, clause)


def mode_permission_violation(text: str) -> bool:
    """True when a clause asks for permission or approval for a mode change (AC-MODE-003)."""
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        for clause in sentence.split(";"):
            if MODE_PERMISSION_ALLOWED_RE.search(clause):
                continue
            if any(rx.search(_strip_mode_context(clause)) for rx in MODE_PERMISSION_RES):
                return True
    return False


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


def mode_vocabulary(root: Path) -> dict:
    """Mode values from the core/modes.md frontmatter: modes, write scopes, and every valid agent mode."""
    path = root / MODES_REL
    fm = (parse_frontmatter(path.read_text()) if path.is_file() else None) or {}
    lists = {key: fm.get(key) if isinstance(fm.get(key), list) else [] for key in MODE_LISTS}
    agent_scopes = [s for s in lists["write_scopes"] if s != NO_WRITE_SCOPE]
    plain = [m for m in lists["modes"] if m != "agent"]
    valid = plain + ([f"agent({s})" for s in agent_scopes] if "agent" in lists["modes"] else [])
    return {**lists, "agent_scopes": agent_scopes, "valid": valid,
            "text": f"{', '.join(plain)}, or agent({'|'.join(agent_scopes)})"}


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
        rep.check(bool(str(fm.get("display_name") or "").strip()), f"{rel}: agent has no display name (display_name)")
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
    vocab = mode_vocabulary(root)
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
            rep.check(mode in vocab["valid"], f"{rel}: mode '{mode}' must be {vocab['text']} ({MODES_REL})")
            if mode == "agent(integration)":
                rep.check(agent_id in INTEGRATION_ACTORS, f"{rel}: only {sorted(INTEGRATION_ACTORS)} may run agent(integration)")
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
            display = ov.get(f"{name}_display_name")
            rep.check(isinstance(display, str) and bool(display.strip()),
                      f"agents/overlays.md: overlay {name} has no display name ({name}_display_name)")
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


def _body_steps(body: str) -> list[tuple]:
    """Rows of the body `## Steps` table as (step_id, name, actors+overlays, skills, mode, scope)."""
    rows, in_steps = [], False
    for line in body.splitlines():
        if line.startswith("## "):
            in_steps = line.strip() == "## Steps"
            continue
        if not (in_steps and line.startswith("| `W")):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 7:
            rows.append(("<malformed>", line))
            continue
        step, name = cells[0].strip("`"), cells[1]
        actors = tuple(sorted(set(ACTOR_TOKEN_RE.findall(cells[2]))))
        skills = tuple(sorted(re.findall(r"`skills/([a-z-]+)`", cells[3])))
        modes = re.findall(r"`(ask|plan|agent)`", cells[4])
        scope = cells[5].strip("`") if cells[5] != "-" else "none"
        rows.append((step, name, actors, skills, modes[0] if len(modes) == 1 else f"<{cells[4]}>", scope))
    return rows


def _as_list(value) -> list:
    return value if isinstance(value, list) else ([] if value in (None, "") else [value])


def check_workflows(root: Path, rep: Report, skills: dict[str, list[str]] | None = None) -> None:
    from yaml_subset import YamlSubsetError, load_frontmatter, loads

    schema = loads((root / "core/schemas/workflow.v1.yaml").read_text())
    vocab = mode_vocabulary(root)
    keys, step_keys = schema["required_keys"], schema["step_required_keys"]
    vocabulary = set(schema["telemetry_event_types"])
    limits_text = (root / "core/limits.md").read_text() if (root / "core/limits.md").is_file() else ""
    limit_names = set(re.findall(r"^\| `(MAX_[A-Z_]+)` \|", limits_text, re.M))
    for limit, _, display in LIMIT_ROW_RE.findall(limits_text):
        rep.check(bool(display.strip()) and not display.strip().startswith("`"),
                  f"core/limits.md: limit {limit} has no display name (Name column)")
    agents, overlay_bases, overlay_workflows = {}, {}, {}
    for agent_md in sorted((root / "agents").glob("*.md")):
        fm = load_frontmatter(agent_md.read_text())
        if fm and fm.get("kind") == "agent":
            agents[fm["id"]] = fm
        elif fm and fm.get("kind") == "overlay_registry":
            for name in fm.get("overlays", []):
                overlay_bases[name] = fm.get(f"{name}_base_actors", [])
                overlay_workflows[name] = fm.get(f"{name}_workflows", [])
    skills = skills or {}
    readme = (root / "workflows/README.md").read_text() if (root / "workflows/README.md").is_file() else ""
    ids = set()
    for wf_md in sorted((root / "workflows").glob("W*.md")):
        rel = wf_md.relative_to(root).as_posix()
        text = wf_md.read_text()
        try:
            fm = load_frontmatter(text)
        except YamlSubsetError as exc:
            rep.check(False, f"{rel}: frontmatter does not parse: {exc}")
            continue
        rep.check(fm is not None, f"{rel}: missing frontmatter")
        if not fm:
            continue
        for key in keys:
            rep.check(key in fm, f"{rel}: missing frontmatter key '{key}'")
        wid = fm.get("id")
        ids.add(wid)
        rep.check(isinstance(fm.get("name"), str) and bool(fm.get("name", "").strip()), f"{rel}: workflow has no display name (name)")
        rep.check(wf_md.name.startswith(f"{wid}-"), f"{rel}: file name does not start with id {wid}")
        rep.check(fm.get("status") == "ready", f"{rel}: status '{fm.get('status')}' != ready")
        participants = set(_as_list(fm.get("participants")))
        rep.check(fm.get("owner") in participants, f"{rel}: owner {fm.get('owner')} not in participants")
        for limit in _as_list(fm.get("limits")):
            rep.check(limit in limit_names, f"{rel}: unknown limit {limit} (core/limits.md)")
        for key in ("accept_targets", "reject_targets"):
            targets = _as_list(fm.get(key))
            rep.check(bool(targets), f"{rel}: {key} is empty")
            for target in targets:
                rep.check(target in WORKFLOW_TARGETS, f"{rel}: {key} has unknown target {target}")
        events = set(_as_list(fm.get("telemetry_events")))
        for event in sorted(events - vocabulary):
            rep.errors.append(f"{rel}: telemetry event '{event}' not in workflow.v1 vocabulary")
        required_events = {"step_start", "step_end", "handoff"}
        if fm.get("limits"):
            required_events.add("limit_reached")
        if wid in {"W4", "W7", "W8"}:
            required_events.add("stakeholder_decision")
        if wid == "W8":
            required_events |= W8_EVENTS
        required_events |= EVENTS_BY_WORKFLOW.get(wid, set())
        for event in sorted(required_events - events):
            rep.errors.append(f"{rel}: telemetry_events lacks '{event}'")
        expected_rows, step_names = [], {}
        steps = fm.get("steps") if isinstance(fm.get("steps"), list) else []
        rep.check(bool(steps), f"{rel}: steps must be a non-empty list of step maps")
        for n, step in enumerate(steps):
            where = f"{rel}: step #{n + 1}"
            if not isinstance(step, dict):
                rep.check(False, f"{where}: must be a map with {step_keys}")
                continue
            for key in step_keys:
                rep.check(key in step, f"{where}: missing key '{key}'")
            sid = str(step.get("step_id"))
            match = STEP_ID_RE.match(sid)
            rep.check(bool(match) and match.group(1) == wid, f"{where}: step_id '{sid}' must be {wid}.<n>")
            step_name = step.get("name")
            rep.check(isinstance(step_name, str) and bool(step_name.strip()), f"{where} ({sid}): step has no display name (name)")
            if sid in step_names:
                rep.check(step_names[sid] == step_name, f"{where} ({sid}): name '{step_name}' != '{step_names[sid]}' of the same step_id")
            step_names.setdefault(sid, step_name)
            actors, overlays = _as_list(step.get("actor")), _as_list(step.get("overlays"))
            step_skills = _as_list(step.get("skill"))
            mode, scope = step.get("required_mode"), step.get("write_scope")
            rep.check(bool(actors), f"{where} ({sid}): actor is empty")
            rep.check(mode in vocab["modes"], f"{where} ({sid}): required_mode '{mode}' not in {vocab['modes']} ({MODES_REL})")
            if mode == "agent":
                rep.check(scope in vocab["agent_scopes"],
                          f"{where} ({sid}): agent mode needs write_scope {'|'.join(vocab['agent_scopes'])} ({MODES_REL})")
                effective = f"agent({scope})"
                if scope == "integration":
                    rep.check(set(actors) <= INTEGRATION_ACTORS and not overlays,
                              f"{where} ({sid}): write_scope integration is reserved to {sorted(INTEGRATION_ACTORS)}")
                if wid == KICKOFF_WORKFLOW:
                    rep.check(scope == CONFIG_SCOPE,
                              f"{where} ({sid}): agent steps of {KICKOFF_WORKFLOW} must declare write_scope "
                              f"{CONFIG_SCOPE}, got {scope} (AC-KO-006)")
            else:
                rep.check(scope == NO_WRITE_SCOPE, f"{where} ({sid}): write_scope must be {NO_WRITE_SCOPE} for {mode}")
                effective = mode
            for key in ("inputs", "outputs"):
                rep.check(bool(_as_list(step.get(key))), f"{where} ({sid}): {key} is empty")
            independence = step.get("independence")
            rep.check(independence in (None, "required"), f"{where} ({sid}): independence must be 'required' when set")
            for actor in actors:
                for skill in step_skills:
                    if (actor, skill) in INDEPENDENT_STEPS:
                        rep.check(independence == "required",
                                  f"{where} ({sid}): {actor} {skill} step must declare independence: required (RED-007)")
            if "maintain-pid" in step_skills and scope == "docs" and sid not in PID_CLOSURE_STEPS:
                rep.check(PID_DEFINITION_CONDITION in str(step.get("condition") or ""),
                          f"{where} ({sid}): maintain-pid edits the PID outside closure ({sorted(PID_CLOSURE_STEPS)}) "
                          f"without condition '{PID_DEFINITION_CONDITION}' (AC-RED-003)")
            for overlay in overlays:
                rep.check(overlay in overlay_bases, f"{where} ({sid}): unknown overlay {overlay}")
                rep.check(overlay in participants, f"{rel}: overlay {overlay} of {sid} not in participants")
                rep.check(wid in overlay_workflows.get(overlay, []), f"agents/overlays.md: {overlay}_workflows lacks {wid} ({sid})")
                for base in overlay_bases.get(overlay, []):
                    modes = (agents.get(base) or {}).get("allowed_modes", [])
                    rep.check(effective in modes, f"{where} ({sid}): overlay base {base} cannot run {effective}")
            for actor in actors:
                agent = agents.get(actor)
                rep.check(agent is not None, f"{where} ({sid}): unknown actor {actor}")
                if not agent:
                    continue
                rep.check(actor in participants, f"{rel}: actor {actor} of {sid} not in participants")
                rep.check(effective in (agent.get("allowed_modes") or []),
                          f"{where} ({sid}): {actor} cannot run {effective} (allowed_modes {agent.get('allowed_modes')})")
                rep.check(wid in (agent.get("workflows") or []), f"agents/{agent.get('slug')}.md: workflows lacks {wid} ({sid})")
            for skill in step_skills:
                rep.check(skill in skills, f"{where} ({sid}): unknown skill {skill}")
                for actor in actors:
                    if skill in skills:
                        rep.check(actor in skills[skill], f"{where} ({sid}): skills/{skill} used_by lacks {actor}")
            expected_rows.append((sid, step_name, tuple(sorted(set(actors) | set(overlays))), tuple(sorted(step_skills)),
                                  mode, scope))
        for label, code in [(fm.get("name"), wid)] + [(name, sid) for sid, name in step_names.items()]:
            rep.check(f"{label} (`{code}`)" in readme, f"workflows/README.md: Names lacks '{label} (`{code}`)'")
        body_rows = _body_steps(FRONTMATTER_RE.sub("", text, count=1))
        rep.check(body_rows == expected_rows,
                  f"{rel}: body Steps table out of sync with frontmatter steps: "
                  f"{[r for r in body_rows if r not in expected_rows] or ''} vs {[r for r in expected_rows if r not in body_rows] or ''}")
        for lineno, line in enumerate(text.splitlines(), 1):
            if WORKFLOW_FORBIDDEN_RE.search(line):
                rep.errors.append(f"{rel}:{lineno}: AC-WF-006 removed v3 cost-mode term: {line.strip()[:100]}")
    rep.check(ids == EXPECTED_WORKFLOWS, f"workflows: expected {sorted(EXPECTED_WORKFLOWS)}, found {sorted(i for i in ids if i)}")


def prd_states(root: Path) -> dict[str, str]:
    states = {}
    for prd in sorted((root / PRD_DIR).glob("PRD-*.md")):
        match = re.search(r"^- state: `([A-Z ]+)`", prd.read_text(), re.M)
        if match:
            states[prd.stem] = match.group(1)
    return states


def check_contracts(root: Path, rep: Report) -> None:
    """Shared schemas, limits parity, rejection categories, and stubs of closed PRDs."""
    from yaml_subset import YamlSubsetError, load_frontmatter, loads

    for name in WORKFLOW_DATA_SCHEMAS:
        rel = f"core/schemas/{name}.v1.yaml"
        try:
            data = loads((root / rel).read_text())
        except (OSError, YamlSubsetError) as exc:
            rep.check(False, f"{rel}: does not parse: {exc}")
            continue
        rep.check(data.get("schema") == f"{name}.v1", f"{rel}: schema id != {name}.v1")
        rep.check(data.get("status") == "ready", f"{rel}: status '{data.get('status')}' != ready")
        fields = data.get("fields") if isinstance(data.get("fields"), dict) else {}
        required = data.get("required_keys") or []
        rep.check(bool(required) and set(required) <= set(fields), f"{rel}: required_keys must be declared in fields")
        for key, spec in fields.items():
            rep.check(isinstance(spec, dict) and "type" in spec, f"{rel}: field '{key}' lacks a type spec")
        rep.check(bool(data.get("rules")), f"{rel}: no rules listed")

    # Rejection categories: schema enum == default_origin == workflows/README.md table == PID table.
    rf = loads((root / "core/schemas/rejection_feedback.v1.yaml").read_text())
    enum = rf["fields"]["rejection_category"]["values"]
    rep.check(list(rf.get("default_origin", {})) == enum, "rejection_feedback.v1: default_origin keys != rejection_category values")

    def category_table(text: str) -> dict[str, str]:
        start = text.find("### Rejection categories")
        if start < 0:
            return {}
        section = text[start:]
        end = re.compile(r"^#", re.M).search(section, section.find("\n") + 1)
        section = section[: end.start()] if end else section
        return dict(re.findall(r"^\| `([a-z_]+)` \| (.+?) \|$", section, re.M))

    for rel in ("workflows/README.md", PID_PATH):
        if (root / rel).is_file():
            table = category_table((root / rel).read_text())
            rep.check(list(table) == enum, f"{rel}: rejection categories {list(table)} != schema {enum}")
            for cat, origin in table.items():
                expected = rf["default_origin"].get(cat)
                cell = origin.strip("`")
                ok = (cell == expected) or (expected == "sender" and cell.startswith("Sender step")) or (expected == "none" and "none" in cell)
                rep.check(ok, f"{rel}: default origin of {cat} '{cell}' != schema '{expected}'")

    # Limits: PID table values == core/limits.md.
    limits = dict(re.findall(r"^\| `(MAX_[A-Z_]+)` \| (\d+) \|", (root / "core/limits.md").read_text(), re.M))
    if (root / PID_PATH).is_file():
        pid = dict(re.findall(r"^\| `(MAX_[A-Z_]+)=(\d+)` \|", (root / PID_PATH).read_text(), re.M))
        rep.check(pid == limits, f"core/limits.md {limits} != PID anti-loop limits {pid}")

    # No stub or skeleton left whose owner PRD is already in QA or DONE.
    states = prd_states(root)
    candidates = list((root / "core").rglob("*")) + list((root / "skills").glob("*/SKILL.md")) + list((root / "workflows").glob("*.md")) + list((root / "agents").glob("*.md"))
    for path in sorted(p for p in candidates if p.is_file() and p.suffix in {".md", ".yaml"}):
        rel = path.relative_to(root).as_posix()
        text = path.read_text()
        try:
            data = load_frontmatter(text) if path.suffix == ".md" else loads(text)
        except YamlSubsetError:
            data = parse_frontmatter(text) if path.suffix == ".md" else None
        if not isinstance(data, dict):
            continue
        owner, status = data.get("owner_prd"), data.get("status")
        if status in {"stub", "skeleton"} and states.get(owner) in {"QA", "DONE"}:
            rep.errors.append(f"{rel}: still '{status}' but owner {owner} is {states[owner]}")


def iter_runtime_files(root: Path):
    for rel in RUNTIME_FILES:
        if (root / rel).is_file():
            yield root / rel
    for d in RUNTIME_DIRS:
        base = root / d
        if base.exists():
            yield from (p for p in sorted(base.rglob("*")) if p.is_file() and p.suffix in {".md", ".yaml", ".yml", ".py"})


def _is_native_codex_reference(token: str) -> bool:
    """Accept a whole whitespace-delimited reference, never a path/URI fragment.

    One outer prose punctuation mark and balanced prose brackets are allowed.
    A quoted/code payload must itself be the exact native path. Anything after
    a closing delimiter (except that outer punctuation) stays in the token and
    fails. This intentionally does not interpret links, URIs or shell paths.
    """
    if token and token[-1] in ".,;:!?":
        token = token[:-1]
    brackets = {"(": ")", "[": "]", "{": "}"}
    while token and token[0] in brackets:
        if not token.endswith(brackets[token[0]]):
            return False
        token = token[1:-1]
    if token and token[0] in "'\"`":
        if len(token) < 2 or token[-1] != token[0]:
            return False
        token = token[1:-1]
    return CODEX_NATIVE_AGENT_PATH_RE.fullmatch(token) is not None


def _without_native_codex_references(line: str) -> str:
    """Mask whole recognized references for the Codex-path check only."""
    return re.sub(r"\S+", lambda match: "" if _is_native_codex_reference(match.group())
                  else match.group(), line)


def check_forbidden_terms(root: Path, rep: Report) -> None:
    for path in iter_runtime_files(root):
        rel = path.relative_to(root).as_posix()
        if rel in FORBIDDEN_ALLOWLIST:
            continue
        text = strip_frontmatter_list(path.read_text(), "migrated_from")
        for lineno, line in enumerate(text.splitlines(), 1):
            for pattern, reason in FORBIDDEN_PATTERNS:
                candidate = line
                if pattern == CODEX_USER_PATH_PATTERN and rel.startswith("adapters/codex/"):
                    # Complete tokens only; no quote/URL/path fragment stripping.
                    # Other paths and other term checks retain their original text.
                    candidate = _without_native_codex_references(line)
                if re.search(pattern, candidate, re.I):
                    rep.errors.append(f"{rel}:{lineno}: forbidden term ({reason}): {line.strip()[:100]}")
                    rep.checks += 1


def check_increment(root: Path, rep: Report) -> None:
    """PRD-product-coach-increment-01: W8 Increment files exist and the Small Change artifacts are gone."""
    for rel in INCREMENT_PATHS:
        rep.check((root / rel).is_file(), f"missing {rel} (PRD-product-coach-increment-01)")
    for rel in REMOVED_W8_PATHS:
        rep.check(not (root / rel).exists(), f"removed W8 artifact still present: {rel}")
    for path in iter_runtime_files(root):
        rel = path.relative_to(root).as_posix()
        if rel in REMOVED_W8_ALLOWLIST:
            continue
        text = strip_frontmatter_list(path.read_text(), "migrated_from")
        in_note = False
        rep.checks += 1
        for lineno, line in enumerate(text.splitlines(), 1):
            if line.startswith("## "):
                in_note = (rel, line.strip()) == REMOVED_W8_NOTE
            if in_note:
                continue
            for pattern, reason in REMOVED_W8_PATTERNS:
                if re.search(pattern, line):
                    rep.errors.append(f"{rel}:{lineno}: removed W8 concept ({reason}): {line.strip()[:100]}")


def check_commit_policy(root: Path, rep: Report) -> None:
    """AC-RED-007: no runtime instruction tells an agent to commit code without a recorded authorization."""
    for path in iter_runtime_files(root):
        rel = path.relative_to(root).as_posix()
        if rel == "tools/check_layout.py":
            continue
        rep.checks += 1
        section = ""
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            if line.startswith("## "):
                section = line[3:].strip().lower()
            if section == "must not do":
                continue
            if COMMIT_CODE_RE.search(line) and not COMMIT_ALLOWED_RE.search(line):
                rep.errors.append(f"{rel}:{lineno}: instruction to commit code without stakeholder authorization "
                                  f"(AC-RED-007): {line.strip()[:100]}")


def check_modes(root: Path, rep: Report) -> None:
    """PRD-product-coach-v4-interaction-modes-01: MODE-001, MODE-002, MODE-009, AC-MODE-003."""
    from yaml_subset import YamlSubsetError, loads

    vocab = mode_vocabulary(root)
    path = root / MODES_REL
    text = path.read_text() if path.is_file() else ""
    body = FRONTMATTER_RE.sub("", text, count=1)
    for key in MODE_LISTS:
        rep.check(bool(vocab[key]), f"{MODES_REL}: frontmatter list '{key}' is missing or empty")
    for value in vocab["modes"] + vocab["write_scopes"] + vocab["interaction_channels"]:
        rep.check(f"| `{value}` |" in body, f"{MODES_REL}: '{value}' is listed in the frontmatter but has no table row")
    try:
        fields = loads((root / "core/schemas/telemetry_event.v1.yaml").read_text()).get("fields") or {}
    except (OSError, YamlSubsetError) as exc:
        rep.check(False, f"core/schemas/telemetry_event.v1.yaml: does not parse: {exc}")
        fields = {}
    for field, key in TELEMETRY_MODE_ENUMS.items():
        values = (fields.get(field) or {}).get("values") if isinstance(fields.get(field), dict) else None
        rep.check(values == vocab[key], f"telemetry_event.v1: {field} values {values} != {MODES_REL} {key} {vocab[key]}")
    for field in ("mode", "required_mode"):
        rep.check(field in fields, f"telemetry_event.v1: missing field '{field}' (MODE-009)")
    files = [root / "SKILL.md"] + [p for d in MODE_CHECK_DIRS if (root / d).exists()
                                   for p in sorted((root / d).rglob("*")) if p.is_file() and p.suffix in {".md", ".yaml"}]
    for path in files:
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        rep.checks += 1
        for lineno, block in text_blocks(path.read_text()):
            if mode_permission_violation(block):
                rep.errors.append(f"{rel}:{lineno}: instruction to request permission for a mode change "
                                  f"(AC-MODE-003): {block[:100]}")


def check_standards(root: Path, rep: Report) -> None:
    """PRD-product-coach-v4-engineering-standards-01: AC-STD-001 (default standards valid, STD-REQ-001/002)."""
    from standards import DEFAULT_FILES, validate

    rep.check((root / "standards/README.md").is_file(), "missing standards/README.md")
    result = validate(root)
    for name in DEFAULT_FILES:
        rep.check(name in result["defaults"], f"missing default standard: standards/{name}.md (AC-STD-001)")
    for err in result["errors"]:
        rep.check(False, f"{err} (AC-STD-001)")


def check_telemetry(root: Path, rep: Report) -> None:
    """PRD-product-coach-v4-observability-01: schema matches the workflow vocabulary; v3 metric tools removed."""
    from yaml_subset import YamlSubsetError, loads

    for rel in TELEMETRY_PATHS:
        rep.check((root / rel).is_file(), f"missing {rel} (PRD-product-coach-v4-observability-01)")
    for pattern in REMOVED_V3_METRICS:
        for path in sorted(root.glob(pattern)):
            rep.check(False, f"v3 metric artifact still present: {path.relative_to(root).as_posix()} (AC-OBS-004)")
    gitignore = root / ".gitignore"
    if gitignore.is_file():
        rep.check(TELEMETRY_GITIGNORE in gitignore.read_text().splitlines(),
                  f".gitignore does not ignore {TELEMETRY_GITIGNORE}")
    try:
        schema = loads((root / "core/schemas/telemetry_event.v1.yaml").read_text())
        workflow = loads((root / "core/schemas/workflow.v1.yaml").read_text())
    except (OSError, YamlSubsetError) as exc:
        rep.check(False, f"telemetry schemas do not parse: {exc}")
        return
    types = list((schema.get("event_types") or {}))
    rep.check(schema.get("status") == "ready", "telemetry_event.v1: status != ready")
    rep.check(types == ((schema.get("fields") or {}).get("event_type") or {}).get("values"),
              "telemetry_event.v1: event_types keys != event_type values")
    rep.check(sorted(types) == sorted(workflow.get("telemetry_event_types") or []),
              f"workflow.v1 telemetry_event_types != telemetry_event.v1 event types {types}")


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
        check_workflows(root, rep, skills)
        check_contracts(root, rep)
    check_forbidden_terms(root, rep)
    check_increment(root, rep)
    for rel in KICKOFF_PATHS:
        rep.check((root / rel).is_file(), f"missing {rel} (PRD-product-coach-v4-project-kickoff-01)")
    check_commit_policy(root, rep)
    check_modes(root, rep)
    check_standards(root, rep)
    check_telemetry(root, rep)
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
