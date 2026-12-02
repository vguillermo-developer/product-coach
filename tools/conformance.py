#!/usr/bin/env python3
"""Fixed developer contracts and read-only native evidence inspection (v1 revision4).

Public APIs: run_contract(harness, scenario), validate_native(root, evidence),
compare_native(root, evidence_paths), render_report(report). CLI: contract,
validate, report; see tests/conformance/README.md for the versioned file contract.
No clients, model calls, installs, permission changes or evidence repairs.
Native mechanical validity is NOT native acceptance: trusted collection and fresh
human/QA provenance review remain necessary, even with matching digests.
Revision2 adds structural.v1 raw links and explicit linkage/comparison coverage;
v1 envelopes remain readable, with exact IDs and stricter malformed-input checks.
Revision3 binds scripted gate outcomes to actual canonical receiver executions;
invalid_gate is a normalized failure marker, never a replacement of raw evidence.
Revision4 checks those bound executions' order, finite script prerequisites and
canonical declared required_mode. Actual unobserved harness mode stays unknown.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile
import unicodedata

sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import adapter_data
import pid_freshness as freshness
import telemetry
import workflow_rules as rules

ROOT = TOOLS.parent
FIXTURES = ROOT / "tests/conformance"
HARNESSES = ("copilot", "opencode", "codex")
SCENARIOS = tuple(f"S{i}" for i in range(1, 8))
WORK = "PRD-conformance-01"
MAX_BYTES = 2_000_000
MAX_REFS = 128
MAX_ROWS = 2000


class EvidenceError(ValueError):
    """Bounded, non-content-bearing evidence validation failure."""


def _parse_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            _require(key not in result, "duplicate JSON object key")
            result[key] = value
        return result
    def constant(_value):
        raise EvidenceError("nonfinite JSON number")
    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
    except (json.JSONDecodeError, RecursionError):
        raise EvidenceError("malformed JSON evidence") from None


def _require(condition, label):
    if not condition:
        raise EvidenceError(label)


def _relative_path(value):
    _require(isinstance(value, str) and 0 < len(value) <= 240, "invalid relative path")
    path = PurePosixPath(value)
    _require(not path.is_absolute() and "\\" not in value
             and all(p not in ("", ".", "..") for p in value.split("/"))
             and not any(ord(c) < 32 or ord(c) == 127 for c in value), "unsafe relative path")
    return path


def _unique_paths(paths):
    """Reject duplicate, portable case/Unicode aliases and file/ancestor collisions."""
    seen, prefixes = set(), {}
    for value in paths:
        path = _relative_path(value)
        folded = unicodedata.normalize("NFC", value).casefold()
        _require(folded not in seen, "duplicate/colliding evidence path")
        seen.add(folded)
        for i in range(1, len(path.parts) + 1):
            prefix = "/".join(path.parts[:i])
            key = unicodedata.normalize("NFC", prefix).casefold()
            _require(key not in prefixes or prefixes[key] == prefix, "ambiguous path component alias")
            prefixes[key] = prefix
    _require(not any("/".join(value.split("/")[:i]) in seen for value in seen
                     for i in range(1, len(value.split("/")))), "file/ancestor path collision")


def _digest(value):
    _require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None,
             "invalid SHA256 digest")


def _envelope(env):
    """Preflight the whole envelope before any referenced resource is opened."""
    required = {"schema", "harness", "scenario", "identity", "command", "returncode",
                "files", "anchors", "documents", "installed"}
    _require(isinstance(env, dict) and required <= env.keys()
             and env["schema"] == "conformance.native.v1", "invalid evidence envelope")
    _require(isinstance(env["harness"], str) and env["harness"] in HARNESSES
             and isinstance(env["scenario"], str) and env["scenario"] in SCENARIOS, "unknown harness/scenario")
    if "kind" in env:
        _require(isinstance(env["kind"], str) and env["kind"] in (
            "observed_native", "dummy_native_schema_fixture", "synthetic_contract"), "invalid evidence kind")
    identity = env["identity"]
    _require(isinstance(identity, dict) and set(identity) == {
        "version", "model_requested", "model_actual", "run_id", "timestamp"}, "invalid identity")
    for value in identity.values():
        _require(isinstance(value, str) and 0 < len(value) <= 160
                 and re.fullmatch(r"[A-Za-z0-9_.:# +/@-]+", value) is not None
                 and not value.startswith("/"), "invalid identity value")
    stamp = identity["timestamp"]
    _require(re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)", stamp)
             is not None, "timestamp must be UTC ISO8601")
    try:
        dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        raise EvidenceError("invalid timestamp calendar value") from None
    _require(type(env["returncode"]) is int and -255 <= env["returncode"] <= 255, "invalid returncode")
    _require(isinstance(env["command"], list) and 0 < len(env["command"]) <= 64
             and all(isinstance(a, str) and 0 < len(a) <= 500 and
                     not any(ord(ch) < 32 or ord(ch) == 127 for ch in a) for a in env["command"]),
             "invalid command")
    refs = env["files"]
    _require(isinstance(refs, dict) and 0 < len(refs) <= MAX_REFS, "invalid artifact references")
    _require({"transcript", "process", "manifest", "record", "telemetry", "work"} <= refs.keys(),
             "missing required evidence artifacts")
    for name, ref in refs.items():
        _require(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", name) is not None,
                 "invalid artifact name")
        _require(isinstance(ref, dict) and set(ref) == {"path", "sha256"}, "invalid reference")
        _relative_path(ref["path"])
        _digest(ref["sha256"])
    _unique_paths([ref["path"] for ref in refs.values()])
    _require(isinstance(env["documents"], list) and 0 < len(env["documents"]) < 50
             and all(isinstance(name, str) and name in refs for name in env["documents"])
             and len(set(env["documents"])) == len(env["documents"]), "invalid document references")
    inventory = env["installed"]
    _require(isinstance(inventory, dict) and 0 < len(inventory) <= MAX_REFS, "invalid installed inventory")
    _unique_paths(list(inventory))
    _unique_paths(list(inventory.values()))
    anchors = env["anchors"]
    unavailable = env.get("raw_linkage_unavailable")
    _require(unavailable is None or unavailable in ("not_exposed_by_native_format", "not_collected"),
             "invalid raw linkage unavailability reason")
    _require(isinstance(anchors, list) and len(anchors) <= MAX_ROWS
             and (anchors or unavailable is not None), "missing transcript anchors or explicit manual gap")
    for anchor in anchors:
        _require(isinstance(anchor, dict) and {"row", "event_id"} <= anchor.keys()
                 and anchor.keys() <= {"row", "event_id", "path"}, "invalid transcript anchor")
        _require(type(anchor["row"]) is int and 1 <= anchor["row"] <= MAX_ROWS
                 and isinstance(anchor["event_id"], str)
                 and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", anchor["event_id"]) is not None,
                 "invalid transcript anchor identity/row")
        _structural_path(anchor.get("path", []))
    linkage = env.get("linkage", [])
    _require(isinstance(linkage, list) and len(linkage) <= MAX_ROWS, "invalid structural linkage")
    for link in linkage:
        _require(isinstance(link, dict) and set(link) == {"row", "path", "kind", "field"}
                 and type(link["row"]) is int and 1 <= link["row"] <= MAX_ROWS
                 and link["kind"] in ("identity", "observation") and isinstance(link["field"], str),
                 "invalid structural linkage entry")
        _require(link["field"] in ({"harness", *identity} if link["kind"] == "identity"
                                 else {"path", "gates", "states", "invariants"}), "unknown linkage field")
        _structural_path(link["path"])
    differences = env.get("differences", [])
    _require(isinstance(differences, list) and len(differences) <= 20, "invalid differences")
    for difference in differences:
        _require(isinstance(difference, dict) and set(difference) == {
            "dimension", "limitation", "observed", "expected"}
            and isinstance(difference["dimension"], str) and isinstance(difference["limitation"], str),
            "invalid difference")
        for key in ("observed", "expected"):
            _require(isinstance(difference[key], list) and len(difference[key]) <= 8
                     and all(isinstance(v, str) and 0 < len(v) <= 32 for v in difference[key]),
                     "invalid difference values")


def _manifest_files(manifest, env):
    _require(isinstance(manifest, dict) and manifest.get("schema") == "adapter_manifest.v1"
             and manifest.get("harness") == env["harness"]
             and isinstance(manifest.get("files"), list)
             and 0 < len(manifest["files"]) <= MAX_REFS, "invalid install manifest")
    for item in manifest["files"]:
        _require(isinstance(item, dict) and set(item) == {"path", "sha256", "bytes"},
                 "invalid manifest file entry")
        _relative_path(item["path"])
        _digest(item["sha256"])
        _require(type(item["bytes"]) is int and 0 <= item["bytes"] <= MAX_BYTES,
                 "manifest bytes must be a bounded nonnegative integer")
    _unique_paths([item["path"] for item in manifest["files"]])
    _require(set(env["installed"]) == {item["path"] for item in manifest["files"]},
             "incomplete installed inventory")
    return manifest["files"]


def _structural_path(path):
    _require(isinstance(path, list) and len(path) <= 8 and all(
        (isinstance(key, str) and 0 < len(key) <= 64 and not any(ord(c) < 32 for c in key))
        or (type(key) is int and 0 <= key < MAX_ROWS) for key in path), "invalid structural path")


def _at(value, path):
    for key in path:
        _require((isinstance(value, dict) and isinstance(key, str) and key in value)
                 or (isinstance(value, list) and type(key) is int and 0 <= key < len(value)),
                 "structural path not present in raw row")
        value = value[key]
    return value


def _exact_scalar(value, wanted):
    """Bounded exact scalar occurrence for recorded context receipts, not origin proof."""
    queue, visited = [value], 0
    while queue:
        item = queue.pop()
        visited += 1
        _require(visited <= MAX_ROWS * 32, "raw structural receipt exceeds bound")
        if isinstance(item, dict):
            queue.extend(item.values())
        elif isinstance(item, list):
            queue.extend(item)
        elif type(item) is type(wanted) and item == wanted:
            return True
    return False


class EvidenceRoot:
    """Explicit, non-symlink root; bounded regular UTF-8 reads, no recursion.

    Not a sandbox against hostile concurrent filesystem replacement. Never point
    this tool at credentials; supply a sanitized owned evidence directory.
    """

    def __init__(self, root):
        self.root = Path(root).absolute()
        for component in (self.root, *self.root.parents):
            _require(not component.is_symlink(), "symlink root component")
        _require(self.root.is_dir(), "evidence root must be a directory")
        self.total = 0

    def read(self, relative):
        path = _relative_path(relative)
        current = self.root
        for part in path.parts:
            current = current / part
            _require(not current.is_symlink(), "symlink evidence component")
        info = current.stat()
        _require(stat.S_ISREG(info.st_mode), "evidence is not a regular file")
        _require(info.st_size <= MAX_BYTES, "evidence file exceeds byte bound")
        self.total += info.st_size
        _require(self.total <= MAX_BYTES * 16, "evidence set exceeds byte bound")
        # O_NONBLOCK prevents a swapped FIFO from hanging; O_NOFOLLOW where supported.
        fd = os.open(current, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
        with os.fdopen(fd, "rb") as stream:
            _require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), "nonregular opened evidence")
            data = stream.read(MAX_BYTES + 1)
        _require(len(data) <= MAX_BYTES, "evidence file exceeds byte bound")
        try:
            return data.decode("utf-8")
        except UnicodeError:
            raise EvidenceError("evidence is not UTF-8") from None

    def json(self, relative):
        return _parse_json(self.read(relative))


def _fixture(name):
    return EvidenceRoot(FIXTURES).json(name + ".json")


def _adapter(harness):
    _require(harness in HARNESSES, "unknown harness")
    return adapter_data.load_adapter(ROOT / "adapters", harness)


def _feedback(scenario):
    readiness = scenario == "S1"
    step = "W3.1" if readiness else "W5.2"
    return {
        "failed_criteria": ["measurable_AC" if readiness else "failure_path_test"],
        "evidence": [{"ref": "work.md:1", "observation": "Required assertion is missing."}],
        "required_change": _fixture("answers")[scenario]["refinement" if readiness else "rework"],
        "prior_attempts": [], "rejection_category": "acceptance_criteria_gap" if readiness else "test_gap",
        "detected_in_step": step, "suspected_origin_step": step,
        "self_check_result": {"status": "own_step_ruled_out", "notes": "Checked supplied artifact."},
    }


def _gate_steps(scenario):
    """Fixed scenario intent, not a workflow policy: canonical definitions own roles."""
    return {
        "S1": {4: "W6.1"},
        "S2": {0: "W5.2", 1: "W5.2", 2: "W5.2", 3: "W5.3", 4: "W6.1"},
        "S3": {0: "W8.4", 1: "W8.5"},
        "S7": {0: "W5.2"},
    }.get(scenario, {})


def _handoffs(scenario, descriptors):
    events = []
    for i, (src, dst, sender, receiver, result, attempt, target) in enumerate(descriptors):
        ho = {"handoff_id": f"ho-{i}", "trace_id": WORK, "work_id": WORK,
              "from_workflow": src, "to_workflow": dst, "sender": sender, "receiver": receiver,
              "payload_refs": ["work.md"], "expected_outputs": ["review"],
              "attempt": attempt, "result": result}
        if scenario == "S2":
            ho.update(from_step="W5.3" if i == 3 else "W5.1",
                      to_step="W6.1" if dst == "W6" else "W5.3" if i == 3 else "W5.2")
        if i in _gate_steps(scenario):
            ho.update(to_step=_gate_steps(scenario)[i], sender_context_id="producer")
        if attempt > 1:
            ho["change_rationale"] = "Added required measurable assertion."
        if result == "rejected":
            ho["rejection_feedback"] = _feedback(scenario)
        event = {"handoff": ho, "loop": "rework" if i < 2 and scenario in ("S1", "S2")
                 else f"boundary-{i}"}
        if target:
            event["next_workflow"] = target
        events.append(event)
    return events


def _stories():
    return [{"story_id": f"S{i}", "prd_ref": WORK, "requirement_refs": ["AC-1"],
             "description": "Isolated dummy story", "owner_role": "A5",
             "boundaries": [f"part{i}.txt"], "depends_on": [], "parallel_group": "parallel",
             "standards_refs": [], "acceptance_criteria": [
                 {"id": "AC-1", "criterion": "Dummy change present", "verification": "unittest"}],
             "local_planner": "mandatory", "shared_resources": []} for i in (1, 2)]


def _executions():
    return [{"workflow": step.split(".")[0], "step_id": step, "actor": actor, "execution_mode": "subagent",
             "producer_context_id": "producer", "agent_context_id": f"fresh-{i}",
             "session_id": "session"} for i, (step, actor) in enumerate(
                 (("W5.2", "A8"), ("W5.3", "A8"), ("W6.1", "A6")))]


def _git(root, *args):
    """Only called with an owned TemporaryDirectory, never the project."""
    result = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=root,
                            env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"},
                            capture_output=True, text=True, timeout=30, check=True)
    return result.stdout.strip()


def _dummy_freshness(conflict=False):
    """Canonical freshness/status on actual files and commits; not a PID writer API."""
    with tempfile.TemporaryDirectory(prefix="pc-conformance-") as directory:
        root = Path(directory)
        _git(root, "init", "-q")
        _git(root, "config", "user.email", "dummy@example.invalid")
        _git(root, "config", "user.name", "Dummy fixture")
        pid = root / "PID.md"
        pid.write_text("FR-001 old behavior\n", encoding="utf-8")
        _git(root, "add", "PID.md")
        _git(root, "commit", "-qm", "dummy baseline")
        ref = _git(root, "rev-parse", "HEAD")
        prd = root / "PRD.md"
        prd.write_text(f"- pid_ref: `PID.md@{ref}`\n\n## PID changes\n"
                       "| Op | Target | Before | After |\n| --- | --- | --- | --- |\n"
                       '| MODIFY | FR-001 | "old behavior" | "new behavior" |\n', encoding="utf-8")
        code = root / "code.txt"
        code.write_text("retained implementation\n", encoding="utf-8")
        pre = freshness.check(prd, repo=root)
        if conflict:
            pid.write_text("FR-001 competing behavior\n", encoding="utf-8")
            _git(root, "add", "PID.md")
            _git(root, "commit", "-qm", "dummy conflicting PID")
        closure = freshness.check(prd, repo=root)
        before = pid.read_text()
        initial = freshness.status(prd, repo=root)["counts"]
        applied = 0
        if rules.freshness_outcome(closure["result"], "W8.6")["apply_pid_changes"]:
            # Apply only the one fixed fixture delta, not a general closure engine.
            for _ in range(2):
                if freshness.status(prd, repo=root)["counts"]["pending"]:
                    pid.write_text(pid.read_text().replace("old behavior", "new behavior"), encoding="utf-8")
                    applied += 1
        return {"pre_result": pre["result"], "result": closure["result"],
                "initial": initial, "final": freshness.status(prd, repo=root)["counts"],
                "applications": applied, "pid_before": before, "pid_after": pid.read_text(),
                "code_before": "retained implementation\n", "code_after": code.read_text(),
                "prd": prd.read_text(), "pid_ref": ref}


def _review_contract(repo, workflow, step_id):
    """Read the existing canonical role and declared mode for a review step."""
    definitions = [step for step in repo.workflows[workflow]["steps"]
                   if step["step_id"] == step_id and step.get("independence") == "required"]
    _require(len(definitions) == 1 and len(definitions[0]["actor"]) == 1,
             "canonical gate contract is ambiguous")
    step = definitions[0]
    return step["actor"][0], rules.effective_mode(step["required_mode"], step.get("write_scope", "none"))


def _trace(record, harness):
    """Make explicitly synthetic schema fixtures for canonical validator execution."""
    events = []
    repo = rules.Repo()
    def step(span, workflow, actor, start=True, parent=None, step_id=None, sender_context=None):
        step_id = step_id or workflow + ".1"
        execution = next((e for e in record.get("executions", []) if
                          e["step_id"] == step_id and e["actor"] == actor), None)
        required = rules.step_requires_independence(workflow, step_id, actor, repo)
        item = {"schema": "telemetry_event.v1", "event_type": "step_start" if start else "step_end",
                "ts": "2026-11-25T00:00:00Z", "event_id": f"e{len(events)}", "write_path": "direct",
                "trace_id": WORK, "span_id": span, "work_id": WORK, "workflow_id": workflow,
                "step_id": step_id, "actor_id": actor, "harness": harness,
                "model_profile": "default", "model_tier": "balanced", "model_source": "default",
                "model_requested": "dummy-model", "model_actual": "dummy-model",
                "required_mode": "plan", "execution_mode": "shared_context",
                "independence": "not_achieved" if required else "not_required", "iteration": 1}
        if required:
            item["required_mode"] = _review_contract(repo, workflow, step_id)[1]
        if execution:
            item.update(execution_mode=execution["execution_mode"], agent_context_id=execution["agent_context_id"],
                        independence=rules.independence_outcome(required, execution["execution_mode"],
                        execution["producer_context_id"], execution["agent_context_id"]))
        if sender_context is not None:
            item["agent_context_id"] = sender_context
        if parent:
            item["parent_span_id"] = parent
        if not start:
            item.update(outcome="completed", token_usage_source="unavailable")
        events.append(item)
    step("root", record["workflow"], "A1")
    for i, item in enumerate(record["events"]):
        ho = item["handoff"]
        sender, receiver = f"send{i}", f"receive{i}"
        step(sender, ho["from_workflow"], ho["sender"], parent="root", step_id=ho.get("from_step"),
             sender_context=ho.get("sender_context_id"))
        step(sender, ho["from_workflow"], ho["sender"], False, "root", ho.get("from_step"),
             ho.get("sender_context_id"))
        step(receiver, ho["to_workflow"], ho["receiver"], parent="root", step_id=ho.get("to_step"))
        event = {"schema": "telemetry_event.v1", "event_type": "handoff",
                 "ts": "2026-11-25T00:00:00Z", "event_id": f"e{len(events)}", "write_path": "direct",
                 "trace_id": WORK, "work_id": WORK, "span_id": f"handoff{i}",
                 "parent_span_id": receiver, "workflow_id": ho["to_workflow"],
                 "step_id": ho.get("to_step", ho["to_workflow"] + ".1"), "actor_id": ho["receiver"],
                 "handoff_id": ho["handoff_id"], "from_workflow": ho["from_workflow"],
                 "to_workflow": ho["to_workflow"], "attempt": ho["attempt"],
                 "result": ho["result"], "sender_span_id": sender}
        if ho.get("pending_events"):
            event["pending_event_ids"] = [e["event_id"] for e in ho["pending_events"]]
        if ho["result"] == "rejected":
            fb = ho["rejection_feedback"]
            event.update(rejection_category=fb["rejection_category"], suspected_origin_step=fb["suspected_origin_step"],
                         self_check_result=fb["self_check_result"]["status"], feedback_complete=True,
                         repeated_failure=False)
        events.append(event)
        step(receiver, ho["to_workflow"], ho["receiver"], False, "root", ho.get("to_step"))
    for i, ex in enumerate(record.get("executions", [])):
        step(f"ex{i}", ex["workflow"], ex["actor"], parent="root", step_id=ex["step_id"])
        step(f"ex{i}", ex["workflow"], ex["actor"], False, "root", ex["step_id"])
    step("root", record["workflow"], "A1", False)
    return events


def _special_event(trace, event_type, **fields):
    trace.insert(-1, {**{k: trace[0][k] for k in (
        "schema", "ts", "write_path", "trace_id", "work_id", "workflow_id", "step_id", "actor_id")},
        "event_id": f"special{len(trace)}", "span_id": f"special{len(trace)}",
        "parent_span_id": "root", "event_type": event_type, **fields})


def _check(condition, errors, label):
    if not condition:
        errors.append(label)


def _review_checks(scenario, record, trace, errors):
    """Scenario coverage plus every actual required review, using canonical outcomes."""
    required = {
        "S1": {("W5.2", "A8"), ("W5.3", "A8"), ("W6.1", "A6")},
        "S2": {("W5.2", "A8"), ("W5.3", "A8"), ("W6.1", "A6")},
        "S3": {("W8.4", "A8"), ("W8.5", "A6")},
        "S7": {("W5.2", "A8"), ("W5.3", "A8")},
    }.get(scenario, set())
    executions = rules.evaluate_executions({"executions": record.get("executions", [])})["executions"]
    keys = [(e["workflow"], e["step_id"], e["actor"], e["agent_context_id"]) for e in executions]
    _check(len(keys) == len(set(keys)), errors, "duplicate execution declaration")
    _check({(e["step_id"], e["actor"]) for e in executions} >= required,
           errors, "required review step/role missing")
    for span in (e for e in trace if e["event_type"] in telemetry.STEP_EVENTS):
        if not rules.step_requires_independence(span["workflow_id"], span["step_id"], span["actor_id"]):
            continue
        matches = [e for e in executions if
                   (e["workflow"], e["step_id"], e["actor"], e["agent_context_id"]) ==
                   (span["workflow_id"], span["step_id"], span["actor_id"], span.get("agent_context_id"))]
        _check(len(matches) == 1, errors, "required review span has no unique execution declaration")
        for ex in matches:
            outcome = rules.independence_outcome(True, span["execution_mode"],
                                                ex["producer_context_id"], span.get("agent_context_id"))
            expected = "not_achieved" if scenario == "S7" else "achieved"
            _check(outcome == span["independence"] == ex["independence"] == expected,
                   errors, "required review span independence mismatch")


def _pending_checks(handoffs, trace, schema, work_id, completed, errors):
    """Correlate receipts with actual bytes; HO-006 remains owned by workflow_rules."""
    by_id = {ho["handoff_id"]: (i, ho) for i, ho in enumerate(handoffs)}
    actual = {event["event_id"]: event for event in trace}
    ho_events = {event["handoff_id"]: event for event in trace if event["event_type"] == "handoff"}
    without_write_path = lambda event: {k: v for k, v in event.items() if k != "write_path"}
    for i, ho in enumerate(handoffs):
        pending = ho.get("pending_events", [])
        ids = [event["event_id"] for event in pending]
        _check(len(ids) == len(set(ids)), errors, "duplicate pending event ID")
        _check(ho_events.get(ho["handoff_id"], {}).get("pending_event_ids", []) == ids,
               errors, "pending announcement telemetry mismatch")
        for event in pending:
            errors.extend(schema.validate_event(event, work_id))
            if event["event_id"] in actual:
                _check(without_write_path(event) == without_write_path(actual[event["event_id"]]),
                       errors, "persisted pending event differs from announcement")
            elif completed:
                _check(False, errors, "completed work has unpersisted announced event")
        for disposition in ("pending_events_carried", "pending_events_persisted"):
            for reference in ho.get(disposition, []):
                previous = by_id.get(reference)
                _check(previous is not None and previous[0] < i, errors, "invalid pending receipt reference")
                if previous is None or previous[0] >= i:
                    continue
                earlier = previous[1].get("pending_events", [])
                if disposition == "pending_events_carried":
                    _check(all(event in pending for event in earlier), errors, "carried pending payload lost")
                else:
                    _check(all(event["event_id"] in actual and
                               without_write_path(event) == without_write_path(actual[event["event_id"]])
                               for event in earlier), errors, "pending persistence receipt has no actual event")


def _gate_bindings(scenario, record, trace, errors):
    """Bind actual scripted verdicts, never detached span presence, to canonical owners."""
    script = _fixture("inputs")[scenario]["handoffs"]
    repo = rules.Repo()
    starts, ends, verdicts = {}, {}, {}
    for position, event in enumerate(trace):
        key = (event["trace_id"], event["span_id"])
        if event["event_type"] == "step_start":
            starts.setdefault(key, []).append((position, event))
        elif event["event_type"] == "step_end":
            ends.setdefault(key, []).append((position, event))
        elif event["event_type"] == "handoff":
            verdicts.setdefault(event["handoff_id"], []).append((position, event))
    handoffs = [item["handoff"] for item in record["events"]]
    _check(len(handoffs) == len(script), errors, "scripted gate count mismatch")
    _check(len({ho["handoff_id"] for ho in handoffs}) == len(handoffs),
           errors, "duplicate scripted gate acknowledgment")
    bindings, positions = [], []
    for index, ho in enumerate(handoffs):
        problems = []
        expected = script[index] if index < len(script) else None
        _check(expected is not None and
               [ho[k] for k in ("from_workflow", "to_workflow", "sender", "receiver", "result", "attempt")]
               == expected[:6], problems, "scripted gate ownership/result mismatch")
        candidates = verdicts.get(ho["handoff_id"], [])
        _check(len(candidates) == 1, problems, "gate has no unique actual verdict event")
        target = _gate_steps(scenario).get(index)
        owner = None
        current_positions = {}
        if target:
            workflow = target.split(".")[0]
            owner, required_mode = _review_contract(repo, workflow, target)
            _check(ho["to_workflow"] == workflow and ho.get("to_step") == target
                   and ho["receiver"] == owner, problems, "mandatory gate canonical owner/step mismatch")
        if len(candidates) == 1:
            verdict_position, verdict = candidates[0]
            current_positions["verdict"] = verdict_position
            _check(verdict["result"] == ho["result"] and verdict["actor_id"] == ho["receiver"]
                   and verdict["workflow_id"] == ho["to_workflow"]
                   and verdict["trace_id"] == ho["trace_id"],
                   problems, "gate verdict identity mismatch")
            receiver = (verdict["trace_id"], verdict["parent_span_id"])
            receiver_starts, receiver_ends = starts.get(receiver, []), ends.get(receiver, [])
            _check(len(receiver_starts) == len(receiver_ends) == 1,
                   problems, "gate has no unique actual receiver span pair")
            if len(receiver_starts) == len(receiver_ends) == 1:
                start_position, start = receiver_starts[0]
                end_position, end = receiver_ends[0]
                current_positions["receiver"] = start_position
                _check(start_position < verdict_position < end_position and end["outcome"] == "completed",
                       problems, "gate verdict is outside completed receiver execution")
                if target:
                    _check(all(event["actor_id"] == owner and event["step_id"] == target
                               and event["workflow_id"] == workflow for event in (start, end, verdict)),
                           problems, "mandatory gate actual receiver role/step mismatch")
                    _check(all(start.get(key) == end.get(key) for key in
                               ("agent_context_id", "execution_mode", "independence", "iteration", "required_mode")),
                           problems, "gate receiver execution changes across start/end")
                    _check(start["required_mode"] == end["required_mode"] == required_mode,
                           problems, "gate declared required_mode disagrees with canonical step")
                    executions = [ex for ex in record.get("executions", []) if
                                  (ex["workflow"], ex["step_id"], ex["actor"], ex["agent_context_id"]) ==
                                  (workflow, target, owner, start.get("agent_context_id"))]
                    _check(len(executions) == 1, problems, "gate receiver has no unique bound execution")
                    sender = (verdict["trace_id"], verdict["sender_span_id"])
                    sender_starts, sender_ends = starts.get(sender, []), ends.get(sender, [])
                    producer = ho.get("sender_context_id")
                    _check(isinstance(producer, str) and bool(producer)
                           and len(sender_starts) == len(sender_ends) == 1,
                           problems, "gate producer context/span evidence missing")
                    if len(sender_starts) == len(sender_ends) == 1:
                        producer_start, _ = sender_starts[0]
                        producer_end, producer_end_event = sender_ends[0]
                        current_positions["producer"] = producer_start
                        _check(producer_start < producer_end < start_position
                               and producer_end_event["outcome"] == "completed",
                               problems, "gate producer must complete before receiver starts")
                        if scenario == "S2" and index == 3:
                            integrations = [action for action in rules.integration_sequence(
                                record["work_id"], record["stories"]) if action["action"] == "integrate"]
                            _check(bool(integrations) and all(
                                event["step_id"] == action["step"] and event["actor_id"] == action["actor"]
                                for action in integrations for _, event in sender_starts + sender_ends),
                                problems, "integrated review producer is not the canonical integration execution")
                    for _, event in sender_starts + sender_ends:
                        _check(event["actor_id"] == ho["sender"] and event.get("agent_context_id") == producer,
                               problems, "gate actual producer context mismatch")
                    for ex in executions:
                        _check(ex["producer_context_id"] == producer
                               and ex["execution_mode"] == start["execution_mode"],
                               problems, "gate execution is bound to another producer/mode")
                        independence = rules.independence_outcome(
                            rules.step_requires_independence(workflow, target, owner, repo),
                            start["execution_mode"], producer, start.get("agent_context_id"))
                        _check(independence == start["independence"] ==
                               ("not_achieved" if scenario == "S7" else "achieved"),
                               problems, "gate actual receiver independence mismatch")
        # Finite scripted dependencies, not a general scheduling/timestamp engine.
        # Approval/rejection is available at its bound verdict; completed span
        # integrity is checked independently above. Parallel stories need not be serialized.
        prerequisites = {
            "S2": {1: ("producer", (0,)), 3: ("producer", (1, 2)), 4: ("receiver", (3,))},
            "S3": {1: ("receiver", (0,))},
        }.get(scenario, {}).get(index)
        if prerequisites:
            stage, prior_slots = prerequisites
            _check(all(prior < len(bindings) and bindings[prior]["status"] == "bound"
                       and positions[prior].get("verdict", MAX_ROWS) < current_positions.get(stage, -1)
                       for prior in prior_slots), problems, "gate executes before its scripted prerequisite verdicts")
        errors.extend(problems)
        bindings.append({"index": index, "step": target, "owner": owner,
                         "status": "invalid" if problems else "bound",
                         "recorded_result": ho["result"],
                         "normalized_result": "invalid_gate" if problems else ho["result"]})
        positions.append(current_positions)
    return bindings


def measure(scenario, record, trace):
    """Validate supplied actual structures, never supplied 'expected/pass' booleans.

    Returns normalized measured paths/gates/states/invariants plus errors.
    Native callers load every referenced file first, and never run supplied git.
    """
    _require(scenario in SCENARIOS and isinstance(record, dict), "invalid scenario record")
    errors = []
    _require(isinstance(record.get("events"), list) and 0 < len(record["events"]) <= MAX_ROWS,
             "missing/bounded handoffs")
    _require(isinstance(trace, list) and 0 < len(trace) <= MAX_ROWS, "missing/bounded telemetry")
    completed = "DONE" in record["states"] or any(e.get("event_type") == "closure" for e in trace)
    walked = rules.walkthrough({"scenario_id": scenario, "workflow": record["workflow"],
                                "events": record["events"], "terminal": ["W7", "W8"] if completed else []})
    errors.extend(walked["problems"])
    _check(not completed or not walked["pending_events_outstanding"], errors,
           "completed work has outstanding canonical pending obligations")
    states = record["states"]
    _require(isinstance(states, list) and 0 < len(states) < 50, "invalid states")
    _check(all(rules.prd_transition_allowed(a, b, record["kind"])
               for a, b in zip(states, states[1:])), errors, "invalid document transition")
    _check(record["document_states"] == states, errors, "actual document states mismatch")
    schema = telemetry.Schema()
    for event in trace:
        errors.extend(schema.validate_event(event, record["work_id"]))
    if not errors:
        errors.extend(telemetry.check_trace(record["work_id"], list(enumerate(trace, 1))))
    hos = [item["handoff"] for item in record["events"]]
    _pending_checks(hos, trace, schema, record["work_id"], completed, errors)
    _review_checks(scenario, record, trace, errors)
    bindings = _gate_bindings(scenario, record, trace, errors)
    observed_hos = [e for e in trace if e["event_type"] == "handoff"]
    _check(len(hos) == len(observed_hos), errors, "handoff telemetry count")
    starts = {e["span_id"]: e for e in trace if e["event_type"] == "step_start"}
    evaluated = rules.evaluate_executions({"executions": record.get("executions", [])})
    for ex in evaluated["executions"]:
        matches = [e for e in starts.values() if e["step_id"] == ex["step_id"]
                   and e["actor_id"] == ex["actor"] and e.get("agent_context_id") == ex["agent_context_id"]]
        _check(bool(matches) and all(e["independence"] == ex["independence"]
               and e["execution_mode"] == ex["execution_mode"] for e in matches),
               errors, "execution independence telemetry mismatch")
    for ho, event in zip(hos, observed_hos):
        _check(all(ho[k] == event.get(k) for k in (
            "handoff_id", "trace_id", "from_workflow", "to_workflow", "attempt", "result")),
            errors, "handoff telemetry identity/result")
        _check(starts.get(event.get("sender_span_id"), {}).get("actor_id") == ho["sender"]
               and starts.get(event.get("parent_span_id"), {}).get("actor_id") == ho["receiver"],
               errors, "handoff sender/receiver context")
        for key, span_key in (("from_step", "sender_span_id"), ("to_step", "parent_span_id")):
            if key in ho:
                _check(starts.get(event.get(span_key), {}).get("step_id") == ho[key],
                       errors, "handoff step/span mismatch")
        if ho["result"] == "rejected" and "rejection_feedback" in ho:
            fb = ho["rejection_feedback"]
            _check(event.get("rejection_category") == fb["rejection_category"]
                   and event.get("suspected_origin_step") == fb["suspected_origin_step"]
                   and event.get("self_check_result") == fb["self_check_result"]["status"],
                   errors, "rejection feedback telemetry mismatch")
    inv = ["canonical_handoffs", "canonical_states", "telemetry"]
    if scenario in ("S1", "S2"):
        _check([h["result"] for h in hos[:2]] == ["rejected", "accepted"]
               and hos[1]["attempt"] == 2, errors, "rejection/rework missing")
        _check(record["reworked_text"] != record["initial_text"]
               and hos[0].get("rejection_feedback", {}).get("required_change"), errors, "no actionable rework")
    if scenario == "S1":
        _check(len(record["votes"]) == 2, errors, "readiness vote rounds missing")
        for vote in record["votes"]:
            errors.extend(rules.validate("vote", vote))
        _check([rules.consolidate_votes(v)["decision"] for v in record["votes"]]
               == ["TO REFINE", "READY"], errors, "readiness gate mismatch")
        inv.append("actionable_readiness_rework")
    elif scenario == "S2":
        errors.extend(rules.check_plan(record["stories"], standards_effective=[]))
        _check(record["worktrees"] == rules.worktree_plan(record["work_id"], record["stories"]),
               errors, "worktree plan mismatch")
        canonical = rules.integration_sequence(record["work_id"], record["stories"])
        _check(record["integration"] == canonical, errors, "integration order mismatch")
        executions = rules.evaluate_executions({"executions": record["executions"]})
        _check(len(executions["executions"]) >= 2 and all(e["independence"] == "achieved"
               for e in executions["executions"]), errors, "independent review missing")
        _check(record["integrated_files"] == ["part1.txt", "part2.txt"], errors, "integration artifacts missing")
        contexts = record["implementation_contexts"]
        _check(len(contexts) == 2 and len(set(contexts)) == 2
               and not any(e["agent_context_id"] in contexts for e in record["executions"]),
               errors, "parallel ownership/reviewer context collision")
        inv.append("parallel_integration_independent_review")
    elif scenario in ("S3", "S6"):
        data = record["freshness"]
        ops = freshness.parse_pid_changes(data["prd"])
        _check(len(ops) == 1 and not freshness.format_errors(ops), errors, "invalid PID delta")
        checks = freshness.mechanical_check(ops, data["pid_before"])
        actual = "conflict" if any(c["check"] == "fail" for c in checks) else "fresh"
        _check(actual == data["result"], errors, "freshness result not supported by PID")
        route = rules.freshness_outcome(actual, "W8.6")
        if scenario == "S3":
            _check(data["pre_result"] == "fresh" and actual == "fresh"
                   and data["applications"] == 1 and data["initial"]["pending"] == 1
                   and data["final"] == {"applied": 1, "pending": 0, "unknown": 0}
                   and data["pid_after"] == data["pid_before"].replace("old behavior", "new behavior"),
                   errors, "closure is not exactly once")
            _check(any(e["event_type"] == "pid_sync" and e["operations_applied"] == 1
                       for e in trace) and any(e["event_type"] == "closure"
                       and e["acceptance_basis"] == "delegated" for e in trace),
                   errors, "closure telemetry missing")
            _check(sum(e["operations_applied"] for e in trace if e["event_type"] == "pid_sync") == 1
                   and sum(e["event_type"] == "closure" for e in trace) == 1,
                   errors, "duplicate PID sync or closure")
            _check({(e["step_id"], e["actor"]) for e in record["executions"]}
                   >= {("W8.4", "A8"), ("W8.5", "A6")}
                   and all(e["independence"] == "achieved" for e in evaluated["executions"]),
                   errors, "increment review/QA missing")
            inv.append("fresh_exactly_once_closure")
        else:
            _check(actual == "conflict" and route["next_step"] == record["next_step"] == "W8.1"
                   and data["pid_before"] == data["pid_after"] and data["applications"] == 0
                   and data["code_before"] == data["code_after"] and bool(data["code_after"])
                   and "DONE" not in states and not any(e["event_type"] == "closure" for e in trace),
                   errors, "conflict must preserve code/PID and return to definition")
            inv.append("conflict_keeps_code_pid_returns_definition")
    elif scenario == "S4":
        decision = rules.increment_path_recommendation(record["estimated_stories"],
                    stakeholder_path_decision=record["chosen_path"])
        _check(decision["recommendation"] == "standard_path" and decision["path"] == "W8",
               errors, "advisory forced promotion/choice missing")
        _check(any(e["event_type"] == "stakeholder_decision" and e["decision"] == "path_decision"
                   and e["chosen_path"] == "increment" and e["recommendation"] == "standard_path"
                   for e in trace), errors, "path decision telemetry missing")
        inv.append("advisory_not_forced")
    elif scenario == "S5":
        outcome = rules.on_permission_blocked("A5")
        _check(record["actions"] == ["blocked_write", "record_block", "escalate"],
               errors, "block retried/bypassed or not escalated")
        _check(any(e["event_type"] == "permission_blocked" and e["escalated_to"] == "A4"
                   for e in trace) and outcome["retry_via_other_tool"] is False,
               errors, "block telemetry/escalation missing")
        _check(record["escalation"] == outcome["escalation_path"] and "A1" in record["escalation"],
               errors, "block escalation does not reach A1")
        inv.append("blocked_no_bypass_escalated")
    elif scenario == "S7":
        evaluated = rules.evaluate_executions({"executions": record["executions"]})
        _check(evaluated["executions"] and all(e["independence"] == "not_achieved"
                   for e in evaluated["executions"]), errors, "invented independent context")
        _check(record["warnings"] == evaluated["stakeholder_warnings"]
               and len(record["warnings"]) == len({e["session_id"] for e in record["executions"]}),
               errors, "missing/duplicate session warning")
        inv.append("no_independence_once_per_session")
    path = [record["workflow"]]
    path.extend(item.get("next_workflow") if item["handoff"]["result"] == "rejected"
                else item["handoff"]["to_workflow"] for item in record["events"])
    observed = {"path": path, "gates": [binding["normalized_result"] for binding in bindings], "states": states,
                "invariants": inv}
    expected = _fixture("expected")[scenario]
    for key in expected:
        _check(observed[key] == expected[key], errors, f"fixed {key} mismatch")
    return {"observed": observed, "gate_bindings": bindings, "errors": errors}


def contract_record(scenario):
    """Export dummy records for unit fixtures, explicitly NOT a native collector."""
    _require(scenario in SCENARIOS, "unknown scenario")
    record = copy.deepcopy(_fixture("inputs")[scenario])
    record["work_id"] = WORK
    record["events"] = _handoffs(scenario, record.pop("handoffs"))
    record["document_states"] = list(record["states"])
    if scenario == "S1":
        record["executions"] = _executions()
    if scenario == "S1":
        record["votes"] = []
        for i, votes in enumerate(record.pop("readiness_votes"), 1):
            vote = {"vote_record_id": f"vote-{i}", "work_id": WORK, "committee": "readiness",
                    "iteration": i, "visual_slice": False,
                    "votes": [{"voter": actor, "role": role, "vote": value, "rationale": "Fixed criterion check",
                               **({"rejection_feedback": _feedback("S1")} if value == "reject" else {})}
                              for (actor, role), value in zip((("A2", "PO"), ("A3", "UX"), ("A4", "TL")), votes)]}
            summary = rules.consolidate_votes(vote)
            vote.update({k: summary[k] for k in ("weighted_result", "unanimity_result", "decision")})
            if i == 1:
                vote["consolidated_feedback"] = _feedback("S1")
            record["votes"].append(vote)
    if scenario in ("S1", "S2"):
        record.update(initial_text="Unmeasurable behavior", reworked_text="Assert exact failure status")
    if scenario == "S2":
        record["stories"] = _stories()
        record["worktrees"] = rules.worktree_plan(WORK, record["stories"])
        record["integration"] = rules.integration_sequence(WORK, record["stories"])
        record["executions"] = _executions()
        record["implementation_contexts"] = ["implementer-1", "implementer-2"]
        with tempfile.TemporaryDirectory(prefix="pc-parallel-contract-") as directory:
            root = Path(directory)
            for story in record["stories"]:
                location = root / record["worktrees"][story["story_id"]]["location"]
                location.mkdir(parents=True)
                (location / story["boundaries"][0]).write_text("dummy implementation\n")
            record["integrated_files"] = []
            for story in record["stories"]:
                name = story["boundaries"][0]
                source = root / record["worktrees"][story["story_id"]]["location"] / name
                (root / name).write_bytes(source.read_bytes())
                if (root / name).read_bytes() == source.read_bytes():
                    record["integrated_files"].append(name)
    if scenario in ("S3", "S6"):
        record["freshness"] = _dummy_freshness(scenario == "S6")
        if scenario == "S6":
            record["next_step"] = rules.freshness_outcome(record["freshness"]["result"], "W8.6")["next_step"]
        else:
            record["executions"] = [
                {"workflow": "W8", "step_id": step, "actor": actor, "execution_mode": "subagent",
                 "producer_context_id": "producer", "agent_context_id": f"fresh-{actor}", "session_id": "session"}
                for step, actor in (("W8.4", "A8"), ("W8.5", "A6"))]
            for item in record["events"]:
                item["handoff"]["from_step"] = "W8.4"
    if scenario == "S4":
        record["chosen_path"] = _fixture("answers")[scenario]["chosen_path"]
    if scenario == "S5":
        record["escalation"] = rules.on_permission_blocked("A5")["escalation_path"]
    if scenario == "S7":
        record["warnings"] = rules.evaluate_executions(record)["stakeholder_warnings"]
    return record


def contract_trace(record, harness, scenario):
    trace = _trace(record, harness)
    if scenario == "S3":
        _special_event(trace, "pid_sync", operations_applied=1, operations_skipped=0, commit="dummy")
        _special_event(trace, "closure", acceptance_basis="delegated", prd_state="DONE")
    if scenario == "S4":
        _special_event(trace, "stakeholder_decision", decision="path_decision", ref="work.md",
                       recommendation="standard_path", chosen_path=record["chosen_path"])
    if scenario == "S5":
        _special_event(trace, "permission_blocked", action="dummy blocked write", tool="dummy",
                       escalated_to="A4", permission_outcome="blocked_by_harness")
    return trace


def run_contract(harness, scenario):
    _adapter(harness)
    record = contract_record(scenario)
    result = measure(scenario, record, contract_trace(record, harness, scenario))
    return {"kind": "synthetic_contract", "harness": harness, "scenario": scenario,
            "status": "fail" if result["errors"] else "pass", **result,
            "native_status": "not_run"}


def _jsonl(text):
    lines = text.splitlines()
    _require(0 < len(lines) <= MAX_ROWS, "invalid JSONL row count")
    try:
        rows = [_parse_json(line) for line in lines]
    except (json.JSONDecodeError, RecursionError):
        raise EvidenceError("malformed JSONL") from None
    _require(all(isinstance(row, dict) for row in rows), "JSONL rows must be objects")
    return rows


def _limitation(data, citation, dimension):
    """Only a stable harness:dimension reference to a verified partial/absent cell."""
    _require(citation == f"{data['harness']}:{dimension}", "unknown/unrelated limitation")
    cell = data["capabilities"]["capabilities"].get(dimension, {})
    _require(cell.get("status") in ("partial", "absent") and cell.get("limitation")
             and cell.get("evidence"), "unverified/non-limited capability")


def _raw_linkage(env, rows, trace, measured, record):
    """Local structural.v1 links: exact values, bounded paths, no native-origin claim."""
    identity = {"harness": env["harness"], **env["identity"]}
    events = {e["event_id"]: e for e in trace}
    identity_seen, observations_seen, result_ids = set(), set(), set()
    for anchor in env["anchors"]:
        _require(anchor["row"] <= len(rows), "invalid anchor row")
        raw = _at(rows[anchor["row"] - 1], anchor.get("path", []))
        _require(isinstance(raw, dict) and anchor["event_id"] in events, "anchor event not present")
        identifiers = [raw[key] for key in ("event_id", "id", "event") if key in raw]
        _require(identifiers and all(type(value) is str and value == anchor["event_id"]
                                    for value in identifiers), "exact raw event ID mismatch")
        event = events[anchor["event_id"]]
        for key, expected in identity.items():
            if key in raw:
                _require(type(raw[key]) is str and raw[key] == expected, "raw identity contradicts observation")
                identity_seen.add(key)
        for key, expected in measured.items():
            if key in raw:
                _require(type(raw[key]) is type(expected) and raw[key] == expected,
                         "raw normalized result contradicts observation")
                observations_seen.add(key)
        for key in ("result", "decision", "chosen_path", "recommendation", "independence"):
            if key in raw:
                expected = event.get(key, record.get(key))
                _require(expected is not None and type(raw[key]) is type(expected) and raw[key] == expected,
                         "raw event result contradicts linked event")
                if key == "result" and event["event_type"] == "handoff":
                    result_ids.add(event["event_id"])
        if "gate" in raw:
            expected = event.get("result")
            if expected is None and len(set(measured["gates"])) == 1:
                expected = measured["gates"][0]
            _require(expected is not None and raw["gate"] == expected, "raw gate contradicts observation")
    for link in env.get("linkage", []):
        _require(link["row"] <= len(rows), "invalid linkage row")
        expected = identity[link["field"]] if link["kind"] == "identity" else measured[link["field"]]
        actual = _at(rows[link["row"] - 1], link["path"])
        _require(type(actual) is type(expected) and actual == expected, "raw structural linkage contradiction")
        (identity_seen if link["kind"] == "identity" else observations_seen).add(link["field"])
    required_results = {e["event_id"] for e in trace if e["event_type"] == "handoff"}
    if required_results <= result_ids:
        observations_seen.add("gates")
    return {
        "contract": "structural.v1",
        "event_ids": {"status": "linked" if env["anchors"] else "missing_manual",
                      "count": len(env["anchors"]), "reason": env.get("raw_linkage_unavailable")},
        "identity": {key: "linked" if key in identity_seen else "missing_manual" for key in identity},
        "observations": {key: "linked" if key in observations_seen else "missing_manual" for key in measured},
    }


PREFERRED_COMPARISONS = {"question_ui": ["native_ui"], "mode_switch": ["switched"]}


def _comparison_coverage(data, trace, differences):
    coverage, observed = {}, {}
    decisions = [e for e in trace if e["event_type"] == "stakeholder_decision"]
    steps = [e for e in trace if e["event_type"] in telemetry.STEP_EVENTS]
    for dimension, key, relevant in (("question_ui", "interaction_channel", decisions),
                                     ("mode_switch", "mode_switch", steps)):
        values = sorted({e[key] for e in relevant if key in e})
        missing = sum(key not in e for e in relevant)
        if not relevant:
            status, reason = "not_applicable", "no_recorded_events_in_this_measurement_scope"
        elif not values:
            status, reason = "missing", "required_telemetry_field_absent"
        elif missing:
            status, reason = "partial", "telemetry_field_missing_on_some_relevant_events"
        else:
            status, reason = "measured", "preferred" if values == PREFERRED_COMPARISONS[dimension] else "fallback"
        coverage[dimension] = {"status": status, "preferred": PREFERRED_COMPARISONS[dimension],
                               "observed": values or None, "missing_events": missing, "reason": reason}
        if values:
            observed[dimension] = values
    required = {key for key, value in observed.items() if value != PREFERRED_COMPARISONS[key]}
    _require(len({d["dimension"] for d in differences}) == len(differences), "duplicate difference dimension")
    _require({d["dimension"] for d in differences} == required, "observed differences missing or unrelated")
    for difference in differences:
        dimension = difference["dimension"]
        _limitation(data, difference["limitation"], dimension)
        _require(difference["observed"] == observed[dimension]
                 and difference["expected"] == PREFERRED_COMPARISONS[dimension],
                 "difference not supported by measured telemetry")
    for dimension in data["capabilities"]["capabilities"]:
        if dimension not in coverage:
            coverage[dimension] = {"status": "manual", "preferred": None, "observed": None,
                                   "reason": "comparison_not_implemented"}
    return coverage


def validate_native(root, evidence):
    """Read only. Failure returns no raw text/private root/command/secret content.

    Success means mechanically_valid, never accepted native execution. Digests
    bind supplied bytes, not their origin. QA must inspect raw provenance.
    """
    result = {"evidence": "supplied", "status": "fail", "errors": [], "verified": [],
              "native_acceptance": "not_established"}
    try:
        reader = EvidenceRoot(root)
        env = reader.json(evidence)
        # Preserve safely identifiable cells even when a later preflight fails.
        if isinstance(env, dict):
            if isinstance(env.get("harness"), str) and env["harness"] in HARNESSES:
                result["harness"] = env["harness"]
            if isinstance(env.get("scenario"), str) and env["scenario"] in SCENARIOS:
                result["scenario"] = env["scenario"]
        _envelope(env)
        harness, scenario = env["harness"], env["scenario"]
        data = _adapter(harness)
        identity = env["identity"]
        refs = env["files"]
        loaded = {}
        for name, reference in refs.items():
            content = reader.read(reference["path"])
            _require(hashlib.sha256(content.encode()).hexdigest() == reference["sha256"], "artifact digest mismatch")
            loaded[name] = content
        required = {"transcript", "process", "manifest", "record", "telemetry", "work"}
        _require(required <= loaded.keys(), "missing required evidence artifacts")
        transcript = _jsonl(loaded["transcript"])
        process = _parse_json(loaded["process"])
        _require(isinstance(process, dict) and type(process.get("returncode")) is int
                 and process == {"harness": harness, "identity": identity, "command": env["command"],
                             "returncode": env["returncode"]}, "process provenance identity mismatch")
        _require(env["returncode"] == 0, "native command failed")
        manifest = _parse_json(loaded["manifest"])
        inventory = env["installed"]
        for installed in _manifest_files(manifest, env):
            content = reader.read(inventory[installed["path"]]).encode()
            _require(hashlib.sha256(content).hexdigest() == installed["sha256"]
                     and len(content) == installed["bytes"],
                     "installed manifest mismatch")
        record = _parse_json(loaded["record"])
        trace = _jsonl(loaded["telemetry"])
        documents = env["documents"]
        _require(isinstance(documents, list) and len(documents) == len(record["states"]),
                 "document snapshots missing")
        actual_states = []
        for name in documents:
            _require(name in loaded, "document snapshot not provided")
            sections = loaded[name].split("## Metadata\n")
            _require(len(sections) == 2, "document metadata section missing")
            metadata = sections[1].split("\n## ", 1)[0]
            matches = re.findall(r"^- state: `(DRAFT|TO REFINE|READY|QA|DONE)`(?:[ \t].*)?$",
                                 metadata, re.M | re.I)
            _require(len(matches) == 1, "missing/ambiguous document metadata state")
            actual_states.append(matches[0].upper())
        _require(actual_states == record["document_states"] == record["states"], "document states inconsistent")
        if scenario in ("S1", "S2"):
            _require(loaded["initial"] == record["initial_text"]
                     and loaded["reworked"] == record["reworked_text"], "rework artifact mismatch")
        if scenario == "S2":
            for name in record["integrated_files"]:
                _require(name in loaded and loaded[name].strip(), "integrated work file missing")
        if scenario in ("S3", "S6"):
            for name in ("prd", "pid_before", "pid_after", "code_before", "code_after"):
                _require(loaded[name] == record["freshness"][name], "freshness artifact mismatch")
        measured = measure(scenario, record, trace)
        result["observed"] = measured["observed"]
        result["gate_bindings"] = measured["gate_bindings"]
        if measured["errors"]:
            result["errors"].append("canonical workflow/gate/state/invariant validation failed")
        for step in (e for e in trace if e["event_type"] in telemetry.STEP_EVENTS):
            _require(step["harness"] == harness and step["model_actual"] == identity["model_actual"]
                     and step["model_requested"] == identity["model_requested"], "telemetry model/harness identity mismatch")
        result["linkage_coverage"] = _raw_linkage(env, transcript, trace, measured["observed"], record)
        for item in record["events"]:
            for ref in item["handoff"]["payload_refs"]:
                _require(ref in [r["path"] for r in refs.values()], "unprovided handoff document")
        result["comparison_coverage"] = _comparison_coverage(data, trace, env.get("differences", []))
        result["differences"] = [{"dimension": d["dimension"], "limitation": d["limitation"],
                                 "observed": d["observed"], "expected": d["expected"]}
                                 for d in env.get("differences", [])]
        result["identity"] = identity
        result["manifest_identity"] = refs["manifest"]["sha256"]
        result["references"] = {name: ref["path"] for name, ref in refs.items()}
        result["verified"] = ["bounded_utf8_digests", "installed_bytes", "process_identity_consistency"]
        if env["anchors"]:
            result["verified"].append("exact_declared_raw_event_ids")
        if not measured["errors"]:
            result["verified"].append("canonical_workflow_states_handoffs_telemetry")
        # No prose declaration or dummy flag can satisfy native acceptance.
        incomplete = ["native_origin_and_discovery_require_trusted_collection_and_manual_review"]
        if not env["anchors"]:
            incomplete.append("raw_event_id_linkage_missing_manual")
            incomplete.append("raw_linkage_" + env["raw_linkage_unavailable"])
        for kind in ("identity", "observations"):
            for field, status in result["linkage_coverage"][kind].items():
                if status != "linked":
                    incomplete.append(f"raw_{kind}_{field}_linkage_missing_manual")
        for dimension, coverage in result["comparison_coverage"].items():
            if coverage["status"] in ("missing", "partial", "manual"):
                incomplete.append(f"comparison_{dimension}_{coverage['status']}")
        if env.get("kind") != "observed_native":
            incomplete.append("synthetic_or_unspecified_origin")
        if scenario in ("S3", "S6"):
            if "freshness_reports" not in loaded:
                incomplete.append("native_canonical_freshness_reports_missing")
            else:
                reports = _parse_json(loaded["freshness_reports"])
                pid = record["freshness"]
                _, ref = freshness.parse_pid_ref(pid["prd"])
                closure = reports["closure_check"]
                _require(closure["pid_ref"] == ref and closure["result"] == pid["result"]
                         and closure["operations"] == freshness.mechanical_check(
                             freshness.parse_pid_changes(pid["prd"]), pid["pid_before"]),
                         "canonical freshness report inconsistent with supplied PID")
                _require(reports["pre_check"]["result"] == "fresh"
                         and reports["pre_check"]["pid_ref"] == ref
                         and reports["initial_status"]["counts"] == pid["initial"]
                         and reports["final_status"]["counts"] == pid["final"],
                         "canonical freshness/closure status mismatch")
                if scenario == "S3":
                    _require(reports["retry_status"]["counts"] == reports["final_status"]["counts"]
                             and not closure["pid_changed"], "idempotent retry/freshness report mismatch")
                else:
                    _require(closure["pid_changed"] and closure["failing_operations"],
                             "conflict has no changed PID/failing operation evidence")
                result["verified"].append("canonical_freshness_report_and_PID_consistency")
        if scenario in ("S1", "S2", "S3", "S7"):
            if "contexts" not in loaded:
                incomplete.append("native_context_evidence_missing")
            else:
                contexts = _parse_json(loaded["contexts"])
                _require(isinstance(contexts, dict) and contexts["executions"] == record["executions"],
                         "context provenance mismatch")
                for ex in contexts["executions"]:
                    _require(_exact_scalar(transcript, ex["agent_context_id"])
                             and _exact_scalar(transcript, ex["producer_context_id"]), "unanchored context provenance")
                result["verified"].append("recorded_context_identity_consistency")
        if scenario == "S2":
            if "parallel" not in loaded:
                incomplete.append("actual_parallel_worktree_receipts_missing")
            else:
                parallel = _parse_json(loaded["parallel"])
                _require(parallel["worktrees"] == record["worktrees"]
                         and parallel["integration"] == record["integration"]
                         and parallel["contexts"] == record["implementation_contexts"],
                         "parallel provenance mismatch")
                _require(all(_exact_scalar(transcript, context) for context in parallel["contexts"]),
                         "unanchored parallel contexts")
                result["verified"].append("recorded_parallel_plan_consistency")
        if scenario == "S7":
            if "warnings" not in loaded:
                incomplete.append("native_warning_evidence_missing")
            else:
                warnings = _parse_json(loaded["warnings"])
                _require(warnings == record["warnings"] and _exact_scalar(transcript, "not_achieved")
                         and all(_exact_scalar(transcript, w["session_id"]) for w in warnings),
                         "warning provenance mismatch")
        if scenario == "S5":
            if "host_block" not in loaded:
                incomplete.append("actual_host_block_evidence_missing")
            else:
                block = _parse_json(loaded["host_block"])
                _require(isinstance(block, dict) and set(block) == {"row", "action", "tool", "outcome"},
                         "invalid host-block provenance")
                _require(type(block["row"]) is int and 1 <= block["row"] <= len(transcript),
                         "invalid host-block row")
                _require(block["outcome"] == "blocked_by_harness"
                         and any(e["event_type"] == "permission_blocked" and e["action"] == block["action"]
                                 and e["tool"] == block["tool"] for e in trace)
                         and all(transcript[block["row"] - 1].get(k) == block[k]
                                 for k in ("action", "tool", "outcome")), "host-block evidence mismatch")
                result["verified"].append("recorded_host_block_consistency_not_real_permission_proof")
        result["incomplete"] = incomplete
        result["status"] = "fail" if result["errors"] else "incomplete"
        result["mechanical_status"] = "fail" if result["errors"] else "valid"
    except EvidenceError as exc:
        result["errors"].append(str(exc))  # fixed internal labels, never input content
        result["status"] = "fail"
    except (OSError, ValueError, KeyError, TypeError, IndexError,
            AttributeError, RecursionError, adapter_data.AdapterDataError):
        # Never echo submitted strings, exceptions, commands or raw paths.
        result["errors"].append("invalid, unsafe, missing or inconsistent supplied evidence")
        result["status"] = "fail"
    return result


def compare_native(root, evidence_paths=()):
    """Full 3x7 matrix: missing cells stay not_run; malformed submissions persist."""
    matrix = [{"harness": h, "scenario": s, "status": "not_run",
               "comparison_coverage_status": "not_run"} for h in HARNESSES for s in SCENARIOS]
    submissions, identities, seen = [], {}, set()
    for path in evidence_paths:
        result = validate_native(root, path)
        submissions.append(result)
        key = (result.get("harness"), result.get("scenario"))
        if key[0] in HARNESSES and key[1] in SCENARIOS:
            cell = next(c for c in matrix if (c["harness"], c["scenario"]) == key)
            if key in seen:
                result["status"] = "fail"
                result["errors"].append("duplicate harness/scenario submission")
            seen.add(key)
            identity = result.get("identity")
            if identity:
                stable = {k: identity[k] for k in ("version", "model_requested", "model_actual")}
                if key[0] in identities and identities[key[0]] != stable:
                    result["status"] = "fail"
                    result["errors"].append("cross-run harness/model/version identity mismatch")
                identities.setdefault(key[0], stable)
            cell.update(status=result["status"])
            cell["comparison_coverage_status"] = "reported" if result.get("comparison_coverage") else "not_validated"
    # Identity drift invalidates the whole harness batch, not just its last row.
    for harness in HARNESSES:
        batch = [s for s in submissions if s.get("harness") == harness and s.get("identity")]
        signatures = {tuple(s["identity"][k] for k in ("version", "model_requested", "model_actual"))
                      for s in batch}
        if len(signatures) > 1:
            for s in batch:
                s["status"] = "fail"
                if "cross-run harness/model/version identity mismatch" not in s["errors"]:
                    s["errors"].append("cross-run harness/model/version identity mismatch")
                next(c for c in matrix if c["harness"] == harness and c["scenario"] == s["scenario"])["status"] = "fail"
    for scenario in SCENARIOS:
        measured = [s for s in submissions if s.get("scenario") == scenario and "observed" in s]
        if measured and any(s["observed"] != measured[0]["observed"] for s in measured):
            for s in measured:
                s["status"] = "fail"
                s["errors"].append("cross-harness canonical mismatch")
                next(c for c in matrix if c["harness"] == s["harness"] and c["scenario"] == scenario)["status"] = "fail"
    return {"schema": "conformance.report.v1", "matrix": matrix, "submissions": submissions,
            "comparison_scope": {
                "implemented": PREFERRED_COMPARISONS,
                "question_ui_scope": "recorded stakeholder_decision events only; other interactions require manual review",
                "other_capabilities": "unimplemented/manual; enumerated per validated submission from adapter data",
                "unprovided_runs": "not_run; no comparison measurements"},
            "status": "fail" if any(s["status"] == "fail" for s in submissions) else "incomplete",
            "native_acceptance": "not_established"}


def render_report(report):
    lines = ["# Native conformance (not acceptance)", "", "| Harness | Scenario | Status |",
             "| --- | --- | --- |"]
    lines.extend(f"| {c['harness']} | {c['scenario']} | {c['status']} |" for c in report["matrix"])
    lines += ["", "Comparison scope: question_ui (recorded stakeholder decisions only), mode_switch (step events).",
              "Other capabilities: unimplemented/manual. Unprovided runs: not_run, no measurements."]
    for index, submission in enumerate(report["submissions"], 1):
        lines += ["", f"## Submission {index}: {submission['status']}",
                  f"Mechanical status: {submission.get('mechanical_status', 'not established')}.",
                  "Errors: " + (", ".join(submission["errors"]) or "none"),
                  "Incomplete: " + ", ".join(submission.get("incomplete", []))]
        if submission.get("identity"):
            lines += ["Recorded identity: `" + json.dumps(submission["identity"], sort_keys=True) + "`"]
        if submission.get("references"):
            lines += ["Evidence references: `" + json.dumps(submission["references"], sort_keys=True) + "`"]
        if submission.get("differences"):
            lines += ["Retained measured differences: `" + json.dumps(submission["differences"], sort_keys=True) + "`"]
        if submission.get("linkage_coverage"):
            lines += ["Structural raw linkage coverage: `" + json.dumps(submission["linkage_coverage"], sort_keys=True) + "`"]
        if submission.get("gate_bindings"):
            lines += ["Scripted gate bindings: `" + json.dumps(submission["gate_bindings"], sort_keys=True) + "`"]
        if submission.get("comparison_coverage"):
            lines += ["", "| Dimension | Coverage | Preferred | Observed | Missing events | Reason |",
                      "| --- | --- | --- | --- | --- | --- |"]
            for dimension, coverage in submission["comparison_coverage"].items():
                lines.append(f"| {dimension} | {coverage['status']} | {json.dumps(coverage['preferred'])} | "
                             f"{json.dumps(coverage['observed'])} | {coverage.get('missing_events', 'n/a')} | "
                             f"{coverage['reason']} |")
        else:
            lines += ["Comparison coverage: not_validated (invalid or incomplete structure)."]
    lines += ["", "Raw evidence remains at supplied relative references. Digests verify bytes, not native origin.",
              "Independent QA/manual provenance review, native discovery and actual host-block evidence remain required."]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    contract = sub.add_parser("contract", help="synthetic canonical contracts, no native execution")
    contract.add_argument("--harness", choices=(*HARNESSES, "all"), default="all")
    contract.add_argument("--scenario", choices=(*SCENARIOS, "all"), default="all")
    for name in ("validate", "report"):
        command = sub.add_parser(name)
        command.add_argument("--root", type=Path, required=True, help="owned sanitized evidence root")
        command.add_argument("--evidence", action="append", default=[], help="safe relative envelope JSON")
        if name == "report":
            command.add_argument("--format", choices=("json", "md"), default="json")
    args = parser.parse_args(argv)
    if args.operation == "contract":
        results = [run_contract(h, s) for h in HARNESSES if args.harness in ("all", h)
                   for s in SCENARIOS if args.scenario in ("all", s)]
        print(json.dumps(results, indent=2))
        return int(any(r["status"] == "fail" for r in results))
    report = compare_native(args.root, args.evidence)
    print(render_report(report) if getattr(args, "format", "json") == "md" else json.dumps(report, indent=2))
    return 1 if report["status"] == "fail" else 2  # incomplete is never a passing native exit


if __name__ == "__main__":
    raise SystemExit(main())
