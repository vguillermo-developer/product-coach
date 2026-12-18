#!/usr/bin/env python3
"""Telemetry record, validation, and reports for Product Coach v4.

Implements PRD-product-coach-v4-observability-01 (OBS-001..OBS-014) over
`core/schemas/telemetry_event.v1.yaml`:
- `record`: validate one event (or a JSON list of events), assign `event_id`
  (uuid4 hex) and `ts` (UTC ISO 8601) when missing, set `write_path=record`, and
  append complete lines to `.productcoach/telemetry/<work-id>/events.jsonl` under
  an exclusive lock (`fcntl.flock`; a lock file where `fcntl` is unavailable);
- `validate`: schema and enums, span tree, rejected handoffs with complete
  feedback, duplicate `event_id`s, and detectable losses (unclosed steps, handoffs
  without sender or receiver span, announced `pending_events` never persisted);
  direct writes (`write_path=direct`) are validated the same way;
- `report`: deterministic process-quality, token, Increment (`W8`), mode,
  execution, model-profile, and efficacy metrics, as JSON or Markdown with
  `Name (code)` labels.

It never calls a model. Python standard library only.

Usage:
  python3 tools/telemetry.py record --work-id ID --event JSON [--root DIR]
  python3 tools/telemetry.py validate [--work-id ID | --all] [--root DIR]
  python3 tools/telemetry.py report [--work-id ID | --all] [--by step|actor|workflow|harness|model|profile]
                                    [--format md|json] [--root DIR]
`--work-id` is a PRD id or the reserved value `kickoff` (Project Kick-off, W0; PRD-product-coach-v4-project-kickoff-01).
`--root` is the target project root (default: the current directory); the schema
and display names are read from the Product Coach skill root (the parent of this
`tools/` directory). `--event -` reads the JSON from stdin. Exit code: 0 on
success, 1 on invalid events or validation errors, 2 on usage errors.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import statistics
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from workflow_rules import Repo, step_requires_independence  # noqa: E402
from yaml_subset import load_frontmatter  # noqa: E402

try:
    import fcntl
except ImportError:  # pragma: no cover - platforms without fcntl (e.g. Windows)
    fcntl = None

TELEMETRY_DIR = Path(".productcoach/telemetry")
EVENTS_FILE = "events.jsonl"
SCHEMA_ID = "telemetry_event.v1"
STEP_EVENTS = ("step_start", "step_end")
GROUP_BY = {"step": "step_id", "actor": "actor_id", "workflow": "workflow_id", "harness": "harness",
            "model": "model_actual", "profile": "model_profile"}
TOKEN_SOURCES = ("native", "estimated", "unavailable")
INDEPENDENT_ACTORS = ("A7", "A8")
# Gate-filtering signal: a gate that receives handoffs, rarely rejects, and lets problems escape.
LOW_REJECTION_RATE = 0.10
HIGH_ESCAPE_RATE = 0.25
LOCK_TIMEOUT_S = 30.0
STALE_LOCK_S = 60.0
LIMIT_ROW_RE = re.compile(r"^\| `(MAX_[A-Z_]+)` \| (\d+) \|([^|]*)\|", re.M)


class UsageError(Exception):
    """Invalid command-line input."""


# ---------------------------------------------------------------- schema

class Schema:
    """telemetry_event.v1 field specs plus the vocabularies it refers to."""

    def __init__(self, skill_root: Path = SKILL_ROOT) -> None:
        repo = Repo(skill_root)
        self.repo = repo
        data = repo.schema("telemetry_event")
        self.common: dict = data["fields"]
        self.required: list = data["required_keys"]
        self.step_required: list = data["step_required_keys"]
        self.event_types: dict = data["event_types"]
        self.rejection_categories = repo.schema("rejection_feedback")["fields"]["rejection_category"]["values"]
        modes = repo.modes
        scopes = [s for s in modes.get("write_scopes", []) if s != "none"]
        self.modes = [m for m in modes.get("modes", []) if m != "agent"] + [f"agent({s})" for s in scopes]
        self.limits = set(repo.limits)
        self.work_id_re = re.compile(self.common["work_id"]["pattern"])

    def spec(self, event_type: str, key: str) -> dict | None:
        own = (self.event_types.get(event_type) or {}).get("fields") or {}
        return own.get(key) or self.common.get(key)

    def required_for(self, event_type: str) -> list[str]:
        keys = list(self.required)
        if event_type in STEP_EVENTS:
            keys += self.step_required
        return keys + list((self.event_types.get(event_type) or {}).get("required_keys") or [])

    def value_error(self, key: str, spec: dict, value) -> str | None:
        kind = spec.get("type")
        if kind == "string":
            if not isinstance(value, str) or not value.strip():
                return f"'{key}' must be a non-empty string"
            if spec.get("pattern") and not re.search(spec["pattern"], value):
                return f"'{key}' value '{value}' does not match {spec['pattern']}"
        elif kind == "enum":
            values = self.rejection_categories if spec.get("values_from") else spec.get("values", [])
            if value not in values:
                return f"'{key}' value {value!r} not in {values}"
        elif kind == "integer":
            if not isinstance(value, int) or isinstance(value, bool):
                return f"'{key}' must be an integer"
            if "min" in spec and value < spec["min"]:
                return f"'{key}' must be >= {spec['min']}"
        elif kind == "boolean":
            if not isinstance(value, bool):
                return f"'{key}' must be a boolean"
        elif kind == "list":
            item_type = {"string": str, "integer": int}.get(spec.get("items"), object)
            if not isinstance(value, list) or not all(isinstance(v, item_type) and not isinstance(v, bool)
                                                      for v in value):
                return f"'{key}' must be a list of {spec.get('items')}"
        elif kind == "mode":
            if value not in self.modes:
                return f"'{key}' value {value!r} not in {self.modes}"
        elif kind == "limit":
            if value not in self.limits:
                return f"'{key}' value {value!r} is not a limit of core/limits.md"
        return None

    def validate_event(self, event, work_id: str | None = None) -> list[str]:
        """Field-level rules TE-001..TE-004, TE-008, TE-009 (trace-level rules are in `check_trace`)."""
        if not isinstance(event, dict):
            return ["event must be a JSON object"]
        event_type = event.get("event_type")
        if event_type not in self.event_types:
            return [f"'event_type' value {event_type!r} not in {list(self.event_types)}"]
        errors = [f"missing required field '{key}'" for key in self.required_for(event_type) if key not in event]
        for key in sorted(event):
            spec = self.spec(event_type, key)
            if spec is None:
                errors.append(f"field '{key}' is not allowed in a {event_type} event")
                continue
            error = self.value_error(key, spec, event[key])
            if error:
                errors.append(error)
        if errors:
            return errors
        get = event.get
        if not get("step_id").startswith(get("workflow_id") + "."):
            errors.append(f"step_id {get('step_id')} does not belong to workflow_id {get('workflow_id')}")
        if work_id is not None and get("work_id") != work_id:
            errors.append(f"work_id {get('work_id')} does not match the work item {work_id}")
        if "model" in event and "model_actual" in event and get("model") != get("model_actual"):
            errors.append("model must equal model_actual")
        if get("independence") == "achieved" and get("execution_mode") != "subagent":
            errors.append("independence=achieved requires execution_mode=subagent")
        if get("independence") == "not_required" and step_requires_independence(
                get("workflow_id"), get("step_id"), get("actor_id"), self.repo):
            errors.append(f"{get('actor_id')} in {get('step_id')} requires independence; "
                          "record achieved or not_achieved")
        if "producer_context_ids" in event and step_requires_independence(
                get("workflow_id"), get("step_id"), get("actor_id"), self.repo):
            from workflow_rules import independence_outcome
            actual = independence_outcome(True, get("execution_mode"), reviewer_context_id=get("agent_context_id"),
                                          producer_context_ids=get("producer_context_ids"))
            if actual != get("independence"):
                errors.append("independence contradicts the declared producer contexts")
        if event_type not in STEP_EVENTS and "parent_span_id" not in event:
            errors.append(f"a {event_type} event needs parent_span_id (the step span it occurs in)")
        if event_type == "step_end":
            errors += self._token_errors(event)
        elif event_type == "handoff":
            if get("result") == "rejected":
                for key in ("rejection_category", "suspected_origin_step", "self_check_result"):
                    if key not in event:
                        errors.append(f"rejected handoff needs '{key}'")
                if get("feedback_complete") is not True:
                    errors.append("rejected handoff without complete feedback (feedback_complete must be true)")
            else:
                for key in ("rejection_category", "suspected_origin_step"):
                    if key in event:
                        errors.append(f"accepted handoff must not carry '{key}'")
        elif event_type == "attribution_reclassified":
            if ("handoff_id" in event) == ("escape_span_id" in event):
                errors.append("attribution_reclassified needs exactly one of handoff_id or escape_span_id")
        elif event_type == "stakeholder_decision":
            path_keys = [k for k in ("recommendation", "chosen_path") if k in event]
            if get("decision") == "path_decision" and len(path_keys) != 2:
                errors.append("path_decision needs recommendation and chosen_path")
            if get("decision") != "path_decision" and path_keys:
                errors.append("recommendation and chosen_path are only allowed on path_decision")
        return errors

    @staticmethod
    def _token_errors(event: dict) -> list[str]:
        source, counts = event["token_usage_source"], [k for k in ("prompt_tokens", "completion_tokens",
                                                                    "total_tokens") if k in event]
        if source == "unavailable":
            errors = [f"token_usage_source=unavailable must not carry {counts}"] if counts else []
            if "estimation_method" in event:
                errors.append("token_usage_source=unavailable must not carry estimation_method")
            return errors
        errors = []
        if "total_tokens" not in event:
            errors.append(f"token_usage_source={source} needs total_tokens (use unavailable, never 0)")
        if source == "estimated" and "estimation_method" not in event:
            errors.append("token_usage_source=estimated needs estimation_method (default char_div_4)")
        if source == "native" and "estimation_method" in event:
            errors.append("token_usage_source=native must not carry estimation_method")
        if len(counts) == 3 and event["prompt_tokens"] + event["completion_tokens"] != event["total_tokens"]:
            errors.append("total_tokens != prompt_tokens + completion_tokens")
        return errors


# ---------------------------------------------------------------- storage

def events_path(root: Path, work_id: str) -> Path:
    return root / TELEMETRY_DIR / work_id / EVENTS_FILE


def work_ids(root: Path) -> list[str]:
    base = root / TELEMETRY_DIR
    if not base.is_dir():
        return []
    return sorted(p.name for p in base.iterdir() if (p / EVENTS_FILE).is_file())


def read_lines(path: Path) -> list[tuple[int, object]]:
    """(line number, parsed event or the raw invalid text)."""
    rows = []
    if not path.is_file():
        return rows
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append((lineno, json.loads(line)))
        except json.JSONDecodeError:
            rows.append((lineno, _Invalid(line)))
    return rows


class _Invalid(str):
    """Marker for a line that is not valid JSON (for example a truncated write)."""


@contextlib.contextmanager
def locked_append(path: Path, *, nonblocking: bool = False):
    """Open `path` for append and hold an exclusive lock until the block ends."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+b") as handle:
        if fcntl is not None:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | (fcntl.LOCK_NB if nonblocking else 0))
            try:
                yield handle
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
            return
        lock = path.with_name(path.name + ".lock")
        deadline = time.monotonic() + LOCK_TIMEOUT_S
        while True:
            try:
                fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                break
            except FileExistsError:
                if nonblocking:
                    raise TimeoutError("telemetry_busy") from None
                with contextlib.suppress(OSError):
                    if time.time() - lock.stat().st_mtime > STALE_LOCK_S:
                        lock.unlink()
                        continue
                if time.monotonic() > deadline:
                    raise TimeoutError(f"could not lock {path}")
                time.sleep(0.01)
        try:
            yield handle
        finally:
            os.close(fd)
            with contextlib.suppress(OSError):
                lock.unlink()


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


CONTEXT_KEYS = {"trace_id", "actor_id", "agent_context_id", "harness", "model_profile", "model_tier",
                "model_requested", "model_actual", "model_source", "required_mode", "execution_mode",
                "independence", "step_id", "workflow_id", "span_id", "parent_span_id", "iteration",
                "producer_context_ids", "mode", "mode_switch", "permission_outcome"}
CONTEXT_IDENTITIES = {"trace_id", "actor_id", "agent_context_id", "model_actual", "producer_context_ids"}


def with_context(payload, context: dict):
    """Reuse actor-owned metadata; never generate a verdict, approval or known token count."""
    if not isinstance(context, dict) or set(context) - CONTEXT_KEYS:
        raise UsageError("context must contain only reusable telemetry metadata")
    raw = payload if isinstance(payload, list) else [payload]
    merged = []
    for item in raw:
        if not isinstance(item, dict):
            raise UsageError("event must be an object")
        for key in CONTEXT_IDENTITIES:
            if key in context and key in item and context[key] != item[key]:
                raise UsageError(f"context identity {key} cannot be silently replaced")
        event = {**context, **item}
        if event.get("event_type") not in STEP_EVENTS:
            for key in ("iteration",):
                if key not in item:
                    event.pop(key, None)
        if event.get("event_type") == "step_end" and not any(
                k in event for k in ("prompt_tokens", "completion_tokens", "total_tokens", "token_usage_source")):
            event["token_usage_source"] = "unavailable"
        merged.append(event)
    return merged if isinstance(payload, list) else merged[0]


def record(root: Path, work_id: str, payload, schema: Schema | None = None, *, context: dict | None = None,
           nonblocking: bool = False) -> dict:
    """Validate and append events; all-or-nothing. Returns {recorded, skipped, errors}."""
    schema = schema or Schema()
    if context is not None:
        try:
            payload = with_context(payload, context)
        except UsageError as exc:
            return {"work_id": work_id, "recorded": [], "skipped": [], "errors": [str(exc)]}
    if not schema.work_id_re.search(work_id or ""):
        return {"work_id": work_id, "recorded": [], "skipped": [],
                "errors": [f"invalid work id {work_id!r} (pattern {schema.work_id_re.pattern})"]}
    raw = payload if isinstance(payload, list) else [payload]
    events, errors, preassigned = [], [], set()
    for n, item in enumerate(raw):
        if not isinstance(item, dict):
            errors.append(f"event {n}: event must be a JSON object")
            continue
        event = dict(item)
        event.setdefault("schema", SCHEMA_ID)
        event.setdefault("work_id", work_id)
        event.setdefault("ts", now_utc())
        if "event_id" in event:
            preassigned.add(event["event_id"])
        else:
            event["event_id"] = uuid.uuid4().hex
        event["write_path"] = "record"
        errors += [f"event {n}: {e}" for e in schema.validate_event(event, work_id)]
        events.append(event)
    ids = [e["event_id"] for e in events]
    errors += [f"duplicate event_id {i} in the input" for i in sorted({i for i in ids if ids.count(i) > 1})]
    if errors:
        return {"work_id": work_id, "recorded": [], "skipped": [], "errors": errors}
    path = events_path(root, work_id)
    with locked_append(path, nonblocking=nonblocking) as handle:
        handle.seek(0)
        content = handle.read()
        existing = {}
        if preassigned:
            for line in content.decode("utf-8", errors="replace").splitlines():
                with contextlib.suppress(json.JSONDecodeError, AttributeError, TypeError):
                    stored = json.loads(line)
                    if stored.get("event_id") in preassigned:
                        existing[stored["event_id"]] = stored
        to_write, skipped = [], []
        for event in events:
            stored = existing.get(event["event_id"])
            if stored is None:
                to_write.append(event)
                continue
            same = {k: v for k, v in stored.items() if k != "write_path"} == \
                {k: v for k, v in event.items() if k != "write_path"}
            if not same:
                return {"work_id": work_id, "recorded": [], "skipped": [],
                        "errors": [f"event_id {event['event_id']} already recorded with different content"]}
            skipped.append(event["event_id"])
        data = "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in to_write).encode("utf-8")
        if content and not content.endswith(b"\n"):
            data = b"\n" + data  # never extend a truncated line
        if to_write:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
    return {"work_id": work_id, "recorded": [e["event_id"] for e in to_write], "skipped": skipped, "errors": []}


# ---------------------------------------------------------------- validation

def check_trace(work_id: str, rows: list[tuple[int, dict]]) -> list[str]:
    """Trace-level rules TE-005..TE-008 over the schema-valid events of one work item."""
    errors: list[str] = []
    steps: dict[tuple, dict] = {}
    others: dict[tuple, tuple[int, dict]] = {}
    ends: list[tuple[int, dict]] = []
    seen_ids: dict[str, int] = {}
    for lineno, ev in rows:
        eid = ev["event_id"]
        if eid in seen_ids:
            errors.append(f"{work_id}:{lineno}: duplicate event_id {eid} (first on line {seen_ids[eid]})")
        else:
            seen_ids[eid] = lineno
        key = (ev["trace_id"], ev["span_id"])
        if ev["event_type"] == "step_start":
            if key in steps:
                errors.append(f"{work_id}:{lineno}: duplicate step_start for span {ev['span_id']}")
                continue
            steps[key] = {"line": lineno, "start": ev, "end": None}
        elif ev["event_type"] == "step_end":
            ends.append((lineno, ev))
        else:
            if key in others:
                errors.append(f"{work_id}:{lineno}: span_id {ev['span_id']} reused by another event")
            others[key] = (lineno, ev)
    for key in others:
        if key in steps:
            errors.append(f"{work_id}:{others[key][0]}: span_id {key[1]} is already a step span")
    for lineno, ev in ends:
        key = (ev["trace_id"], ev["span_id"])
        span = steps.get(key)
        if span is None:
            errors.append(f"{work_id}:{lineno}: step_end without step_start (span {ev['span_id']})")
        elif span["end"] is not None:
            errors.append(f"{work_id}:{lineno}: duplicate step_end for span {ev['span_id']}")
        elif (ev["step_id"], ev["actor_id"]) != (span["start"]["step_id"], span["start"]["actor_id"]):
            errors.append(f"{work_id}:{lineno}: step_end step/actor differ from its step_start (span {ev['span_id']})")
        else:
            span["end"] = ev
    all_events = [(s["line"], s["start"]) for s in steps.values()] + list(others.values())
    for lineno, ev in sorted(all_events, key=lambda r: r[0]):
        parent = ev.get("parent_span_id")
        if parent is None:
            continue
        pkey = (ev["trace_id"], parent)
        if pkey not in steps and pkey not in others:
            errors.append(f"{work_id}:{lineno}: unknown parent span {parent} (span {ev['span_id']})")
        elif pkey not in steps:
            errors.append(f"{work_id}:{lineno}: parent span {parent} is not a step span (span {ev['span_id']})")
    for key, span in sorted(steps.items(), key=lambda kv: kv[1]["line"]):
        seen, cur = set(), key
        while cur in steps and steps[cur]["start"].get("parent_span_id") is not None:
            if cur in seen:
                errors.append(f"{work_id}:{span['line']}: span tree cycle through span {key[1]}")
                break
            seen.add(cur)
            cur = (cur[0], steps[cur]["start"]["parent_span_id"])
    # Detectable losses (TE-007).
    for key, span in sorted(steps.items(), key=lambda kv: kv[1]["line"]):
        if span["end"] is None:
            start = span["start"]
            errors.append(f"{work_id}:{span['line']}: loss: step_start without step_end "
                          f"(span {key[1]}, {start['step_id']}, {start['actor_id']})")
    handoff_ids, escape_spans = set(), set()
    for key, (lineno, ev) in sorted(others.items(), key=lambda kv: kv[1][0]):
        if ev["event_type"] == "escape":
            escape_spans.add(key)
            origin_work = ev.get("origin_work_id", work_id)
            if "origin_span_id" in ev and origin_work == work_id and (key[0], ev["origin_span_id"]) not in steps:
                errors.append(f"{work_id}:{lineno}: escape origin_span_id {ev['origin_span_id']} is not a step span")
        if ev["event_type"] != "handoff":
            continue
        handoff_ids.add(ev["handoff_id"])
        if (key[0], ev["parent_span_id"]) not in steps:
            errors.append(f"{work_id}:{lineno}: loss: handoff {ev['handoff_id']} without receiver span")
        if (key[0], ev["sender_span_id"]) not in steps:
            errors.append(f"{work_id}:{lineno}: loss: handoff {ev['handoff_id']} without sender span "
                          f"({ev['sender_span_id']})")
        for pending in ev.get("pending_event_ids", []):
            if pending not in seen_ids:
                errors.append(f"{work_id}:{lineno}: loss: pending event {pending} announced in handoff "
                              f"{ev['handoff_id']} was never persisted")
    for key, (lineno, ev) in sorted(others.items(), key=lambda kv: kv[1][0]):
        if ev["event_type"] != "attribution_reclassified":
            continue
        if "handoff_id" in ev and ev["handoff_id"] not in handoff_ids:
            errors.append(f"{work_id}:{lineno}: attribution_reclassified names unknown handoff {ev['handoff_id']}")
        if "escape_span_id" in ev and (key[0], ev["escape_span_id"]) not in escape_spans:
            errors.append(f"{work_id}:{lineno}: attribution_reclassified names unknown escape span "
                          f"{ev['escape_span_id']}")
    return errors


def load_work(root: Path, work_id: str, schema: Schema) -> tuple[list[tuple[int, dict]], list[str], int]:
    """Schema-valid events of a work item, the errors of the others, and the number of lines."""
    valid, errors = [], []
    lines = read_lines(events_path(root, work_id))
    for lineno, item in lines:
        if isinstance(item, _Invalid):
            errors.append(f"{work_id}:{lineno}: invalid JSON line (incomplete or corrupted write)")
            continue
        problems = schema.validate_event(item, work_id)
        if problems:
            errors += [f"{work_id}:{lineno}: {p}" for p in problems]
        else:
            valid.append((lineno, item))
    return valid, errors, len(lines)


def validate(root: Path, ids: list[str], schema: Schema | None = None) -> dict:
    schema = schema or Schema()
    errors, count = [], 0
    for work_id in ids:
        if not events_path(root, work_id).is_file():
            errors.append(f"{work_id}: no telemetry found at {events_path(root, work_id)}")
            continue
        rows, row_errors, lines = load_work(root, work_id, schema)
        count += lines
        errors += row_errors + check_trace(work_id, rows)
    return {"work_items": ids, "events": count, "errors": errors, "valid": not errors}


# ---------------------------------------------------------------- report

def rate(num: int, den: int):
    return round(num / den, 4) if den else None


def dist(values) -> dict:
    out: dict[str, int] = {}
    for v in values:
        out[str(v)] = out.get(str(v), 0) + 1
    return dict(sorted(out.items()))


class Dataset:
    """Schema-valid events of the selected work items, indexed for the metrics."""

    def __init__(self, root: Path, ids: list[str], schema: Schema) -> None:
        self.work_ids = ids
        self.events: list[dict] = []
        self.invalid = 0
        for work_id in ids:
            rows, _, lines = load_work(root, work_id, schema)
            self.invalid += lines - len(rows)
            self.events += [ev for _, ev in rows]
        self.steps: dict[tuple, dict] = {}
        for ev in self.events:
            key = (ev["work_id"], ev["trace_id"], ev["span_id"])
            if ev["event_type"] == "step_start" and key not in self.steps:
                self.steps[key] = {**ev, "end": None}
        for ev in self.events:
            key = (ev["work_id"], ev["trace_id"], ev["span_id"])
            if ev["event_type"] == "step_end" and key in self.steps and self.steps[key]["end"] is None:
                self.steps[key]["end"] = ev
        self.span_index = {(w, span_id): s for (w, _, span_id), s in self.steps.items()}
        self.of_type = {t: [e for e in self.events if e["event_type"] == t] for t in schema.event_types}
        # Last reclassification wins (TE-008).
        self.handoff_origin, self.escape_origin = {}, {}
        for ev in sorted(self.of_type["attribution_reclassified"], key=lambda e: (e["ts"], e["event_id"])):
            if "handoff_id" in ev:
                self.handoff_origin[(ev["work_id"], ev["handoff_id"])] = ev["to_step"]
            else:
                self.escape_origin[(ev["work_id"], ev["trace_id"], ev["escape_span_id"])] = ev["to_step"]
        self.closed = {}
        for ev in sorted(self.of_type["closure"], key=lambda e: (e["ts"], e["event_id"])):
            self.closed[ev["work_id"]] = ev["acceptance_basis"]
        self.corrections: dict[str, dict] = {}
        for ev in sorted(self.of_type["correction"], key=lambda e: (e["ts"], e["event_id"])):
            self.corrections[ev["work_id"]] = ev

    def span(self, ev: dict, span_id: str | None):
        return self.steps.get((ev["work_id"], ev["trace_id"], span_id)) if span_id else None

    def escape_origin_step(self, ev: dict) -> str:
        return self.escape_origin.get((ev["work_id"], ev["trace_id"], ev["span_id"]), ev["origin_step"])

    def escape_origin_span(self, ev: dict) -> dict:
        """Step span an escape is attributed to. Without a resolvable span (reclassified, origin span unknown, or
        origin work item not loaded), a partial span with only `workflow_id` and `step_id` is returned."""
        reclassified = (ev["work_id"], ev["trace_id"], ev["span_id"]) in self.escape_origin
        if not reclassified and ev.get("origin_span_id"):
            span = self.span_index.get((ev.get("origin_work_id", ev["work_id"]), ev["origin_span_id"]))
            if span is not None:
                return span
        step = self.escape_origin_step(ev)
        return {"workflow_id": step.split(".")[0], "step_id": step, "partial": True}

    def harness_of(self, ev: dict) -> str:
        parent = self.span(ev, ev.get("parent_span_id"))
        return ev.get("harness") or (parent or {}).get("harness") or "unknown"


def token_summary(spans: list[dict]) -> dict:
    out = {source: {"spans": 0} for source in TOKEN_SOURCES}
    for source in ("native", "estimated"):
        out[source]["total_tokens"] = 0
    missing = 0
    for span in spans:
        end = span["end"]
        if end is None:
            missing += 1
            continue
        bucket = out[end["token_usage_source"]]
        bucket["spans"] += 1
        if "total_tokens" in end:
            bucket["total_tokens"] += end["total_tokens"]
    ended = sum(out[s]["spans"] for s in TOKEN_SOURCES)
    return {"spans": len(spans), "missing_step_end": missing, **out,
            "known_total_tokens": out["native"]["total_tokens"] + out["estimated"]["total_tokens"],
            "share": {s: rate(out[s]["spans"], ended) for s in TOKEN_SOURCES},
            "complete": missing == 0 and out["unavailable"]["spans"] == 0}


def process_metrics(data: Dataset, member, with_origin=None) -> dict:
    """Per-group process metrics; `member(span)` selects the step spans of the group.

    `with_origin(step_id)`, when given, also counts the rejections attributed to the group (by=step only).
    """
    spans = [s for s in data.steps.values() if member(s)]
    iterations = sorted(s["iteration"] for s in spans)
    sent, received = [], []
    for ev in data.of_type["handoff"]:
        if member(data.span(ev, ev["sender_span_id"]) or {}):
            sent.append(ev)
        if member(data.span(ev, ev["parent_span_id"]) or {}):
            received.append(ev)
    first = [h for h in sent if h["attempt"] == 1]
    retries = [h for h in sent if h["attempt"] > 1]
    rejected_sent = [h for h in sent if h["result"] == "rejected"]
    rejected_received = [h for h in received if h["result"] == "rejected"]
    escapes = [e for e in data.of_type["escape"] if member(data.escape_origin_span(e))]
    out = {
        "runs": len(spans),
        "iterations": {
            "mean": round(statistics.fmean(iterations), 4) if iterations else None,
            "p50": round(float(statistics.median(iterations)), 4) if iterations else None,
            "max": iterations[-1] if iterations else None,
            "distribution": dist(iterations),
        },
        "handoffs_sent": len(sent),
        "first_pass_acceptance_rate": rate(sum(h["result"] == "accepted" for h in first), len(first)),
        "rejection_categories": dist(h["rejection_category"] for h in rejected_sent),
        "repeated_failure_rate": rate(sum(h.get("repeated_failure") is True for h in retries), len(retries)),
        "handoffs_received": len(received),
        "rejection_rate": rate(len(rejected_received), len(received)),
        "escapes": len(escapes),
        "tokens": token_summary(spans),
    }
    if with_origin:
        out["rejections_attributed"] = len([h for h in data.of_type["handoff"] if h["result"] == "rejected"
                                            and with_origin(data.handoff_origin.get(
                                                (h["work_id"], h["handoff_id"]), h["suspected_origin_step"]))])
    return out


def gate_signal(metrics: dict, escapes: int) -> dict:
    escape_rate = rate(escapes, metrics["runs"])
    flag = (metrics["handoffs_received"] > 0 and escapes > 0 and metrics["rejection_rate"] is not None
            and metrics["rejection_rate"] <= LOW_REJECTION_RATE and escape_rate is not None
            and escape_rate >= HIGH_ESCAPE_RATE)
    return {"escapes": escapes, "escape_rate": escape_rate, "rejection_rate": metrics["rejection_rate"],
            "not_filtering": flag}


def report(root: Path, ids: list[str], by: str = "step", schema: Schema | None = None) -> dict:
    schema = schema or Schema()
    data = Dataset(root, ids, schema)
    every = work_ids(root)
    # Corrections and cross-work escapes live in the correcting work items: efficacy always reads every work item.
    full = data if sorted(ids) == every else Dataset(root, every, schema)
    field = GROUP_BY[by]
    spans = list(data.steps.values())

    def key_of(span: dict) -> str:
        return str(span.get(field, "unknown"))

    groups = {}
    for key in sorted({key_of(s) for s in spans}):
        def member(s, key=key):
            return bool(s) and key_of(s) == key
        metrics = process_metrics(data, member, with_origin=(lambda step, key=key: step == key) if by == "step"
                                  else None)
        if by == "step":
            metrics["escapes"] = sum(data.escape_origin_step(e) == key for e in data.of_type["escape"])
        groups[key] = metrics

    # Escapes per originating step and the gate-filtering signal (always per step).
    origin_steps = sorted({data.escape_origin_step(e) for e in data.of_type["escape"]}
                          | {s["step_id"] for s in spans})
    escapes = {}
    for step in origin_steps:
        metrics = process_metrics(data, lambda s, step=step: bool(s) and s.get("step_id") == step)
        escapes[step] = gate_signal(metrics, sum(data.escape_origin_step(e) == step for e in data.of_type["escape"]))

    tokens = {name: {k: token_summary([s for s in spans if str(s.get(f)) == k])
                     for k in sorted({str(s.get(f)) for s in spans})}
              for name, f in (("by_actor", "actor_id"), ("by_step", "step_id"), ("by_workflow", "workflow_id"))}
    tokens["total"] = token_summary(spans)
    unattributed = [e for e in data.of_type["escape"] if field not in data.escape_origin_span(e)]

    return {
        "schema": "telemetry_report.v1",
        "summary": {
            "work_items": list(ids),
            "by": by,
            "events": len(data.events),
            "invalid_events_excluded": data.invalid,
            "write_path": dist(e["write_path"] for e in data.events),
            "limits_reached": dist(e["limit_name"] for e in data.of_type["limit_reached"]),
            "escapes_unattributed_in_groups": len(unattributed),
        },
        "groups": groups,
        "escapes_by_origin_step": escapes,
        "tokens": tokens,
        "increment_health": increment_health(data),
        "mode_health": mode_health(data),
        "execution_health": execution_health(data),
        "model_comparison": model_comparison(data),
        "efficacy": efficacy(full, None if full is data else set(ids)),
    }


def increment_health(data: Dataset) -> dict:
    w8 = lambda e: e["workflow_id"] == "W8"  # noqa: E731
    paths = [e for e in data.of_type["stakeholder_decision"] if w8(e) and e["decision"] == "path_decision"]
    recommended = [e for e in paths if e["recommendation"] == "standard_path"]
    freshness = {}
    for ev in data.of_type["freshness_check"]:
        if w8(ev):
            bucket = freshness.setdefault(ev["checkpoint"], {"fresh": 0, "rebased": 0, "conflict": 0})
            bucket[ev["result"]] += 1
    increments = sorted(w for w, basis in data.closed.items() if basis == "delegated")
    corrections = [c for c in data.corrections.values() if c["corrects"] in increments]
    return {
        "path_decisions": len(paths),
        "standard_path_recommendations": len(recommended),
        "recommendation_rate": rate(len(recommended), len(paths)),
        "stakeholder_overrides": sum(e["chosen_path"] == "increment" for e in recommended),
        "freshness_results": dict(sorted(freshness.items())),
        "escapes": sum(data.escape_origin_step(e).startswith("W8.") for e in data.of_type["escape"]),
        "closed_increments": len(increments),
        "corrections_of_closed_increments": {
            "total": len(corrections),
            "by_correction_class": by_class(corrections),
        },
    }


def by_class(corrections: list[dict]) -> dict:
    return {cls: sum(c["correction_class"] == cls for c in corrections) for cls in ("avoidable", "new_information")}


def mode_health(data: Dataset) -> dict:
    def counts(events: list[dict]) -> dict:
        return {"total": len(events), "by_step": dist(e["step_id"] for e in events),
                "by_harness": dist(data.harness_of(e) for e in events)}

    blocked = data.of_type["permission_blocked"]
    spans = list(data.steps.values())
    with_mode = [s for s in spans if "mode" in s]
    mismatched = [s for s in with_mode if s["mode"] != s["required_mode"]]
    return {
        "mode_switches": counts(data.of_type["mode_switch"]),
        "permission_blocked": {**counts(blocked), "by_tool": dist(e["tool"] for e in blocked)},
        "mode_mismatches": {"total": len(mismatched), "by_step": dist(s["step_id"] for s in mismatched),
                            "spans_with_mode": len(with_mode), "spans_without_mode": len(spans) - len(with_mode)},
    }


def execution_health(data: Dataset) -> dict:
    spans = list(data.steps.values())

    def modes(field: str) -> dict:
        out: dict = {}
        for s in sorted(spans, key=lambda s: str(s.get(field))):
            bucket = out.setdefault(str(s.get(field)), {})
            bucket[s["execution_mode"]] = bucket.get(s["execution_mode"], 0) + 1
        return {k: dict(sorted(v.items())) for k, v in out.items()}

    independence = {}
    for actor in INDEPENDENT_ACTORS:
        relevant = [s for s in spans if s["actor_id"] == actor and s["independence"] != "not_required"]
        missed = sum(s["independence"] == "not_achieved" for s in relevant)
        independence[actor] = {"spans": len(relevant), "not_achieved": missed, "rate": rate(missed, len(relevant))}
    return {"execution_mode": {"by_actor": modes("actor_id"), "by_harness": modes("harness")},
            "independence_not_achieved": independence}


def model_comparison(data: Dataset) -> dict:
    spans = list(data.steps.values())
    profiles = {}
    for profile in sorted({s["model_profile"] for s in spans}):
        in_profile = [s for s in spans if s["model_profile"] == profile]
        pairs = sorted({(s["actor_id"], s["model_actual"]) for s in in_profile})
        profiles[profile] = {
            "process": process_metrics(data, lambda s, p=profile: bool(s) and s.get("model_profile") == p),
            "by_actor_model": {f"{a} / {m}": process_metrics(
                data, lambda s, p=profile, a=a, m=m: bool(s) and (s.get("model_profile"), s.get("actor_id"),
                                                                   s.get("model_actual")) == (p, a, m))
                for a, m in pairs},
        }
    mismatch = {}
    for harness in sorted({s["harness"] for s in spans}):
        in_harness = [s for s in spans if s["harness"] == harness]
        diff = sum(s["model_requested"] != s["model_actual"] for s in in_harness)
        mismatch[harness] = {"spans": len(in_harness), "mismatched": diff, "rate": rate(diff, len(in_harness))}
    return {"by_profile": profiles, "model_requested_mismatch": mismatch}


def efficacy(data: Dataset, focus: set | None = None) -> dict:
    """OBS-013: always split by acceptance_basis (of the closed work) and correction_class.

    `focus` limits the closed work and the corrections to the selected work items; `data` holds every work item,
    so corrections recorded in other work items are still found."""
    bases = ("explicit", "delegated")
    corrections = [c for c in data.corrections.values()
                   if focus is None or c["corrects"] in focus or c["work_id"] in focus]
    tokens_of = {w: token_summary([s for s in data.steps.values() if s["work_id"] == w])
                 for w in sorted({s["work_id"] for s in data.steps.values()} | set(data.closed)
                                 | set(data.corrections))}
    count = {"total": len(corrections), "by_correction_class": by_class(corrections), "by_acceptance_basis": {}}
    for basis in bases + ("unknown",):
        subset = [c for c in corrections if data.closed.get(c["corrects"], "unknown") == basis]
        count["by_acceptance_basis"][basis] = {"total": len(subset), **by_class(subset)}
    w7_rejects = {e["work_id"] for e in data.of_type["stakeholder_decision"]
                  if e["workflow_id"] == "W7" and e["decision"] == "reject"}
    first_pass, defects, per_basis = {}, {}, {}
    per_item = {}
    for basis in bases:
        closed = sorted(w for w, b in data.closed.items() if b == basis and (focus is None or w in focus))
        corrected = {c["corrects"]: c for c in corrections if c["corrects"] in closed}
        accepted = [w for w in closed if w not in corrected and w not in w7_rejects]
        first_pass[basis] = {"closed": len(closed), "accepted_first_pass": len(accepted),
                             "rate": rate(len(accepted), len(closed)),
                             "corrected": by_class([c for c in corrections if c["corrects"] in closed]),
                             "stakeholder_rejected_in_w7": len([w for w in closed if w in w7_rejects])}
        escapes = [e for e in data.of_type["escape"]
                   if e.get("origin_work_id", e["work_id"]) in closed
                   and e.get("origin_work_id", e["work_id"]) != e["work_id"]]
        avoidable = [c for c in corrections if c["corrects"] in closed and c["correction_class"] == "avoidable"]
        defects[basis] = {"escapes": len(escapes), "avoidable_corrections": len(avoidable),
                          "total": len(escapes) + len(avoidable)}
        totals, complete = [], True
        for w in closed:
            correcting = sorted(c["work_id"] for c in corrections if c["corrects"] == w)
            own = tokens_of[w]
            by_cls = {cls: sum(tokens_of[c]["known_total_tokens"] for c in correcting
                               if data.corrections[c]["correction_class"] == cls)
                      for cls in ("avoidable", "new_information")}
            item_complete = own["complete"] and all(tokens_of[c]["complete"] for c in correcting)
            total = own["known_total_tokens"] + sum(by_cls.values())
            per_item[w] = {"acceptance_basis": basis, "own_tokens": own["known_total_tokens"],
                           "correction_tokens": by_cls, "known_total_tokens": total,
                           "correcting_work_items": correcting, "complete": item_complete}
            totals.append(total)
            complete = complete and item_complete
        per_basis[basis] = {"work_items": len(closed), "known_total_tokens": sum(totals),
                            "mean": round(statistics.fmean(totals), 4) if totals else None, "complete": complete}
    correcting_items = set(data.corrections)
    retries = [s for s in data.steps.values() if s["iteration"] > 1 and s["work_id"] not in correcting_items]
    retry_tokens = token_summary(retries)
    correction_rework = {}
    for cls in ("avoidable", "new_information"):
        items = sorted(w for w, c in data.corrections.items() if c["correction_class"] == cls)
        correction_rework[cls] = {"work_items": len(items),
                                  "known_total_tokens": sum(tokens_of[w]["known_total_tokens"] for w in items),
                                  "complete": all(tokens_of[w]["complete"] for w in items)}
    return {
        "stakeholder_correction_count": count,
        "first_pass_delivery_acceptance": first_pass,
        "post_done_defects": defects,
        "tokens_per_accepted_change": {"by_acceptance_basis": per_basis, "by_work_item": per_item},
        "rework_tokens": {
            "retries_after_rejection": {"spans": retry_tokens["spans"],
                                        "known_total_tokens": retry_tokens["known_total_tokens"],
                                        "complete": retry_tokens["complete"]},
            "correction_work_items": correction_rework,
            "known_total_tokens": retry_tokens["known_total_tokens"]
            + sum(v["known_total_tokens"] for v in correction_rework.values()),
        },
    }


# ---------------------------------------------------------------- names and Markdown

class Names:
    """Display names (core/naming.md): agents, overlays, workflows, steps, limits as Name (code)."""

    def __init__(self, skill_root: Path = SKILL_ROOT) -> None:
        repo = Repo(skill_root)
        self.names: dict[str, str] = {aid: fm.get("display_name", aid) for aid, fm in repo.agents.items()}
        overlays = load_frontmatter((skill_root / "agents/overlays.md").read_text()) or {}
        for name in overlays.get("overlays", []) or []:
            self.names[name] = overlays.get(f"{name}_display_name", name)
        for wid, wf in repo.workflows.items():
            self.names[wid] = wf.get("name", wid)
            for step in wf.get("steps", []) or []:
                self.names.setdefault(step["step_id"], step.get("name", step["step_id"]))
        limits = (skill_root / "core/limits.md").read_text()
        for code, _, name in LIMIT_ROW_RE.findall(limits):
            self.names[code] = name.strip()

    def __call__(self, code) -> str:
        code = str(code)
        name = self.names.get(code)
        return f"{name} (`{code}`)" if name else f"`{code}`"

    def label(self, text: str) -> str:
        """Labels like 'A5 / model-x' keep the model and name the actor."""
        head, sep, tail = text.partition(" / ")
        return f"{self(head)}{sep}{tail}" if sep else self(text)


def fmt(value) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, dict):
        return ", ".join(f"{k}: {fmt(v)}" for k, v in value.items()) or "-"
    if isinstance(value, list):
        return ", ".join(str(v) for v in value) or "-"
    return str(value)


def table(headers: list[str], rows: list[list]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(fmt(c) for c in row) + " |" for row in rows]
    return lines + [""]


def render_md(rep: dict, names: Names) -> str:
    by = rep["summary"]["by"]
    named = by in ("step", "actor", "workflow")
    label = (lambda k: names(k)) if named else (lambda k: f"`{k}`")
    s = rep["summary"]
    out = ["# Telemetry report", "",
           f"- Work items: {fmt(s['work_items'])}",
           f"- Events: {s['events']} (invalid excluded: {s['invalid_events_excluded']}); "
           f"write path: {fmt(s['write_path'])}",
           f"- Limits reached: {fmt({names(k): v for k, v in s['limits_reached'].items()})}", "",
           f"## Process quality by {by}", ""]
    out += table([by.capitalize(), "Runs", "Iterations mean / p50 / max", "Distribution", "First-pass acceptance",
                  "Rejection categories", "Repeated failure", "Received", "Rejection rate", "Escapes"],
                 [[label(k), g["runs"], f"{fmt(g['iterations']['mean'])} / {fmt(g['iterations']['p50'])} / "
                   f"{fmt(g['iterations']['max'])}", g["iterations"]["distribution"],
                   g["first_pass_acceptance_rate"], g["rejection_categories"], g["repeated_failure_rate"],
                   g["handoffs_received"], g["rejection_rate"], g["escapes"]] for k, g in rep["groups"].items()])
    out += ["## Escapes by originating step", ""]
    out += table(["Step", "Escapes", "Escape rate", "Rejection rate", "Gate not filtering"],
                 [[names(k), v["escapes"], v["escape_rate"], v["rejection_rate"], v["not_filtering"]]
                  for k, v in rep["escapes_by_origin_step"].items()])
    out += ["## Tokens", ""]
    for section, title in (("by_actor", "Actor"), ("by_step", "Step"), ("by_workflow", "Workflow")):
        out += table([title, "Known tokens", "Native", "Estimated", "Unavailable spans", "Missing step_end",
                      "Share (native / estimated / unavailable)", "Complete"],
                     [[names(k), t["known_total_tokens"], t["native"]["total_tokens"], t["estimated"]["total_tokens"],
                       t["unavailable"]["spans"], t["missing_step_end"],
                       " / ".join(fmt(t["share"][x]) for x in TOKEN_SOURCES), t["complete"]]
                      for k, t in rep["tokens"][section].items()])
    inc = rep["increment_health"]
    out += [f"## {names('W8')} health", "",
            f"- Path decisions: {inc['path_decisions']}; standard path recommended: "
            f"{inc['standard_path_recommendations']} (rate {fmt(inc['recommendation_rate'])}); stakeholder overrides: "
            f"{inc['stakeholder_overrides']}",
            f"- Freshness results: {fmt(inc['freshness_results'])}",
            f"- Escapes from {names('W8')}: {inc['escapes']}; closed increments: {inc['closed_increments']}; "
            f"corrections of closed increments: {fmt(inc['corrections_of_closed_increments'])}", ""]
    mh = rep["mode_health"]
    out += ["## Mode health", ""]
    for key, title in (("mode_switches", "Mode switches"), ("permission_blocked", "Blocked by harness permissions")):
        out.append(f"- {title}: {mh[key]['total']}; by step: "
                   f"{fmt({names(k): v for k, v in mh[key]['by_step'].items()})}; "
                   f"by harness: {fmt(mh[key]['by_harness'])}")
    mm = mh["mode_mismatches"]
    out += [f"- Mode mismatches: {mm['total']} of {mm['spans_with_mode']} steps with a detected mode "
            f"({mm['spans_without_mode']} without); "
            f"by step: {fmt({names(k): v for k, v in mm['by_step'].items()})}", ""]
    eh = rep["execution_health"]
    out += ["## Execution health", ""]
    out += table(["Actor", "Execution modes"], [[names(k), v] for k, v in eh["execution_mode"]["by_actor"].items()])
    out += table(["Harness", "Execution modes"], [[f"`{k}`", v] for k, v in eh["execution_mode"]["by_harness"].items()])
    out += table(["Actor", "Steps needing independence", "Not achieved", "Rate"],
                 [[names(k), v["spans"], v["not_achieved"], v["rate"]]
                  for k, v in eh["independence_not_achieved"].items()])
    mc = rep["model_comparison"]
    out += ["## Model profile comparison", ""]
    rows = []
    for profile, data in mc["by_profile"].items():
        for label_text, g in [("all", data["process"])] + list(data["by_actor_model"].items()):
            rows.append([f"`{profile}`", "all" if label_text == "all" else names.label(label_text), g["runs"],
                         g["iterations"]["mean"], g["first_pass_acceptance_rate"], g["rejection_rate"], g["escapes"],
                         g["tokens"]["known_total_tokens"]])
    out += table(["Profile", "Actor / model", "Runs", "Iterations mean", "First-pass acceptance", "Rejection rate",
                  "Escapes", "Known tokens"], rows)
    out += table(["Harness", "Steps", "model_requested != model_actual", "Rate"],
                 [[f"`{k}`", v["spans"], v["mismatched"], v["rate"]]
                  for k, v in mc["model_requested_mismatch"].items()])
    ef = rep["efficacy"]
    out += ["## Efficacy", "", "Token savings alone are never evidence of improvement.", ""]
    sc = ef["stakeholder_correction_count"]
    out.append(f"- Stakeholder corrections: {sc['total']} ({fmt(sc['by_correction_class'])})")
    out += [""] + table(["Acceptance basis", "Closed", "Accepted first pass", "Rate", "Corrected",
                         "Rejected in W7", "Corrections", "Post-DONE defects", "Tokens per accepted change (mean)",
                         "Complete"],
                        [[f"`{b}`", fp["closed"], fp["accepted_first_pass"], fp["rate"], fp["corrected"],
                          fp["stakeholder_rejected_in_w7"], sc["by_acceptance_basis"][b], ef["post_done_defects"][b],
                          ef["tokens_per_accepted_change"]["by_acceptance_basis"][b]["mean"],
                          ef["tokens_per_accepted_change"]["by_acceptance_basis"][b]["complete"]]
                         for b, fp in ef["first_pass_delivery_acceptance"].items()])
    rw = ef["rework_tokens"]
    out += [f"- Rework tokens: {rw['known_total_tokens']} (retries after a rejection: "
            f"{rw['retries_after_rejection']['known_total_tokens']}; correction work items: "
            f"{fmt({k: v['known_total_tokens'] for k, v in rw['correction_work_items'].items()})})", ""]
    return "\n".join(out).rstrip() + "\n"


# ---------------------------------------------------------------- CLI

def selected_ids(root: Path, args) -> list[str]:
    return [args.work_id] if args.work_id else work_ids(root)


def parse_event(text: str):
    if text == "-":
        text = sys.stdin.read()
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise UsageError(f"--event is not valid JSON: {exc}") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    rec = sub.add_parser("record", help="validate and append one event (or a JSON list) under a lock")
    rec.add_argument("--work-id", required=True)
    rec.add_argument("--event", required=True, help="JSON object or list; '-' reads stdin")
    rec.add_argument("--context", type=Path, help="reusable actor-owned JSON metadata; events provide only their delta")
    for name in ("validate", "report"):
        p = sub.add_parser(name)
        group = p.add_mutually_exclusive_group()
        group.add_argument("--work-id")
        group.add_argument("--all", action="store_true", help="every work item (default)")
        if name == "report":
            p.add_argument("--by", choices=sorted(GROUP_BY), default="step")
            p.add_argument("--format", choices=["md", "json"], default="md")
    for p in sub.choices.values():
        p.add_argument("--root", type=Path, default=Path.cwd(), help="target project root (default: cwd)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.command == "record":
            context = json.loads(args.context.read_text(encoding="utf-8")) if args.context else None
            result = record(root, args.work_id, parse_event(args.event), context=context)
            print(json.dumps(result, sort_keys=True))
            return 1 if result["errors"] else 0
        ids = selected_ids(root, args)
        if args.command == "validate":
            result = validate(root, ids)
            print(json.dumps(result, indent=2, sort_keys=True))
            return 0 if result["valid"] else 1
        rep = report(root, ids, args.by)
        if args.format == "json":
            print(json.dumps(rep, indent=2, sort_keys=True))
        else:
            sys.stdout.write(render_md(rep, Names()))
        return 0
    except (UsageError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
