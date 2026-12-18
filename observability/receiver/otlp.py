"""The bounded PC OTLP/HTTP JSON logs profile, not a general Collector."""
import base64
import re
import zlib

from google.protobuf.json_format import ParseDict
from opentelemetry.proto.collector.logs.v1.logs_service_pb2 import ExportLogsServiceRequest

from observation_contract import (
    MAX_BYTES, MAX_RECORDS, parse_json, time_ns, validate,
)


def decode_body(raw, encoding):
    if encoding == "identity":
        return raw
    if encoding != "gzip":
        raise ValueError("unsupported_media")
    try:
        decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
        body = decoder.decompress(raw, MAX_BYTES + 1)
        if len(body) > MAX_BYTES or decoder.unconsumed_tail:
            raise ValueError("payload_too_large")
        if not decoder.eof or decoder.unused_data:
            raise ValueError("invalid_request")
        return body
    except zlib.error:
        raise ValueError("invalid_request") from None


def observations(raw, encoding="identity"):
    value = parse_json(decode_body(raw, encoding))
    if not isinstance(value, dict):
        raise ValueError("invalid_request")
    resources = value.get("resourceLogs")
    if not isinstance(resources, list) or not 1 <= len(resources) <= 8:
        raise ValueError("invalid_request")
    selected, sanitized = [], {"resourceLogs": []}
    for resource in resources:
        if not isinstance(resource, dict):
            raise ValueError("invalid_request")
        scopes = resource.get("scopeLogs")
        if not isinstance(scopes, list) or not 1 <= len(scopes) <= 8:
            raise ValueError("invalid_request")
        attrs = resource.get("resource", {}).get("attributes", [])
        if attrs != [{"key": "service.name", "value": {"stringValue": "product-coach"}}]:
            raise ValueError("invalid_request")
        safe_resource = {"resource": {"attributes": attrs}, "scopeLogs": []}
        sanitized["resourceLogs"].append(safe_resource)
        for scope in scopes:
            if not isinstance(scope, dict) or scope.get("scope") != {
                    "name": "productcoach.observability", "version": "1"}:
                raise ValueError("invalid_request")
            logs = scope.get("logRecords")
            if not isinstance(logs, list) or not logs or len(logs) > MAX_RECORDS:
                raise ValueError("invalid_request")
            safe_scope = {"scope": scope["scope"], "logRecords": []}
            safe_resource["scopeLogs"].append(safe_scope)
            for log in logs:
                if not isinstance(log, dict) or not isinstance(log.get("body"), dict) or \
                        set(log["body"]) != {"stringValue"} or \
                        not isinstance(log["body"]["stringValue"], str):
                    raise ValueError("invalid_request")
                observation = validate(parse_json(log["body"]["stringValue"].encode("utf-8")))
                safe = {"body": log["body"]}
                for field, stamp in (("timeUnixNano", observation.get("source_at", observation["observed_at"])),
                                     ("observedTimeUnixNano", observation["observed_at"])):
                    if log.get(field) != str(time_ns(stamp)):
                        raise ValueError("invalid_request")
                    safe[field] = log[field]
                for field, canonical_field, size in (("traceId", "trace_id", 32), ("spanId", "span_id", 16)):
                    if field in log:
                        identifier = log[field]
                        if not isinstance(identifier, str) or not re.fullmatch(
                                "[a-f0-9]{" + str(size) + "}", identifier) or \
                                int(identifier, 16) == 0 or identifier != observation.get(canonical_field):
                            raise ValueError("invalid_request")
                        # OTLP JSON uses hex; generic protobuf JSON expects base64.
                        safe[field] = base64.b64encode(bytes.fromhex(identifier)).decode("ascii")
                    elif canonical_field in observation:
                        raise ValueError("invalid_request")
                # Numeric enums only. Unknown envelope fields were budgeted by
                # parse_json but are deliberately discarded, never persisted.
                if "severityNumber" in log:
                    severity = log["severityNumber"]
                    if type(severity) is not int or not 0 <= severity <= 24:
                        raise ValueError("invalid_request")
                    safe["severityNumber"] = severity
                safe_scope["logRecords"].append(safe)
                selected.append(observation)
                if len(selected) > MAX_RECORDS:
                    raise ValueError("invalid_request")
    try:
        ParseDict(sanitized, ExportLogsServiceRequest(), ignore_unknown_fields=False)
    except Exception:
        # Generated-parser diagnostics can contain source text.
        raise ValueError("invalid_request") from None
    return selected
