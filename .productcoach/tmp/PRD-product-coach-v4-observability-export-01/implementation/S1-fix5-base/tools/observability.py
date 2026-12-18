#!/usr/bin/env python3
"""Metadata-only PC invocation/semantic recorder and bounded offline outbox client.

All commands require explicit project/runtime/observability roots. S1 does not
install/start Docker: S2 supplies the owned lifecycle implementation. No ambient
HOME, proxy, provider settings, transcript scan, background drain or raw logging.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import http.client
import json
import os
import re
import secrets
import selectors
import socket
import sqlite3
import subprocess
import sys
import time
import threading
import uuid
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit

from observation_contract import (
    ContractError, MAX_BYTES, MAX_RECORDS, canonical, new_id, now_utc, opaque,
    otlp_logs, parse_json, safe_semantic, timestamp, validate, validate_binding,
    validate_receipt, validate_runtime,
)
from observation_state import State, open_state

HELPER_VERSION = "1"
RETRYABLE = (408, 429, 502, 503, 504)


def read_input(*, budget_seconds=0.25):
    """Bound a caller-owned stdin pipe without waiting indefinitely for EOF."""
    deadline, data = time.monotonic() + budget_seconds, bytearray()
    fd = sys.stdin.buffer.fileno()
    with selectors.SelectSelector() as selector:
        selector.register(fd, selectors.EVENT_READ)
        while len(data) <= MAX_BYTES:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(remaining):
                raise ContractError("input_deadline")
            chunk = os.read(fd, min(8192, MAX_BYTES + 1 - len(data)))
            if not chunk:
                return parse_json(bytes(data))
            data.extend(chunk)
    raise ContractError("payload_too_large")


def _read_json(path, *, max_bytes=MAX_BYTES):
    with Path(path).open("rb") as handle:
        raw = handle.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ContractError("payload_too_large")
    return parse_json(raw)


def runtime_provenance(runtime_root: Path):
    """Resolve the actually loaded root, never the consuming project's git HEAD."""
    root = Path(runtime_root).resolve()
    if not (root / "SKILL.md").is_file():
        raise ContractError("runtime_unknown")
    manifest = root / "runtime-provenance.json"
    if manifest.is_file():
        value = _read_json(manifest, max_bytes=4096)
        if not isinstance(value, dict) or value.pop("schema", None) != "pc_runtime.v1":
            raise ContractError("runtime_unknown")
        return validate_runtime(value)
    value = {"version": "unknown", "role_identity_contract": "unknown"}
    # Do not let git walk into a consumer parent for an installed loose copy.
    if (root / ".git").exists():
        try:
            result = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel", "HEAD"],
                                    capture_output=True, timeout=0.25, check=False)
            lines = result.stdout.decode("ascii").splitlines()
            if result.returncode == 0 and len(lines) == 2 and Path(lines[0]).resolve() == root and \
                    re.fullmatch(r"[a-f0-9]{40,64}", lines[1]):
                value["source_commit"] = lines[1]
        except (OSError, UnicodeError, subprocess.TimeoutExpired):
            # Unknown provenance is explicit, never filled with consumer metadata.
            value = {"version": "unknown", "role_identity_contract": "unknown"}
    return validate_runtime(value)


def _git_anchor(project):
    try:
        result = subprocess.run(["git", "-C", str(project), "rev-parse", "--path-format=absolute",
                                 "--show-toplevel", "--git-common-dir"],
                                capture_output=True, timeout=0.25, check=False)
        if result.returncode == 0 and len(result.stdout) <= 8192:
            lines = os.fsdecode(result.stdout).splitlines()
            if len(lines) == 2 and Path(lines[0]).resolve() == project:
                return Path(lines[1]).resolve()
    except (OSError, subprocess.TimeoutExpired):
        # A non-git project still has a durable marker/inode continuity path.
        return project
    return project


def _absent(path):
    if path is None:
        return False  # retired/unknown location is not proven absent continuity
    try:
        Path(path).stat()
        return False
    except FileNotFoundError:
        return True
    except OSError:
        return False  # inaccessible old location is not evidence of a move


def _identity(project, state, *, explicit_id=None):
    project = Path(project).resolve(strict=True)
    anchor = _git_anchor(project)
    stat = anchor.stat()
    marker = project / ".productcoach/project-identity.json"
    marker_id = None
    if explicit_id is not None:
        opaque(explicit_id)
    status = "resolved"
    with state.transaction():
        changed_ids = set()
        if marker.is_file():
            value = _read_json(marker, max_bytes=4096)
            if not isinstance(value, dict) or set(value) != {"schema", "project_id"} or \
                    value["schema"] != "pc_project_identity.v1":
                raise ContractError("identity_conflict")
            marker_id = opaque(value["project_id"])
        desired = explicit_id or marker_id
        by_anchor = state.shared_get("projects", anchor=str(anchor))
        by_inode = state.shared_get("projects", device=stat.st_dev, inode=stat.st_ino)
        by_id = state.shared_get("projects", project_id=desired) \
            if desired else None
        if by_anchor and (
                (by_anchor["device"], by_anchor["inode"]) != (stat.st_dev, stat.st_ino) or
                (desired and desired != by_anchor["project_id"] and by_anchor["status"] != "conflict")):
            # A reused path/conflicting explicit marker is not project continuity.
            # Retain the old identity, retiring only its no-longer-proven alias.
            state.db.execute("UPDATE projects SET anchor=NULL WHERE project_id=?",
                             (by_anchor["project_id"],))
            changed_ids.add(by_anchor["project_id"])
            identity, status = new_id(), "conflict"
            state.db.execute("INSERT INTO projects VALUES(?,?,?,?,?)",
                             (identity, str(anchor), stat.st_dev, stat.st_ino, status))
            by_anchor = state.db.execute("SELECT * FROM projects WHERE project_id=?", (identity,)).fetchone()
        if by_anchor:
            identity, status = by_anchor["project_id"], by_anchor["status"]
            if explicit_id and explicit_id != identity:
                status = "conflict"
        elif by_inode and _absent(by_inode["anchor"]):
            identity = by_inode["project_id"]
            if explicit_id and explicit_id != identity:
                status = "conflict"
            state.db.execute("UPDATE projects SET anchor=? WHERE project_id=?", (str(anchor), identity))
        elif by_id and _absent(by_id["anchor"]):
            identity = desired
            state.db.execute("UPDATE projects SET anchor=?,device=?,inode=? WHERE project_id=?",
                             (str(anchor), stat.st_dev, stat.st_ino, identity))
        else:
            status = "conflict" if by_id or (explicit_id and marker_id and explicit_id != marker_id) else "resolved"
            identity = new_id() if status == "conflict" else (desired or new_id())
            state.db.execute("INSERT INTO projects VALUES(?,?,?,?,?)",
                             (identity, str(anchor), stat.st_dev, stat.st_ino, status))
        for project_id in [*changed_ids, identity]:
            row = state.db.execute("SELECT * FROM projects WHERE project_id=?", (project_id,)).fetchone()
            state.shared_write("projects", dict(row))
        row = state.shared_get("checkouts", anchor=str(project))
        checkout = row["checkout_id"] if row else new_id()
        if row is None:
            state.shared_write("checkouts", {"anchor": str(project), "checkout_id": checkout})
        if marker_id is None and not explicit_id:
            marker.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            # Exclusive create under registry transaction. Never overwrite user marker.
            fd = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "w") as handle:
                handle.write(canonical({"schema": "pc_project_identity.v1", "project_id": identity}))
                handle.flush()
                os.fsync(handle.fileno())
            directory = os.open(marker.parent, os.O_RDONLY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
    return {"project_id": identity, "checkout_id": checkout, "project_identity_status": status}


def invoke(project: Path, runtime_root: Path, state: State, *, harness, explicit_id=None,
           lifecycle=None):
    if harness not in ("opencode", "codex", "copilot", "unknown"):
        raise ContractError("invalid_harness")
    state.coordinate(project)
    invocation = new_id()
    try:
        identity = _identity(project, state, explicit_id=explicit_id)
    except (OSError, ContractError) as exc:
        identity = {"project_identity_status": "unresolved", "unresolved_invocation_id": invocation}
        identity_error = str(exc) if isinstance(exc, ContractError) else "storage_unavailable"
    else:
        identity_error = "identity_conflict" if identity["project_identity_status"] == "conflict" else "none"
    result = {"schema": "pc_invocation.v1", "invocation_id": invocation, **identity,
              "harness": harness, "runtime_provenance": runtime_provenance(runtime_root),
              "source_instance_id": new_id(), "observed_at": now_utc(),
              "status": "degraded", "reason": identity_error}
    # S2 implements bounded actual health/start. A missing installed service is
    # a truthful degraded state, not a successful no-op Docker implementation.
    if lifecycle is None:
        result["warning"] = state.warn("service_unavailable")
    else:
        try:
            owner = state.acquire_lease("startup", seconds=10)
        except ContractError as exc:
            if str(exc) != "lifecycle_busy":
                raise
            code = "starting"
        else:
            # The S2 lifecycle provider returns within the health budget. A
            # worker receives this durable owner and releases it on completion;
            # the CAS lease survives return/crash, unlike a process-local lock.
            code = lifecycle.check_start(timeout=0.25, startup_budget=10, lease_owner=owner)
            if code != "starting":
                state.release_lease("startup", owner)
            if code not in ("ready", "starting", "service_unavailable", "docker_unavailable", "permission_denied"):
                raise ContractError("lifecycle_contract_invalid")
        result["status"] = "ready" if code == "ready" else "degraded"
        if code == "starting":
            result["reason"] = "startup_in_progress"
        elif code != "ready":
            result["warning"] = state.warn(code)
    state.save_invocation(result, project_root=project)
    return result


def _semantic_receipt(invocation, event, *, outcome):
    return {"schema": "pc_binding_receipt.v1", "receipt_id": new_id(), "nonce": new_id(),
            "invocation_id": invocation["invocation_id"], "event_id": event["event_id"], "outcome": outcome,
            "operation": "record",
            **({"work_id": str(uuid.UUID(event["work_id"][4:]))} if event["work_id"] != "kickoff" else {}),
            **({"project_id": invocation["project_id"]} if "project_id" in invocation else {})}


def semantic_record(project: Path, state: State, request):
    """Stable safe intent → fsynced v1 → outbox → completed receipt, retryable.

    Not cross-file atomic. A crash leaves a durable intent; rerunning the same
    invocation/event resumes the exact event (incl timestamp) without v1 duplicates.
    Only the owning semantic caller supplies actor/decision. No model measurement.
    """
    import telemetry
    if not isinstance(request, dict) or set(request) - {"schema", "invocation_id", "event", "binding"} or \
            request.get("schema") != "pc_semantic_record.v1" or \
            not {"schema", "invocation_id", "event"} <= set(request):
        raise ContractError("invalid_semantic_request")
    opaque(request["invocation_id"])
    raw = request.get("event")
    if not isinstance(raw, dict):
        raise ContractError("invalid_semantic")
    legacy_event = dict(raw)
    raw_work = legacy_event.get("work_id")
    uuid_work = isinstance(raw_work, str) and re.fullmatch(r"PRD-[a-f0-9]{32}", raw_work)
    canonical_work = raw_work != "kickoff" and not uuid_work
    if canonical_work and (not isinstance(raw_work, str) or not re.fullmatch(
            r"PRD-[A-Za-z0-9][A-Za-z0-9._-]{0,159}", raw_work) or not (
                Path(project) / "docs/product/v4/PRDs" / (raw_work + ".md")).is_file()):
        raise ContractError("unregistered_identity")
    legacy_event.setdefault("schema", "telemetry_event.v1")
    legacy_event.setdefault("ts", now_utc())
    legacy_event["write_path"] = "record"
    # Event IDs must be stable from the producer (also for pending/direct replay).
    legacy_event = safe_semantic(legacy_event, registered_work_id=raw_work if canonical_work else None)
    binding = request.get("binding")
    if binding:
        validate_binding(binding)

    def material(invocation, handle, old=None):
        legacy, event = dict(legacy_event), dict(legacy_event)
        if raw_work != "kickoff":
            event["work_id"] = "PRD-" + handle.replace("-", "")
            if event.get("trace_id") == raw_work:
                event["trace_id"] = handle
        if old and "ts" not in raw:
            event["ts"] = legacy["ts"] = json.loads(old["body"])["event"]["ts"]
        event = safe_semantic(event)
        if binding:
            facts = {
                "work_id": str(uuid.UUID(event["work_id"][4:])) if event["work_id"] != "kickoff" else None,
                "workflow_id": event["workflow_id"],
                "step_execution_id": event["span_id"] if event["event_type"] in ("step_start", "step_end")
                                     else event.get("parent_span_id"),
                "role_identity_contract": invocation["runtime_provenance"]["role_identity_contract"],
                "runtime_provenance": invocation["runtime_provenance"],
            }
            if binding.get("actor_id") != event["actor_id"] or \
                    binding["invocation_id"] != invocation["invocation_id"] or \
                    State.namespace(binding) != State.namespace(invocation) or \
                    any(binding[key] != value for key, value in facts.items() if key in binding):
                raise ContractError("binding_scope_conflict")
        body = canonical({"event": event, "legacy_event": legacy, "binding": binding})
        if old is not None and old["body"] != body:
            raise ContractError("semantic_conflict")
        return legacy, event, body

    def resolve(view):
        invocation = view.invocation(request["invocation_id"])
        namespace = State.namespace(invocation)
        work_row = view.lookup("mappings", namespace=namespace, kind="work", logical_id=raw_work) \
            if canonical_work else None
        handle = work_row["mapped_id"] if work_row else str(uuid.UUID(raw_work[4:])) if uuid_work else None
        if canonical_work and handle is None:
            if not view.covered:
                raise ContractError("storage_unavailable")
            old, event = None, legacy_event
        else:
            _, event, _ = material(invocation, handle)
            old = view.original(namespace + "/" + event["work_id"], event["event_id"])
            _, event, _ = material(invocation, handle, old)
        if binding:
            registered = view.lookup("bindings", id=binding["binding_id"])
            if registered and (registered["body"] != canonical(binding) or
                               json.loads(registered["receipt"]).get("event_id") != event["event_id"]):
                raise ContractError("binding_conflict")
        aliases = {}
        observation = None
        if old and old["complete"]:
            identity = state._semantic_record_id(old, view.origins[id(old)])
            original_owner = view.invocation(json.loads(old["receipt"])["invocation_id"])
            queue_namespace = State.namespace(original_owner) + "/semantic/" + (
                str(uuid.UUID(event["work_id"][4:])) if event["work_id"] != "kickoff" else "kickoff")
            observation = json.loads(view.lookup("observations", namespace=queue_namespace,
                                                 record_id=identity)["body"])
        for kind, field in (("trace", "trace_id"), ("span", "span_id")):
            logical = event[field]
            if canonical_work and handle is None and logical == raw_work:
                continue  # no provisional W2 is used for lookup
            alias = view.lookup("mappings", namespace=namespace, kind=kind, logical_id=logical)
            proven = observation.get(kind + "_id") if observation else None
            if alias and proven and alias["mapped_id"] != proven:
                raise ContractError("identity_conflict")
            if alias:
                aliases[kind] = alias["mapped_id"]
            elif proven:
                aliases[kind] = proven
            elif not view.covered:
                raise ContractError("storage_unavailable")
        return dict(invocation=invocation, namespace=namespace, handle=handle, old=old, aliases=aliases)

    def reserve(view, plan):
        handle, old = plan["handle"], plan["old"]
        writes = []
        if canonical_work and handle is None:
            for _ in range(5):
                handle = new_id()
                if view.lookup("mappings", _stage=False, kind="work", mapped_id=handle) is None and \
                        view.lookup("semantics", _stage=False,
                            namespace=plan["namespace"] + "/PRD-" + handle.replace("-", ""),
                            event_id=legacy_event["event_id"]) is None and \
                        view.lookup("mappings", _stage=False, namespace=plan["namespace"],
                                    kind="trace", logical_id=handle) is None:
                    break
            else:
                raise ContractError("identity_collision")
            writes.append(dict(namespace=plan["namespace"], kind="work", logical_id=raw_work, mapped_id=handle))
        legacy, event, body = material(plan["invocation"], handle, old)
        aliases = dict(plan["aliases"])
        for kind, field, width in (("trace", "trace_id", 32), ("span", "span_id", 16)):
            if kind not in aliases:
                row = view.lookup("mappings", namespace=plan["namespace"], kind=kind, logical_id=event[field])
                if row:
                    aliases[kind] = row["mapped_id"]
                else:
                    for _ in range(5):
                        mapped = new_id().replace("-", "")[:width]
                        if view.lookup("mappings", _stage=False, kind=kind, mapped_id=mapped) is None:
                            break
                    else:
                        raise ContractError("identity_collision")
                    aliases[kind] = mapped
            writes.append(dict(namespace=plan["namespace"], kind=kind,
                               logical_id=event[field], mapped_id=aliases[kind]))
        receipt = json.loads(old["receipt"]) if old else _semantic_receipt(plan["invocation"], event, outcome="pending")
        semantic_key = plan["namespace"] + "/" + event["work_id"]
        identity = state._semantic_record_id(old, view.origins[id(old)]) if old else receipt["receipt_id"]
        writes.append(dict(namespace=semantic_key, kind="semantic_reservation",
                           logical_id=event["event_id"], mapped_id=identity))
        # All original facts have been validated as a set; no helper subcommit.
        view.apply()
        for row in writes:
            state.shared_write("mappings", row)
        if old is None:
            state.shared_write("semantics", dict(namespace=semantic_key, event_id=event["event_id"],
                                                 body=body, receipt=canonical(receipt), complete=0))
        owner = view.invocation(receipt["invocation_id"])
        return dict(receipt=receipt, old=old, event=event, legacy=legacy, body=body,
                    invocation=owner, semantic_key=semantic_key,
                    otlp={kind + "_id": value for kind, value in aliases.items()})

    admitted = state.admit_semantic(project, resolve, reserve)
    receipt, event, legacy_event, body, invocation = (admitted[key] for key in
        ("receipt", "event", "legacy", "body", "invocation"))
    if admitted["old"] and admitted["old"]["complete"]:
        return receipt
    try:
        result = telemetry.record(Path(project), legacy_event["work_id"], legacy_event, nonblocking=True)
        if result["errors"]:
            raise ContractError("semantic_conflict")
        observation = {
            "schema": "pc_observation.v1", "record_id": receipt["receipt_id"],
            "measurement_id": event["event_id"], "kind": "semantic_projection",
            "observed_at": event["ts"], "source_at": event["ts"], "time_basis": "source",
            "invocation_id": invocation["invocation_id"],
            "project_identity_status": invocation["project_identity_status"],
            "source_kind": "semantic", "source_version": "1",
            "source_instance_id": invocation["source_instance_id"],
            "recorder_id": "pc-helper", "recorder_version": HELPER_VERSION,
            "attribution_scope": "work", "privacy_contract": "metadata-only-v1",
            "availability": "semantic", "coverage": "complete_for_observed_scope",
            "reportedness": "reported", "reason": "none", "actor_id": event["actor_id"],
            "role_identity_contract": invocation["runtime_provenance"]["role_identity_contract"],
            "runtime_provenance": invocation["runtime_provenance"],
            "workflow_id": event["workflow_id"], "step_id": event["step_id"],
            "logical_trace_id": event["trace_id"], "logical_span_id": event["span_id"],
            "payload": {"event_type": event["event_type"], "event_id": event["event_id"], "event": event}}
        for key in ("project_id", "unresolved_invocation_id", "checkout_id"):
            if key in invocation:
                observation[key] = invocation[key]
        if event["work_id"] != "kickoff":
            observation["work_id"] = str(uuid.UUID(event["work_id"][4:]))
        observation.update(admitted["otlp"])
        with state.transaction():
            state.enqueue(observation, source_key=event["event_id"])
            if binding:
                bound = state.bind(binding, event_id=event["event_id"])
                # Native activation still needs the actual adapter's acknowledgement.
                completed = {**bound, "event_id": event["event_id"]}
            else:
                completed = {**receipt, "outcome": "committed"}
            validate_receipt(completed)
            state.shared_write("semantics", dict(namespace=admitted["semantic_key"], event_id=event["event_id"],
                                                  body=body, receipt=canonical(completed), complete=1))
        return completed
    except (OSError, TimeoutError):
        # Safe durable intent remains pending; no raw exception or path returned.
        return receipt
    except ContractError as exc:
        if str(exc) in ("storage_busy", "storage_unavailable"):
            return receipt
        raise


class Transport:
    """Fixed OTLP JSON client. Ownership provider is supplied by S2.

    ownership() must be a context manager holding the lifecycle lease through
    proof/send, yielding {generation, verify: callable}. verify() rechecks exact
    current immutable container, generation, label/mount and loopback publication.
    None/unknown is fail-closed BEFORE any HTTP connection, secret or observation.
    """
    def __init__(self, endpoint, *, instance_id, definition_id, proof_key=None, ingest_key=None,
                 ownership=None, clock=time.monotonic):
        if not isinstance(endpoint, str):
            raise ContractError("invalid_endpoint")
        try:
            parts = urlsplit(endpoint)
            host = parts.hostname
        except ValueError:
            raise ContractError("invalid_endpoint") from None
        if parts.scheme != "http" or host != "127.0.0.1" or parts.path or \
                parts.query or parts.fragment or parts.username or parts.password:
            raise ContractError("invalid_endpoint")
        try:
            port = parts.port
        except ValueError:
            raise ContractError("invalid_endpoint") from None
        if port is None or not 1 <= port <= 65535 or endpoint != f"http://127.0.0.1:{port}":
            raise ContractError("invalid_endpoint")
        self.port = port
        self.instance_id, self.definition_id = opaque(instance_id), opaque(definition_id)
        self.proof_key, self.ingest_key = proof_key, ingest_key
        self.ownership, self.clock = ownership, clock

    def _request(self, path, body, *, deadline, cap, authorization=None):
        remaining = deadline - self.clock()
        if remaining <= 0:
            raise TimeoutError("transport_deadline")
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=min(0.25, remaining))
        watchdog = None
        try:
            connection.connect()
            remaining = deadline - self.clock()
            if remaining <= 0:
                raise TimeoutError("transport_deadline")
            wire = connection.sock
            wire.settimeout(min(1.0, remaining))

            def expire():
                # Socket inactivity timeouts alone do not bound trickle headers.
                # One-shot close-only watchdog; never sends or drains metadata.
                try:
                    wire.shutdown(socket.SHUT_RDWR)
                except OSError:
                    return  # already closed normally; there is no remaining I/O

            watchdog = threading.Timer(remaining, expire)
            watchdog.daemon = True
            watchdog.start()
            headers = {"Content-Type": "application/json", "Content-Length": str(len(body))}
            if authorization:
                headers["Authorization"] = "Bearer " + authorization
            connection.request("POST", path, body=body, headers=headers)
            response = connection.getresponse()
            lengths = response.headers.get_all("Content-Length", [])
            # This fixed PC response profile supports exactly one explicit
            # Content-Length, not TE, close-delimited or ambiguous framing.
            if response.headers.get_all("Transfer-Encoding") or len(lengths) != 1 or \
                    not re.fullmatch(r"[0-9]{1,10}", lengths[0]):
                raise http.client.IncompleteRead(b"")
            expected_length = int(lengths[0])
            if response.chunked or response.length != expected_length:
                raise http.client.IncompleteRead(b"")
            if expected_length > cap:
                raise ContractError("response_invalid")
            # No redirects or proxies; bounded response and total monotonic deadline.
            received = bytearray()
            while len(received) <= cap:
                remaining = deadline - self.clock()
                if remaining <= 0:
                    raise TimeoutError("transport_deadline")
                if connection.sock:
                    connection.sock.settimeout(min(1.0, remaining))
                chunk = response.read1(min(4096, cap + 1 - len(received)))
                if not chunk:
                    break
                received.extend(chunk)
            if len(received) != expected_length or response.length != 0:
                raise http.client.IncompleteRead(b"")
            if len(received) > cap or self.clock() > deadline:
                raise ContractError("response_invalid")
            if response.getheader("Content-Type") != "application/json" or response.getheader("Content-Encoding") \
                    not in (None, "identity"):
                raise ContractError("response_invalid")
            return response.status, dict(response.getheaders()), parse_json(bytes(received))
        finally:
            if watchdog is not None:
                watchdog.cancel()
            connection.close()

    def send(self, body: bytes, *, deadline):
        if self.ownership is None or not isinstance(self.proof_key, bytes) or len(self.proof_key) != 32 or \
                not isinstance(self.ingest_key, str) or not re.fullmatch(r"[a-f0-9]{64}", self.ingest_key):
            raise ContractError("ownership_unknown")
        if len(body) > MAX_BYTES:
            raise ContractError("payload_too_large")
        with self.ownership() as owner:
            if not isinstance(owner, dict) or not isinstance(owner.get("generation"), str) or \
                    not callable(owner.get("verify")) or owner["verify"]() is not True:
                raise ContractError("ownership_unknown")
            nonce = secrets.token_hex(32)
            started = self.clock()
            status, _, proof = self._request("/pc/challenge", canonical({"nonce": nonce}).encode(),
                                              deadline=deadline, cap=1024)
            expected_keys = {"nonce", "instance_id", "definition_id", "contract", "mac"}
            if status != 200 or not isinstance(proof, dict) or set(proof) != expected_keys:
                raise ContractError("server_proof_invalid")
            context = ["pc-server-proof.v1", nonce, self.instance_id, self.definition_id, "pc-ingest.v1"]
            mac = hmac.new(self.proof_key, canonical(context).encode(), hashlib.sha256).hexdigest()
            if proof["nonce"] != nonce or proof["instance_id"] != self.instance_id or \
                    proof["definition_id"] != self.definition_id or proof["contract"] != "pc-ingest.v1" or \
                    not isinstance(proof["mac"], str) or not re.fullmatch(r"[a-f0-9]{64}", proof["mac"]) or \
                    not hmac.compare_digest(mac, proof["mac"]) or \
                    self.clock() - started >= 1 or owner["verify"]() is not True:
                raise ContractError("server_proof_invalid")
            return self._request("/v1/logs", body, deadline=deadline, cap=4096,
                                 authorization=self.ingest_key)


def _retry_after(headers, now):
    raw = next((v for k, v in headers.items() if k.lower() == "retry-after"), None)
    if not isinstance(raw, str) or len(raw) > 128:
        return 0
    if re.fullmatch(r"\d{1,8}", raw):
        return int(raw)
    try:
        return max(0, parsedate_to_datetime(raw).timestamp() - now)
    except (ValueError, TypeError, OverflowError):
        return 0


def drain(state: State, transport, *, budget_seconds=2.0, clock=time.monotonic,
          max_bytes=MAX_BYTES):
    """One due batch, never sleeps/polls. Explicit sync may leave a remainder."""
    if not isinstance(budget_seconds, (float, int)) or not 0 <= budget_seconds <= 30:
        raise ContractError("invalid_budget")
    start = clock()
    if budget_seconds <= 0:
        return {"sent": 0, "backlog": state.status()["backlog"], "reason": "budget_exhausted"}
    batch = state.claim(limit=MAX_RECORDS)
    records, lease = batch["records"], batch["lease_id"]
    if not records:
        return {"sent": 0, "backlog": state.status()["backlog"], "reason": "none"}
    while len(records) > 1 and len(canonical(otlp_logs(records)).encode()) > max_bytes:
        records.pop()
    state.release_tail(lease, len(records))
    body = canonical(otlp_logs(records)).encode()
    outcome, reason, retry_after = "blocked", "contract_invalid", 0
    sent = 0
    if len(body) > max_bytes:
        reason = "payload_too_large"
    elif clock() - start >= budget_seconds:
        outcome, reason = "retry_due", "transport_unavailable"
    else:
        try:
            if transport is None:
                raise OSError("service_unavailable")
            status, headers, response = transport.send(body, deadline=min(start + budget_seconds, clock() + 1))
            sent = len(records)
            if status == 200 and isinstance(response, dict) and "partialSuccess" in response:
                outcome, reason = "uncertain_partial", "partial_success"
            elif status == 200 and response == {}:
                outcome, reason = "acked", "none"
            elif status in RETRYABLE:
                outcome, reason = "retry_due", "transport_unavailable"
                retry_after = _retry_after(headers, state.clock())
            elif status in (401, 403):
                reason = "permission_denied"
            elif status == 400:
                reason = "record_conflict"
        except PermissionError:
            outcome, reason = "blocked", "permission_denied"
        except (OSError, TimeoutError, http.client.HTTPException):
            outcome, reason = "retry_due", "transport_unavailable"
        except ContractError as exc:
            reason = "ownership_unknown" if str(exc) in (
                "ownership_unknown", "server_proof_invalid") else "contract_invalid"
    state.finish(lease, outcome, reason=reason, retry_after=retry_after)
    return {"sent": sent, "state": outcome, "reason": reason, "backlog": state.status()["backlog"]}


def observe(state, value, *, cursor=None, source_key=None):
    validate(value)
    state.select_invocation(value["invocation_id"])
    invocation = state.invocation(value["invocation_id"])
    if State.namespace(value) != State.namespace(invocation) or \
            value["project_identity_status"] != invocation["project_identity_status"]:
        raise ContractError("observation_scope_conflict")
    if value["source_kind"] == "native":
        state.observation_scope(value)
    return state.enqueue(value, cursor=cursor, source_key=source_key)


class MetadataParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's default diagnostics reflect argv values (including paths).
        self.exit(2, canonical({"status": "degraded", "reason": "usage_error"}) + "\n")


def main(argv=None):
    parser = MetadataParser(description=__doc__)
    parser.add_argument("command", choices=["invoke", "semantic-record", "bind", "unbind", "observe",
                                           "sync", "status", "start", "stop", "ack-warning"])
    parser.add_argument("code", nargs="?")
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--runtime-root", type=Path, required=True)
    parser.add_argument("--observability-root", type=Path, required=True)
    parser.add_argument("--harness", choices=["opencode", "codex", "copilot", "unknown"], default="unknown")
    parser.add_argument("--project-id")
    parser.add_argument("--input", default="-")
    parser.add_argument("--budget-seconds", type=float, default=30)
    parser.add_argument("--source-key")
    parser.add_argument("--cursor-source")
    parser.add_argument("--cursor-sequence", type=int)
    args = parser.parse_args(argv)
    state, value = None, None
    try:
        if args.command in ("semantic-record", "bind", "unbind", "observe"):
            value = read_input() if args.input == "-" else _read_json(args.input)
        state, scope = open_state(args.observability_root, args.project)
        if args.command == "invoke":
            result = invoke(args.project, args.runtime_root, state, harness=args.harness,
                            explicit_id=args.project_id)
            result["storage_scope"] = scope
        elif args.command == "status":
            result = {**state.status(), "storage_scope": scope, "service": "unverified"}
        elif args.command == "ack-warning":
            if scope != "global":
                raise ContractError("global_ack_unavailable")
            state.ack_warning(args.code)
            result = {"acknowledged": args.code}
        elif args.command in ("start", "stop"):
            # Intentional S2 boundary: never claim absent lifecycle code did work.
            result = {"status": "degraded", "reason": "service_unavailable",
                      "warning": state.warn("service_unavailable")}
        elif args.command == "sync":
            # S2 resolves the installed descriptor/ownership provider here. With
            # no verified installation, retain retryable work, not invented IDs.
            recovery = state.recover_known()
            result = {**drain(state, None, budget_seconds=args.budget_seconds), "recovery": recovery}
        else:
            if args.command == "semantic-record":
                result = semantic_record(args.project, state, value)
            elif args.command == "bind":
                result = state.bind(value)
            elif args.command == "unbind":
                if not isinstance(value, dict) or set(value) != {"binding_id", "effective_end"}:
                    raise ContractError("invalid_unbind")
                state.unbind(value["binding_id"], value["effective_end"])
                result = {"status": "closed"}
            else:
                if (args.cursor_source is None) != (args.cursor_sequence is None):
                    raise ContractError("invalid_cursor")
                cursor = {"source_id": args.cursor_source, "sequence": args.cursor_sequence} \
                    if args.cursor_source is not None else None
                result = observe(state, value, source_key=args.source_key, cursor=cursor)
        print(canonical(result))
        return 0
    except (OSError, sqlite3.Error, ContractError) as exc:
        reason = str(exc) if isinstance(exc, ContractError) else "storage_unavailable"
        result = {"status": "degraded", "reason": reason, "pending": True}
        if reason in ("storage_unavailable", "storage_busy") and value is not None:
            try:
                if args.command == "observe":
                    result["pending_observations"] = [validate(value)]
                elif args.command == "semantic-record" and isinstance(value, dict):
                    event = dict(value.get("event") or {})
                    event.setdefault("schema", "telemetry_event.v1")
                    event.setdefault("ts", now_utc())
                    event.setdefault("write_path", "record")
                    work = event.get("work_id")
                    registered = work if isinstance(work, str) and re.fullmatch(
                        r"PRD-[A-Za-z0-9][A-Za-z0-9._-]{0,159}", work) and (
                            args.project / "docs/product/v4/PRDs" / (work + ".md")).is_file() else None
                    result["pending_events"] = [safe_semantic(event, registered_work_id=registered)]
            except (ContractError, TypeError, ValueError):
                # Invalid/unsafe input is not a permissible pending payload.
                result["pending"] = False
                result["reason"] = "invalid_pending_input"
        print(canonical(result))
        return 1
    except Exception:
        # Unexpected bugs are visible but never become a body/path/stack dump.
        print(canonical({"status": "degraded", "reason": "internal_error",
                         "operation": args.command, "pending": True}))
        return 1
    finally:
        if state is not None:
            state.close()

if __name__ == "__main__":
    raise SystemExit(main())
