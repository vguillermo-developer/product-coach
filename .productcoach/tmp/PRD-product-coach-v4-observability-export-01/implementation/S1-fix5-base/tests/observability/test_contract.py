"""S1-C1/C3: closed safe contract and independently authored arithmetic."""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import observation_contract as contract

FIXTURES = Path(__file__).parent / "fixtures/shared"


def observation(**changes):
    value = json.loads((FIXTURES / "observation.json").read_text())
    value.update(changes)
    return value


class ContractTest(unittest.TestCase):
    def test_f004_schema_owned_integer_and_identity_lists(self):
        import telemetry
        import uuid
        event = {"schema": "telemetry_event.v1", "event_type": "freshness_check",
                 "ts": "2026-12-11T12:00:00Z", "event_id": str(uuid.uuid4()),
                 "write_path": "record", "trace_id": str(uuid.uuid4()), "span_id": str(uuid.uuid4()),
                 "parent_span_id": str(uuid.uuid4()), "work_id": "PRD-" + uuid.uuid4().hex,
                 "workflow_id": "W4", "step_id": "W4.6", "actor_id": "A2",
                 "checkpoint": "pre_implementation", "result": "conflict",
                 "pid_ref_from": str(uuid.uuid4()), "pid_ref_to": str(uuid.uuid4()),
                 "failing_operations": [1]}
        self.assertEqual(telemetry.Schema().validate_event(event, event["work_id"]), [])
        self.assertEqual(contract.safe_semantic(event)["failing_operations"], [1])
        for invalid in ([True], [-1], [2**63], ["CONTENT_MARKER/private/path"], list(range(101))):
            with self.subTest(invalid_type=type(invalid[0]).__name__):
                with self.assertRaises(contract.ContractError) as caught:
                    contract.safe_semantic({**event, "failing_operations": invalid})
                self.assertNotIn("CONTENT_MARKER", str(caught.exception))
        with self.assertRaises(contract.ContractError):
            contract.safe_semantic({**event, "producer_context_ids": [1]})
        self.assertEqual(contract.safe_semantic(
            {**event, "producer_context_ids": [str(uuid.uuid4())]})["failing_operations"], [1])

    def test_native_unknown_actor_and_semantic_actor_required(self):
        self.assertEqual(contract.validate(observation()), observation())
        value = observation(kind="semantic_projection", payload={"event_type": "step_start"})
        with self.assertRaises(contract.ContractError):
            contract.validate(value)

    def test_privacy_all_boundaries_reject_without_reflection_or_hash(self):
        marker = "CONTENT_MARKER_/private/prompt-secret"
        for key in ("record_id", "model_id", "source_version", "reason", "actor_id"):
            with self.subTest(key=key):
                with self.assertRaises(contract.ContractError) as caught:
                    contract.validate(observation(**{key: marker}))
                message = str(caught.exception)
                self.assertNotIn(marker, message)
                self.assertNotIn(hashlib.sha256(marker.encode()).hexdigest(), message)
        for payload in ({"prompt": marker}, {"input": True}, {"input": -1},
                        {"input": 2**63}, {"input": float("nan")}):
            with self.assertRaises(contract.ContractError):
                contract.validate(observation(payload=payload))

    def test_independent_accounting_and_size_oracles(self):
        oracle = json.loads((FIXTURES / "oracles.json").read_text())
        for basis in ("inclusive", "disjoint"):
            case = copy.deepcopy(oracle[basis])
            expected = case.pop("expected")
            self.assertEqual(contract.usage_totals({"accounting_basis": basis, **case}), expected)
        self.assertEqual(contract.usage_totals({"accounting_basis": "unknown", "input": 0}),
                         {"input": None, "output": None, "total": None})
        self.assertEqual(contract.measure_size(oracle["utf8"]["text"]),
                         {"bytes": 6, "codepoints": 2, "estimated_tokens": 1,
                          "method": "char_div_4_unicode_v1", "scope": "pc_pack_subset"})

    def test_fixed_nested_otlp_profile_and_labels(self):
        value = observation()
        envelope = contract.otlp_logs([value])
        record = envelope["resourceLogs"][0]["scopeLogs"][0]["logRecords"][0]
        self.assertEqual(json.loads(record["body"]["stringValue"]), value)
        self.assertEqual(record["timeUnixNano"], "1796990399000000000")
        self.assertEqual(contract.metric_labels(value), {
            "kind": "usage", "source_kind": "native", "availability": "native",
            "coverage": "partial", "attribution_scope": "session"})
        self.assertNotIn("project_id", contract.metric_labels(value))

    def test_strict_json_duplicate_depth_nonfinite_and_safe_error(self):
        for text in ('{"x":1,"x":2}', '{"x":NaN}', '[' * 18 + '0' + ']' * 18,
                     '{"x":"' + 'a' * 8193 + '"}', '{"x":123456789012345678901}', '{"x":1e309}'):
            with self.assertRaises(contract.ContractError):
                contract.parse_json(text.encode())

    def test_per_field_zero_missing_defaulted_and_mismatch_preserved(self):
        value = observation()
        value["payload"].update(cache_write=0, field_reportedness={
            "input": "reported", "cache_write": "harness_normalized_or_defaulted"})
        self.assertEqual(contract.validate(value)["payload"]["cache_write"], 0)
        value["payload"]["reported_total"] = 1300
        value["reason"] = "source_total_mismatch"
        self.assertEqual(contract.validate(value)["payload"]["reported_total"], 1300)
        value["payload"]["field_reportedness"]["input"] = "unavailable"
        with self.assertRaises(contract.ContractError):
            contract.validate(value)
