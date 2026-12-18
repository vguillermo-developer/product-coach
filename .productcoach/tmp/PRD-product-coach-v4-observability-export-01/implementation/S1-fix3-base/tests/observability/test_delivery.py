"""S1-C2: contract client only; HTTP success is NOT PostgreSQL evidence."""
import json
import contextlib
import hashlib
import hmac
import http.client
import io
import secrets
import sqlite3
import threading
import uuid
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock

from tests.observability.test_contract import ROOT, observation
from tests.observability.test_state import StateCase
from observation_contract import ContractError, canonical
from observability import drain, Transport
from observation_state import State


class FakeTransport:
    def __init__(self, response=(200, {}, {}), authorized=True):
        self.response = response
        self.authorized = authorized
        self.sends = []

    def send(self, body, *, deadline):
        if not self.authorized:
            raise ContractError("ownership_unknown")
        self.sends.append(json.loads(body))
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


class DeliveryTest(StateCase):
    def test_fix2_mixed_project_delivery_updates_only_each_owner_checkpoint(self):
        from observability import invoke, observe
        from tests.observability.test_state import StateTest
        originals = []
        for name in ("A", "B"):
            project = self.root / name
            project.mkdir()
            binding, receipt, value = StateTest.native_fixture(self, self.state, project)
            source = value["source_instance_id"]
            original = observe(self.state, value, source_key=value["measurement_id"],
                               cursor={"source_id": source, "sequence": 7})
            originals.append((project, original, binding, receipt))
        drain(self.state, FakeTransport(), clock=lambda: self.clock[0])
        for project, original, binding, receipt in originals:
            checkpoint = State(project / ".productcoach/observability/outbox.sqlite3")
            try:
                self.assertEqual(checkpoint.record_state(original["record_id"]), "acked")
                self.assertEqual(checkpoint.cursors(), {original["source_instance_id"]: 7})
                self.assertEqual(checkpoint.db.execute("SELECT COUNT(*) FROM observations").fetchone()[0], 1)
                self.assertEqual(checkpoint.bind(binding), receipt)
                other = next(x for x in originals if x[0] != project)
                self.assertIsNone(checkpoint.record_state(other[1]["record_id"]))
                self.assertIsNone(checkpoint.db.execute("SELECT 1 FROM bindings WHERE id=?",
                                                        (other[2]["binding_id"],)).fetchone())
            finally:
                checkpoint.close()

    def test_f003_real_parser_requires_complete_unambiguous_response_framing(self):
        cases = [
            (b"Content-Length: 2\r\n", b"{}", "acked"),
            (b"Content-Length: 100\r\n", b"{}", "retry_due"),
            (b"Content-Length: CONTENT_MARKER/private\r\n", b"{}", "retry_due"),
            (b"Content-Length: 2\r\nContent-Length: 100\r\n", b"{}", "retry_due"),
            (b"Transfer-Encoding: chunked\r\nContent-Length: 2\r\n", b"2\r\n{}\r\n0\r\n\r\n", "retry_due"),
            (b"Transfer-Encoding: chunked\r\n", b"2\r\n{}\r\n", "retry_due"),
            (b"Transfer-Encoding: chunked\r\n", b"2\r\n{}\r\n0\r\n\r\n", "retry_due"),
            (b"", b"{}", "retry_due"),
        ]
        instance, definition = str(uuid.uuid4()), str(uuid.uuid4())
        key, ingest = secrets.token_bytes(32), secrets.token_hex(32)
        for framing, payload, expected in cases:
            with self.subTest(framing=framing, payload=payload):
                requests = []

                class Wire:
                    def settimeout(self, _):
                        return None

                    def shutdown(self, _):
                        return None

                    def makefile(self, _):
                        return io.BytesIO(self.response)

                class Connection:
                    def __init__(self, *_args, **_kwargs):
                        self.sock = Wire()

                    def connect(self):
                        return None

                    def request(self, method, path, *, body, headers):
                        requests.append(path)
                        if path == "/pc/challenge":
                            nonce = json.loads(body)["nonce"]
                            response = canonical({"nonce": nonce, "instance_id": instance,
                                "definition_id": definition, "contract": "pc-ingest.v1",
                                "mac": hmac.new(key, canonical([
                                    "pc-server-proof.v1", nonce, instance, definition, "pc-ingest.v1"
                                ]).encode(), hashlib.sha256).hexdigest()}).encode()
                            head = b"Content-Length: " + str(len(response)).encode() + b"\r\n"
                        else:
                            head, response = framing, payload
                        self.sock.response = b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n" + \
                            head + b"Connection: close\r\n\r\n" + response

                    def getresponse(self):
                        response = http.client.HTTPResponse(self.sock)
                        response.begin()
                        return response

                    def close(self):
                        return None

                @contextlib.contextmanager
                def ownership():
                    yield {"generation": "fixture-generation", "verify": lambda: True}

                transport = Transport("http://127.0.0.1:4318", instance_id=instance,
                    definition_id=definition, proof_key=key, ingest_key=ingest, ownership=ownership)
                value = observation(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()),
                                    source_instance_id=str(uuid.uuid4()))
                self.state.enqueue(value, cursor={"source_id": value["source_instance_id"], "sequence": 7})
                with mock.patch("http.client.HTTPConnection", Connection):
                    result = drain(self.state, transport)
                self.assertNotIn("CONTENT_MARKER", json.dumps(result))
                self.assertEqual(self.state.record_state(value["record_id"]), expected)
                self.assertEqual(self.state.cursors().get(value["source_instance_id"]),
                                 7 if expected == "acked" else None)
                self.assertEqual(requests, ["/pc/challenge", "/v1/logs"])
                self.clock[0] += 400

    def test_response_matrix_never_false_ack(self):
        for response, expected in [
                ((200, {}, {}), "acked"),
                ((200, {}, {"partialSuccess": {"rejectedLogRecords": "0"}}), "uncertain_partial"),
                ((200, {}, {"unexpected": "CONTENT_MARKER"}), "blocked"),
                ((400, {}, {"message": "CONTENT_MARKER"}), "blocked"),
                ((403, {}, {}), "blocked"), ((429, {"Retry-After": "30"}, {}), "retry_due"),
                ((503, {}, {}), "retry_due")]:
            with self.subTest(response=response):
                value = observation(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()))
                self.state.enqueue(value)
                transport = FakeTransport(response)
                drain(self.state, transport, clock=lambda: self.clock[0])
                self.assertEqual(self.state.record_state(value["record_id"]), expected)
                self.assertEqual(len(transport.sends), 1)

    def test_lost_ack_backoff_reopen_one_batch(self):
        self.state.enqueue(observation())
        transport = FakeTransport(TimeoutError("CONTENT_MARKER"))
        drain(self.state, transport, clock=lambda: self.clock[0])
        self.assertEqual(self.state.record_state(observation()["record_id"]), "retry_due")
        drain(self.state, transport, clock=lambda: self.clock[0])
        self.assertEqual(len(transport.sends), 1)
        self.clock[0] += 400
        transport.response = (200, {}, {})
        drain(self.state, transport, clock=lambda: self.clock[0])
        self.assertEqual(len(transport.sends), 2)
        self.assertEqual(transport.sends[0], transport.sends[1])

    def test_ownership_denial_and_budget_no_payload_send(self):
        self.state.enqueue(observation())
        transport = FakeTransport(authorized=False)
        result = drain(self.state, transport, budget_seconds=0, clock=lambda: self.clock[0])
        self.assertEqual(result["sent"], 0)
        drain(self.state, transport, clock=lambda: self.clock[0])
        self.assertEqual(transport.sends, [])
        self.assertEqual(self.state.record_state(observation()["record_id"]), "blocked")

    def test_denied_transport_is_permanent_not_unchanged_automatic_retry(self):
        self.state.enqueue(observation())
        transport = FakeTransport(PermissionError("CONTENT_MARKER"))
        drain(self.state, transport, clock=lambda: self.clock[0])
        self.clock[0] += 400
        drain(self.state, transport, clock=lambda: self.clock[0])
        self.assertEqual(len(transport.sends), 1)
        self.assertEqual(self.state.record_state(observation()["record_id"]), "blocked")

    def test_oversized_singleton_retained_no_send(self):
        self.state.enqueue(observation())
        transport = FakeTransport()
        drain(self.state, transport, max_bytes=8, clock=lambda: self.clock[0])
        self.assertEqual(self.state.record_state(observation()["record_id"]), "blocked")
        self.assertEqual(self.state.status()["observations"], 1)
        self.assertEqual(transport.sends, [])

    def test_endpoint_policy_rejects_nonloopback_and_default_unknown_owner(self):
        for endpoint in ("http://localhost:4318", "https://example.com", "http://127.0.0.1:4318/evil",
                         "http://user:password@127.0.0.1:4318"):
            with self.assertRaises(ContractError):
                Transport(endpoint, instance_id=observation()["project_id"],
                          definition_id=observation()["source_instance_id"])
        transport = Transport("http://127.0.0.1:4318", instance_id=observation()["project_id"],
                              definition_id=observation()["source_instance_id"])
        with mock.patch("http.client.HTTPConnection") as connection:
            with self.assertRaises(ContractError):
                transport.send(b"{}", deadline=1)
            connection.assert_not_called()

    def test_actual_owned_contract_server_proof_then_logs_and_fake_listener_rejection(self):
        proof_key, ingest_key = secrets.token_bytes(32), secrets.token_hex(32)
        instance, definition = str(uuid.uuid4()), str(uuid.uuid4())
        seen, invalid, lose_ack, stored = [], [False], [False], {}

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass  # Deliberately disable base class body/header/path logging in fixture.

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                seen.append((self.path, body, self.headers.get("Authorization")))
                if self.path == "/pc/challenge":
                    nonce = body["nonce"]
                    response = {"nonce": nonce, "instance_id": instance, "definition_id": definition,
                                "contract": "pc-ingest.v1",
                                "mac": hmac.new(proof_key, canonical([
                                    "pc-server-proof.v1", nonce, instance, definition, "pc-ingest.v1"
                                ]).encode(), hashlib.sha256).hexdigest()}
                    if invalid[0]:
                        response["nonce"] = secrets.token_hex(32)
                else:
                    records = body["resourceLogs"][0]["scopeLogs"][0]["logRecords"]
                    selected = [json.loads(record["body"]["stringValue"]) for record in records]
                    # In-memory contract receiver ONLY, not final-store durability.
                    for record in selected:
                        previous = stored.get(record["record_id"])
                        if previous is not None and previous != record:
                            raise AssertionError("fixture record conflict")
                    stored.update({record["record_id"]: record for record in selected})
                    if lose_ack[0]:
                        lose_ack[0] = False
                        self.close_connection = True
                        self.connection.close()
                        return
                    response = {}
                encoded = canonical(response).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        worker = threading.Thread(target=server.serve_forever)
        worker.start()
        checks = []

        @contextlib.contextmanager
        def ownership():
            with self.state.lease("lifecycle"):
                def verify():
                    checks.append("verified")
                    return True
                yield {"generation": "fixture-generation", "verify": verify}

        try:
            transport = Transport(f"http://127.0.0.1:{server.server_port}", instance_id=instance,
                                  definition_id=definition, proof_key=proof_key, ingest_key=ingest_key,
                                  ownership=ownership)
            self.state.enqueue(observation())
            drain(self.state, transport)
            self.assertEqual(self.state.record_state(observation()["record_id"]), "acked")
            self.assertEqual([x[0] for x in seen], ["/pc/challenge", "/v1/logs"])
            self.assertEqual(set(seen[0][1]), {"nonce"})
            self.assertIsNone(seen[0][2])
            self.assertEqual(seen[1][2], "Bearer " + ingest_key)
            self.assertEqual(len(checks), 2)
            seen.clear()
            invalid[0] = True
            value = observation(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()))
            self.state.enqueue(value)
            drain(self.state, transport)
            self.assertEqual([x[0] for x in seen], ["/pc/challenge"])
            self.assertEqual(self.state.record_state(value["record_id"]), "blocked")
            invalid[0], lose_ack[0] = False, True
            seen.clear()
            replayed = observation(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()))
            source = replayed["source_instance_id"]
            self.state.enqueue(replayed, cursor={"source_id": source, "sequence": 10})
            drain(self.state, transport)
            self.assertEqual(self.state.record_state(replayed["record_id"]), "retry_due")
            self.assertEqual(self.state.cursors(), {})
            self.state.close()
            self.state = State(self.root / "state.sqlite3", clock=lambda: self.clock[0], jitter=lambda: 1.0)
            self.clock[0] += 400
            drain(self.state, transport)
            self.assertEqual(self.state.record_state(replayed["record_id"]), "acked")
            self.assertEqual(self.state.cursors(), {source: 10})
            self.assertEqual(len(stored), 2)
            self.assertEqual([x[0] for x in seen],
                             ["/pc/challenge", "/v1/logs", "/pc/challenge", "/v1/logs"])
            self.assertEqual(seen[1][1], seen[3][1])
        finally:
            server.shutdown()
            worker.join(timeout=3)
            server.server_close()

    def test_both_persistence_paths_denied_returns_safe_pending_metadata(self):
        blocked = self.root / "CONTENT_MARKER-blocked"
        blocked.write_text("not a directory")
        command = [sys.executable, "-B", str(ROOT / "tools/observability.py"), "observe",
                   "--project", str(blocked / "project"), "--runtime-root", str(ROOT),
                   "--observability-root", str(blocked / "global")]
        result = subprocess.run(command, input=json.dumps(observation()), capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["pending_observations"], [observation()])
        self.assertNotIn("CONTENT_MARKER", result.stdout + result.stderr)

    def test_stdout_invalid_input_is_safe_and_does_not_create_queue(self):
        command = [sys.executable, "-B", str(ROOT / "tools/observability.py"), "observe",
                   "--project", str(self.root / "project"), "--runtime-root", str(ROOT),
                   "--observability-root", str(self.root / "global")]
        result = subprocess.run(command, input='{"CONTENT_MARKER":NaN}', capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["reason"], "invalid_number")
        self.assertNotIn("CONTENT_MARKER", result.stdout + result.stderr)
        self.assertFalse((self.root / "global").exists())

    def test_incomplete_stdin_cannot_block_inline_helper(self):
        command = [sys.executable, "-B", str(ROOT / "tools/observability.py"), "observe",
                   "--project", str(self.root / "project"), "--runtime-root", str(ROOT),
                   "--observability-root", str(self.root / "global")]
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE)
        try:
            process.stdin.write(b'{"CONTENT_MARKER":')
            process.stdin.flush()
            process.wait(timeout=2)
            stdout = process.stdout.read().decode()
            stderr = process.stderr.read().decode()
            self.assertEqual(process.returncode, 1)
            self.assertEqual(json.loads(stdout)["reason"], "input_deadline")
            self.assertNotIn("CONTENT_MARKER", stdout + stderr)
        finally:
            process.stdin.close()
            process.stdout.close()
            process.stderr.close()
            if process.returncode is None:
                process.kill()
                process.wait(timeout=2)

    def test_usage_error_does_not_reflect_untrusted_argv(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "tools/observability.py"),
                                 "CONTENT_MARKER/private/path"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("CONTENT_MARKER", result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stderr)["reason"], "usage_error")

    def test_total_deadline_interrupts_trickle_header_wait_before_any_secret(self):
        closed, paths = threading.Event(), []

        class Wire:
            def settimeout(self, _):
                return None

            def shutdown(self, _):
                closed.set()

        class Connection:
            def __init__(self, *_args, **_kwargs):
                self.sock = Wire()

            def connect(self):
                return None

            def request(self, method, path, **kwargs):
                paths.append(path)
                self_headers = kwargs["headers"]
                if "Authorization" in self_headers:
                    raise AssertionError("secret sent before proof")

            def getresponse(self):
                if not closed.wait(timeout=1):
                    raise AssertionError("deadline did not interrupt header wait")
                raise http.client.RemoteDisconnected()

            def close(self):
                closed.set()

        @contextlib.contextmanager
        def ownership():
            yield {"generation": "fixture-generation", "verify": lambda: True}

        transport = Transport("http://127.0.0.1:4318", instance_id=str(uuid.uuid4()),
                              definition_id=str(uuid.uuid4()), proof_key=secrets.token_bytes(32),
                              ingest_key=secrets.token_hex(32), ownership=ownership)
        self.state.enqueue(observation())
        with mock.patch("http.client.HTTPConnection", Connection):
            drain(self.state, transport, budget_seconds=0.05)
        self.assertEqual(paths, ["/pc/challenge"])
        self.assertEqual(self.state.record_state(observation()["record_id"]), "retry_due")

    def test_local_ack_storage_failure_keeps_cursor_and_replays_original(self):
        source = observation()["source_instance_id"]
        self.state.enqueue(observation(), cursor={"source_id": source, "sequence": 7})
        first = FakeTransport()
        original_send = first.send

        def fail_local_ack(body, *, deadline):
            response = original_send(body, deadline=deadline)
            self.state.db.set_authorizer(lambda action, table, *_: sqlite3.SQLITE_DENY
                                         if action == sqlite3.SQLITE_UPDATE and table == "observations"
                                         else sqlite3.SQLITE_OK)
            return response

        first.send = fail_local_ack
        try:
            with self.assertRaises(ContractError) as caught:
                drain(self.state, first, clock=lambda: self.clock[0])
            self.assertEqual(str(caught.exception), "storage_unavailable")
            self.assertEqual(self.state.cursors(), {})
            self.assertEqual(self.state.record_state(observation()["record_id"]), "in_flight")
        finally:
            self.state.db.set_authorizer(None)
        self.clock[0] += 3
        second = FakeTransport()
        drain(self.state, second, clock=lambda: self.clock[0])
        self.assertEqual(first.sends, second.sends)
        self.assertEqual(self.state.cursors(), {source: 7})
