"""S1-C1/C2: durable receipts, revisions, warnings and bounded lock semantics."""
import json
import contextlib
import shutil
import sqlite3
import tempfile
import unittest
import uuid
import subprocess
import sys
from unittest import mock
from pathlib import Path

from tests.observability.test_contract import ROOT, observation
from observation_contract import ContractError
from observation_state import State, open_state

SCRATCH = ROOT / ".productcoach/tmp/PRD-product-coach-v4-observability-export-01/validation-sandbox"


class StateCase(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.root = Path(self.tmp.name)
        self.clock = [1000.0]
        self.state = State(self.root / "state.sqlite3", clock=lambda: self.clock[0], jitter=lambda: 1.0)

    def tearDown(self):
        self.state.close()
        self.tmp.cleanup()


class StateTest(StateCase):
    def physical_owner_fixture(self, base=None):
        from observability import invoke
        base = base or self.root
        base.mkdir(parents=True, exist_ok=True)
        common, a, b = base / "owner-common", base / "owner-A", base / "owner-B"
        a.mkdir()
        b.mkdir()
        state, _ = open_state(common, a)
        invoke(a, ROOT, state, harness="opencode")
        state.close()
        state, _ = open_state(common, b)
        invocation = invoke(b, ROOT, state, harness="opencode")
        state.close()
        request = self.semantic_request(invocation)
        request["event"]["ts"] = "2026-12-16T17:00:00Z"
        return common, a, b, request

    def owner_database_snapshot(self, *paths):
        result = []
        for path in paths:
            with contextlib.closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
                contents = list(db.iterdump())
            result.append((path.read_bytes(), contents))
        return result

    def test_fix5_foreign_private_main_rejects_before_all_imports_and_v1(self):
        from observability import semantic_record
        import telemetry
        common, a, b, request = self.physical_owner_fixture()
        paths = [root / ".productcoach/observability/outbox.sqlite3" for root in (a, b)]
        paths.append(common / "state.sqlite3")
        state = State(paths[0])
        before = self.owner_database_snapshot(*paths)
        legacy = [telemetry.events_path(root, request["event"]["work_id"]) for root in (a, b)]
        legacy_before = [path.read_bytes() if path.exists() else None for path in legacy]
        changes, project_root, peer = state.db.total_changes, state.project_root, state.peer_path
        try:
            with mock.patch.object(state, "coordinate", side_effect=AssertionError("mutating guard")):
                with self.assertRaises(ContractError) as caught:
                    semantic_record(b, state, request)
            self.assertEqual(str(caught.exception), "binding_scope_conflict")
            self.assertEqual(state.db.total_changes, changes)
            self.assertEqual((state.project_root, state.peer_path), (project_root, peer))
            self.assertEqual(self.owner_database_snapshot(*paths), before)
            self.assertEqual([path.read_bytes() if path.exists() else None for path in legacy], legacy_before)
        finally:
            state.close()

    def test_fix5_correct_private_shared_common_and_rooted_cli_preserve_original(self):
        from observability import semantic_record
        import telemetry
        common, a, b, request = self.physical_owner_fixture()
        a_path, b_path = [root / ".productcoach/observability/outbox.sqlite3" for root in (a, b)]
        a_before = self.owner_database_snapshot(a_path)
        state = State(b_path)
        try:
            receipt = semantic_record(b, state, request)
            self.assertEqual(receipt["outcome"], "committed")
            original = json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0])
            self.assertEqual(semantic_record(b, state, request), receipt)
        finally:
            state.close()
        legacy = telemetry.events_path(b, request["event"]["work_id"])
        legacy_bytes = legacy.read_bytes()
        state = State(common / "state.sqlite3")
        try:
            self.assertEqual(semantic_record(b, state, request), receipt)
            self.assertEqual(json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0]), original)
        finally:
            state.close()
        command = [sys.executable, "-B", str(ROOT / "tools/observability.py"), "semantic-record",
                   "--project", str(b), "--runtime-root", str(ROOT), "--observability-root", str(common)]
        for fallback in (False, True):
            if fallback:
                common.rename(self.root / "saved-owner-common")
                common.write_text("offline")
            result = subprocess.run(command, input=json.dumps(request), capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout), receipt)
            self.assertEqual(legacy.read_bytes(), legacy_bytes)
            # CLI bootstrap may reopen an existing ledger; assert all its data,
            # not SQLite's independent bootstrap header bookkeeping.
            self.assertEqual(self.owner_database_snapshot(a_path)[0][1], a_before[0][1])

    def test_fix5_main_identity_is_not_a_label_and_is_revalidated_under_lock(self):
        from observability import semantic_record
        import telemetry
        for phase in ("entry_label", "locked_change"):
            with self.subTest(phase=phase):
                common, a, b, request = self.physical_owner_fixture(self.root / phase)
                a_path, b_path = [root / ".productcoach/observability/outbox.sqlite3" for root in (a, b)]
                state = State(a_path if phase == "entry_label" else b_path)
                selected = state.path
                before = self.owner_database_snapshot(a_path, b_path, common / "state.sqlite3")
                legacy = [telemetry.events_path(root, request["event"]["work_id"]) for root in (a, b)]
                legacy_before = [path.read_bytes() if path.exists() else None for path in legacy]
                changes = state.db.total_changes
                real_transaction = state.transaction

                @contextlib.contextmanager
                def change_declared_main_under_lock():
                    with real_transaction():
                        state.path = a_path
                        try:
                            yield
                        finally:
                            state.path = selected

                try:
                    if phase == "entry_label":
                        # The actual connection still holds A; neither of these
                        # mutable labels is proof that its main belongs to B.
                        state.path, state.project_root = b_path, b
                    with mock.patch.object(state, "transaction", change_declared_main_under_lock) \
                            if phase == "locked_change" else contextlib.nullcontext():
                        with self.assertRaises(ContractError) as caught:
                            semantic_record(b, state, request)
                    self.assertEqual(str(caught.exception), "binding_scope_conflict")
                    self.assertEqual(state.db.total_changes, changes)
                    self.assertEqual(self.owner_database_snapshot(a_path, b_path, common / "state.sqlite3"), before)
                    self.assertEqual([path.read_bytes() if path.exists() else None for path in legacy], legacy_before)
                finally:
                    state.path = selected
                    state.close()

    def test_fix4_canonical_unknown_has_zero_assignments_then_exact_original_recovery(self):
        self.canonical_admission_recovery_case()

    def test_fix4_preregistered_canonical_work_does_not_prove_event_absence(self):
        self.canonical_admission_recovery_case(preregistered=True)

    def canonical_admission_recovery_case(self, *, preregistered=False):
        from observability import invoke, semantic_record
        import telemetry
        project, common = self.root / "canonical-project", self.root / "canonical-common"
        docs = project / "docs/product/v4/PRDs"
        docs.mkdir(parents=True)
        work = "PRD-fix4-canonical-01"
        (docs / (work + ".md")).write_text("# Synthetic canonical fixture\n")
        state, _ = open_state(common, project)
        invocation = invoke(project, ROOT, state, harness="opencode")
        self.assertEqual(state.db.execute("SELECT COUNT(*) FROM mappings WHERE kind='work'").fetchone()[0], 0)
        if preregistered:
            state.register_work(invocation["project_id"], work, project)
        initial_aliases = [dict(row) for row in state.db.execute(
            "SELECT * FROM mappings ORDER BY namespace,kind,logical_id")]
        state.close()
        storage = project / ".productcoach/observability"
        saved = project / ".productcoach/previous-observability"
        storage.rename(saved)
        storage.write_text("checkpoint unavailable")
        state, _ = open_state(common, project)
        request = self.semantic_request(invocation)
        request["event"].update(work_id=work, trace_id=work, ts="2026-12-16T10:00:00Z")
        try:
            receipt = semantic_record(project, state, request)
            self.assertEqual(receipt["outcome"], "committed")
            original = json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0])
            mappings = [dict(row) for row in state.db.execute("SELECT * FROM mappings ORDER BY namespace,kind,logical_id")]
            w1 = next(row["mapped_id"] for row in mappings if row["kind"] == "work")
        finally:
            state.close()
        legacy = telemetry.events_path(project, work)
        legacy_bytes = legacy.read_bytes()
        storage.unlink()
        saved.rename(storage)
        common.rename(self.root / "original-common")
        common.write_text("offline")
        for _ in range(2):
            state, _ = open_state(common, project)
            try:
                # The semantic consumer must not use a mutating getter before
                # deciding that this read-only preflight is uncertain.
                before = state.db.total_changes
                with mock.patch.object(state, "coordinate", wraps=state.coordinate) as coordinate, \
                        mock.patch.object(state, "shared_get", side_effect=AssertionError("mutating getter")), \
                        mock.patch.object(state, "register_work", side_effect=AssertionError("work allocation")), \
                        mock.patch.object(state, "semantic_original", side_effect=AssertionError("import getter")):
                    with self.assertRaises(ContractError) as caught:
                        semantic_record(project, state, request)
                self.assertEqual(str(caught.exception), "storage_unavailable")
                for table in ("mappings", "semantics", "observations", "bindings"):
                    self.assertEqual(state.db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0],
                                     len(initial_aliases) if table == "mappings" else 0, table)
                self.assertEqual([dict(row) for row in state.db.execute(
                    "SELECT * FROM mappings ORDER BY namespace,kind,logical_id")], initial_aliases)
                self.assertEqual(coordinate.call_count, 0)
                self.assertEqual(state.db.total_changes, before)
                self.assertEqual(legacy.read_bytes(), legacy_bytes)
            finally:
                state.close()
        common.unlink()
        (self.root / "original-common").rename(common)
        for _ in range(2):
            state, _ = open_state(common, project)
            try:
                self.assertEqual(semantic_record(project, state, request), receipt)
                self.assertEqual(json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0]), original)
                self.assertEqual([dict(row) for row in state.db.execute(
                    "SELECT * FROM mappings ORDER BY namespace,kind,logical_id")], mappings)
                self.assertEqual(state.db.execute("SELECT mapped_id FROM mappings WHERE kind='work'").fetchone()[0], w1)
                self.assertEqual(state.status()["observations"], 1)
                self.assertEqual(state.cursors(), {})
                self.assertEqual(legacy.read_bytes(), legacy_bytes)
            finally:
                state.close()

    def test_fix4_joint_canonical_reservation_rolls_back_or_survives_append_failure(self):
        from observability import invoke, semantic_record
        import telemetry
        for mode in ("fresh_fallback", "common_only"):
            with self.subTest(mode=mode):
                base = self.root / mode
                project, common = base / "project", base / "common"
                docs = project / "docs/product/v4/PRDs"
                docs.mkdir(parents=True)
                work = "PRD-joint-reservation-01"
                (docs / (work + ".md")).write_text("# Synthetic work\n")
                if mode == "fresh_fallback":
                    common.write_text("offline")
                else:
                    (project / ".productcoach").mkdir()
                    (project / ".productcoach/observability").write_text("checkpoint denied")
                state, _ = open_state(common, project)
                invocation = invoke(project, ROOT, state, harness="opencode")
                request = self.semantic_request(invocation)
                request["event"].update(work_id=work, trace_id=work, ts="2026-12-16T10:00:00Z")
                original_write = state.shared_write
                trace = []
                state.db.set_trace_callback(trace.append)

                def fail_joint_write(table, row):
                    if table == "mappings" and row["kind"] == "span":
                        raise ContractError("storage_unavailable")
                    return original_write(table, row)

                try:
                    with mock.patch.object(state, "shared_write", side_effect=fail_joint_write):
                        with self.assertRaises(ContractError):
                            semantic_record(project, state, request)
                    for table in ("mappings", "semantics", "observations", "bindings"):
                        self.assertEqual(state.db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0], 0)
                    self.assertFalse(telemetry.events_path(project, work).exists())
                    self.assertNotIn("COMMIT", trace)
                    trace.clear()
                    with mock.patch.object(telemetry, "record", side_effect=PermissionError()):
                        pending = semantic_record(project, state, request)
                    self.assertEqual(pending["outcome"], "pending")
                    self.assertEqual(trace.count("COMMIT"), 1)
                    assignments = [dict(row) for row in state.db.execute(
                        "SELECT * FROM mappings ORDER BY namespace,kind,logical_id")]
                    self.assertEqual({row["kind"] for row in assignments},
                                     {"work", "trace", "span", "semantic_reservation"})
                    intent = dict(state.db.execute("SELECT * FROM semantics").fetchone())
                    self.assertEqual(state.status()["observations"], 0)
                finally:
                    state.close()
                state, _ = open_state(common, project)
                try:
                    completed = semantic_record(project, state, request)
                    self.assertEqual(completed["receipt_id"], pending["receipt_id"])
                    self.assertEqual(completed["nonce"], pending["nonce"])
                    self.assertEqual(completed["outcome"], "committed")
                    self.assertEqual(assignments, [dict(row) for row in state.db.execute(
                        "SELECT * FROM mappings ORDER BY namespace,kind,logical_id")])
                    self.assertEqual(state.db.execute("SELECT body FROM semantics").fetchone()[0], intent["body"])
                    self.assertEqual(len(telemetry.events_path(project, work).read_text().splitlines()), 1)
                finally:
                    state.close()

    def test_fix4_changed_read_set_is_pending_without_a_stale_assignment(self):
        from observability import invoke, semantic_record
        project, common = self.root / "project", self.root / "common"
        docs = project / "docs/product/v4/PRDs"
        docs.mkdir(parents=True)
        work = "PRD-read-set-01"
        (docs / (work + ".md")).write_text("# Synthetic work\n")
        state, _ = open_state(common, project)
        invocation = invoke(project, ROOT, state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"].update(work_id=work, trace_id=work, ts="2026-12-16T10:00:00Z")
        real_transaction, competing = state.transaction, str(uuid.uuid4())

        @contextlib.contextmanager
        def interleave_before_lock():
            with contextlib.closing(sqlite3.connect(state.path, isolation_level=None)) as other:
                other.execute("INSERT INTO mappings VALUES(?,?,?,?)",
                              (invocation["project_id"], "work", work, competing))
            with real_transaction():
                yield

        try:
            with mock.patch.object(state, "transaction", interleave_before_lock):
                with self.assertRaises(ContractError) as caught:
                    semantic_record(project, state, request)
            self.assertEqual(str(caught.exception), "storage_busy")
            self.assertEqual([row[0] for row in state.db.execute("SELECT mapped_id FROM mappings")], [competing])
            self.assertEqual(state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0], 0)
            self.assertEqual(semantic_record(project, state, request)["work_id"], competing)
            self.assertEqual(state.db.execute("SELECT COUNT(*) FROM mappings WHERE kind='work'").fetchone()[0], 1)
        finally:
            state.close()

    def test_fix4_readonly_deadline_and_known_path_cap_never_allocate(self):
        from observability import invoke, semantic_record
        project = self.root / "project"
        docs = project / "docs/product/v4/PRDs"
        docs.mkdir(parents=True)
        work = "PRD-admission-budget-01"
        (docs / (work + ".md")).write_text("# Synthetic work\n")
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"].update(work_id=work, trace_id=work, ts="2026-12-16T10:00:00Z")
        before = self.state.db.total_changes
        with mock.patch("observation_state.time.monotonic", side_effect=range(100000)):
            with self.assertRaises(ContractError) as caught:
                semantic_record(project, self.state, request)
        self.assertEqual(str(caught.exception), "storage_busy")
        self.assertEqual(self.state.db.total_changes, before)
        paths = [self.root / ("missing-upstream-" + str(index)) for index in range(9)]
        for path in paths:
            self.state.db.execute("INSERT INTO known_ledgers(id,path,project_anchor) VALUES(?,?,'')",
                                  (str(uuid.uuid4()), str(path)))
        before = self.state.db.total_changes
        with self.assertRaises(ContractError) as caught:
            semantic_record(project, self.state, request)
        self.assertEqual(str(caught.exception), "storage_busy")
        self.assertEqual(self.state.db.total_changes, before)
        self.assertTrue(all(not path.exists() for path in paths))
        for table in ("mappings", "semantics", "observations", "bindings"):
            self.assertEqual(self.state.db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0], 0)

    def test_fix4_concurrent_canonical_writers_publish_one_assignment_and_fact(self):
        from observability import invoke, semantic_record
        import telemetry
        project, common = self.root / "project", self.root / "common"
        docs = project / "docs/product/v4/PRDs"
        docs.mkdir(parents=True)
        work = "PRD-concurrent-admission-01"
        (docs / (work + ".md")).write_text("# Synthetic work\n")
        state, _ = open_state(common, project)
        invocation = invoke(project, ROOT, state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"].update(work_id=work, trace_id=work, ts="2026-12-16T10:00:00Z")
        state.close()
        command = [sys.executable, "-B", str(ROOT / "tools/observability.py"), "semantic-record",
                   "--project", str(project), "--runtime-root", str(ROOT), "--observability-root", str(common)]
        processes = [subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True) for _ in range(2)]
        for process in processes:
            process.stdin.write(json.dumps(request))
            process.stdin.close()
            process.stdin = None
        results = []
        for process in processes:
            stdout, stderr = process.communicate(timeout=10)
            self.assertIn(process.returncode, (0, 1), stderr)
            result = json.loads(stdout)
            if process.returncode:
                self.assertIn(result["reason"], ("storage_busy", "storage_unavailable"))
                self.assertEqual(result["pending_events"][0]["event_id"], request["event"]["event_id"])
            else:
                results.append(result)
        state, _ = open_state(common, project)
        try:
            receipt = semantic_record(project, state, request)
            for result in results:
                self.assertEqual(result["receipt_id"], receipt["receipt_id"])
            self.assertEqual(state.db.execute("SELECT COUNT(*) FROM mappings WHERE kind='work'").fetchone()[0], 1)
            self.assertEqual(state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0], 1)
            self.assertEqual(state.status()["observations"], 1)
            self.assertEqual(len(telemetry.events_path(project, work).read_text().splitlines()), 1)
        finally:
            state.close()

    def test_fix4_real_work_trace_intent_conflicts_preserve_both_facts(self):
        from observability import invoke, semantic_record
        for kind in ("work", "trace", "intent"):
            with self.subTest(kind=kind):
                project, common = self.root / kind / "project", self.root / kind / "common"
                docs = project / "docs/product/v4/PRDs"
                docs.mkdir(parents=True)
                work = "PRD-real-conflict-01"
                (docs / (work + ".md")).write_text("# Synthetic work\n")
                state, _ = open_state(common, project)
                invocation = invoke(project, ROOT, state, harness="opencode")
                request = self.semantic_request(invocation)
                request["event"].update(work_id=work, trace_id=work, ts="2026-12-16T10:00:00Z")
                semantic_record(project, state, request)
                peer = State(project / ".productcoach/observability/outbox.sqlite3")
                try:
                    if kind == "intent":
                        row = peer.db.execute("SELECT namespace,event_id,body FROM semantics").fetchone()
                        changed = json.loads(row["body"])
                        changed["event"]["actor_id"] = "A4"
                        peer.db.execute("UPDATE semantics SET body=? WHERE namespace=? AND event_id=?",
                                        (json.dumps(changed), row["namespace"], row["event_id"]))
                    else:
                        peer.db.execute("UPDATE mappings SET mapped_id=? WHERE kind=?",
                                        (str(uuid.uuid4()) if kind == "work" else uuid.uuid4().hex, kind))
                    before_main, before_peer = list(state.db.iterdump()), list(peer.db.iterdump())
                    with self.assertRaises(ContractError):
                        semantic_record(project, state, request)
                    self.assertEqual(list(state.db.iterdump()), before_main)
                    self.assertEqual(list(peer.db.iterdump()), before_peer)
                finally:
                    peer.close()
                    state.close()

    def semantic_common_only_fixture(self, *, other_work=False, with_binding=False):
        from observability import invoke, semantic_record
        import telemetry
        project, common = self.root / "semantic-project", self.root / "semantic-common"
        project.mkdir()
        state, _ = open_state(common, project)
        invocation = invoke(project, ROOT, state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"]["ts"] = "2026-12-15T12:00:00Z"
        if with_binding:
            request["binding"] = {"schema": "pc_binding.v1", "binding_id": str(uuid.uuid4()),
                "invocation_id": invocation["invocation_id"], "project_id": invocation["project_id"],
                "actor_id": "A5", "work_id": str(uuid.UUID(request["event"]["work_id"][4:])),
                "workflow_id": "W5", "step_execution_id": request["event"]["span_id"],
                "logical_context_id": str(uuid.uuid4()), "native_source_instance_id": str(uuid.uuid4()),
                "native_session_id": str(uuid.uuid4()), "binding_basis": "explicit_dispatch",
                "effective_start": "2026-12-15T12:00:00Z",
                "role_identity_contract": invocation["runtime_provenance"]["role_identity_contract"],
                "runtime_provenance": invocation["runtime_provenance"]}
        other = None
        if other_work:
            other = {**request, "event": {**request["event"], "work_id": "PRD-" + uuid.uuid4().hex}}
            with mock.patch.object(telemetry, "record", side_effect=PermissionError()):
                self.assertEqual(semantic_record(project, state, other)["outcome"], "pending")
        state.close()
        storage = project / ".productcoach/observability"
        saved = project / ".productcoach/previous-observability"
        storage.rename(saved)
        storage.write_text("checkpoint unavailable, JSONL still writable")
        state, scope = open_state(common, project)
        try:
            self.assertEqual(scope, "global")
            receipt = semantic_record(project, state, request)
            self.assertEqual(receipt["outcome"], "committed")
            original = json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0])
        finally:
            state.close()
        legacy = telemetry.events_path(project, request["event"]["work_id"])
        legacy_bytes = legacy.read_bytes()
        self.assertEqual(len(legacy_bytes.splitlines()), 1)
        storage.unlink()
        saved.rename(storage)
        common.rename(self.root / "saved-semantic-common")
        common.write_text("offline")
        return project, common, request, receipt, original, legacy, legacy_bytes, other

    def test_fix3_semantic_original_unknown_is_pending_before_intent_then_restores_exactly(self):
        from observability import semantic_record
        project, common, request, receipt, original, legacy, legacy_bytes, _ = self.semantic_common_only_fixture()
        for _ in range(2):
            state, scope = open_state(common, project)
            try:
                self.assertEqual(scope, "project_fallback")
                with self.assertRaises(ContractError) as caught:
                    semantic_record(project, state, request)
                self.assertEqual(str(caught.exception), "storage_unavailable")
                self.assertEqual(state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0], 0)
                self.assertEqual(state.status()["observations"], 0)
                self.assertEqual(state.db.execute("SELECT COUNT(*) FROM bindings").fetchone()[0], 0)
                self.assertEqual(state.cursors(), {})
                self.assertEqual(legacy.read_bytes(), legacy_bytes)
            finally:
                state.close()
        common.unlink()
        (self.root / "saved-semantic-common").rename(common)
        for _ in range(2):
            state, _ = open_state(common, project)
            try:
                self.assertEqual(semantic_record(project, state, request), receipt)
                self.assertEqual(json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0]), original)
                self.assertEqual(state.status()["observations"], 1)
                self.assertEqual(state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0], 1)
                self.assertEqual(legacy.read_bytes(), legacy_bytes)
                with self.assertRaises(ContractError):
                    semantic_record(project, state, {**request, "event": {**request["event"], "actor_id": "A4"}})
            finally:
                state.close()

    def test_fix3_cli_carries_safe_source_without_minting_uncertain_original(self):
        project, common, request, _, _, legacy, legacy_bytes, _ = self.semantic_common_only_fixture()
        command = [sys.executable, "-B", str(ROOT / "tools/observability.py"), "semantic-record",
                   "--project", str(project), "--runtime-root", str(ROOT),
                   "--observability-root", str(common)]
        result = subprocess.run(command, input=json.dumps(request), capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        pending = json.loads(result.stdout)
        self.assertEqual(pending["reason"], "storage_unavailable")
        self.assertEqual(pending["pending_events"][0]["event_id"], request["event"]["event_id"])
        self.assertEqual(pending["pending_events"][0]["work_id"], request["event"]["work_id"])
        self.assertEqual(legacy.read_bytes(), legacy_bytes)

    def test_fix3_fresh_fallback_reservation_and_partial_retry_stay_original(self):
        from observability import invoke, semantic_record
        import telemetry
        project, common = self.root / "project", self.root / "common"
        project.mkdir()
        common.write_text("offline, no previously known upstream")
        state, scope = open_state(common, project)
        self.assertEqual(scope, "project_fallback")
        invocation = invoke(project, ROOT, state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"]["ts"] = "2026-12-15T12:00:00Z"
        with mock.patch.object(telemetry, "record", side_effect=PermissionError()):
            pending = semantic_record(project, state, request)
        state.close()
        self.assertEqual(pending["outcome"], "pending")
        for _ in range(2):
            state, _ = open_state(common, project)
            try:
                receipt = semantic_record(project, state, request)
                self.assertEqual(receipt["receipt_id"], pending["receipt_id"])
                self.assertEqual(receipt["outcome"], "committed")
                original = json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0])
                self.assertEqual(state.status()["observations"], 1)
            finally:
                state.close()
        common.unlink()
        state, _ = open_state(common, project)
        try:
            self.assertEqual(semantic_record(project, state, request), receipt)
            self.assertEqual(json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0]), original)
        finally:
            state.close()

    def test_fix3_other_work_original_does_not_certify_this_key(self):
        from observability import semantic_record
        project, common, request, _, _, _, _, other = self.semantic_common_only_fixture(other_work=True)
        state, _ = open_state(common, project)
        try:
            with self.assertRaises(ContractError):
                semantic_record(project, state, request)
            self.assertEqual(semantic_record(project, state, other)["outcome"], "committed")
            self.assertIsNone(state.db.execute("SELECT 1 FROM semantics WHERE namespace=?",
                (state.invocation(request["invocation_id"])["project_id"] + "/" + request["event"]["work_id"],)
                ).fetchone())
            self.assertEqual(state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0], 1)
        finally:
            state.close()

    def test_fix3_unproven_candidate_stays_pending_after_reopen_and_cannot_bypass_enqueue(self):
        from observability import semantic_record, _semantic_receipt
        from observation_contract import canonical, safe_semantic
        project, common, request, _, original, _, _, _ = self.semantic_common_only_fixture()
        state, _ = open_state(common, project)
        invocation = state.invocation(request["invocation_id"])
        event = safe_semantic({**request["event"], "write_path": "record"})
        candidate = _semantic_receipt(invocation, event, outcome="pending")
        key = invocation["project_id"] + "/" + event["work_id"]
        row = dict(namespace=key, event_id=event["event_id"],
                   body=canonical({"event": event, "legacy_event": event, "binding": None}),
                   receipt=canonical(candidate), complete=0)
        state.shared_write("semantics", row)  # simulate unproven pre-fix pending state
        state.close()
        for _ in range(2):
            state, _ = open_state(common, project)
            try:
                with self.assertRaises(ContractError) as caught:
                    semantic_record(project, state, request)
                self.assertEqual(str(caught.exception), "storage_unavailable")
                with self.assertRaises(ContractError):
                    state.enqueue({**original, "record_id": candidate["receipt_id"]},
                                  source_key=event["event_id"])
                self.assertEqual(dict(state.db.execute("SELECT * FROM semantics").fetchone()), row)
                self.assertEqual(state.status()["observations"], 0)
            finally:
                state.close()
        # A conflicting identity remains explicit, never last-writer-wins.
        common.unlink()
        (self.root / "saved-semantic-common").rename(common)
        with self.assertRaises(ContractError):
            open_state(common, project)

    def test_fix3_accessible_upstream_proves_original_binding_and_body_before_reservation(self):
        from observability import semantic_record
        project, common, request, receipt, original, legacy, legacy_bytes, _ = \
            self.semantic_common_only_fixture(with_binding=True)
        state, _ = open_state(common, project)
        try:
            with self.assertRaises(ContractError):
                semantic_record(project, state, request)
            self.assertEqual(state.db.execute("SELECT COUNT(*) FROM bindings").fetchone()[0], 0)
            self.assertEqual(state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0], 0)
        finally:
            state.close()
        common.unlink()
        (self.root / "saved-semantic-common").rename(common)
        # Force the allowed project ledger while common is readable: this tests
        # the known-upstream lookup, not just ordinary common-ledger reopening.
        state = State(project / ".productcoach/observability/outbox.sqlite3")
        try:
            self.assertEqual(semantic_record(project, state, request), receipt)
            self.assertEqual(json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0]), original)
            self.assertEqual(state.bind(request["binding"]), receipt)
            self.assertEqual(state.status()["observations"], 1)
            self.assertEqual(legacy.read_bytes(), legacy_bytes)
            self.assertEqual(state.cursors(), {})
        finally:
            state.close()

    def test_fix3_native_candidate_cannot_borrow_a_semantic_admission(self):
        from observability import semantic_record, observe
        import telemetry
        project, common = self.root / "project", self.root / "common"
        project.mkdir()
        state, _ = open_state(common, project)
        _, _, native = self.native_fixture(state, project)
        request = self.semantic_request(state.invocation(native["invocation_id"]))
        with mock.patch.object(telemetry, "record", side_effect=PermissionError()):
            pending = semantic_record(project, state, request)
        state.close()
        common.rename(self.root / "saved")
        common.write_text("offline")
        state, _ = open_state(common, project)
        try:
            with self.assertRaises(ContractError):
                observe(state, {**native, "record_id": pending["receipt_id"],
                    "measurement_id": request["event"]["event_id"]}, source_key=request["event"]["event_id"])
            self.assertEqual(state.status()["observations"], 0)
        finally:
            state.close()

    def test_fix3_same_event_in_another_project_does_not_prove_this_original(self):
        from observability import invoke, semantic_record
        project, common, request, receipt, _, _, _, _ = self.semantic_common_only_fixture()
        other_project, other_common = self.root / "other-project", self.root / "other-common"
        other_project.mkdir()
        other_common.write_text("fresh fallback, no upstream")
        other_state, _ = open_state(other_common, other_project)
        try:
            invocation = invoke(other_project, ROOT, other_state, harness="opencode")
            other_receipt = semantic_record(other_project, other_state,
                {**request, "invocation_id": invocation["invocation_id"]})
            self.assertEqual(other_receipt["outcome"], "committed")
            self.assertNotEqual(other_receipt["project_id"], receipt["project_id"])
            self.assertNotEqual(other_receipt["receipt_id"], receipt["receipt_id"])
        finally:
            other_state.close()
        state, _ = open_state(common, project)
        try:
            with self.assertRaises(ContractError):
                semantic_record(project, state, request)
            self.assertEqual(state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0], 0)
            self.assertEqual(state.status()["observations"], 0)
        finally:
            state.close()

    def test_fix3_legacy_partial_requires_proof_then_resumes_its_original_receipt(self):
        from observability import invoke, semantic_record
        import telemetry
        project, common = self.root / "project", self.root / "common"
        project.mkdir()
        state, _ = open_state(common, project)
        invocation = invoke(project, ROOT, state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"]["ts"] = "2026-12-15T12:00:00Z"
        with mock.patch.object(telemetry, "record", side_effect=PermissionError()):
            pending = semantic_record(project, state, request)
        # A pre-fix original intent had no admissible-reservation marker.
        state.db.execute("DELETE FROM mappings WHERE kind='semantic_reservation'")
        state.db.execute("DELETE FROM continuity.mappings WHERE kind='semantic_reservation'")
        state.close()
        common.rename(self.root / "saved")
        common.write_text("offline")
        state, _ = open_state(common, project)
        try:
            with self.assertRaises(ContractError):
                semantic_record(project, state, request)
            self.assertEqual(state.status()["observations"], 0)
        finally:
            state.close()
        common.unlink()
        (self.root / "saved").rename(common)
        state = State(project / ".productcoach/observability/outbox.sqlite3")
        try:
            completed = semantic_record(project, state, request)
            self.assertEqual(completed["receipt_id"], pending["receipt_id"])
            self.assertEqual(completed["nonce"], pending["nonce"])
            self.assertEqual(completed["outcome"], "committed")
            original = json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0])
        finally:
            state.close()
        state, _ = open_state(common, project)
        try:
            self.assertEqual(semantic_record(project, state, request), completed)
            self.assertEqual(json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0]), original)
            self.assertEqual(len(telemetry.events_path(project, request["event"]["work_id"])
                                 .read_text().splitlines()), 1)
        finally:
            state.close()

    def native_fixture(self, state, project):
        from observability import invoke
        invocation = invoke(project, ROOT, state, harness="opencode")
        binding = {"schema": "pc_binding.v1", "binding_id": str(uuid.uuid4()),
                   "invocation_id": invocation["invocation_id"], "project_id": invocation["project_id"],
                   "native_source_instance_id": str(uuid.uuid4()), "native_session_id": str(uuid.uuid4()),
                   "effective_start": "2026-12-11T11:00:00Z", "binding_basis": "exclusive_pc_scope",
                   "runtime_provenance": invocation["runtime_provenance"]}
        receipt = state.bind(binding)
        value = observation(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()),
                            invocation_id=invocation["invocation_id"], project_id=invocation["project_id"],
                            source_instance_id=binding["native_source_instance_id"],
                            binding_id=binding["binding_id"], native_session_id=binding["native_session_id"])
        return binding, receipt, value

    def test_fix2_native_owner_survives_other_project_recovery_and_outage(self):
        from observability import invoke, observe
        common, a, b = self.root / "common", self.root / "A", self.root / "B"
        a.mkdir()
        b.mkdir()
        state, _ = open_state(common, a)
        invoke(a, ROOT, state, harness="opencode")
        state.close()
        state, _ = open_state(common, b)
        binding, receipt, value = self.native_fixture(state, b)
        alias = state.register_native_id(binding["native_source_instance_id"], "session", "ses_12345678ABCDEF")
        request_id = str(uuid.uuid4())
        snapshot = state.snapshot(binding["binding_id"], request_id, 1)
        state.close()
        state, _ = open_state(common, b)
        try:
            # Deterministic rotation selects A, independently of generated UUID ordering.
            state.db.execute("UPDATE known_ledgers SET recovery_order=CASE WHEN project_anchor=? THEN -1 ELSE 10 END",
                             (str(a),))
            state.recover_known()
            original = observe(state, value, source_key=value["measurement_id"])
        finally:
            state.close()
        for project, expected in ((a, 0), (b, 1)):
            with contextlib.closing(sqlite3.connect(project / ".productcoach/observability/outbox.sqlite3")) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM observations WHERE namespace LIKE ?",
                                            (value["project_id"] + "/%",)).fetchone()[0], expected)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM bindings WHERE id=?",
                                            (binding["binding_id"],)).fetchone()[0], expected)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM snapshots WHERE request_id=?",
                                            (request_id,)).fetchone()[0], expected)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM mappings WHERE namespace=?",
                                            (binding["native_source_instance_id"],)).fetchone()[0], expected)
        common.rename(self.root / "saved-common")
        common.write_text("offline")
        state, scope = open_state(common, b)
        try:
            self.assertEqual(scope, "project_fallback")
            replay = {**value, "record_id": str(uuid.uuid4()), "observed_at": "2026-12-12T12:00:00Z"}
            self.assertEqual(observe(state, replay, source_key=value["measurement_id"]), original)
            self.assertEqual(state.bind(binding), receipt)
            self.assertEqual(state.snapshot(binding["binding_id"], request_id, 1), snapshot)
            self.assertEqual(state.register_native_id(binding["native_source_instance_id"], "session",
                                                     "ses_12345678ABCDEF"), alias)
            self.assertEqual(state.cursors(), {})
        finally:
            state.close()
        common.unlink()
        (self.root / "saved-common").rename(common)
        state, _ = open_state(common, b)
        try:
            self.assertEqual(observe(state, replay, source_key=value["measurement_id"]), original)
            self.assertEqual(state.status()["observations"], 1)
            self.assertEqual(state.bind(binding), receipt)
        finally:
            state.close()

    def test_fix2_common_only_keeps_pending_intent_when_project_storage_denied(self):
        from observability import invoke, semantic_record
        project, common = self.root / "project", self.root / "common"
        project.mkdir()
        (project / ".productcoach").write_text("blocked")
        state, scope = open_state(common, project)
        try:
            self.assertEqual(scope, "global")
            invocation = invoke(project, ROOT, state, harness="opencode")
            request = self.semantic_request(invocation)
            result = semantic_record(project, state, request)
            self.assertEqual(result["outcome"], "pending")
            self.assertEqual(state.status()["pending_semantics"], 1)
            self.assertEqual(semantic_record(project, state, request), result)
            self.assertEqual(state.status()["observations"], 0)
            self.assertFalse(state.status()["backlog_complete"])
        finally:
            state.close()

    def test_fix2_common_only_native_and_unprovable_fallback_never_replace_original(self):
        from observability import observe
        project, common = self.root / "project", self.root / "common"
        project.mkdir()
        state, _ = open_state(common, project)
        binding, receipt, value = self.native_fixture(state, project)
        state.close()
        storage = project / ".productcoach/observability"
        storage.rename(project / ".productcoach/saved-observability")
        storage.write_text("checkpoint unavailable")
        state, scope = open_state(common, project)
        try:
            self.assertEqual(scope, "global")
            original = observe(state, value, source_key=value["measurement_id"])
            self.assertFalse(state.status()["backlog_complete"])
        finally:
            state.close()
        storage.unlink()
        (project / ".productcoach/saved-observability").rename(storage)
        common.rename(self.root / "saved-common")
        common.write_text("offline")
        state, scope = open_state(common, project)
        replay = {**value, "record_id": str(uuid.uuid4()), "observed_at": "2026-12-12T12:00:00Z"}
        try:
            self.assertEqual(scope, "project_fallback")
            with self.assertRaises(ContractError) as caught:
                observe(state, replay, source_key=value["measurement_id"])
            self.assertEqual(str(caught.exception), "storage_unavailable")
            self.assertEqual(state.status()["observations"], 0)
            self.assertEqual(state.bind(binding), receipt)
        finally:
            state.close()
        common.unlink()
        (self.root / "saved-common").rename(common)
        state, _ = open_state(common, project)
        try:
            self.assertEqual(observe(state, replay, source_key=value["measurement_id"]), original)
            self.assertEqual(state.status()["observations"], 1)
        finally:
            state.close()

    def test_fix2_failed_coordinated_write_rolls_back_then_retains_viable_main(self):
        from observability import observe
        project = self.root / "project"
        project.mkdir()
        _, _, value = self.native_fixture(self.state, project)
        self.state.db.set_authorizer(lambda action, table, column, database, source:
            sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_INSERT and
            table == "observations" and database == "continuity" else sqlite3.SQLITE_OK)
        try:
            with self.assertRaises(ContractError):
                observe(self.state, value, source_key=value["measurement_id"])
            self.assertEqual(self.state.status()["observations"], 0)
        finally:
            self.state.db.set_authorizer(None)
        self.assertEqual(observe(self.state, value, source_key=value["measurement_id"]), value)
        self.assertEqual(self.state.status()["observations"], 1)
        self.assertIsNone(self.state.peer_path)
        self.assertFalse(self.state.status()["backlog_complete"])

    def test_fix2_busy_owner_checkpoint_does_not_discard_writable_common(self):
        from observability import observe
        project, common = self.root / "project", self.root / "common"
        project.mkdir()
        state, _ = open_state(common, project)
        _, _, value = self.native_fixture(state, project)
        state.close()
        lock = sqlite3.connect(project / ".productcoach/observability/outbox.sqlite3")
        try:
            lock.execute("BEGIN EXCLUSIVE")
            state, scope = open_state(common, project)
            try:
                self.assertEqual(scope, "global")
                self.assertEqual(observe(state, value, source_key=value["measurement_id"]), value)
                self.assertFalse(state.status()["backlog_complete"])
            finally:
                state.close()
        finally:
            lock.rollback()
            lock.close()

    def test_fix2_proven_checkpoint_move_keeps_original_owner_without_recreating_old_root(self):
        from observability import observe
        project, moved, common = self.root / "project", self.root / "moved", self.root / "common"
        project.mkdir()
        state, _ = open_state(common, project)
        binding, receipt, value = self.native_fixture(state, project)
        original = observe(state, value, source_key=value["measurement_id"])
        state.close()
        project.rename(moved)
        state, _ = open_state(common, moved)
        try:
            self.assertEqual(observe(state, value, source_key=value["measurement_id"]), original)
            self.assertEqual(state.bind(binding), receipt)
            self.assertFalse(project.exists())
        finally:
            state.close()
        common.rename(self.root / "saved-common")
        common.write_text("offline")
        state, scope = open_state(common, moved)
        try:
            self.assertEqual(scope, "project_fallback")
            replay = {**value, "record_id": str(uuid.uuid4()), "observed_at": "2026-12-12T12:00:00Z"}
            self.assertEqual(observe(state, replay, source_key=value["measurement_id"]), original)
            self.assertFalse(project.exists())
        finally:
            state.close()

    def test_fix2_error_after_real_commit_reconciles_exact_original(self):
        from observability import observe
        project = self.root / "project"
        project.mkdir()
        _, _, value = self.native_fixture(self.state, project)
        real_transaction = self.state.transaction

        @contextlib.contextmanager
        def lose_result():
            with real_transaction():
                yield
            raise ContractError("storage_unavailable")

        # Scope has already been proved; inject ambiguity only around the actual
        # queue commit, not around the earlier read/check transactions.
        with mock.patch.object(self.state, "transaction", lose_result):
            with self.assertRaises(ContractError):
                self.state.enqueue(value, source_key=value["measurement_id"])
        replay = {**value, "record_id": str(uuid.uuid4()), "observed_at": "2026-12-12T12:00:00Z"}
        self.assertEqual(observe(self.state, replay, source_key=value["measurement_id"]), value)
        self.assertEqual(self.state.status()["observations"], 1)

    def test_fix2_recovery_missing_busy_and_interrupted_never_changes_write_owner(self):
        from observability import invoke, observe
        for failure in ("missing", "busy", "interrupted"):
            with self.subTest(failure=failure):
                base = self.root / failure
                a, b, common = base / "A", base / "B", base / "common"
                a.mkdir(parents=True)
                b.mkdir()
                state, _ = open_state(common, a)
                _, _, a_value = self.native_fixture(state, a)
                state.close()
                peer = State(a / ".productcoach/observability/outbox.sqlite3")
                try:
                    peer.enqueue(a_value, source_key=a_value["measurement_id"])
                finally:
                    peer.close()
                state, _ = open_state(common, b)
                _, _, value = self.native_fixture(state, b)
                state.db.execute("DELETE FROM observations WHERE namespace LIKE ?",
                                 (a_value["project_id"] + "/%",))
                state.db.execute("UPDATE known_ledgers SET recovery_order=CASE WHEN project_anchor=? THEN -1 ELSE 10 END",
                                 (str(a),))
                lock = None
                try:
                    if failure == "missing":
                        a.rename(base / "saved-A")
                    elif failure == "busy":
                        lock = sqlite3.connect(a / ".productcoach/observability/outbox.sqlite3")
                        lock.execute("BEGIN EXCLUSIVE")
                    with mock.patch("observation_state.time.monotonic",
                                    side_effect=range(100000)) if failure == "interrupted" else contextlib.nullcontext():
                        try:
                            result = state.recover_known()
                            if failure == "interrupted":
                                self.assertIn(result.get("reason"), ("storage_busy", "storage_unavailable"))
                        except ContractError as exc:
                            self.assertIn(str(exc), ("storage_busy", "storage_unavailable"))
                    observe(state, value, source_key=value["measurement_id"])
                    self.assertEqual(state.peer_path, b / ".productcoach/observability/outbox.sqlite3")
                    if failure == "missing":
                        self.assertFalse(a.exists())
                finally:
                    if lock:
                        lock.rollback()
                        lock.close()
                    state.close()
                with contextlib.closing(sqlite3.connect(b / ".productcoach/observability/outbox.sqlite3")) as db:
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM observations").fetchone()[0], 1)

    def test_f001_common_fallback_restoration_preserves_original_semantic_receipt(self):
        from observability import invoke, semantic_record
        import telemetry
        for fallback_first in (False, True):
            with self.subTest(fallback_first=fallback_first):
                base = self.root / str(fallback_first)
                project, common = base / "project", base / "common"
                docs = project / "docs/product/v4/PRDs"
                docs.mkdir(parents=True)
                work = "PRD-fallback-continuity-01"
                (docs / (work + ".md")).write_text("# Synthetic work\n")
                if fallback_first:
                    common.write_text("offline")
                state, scope = open_state(common, project)
                try:
                    invocation = invoke(project, ROOT, state, harness="opencode")
                    request = self.semantic_request(invocation)
                    request["event"].update(work_id=work, trace_id=work, ts="2026-12-11T12:00:00Z")
                    receipt = semantic_record(project, state, request)
                    original = json.loads(state.db.execute("SELECT body FROM observations").fetchone()[0])
                finally:
                    state.close()
                if not fallback_first:
                    common.rename(base / "saved-common")
                    common.write_text("offline")
                    state, scope = open_state(common, project)
                    self.assertEqual(scope, "project_fallback")
                    try:
                        later = invoke(project, ROOT, state, harness="opencode")
                        replay = {**request, "invocation_id": later["invocation_id"]}
                        self.assertEqual(semantic_record(project, state, replay), receipt)
                        self.assertEqual(json.loads(state.db.execute(
                            "SELECT body FROM observations").fetchone()[0]), original)
                        conflict = {**replay, "event": {**request["event"], "actor_id": "A4"}}
                        with self.assertRaises(ContractError):
                            semantic_record(project, state, conflict)
                    finally:
                        state.close()
                common.unlink()
                if not fallback_first:
                    (base / "saved-common").rename(common)
                state, scope = open_state(common, project)
                try:
                    self.assertEqual(scope, "global")
                    status = state.status()
                    self.assertEqual(status["backlog"], 1)
                    self.assertTrue(status["known_locations"])
                    self.assertNotIn(str(project), json.dumps(status))
                    later = invoke(project, ROOT, state, harness="opencode")
                    self.assertEqual(semantic_record(
                        project, state, {**request, "invocation_id": later["invocation_id"]}), receipt)
                    self.assertEqual(json.loads(state.db.execute(
                        "SELECT body FROM observations").fetchone()[0]), original)
                    self.assertEqual(state.cursors(), {})
                    self.assertEqual(len(telemetry.events_path(project, work).read_text().splitlines()), 1)
                finally:
                    state.close()

    def test_f001_bounded_recovery_exposes_remaining_without_ack_or_drop(self):
        project, common = self.root / "project", self.root / "common"
        project.mkdir()
        common.write_text("offline")
        state, _ = open_state(common, project)
        try:
            for sequence in range(101):
                value = observation(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()))
                state.enqueue(value, cursor={"source_id": value["source_instance_id"], "sequence": sequence})
        finally:
            state.close()
        common.unlink()
        state, _ = open_state(common, project)
        try:
            self.assertLessEqual(state.db.execute("SELECT COUNT(*) FROM observations").fetchone()[0], 100)
            self.assertEqual(state.status()["backlog"], 101)
            self.assertTrue(any(x["recovery_remaining"] > 0 for x in state.status()["known_locations"]))
            state.recover_known(limit=1)
            self.assertEqual(state.db.execute("SELECT COUNT(*) FROM observations").fetchone()[0], 101)
            self.assertEqual(state.cursors(), {})
            self.assertEqual(state.status()["queue"]["acked"], 0)
        finally:
            state.close()
        fallback = State(project / ".productcoach/observability/outbox.sqlite3")
        try:
            self.assertEqual(fallback.status()["backlog"], 101)
        finally:
            fallback.close()

    def test_f001_interrupted_intent_completes_offline_without_receipt_replacement(self):
        import telemetry
        from observability import invoke, semantic_record
        project, common = self.root / "project", self.root / "common"
        project.mkdir()
        state, _ = open_state(common, project)
        invocation = invoke(project, ROOT, state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"]["ts"] = "2026-12-11T12:00:00Z"
        try:
            with mock.patch.object(telemetry, "record", side_effect=PermissionError()):
                pending = semantic_record(project, state, request)
            self.assertEqual(pending["outcome"], "pending")
        finally:
            state.close()
        common.rename(self.root / "saved")
        common.write_text("offline")
        state, _ = open_state(common, project)
        try:
            later = invoke(project, ROOT, state, harness="opencode")
            completed = semantic_record(project, state, {**request, "invocation_id": later["invocation_id"]})
            self.assertEqual(completed["receipt_id"], pending["receipt_id"])
            self.assertEqual(completed["outcome"], "committed")
        finally:
            state.close()
        common.unlink()
        (self.root / "saved").rename(common)
        state, _ = open_state(common, project)
        try:
            self.assertEqual(semantic_record(project, state, request), completed)
            self.assertEqual(state.status()["observations"], 1)
            self.assertEqual(state.record_state(pending["receipt_id"]), "pending")
        finally:
            state.close()

    def test_f001_delivery_state_and_only_verified_cursor_survive_recovery(self):
        from observability import invoke
        for outcome, reason in (("blocked", "record_conflict"), ("uncertain_partial", "partial_success"),
                                ("retry_due", "transport_unavailable"), ("acked", "none"), ("in_flight", "none")):
            with self.subTest(outcome=outcome):
                project, path = self.root / outcome, self.root / (outcome + ".sqlite3")
                project.mkdir()
                state = State(path, clock=lambda: self.clock[0], jitter=lambda: 1.0)
                try:
                    invoke(project, ROOT, state, harness="opencode")
                    value = observation()
                    state.enqueue(value, cursor={"source_id": value["source_instance_id"], "sequence": 7})
                finally:
                    state.close()
                fallback = State(project / ".productcoach/observability/outbox.sqlite3",
                                 clock=lambda: self.clock[0], jitter=lambda: 1.0)
                try:
                    lease = fallback.claim()
                    if outcome != "in_flight":
                        fallback.finish(lease["lease_id"], outcome, reason=reason, retry_after=30)
                finally:
                    fallback.close()
                state = State(path, clock=lambda: self.clock[0], jitter=lambda: 1.0)
                try:
                    state.coordinate(project)
                    state.recover_known()
                    self.assertEqual(state.record_state(value["record_id"]), outcome)
                    self.assertEqual(state.cursors().get(value["source_instance_id"]),
                                     7 if outcome == "acked" else None)
                    self.assertEqual(state.claim()["records"], [])
                finally:
                    state.close()

    def test_f001_conflicting_alias_or_intent_blocks_without_overwriting_evidence(self):
        from observability import invoke, semantic_record
        project, common = self.root / "project", self.root / "common"
        docs = project / "docs/product/v4/PRDs"
        docs.mkdir(parents=True)
        work = "PRD-fallback-conflict-01"
        (docs / (work + ".md")).write_text("# Synthetic work\n")
        state, _ = open_state(common, project)
        try:
            invocation = invoke(project, ROOT, state, harness="opencode")
            request = self.semantic_request(invocation)
            request["event"].update(work_id=work, trace_id=work)
            receipt = semantic_record(project, state, request)
        finally:
            state.close()
        fallback_path = project / ".productcoach/observability/outbox.sqlite3"
        fallback = State(fallback_path)
        try:
            original = fallback.db.execute("SELECT mapped_id FROM mappings WHERE kind='work'").fetchone()[0]
            fallback.db.execute("UPDATE mappings SET mapped_id=? WHERE kind='work'", (str(uuid.uuid4()),))
        finally:
            fallback.close()
        with self.assertRaises(ContractError) as caught:
            open_state(common, project)
        self.assertEqual(str(caught.exception), "identity_conflict")
        fallback = State(fallback_path)
        try:
            self.assertNotEqual(fallback.db.execute(
                "SELECT mapped_id FROM mappings WHERE kind='work'").fetchone()[0], original)
            self.assertEqual(fallback.record_state(receipt["receipt_id"]), "pending")
            fallback.db.execute("UPDATE mappings SET mapped_id=? WHERE kind='work'", (original,))
            row = fallback.db.execute("SELECT namespace,event_id,body FROM semantics").fetchone()
            changed = json.loads(row["body"])
            changed["event"]["actor_id"] = "A4"
            fallback.db.execute("UPDATE semantics SET body=? WHERE namespace=? AND event_id=?",
                               (json.dumps(changed), row["namespace"], row["event_id"]))
        finally:
            fallback.close()
        with self.assertRaises(ContractError) as caught:
            open_state(common, project)
        self.assertEqual(str(caught.exception), "semantic_conflict")

    def test_f001_known_location_recovery_is_fair_with_frozen_clock_and_no_scanning(self):
        from observability import invoke
        expected = set()
        for name in ("first", "second"):
            project = self.root / name
            project.mkdir()
            invocation = invoke(project, ROOT, self.state, harness="opencode")
            value = observation(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()),
                                project_id=invocation["project_id"])
            expected.add(value["record_id"])
            peer = State(project / ".productcoach/observability/outbox.sqlite3",
                         clock=lambda: self.clock[0])
            try:
                peer.enqueue(value)
            finally:
                peer.close()
        for _ in range(2):
            self.state.recover_known(limit=1)
        actual = {row[0] for row in self.state.db.execute("SELECT record_id FROM observations")}
        self.assertEqual(actual, expected)
        self.assertEqual(self.state.status()["backlog"], 2)
        self.assertEqual(self.state.cursors(), {})
        (self.root / "first").rename(self.root / "preserved-first")
        results = [self.state.recover_known(limit=1) for _ in range(2)]
        self.assertTrue(any(result.get("reason") == "storage_unavailable" for result in results))
        self.assertFalse((self.root / "first").exists())
        self.assertFalse(self.state.status()["backlog_complete"])

    def test_f001_physical_checkpoint_copies_do_not_multiply_known_backlog(self):
        from observability import invoke
        project, copied = self.root / "project", self.root / "copied"
        project.mkdir()
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        value = observation(project_id=invocation["project_id"])
        peer = State(project / ".productcoach/observability/outbox.sqlite3")
        try:
            peer.enqueue(value)
        finally:
            peer.close()
        shutil.copytree(project, copied)
        other = invoke(copied, ROOT, self.state, harness="opencode")
        self.assertEqual(other["project_identity_status"], "conflict")
        self.assertNotEqual(other["project_id"], invocation["project_id"])
        self.assertEqual(self.state.status()["backlog"], 1)
        for _ in range(2):
            self.state.recover_known()
        self.assertEqual(self.state.status()["observations"], 1)
        self.assertEqual(self.state.status()["backlog"], 1)
        self.assertEqual(self.state.record_state(value["record_id"]), "pending")

    def test_f002_combined_binding_checks_normalized_logical_association_before_commit(self):
        from observability import invoke, semantic_record
        project = self.root / "project"
        project.mkdir()
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        request = self.semantic_request(invocation)
        binding = {
            "schema": "pc_binding.v1", "binding_id": str(uuid.uuid4()),
            "invocation_id": invocation["invocation_id"], "project_id": invocation["project_id"],
            "work_id": str(uuid.UUID(request["event"]["work_id"][4:])), "workflow_id": "W5",
            "actor_id": "A5", "role_identity_contract": invocation["runtime_provenance"]["role_identity_contract"],
            "step_execution_id": request["event"]["span_id"],
            "logical_context_id": str(uuid.uuid4()),
            "native_source_instance_id": str(uuid.uuid4()), "native_session_id": str(uuid.uuid4()),
            "effective_start": "2026-12-11T12:00:00Z", "binding_basis": "explicit_dispatch",
            "runtime_provenance": invocation["runtime_provenance"]}
        request["event"]["agent_context_id"] = str(uuid.uuid4())
        for changed in ({"work_id": str(uuid.uuid4())}, {"workflow_id": "W4"},
                        {"step_execution_id": str(uuid.uuid4())},
                        {"role_identity_contract": "v1"}, {"actor_id": "A4"},
                        {"runtime_provenance": {**invocation["runtime_provenance"], "version": "2"}}):
            with self.subTest(changed=changed):
                with self.assertRaises(ContractError):
                    semantic_record(project, self.state, {**request, "binding": {**binding, **changed}})
                self.assertEqual(self.state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0], 0)
                self.assertEqual(self.state.db.execute("SELECT COUNT(*) FROM bindings").fetchone()[0], 0)
                self.assertFalse((project / ".productcoach/telemetry").exists())
        receipt = semantic_record(project, self.state, {**request, "binding": binding})
        self.assertEqual(receipt["outcome"], "committed")
        self.assertEqual(receipt, semantic_record(project, self.state, {**request, "binding": binding}))
        stored = json.loads(self.state.db.execute("SELECT body FROM semantics").fetchone()[0])
        self.assertEqual(stored["event"]["agent_context_id"], request["event"]["agent_context_id"])
        self.assertEqual(stored["binding"]["logical_context_id"], binding["logical_context_id"])
        self.assertEqual(len({binding["logical_context_id"], request["event"]["agent_context_id"],
                              binding["native_session_id"]}), 3)
        for changed in ("logical_context_id", "native_session_id"):
            with self.assertRaises(ContractError):
                semantic_record(project, self.state, {**request, "binding": {**binding, changed: str(uuid.uuid4())}})
            before = self.state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0]
            with self.assertRaises(ContractError):
                semantic_record(project, self.state, {
                    **request, "event": {**request["event"], "event_id": str(uuid.uuid4())},
                    "binding": {**binding, changed: str(uuid.uuid4())}})
            self.assertEqual(self.state.db.execute("SELECT COUNT(*) FROM semantics").fetchone()[0], before)
        with self.assertRaises(ContractError):
            semantic_record(project, self.state, {**request, "binding": binding,
                "event": {**request["event"], "agent_context_id": str(uuid.uuid4())}})
        self.state.close()
        self.state = State(self.root / "state.sqlite3")
        self.assertEqual(receipt, semantic_record(project, self.state, {**request, "binding": binding}))
        stored = json.loads(self.state.db.execute("SELECT body FROM semantics").fetchone()[0])
        self.assertEqual(stored["event"]["agent_context_id"], request["event"]["agent_context_id"])
        self.assertEqual(json.loads(self.state.db.execute("SELECT body FROM bindings").fetchone()[0]), binding)

    def test_f002_nonstep_binding_uses_parent_execution_and_registered_work(self):
        from observability import invoke, semantic_record
        project = self.root / "project"
        docs = project / "docs/product/v4/PRDs"
        docs.mkdir(parents=True)
        work = "PRD-binding-freshness-01"
        (docs / (work + ".md")).write_text("# Synthetic work\n")
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        work_id = self.state.register_work(invocation["project_id"], work, project)
        request = self.semantic_request(invocation)
        event = request["event"]
        event.pop("iteration")
        event.update(event_type="freshness_check", workflow_id="W4", step_id="W4.6", actor_id="A2",
                     work_id=work, trace_id=work, parent_span_id=str(uuid.uuid4()),
                     checkpoint="pre_implementation", result="conflict",
                     pid_ref_from=str(uuid.uuid4()), pid_ref_to=str(uuid.uuid4()), failing_operations=[1])
        binding = {"schema": "pc_binding.v1", "binding_id": str(uuid.uuid4()),
                   "invocation_id": invocation["invocation_id"], "project_id": invocation["project_id"],
                   "work_id": work_id, "workflow_id": "W4", "actor_id": "A2",
                   "step_execution_id": event["parent_span_id"],
                   "native_source_instance_id": str(uuid.uuid4()), "native_session_id": str(uuid.uuid4()),
                   "effective_start": "2026-12-11T12:00:00Z", "binding_basis": "explicit_dispatch",
                   "role_identity_contract": invocation["runtime_provenance"]["role_identity_contract"],
                   "runtime_provenance": invocation["runtime_provenance"]}
        with self.assertRaises(ContractError):
            semantic_record(project, self.state, {**request, "binding": {**binding,
                            "step_execution_id": event["span_id"]}})
        result = semantic_record(project, self.state, {**request, "binding": binding})
        self.assertEqual(result["outcome"], "committed")
        self.assertEqual(result["work_id"], work_id)
        self.assertEqual(result["step_execution_id"], event["parent_span_id"])

    def test_reopen_stable_source_receipt_conflict_and_revision(self):
        first = self.state.enqueue(observation(), source_key="00000000-0000-4000-8000-000000000006")
        retry = observation(observed_at="2026-12-12T12:00:00Z",
                            record_id=str(uuid.uuid4()))
        replay = self.state.enqueue(retry, source_key="00000000-0000-4000-8000-000000000006")
        self.assertEqual(first["record_id"], replay["record_id"])
        self.state.close()
        self.state = State(self.root / "state.sqlite3", clock=lambda: self.clock[0])
        self.assertEqual(self.state.status()["queue"]["pending"], 1)
        with self.assertRaises(ContractError):
            self.state.enqueue(observation(payload={**observation()["payload"], "input": 4}),
                               source_key="00000000-0000-4000-8000-000000000006")
        late = observation(record_id=str(uuid.uuid4()), source_revision=2)
        self.state.enqueue(late)
        self.assertEqual(self.state.current_measurement(late)["record_id"], late["record_id"])
        self.assertEqual(self.state.status()["observations"], 2)

    def test_global_warning_ack_survives_recurrence(self):
        self.assertTrue(self.state.warn("service_unavailable")["notify"])
        self.state.ack_warning("service_unavailable")
        self.assertFalse(self.state.warn("service_unavailable")["notify"])
        self.state.close()
        self.state = State(self.root / "state.sqlite3")
        self.assertFalse(self.state.warn("service_unavailable")["notify"])
        self.assertTrue(self.state.warn("storage_unavailable")["notify"])

    def test_lease_cursor_ack_and_lock_timeout(self):
        self.state.enqueue(observation(), cursor={"source_id": observation()["source_instance_id"],
                                                 "sequence": 7})
        batch = self.state.claim()
        self.assertEqual(len(batch["records"]), 1)
        self.assertFalse(self.state.claim()["records"])
        self.assertEqual(self.state.cursors(), {})
        self.clock[0] += 3
        again = self.state.claim()
        self.assertEqual(again["records"], batch["records"])
        with self.assertRaises(ContractError):
            self.state.finish(batch["lease_id"], "acked")
        self.state.finish(again["lease_id"], "acked")
        self.assertEqual(self.state.cursors(), {observation()["source_instance_id"]: 7})
        other = sqlite3.connect(self.root / "state.sqlite3")
        try:
            other.execute("BEGIN IMMEDIATE")
            with self.assertRaises(ContractError) as caught:
                self.state.warn("service_unavailable")
            self.assertEqual(str(caught.exception), "storage_busy")
        finally:
            other.rollback()
            other.close()

    def test_explicit_project_fallback(self):
        blocked = self.root / "not-a-directory"
        blocked.write_text("x")
        state, scope = open_state(blocked / "global", self.root / "project")
        try:
            self.assertEqual(scope, "project_fallback")
            self.assertEqual(state.status()["observations"], 0)
        finally:
            state.close()

    def test_binding_snapshot_late_usage_is_not_current_actor(self):
        from observability import invoke
        project = self.root / "project"
        project.mkdir()
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        binding = {
            "schema": "pc_binding.v1", "binding_id": str(uuid.uuid4()),
            "invocation_id": invocation["invocation_id"], "project_id": invocation["project_id"],
            "work_id": str(uuid.uuid4()), "actor_id": "A5", "role_identity_contract": "v2",
            "workflow_id": "W5", "step_execution_id": str(uuid.uuid4()),
            "native_source_instance_id": str(uuid.uuid4()), "native_session_id": str(uuid.uuid4()),
            "native_thread_id": str(uuid.uuid4()), "native_call_id": str(uuid.uuid4()),
            "registration_revision": str(uuid.uuid4()), "native_start_cursor": 7, "native_end_cursor": 9,
            "effective_start": "2026-12-11T12:00:00Z", "binding_basis": "explicit_dispatch",
            "runtime_provenance": invocation["runtime_provenance"]
        }
        receipt = self.state.bind(binding)
        self.assertEqual(receipt["schema"], "pc_binding_receipt.v1")
        self.assertEqual(receipt, self.state.bind(binding))
        request = str(uuid.uuid4())
        with self.assertRaises(ContractError):
            self.state.snapshot(binding["binding_id"], request, 1, require_ack=True, native_cursor=7)
        issuer = {key: receipt[key] for key in ("native_source_instance_id", "native_session_id",
                                              "native_thread_id", "native_call_id", "registration_revision")}
        with self.assertRaises(ContractError):
            self.state.acknowledge_binding(receipt, {**issuer, "native_thread_id": str(uuid.uuid4())})
        self.assertEqual(receipt, self.state.acknowledge_binding(receipt, issuer))
        with self.assertRaises(ContractError):
            self.state.snapshot(binding["binding_id"], request, 1, require_ack=True, native_cursor=6)
        snap = self.state.snapshot(binding["binding_id"], request, 1, require_ack=True, native_cursor=7,
                                   dispatched_at="2026-12-11T12:00:01Z")
        other = {**binding, "binding_id": str(uuid.uuid4()), "work_id": str(uuid.uuid4()), "actor_id": "A4"}
        self.state.bind(other)
        with self.assertRaises(ContractError):
            self.state.snapshot(binding["binding_id"], str(uuid.uuid4()), 1, native_cursor=8)
        self.state.unbind(other["binding_id"], "2026-12-11T12:00:02Z")
        self.state.unbind(binding["binding_id"], "2026-12-11T12:01:00Z")
        self.assertEqual(self.state.snapshot(binding["binding_id"], request, 1), snap)
        self.assertEqual(snap["actor_id"], "A5")
        with self.assertRaises(ContractError):
            self.state.snapshot(binding["binding_id"], str(uuid.uuid4()), 1)

    def semantic_request(self, invocation):
        return {"schema": "pc_semantic_record.v1", "invocation_id": invocation["invocation_id"],
                "event": {"schema": "telemetry_event.v1", "event_type": "step_start",
                          "event_id": str(uuid.uuid4()), "trace_id": str(uuid.uuid4()),
                          "span_id": str(uuid.uuid4()), "work_id": "PRD-" + uuid.uuid4().hex,
                          "workflow_id": "W5", "step_id": "W5.1", "actor_id": "A5",
                          "harness": "opencode", "model_profile": "default", "model_tier": "balanced",
                          "model_requested": str(uuid.uuid4()), "model_actual": str(uuid.uuid4()),
                          "model_source": "default", "required_mode": "agent(code)",
                          "execution_mode": "subagent", "independence": "not_required", "iteration": 1}}

    def test_combined_record_partial_failures_reconcile_and_sanitize_first(self):
        import telemetry
        from observability import invoke, semantic_record
        project = self.root / "project"
        project.mkdir()
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"].update(reason="CONTENT_MARKER", custom={"prompt": "CONTENT_MARKER"})
        with mock.patch.object(telemetry, "record", side_effect=PermissionError("CONTENT_MARKER")):
            receipt = semantic_record(project, self.state, request)
        self.assertEqual(receipt["outcome"], "pending")
        self.assertEqual(self.state.status()["pending_semantics"], 1)
        self.assertFalse((project / ".productcoach/telemetry").exists())
        receipt = semantic_record(project, self.state, request)
        self.assertEqual(receipt["outcome"], "committed")
        self.assertEqual(receipt, semantic_record(project, self.state, request))
        next_invocation = invoke(project, ROOT, self.state, harness="opencode")
        self.assertEqual(receipt, semantic_record(
            project, self.state, {**request, "invocation_id": next_invocation["invocation_id"]}))
        lines = telemetry.events_path(project, request["event"]["work_id"]).read_text().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertNotIn("CONTENT_MARKER", lines[0])
        self.assertNotIn("CONTENT_MARKER", str(list(self.state.db.iterdump())))
        request["event"]["actor_id"] = "A4"
        with self.assertRaises(ContractError):
            semantic_record(project, self.state, request)

    def test_combined_required_unsafe_identity_never_appends(self):
        from observability import invoke, semantic_record
        project = self.root / "project"
        project.mkdir()
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"]["trace_id"] = "CONTENT_MARKER"
        with self.assertRaises(ContractError):
            semantic_record(project, self.state, request)
        self.assertEqual(self.state.status()["observations"], 0)
        self.assertFalse((project / ".productcoach/telemetry").exists())

    def test_jsonl_parallel_complete_traces_pending_direct_replay(self):
        import telemetry
        project = self.root / "project"
        project.mkdir()
        requests = []
        work = "PRD-" + uuid.uuid4().hex
        for _ in range(2):
            event = self.semantic_request({"invocation_id": str(uuid.uuid4())})["event"]
            event.update(work_id=work, ts="2026-12-11T12:00:00Z", write_path="direct")
            end = {**event, "event_type": "step_end", "event_id": str(uuid.uuid4()),
                   "ts": "2026-12-11T12:01:00Z", "outcome": "completed",
                   "token_usage_source": "unavailable"}
            requests.append([event, end])
        direct = telemetry.events_path(project, work)
        direct.parent.mkdir(parents=True)
        direct.write_text(json.dumps(requests[0][0]) + "\n")
        processes = [subprocess.Popen([sys.executable, "-B", str(ROOT / "tools/telemetry.py"), "record",
                                      "--root", str(project), "--work-id", work, "--event", json.dumps(events)],
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                     for events in requests]
        for process in processes:
            stdout, stderr = process.communicate(timeout=10)
            self.assertEqual(process.returncode, 0, stdout + stderr)
        self.assertEqual(len(direct.read_text().splitlines()), 4)
        self.assertEqual(telemetry.validate(project, [work])["errors"], [])

    def test_durable_queue_failure_after_v1_append_reuses_original(self):
        from observability import invoke, semantic_record
        project = self.root / "project"
        project.mkdir()
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        request = self.semantic_request(invocation)
        with mock.patch.object(self.state, "enqueue", side_effect=ContractError("storage_unavailable")):
            receipt = semantic_record(project, self.state, request)
        self.assertEqual(receipt["outcome"], "pending")
        self.assertEqual(self.state.status()["observations"], 0)
        completed = semantic_record(project, self.state, request)
        self.assertEqual(completed["receipt_id"], receipt["receipt_id"])
        self.assertEqual(self.state.status()["observations"], 1)

    def test_cursor_does_not_skip_unacked_earlier_source(self):
        source = observation()["source_instance_id"]
        first = observation()
        second = observation(record_id=str(uuid.uuid4()), measurement_id=str(uuid.uuid4()))
        self.state.enqueue(first, cursor={"source_id": source, "sequence": 1})
        lease = self.state.claim(limit=1)
        self.state.finish(lease["lease_id"], "blocked", reason="record_conflict")
        self.state.enqueue(second, cursor={"source_id": source, "sequence": 2})
        lease = self.state.claim()
        self.state.finish(lease["lease_id"], "acked")
        self.assertEqual(self.state.cursors(), {})

    def test_native_scope_requires_explicit_binding_not_cwd_or_arrival_actor(self):
        from observability import invoke, observe
        project = self.root / "project"
        project.mkdir()
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        value = observation(invocation_id=invocation["invocation_id"], project_id=invocation["project_id"])
        with self.assertRaises(ContractError):
            observe(self.state, value)
        binding = {"schema": "pc_binding.v1", "binding_id": str(uuid.uuid4()),
                   "invocation_id": invocation["invocation_id"], "project_id": invocation["project_id"],
                   "native_source_instance_id": value["source_instance_id"],
                   "native_session_id": str(uuid.uuid4()), "effective_start": "2026-12-11T11:00:00Z",
                   "binding_basis": "exclusive_pc_scope", "runtime_provenance": invocation["runtime_provenance"]}
        self.state.bind(binding)
        value.update(binding_id=binding["binding_id"], native_session_id=binding["native_session_id"])
        self.assertEqual(observe(self.state, value)["record_id"], value["record_id"])
        wrong = {**value, "native_session_id": str(uuid.uuid4()), "record_id": str(uuid.uuid4())}
        with self.assertRaises(ContractError):
            observe(self.state, wrong)

    def test_existing_work_registration_is_stable_and_cross_project_write_rejects(self):
        from observability import invoke, semantic_record
        project = self.root / "project"
        project.mkdir()
        work = "PRD-fixture-observability-01"
        prds = project / "docs/product/v4/PRDs"
        prds.mkdir(parents=True)
        (prds / (work + ".md")).write_text("# Synthetic work document\n")
        invocation = invoke(project, ROOT, self.state, harness="opencode")
        request = self.semantic_request(invocation)
        request["event"].update(work_id=work, trace_id=work)
        receipt = semantic_record(project, self.state, request)
        self.assertEqual(receipt["outcome"], "committed")
        self.assertEqual(receipt, semantic_record(project, self.state, request))
        self.assertEqual(receipt["work_id"], self.state.register_work(invocation["project_id"], work, project))
        import telemetry
        local_event = json.loads(telemetry.events_path(project, work).read_text().splitlines()[0])
        self.assertEqual(local_event["work_id"], work)
        self.assertEqual(local_event["trace_id"], work)
        queued = self.state.db.execute("SELECT body FROM observations").fetchone()[0]
        self.assertNotIn(work, queued)
        other = self.root / "other"
        other.mkdir()
        with self.assertRaises(ContractError):
            semantic_record(other, self.state, request)

    def test_denied_both_stores_carries_selected_existing_v1_pending(self):
        project = self.root / "project"
        project.mkdir()
        work = "PRD-fixture-observability-01"
        docs = project / "docs/product/v4/PRDs"
        docs.mkdir(parents=True)
        (docs / (work + ".md")).write_text("# Synthetic work document\n")
        (project / ".productcoach").write_text("deliberately block fallback directory")
        global_root = self.root / "blocked"
        global_root.write_text("deliberately block global directory")
        request = self.semantic_request({"invocation_id": str(uuid.uuid4())})
        request["event"].update(work_id=work, trace_id=work, reason="CONTENT_MARKER")
        command = [sys.executable, "-B", str(ROOT / "tools/observability.py"), "semantic-record",
                   "--project", str(project), "--runtime-root", str(ROOT),
                   "--observability-root", str(global_root / "child")]
        result = subprocess.run(command, input=json.dumps(request), capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        pending = json.loads(result.stdout)["pending_events"]
        self.assertEqual(pending[0]["event_id"], request["event"]["event_id"])
        self.assertEqual(pending[0]["work_id"], work)
        self.assertNotIn("CONTENT_MARKER", result.stdout + result.stderr)
