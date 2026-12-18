#!/usr/bin/env python3
"""Closed metadata-only contracts shared by helper and packaged receiver.

No storage or native content parsing here. YAML owns field/type vocabularies.
Public errors contain only fixed codes; never an offending key/value/exception.
"""
from __future__ import annotations

import json
import math
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from yaml_subset import loads

SCHEMA_ROOT = Path(__file__).resolve().parents[1]
SPEC = loads((SCHEMA_ROOT / "core/schemas/pc_observation.v1.yaml").read_text())
MAX_BYTES = 262144
MAX_RECORDS = 100
MAX_DEPTH = 16
MAX_STRING_BYTES = 8192
MAX_COUNT = 2**63 - 1
METRIC_LABELS = ("kind", "source_kind", "availability", "coverage", "attribution_scope")


class ContractError(Exception):
    """A fixed public diagnostic, deliberately without raw cause text."""

    def __init__(self, code):
        allowed = code if isinstance(code, str) and code in (
            SPEC["error_codes"] + SPEC["input_error_codes"]) else "internal_error"
        super().__init__(allowed)


def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def opaque(value):
    if not isinstance(value, str):
        raise ContractError("invalid_identity")
    try:
        identity = uuid.UUID(value)
    except (ValueError, AttributeError):
        raise ContractError("invalid_identity") from None
    if not identity.int or str(identity) != value:
        raise ContractError("invalid_identity")
    return value


def new_id() -> str:
    return str(uuid.uuid4())


def timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(
            r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,9})?(?:Z|\+00:00)", value):
        raise ContractError("invalid_timestamp")
    try:
        nanos = _unix_nanos(value)
    except ValueError:
        raise ContractError("invalid_timestamp") from None
    if not 0 <= nanos <= 2**64 - 1:
        raise ContractError("invalid_timestamp")
    return value


def _unix_nanos(value):
    date = datetime.fromisoformat(value.replace("Z", "+00:00")).replace(microsecond=0)
    seconds = int(date.timestamp())
    fraction = re.search(r"\.(\d+)", value)
    return seconds * 10**9 + int((fraction[1] if fraction else "").ljust(9, "0"))


def time_ns(value):
    return _unix_nanos(timestamp(value))


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError("duplicate_key")
        result[key] = value
    return result


def parse_json(raw: bytes):
    """Bound bytes, lexical nesting/string/numeric sizes before JSON construction."""
    if not isinstance(raw, bytes) or len(raw) > MAX_BYTES:
        raise ContractError("payload_too_large")
    try:
        text = raw.decode("utf-8")
        depth, quoted, escaped, size = 0, False, False, 0
        for char in text:
            if quoted:
                size += len(char.encode("utf-8"))
                if size > MAX_STRING_BYTES:
                    raise ContractError("string_too_large")
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == '"':
                quoted, size = True, 0
            elif char in "[{":
                depth += 1
                if depth > MAX_DEPTH:
                    raise ContractError("json_too_deep")
            elif char in "]}":
                depth -= 1

        def number(token):
            if len(token) > 20:
                raise ContractError("invalid_number")
            value = int(token) if not any(c in token for c in ".eE") else float(token)
            if isinstance(value, float) and not math.isfinite(value):
                raise ContractError("invalid_number")
            return value

        def constant(_):
            raise ContractError("invalid_number")

        return json.loads(text, object_pairs_hook=_pairs, parse_int=number,
                          parse_float=number, parse_constant=constant)
    except (UnicodeError, ValueError, RecursionError):
        raise ContractError("invalid_json") from None


def _check(value, spec):
    kind = spec["type"]
    if kind == "enum":
        if value not in spec["values"] or not isinstance(value, str):
            raise ContractError("invalid_enum")
    elif kind == "uuid":
        opaque(value)
    elif kind in ("count", "nullable_count"):
        if value is None and kind == "nullable_count":
            return
        if type(value) is not int or not 0 <= value <= MAX_COUNT:
            raise ContractError("invalid_count")
    elif kind == "timestamp":
        timestamp(value)
    elif kind == "runtime":
        validate_runtime(value)
    elif kind == "usage_reportedness":
        _object(value, SPEC["usage_reportedness"])
    elif kind == "reason":
        if value not in SPEC["reasons"]:
            raise ContractError("invalid_reason")
    elif kind == "semantic":
        if safe_semantic(value) != value:
            raise ContractError("unsafe_semantic")
    elif kind == "semantic_event":
        from telemetry import Schema
        if not isinstance(value, str) or value not in Schema().event_types:
            raise ContractError("invalid_semantic_event")
    elif kind != "payload":
        patterns = {
            "actor": r"A[1-8]", "workflow": r"W[0-8]", "step": r"W[0-8]\.\d{1,2}",
            "version": r"(?:unknown|[0-9]{1,6}(?:\.[0-9]{1,6}){0,3}(?:-r[0-9]{1,6})?)",
            "commit": r"(?:[a-f0-9]{40}|[a-f0-9]{64})", "trace": r"[a-f0-9]{32}",
            "span": r"[a-f0-9]{16}"}
        if kind not in patterns or not isinstance(value, str) or not re.fullmatch(patterns[kind], value):
            raise ContractError("invalid_field")
        if kind in ("trace", "span") and int(value, 16) == 0:
            raise ContractError("invalid_identity")


def _object(value, spec):
    if not isinstance(value, dict):
        raise ContractError("expected_object")
    if set(value) - set(spec["fields"]):
        raise ContractError("unknown_field")
    if set(spec["required_keys"]) - set(value):
        raise ContractError("missing_field")
    for key, item in value.items():
        _check(item, spec["fields"][key])


def validate_runtime(value):
    _object(value, SPEC["runtime"])
    return value


def validate_binding(value):
    _object(value, SPEC["binding"])
    _project_scope(value)
    if "actor_id" in value and "role_identity_contract" not in value:
        raise ContractError("missing_role_contract")
    if "effective_end" in value and time_ns(value["effective_end"]) < time_ns(value["effective_start"]):
        raise ContractError("invalid_interval")
    return value


def validate_receipt(value):
    _object(value, SPEC["receipt"])
    if value.get("operation") == "bind" and "binding_id" not in value:
        raise ContractError("missing_field")
    if len(canonical(value).encode()) > 2048:
        raise ContractError("receipt_too_large")
    return value


def _project_scope(value):
    if ("project_id" in value) == ("unresolved_invocation_id" in value):
        raise ContractError("invalid_project_scope")
    if "unresolved_invocation_id" in value and value["unresolved_invocation_id"] != value["invocation_id"]:
        raise ContractError("invalid_project_scope")


def validate(value):
    _object(value, SPEC)
    _project_scope(value)
    if (value["project_identity_status"] == "unresolved") != ("unresolved_invocation_id" in value):
        raise ContractError("invalid_project_scope")
    if value["time_basis"] == "source" and "source_at" not in value:
        raise ContractError("missing_source_time")
    if value["kind"] == "semantic_projection" and "actor_id" not in value:
        raise ContractError("semantic_actor_required")
    if value["kind"] == "semantic_projection" and (
            value["source_kind"] not in ("semantic", "imported") or value["availability"] != "semantic"):
        raise ContractError("invalid_semantic_source")
    if "actor_id" in value and "role_identity_contract" not in value:
        raise ContractError("missing_role_contract")
    if value["attribution_scope"] == "step" and not all(
            key in value for key in ("actor_id", "step_execution_id", "work_id")):
        raise ContractError("invalid_attribution")
    _object(value["payload"], SPEC["payloads"][value["kind"]])
    if value["kind"] == "usage":
        payload = value["payload"]
        for field, state in payload.get("field_reportedness", {}).items():
            if state == "unavailable" and payload.get(field) is not None:
                raise ContractError("invalid_reportedness")
            if state == "reported" and payload.get(field) is None:
                raise ContractError("invalid_reportedness")
    if value["kind"] == "semantic_projection":
        event = value["payload"].get("event")
        if event and (event["actor_id"] != value["actor_id"] or
                      event["event_type"] != value["payload"]["event_type"] or
                      event["event_id"] != value["payload"]["event_id"]):
            raise ContractError("semantic_conflict")
    # Canonical serialization is also the equality basis. No raw fields are hashed.
    canonical(value)
    return value


def safe_semantic(event, *, registered_work_id=None):
    """Select legacy metadata BEFORE the combined recorder writes either store.

    Required unsafe identifiers must be explicitly replaced with registered UUIDs
    by the caller. Standalone telemetry.record keeps its original permissive v1.
    Free text refs/reasons are optional and dropped, never hashed or exported.
    """
    from telemetry import Schema
    if not isinstance(event, dict):
        raise ContractError("invalid_semantic")
    if registered_work_id is not None and (
            not isinstance(registered_work_id, str) or
            not re.fullmatch(r"PRD-[A-Za-z0-9][A-Za-z0-9._-]{0,159}", registered_work_id)):
        raise ContractError("unregistered_identity")
    schema = Schema()
    event_type = event.get("event_type")
    if not isinstance(event_type, str) or event_type not in schema.event_types:
        raise ContractError("invalid_semantic_event")
    selected = {}
    required = set(schema.required_for(event_type))
    for key, value in event.items():
        spec = schema.spec(event_type, key)
        if spec is None:
            continue  # selection, not serialization of an arbitrary metadata bag
        if key in ("schema", "event_type") and not isinstance(value, str):
            raise ContractError("invalid_semantic")
        if key in ("reason", "evidence_ref", "ref", "action", "tool"):
            if key not in required:
                continue
            opaque(value)
        elif spec["type"] == "string" and key not in ("schema", "event_type"):
            if not isinstance(value, str):
                raise ContractError("invalid_semantic")
            if key == "ts":
                timestamp(value)
            elif key in ("workflow_id", "step_id", "detected_in_step", "origin_step",
                         "from_step", "to_step", "suspected_origin_step"):
                _check(value, {"type": "workflow" if key == "workflow_id" else "step"})
            elif key in ("work_id", "origin_work_id", "corrects"):
                if value != "kickoff" and value != registered_work_id and \
                        not re.fullmatch(r"PRD-[a-f0-9]{32}", value or ""):
                    raise ContractError("unregistered_identity")
            elif key == "harness":
                _check(value, {"type": "enum", "values": ["opencode", "codex", "copilot", "unknown"]})
            elif key in ("model_profile", "model_tier"):
                _check(value, {"type": "enum", "values": [
                    "default", "balanced", "fast", "deep-reasoning", "high", "medium", "low", "unknown"]})
            elif key == "estimation_method":
                _check(value, {"type": "enum", "values": ["char_div_4", "char_div_4_unicode_v1"]})
            elif key != "trace_id" or value != registered_work_id:
                opaque(value)
        elif spec["type"] == "list":
            if not isinstance(value, list) or len(value) > 100:
                raise ContractError("invalid_identity")
            for item in value:
                if spec.get("items") == "integer":
                    _check(item, {"type": "count"})
                elif spec.get("items") == "string":
                    opaque(item)
                else:
                    raise ContractError("invalid_semantic")
        elif spec["type"] == "integer":
            _check(value, {"type": "count"})
        selected[key] = value
    # Avoid legacy validator reflection of payloads at the new privacy boundary.
    if schema.validate_event(selected, selected.get("work_id")):
        raise ContractError("invalid_semantic")
    return selected


def usage_totals(payload):
    basis = payload["accounting_basis"]
    if basis == "inclusive":
        incoming, outgoing = payload.get("input"), payload.get("output")
    elif basis in ("disjoint", "harness_normalized_context_adjustable"):
        inputs = [payload.get(k) for k in ("input", "cache_read", "cache_write")]
        outputs = [payload.get(k) for k in ("output", "reasoning")]
        incoming = sum(inputs) if all(x is not None for x in inputs) else None
        outgoing = sum(outputs) if all(x is not None for x in outputs) else None
    else:
        incoming = outgoing = None
    total = incoming + outgoing if incoming is not None and outgoing is not None else None
    if any(n is not None and n > MAX_COUNT for n in (incoming, outgoing, total)):
        raise ContractError("count_overflow")
    return {"input": incoming, "output": outgoing, "total": total}


def measure_size(text, *, scope="pc_pack_subset"):
    """Transient input only. Output is size metadata, never a content fingerprint."""
    if not isinstance(text, str) or scope not in ("pc_pack_subset", "full_native", "transferred_envelope"):
        raise ContractError("invalid_size_input")
    return {"bytes": len(text.encode("utf-8")), "codepoints": len(text),
            "estimated_tokens": (len(text) + 3) // 4,
            "method": "char_div_4_unicode_v1", "scope": scope}


def metric_labels(observation):
    validate(observation)
    return {key: observation[key] for key in METRIC_LABELS}


def _nanos(value):
    return str(time_ns(value))


def otlp_logs(records):
    """Fixed PC logs profile, not a general OTLP implementation."""
    if not 1 <= len(records) <= MAX_RECORDS:
        raise ContractError("invalid_record_count")
    logs = []
    for value in records:
        validate(value)
        log = {"timeUnixNano": _nanos(value.get("source_at", value["observed_at"])),
               "observedTimeUnixNano": _nanos(value["observed_at"]),
               "body": {"stringValue": canonical(value)}}
        if "trace_id" in value:
            log["traceId"] = value["trace_id"]
        if "span_id" in value:
            log["spanId"] = value["span_id"]
        logs.append(log)
    return {"resourceLogs": [{"resource": {"attributes": [
        {"key": "service.name", "value": {"stringValue": "product-coach"}}]},
        "scopeLogs": [{"scope": {"name": "productcoach.observability", "version": "1"},
                       "logRecords": logs}]}]}
