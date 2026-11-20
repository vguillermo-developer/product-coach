#!/usr/bin/env python3
"""Deterministic workflow rules for Product Coach v4.

Implements the mechanically checkable parts of
PRD-product-coach-v4-workflows-handoffs-01 and PRD-product-coach-increment-01:
- validation of `handoff.v1`, `rejection_feedback.v1`, `story.v1`,
  `stakeholder_brief.v1`, and `vote.v1` instances, driven by the field specs in
  `core/schemas/*.yaml` plus the rule ids listed there;
- loops: retry vs escalation, `repeated_failure`, limits from `core/limits.md`;
- escalation path from each agent's `escalation_target`;
- origin attribution (self-check first, evidence required);
- the W1 brief gate, story plan checks, vote consolidation, and the W8 Increment
  rules (path recommendation, increment PRD states, freshness outcomes, scope
  changes; the freshness check itself is `tools/pid_freshness.py`);
- scripted walkthroughs over workflow boundaries (`walkthrough`).

Python standard library only.

Usage:
  python3 tools/workflow_rules.py validate <schema> <instance.json>
  python3 tools/workflow_rules.py walkthrough <scenario.json> [...]
Exit code 0 when valid, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yaml_subset import load_frontmatter, loads  # noqa: E402

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
DATA_SCHEMAS = ["handoff", "rejection_feedback", "story", "stakeholder_brief", "vote"]
ESCALATION_TERMINAL = "stakeholder"
BRIEF_GATE_SCORE = 0.85
STEP_RE = re.compile(r"^W([1-8])(?:\.(\d+))?$")
COND_RE = re.compile(r"^(\w+)\s+(==|!=|>=|<=|>|<|is_non_empty)\s*(.*)$")
VOTE_ROLE_ACTORS = {"PO": {"A2"}, "UX": {"A3"}, "TL": {"A4"}, "proposer_engineer": {"A5", "A7"}, "qa_security": {"A6"}}
# Limits that count iterations (attempts) instead of retries: the rejection of iteration N escalates
# (core/limits.md, Counting and "Readiness committee specifics").
ITERATION_LIMITS = {"MAX_VOTE_ITERATIONS"}


class Repo:
    """Read-only view of the canonical source needed by the rules."""

    def __init__(self, root: Path = DEFAULT_ROOT) -> None:
        self.root = Path(root)
        self._schemas: dict[str, dict] = {}
        self._limits: dict[str, int] | None = None
        self._agents: dict[str, dict] | None = None
        self._workflows: dict[str, dict] | None = None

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
    return errors


def _rules_story(story: dict, repo: Repo, path: str) -> list[str]:
    errors = []
    if story["story_id"] in story["depends_on"]:
        errors.append(f"{path}.depends_on: story depends on itself")
    ids = [ac["id"] for ac in story["acceptance_criteria"]]
    if len(ids) != len(set(ids)):
        errors.append(f"{path}.acceptance_criteria: duplicated ids")
    return errors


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


def check_plan(stories: list[dict], repo: Repo | None = None) -> list[str]:
    """ST-001..ST-003 over a whole execution plan (WF-007, WF-009)."""
    repo = repo or Repo()
    errors = []
    for story in stories:
        errors.extend(validate("story", story, repo, prefix=f"story {story.get('story_id')}"))
    if errors:
        return errors
    by_id = {s["story_id"]: s for s in stories}
    if len(by_id) != len(stories):
        errors.append("ST-002 duplicated story ids")
    for story in stories:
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
    actors = [a for s in wf.get("steps", []) if s.get("step_id") == step for a in (s.get("actor") or [])]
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


def freshness_outcome(result: str, step: str) -> dict:
    """Route a freshness check result at W8.3 (before implementation) or W8.6 (closure)."""
    if result not in ("fresh", "rebased", "conflict"):
        raise ValueError(f"unknown freshness result: {result}")
    if step not in ("W8.3", "W8.6"):
        raise ValueError(f"freshness checks run in W8.3 or W8.6, not {step}")
    before_implementation = step == "W8.3"
    outcome = {"result": result, "update_pid_ref": result == "rebased", "semantic_check": result == "rebased",
               "keep_code": not before_implementation}
    if result == "conflict":
        outcome.update(next_step="W8.1", transition=("READY", "DRAFT") if before_implementation else ("QA", "DRAFT"),
                       apply_pid_changes=False)
    else:
        outcome.update(next_step="W8.4" if before_implementation else "W8.6", transition=None,
                       apply_pid_changes=not before_implementation)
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
    result = {"scenario_id": scenario["scenario_id"], "outcome": outcome, "final_workflow": current,
              "events": log, "problems": problems}
    expect = scenario.get("expect", {})
    for key in ("outcome", "final_workflow"):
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
    args = parser.parse_args(argv)
    repo = Repo(args.root)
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
