#!/usr/bin/env python3
"""Small delivery helpers: joint plans, scope decisions and persistent review memory.

No model calls, command execution, PRD mutation or automatic acceptance.
CLI: delivery.py plan|scope|fingerprint|memory|update|summary|handoff|progress --input FILE
Use --help for arguments. Requests/results are JSON; --input - reads stdin.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workflow_rules as wr
from telemetry import locked_append, now_utc

WORK_RE = re.compile(r"PRD-[A-Za-z0-9][A-Za-z0-9._-]*\Z")
MAX_RECORD_BYTES = 4 * 1024 * 1024


class DeliveryError(ValueError):
    """Invalid, stale or conflicting recorded data; no partial state update."""


def require(condition, message):
    if not condition:
        raise DeliveryError(message)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _strings(value, *, nonempty=False):
    return isinstance(value, list) and (bool(value) or not nonempty) and all(_text(v) for v in value)


def _unique_pairs(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate JSON key: {key}")
        obj[key] = value
    return obj


def read_json(path):
    """Bounded local records. Duplicate keys and invalid numbers never hide decisions."""
    try:
        if str(path) == "-":
            raw = sys.stdin.buffer.read(MAX_RECORD_BYTES + 1)
        else:
            path = Path(path)
            require(not path.is_symlink() and path.is_file(), f"not a regular record: {path}")
            with path.open("rb") as handle:
                raw = handle.read(MAX_RECORD_BYTES + 1)
        require(len(raw) <= MAX_RECORD_BYTES, "record exceeds local input bound")
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs,
                          parse_constant=lambda x: (_ for _ in ()).throw(DeliveryError(f"invalid number: {x}")))
    except (OSError, UnicodeError, ValueError) as exc:
        raise DeliveryError(str(exc)) from exc


def scope_content_ref(change):
    """Bind the proposal and assessments, not the later decision/receipt itself."""
    return wr.content_ref({k: v for k, v in change.items() if k not in
                           ("stakeholder_decision", "authorization_ref", "approved_content_ref")})


def scope_outcome(change, repo=None):
    repo = repo or wr.Repo()
    errors = wr.validate("scope_change", change, repo)
    require(not errors, "; ".join(errors))
    state, classification = change["prd_state"], change["classification"]
    require(change["kind"] != "increment" or state != "TO REFINE", "increments do not use TO REFINE")
    result = {"action": "blocked", "next_step": None, "transition": None,
              "story_blocked": True, "apply_pid_changes": False, "errors": []}
    if state == "DONE":
        return {**result, "action": "new_work_item", "reason": "closed PRDs are immutable"}
    decision = change.get("stakeholder_decision", "pending")
    if decision in ("authorize", "defer"):
        require(change.get("approved_content_ref") == scope_content_ref(change),
                "decision does not bind the exact proposal content")
        require(all(_text(change.get(k)) for k in ("po_ref", "tl_ref", "authorization_ref")),
                "scope/risk decisions require PO, TL and stakeholder references")
    if decision == "defer":
        safe = change.get("bounded_checks", {}).get("invariants_preserved") is True
        exception = _text(change.get("risk_override_ref"))
        if change["blocking"] or change.get("critical") or not safe or (not change["obligations_met"] and not exception):
            return {**result, "reason": "blocking, unmet or invariant-breaking work cannot be hidden as debt"}
        require(change.get("delta"), "deferred work needs an explicit proposal")
        return {**result, "action": "defer", "story_blocked": False,
                "accepted_exception": not change["obligations_met"], "reason": "record, do not auto-create increments"}
    if decision == "reject":
        return {**result, "reason": "stakeholder rejected the proposal"}
    if classification == "in_scope":
        if state not in ("READY", "QA"):
            return {**result, "reason": "implementation is not ready"}
        transition = (state, "READY") if state == "QA" else None
        return {**result, "action": "fix", "next_step": "W8.4" if change["kind"] == "increment" else "W5",
                "transition": transition,
                "story_blocked": False}
    if classification == "replan":
        if state not in ("READY", "QA"):
            return {**result, "action": "refine", "next_step": "W2", "reason": "PRD is not ready for implementation"}
        return {**result, "action": "replan", "next_step": "W8.4" if change["kind"] == "increment" else "W4",
                "transition": ("QA", "READY") if state == "QA" else None,
                "reason": "assign boundaries before editing"}
    if change["kind"] == "increment":
        outcome = wr.scope_change(state, change.get("scope_expansion_number", 1),
                                  change.get("critical", False), repo)
        return {**result, **outcome, "action": "redefine" if not outcome["new_work_item"] else "new_work_item"}
    checks = change.get("bounded_checks", {})
    bounded = len(checks) == 5 and all(v is True for v in checks.values())
    if not bounded:
        return {**result, "action": "refine", "next_step": "W2",
                "transition": (state, "TO REFINE") if state in ("READY", "QA") else None,
                "reason": "unbounded or unresolved amendment"}
    if change.get("scope_expansion_number", 1) > repo.limits["MAX_SCOPE_EXPANSIONS"] and not change.get("critical"):
        return {**result, "action": "new_work_item", "reason": "scope expansion limit"}
    if not change["blocking"]:
        return {**result, "reason": "stakeholder must choose a disposition for nonblocking new scope"}
    if state not in ("READY", "QA") or decision != "authorize":
        return {**result, "reason": "exact stakeholder authorization of an active PRD is required"}
    child = change.get("unblocking_story_id")
    require(_text(child) and child != change["story_id"] and _text(change.get("original_loop_key"))
            and _text(change.get("origin_finding_id")),
            "assign a distinct unblocking story and preserve the origin finding and loop")
    require({child, change["story_id"]} <= set(change["delta"]["affected_stories"]),
            "impact must include the original and unblocking stories")
    return {**result, "action": "amend", "next_step": "W4.4",
            "transition": ("QA", "READY") if state == "QA" else None,
            "unblocking_story_id": child, "invalidate_approvals": change["delta"]["affected_approvals"],
            "reason": "original story remains blocked until dependency is implemented and verified"}


def fingerprint(root, files, requirements_ref, environment, *, check_id):
    """Explicit content and declared relevant environment, never HEAD or a recursive scan."""
    require(_strings(files, nonempty=True) and len(files) == len(set(files)), "unique explicit files required")
    require(_text(requirements_ref) and isinstance(environment, dict) and _text(check_id),
            "requirements, environment and check identity are required")
    require(all(_text(k) and isinstance(v, str) for k, v in environment.items()), "environment values must be strings")
    root = Path(root).resolve()
    contents = {}
    import hashlib
    for name in files:
        rel = PurePosixPath(name)
        require(not rel.is_absolute() and "\\" not in name and ".." not in rel.parts and rel.parts,
                "evidence files must be relative, without traversal")
        path = root
        for part in rel.parts:
            path = path / part
            require(not path.is_symlink(), f"symlink evidence path: {name}")
        require(path.is_file() and stat.S_ISREG(path.stat().st_mode), f"missing/nonregular evidence file: {name}")
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
        contents[name] = digest.hexdigest()
    return wr.content_ref({"files": contents, "requirements": requirements_ref, "environment": environment,
                           "check_id": check_id})


def evidence_reusable(evidence, current_ref):
    return (isinstance(evidence, dict) and evidence.get("complete") is True
            and evidence.get("outcome") == "passed" and _text(evidence.get("evidence_ref"))
            and _text(evidence.get("check_id"))
            and evidence.get("content_ref") == current_ref and
            bool(re.fullmatch(r"sha256:[0-9a-f]{64}", current_ref or "")))


def select_checks(checks, impact="local", phase="retry"):
    """Select identifiers, not executable commands; exact duplicates run once."""
    require(impact in ("local", "shared", "unknown") and phase in ("retry", "integration", "qa"),
            "unknown verification impact or phase")
    require(isinstance(checks, dict) and set(checks) <= {"focused", "regressions", "consumers", "integration", "global"}
            and all(_strings(v) for v in checks.values()), "checks must be known lists of IDs")
    if impact == "unknown":
        return {"action": "consult_tl", "checks": []}
    if phase == "qa" and not checks.get("global"):
        return {"action": "consult_tl", "checks": [], "reason": "global verification has not been declared"}
    groups = ["focused", "regressions"]
    if impact == "shared":
        groups += ["consumers", "integration"]
    if phase in ("integration", "qa"):
        groups += ["integration", "global"]
    selected = list(dict.fromkeys(c for g in groups for c in checks.get(g, [])))
    return {"action": "verify" if selected else "consult_tl", "checks": selected}


class ReviewStore:
    """Durable local state. Identity fields record attribution; harness owns actual permissions."""

    def __init__(self, root, work_id):
        require(isinstance(work_id, str) and WORK_RE.fullmatch(work_id), "invalid work_id")
        self.root, self.work_id = Path(root).resolve(), work_id
        self.path = self.root / ".productcoach" / "decision-logs" / work_id / "review-memory.json"
        self.repo = wr.Repo()

    def _safe_path(self):
        current = self.root
        for part in self.path.relative_to(self.root).parts:
            current /= part
            require(not current.is_symlink(), "review memory path contains a symlink")
        require(not self.path.with_suffix(".lock").is_symlink(), "review lock is a symlink")

    def read(self):
        self._safe_path()
        if not self.path.exists():
            return {"work_id": self.work_id, "revision": 0, "assignments": [], "findings": [],
                    "decisions": [], "deferred": [], "loops": []}
        data = read_json(self.path)
        self._validate(data)
        return data

    def _validate(self, data):
        errors = wr.validate("review_memory", data, self.repo)
        require(not errors and data.get("work_id") == self.work_id, "invalid review memory: " + "; ".join(errors))
        for collection, key in (("assignments", "family"), ("findings", "id"), ("decisions", "id"),
                                ("deferred", "change_id"), ("loops", "key")):
            values = [item.get(key) for item in data[collection]]
            require(all(_text(v) for v in values) and len(values) == len(set(values)),
                    f"invalid or duplicate {collection} identity")
        for assignment in data["assignments"]:
            require(all(_text(assignment.get(k)) for k in ("reviewer_id", "context_id"))
                    and _strings(assignment.get("producer_context_ids"), nonempty=True)
                    and isinstance(assignment.get("context_history"), list), "invalid stored assignment")
            actual = wr.independence_outcome(True, assignment.get("execution_mode"),
                reviewer_context_id=assignment["context_id"], producer_context_ids=assignment["producer_context_ids"])
            require(actual == assignment.get("independence"), "stored independence is inconsistent with producers")
        for finding in data["findings"]:
            require(type(finding.get("updated_revision")) is int
                    and 0 < finding["updated_revision"] <= data["revision"], "invalid finding revision")
            require(all(_text(finding.get(k)) for k in ("story_id", "family", "owner", "defect_family", "impact"))
                    and finding.get("status") in ("open", "blocking", "resolved", "deferred")
                    and _strings(finding.get("obligation_refs"), nonempty=True)
                    and _strings(finding.get("evidence_refs"), nonempty=True), "invalid stored finding")
            require(_strings(finding.get("related_families", [])), "invalid related families")
            require(any(a["family"] == finding["family"] and a["reviewer_id"] == finding["owner"]
                        for a in data["assignments"]), "finding has no assigned owner")
            if finding["status"] == "resolved":
                require(_text(finding.get("resolution_ref")), "resolved finding needs verification evidence")
            if finding["status"] == "deferred":
                require(any(finding["id"] == d.get("origin_finding_id") and finding["story_id"] == d.get("story_id")
                            for d in data["deferred"]), "deferred finding needs its authorized story disposition")
        for decision in data["decisions"]:
            require(all(_text(decision.get(k)) for k in ("ref", "owner", "po_ref", "tl_ref", "stakeholder_ref"))
                    and _strings(decision.get("finding_ids"), nonempty=True), "invalid stored decision")
        for change in data["deferred"]:
            require(change.get("work_id") == self.work_id and scope_outcome(change, self.repo)["action"] == "defer"
                    and _text(change.get("origin_finding_id")), "invalid stored deferral")
        for loop in data["loops"]:
            require(loop.get("limit_name") in ("MAX_REVIEW_CYCLES", "MAX_QA_FIX_CYCLES")
                    and isinstance(loop.get("handoffs"), list),
                    "invalid stored loop")
            overrides = loop.get("overrides", {})
            require(isinstance(overrides, dict) and all(
                k.isdigit() and 1 < int(k) <= len(loop["handoffs"]) and _text(v)
                for k, v in overrides.items()), "invalid loop continuation authorization")
            replay, previous = wr.Loop(loop["key"], loop["limit_name"], self.repo.limits[loop["limit_name"]]), None
            for handoff in loop["handoffs"]:
                require(not wr.validate("handoff", handoff, self.repo), "invalid stored loop handoff")
                require(not previous or previous["action"] != "escalate" or
                        _text(overrides.get(str(handoff["attempt"]))), "missing stored continuation authorization")
                previous = replay.record(handoff, self.repo)
                require(not previous["problems"], "; ".join(previous["problems"]))

    def update(self, expected_revision, operation, **payload):
        require(type(expected_revision) is int and expected_revision >= 0, "expected revision required")
        self._safe_path()
        with locked_append(self.path.with_suffix(".lock")):
            data = self.read()
            require(data["revision"] == expected_revision, "revision conflict; reload and reconcile, do not overwrite")
            result = self._apply(data, operation, payload)
            data["revision"] += 1
            self._validate(data)
            raw = json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2) + "\n"
            require(len(raw.encode("utf-8")) <= MAX_RECORD_BYTES, "review memory exceeds local storage bound")
            name = None
            try:
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                                 prefix=".review-", delete=False) as handle:
                    name = handle.name
                    handle.write(raw)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(name, self.path)
            finally:
                if name and os.path.exists(name):
                    os.unlink(name)
            return {"revision": data["revision"], "result": result}

    def _apply(self, data, operation, p):
        if operation == "assign":
            family, reviewer, context = p.get("family"), p.get("reviewer_id"), p.get("context_id")
            producers = p.get("producer_context_ids")
            require(all(_text(v) for v in (family, reviewer, context)) and _strings(producers, nonempty=True),
                    "family, reviewer, context and all producer contexts required")
            old = next((a for a in data["assignments"] if a["family"] == family), None)
            if old and (old["context_id"] != context or old["reviewer_id"] != reviewer):
                require(_text(p.get("replacement_reason")), "context replacement needs a reason")
            producers = sorted(set(producers + (old["producer_context_ids"] if old else [])))
            mode = p.get("execution_mode", "subagent")
            require(mode in wr.EXECUTION_MODES, "unknown execution mode")
            independence = wr.independence_outcome(True, mode, reviewer_context_id=context,
                                                   producer_context_ids=producers)
            require(independence == "achieved" or p.get("allow_degraded") is True,
                    "reviewer is not separated from every producer; reassign or explicitly record fallback")
            assignment = {"family": family, "reviewer_id": reviewer, "context_id": context,
                          "producer_context_ids": producers, "execution_mode": mode, "independence": independence,
                          "context_history": list(old["context_history"]) if old else []}
            if old and old["context_id"] != context:
                assignment["context_history"].append({"context_id": old["context_id"],
                                                      "reason": p["replacement_reason"]})
            if old and old["reviewer_id"] != reviewer:
                for item in data["findings"]:
                    if item["family"] == family and item["owner"] == old["reviewer_id"]:
                        item.setdefault("ownership_history", []).append(
                            {"owner": old["reviewer_id"], "reason": p["replacement_reason"]})
                        item["owner"] = reviewer
                        item["updated_revision"] = data["revision"] + 1
            if old:
                data["assignments"].remove(old)
            data["assignments"].append(assignment)
            return assignment
        if operation == "finding":
            finding = copy.deepcopy(p.get("finding"))
            required = ("id", "story_id", "family", "owner", "defect_family", "impact", "status")
            require(isinstance(finding, dict) and all(_text(finding.get(k)) for k in required),
                    "finding identity, family, owner, impact and status required")
            require(finding["status"] in ("open", "blocking", "resolved", "deferred"), "unknown finding status")
            require(_strings(finding.get("obligation_refs"), nonempty=True)
                    and _strings(finding.get("evidence_refs"), nonempty=True), "finding needs obligation and evidence")
            owner = p.get("reviewer_id")
            require(owner == finding["owner"] and any(
                a["family"] == finding["family"] and a["reviewer_id"] == owner for a in data["assignments"]),
                "only the assigned owner updates a finding")
            old = next((f for f in data["findings"] if f["id"] == finding["id"]), None)
            if old:
                require(all(old[k] == finding[k] for k in ("owner", "family", "story_id", "defect_family")),
                        "finding identity/ownership cannot be silently replaced")
                if old["status"] == "resolved" and finding["status"] != "resolved":
                    require(set(finding["evidence_refs"]) - set(old["evidence_refs"]), "reopening needs new evidence")
                if "ownership_history" in old:
                    finding["ownership_history"] = copy.deepcopy(old["ownership_history"])
                finding["evidence_refs"] = list(dict.fromkeys(old["evidence_refs"] + finding["evidence_refs"]))
                data["findings"].remove(old)
            if finding["status"] == "resolved":
                require(_text(finding.get("resolution_ref")), "resolved finding needs verification evidence")
            if finding["status"] == "deferred":
                require(any(finding["id"] == d.get("origin_finding_id") for d in data["deferred"]),
                        "deferred finding needs an exact, authorized deferral")
            finding["updated_revision"] = data["revision"] + 1
            data["findings"].append(finding)
            return {"id": finding["id"], "status": finding["status"]}
        if operation == "decision":
            decision = copy.deepcopy(p.get("decision"))
            require(isinstance(decision, dict) and all(_text(decision.get(k)) for k in
                    ("id", "ref", "owner", "po_ref", "tl_ref", "stakeholder_ref")),
                    "a common scope/risk decision needs attribution and stakeholder reference")
            require(_strings(decision.get("finding_ids"), nonempty=True), "decision needs affected finding IDs")
            old = next((d for d in data["decisions"] if d["id"] == decision["id"]), None)
            require(old is None or old == decision, "decision conflict; preserve and reconcile explicitly")
            if old is None:
                data["decisions"].append(decision)
            return {"id": decision["id"]}
        if operation == "defer":
            change = copy.deepcopy(p.get("change"))
            outcome = scope_outcome(change, self.repo)
            require(change["work_id"] == self.work_id and outcome["action"] == "defer"
                    and _text(change.get("origin_finding_id")), "work is not authorized for deferral")
            old = next((d for d in data["deferred"] if d["change_id"] == change["change_id"]), None)
            require(old is None or old == change, "deferred proposal conflict")
            require(not any(d["origin_finding_id"] == change["origin_finding_id"] and
                            d["change_id"] != change["change_id"] for d in data["deferred"]),
                    "reuse the stable disposition ID for this finding")
            if old is None:
                data["deferred"].append(change)
            return {"change_id": change["change_id"], "status": "deferred", "fixed": False}
        if operation == "handoff":
            key, handoff = p.get("loop_key"), p.get("handoff")
            require(_text(key), "stable loop key required")
            errors = wr.validate("handoff", handoff, self.repo)
            require(not errors, "; ".join(errors))
            limit_name = p.get("limit_name", "MAX_REVIEW_CYCLES")
            require(limit_name in ("MAX_REVIEW_CYCLES", "MAX_QA_FIX_CYCLES"), "unknown review/fix loop limit")
            stored = next((l for l in data["loops"] if l["key"] == key), None)
            if stored:
                require(stored["limit_name"] == limit_name, "cannot change a loop limit")
            else:
                stored = {"key": key, "limit_name": limit_name, "handoffs": []}
                data["loops"].append(stored)
            loop = wr.Loop(key, limit_name, self.repo.limits[limit_name])
            previous_result = None
            for previous in stored["handoffs"]:
                previous_result = loop.record(previous, self.repo)
            require(not previous_result or previous_result["action"] != "escalate" or _text(p.get("override_ref")),
                    "escalated loop needs explicit continuation authorization")
            result = loop.record(handoff, self.repo)
            require(not result["problems"], "; ".join(result["problems"]))
            if previous_result and previous_result["action"] == "escalate":
                stored.setdefault("overrides", {})[str(handoff["attempt"])] = p["override_ref"]
            stored["handoffs"].append(copy.deepcopy(handoff))
            return result
        raise DeliveryError(f"unknown review operation: {operation}")

    def delta(self, since_revision=0, family=None):
        data = self.read()
        require(type(since_revision) is int and 0 <= since_revision <= data["revision"], "invalid delta revision")
        return {"work_id": self.work_id, "revision": data["revision"], "assignments": data["assignments"],
                "finding_index": [{"id": f["id"], "family": f["family"], "defect_family": f["defect_family"],
                                   "status": f["status"]} for f in data["findings"]],
                "findings": [f for f in data["findings"] if f["updated_revision"] > since_revision and
                             (family is None or f["family"] == family or family in f.get("related_families", []))],
                "decision_refs": [{"id": d["id"], "ref": d["ref"]} for d in data["decisions"]],
                "deferred_refs": [{"id": c["change_id"], "origin_finding_id": c["origin_finding_id"],
                                   "authorization_ref": c["authorization_ref"], "status": "deferred"}
                                  for c in data["deferred"]],
                "loops": [{"key": l["key"], "attempts": len(l["handoffs"]), "limit_name": l["limit_name"],
                           "last_handoff": l["handoffs"][-1] if l["handoffs"] else None,
                           "override_refs": l.get("overrides", {}),
                           "history_ref": f"{self.path.relative_to(self.root).as_posix()}#{l['key']}"}
                          for l in data["loops"]]}

    def summary(self):
        data, groups = self.read(), {}
        for change in data["deferred"]:
            key = change.get("defer_group") or ", ".join(change["delta"]["requirement_refs"])
            group = groups.setdefault(key, {"group": key, "origins": [], "proposal_only": True})
            group["origins"].append({"change_id": change["change_id"], "story_id": change["story_id"],
                                    "origin_finding_id": change["origin_finding_id"],
                                    "type": change["finding_type"], "impact": change["impact"],
                                    "nonblocking_reason": change["nonblocking_reason"],
                                    "evidence_refs": change["evidence_refs"],
                                    "decision_ref": change["authorization_ref"], "fixed": False})
        durable = self.path.relative_to(self.root).as_posix()
        unresolved = [f for f in data["findings"] if f["status"] in ("open", "blocking")]
        pending_refs = [{"id": c["change_id"], "durable_ref": f"{durable}#{c['change_id']}"}
                        for c in data["deferred"]]
        pending_refs += [{"id": f["id"], "durable_ref": f"{durable}#{f['id']}"} for f in unresolved]
        return {"work_id": self.work_id, "pending": len(data["deferred"]), "increment_proposals": list(groups.values()),
                "unresolved_findings": [{"id": f["id"], "status": f["status"]} for f in unresolved],
                "durable_ref": durable, "pending_findings": pending_refs,
                "implementation_authorized": False}


def build_handoff(defaults, delta, repo=None):
    """Assemble canonical fields; never fabricate a receiver result or feedback."""
    require(isinstance(defaults, dict) and isinstance(delta, dict), "handoff objects required")
    for field in ("trace_id", "work_id", "sender"):
        require(field not in defaults or field not in delta or defaults[field] == delta[field],
                f"cannot silently replace {field}")
    handoff = {**defaults, **delta}
    errors = wr.validate("handoff", handoff, repo)
    require(not errors, "; ".join(errors))
    return handoff


def progress_record(data, repo=None):
    """Derive display names and update time while preserving explicit pending work."""
    repo = repo or wr.Repo()
    result = copy.deepcopy(data)
    require(_text(result.get("current_step")), "current_step required")
    workflow = result["current_step"].split(".")[0]
    require(workflow in repo.workflows, "unknown workflow")
    steps = [s for s in repo.workflows[workflow]["steps"] if s["step_id"] == result["current_step"]]
    require(steps, "unknown current step")
    result.update(workflow=workflow, workflow_name=repo.workflows[workflow]["name"],
                  current_step_name=steps[0]["name"], updated_at=now_utc())
    errors = wr.resume_point(result, repo)["errors"]
    require(not errors, "; ".join(errors))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "scope", "fingerprint", "memory", "update", "summary",
                                            "handoff", "progress", "story-ref", "scope-ref", "checks"))
    parser.add_argument("--input", default="-", help="JSON request path, or - for stdin")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--work-id")
    parser.add_argument("--since", type=int, default=0)
    parser.add_argument("--family", help="load finding details only for this family or linked transversal work")
    parser.add_argument("--legacy", action="store_true", help="read a historical plan without adopting joint planning")
    args = parser.parse_args(argv)
    try:
        if args.command in ("memory", "summary"):
            store = ReviewStore(args.root, args.work_id)
            result = store.delta(args.since, args.family) if args.command == "memory" else store.summary()
        else:
            data = read_json(args.input)
            require(isinstance(data, dict), "JSON request must be an object")
            if args.command == "plan":
                require(isinstance(data.get("stories"), list) and all(isinstance(s, dict) for s in data["stories"]),
                        "stories must be a list of objects")
                errors = wr.check_plan(data["stories"], standards_effective=data.get("standards_effective"),
                                       require_joint=not args.legacy,
                                       requirement_ids=set(data["requirement_ids"]) if "requirement_ids" in data else None)
                result = {"valid": not errors, "errors": errors}
            elif args.command == "scope":
                result = scope_outcome(data)
            elif args.command == "scope-ref":
                result = {"content_ref": scope_content_ref(data)}
            elif args.command == "story-ref":
                result = {"content_ref": wr.story_content_ref(data)}
            elif args.command == "fingerprint":
                result = {"content_ref": fingerprint(args.root, **data)}
            elif args.command == "checks":
                result = select_checks(**data)
            elif args.command == "update":
                result = ReviewStore(args.root, args.work_id).update(**data)
            elif args.command == "handoff":
                result = build_handoff(**data)
            else:
                result = progress_record(data)
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
        return 1 if result.get("errors") or result.get("valid") is False else 0
    except (DeliveryError, OSError, KeyError, TypeError, ValueError) as exc:
        print(json.dumps({"errors": [str(exc)]}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
