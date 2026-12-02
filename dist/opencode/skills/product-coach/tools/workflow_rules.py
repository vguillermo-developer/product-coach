#!/usr/bin/env python3
"""Deterministic workflow rules for Product Coach v4.

Implements the mechanically checkable parts of
PRD-product-coach-v4-workflows-handoffs-01, PRD-product-coach-increment-01,
PRD-product-coach-v4-audit-redirection-01, and
PRD-product-coach-v4-interaction-modes-01:
- validation of `handoff.v1`, `rejection_feedback.v1`, `story.v1`,
  `stakeholder_brief.v1`, and `vote.v1` instances, driven by the field specs in
  `core/schemas/*.yaml` plus the rule ids listed there;
- loops: retry vs escalation, `repeated_failure`, limits from `core/limits.md`;
- escalation path from each agent's `escalation_target`;
- origin attribution (self-check first, evidence required);
- the W1 brief gate, story plan checks, vote consolidation, and the W8 Increment
  rules (path recommendation, increment PRD states, freshness outcomes, scope
  changes; the freshness check itself is `tools/pid_freshness.py`);
- freshness routing on the standard path (`W4.6`, `W7.2`) and PRD transitions;
- roles vs executions: `independence_outcome` and one stakeholder warning per session;
- parallel stories: worktree plan and integration sequence (git policy);
- session recovery from a progress file (`resume_point`) and the durable decision
  check before cleanup (`cleanup_allowed`);
- interaction modes (`core/modes.md`): mode transitions, harness-blocked actions,
  stakeholder channel selection, plan approval, outstanding `pending_events`, and
  mode walkthroughs over workflow steps (`mode_walkthrough`);
- scripted walkthroughs over workflow boundaries (`walkthrough`);
- engineering standards (PRD-product-coach-v4-engineering-standards-01): a
  `standards_violation` cites a rule ID or an A4 decision (`RF-005`), and story
  `standards_refs` belong to `standards_effective` (`ST-006`, `check_plan`).

Python standard library only.

Usage:
  python3 tools/workflow_rules.py validate <schema> <instance.json>
  python3 tools/workflow_rules.py walkthrough <scenario.json> [...]
  python3 tools/workflow_rules.py resume <progress.md>
Exit code 0 when valid, 1 otherwise.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yaml_subset import load_frontmatter, loads  # noqa: E402

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
DATA_SCHEMAS = ["handoff", "rejection_feedback", "story", "stakeholder_brief", "vote", "progress",
                "scope_change", "review_memory"]
ESCALATION_TERMINAL = "stakeholder"
BRIEF_GATE_SCORE = 0.85
STEP_RE = re.compile(r"^W([0-8])(?:\.(\d+))?$")
COND_RE = re.compile(r"^(\w+)\s+(==|!=|>=|<=|>|<|is_non_empty)\s*(.*)$")
VOTE_ROLE_ACTORS = {"PO": {"A2"}, "UX": {"A3"}, "TL": {"A4"}, "proposer_engineer": {"A5", "A7"}, "qa_security": {"A6"}}
# Limits that count iterations (attempts) instead of retries: the rejection of iteration N escalates
# (core/limits.md, Counting and "Readiness committee specifics").
ITERATION_LIMITS = {"MAX_VOTE_ITERATIONS"}
# RF-005 (STD-REQ-005): a standards_violation cites a standard rule ID, or a recorded A4 technical decision when no
# standards are effective (STD-REQ-006).
STANDARD_RULE_RE = re.compile(r"^STD-[A-Z]+-\d{3}$")
A4_DECISION_RE = re.compile(r"^A4-decision:[A-Za-z0-9._-]+$")


class Repo:
    """Read-only view of the canonical source needed by the rules."""

    def __init__(self, root: Path = DEFAULT_ROOT) -> None:
        self.root = Path(root)
        self._schemas: dict[str, dict] = {}
        self._limits: dict[str, int] | None = None
        self._agents: dict[str, dict] | None = None
        self._workflows: dict[str, dict] | None = None
        self._modes: dict | None = None

    def schema(self, name: str) -> dict:
        name = name[:-3] if name.endswith(".v1") else name
        if name not in self._schemas:
            path = self.root / "core/schemas" / f"{name}.v1.yaml"
            self._schemas[name] = loads(path.read_text())
        return self._schemas[name]

    @property
    def limits(self) -> dict[str, int]:
        if self._limits is None:
            text = (self.root / "core/limits.md").read_text()
            self._limits = {k: int(v) for k, v in re.findall(r"^\| `(MAX_[A-Z_]+)` \| (\d+) \|", text, re.M)}
        return self._limits

    @property
    def agents(self) -> dict[str, dict]:
        if self._agents is None:
            self._agents = {}
            for path in sorted((self.root / "agents").glob("*.md")):
                fm = load_frontmatter(path.read_text())
                if fm and fm.get("kind") == "agent":
                    self._agents[fm["id"]] = fm
        return self._agents

    @property
    def escalation_targets(self) -> dict[str, str]:
        targets = {aid: fm["escalation_target"] for aid, fm in self.agents.items()}
        overlays = load_frontmatter((self.root / "agents/overlays.md").read_text()) or {}
        for name in overlays.get("overlays", []) or []:
            targets[name] = overlays[f"{name}_escalation_target"]
        return targets

    @property
    def modes(self) -> dict:
        """Frontmatter of core/modes.md: the canonical mode, write_scope, and telemetry value lists."""
        if self._modes is None:
            self._modes = load_frontmatter((self.root / "core/modes.md").read_text()) or {}
        return self._modes

    @property
    def workflows(self) -> dict[str, dict]:
        if self._workflows is None:
            self._workflows = {}
            for path in sorted((self.root / "workflows").glob("W*.md")):
                fm = load_frontmatter(path.read_text())
                if fm:
                    self._workflows[fm["id"]] = fm
        return self._workflows


# ---------------------------------------------------------------- generic validation

def _literal(text: str):
    text = text.strip().strip("'\"")
    if text in ("true", "false"):
        return text == "true"
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return text


def condition_holds(expr: str, obj: dict) -> bool:
    match = COND_RE.match(expr.strip())
    if not match:
        raise ValueError(f"unsupported condition: {expr}")
    name, op, raw = match.groups()
    value = obj.get(name)
    if op == "is_non_empty":
        return bool(value)
    if value is None:
        return False
    target = _literal(raw)
    try:
        return {"==": value == target, "!=": value != target, ">": value > target, ">=": value >= target,
                "<": value < target, "<=": value <= target}[op]
    except TypeError:
        return False


def _check_type(spec, value, path: str, repo: Repo, errors: list[str]) -> None:
    if isinstance(spec, str):
        spec = {"type": spec}
    kind = spec.get("type")
    if kind == "string":
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{path}: expected non-empty string")
            return
        if "pattern" in spec and not re.match(spec["pattern"], value):
            errors.append(f"{path}: '{value}' does not match {spec['pattern']}")
    elif kind == "enum":
        if value not in spec.get("values", []):
            errors.append(f"{path}: '{value}' not in {spec.get('values')}")
    elif kind in ("integer", "number"):
        ok = isinstance(value, int) if kind == "integer" else isinstance(value, (int, float))
        if not ok or isinstance(value, bool):
            errors.append(f"{path}: expected {kind}")
            return
        if "min" in spec and value < spec["min"]:
            errors.append(f"{path}: {value} < min {spec['min']}")
        if "max" in spec and value > spec["max"]:
            errors.append(f"{path}: {value} > max {spec['max']}")
    elif kind == "boolean":
        if not isinstance(value, bool):
            errors.append(f"{path}: expected boolean")
    elif kind == "list":
        if not isinstance(value, list):
            errors.append(f"{path}: expected list")
            return
        if len(value) < spec.get("min_items", 0):
            errors.append(f"{path}: expected at least {spec['min_items']} item(s)")
        if "items" in spec:
            for i, item in enumerate(value):
                _check_type(spec["items"], item, f"{path}[{i}]", repo, errors)
    elif kind == "object":
        if not isinstance(value, dict):
            errors.append(f"{path}: expected object")
            return
        if "schema" in spec:
            errors.extend(validate(spec["schema"], value, repo, prefix=path))
        elif "fields" in spec:
            _check_object(spec, value, path, repo, errors, strict=True)
    else:
        raise ValueError(f"{path}: unsupported type in schema: {kind}")


def _check_object(spec: dict, obj: dict, path: str, repo: Repo, errors: list[str], strict: bool) -> None:
    fields = spec.get("fields", {})
    for key in spec.get("required_keys", []):
        if key not in obj:
            errors.append(f"{path}: missing required key '{key}'")
    if strict:
        for key in obj:
            if key not in fields:
                errors.append(f"{path}: unknown key '{key}'")
    for key, fspec in fields.items():
        if not isinstance(fspec, dict):
            continue
        if "required_when" in fspec and key not in obj and condition_holds(fspec["required_when"], obj):
            errors.append(f"{path}: '{key}' required when {fspec['required_when']}")
        if "forbidden_when" in fspec and key in obj and condition_holds(fspec["forbidden_when"], obj):
            errors.append(f"{path}: '{key}' not allowed when {fspec['forbidden_when']}")
        if key in obj:
            _check_type(fspec, obj[key], f"{path}.{key}", repo, errors)


def validate(schema_name: str, instance, repo: Repo | None = None, prefix: str | None = None) -> list[str]:
    """Return a list of problems; empty when the instance is valid."""
    repo = repo or Repo()
    name = schema_name[:-3] if schema_name.endswith(".v1") else schema_name
    schema = repo.schema(name)
    path = prefix or name
    if not isinstance(instance, dict):
        return [f"{path}: expected object"]
    errors: list[str] = []
    _check_object(schema, instance, path, repo, errors, strict=True)
    extra = RULES.get(name)
    if extra and not errors:
        errors.extend(extra(instance, repo, path))
    return errors


# ---------------------------------------------------------------- schema-specific rules

def _step_index(step: str) -> tuple[int, int]:
    match = STEP_RE.match(step)
    return (int(match.group(1)), int(match.group(2) or 0)) if match else (0, 0)


def _same_or_inside(origin: str, detected: str) -> bool:
    return origin == detected or detected.startswith(origin + ".")


def effective_origin(feedback: dict) -> str:
    """RF-003: attribution to an earlier step needs a self-check and evidence; otherwise the current step."""
    suspected, detected = feedback["suspected_origin_step"], feedback["detected_in_step"]
    if _same_or_inside(suspected, detected):
        return detected
    ruled_out = feedback["self_check_result"]["status"] == "own_step_ruled_out"
    pointed = any(e.get("origin_step") == suspected for e in feedback["evidence"])
    return suspected if ruled_out and pointed else detected


def _rules_rejection_feedback(fb: dict, repo: Repo, path: str) -> list[str]:
    errors = []
    attempts = [p["attempt"] for p in fb["prior_attempts"]]
    if len(attempts) != len(set(attempts)):
        errors.append(f"{path}.prior_attempts: duplicated attempt numbers")
    if fb["rejection_category"] == "standards_violation" and not any(
            STANDARD_RULE_RE.match(c) or A4_DECISION_RE.match(c) for c in fb["failed_criteria"]):
        errors.append(f"{path}.failed_criteria: RF-005 a standards_violation must cite a rule ID (STD-<AREA>-NNN) "
                      f"or an A4 technical decision (A4-decision:<decision_id>)")
    return errors


def _rules_handoff(ho: dict, repo: Repo, path: str) -> list[str]:
    errors = []
    workflows = repo.workflows
    for side, wf_key in (("sender", "from_workflow"), ("receiver", "to_workflow")):
        wf = workflows.get(ho[wf_key])
        if wf and ho[side] not in (wf.get("participants") or []):
            errors.append(f"{path}.{side}: {ho[side]} is not a participant of {ho[wf_key]}")
    fb = ho.get("rejection_feedback")
    if fb and len(fb["prior_attempts"]) != ho["attempt"] - 1:
        errors.append(f"{path}: HO-003 prior_attempts must list the {ho['attempt'] - 1} earlier attempt(s)")
    persisted, carried = set(ho.get("pending_events_persisted", [])), set(ho.get("pending_events_carried", []))
    if ho["handoff_id"] in persisted | carried:
        errors.append(f"{path}: HO-006 a handoff cannot persist or carry its own pending_events")
    if persisted & carried:
        errors.append(f"{path}: HO-006 {sorted(persisted & carried)} both persisted and carried")
    if carried and not ho.get("pending_events"):
        errors.append(f"{path}: HO-006 pending_events_carried without pending_events")
    return errors


def _rules_story(story: dict, repo: Repo, path: str) -> list[str]:
    errors = []
    if story["story_id"] in story["depends_on"]:
        errors.append(f"{path}.depends_on: story depends on itself")
    ids = [ac["id"] for ac in story["acceptance_criteria"]]
    if len(ids) != len(set(ids)):
        errors.append(f"{path}.acceptance_criteria: duplicated ids")
    if story.get("planning_version") == 2:
        for ac in story["acceptance_criteria"]:
            for key in ("case", "expected", "requirement_refs"):
                if not ac.get(key):
                    errors.append(f"{path}: ST-008 {ac['id']} lacks {key}")
            if not set(ac.get("requirement_refs", [])) <= set(story["requirement_refs"]):
                errors.append(f"{path}: ST-008 {ac['id']} refers outside story requirements")
        if story["planning_agreement"]["content_ref"] != story_content_ref(story):
            errors.append(f"{path}: ST-007 planning agreement is stale for this story content")
        if story.get("origin_story_id") and not (story.get("origin_finding_id") and story.get("original_loop_key")):
            errors.append(f"{path}: unblocking work must retain origin finding and loop")
    return errors


def content_ref(value) -> str:
    """A content identity, not a signature or proof of stakeholder/model authenticity."""
    return "sha256:" + hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                   separators=(",", ":")).encode("utf-8")).hexdigest()


def story_content_ref(story: dict) -> str:
    """Scope, criteria and technical choices; not runtime status or the agreement itself."""
    return content_ref({k: v for k, v in story.items()
                        if k not in ("status", "planning_agreement", "worktree", "branch")})


def _rules_vote(record: dict, repo: Repo, path: str) -> list[str]:
    errors = []
    expected = consolidate_votes(record, repo)
    errors.extend(f"{path}: {e}" for e in expected["errors"])
    for key in ("weighted_result", "unanimity_result"):
        if record[key] != expected[key]:
            errors.append(f"{path}.{key}: recorded '{record[key]}' != computed '{expected[key]}'")
    if record["committee"] == "readiness" and record["decision"] != expected["decision"]:
        errors.append(f"{path}.decision: VO-004 recorded '{record['decision']}' != computed '{expected['decision']}'")
    if record["committee"] == "dependency":
        if record["decision"] in ("READY", "TO REFINE"):
            errors.append(f"{path}.decision: readiness decision in a dependency record")
        if record["decision"] == "adopt-third-party" and expected["unanimity_result"] != "pass":
            errors.append(f"{path}.decision: VO-004 adopt-third-party requires unanimity")
    return errors


RULES = {
    "rejection_feedback": _rules_rejection_feedback,
    "handoff": _rules_handoff,
    "story": _rules_story,
    "vote": _rules_vote,
}


# ---------------------------------------------------------------- votes

def consolidate_votes(record: dict, repo: Repo | None = None) -> dict:
    """VO-001..VO-005: compute weighted_result, unanimity_result, and the readiness decision."""
    repo = repo or Repo()
    committee = record["committee"]
    weights = repo.schema("vote")["roles"][committee]
    errors: list[str] = []
    seen: dict[str, dict] = {}
    for vote in record["votes"]:
        role = vote["role"]
        if role not in weights:
            errors.append(f"VO-001 role {role} does not belong to the {committee} committee")
            continue
        if vote["voter"] not in VOTE_ROLE_ACTORS[role]:
            errors.append(f"VO-001 voter {vote['voter']} cannot vote as {role}")
        if role in seen:
            errors.append(f"VO-001 duplicated vote for role {role}")
        seen[role] = vote
        if "weight" in vote and vote["weight"] != weights[role]:
            errors.append(f"VO-003 weight of {role} must be {weights[role]}")
        if role == "UX" and record.get("visual_slice") and vote["vote"] == "n/a":
            errors.append("VO-002 UX cannot vote n/a for a visual slice")
    missing = sorted(set(weights) - set(seen))
    if missing and not record.get("user_risk_override"):
        errors.append(f"VO-001 missing votes for {missing}")
    eligible = [v for v in seen.values() if v["vote"] != "n/a"]
    approving = sum(weights[v["role"]] for v in eligible if v["vote"] == "approve")
    total = sum(weights[v["role"]] for v in eligible)
    unanimity = "pass" if eligible and all(v["vote"] == "approve" for v in eligible) and not missing else "fail"
    limit = repo.limits["MAX_VOTE_ITERATIONS"]
    if committee == "readiness" and record["iteration"] > limit:
        errors.append(f"VO-005 iteration {record['iteration']} exceeds MAX_VOTE_ITERATIONS={limit}")
    escalate = committee == "readiness" and unanimity == "fail" and record["iteration"] >= limit
    return {
        "weighted_result": f"{approving}/{total}",
        "unanimity_result": unanimity,
        "decision": ("READY" if unanimity == "pass" else "TO REFINE") if committee == "readiness" else None,
        "escalate_dissent": escalate,
        "errors": errors,
    }


# ---------------------------------------------------------------- gates and plans

def brief_gate(brief: dict) -> tuple[bool, list[str]]:
    """SB-001: W1 gate."""
    reasons = []
    if brief["brief_completeness_score"] < BRIEF_GATE_SCORE:
        reasons.append(f"brief_completeness_score {brief['brief_completeness_score']} < {BRIEF_GATE_SCORE}")
    if brief["critical_unknowns"]:
        reasons.append(f"critical unknowns: {brief['critical_unknowns']}")
    if brief["scope_freeze_status"] != "frozen":
        reasons.append("scope not frozen")
    return not reasons, reasons


def boundaries_overlap(first: list[str], second: list[str]) -> list[str]:
    """Overlapping boundary pairs: equal paths, or one path inside the other (directory prefix)."""
    def norm(path: str) -> str:
        return path.strip().lstrip("./").rstrip("/") + "/"
    overlaps = []
    for x in first:
        for y in second:
            nx, ny = norm(x), norm(y)
            if nx.startswith(ny) or ny.startswith(nx):
                overlaps.append(f"{x}~{y}")
    return sorted(overlaps)


def check_plan(stories: list[dict], repo: Repo | None = None,
               standards_effective: list[dict] | None = None, *,
               require_joint: bool = False, requirement_ids: set[str] | None = None) -> list[str]:
    """ST-001..ST-003 and ST-005 over a whole execution plan (WF-007, WF-009); ST-006 when
    `standards_effective` (tools/standards.py effective) is given."""
    repo = repo or Repo()
    errors = []
    if require_joint and not stories:
        return ["ST-007 an executable joint plan needs at least one story"]
    for story in stories:
        errors.extend(validate("story", story, repo, prefix=f"story {story.get('story_id')}"))
        if require_joint and story.get("planning_version") != 2:
            errors.append(f"ST-007 {story.get('story_id')} needs joint planning_version=2")
        if requirement_ids is not None and not set(story.get("requirement_refs", [])) <= requirement_ids:
            errors.append(f"ST-008 {story.get('story_id')} requirements are not in the PRD")
    if errors:
        return errors
    product_cases = {}
    for story in stories:
        if story.get("planning_version") != 2:
            continue
        for ac in story["acceptance_criteria"]:
            case = (tuple(sorted(ac["requirement_refs"])), ac["case"].strip(), ac["expected"].strip())
            previous = product_cases.setdefault(case, story["story_id"])
            if previous != story["story_id"]:
                errors.append(f"ST-008 {previous} and {story['story_id']} duplicate a complete product case; "
                              "reslice or reference a shared quality obligation")
    if standards_effective is not None:
        effective_ids = {entry["rule_id"] for entry in standards_effective}
        for story in stories:
            unknown = sorted(set(story["standards_refs"]) - effective_ids)
            if unknown:
                errors.append(f"ST-006 {story['story_id']} standards_refs {unknown} are not in standards_effective")
    by_id = {s["story_id"]: s for s in stories}
    if len(by_id) != len(stories):
        errors.append("ST-002 duplicated story ids")
    for story in stories:
        origin = story.get("origin_story_id")
        if origin is not None and story.get("planning_version") == 2:
            if origin == story["story_id"] or origin not in by_id:
                errors.append(f"ST-002 {story['story_id']} has an invalid unblocking origin")
            elif story["story_id"] not in by_id[origin]["depends_on"]:
                errors.append(f"ST-002 {origin} must depend on unblocking story {story['story_id']}")
        for dep in story["depends_on"]:
            if dep not in by_id:
                errors.append(f"ST-002 {story['story_id']} depends on unknown {dep}")
            elif story["parallel_group"] == "foundation" and by_id[dep]["parallel_group"] != "foundation":
                errors.append(f"ST-002 foundation story {story['story_id']} depends on non-foundation {dep}")
    state: dict[str, int] = {}

    def visit(sid: str) -> bool:
        if state.get(sid) == 1:
            return False
        if state.get(sid) == 2 or sid not in by_id:
            return True
        state[sid] = 1
        ok = all(visit(d) for d in by_id[sid]["depends_on"])
        state[sid] = 2
        return ok

    if not all(visit(sid) for sid in by_id):
        errors.append("ST-002 dependency cycle")
    groups: dict[str, list[dict]] = {}
    for story in stories:
        if story["parallel_group"] != "foundation":
            groups.setdefault(story["parallel_group"], []).append(story)
    for name, members in groups.items():
        for i, a in enumerate(members):
            for b in members[i + 1:]:
                shared = boundaries_overlap(a["boundaries"], b["boundaries"])
                if shared:
                    errors.append(f"ST-001 {a['story_id']} and {b['story_id']} share boundaries {sorted(shared)} in group {name}")
        if len(members) > 1:
            for s in members:
                if s.get("local_planner") != "mandatory":
                    errors.append(f"ST-003 {s['story_id']} runs in parallel group {name} without local_planner=mandatory")
            for i, a in enumerate(members):
                for b in members[i + 1:]:
                    shared = sorted(set(a.get("shared_resources", [])) & set(b.get("shared_resources", [])))
                    if shared:
                        errors.append(f"ST-005 {a['story_id']} and {b['story_id']} share non-git resources {shared} "
                                      f"in parallel group {name}; run them sequentially")
    return errors


# ---------------------------------------------------------------- escalation and loops

def escalation_path(actor: str, repo: Repo | None = None) -> list[str]:
    """Follow escalation_target from `actor` up to the stakeholder (core/limits.md, Escalation)."""
    repo = repo or Repo()
    path, seen, current = [], {actor}, actor
    while current != ESCALATION_TERMINAL:
        current = repo.escalation_targets[current]
        if current in seen:
            raise ValueError(f"escalation cycle at {current}")
        seen.add(current)
        path.append(current)
    return path


def responsible_actor(step: str, sender: str, repo: Repo) -> str:
    """Actor whose output keeps failing: an actor of the effective origin step (the sender when it is one),
    the workflow owner for a workflow-level origin, else the sender."""
    match = STEP_RE.match(step)
    wf = repo.workflows.get(f"W{match.group(1)}") if match else None
    if not wf:
        return sender
    if match.group(2) is None:
        return wf.get("owner", sender)
    entries = [s for s in wf.get("steps", []) if s.get("step_id") == step]
    # Integration entries (A4 worktrees and merges) coordinate the step; its output belongs to the other actors.
    main = [s for s in entries if s.get("write_scope") != "integration"] or entries
    actors = [a for s in main for a in (s.get("actor") or [])]
    if not actors:
        return sender
    return sender if sender in actors else actors[0]


def is_repeated_failure(new: dict, previous: list[dict]) -> bool:
    """HO-004 / RF-004: same category and overlapping failed_criteria as an earlier rejection."""
    criteria = set(new["failed_criteria"])
    return any(p["rejection_category"] == new["rejection_category"] and criteria & set(p["failed_criteria"])
               for p in previous)


@dataclass
class Loop:
    """Attempts over one boundary for one work unit."""

    key: str
    limit_name: str
    limit: int
    attempts: list[int] = field(default_factory=list)
    rejections: list[dict] = field(default_factory=list)

    def record(self, handoff: dict, repo: Repo) -> dict:
        problems = []
        expected = (self.attempts[-1] + 1) if self.attempts else 1
        if handoff["attempt"] != expected:
            problems.append(f"HO-003 attempt {handoff['attempt']} != expected {expected} in loop {self.key}")
        self.attempts.append(handoff["attempt"])
        if handoff["result"] == "accepted":
            return {"action": "proceed", "problems": problems}
        fb = handoff["rejection_feedback"]
        prior = {p["attempt"] for p in fb["prior_attempts"]}
        if prior != set(range(1, handoff["attempt"])):
            problems.append(f"HO-003 prior_attempts {sorted(prior)} do not cover attempts 1..{handoff['attempt'] - 1}")
        repeated = is_repeated_failure(fb, self.rejections)
        self.rejections.append(fb)
        decision = {"problems": problems, "repeated_failure": repeated, "rejection_count": len(self.rejections),
                    "effective_origin": effective_origin(fb)}
        if repeated:
            decision.update(action="escalate", reason="repeated_failure")
        elif len(self.rejections) > self.limit or (
                self.limit_name in ITERATION_LIMITS and len(self.rejections) >= self.limit):
            decision.update(action="escalate", reason="limit_reached")
        else:
            decision.update(action="retry")
        if decision["action"] == "escalate":
            actor = responsible_actor(decision["effective_origin"], handoff["sender"], repo)
            decision["escalation_from"] = actor
            decision["escalation_path"] = escalation_path(actor, repo)
        return decision


# ---------------------------------------------------------------- W8 Increment

INCREMENT_PATH_DECISIONS = ("pending", "increment", "standard_path")
# PRD-product-coach-increment-01, States: never created in DONE, no TO REFINE.
INCREMENT_TRANSITIONS = {
    ("DRAFT", "READY"), ("READY", "QA"), ("QA", "DONE"),
    ("READY", "DRAFT"), ("QA", "DRAFT"), ("QA", "READY"),
}


def increment_path_recommendation(estimated_stories: int, needs_parallel: bool = False,
                                  shared_contract_change: bool = False, overlap_with_active_prd: bool = False,
                                  stakeholder_path_decision: str = "pending", repo: Repo | None = None) -> dict:
    """FR-034: an overlap blocks W8; size, parallelism, or a shared-contract change make A1 recommend the
    standard path; A1 never forces it and the stakeholder decision is recorded."""
    repo = repo or Repo()
    if stakeholder_path_decision not in INCREMENT_PATH_DECISIONS:
        raise ValueError(f"stakeholder_path_decision '{stakeholder_path_decision}' not in {INCREMENT_PATH_DECISIONS}")
    if overlap_with_active_prd:
        return {"status": "blocked", "path": None, "reason": "overlap_with_active_work",
                "triggers": [], "recommendation": None}
    limit = repo.limits["MAX_SMALL_CHANGE_STORIES"]
    triggers = [name for name, hit in (("size_above_limit", estimated_stories > limit),
                                       ("parallel_execution", needs_parallel),
                                       ("shared_contract_change", shared_contract_change)) if hit]
    recommendation = "standard_path" if triggers else None
    status = "recommend_standard_path" if triggers else "stay"
    if stakeholder_path_decision == "standard_path":
        path, reason = "W2", "stakeholder_chose_standard_path"
    elif stakeholder_path_decision == "increment":
        path, reason = "W8", "stakeholder_override" if triggers else "eligible"
    elif triggers:
        path, reason = None, "awaiting_stakeholder_decision"
    else:
        path, reason = "W8", "eligible"
    return {"status": status, "path": path, "reason": reason, "triggers": triggers, "recommendation": recommendation}


def increment_transition_allowed(from_state: str | None, to_state: str) -> bool:
    """Increment PRD states; `from_state=None` is creation, which is only allowed in DRAFT."""
    if from_state is None:
        return to_state == "DRAFT"
    return (from_state, to_state) in INCREMENT_TRANSITIONS


# Freshness check steps: step -> (before implementation, conflict target, conflict transition, pass target).
# Standard path (PRD-product-coach-v4-audit-redirection-01): W4.6 before the W5 go-ahead, W7.2 at closure.
FRESHNESS_STEPS = {
    "W8.3": (True, "W8.1", ("READY", "DRAFT"), "W8.4"),
    "W8.6": (False, "W8.1", ("QA", "DRAFT"), "W8.6"),
    "W4.6": (True, "W2", ("READY", "TO REFINE"), "W4.6"),
    "W7.2": (False, "W2", ("QA", "TO REFINE"), "W7.2"),
}


def freshness_outcome(result: str, step: str) -> dict:
    """Route a freshness check result before implementation (W4.6, W8.3) or at closure (W7.2, W8.6).

    A passing check continues in the same step (the W4.6 go-ahead, the W7.2/W8.6 application of the PID
    changes) or, for W8.3, in W8.4. A conflict never applies PID changes; at closure the code is kept."""
    if result not in ("fresh", "rebased", "conflict"):
        raise ValueError(f"unknown freshness result: {result}")
    if step not in FRESHNESS_STEPS:
        raise ValueError(f"freshness checks run in {sorted(FRESHNESS_STEPS)}, not {step}")
    before_implementation, conflict_target, conflict_transition, pass_target = FRESHNESS_STEPS[step]
    outcome = {"result": result, "update_pid_ref": result == "rebased", "semantic_check": result == "rebased",
               "keep_code": not before_implementation}
    if result == "conflict":
        outcome.update(next_step=conflict_target, transition=conflict_transition, apply_pid_changes=False,
                       rejection_category="requirement_gap")
    else:
        outcome.update(next_step=pass_target, transition=None, apply_pid_changes=not before_implementation)
    return outcome


def scope_change(state: str, expansion_number: int, critical: bool = False, repo: Repo | None = None) -> dict:
    """Any scope change returns to W8.1 with a new stakeholder OK in W8.2; the third non-critical expansion
    goes to a new PRD or increment, chosen by the stakeholder (MAX_SCOPE_EXPANSIONS)."""
    repo = repo or Repo()
    if expansion_number > repo.limits["MAX_SCOPE_EXPANSIONS"] and not critical:
        return {"next_step": None, "new_work_item": True, "transition": None, "requires_new_stakeholder_ok": False}
    transition = (state, "DRAFT") if state in ("READY", "QA") else None
    return {"next_step": "W8.1", "new_work_item": False, "transition": transition, "requires_new_stakeholder_ok": True}


def increment_prd_id(area: str, seq: int) -> str:
    return f"PRD-{area}-increment-{seq:02d}"


# ---------------------------------------------------------------- standard PRD states

STANDARD_TRANSITIONS = {
    ("DRAFT", "TO REFINE"), ("DRAFT", "READY"), ("TO REFINE", "READY"), ("READY", "TO REFINE"),
    ("READY", "QA"), ("QA", "READY"), ("QA", "TO REFINE"), ("QA", "DONE"),
}


def prd_transition_allowed(from_state: str | None, to_state: str, kind: str = "standard") -> bool:
    """PRD transitions (core/document-model.md); `QA -> TO REFINE` is a freshness conflict at closure (W7.2)."""
    if kind == "increment":
        return increment_transition_allowed(from_state, to_state)
    if from_state is None:
        return to_state == "DRAFT"
    return (from_state, to_state) in STANDARD_TRANSITIONS


# ---------------------------------------------------------------- roles and executions

EXECUTION_MODES = ("subagent", "sequential_pack", "shared_context")
INDEPENDENCE_VALUES = ("achieved", "not_achieved", "not_required")


def independence_outcome(step_requires_independence: bool, execution_mode: str,
                         producer_context_id: str | None = None, reviewer_context_id: str | None = None, *,
                         producer_context_ids: list[str] | None = None) -> str:
    """RED-006/RED-007: `achieved` only for a required-independence step run as a subagent in a context that
    did not produce the work under review; `not_achieved` otherwise; `not_required` for any other step."""
    if execution_mode not in EXECUTION_MODES:
        raise ValueError(f"execution_mode '{execution_mode}' not in {EXECUTION_MODES}")
    if not step_requires_independence:
        return "not_required"
    if producer_context_ids is not None and not isinstance(producer_context_ids, list):
        raise ValueError("producer_context_ids must be a list")
    producers = list(producer_context_ids or [])
    if producer_context_id:
        producers.append(producer_context_id)
    separated = (execution_mode == "subagent" and isinstance(reviewer_context_id, str)
                 and bool(reviewer_context_id.strip()) and bool(producers)
                 and all(isinstance(p, str) and p.strip() and p != reviewer_context_id for p in producers))
    return "achieved" if separated else "not_achieved"


def step_requires_independence(workflow_id: str, step_id: str, actor: str, repo: Repo | None = None) -> bool:
    """True when the workflow step entry of `actor` declares `independence: required`."""
    repo = repo or Repo()
    steps = (repo.workflows.get(workflow_id) or {}).get("steps") or []
    return any(s.get("step_id") == step_id and actor in (s.get("actor") or []) and s.get("independence") == "required"
               for s in steps)


def evaluate_executions(scenario: dict, repo: Repo | None = None) -> dict:
    """Compute `independence` per recorded step execution and the stakeholder warnings: at most one per
    session, naming every step whose required independence was not achieved (AC-RED-005, AC-RED-006)."""
    repo = repo or Repo()
    records, warnings, warned = [], [], {}
    for ex in scenario["executions"]:
        required = step_requires_independence(ex["workflow"], ex["step_id"], ex["actor"], repo)
        independence = independence_outcome(required, ex["execution_mode"], ex.get("producer_context_id"),
                                             ex.get("agent_context_id"),
                                             producer_context_ids=ex.get("producer_context_ids"))
        records.append({**ex, "independence_required": required, "independence": independence})
        if independence == "not_achieved":
            session = ex["session_id"]
            if session not in warned:
                warned[session] = {"session_id": session, "steps": []}
                warnings.append(warned[session])
            warned[session]["steps"].append(f"{ex['step_id']}:{ex['actor']}")
    return {"executions": records, "stakeholder_warnings": warnings}


# ---------------------------------------------------------------- git policy: parallel stories

def worktree_plan(work_id: str, stories: list[dict]) -> dict:
    """RED-009: one worktree and temporary branch per story of a parallel group with more than one story;
    every other story (foundation, sequential) works in the main working tree."""
    groups: dict[str, list[str]] = {}
    for story in stories:
        if story["parallel_group"] != "foundation":
            groups.setdefault(story["parallel_group"], []).append(story["story_id"])
    plan = {}
    for story in stories:
        sid = story["story_id"]
        parallel = len(groups.get(story["parallel_group"], [])) > 1
        plan[sid] = {
            "location": f".productcoach/worktrees/{work_id}/{sid}/" if parallel else "main",
            "branch": f"pc/{work_id}/{sid}" if parallel else None,
        }
    return plan


def base_branch(work_id: str) -> str:
    """Temporary local base branch of the parallel stories of a work item."""
    return f"pc/{work_id}/base"


def base_commands(work_id: str, clean_main_tree: bool) -> list[str]:
    """W5.1 (A4): create `pc/<work-id>/base`. `HEAD` when the main working tree is clean; otherwise a snapshot
    commit of the working tree (tracked and untracked non-ignored files) built in a temporary index, so the
    stakeholder's index, `HEAD`, and branch are never touched (`git stash create` keeps tracked files only)."""
    base = base_branch(work_id)
    if clean_main_tree:
        return [f"git branch {base} HEAD"]
    return ['idx="$(git rev-parse --absolute-git-dir)/pc-base-index"',
            'cp "$(git rev-parse --git-path index)" "$idx"',
            'GIT_INDEX_FILE="$idx" git add -A',
            'tree=$(GIT_INDEX_FILE="$idx" git write-tree); rm -f "$idx"',
            f"git branch {base} \"$(git commit-tree \"$tree\" -p HEAD -m 'pc: temporary base {work_id}')\""]


def integration_sequence(work_id: str, stories: list[dict], clean_main_tree: bool = True) -> list[dict]:
    """Ordered actions of W5 for one plan (W5.1 -> W5.2 per story -> W5.3 integration -> integrated review).
    Every `commit` action targets the temporary branch of its own parallel story (operational, local); no action
    commits to the main working tree or the stakeholder's branches. Stories are integrated as unstaged changes
    with an atomic `git apply` (no index, no merge); worktrees, story branches, and the base branch are removed
    after integration, and the integrated review runs last, on the main working tree. Commands as verified in
    `workflows/W5-implementation.md` (Git policy)."""
    plan = worktree_plan(work_id, stories)
    parallel = [s["story_id"] for s in stories if plan[s["story_id"]]["branch"]]
    base = base_branch(work_id)
    actions: list[dict] = []
    if parallel:
        actions.append({"step": "W5.1", "actor": "A4", "action": "create_base", "branch": base,
                        "commands": base_commands(work_id, clean_main_tree), "commit": None})
    for sid in parallel:
        actions.append({"step": "W5.1", "actor": "A4", "action": "create_worktree", "story": sid, "base": base,
                        "path": plan[sid]["location"], "branch": plan[sid]["branch"], "commit": None,
                        "command": f"git worktree add -b {plan[sid]['branch']} {plan[sid]['location']} {base}"})
    for story in stories:
        sid = story["story_id"]
        branch = plan[sid]["branch"]
        actions.append({"step": "W5.1", "actor": story["owner_role"], "action": "implement", "story": sid,
                        "path": plan[sid]["location"],
                        "commit": {"branch": branch, "command": "git add -A && git commit"} if branch else None})
        actions.append({"step": "W5.2", "actor": "A8", "action": "story_review", "story": sid,
                        "independence": "required"})
    for sid in parallel:
        actions.append({"step": "W5.3", "actor": "A4", "action": "integrate", "story": sid,
                        "command": f"git diff --binary {base} {plan[sid]['branch']} | git apply",
                        "target": "main", "staged": False, "commit": None})
    for sid in parallel:
        actions.append({"step": "W5.3", "actor": "A4", "action": "remove_worktree_and_branch", "story": sid,
                        "path": plan[sid]["location"], "branch": plan[sid]["branch"],
                        "commands": [f"git worktree remove {plan[sid]['location']}",
                                     f"git branch -D {plan[sid]['branch']}"]})
    if parallel:
        actions.append({"step": "W5.3", "actor": "A4", "action": "remove_base", "branch": base,
                        "commands": [f"git branch -D {base}"]})
    actions.append({"step": "W5.3", "actor": "A8", "action": "integrated_review", "target": "main",
                    "independence": "required"})
    return actions


# ---------------------------------------------------------------- session recovery and cleanup

def parse_progress(text: str) -> dict:
    """Frontmatter of a `.productcoach/tmp/<work-id>/progress.md` file."""
    data = load_frontmatter(text)
    if not isinstance(data, dict):
        raise ValueError("progress file has no YAML frontmatter")
    return data


def workflow_step_order(workflow_id: str, repo: Repo | None = None) -> list[str]:
    repo = repo or Repo()
    order: list[str] = []
    for step in (repo.workflows.get(workflow_id) or {}).get("steps") or []:
        if step["step_id"] not in order:
            order.append(step["step_id"])
    return order


def resume_point(progress: dict, repo: Repo | None = None) -> dict:
    """PG-002 (AC-RED-009): resume at `current_step`, skipping every step up to `last_completed_step`."""
    repo = repo or Repo()
    errors = validate("progress", progress, repo)
    if errors:
        return {"errors": errors}
    workflow, current, last = progress["workflow"], progress["current_step"], progress["last_completed_step"]
    order = workflow_step_order(workflow, repo)
    if current not in order:
        errors.append(f"PG-002 current_step {current} is not a step of {workflow}")
    if last != "none" and last not in order:
        errors.append(f"PG-002 last_completed_step {last} is not a step of {workflow}")
    if errors:
        return {"errors": errors}
    done = order[: order.index(last) + 1] if last != "none" else []
    if current in done and current != last:
        errors.append(f"PG-002 current_step {current} comes before last_completed_step {last}")
    if current == last:
        nxt = order.index(current) + 1
        if nxt >= len(order):
            errors.append(f"PG-002 {current} is the last step of {workflow}; record the next workflow")
            return {"errors": errors}
        current = order[nxt]
    if errors:
        return {"errors": errors}
    names = {s["step_id"]: s.get("name") for s in repo.workflows[workflow]["steps"]}
    return {"errors": [], "workflow": workflow, "step": current, "step_name": names.get(current),
            "skip": done, "open_handoffs": progress["open_handoffs"],
            "pending_events": progress["active_artifacts"]["pending_events"],
            "pending_stakeholder_decisions": progress["pending_stakeholder_decisions"]}


LASTING_CONSTRAINT_STATUSES = ("none", "approved_in_standards", "rejected_kept_in_record", "pending_approval")


def cleanup_allowed(record: dict) -> tuple[bool, list[str]]:
    """RED-011 (AC-RED-010): the durable decision check that must pass before cleanup at closure.

    `record` keys: implementation_record_ref, technical_decisions_recorded (bool), lasting_constraints
    (one of LASTING_CONSTRAINT_STATUSES), test_refs (list), validation_report_ref."""
    missing = []
    if not str(record.get("implementation_record_ref") or "").strip():
        missing.append("implementation_record_ref: the PRD has no Implementation record")
    if record.get("technical_decisions_recorded") is not True:
        missing.append("technical_decisions_recorded: technical decisions and rationale are not in the record")
    status = record.get("lasting_constraints", "none")
    if status not in LASTING_CONSTRAINT_STATUSES:
        missing.append(f"lasting_constraints: '{status}' not in {LASTING_CONSTRAINT_STATUSES}")
    elif status == "pending_approval":
        missing.append("lasting_constraints: proposed standards wait for the stakeholder decision")
    if not record.get("test_refs"):
        missing.append("test_refs: no tests referenced for the verified behavior")
    if not str(record.get("validation_report_ref") or "").strip():
        missing.append("validation_report_ref: no validation report reference")
    pending = record.get("pending_findings", [])
    if not isinstance(pending, list):
        missing.append("pending_findings: expected a list")
    else:
        for item in pending:
            ref = item.get("durable_ref", "") if isinstance(item, dict) else ""
            if not isinstance(ref, str) or not ref.strip() or any(
                    part in ref.replace("\\", "/") for part in (".productcoach/tmp/", ".productcoach/exchanges/")):
                missing.append("pending_findings: unresolved work needs a durable reference before cleanup")
    return not missing, missing


# ---------------------------------------------------------------- interaction modes

QUESTION_KINDS = {"closed": "short", "short": "short", "open": "long", "long": "long"}
MAX_NATIVE_UI_QUESTIONS = 3
BLOCKED_ACTION_OPTIONS = ("adjust_harness_configuration", "perform_step_manually")
HARNESS_DECISIONS = ("allow", "prompt", "block")


def valid_modes(repo: Repo | None = None) -> list[str]:
    """Every mode value accepted by core/modes.md: ask, plan, and agent(<write_scope>)."""
    repo = repo or Repo()
    modes, scopes = repo.modes.get("modes") or [], repo.modes.get("write_scopes") or []
    agent = [f"agent({s})" for s in scopes if s != "none"] if "agent" in modes else []
    return [m for m in modes if m != "agent"] + agent


def effective_mode(required_mode: str, write_scope: str = "none") -> str:
    """Workflow step mode as written for agents and telemetry: `agent(<write_scope>)` for agent steps."""
    return f"agent({write_scope})" if required_mode == "agent" else required_mode


def mode_transition(current_mode: str, required_mode: str, repo: Repo | None = None) -> str:
    """MODE-003: `switched` when the step's required mode (with its write_scope) differs from the current one,
    otherwise `none`. The switch is autonomous; it never produces a stakeholder prompt."""
    allowed = valid_modes(repo)
    for value in (current_mode, required_mode):
        if value not in allowed:
            raise ValueError(f"mode '{value}' not in {allowed} (core/modes.md)")
    return "none" if current_mode == required_mode else "switched"


def on_permission_blocked(actor: str, repo: Repo | None = None) -> dict:
    """MODE-005: a harness-blocked action stops, is recorded, is never retried through another tool or path,
    and escalates through the normal chain to A1, who informs the stakeholder and offers options."""
    repo = repo or Repo()
    path = escalation_path(actor, repo)
    if actor != "A1" and "A1" not in path:
        raise ValueError(f"escalation path of {actor} does not reach A1: {path}")
    return {"action": "stop", "permission_outcome": "blocked_by_harness", "telemetry_event": "permission_blocked",
            "retry_via_other_tool": False, "escalation_path": path, "informs_stakeholder": "A1",
            "stakeholder_options": list(BLOCKED_ACTION_OPTIONS)}


def select_channel(question_kind: str, harness_native_ui: bool, model_supports_ui: bool,
                   ask_mode_available: bool = True) -> str:
    """MODE-006: `native_ui` for closed or short questions when harness and model support it, `ask` for open or
    long conversations, `text` as the fallback."""
    if question_kind not in QUESTION_KINDS:
        raise ValueError(f"question_kind '{question_kind}' not in {sorted(QUESTION_KINDS)}")
    if QUESTION_KINDS[question_kind] == "short":
        return "native_ui" if harness_native_ui and model_supports_ui else "text"
    return "ask" if ask_mode_available else "text"


def native_ui_turns(questions: list[dict]) -> list[list[dict]]:
    """Group native UI questions into turns of at most MAX_NATIVE_UI_QUESTIONS, each with its recommended
    option first. A question is {"id", "options": [...], "recommended": <option>}."""
    ordered = []
    for q in questions:
        options = list(q["options"])
        if q.get("recommended") not in options:
            raise ValueError(f"question {q.get('id')}: recommended option missing from options")
        options.remove(q["recommended"])
        ordered.append({**q, "options": [q["recommended"], *options]})
    return [ordered[i:i + MAX_NATIVE_UI_QUESTIONS] for i in range(0, len(ordered), MAX_NATIVE_UI_QUESTIONS)]


def plan_approval_channel(plan_approval_ui: bool, harness_native_ui: bool, model_supports_ui: bool) -> dict:
    """MODE-007: the W4 plan summary uses the native plan-approval UI when available; otherwise an explicit
    yes/no question over the selected channel."""
    if plan_approval_ui:
        return {"interaction_channel": "native_ui", "form": "plan_approval_ui"}
    return {"interaction_channel": select_channel("closed", harness_native_ui, model_supports_ui),
            "form": "yes_no_question"}


def pending_events_outstanding(handoffs: list[dict]) -> list[str]:
    """HO-006 / MODE-008: handoff_ids (in order) whose pending_events no later handoff persisted or carried.
    A non-empty result in an interrupted run is the detectable loss; a work item never closes with one."""
    open_ids: dict[str, None] = {}
    for ho in handoffs:
        for hid in [*ho.get("pending_events_persisted", []), *ho.get("pending_events_carried", [])]:
            open_ids.pop(hid, None)
        if ho.get("pending_events"):
            open_ids[ho["handoff_id"]] = None
    return list(open_ids)


def _harness_decision(harness: dict, mode: str) -> str:
    if harness.get("permissions", "allow_all") == "allow_all":
        return "allow"
    decision = (harness.get("rules") or {}).get(mode, harness.get("default", "allow"))
    if decision not in HARNESS_DECISIONS:
        raise ValueError(f"harness decision '{decision}' not in {HARNESS_DECISIONS}")
    return decision


def _step_mode(workflow: str, step_id: str, actor: str, repo: Repo, required_mode: str | None = None,
               write_scope: str | None = None) -> str:
    """Effective mode of `actor` in a step; an actor with several entries needs `required_mode`/`write_scope`."""
    entries = [step for step in (repo.workflows.get(workflow) or {}).get("steps") or []
               if step["step_id"] == step_id and actor in (step.get("actor") or [])]
    if required_mode is not None:
        entries = [s for s in entries if s["required_mode"] == required_mode]
    if write_scope is not None:
        entries = [s for s in entries if s["write_scope"] == write_scope]
    modes = sorted({effective_mode(s["required_mode"], s["write_scope"]) for s in entries})
    if not modes:
        raise ValueError(f"{actor} has no matching entry in {step_id} of {workflow}")
    if len(modes) > 1:
        raise ValueError(f"{actor} has several entries in {step_id} of {workflow} ({', '.join(modes)}); "
                         "the scenario step must set required_mode or write_scope")
    return modes[0]


def mode_walkthrough(scenario: dict, repo: Repo | None = None) -> dict:
    """Replay workflow steps under a harness configuration (AC-MODE-001, AC-MODE-002).

    `scenario`: {"harness": {"permissions": "allow_all" | "restricted", "rules": {<mode>: allow|prompt|block},
    "default": ..., "programmatic_switch": bool, "detected_mode": <mode or null>, "denied": [<step_id>, ...]},
    "steps": [{"workflow", "step_id", "actor", "required_mode"?, "write_scope"?, "stakeholder_decision"?: "go_ahead"}]}.
    `required_mode`/`write_scope` select the entry when the actor has several entries in the step.
    Every agent starts in its default_mode and switches autonomously. Product Coach prompts the stakeholder only
    for product gates; prompts and blocks of a restricted harness come from the harness."""
    repo = repo or Repo()
    harness = scenario.get("harness", {})
    can_switch = harness.get("programmatic_switch", True)
    current = {aid: fm["default_mode"] for aid, fm in repo.agents.items()}
    records, prompts, events, problems = [], [], [], []
    escalation, go_ahead, outcome = None, False, "completed"
    for step in scenario["steps"]:
        actor, required = step["actor"], _step_mode(step["workflow"], step["step_id"], step["actor"], repo,
                                                step.get("required_mode"), step.get("write_scope"))
        if required not in (repo.agents[actor].get("allowed_modes") or []):
            problems.append(f"{step['step_id']}: {actor} cannot run {required}")
        if can_switch:
            switch, mode = mode_transition(current[actor], required, repo), required
        else:
            switch, mode = "none", harness.get("detected_mode")
        if switch == "switched":
            events.append({"event": "mode_switch", "step_id": step["step_id"], "actor": actor,
                           "from": current[actor], "to": required})
        if required == "agent(code)" and not go_ahead:
            problems.append(f"{step['step_id']}: implementation without the stakeholder go-ahead (product gate)")
        decision = _harness_decision(harness, required)
        if decision == "prompt":
            prompts.append({"source": "harness", "step_id": step["step_id"], "actor": actor, "mode": required})
            if step["step_id"] in (harness.get("denied") or []):
                decision = "block"
        record = {"step_id": step["step_id"], "actor": actor, "mode": mode, "required_mode": required,
                  "mode_switch": switch, "permission_outcome": "blocked_by_harness" if decision == "block" else "allowed"}
        if step.get("stakeholder_decision"):
            if actor != "A1":
                problems.append(f"{step['step_id']}: only A1 uses a stakeholder channel, not {actor}")
            channel = plan_approval_channel(harness.get("plan_approval_ui", False), harness.get("native_ui", False),
                                            harness.get("model_supports_ui", False))
            record["interaction_channel"] = channel["interaction_channel"]
            prompts.append({"source": "product_coach", "kind": "product_gate", "step_id": step["step_id"],
                            "decision": step["stakeholder_decision"], **channel})
            go_ahead = go_ahead or step["stakeholder_decision"] == "go_ahead"
        records.append(record)
        if decision == "block":
            escalation = on_permission_blocked(actor, repo)
            events.append({"event": "permission_blocked", "step_id": step["step_id"], "actor": actor, "mode": required})
            outcome = "escalated"
            break
        current[actor] = required if can_switch else current[actor]
    return {"scenario_id": scenario.get("scenario_id"), "outcome": outcome, "records": records, "events": events,
            "stakeholder_prompts": prompts, "escalation": escalation, "problems": problems}


# ---------------------------------------------------------------- walkthroughs

def walkthrough(scenario: dict, repo: Repo | None = None) -> dict:
    """Replay the handoffs of a scenario and check boundaries, feedback, loops, and escalation."""
    repo = repo or Repo()
    workflows = repo.workflows
    loops: dict[str, Loop] = {}
    log, problems = [], []
    current = scenario["workflow"]
    outcome = "in_progress"
    for index, event in enumerate(scenario["events"]):
        ho = event["handoff"]
        entry = {"index": index, "handoff_id": ho.get("handoff_id")}
        errors = validate("handoff", ho, repo)
        rejection_invalid = ho.get("result") == "rejected" and any(
            "rejection_feedback" in e for e in errors)
        if rejection_invalid:
            entry.update(action="invalid_rejection", category="handoff_incomplete",
                         charged_to=ho.get("to_step") or ho.get("to_workflow"), errors=errors)
            log.append(entry)
            if index not in scenario.get("expect", {}).get("invalid_rejections", []):
                problems.append(f"event {index}: rejection without valid rejection_feedback: {errors}")
            continue
        if errors:
            problems.append(f"event {index}: {errors}")
            log.append({**entry, "action": "invalid", "errors": errors})
            continue
        src, dst = workflows[ho["from_workflow"]], workflows[ho["to_workflow"]]
        if ho["from_workflow"] != current:
            problems.append(f"event {index}: handoff from {ho['from_workflow']} while the work is in {current}")
        key = event.get("loop") or (f"{ho.get('from_step', ho['from_workflow'])}:{ho['sender']}->"
                                     f"{ho.get('to_step', ho['to_workflow'])}:{ho['receiver']}")
        limit_name = event.get("limit") or "MAX_ACK_REJECTIONS"
        if limit_name not in (dst.get("limits") or []):
            problems.append(f"event {index}: {limit_name} is not a limit of {ho['to_workflow']}")
        loop = loops.setdefault(key, Loop(key, limit_name, repo.limits[limit_name]))
        decision = loop.record(ho, repo)
        problems.extend(f"event {index}: {p}" for p in decision.pop("problems"))
        entry.update(decision)
        if ho["result"] == "accepted":
            internal = ho["from_workflow"] == ho["to_workflow"]
            if not internal and ho["to_workflow"] not in (src.get("accept_targets") or []):
                problems.append(f"event {index}: {ho['to_workflow']} is not an accept target of {ho['from_workflow']}")
            current = ho["to_workflow"]
        else:
            target = event.get("next_workflow")
            if target not in (dst.get("reject_targets") or []):
                problems.append(f"event {index}: next_workflow {target} not in reject_targets of {ho['to_workflow']}")
            if decision["action"] == "escalate":
                outcome = "escalated"
                log.append(entry)
                break
            current = target
        log.append(entry)
    if outcome != "escalated" and scenario.get("terminal") and current in scenario["terminal"]:
        outcome = "completed"
    outstanding = pending_events_outstanding([e["handoff"] for e in scenario["events"]])
    if outcome == "completed" and outstanding:
        problems.append(f"HO-006 completed with outstanding pending_events from {outstanding}")
    result = {"scenario_id": scenario["scenario_id"], "outcome": outcome, "final_workflow": current,
              "events": log, "pending_events_outstanding": outstanding, "problems": problems}
    expect = scenario.get("expect", {})
    for key in ("outcome", "final_workflow", "pending_events_outstanding"):
        if key in expect and expect[key] != result[key]:
            problems.append(f"expected {key}={expect[key]}, got {result[key]}")
    if "escalation" in expect and outcome == "escalated":
        last = log[-1]
        for key, value in expect["escalation"].items():
            if last.get(key) != value:
                problems.append(f"expected escalation {key}={value}, got {last.get(key)}")
    return result


# ---------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("validate", help="validate a JSON instance against a schema")
    v.add_argument("schema", choices=DATA_SCHEMAS)
    v.add_argument("instance", type=Path)
    w = sub.add_parser("walkthrough", help="replay scenario files")
    w.add_argument("scenarios", type=Path, nargs="+")
    r = sub.add_parser("resume", help="resume point of a progress file")
    r.add_argument("progress", type=Path)
    args = parser.parse_args(argv)
    repo = Repo(args.root)
    if args.command == "resume":
        result = resume_point(parse_progress(args.progress.read_text()), repo)
        print(json.dumps(result, indent=2))
        return 0 if not result["errors"] else 1
    if args.command == "validate":
        errors = validate(args.schema, json.loads(args.instance.read_text()), repo)
        for err in errors:
            print(f"  - {err}")
        print("OK" if not errors else f"FAIL: {len(errors)} problem(s)")
        return 0 if not errors else 1
    failed = 0
    for path in args.scenarios:
        result = walkthrough(json.loads(path.read_text()), repo)
        status = "OK" if not result["problems"] else "FAIL"
        print(f"{status} {result['scenario_id']}: outcome={result['outcome']} final={result['final_workflow']}")
        for problem in result["problems"]:
            print(f"  - {problem}")
        failed += bool(result["problems"])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
