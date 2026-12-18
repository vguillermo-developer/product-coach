#!/usr/bin/env python3
"""Opt-in real S2 stack checks. No browser, native/provider run or host changes.

Requires the explicitly owned repository sandbox already prepared by approved
packaging/setup. Every Docker action checks own instance/project labels first.
All SQL/API frames, source fingerprints and test data are retained. SQLSTATE
53100 injection is labelled as such, never called a physically full host disk.
"""
import argparse
import base64
import contextlib
import copy
import hashlib
import hmac
import http.client
import json
import selectors
import socket
import subprocess
import sys
import time
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from observation_contract import canonical, otlp_logs
from observation_state import State
from observability import Stack, Transport, drain, invoke, observe


class RealStackTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sandbox = OPTIONS.sandbox.resolve()
        approved = ROOT / ".productcoach/tmp/PRD-product-coach-v4-observability-export-01/validation-sandbox/S2"
        if not cls.sandbox.is_relative_to(approved.resolve()):
            raise RuntimeError("test_root_outside_owned_sandbox")
        cls.common = cls.sandbox / "common"
        cls.env = dict(line.split("=", 1) for line in (cls.common / "stack.env").read_text().splitlines())
        if cls.env["PC_COMPOSE_PROJECT"] != "pc-obx-s2-d7b594e2":
            raise RuntimeError("foreign_compose_project")
        cls.project_name = cls.env["PC_COMPOSE_PROJECT"]
        cls.instance = cls.env["PC_INSTANCE_ID"]
        cls.definition = cls.env["PC_DEFINITION_ID"]
        cls.release = Path(cls.env["PC_RELEASE"])
        cls.evidence = cls.sandbox / "evidence" / ("stack-run-" + uuid.uuid4().hex)
        cls.evidence.mkdir()
        cls.records = []
        cls.clock = [time.time()]
        cls.state = State(cls.common / "state.sqlite3", clock=lambda: cls.clock[0], jitter=lambda: 1)
        receiver = cls.owned("receiver")
        if OPTIONS.register_owned_candidate:
            if (cls.common / "registry.json").exists():
                raise RuntimeError("registry_exists_do_not_overwrite")
            files = {path.relative_to(cls.release).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in cls.release.rglob("*") if path.is_file()}
            registry = {
                "schema": "pc_stack.v1", "instance_id": cls.instance, "definition_id": cls.definition,
                "definition_sha256": files["compose.yaml"],
                "endpoint": "http://127.0.0.1:" + cls.env["PC_RECEIVER_PORT"],
                "grafana_endpoint": "http://127.0.0.1:" + cls.env["PC_GRAFANA_PORT"],
                "compose_project": cls.project_name, "receiver_container_id": receiver["Id"],
                "receiver_generation": receiver["State"]["StartedAt"], "receiver_image": receiver["Image"],
                "env_sha256": hashlib.sha256((cls.common / "stack.env").read_bytes()).hexdigest(),
                "release_files": files,
            }
            path = cls.common / "registry.json"
            with path.open("x") as handle:
                path.chmod(0o600)
                handle.write(canonical(registry))
        cls.stack = Stack(cls.common, cls.state)
        cls.stack.inspect()
        cls.password = (cls.common / "secrets/grafana_admin_password").read_text()

    @classmethod
    def owned(cls, service):
        name = cls.project_name + "-" + service + "-1"
        value = json.loads(subprocess.check_output(["docker", "inspect", name], timeout=10))[0]
        labels = value["Config"]["Labels"]
        if labels.get("pc.instance") != cls.instance or labels.get("pc.definition") != cls.definition or \
                labels.get("com.docker.compose.project") != cls.project_name:
            raise RuntimeError("foreign_container")
        return value

    @classmethod
    def docker(cls, action, service):
        value = cls.owned(service)
        result = subprocess.run(["docker", action, value["Id"]], capture_output=True, text=True, timeout=20)
        if result.returncode:
            raise RuntimeError("owned_docker_action_failed")
        cls.records.append({"action": action, "service": service, "container_id": value["Id"],
                            "exit_code": result.returncode})

    @classmethod
    def admin(cls, sql):
        container = cls.owned("postgres")["Id"]
        result = subprocess.run(
            ["docker", "exec", container, "psql", "-U", "postgres", "-d", "pc_observations",
             "-v", "ON_ERROR_STOP=1", "-qAt", "-c", sql], capture_output=True, text=True, timeout=10)
        if result.returncode:
            raise RuntimeError("owned_admin_sql_failed")
        return result.stdout.strip()

    @classmethod
    def query(cls, sql, *, expected_status=200):
        payload = {"from": "0", "to": str(int(time.time() * 1000)), "queries": [{
            "refId": "A", "datasource": {"uid": "pc-observations", "type": "grafana-postgresql-datasource"},
            "rawSql": sql, "rawQuery": True, "format": "table"}]}
        auth = "Basic " + base64.b64encode(("admin:" + cls.password).encode()).decode()
        conn = http.client.HTTPConnection("127.0.0.1", int(cls.env["PC_GRAFANA_PORT"]), timeout=5)
        try:
            conn.request("POST", "/api/ds/query", canonical(payload).encode(),
                         {"Authorization": auth, "Content-Type": "application/json"})
            response = conn.getresponse()
            body = json.loads(response.read(1048576))
        finally:
            conn.close()
        cls.records.append({"query": sql, "http_status": response.status, "frames": body})
        if response.status != expected_status:
            raise AssertionError(("query_status", response.status, body))
        return body["results"]["A"]

    @classmethod
    def count_id(cls, record):
        # UUID shape comes from the same closed validator; no arbitrary identifier.
        identity = str(uuid.UUID(record["record_id"]))
        result = cls.query("SELECT count(*) AS records FROM pc_read.base_observations "
                           "WHERE record_id='" + identity + "'::uuid")
        return result["frames"][0]["data"]["values"][0][0]

    @classmethod
    def fixture(cls, suffix):
        project = cls.sandbox / "projects" / suffix / "same-name"
        project.mkdir(parents=True, exist_ok=True)
        invocation = invoke(project, ROOT, cls.state, harness="opencode")
        binding = {
            "schema": "pc_binding.v1", "binding_id": str(uuid.uuid4()),
            "invocation_id": invocation["invocation_id"], "project_id": invocation["project_id"],
            "native_source_instance_id": str(uuid.uuid4()), "native_session_id": str(uuid.uuid4()),
            "work_id": "00000000-0000-4000-8000-000000000201",
            "effective_start": "2026-12-11T11:00:00Z", "binding_basis": "exclusive_pc_scope",
            "runtime_provenance": invocation["runtime_provenance"]}
        cls.state.bind(binding)
        value = json.loads((ROOT / "tests/observability/fixtures/shared/observation.json").read_text())
        value.update(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()),
                     invocation_id=invocation["invocation_id"], project_id=invocation["project_id"],
                     source_instance_id=binding["native_source_instance_id"], binding_id=binding["binding_id"],
                     native_session_id=binding["native_session_id"],
                     work_id="00000000-0000-4000-8000-000000000201")
        original = observe(cls.state, value, source_key=value["measurement_id"],
                           cursor={"source_id": value["source_instance_id"], "sequence": 1})
        (cls.evidence / (original["record_id"] + ".json")).write_text(canonical(original))
        return original

    @classmethod
    def send(cls, records):
        return cls.stack.transport().send(canonical(otlp_logs(records)).encode(), deadline=time.monotonic() + 1)

    @classmethod
    def socket_send_without_full_ack(cls, records, *, read_prefix):
        body = canonical(otlp_logs(records)).encode()
        r = cls.stack.registry
        with cls.stack.ownership() as owner:
            client = cls.stack.transport()
            nonce = uuid.uuid4().hex + uuid.uuid4().hex
            status, _, proof = client._request("/pc/challenge", canonical({"nonce": nonce}).encode(),
                                               deadline=time.monotonic() + 1, cap=1024)
            expected = hmac.new(client.proof_key, canonical(
                ["pc-server-proof.v1", nonce, r["instance_id"], r["definition_id"], "pc-ingest.v1"]
            ).encode(), hashlib.sha256).hexdigest()
            if status != 200 or proof.get("nonce") != nonce or not hmac.compare_digest(proof["mac"], expected) or \
                    owner["verify"]() is not True:
                raise RuntimeError("proof_or_ownership_failed")
            connection = socket.create_connection(("127.0.0.1", client.port), timeout=1)
            wire = (f"POST /v1/logs HTTP/1.1\r\nHost: 127.0.0.1:{client.port}\r\n"
                    f"Authorization: Bearer {client.ingest_key}\r\nContent-Type: application/json\r\n"
                    f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n").encode() + body
            connection.sendall(wire)
            prefix = connection.recv(1) if read_prefix else b""
            if read_prefix:
                connection.close()
                cls.records.append({"lost_ack": "closed after one response byte; no full framed ack",
                                    "prefix_bytes": len(prefix), "record_ids": [v["record_id"] for v in records]})
                return None
            return connection

    def test_01_two_projects_concurrent_replay_and_real_frames(self):
        first, second = self.fixture("a"), self.fixture("b")
        self.assertNotEqual(first["project_id"], second["project_id"])
        self.assertEqual(first["work_id"], second["work_id"])
        with self.stack.ownership() as owner:
            @contextlib.contextmanager
            def same_held_lease():
                yield owner

            def send():
                client = self.stack.transport()
                client.ownership = same_held_lease
                return client.send(canonical(otlp_logs([first, second])).encode(), deadline=time.monotonic() + 1)
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(lambda _: send(), range(2)))
        self.assertEqual([x[0] for x in results], [200, 200])
        self.assertEqual([x[2] for x in results], [{}, {}])
        self.assertEqual((self.count_id(first), self.count_id(second)), (1, 1))
        drain(self.state, self.stack.transport())
        self.assertEqual(self.state.record_state(first["record_id"]), "acked")
        self.assertEqual(self.state.cursors()[second["source_instance_id"]], 1)
        self.__class__.first = first

    def test_02_lost_full_ack_replays_after_commit(self):
        value = self.fixture("lost-ack")
        self.socket_send_without_full_ack([value], read_prefix=True)
        self.assertEqual(self.count_id(value), 1)
        self.assertEqual(self.state.record_state(value["record_id"]), "pending")
        drain(self.state, self.stack.transport())
        self.assertEqual(self.count_id(value), 1)
        self.assertEqual(self.state.record_state(value["record_id"]), "acked")

    def test_03_conflict_rolls_back_whole_batch(self):
        original = self.fixture("conflict")
        self.assertEqual(self.send([original])[0], 200)
        drain(self.state, self.stack.transport())
        fresh = copy.deepcopy(original)
        fresh.update(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()))
        conflict = copy.deepcopy(original)
        conflict["reason"] = "incomplete"
        status, _, body = self.send([fresh, conflict])
        self.assertEqual((status, body), (400, {"message": "record_conflict"}))
        self.assertEqual(self.count_id(fresh), 0)
        self.assertEqual(self.count_id(original), 1)

    def test_04_read_only_and_disk_full_sqlstate_never_ack(self):
        for fault in ("read_only", "disk_full_sqlstate"):
            value = self.fixture(fault)
            if fault == "read_only":
                self.admin("ALTER ROLE pc_writer SET default_transaction_read_only=on")
            else:
                self.admin("""CREATE FUNCTION pc_store.pc_test_disk_full() RETURNS trigger LANGUAGE plpgsql
                    AS $$ BEGIN RAISE EXCEPTION USING ERRCODE='53100',MESSAGE='pc_test_disk_full'; END $$;
                    CREATE TRIGGER pc_test_disk_full BEFORE INSERT ON pc_store.observations
                    FOR EACH ROW EXECUTE FUNCTION pc_store.pc_test_disk_full()""")
            try:
                result = drain(self.state, self.stack.transport())
                self.assertEqual(self.state.record_state(value["record_id"]), "retry_due")
                self.assertEqual(self.count_id(value), 0)
                self.records.append({"fault": fault, "expected": "no ack; retained retry_due; store count0",
                                     "observed": result, "physical_disk_full_claim": False})
            finally:
                if fault == "read_only":
                    self.admin("ALTER ROLE pc_writer RESET default_transaction_read_only")
                else:
                    self.admin("DROP TRIGGER pc_test_disk_full ON pc_store.observations; "
                               "DROP FUNCTION pc_store.pc_test_disk_full()")
            self.clock[0] += 10
            drain(self.state, self.stack.transport())
            self.assertEqual(self.count_id(value), 1)
            self.assertEqual(self.state.record_state(value["record_id"]), "acked")

    def test_05_receiver_kill_before_commit_and_restart(self):
        value = self.fixture("before-commit")
        container = self.owned("postgres")["Id"]
        process = subprocess.Popen(
            ["docker", "exec", "-i", container, "psql", "-U", "postgres", "-d", "pc_observations", "-qAt"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            process.stdin.write(b"BEGIN;\nLOCK TABLE pc_store.observations IN ACCESS EXCLUSIVE MODE;\nSELECT 'lock-ready';\n")
            process.stdin.flush()
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                if not selector.select(3) or process.stdout.readline().strip() != b"lock-ready":
                    raise RuntimeError("owned_fault_lock_not_ready")
            connection = self.socket_send_without_full_ack([value], read_prefix=False)
            self.docker("kill", "receiver")  # COMMIT impossible while test owns table lock.
            connection.close()
        finally:
            process.stdin.write(b"COMMIT;\n")
            process.stdin.close()
            process.wait(timeout=5)
            process.stdout.close()
            process.stderr.close()
        self.assertEqual(self.count_id(value), 0)
        self.assertEqual(self.state.record_state(value["record_id"]), "pending")
        self.assertEqual(self.stack.start_now(), "starting")
        deadline = time.monotonic() + 5
        attempts = 0
        ready = False
        while attempts < 10 and time.monotonic() < deadline:
            attempts += 1
            try:
                if self.stack.health(deadline=min(deadline, time.monotonic() + 0.25)):
                    ready = True
                    break
            except (OSError, http.client.HTTPException):
                pass
            # Test-only bounded readiness interval, not a production idle poller.
            time.sleep(min(0.2, max(0, deadline - time.monotonic())))
        self.records.append({"test_only_start_readiness_attempts": attempts})
        self.assertTrue(ready)
        self.records.append({"restart_drain": drain(self.state, self.stack.transport())})
        self.assertEqual(self.count_id(value), 1)

    def test_06_reader_role_and_error_surfaces(self):
        result = self.query("SELECT current_user, current_setting('default_transaction_read_only') AS read_only")
        self.assertEqual(result["frames"][0]["data"]["values"], [["pc_reader"], ["on"]])
        for sql in ("SELECT * FROM pc_store.observations", "CREATE TABLE pc_read.forbidden(id int)",
                    "UPDATE pc_store.observations SET canonical='{}'::jsonb",
                    "SELECT pg_read_file('/run/secrets/ingest_key')"):
            result = self.query(sql, expected_status=400)
            self.assertTrue(result.get("error"))
            self.assertFalse(any(frame["data"]["values"] for frame in result.get("frames", [])))

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "state"):
            cls.state.close()
        if hasattr(cls, "evidence"):
            report = {"record_kind": "S2_actual_stack_checks", "tests": cls.records,
                      "native_observed": False, "visual_evidence": "not_provided",
                      "isolation": "unverified_accepted_risk",
                      "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                       for p in (ROOT / "observability").rglob("*") if p.is_file()},
                      "meaning": "Selected actual evidence only; no producer/QA/product approval"}
            (cls.evidence / "report.json").write_text(json.dumps(report, indent=2) + "\n")
            print("retained_evidence=" + str(cls.evidence))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sandbox", type=Path, required=True)
    parser.add_argument("--register-owned-candidate", action="store_true")
    OPTIONS, remaining = parser.parse_known_args()
    unittest.main(argv=[sys.argv[0], *remaining])
