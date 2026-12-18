#!/usr/bin/env python3
"""Transactional local receipts/outbox and private identity coordination (stdlib).

SQLite FULL commits precede delivery. No background drain, TTL or source scan.
Paths/continuity aliases stay in this private registry, never observation bodies.
"""
from __future__ import annotations

import contextlib
import json
import os
import random
import re
import sqlite3
import time
from pathlib import Path

from observation_contract import (
    ContractError, canonical, new_id, opaque, validate, validate_binding, validate_receipt,
)

QUEUE_STATES = ("pending", "in_flight", "acked", "retry_due", "blocked", "uncertain_partial")
WARNING_CODES = ("service_unavailable", "docker_unavailable", "storage_unavailable",
                 "storage_busy", "permission_denied", "ownership_unknown", "identity_conflict")
WARNING_CONTRACT = "pc-warning.v1"
SHARED_COLUMNS = {
    "projects": ("project_id", "anchor", "device", "inode", "status"),
    "checkouts": ("anchor", "checkout_id"),
    "mappings": ("namespace", "kind", "logical_id", "mapped_id"),
    "invocations": ("id", "body", "project_anchor"),
    "semantics": ("namespace", "event_id", "body", "receipt", "complete"),
    "bindings": ("id", "body", "receipt", "ended_at", "acknowledged"),
    "snapshots": ("source", "request_id", "attempt", "body"),
}
SHARED_KEYS = {
    "projects": ("project_id",), "checkouts": ("anchor",),
    "mappings": ("namespace", "kind", "logical_id"), "invocations": ("id",),
    "semantics": ("namespace", "event_id"), "bindings": ("id",),
    "snapshots": ("source", "request_id", "attempt"),
}


class State:
    def __init__(self, path: Path, *, clock=time.time, jitter=None, existing_only=False):
        self.path = Path(path)
        self.clock = clock
        self.jitter = jitter or (lambda: random.uniform(0.8, 1.2))
        self.peer_path = None
        self.project_root = None
        self.coverage_degraded = False
        self.failed_peers = set()
        try:
            if not existing_only:
                self.path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            self.db = sqlite3.connect(self.path.resolve().as_uri() + "?mode=rw" if existing_only else self.path,
                                      uri=existing_only, timeout=0.1, isolation_level=None)
            os.chmod(self.path, 0o600)
            self.db.row_factory = sqlite3.Row
            self.db.execute("PRAGMA synchronous=FULL")
            self.db.execute("PRAGMA busy_timeout=100")
            version = self.db.execute("PRAGMA user_version").fetchone()[0]
            if version not in (0, 1):
                raise ContractError("state_revision_unsupported")
            self.db.executescript("""
                CREATE TABLE IF NOT EXISTS observations (
                    namespace TEXT NOT NULL, record_id TEXT NOT NULL, measurement_id TEXT NOT NULL,
                    revision INTEGER, body TEXT NOT NULL, compare_body TEXT NOT NULL,
                    source_key TEXT, state TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
                    due REAL NOT NULL DEFAULT 0, lease_id TEXT, lease_until REAL,
                    cursor_source TEXT, cursor_seq INTEGER, ack_at REAL, reason TEXT,
                    PRIMARY KEY(namespace,record_id),
                    UNIQUE(namespace,source_key,revision));
                CREATE TABLE IF NOT EXISTS warnings (
                    contract TEXT NOT NULL, code TEXT NOT NULL, acknowledged INTEGER NOT NULL DEFAULT 0,
                    observed_at REAL NOT NULL, PRIMARY KEY(contract,code));
                CREATE TABLE IF NOT EXISTS cursors (source TEXT PRIMARY KEY, sequence INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS leases (name TEXT PRIMARY KEY, owner TEXT, expires REAL);
                CREATE TABLE IF NOT EXISTS projects (
                    project_id TEXT PRIMARY KEY, anchor TEXT UNIQUE,
                    device INTEGER, inode INTEGER, status TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS checkouts (
                    anchor TEXT PRIMARY KEY, checkout_id TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS mappings (
                    namespace TEXT NOT NULL, kind TEXT NOT NULL, logical_id TEXT NOT NULL,
                    mapped_id TEXT NOT NULL, PRIMARY KEY(namespace,kind,logical_id),
                    UNIQUE(kind,mapped_id));
                CREATE TABLE IF NOT EXISTS invocations (
                    id TEXT PRIMARY KEY, body TEXT NOT NULL, project_anchor TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS bindings (
                    id TEXT PRIMARY KEY, body TEXT NOT NULL, receipt TEXT NOT NULL,
                    ended_at TEXT, acknowledged INTEGER NOT NULL DEFAULT 0);
                CREATE TABLE IF NOT EXISTS snapshots (
                    source TEXT NOT NULL, request_id TEXT NOT NULL, attempt INTEGER NOT NULL,
                    body TEXT NOT NULL, PRIMARY KEY(source,request_id,attempt));
                CREATE TABLE IF NOT EXISTS semantics (
                    namespace TEXT NOT NULL, event_id TEXT NOT NULL, body TEXT NOT NULL,
                    receipt TEXT NOT NULL, complete INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY(namespace,event_id));
                CREATE TABLE IF NOT EXISTS ledger_identity (slot INTEGER PRIMARY KEY, id TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS known_ledgers (
                    id TEXT PRIMARY KEY, path TEXT NOT NULL UNIQUE,
                    project_anchor TEXT NOT NULL, recovery_order INTEGER NOT NULL DEFAULT 0);
                CREATE INDEX IF NOT EXISTS observation_cursor ON observations(cursor_source,cursor_seq,state);
                PRAGMA user_version=1;
            """)
            self.db.execute("INSERT OR IGNORE INTO ledger_identity VALUES(1,?)", (new_id(),))
            self.ledger_id = self.db.execute("SELECT id FROM ledger_identity WHERE slot=1").fetchone()[0]
        except (OSError, sqlite3.Error, ContractError) as exc:
            if hasattr(self, "db"):
                self.db.close()
            if isinstance(exc, ContractError):
                raise
            raise ContractError("storage_busy" if "locked" in str(exc) else "storage_unavailable") from None

    def close(self):
        self.db.close()

    def schemas(self):
        return ("main", "continuity") if self.peer_path is not None else ("main",)

    def coordinate(self, project_root):
        """One explicit project checkpoint, never directory discovery or a daemon."""
        project = Path(project_root).resolve()
        self._check_main_owner(project)
        self.project_root = project
        if self.peer_path is not None and self.peer_path != self.project_root / ".productcoach/observability/outbox.sqlite3":
            self._detach()
        try:
            if project / ".productcoach/observability/outbox.sqlite3" in self.failed_peers:
                return False
            return self._coordinate(project_root)
        except (OSError, sqlite3.Error, ContractError) as exc:
            if isinstance(exc, ContractError) and str(exc) not in ("storage_busy", "storage_unavailable"):
                raise
            self._detach()
            self.coverage_degraded = True
            # A failed complementary checkpoint must not discard a usable main.
            return False

    def _check_main_owner(self, project):
        """The existing physical checkpoint predicate, without coordination."""
        if self.path.name == "outbox.sqlite3" and self.path.parent.name == "observability" and \
                self.path.parent.parent.name == ".productcoach" and self.path.resolve().parents[2] != project:
            raise ContractError("binding_scope_conflict")

    def _semantic_main_identity(self, project):
        self._check_main_owner(project)
        main = next((Path(row[2]).resolve() for row in self.db.execute("PRAGMA database_list")
                     if row[1] == "main"), None)
        if main != self.path.resolve():
            raise ContractError("binding_scope_conflict")
        identity = self.db.execute("SELECT id FROM main.ledger_identity WHERE slot=1").fetchone()
        if identity is None:
            raise ContractError("storage_unavailable")
        return self.db, main, identity[0]

    def _detach(self):
        if any(row[1] == "continuity" for row in self.db.execute("PRAGMA database_list")):
            self.db.execute("DETACH DATABASE continuity")
        self.peer_path = None

    def _coordinate(self, project_root):
        project = Path(project_root).resolve()
        if not project.is_dir():
            raise ContractError("storage_unavailable")
        peer_path = project / ".productcoach/observability/outbox.sqlite3"
        if self.path.resolve() == peer_path:
            return
        if self.peer_path == peer_path:
            return
        peer = State(peer_path, clock=self.clock, jitter=self.jitter)
        try:
            if self.db.execute("PRAGMA journal_mode").fetchone()[0] != "delete" or \
                    peer.db.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                raise ContractError("state_revision_unsupported")
            peer_id = peer.ledger_id
            known = self.db.execute("SELECT path FROM known_ledgers WHERE id=?", (peer_id,)).fetchone()
            if known and Path(known["path"]) != peer_path:
                try:
                    old_stat, new_stat = Path(known["path"]).stat(), peer_path.stat()
                    copied = (old_stat.st_dev, old_stat.st_ino) != (new_stat.st_dev, new_stat.st_ino)
                except FileNotFoundError:
                    copied = False  # an evidenced move retains its location handle
                except OSError:
                    copied = True  # inaccessible is not proof of continuity
                if copied:
                    peer_id = new_id()
                    peer.db.execute("UPDATE ledger_identity SET id=? WHERE slot=1", (peer_id,))
        finally:
            peer.close()
        self._detach()
        self.db.execute("ATTACH DATABASE ? AS continuity", (str(peer_path),))
        self.db.execute("PRAGMA continuity.synchronous=FULL")
        self.peer_path = peer_path
        with self.transaction():
            self.db.execute("""INSERT INTO known_ledgers(id,path,project_anchor) VALUES(?,?,?)
                ON CONFLICT(id) DO UPDATE SET path=excluded.path,project_anchor=excluded.project_anchor""",
                            (peer_id, str(peer_path), str(project)))
            if self.peer_path is not None:
                # Private upstream evidence: fallback cannot treat an inaccessible
                # common-only original as an absent fact on a new admission.
                self.db.execute("""INSERT INTO continuity.known_ledgers(id,path,project_anchor) VALUES(?,?,'')
                    ON CONFLICT(id) DO UPDATE SET path=excluded.path""",
                                (self.ledger_id, str(self.path.resolve())))
        return self.peer_path is not None

    def _invocation_anchor(self, identity):
        rows = [self.db.execute(f"SELECT project_anchor FROM {schema}.invocations WHERE id=?",
                                (identity,)).fetchone() for schema in self.schemas()]
        anchors = {row[0] for row in rows if row}
        if len(anchors) > 1:
            raise ContractError("identity_conflict")
        if not anchors:
            return None
        anchor = Path(next(iter(anchors))).resolve()
        if self.project_root is not None and anchor != self.project_root:
            checkpoint = self.project_root / ".productcoach/observability/outbox.sqlite3"
            schema = "main" if self.path.resolve() == checkpoint else (
                "continuity" if self.peer_path == checkpoint else None)
            # An explicitly selected physical checkpoint retaining this original
            # invocation plus a proven-absent old root is move evidence. A live
            # copy or inaccessible old root is not. Never recreate the old root.
            if schema and self.db.execute(f"SELECT 1 FROM {schema}.invocations WHERE id=?",
                                           (identity,)).fetchone():
                try:
                    anchor.stat()
                except FileNotFoundError:
                    return self.project_root
                except OSError:
                    pass
        return anchor

    def select_invocation(self, identity):
        """Select a proven operation owner, never a recovery-selected location."""
        anchor = self._invocation_anchor(identity)
        if anchor is not None:
            self.coordinate(anchor)

    def _select_namespace(self, namespace):
        anchors = set()
        for row in self.db.execute("""SELECT id FROM invocations WHERE
                json_extract(body,'$.project_id')=? OR json_extract(body,'$.unresolved_invocation_id')=?
                OR json_extract(body,'$.source_instance_id')=?""", (namespace,) * 3):
            anchors.add(self._invocation_anchor(row[0]))
        for row in self.db.execute("SELECT body FROM bindings WHERE json_extract(body,'$.native_source_instance_id')=?",
                                   (namespace,)):
            anchor = self._invocation_anchor(json.loads(row["body"])["invocation_id"])
            if anchor:
                anchors.add(anchor)
        if self.project_root in anchors:
            return
        if len(anchors) == 1:
            self.coordinate(next(iter(anchors)))
        elif anchors:
            raise ContractError("identity_conflict")

    def _owns_namespace(self, namespace):
        namespace = namespace.split("/")[0]
        for schema in self.schemas():
            for row in self.db.execute(f"""SELECT id FROM {schema}.invocations
                    WHERE json_extract(body,'$.project_id')=? OR json_extract(body,'$.unresolved_invocation_id')=?
                    OR json_extract(body,'$.source_instance_id')=?""", (namespace,) * 3):
                if self._invocation_anchor(row["id"]) == self.project_root:
                    return True
            for row in self.db.execute(f"""SELECT body FROM {schema}.bindings
                    WHERE json_extract(body,'$.native_source_instance_id')=?""", (namespace,)):
                if self._invocation_anchor(json.loads(row["body"])["invocation_id"]) == self.project_root:
                    return True
        return False  # an unregistered native namespace is not ownership evidence

    def _owned(self, table, row):
        """Checkpoint only rows belonging to the explicitly selected checkout."""
        if self.project_root is None:
            return False
        if table == "invocations":
            return self._invocation_anchor(row["id"]) == self.project_root
        if table == "checkouts":
            return Path(row["anchor"]).resolve() == self.project_root
        if table == "projects":
            if row["anchor"] and Path(row["anchor"]).resolve() == self.project_root:
                return True
            # Git worktrees share a project anchor but not checkpoint ownership.
            return any(json.loads(item["body"]).get("project_id") == row["project_id"] and
                       Path(item["project_anchor"]).resolve() == self.project_root
                       for item in self.db.execute("SELECT body,project_anchor FROM invocations"))
        if table == "mappings":
            return self._owns_namespace(row["namespace"])
        value = json.loads(row["body"])
        if table == "semantics":
            value = json.loads(row["receipt"])
        anchor = self._invocation_anchor(value["invocation_id"])
        return anchor == self.project_root if anchor is not None else table == "observations"

    def shared_get(self, table, **criteria):
        """Immutable shared lookup/checkpoint within the same FULL transaction."""
        columns = SHARED_COLUMNS[table]
        if not criteria or not set(criteria) <= set(columns):
            raise ContractError("internal_error")
        if not self.db.in_transaction:
            with self.transaction():
                return self.shared_get(table, **criteria)
        where = " AND ".join(key + " IS ?" for key in criteria)
        rows = [self.db.execute(f"SELECT * FROM {schema}.{table} WHERE {where}",
                               tuple(criteria.values())).fetchone() for schema in self.schemas()]
        rows = [row if schema == "main" or row is None or self._owned(table, row) else None
                for schema, row in zip(self.schemas(), rows)]
        present = [dict(row) for row in rows if row is not None]
        if not present:
            return None
        chosen = present[0]
        if len(present) == 2 and present[0] != present[1]:
            if table == "semantics":
                chosen = self._reconcile_intent(rows)
            elif table == "bindings" and all(present[0][key] == present[1][key]
                                             for key in ("id", "body", "receipt")):
                ends = {row["ended_at"] for row in present if row["ended_at"] is not None}
                if len(ends) > 1:
                    raise ContractError("identity_conflict")
                chosen = {**chosen, "ended_at": next(iter(ends), None),
                          "acknowledged": max(row["acknowledged"] for row in present)}
            else:
                raise ContractError("identity_conflict")
        self.shared_write(table, chosen)
        return chosen

    def _reconcile_intent(self, rows, *, connection=None, source=None):
        """Only proven local forward completion may replace its own pending intent."""
        pending, complete = sorted((dict(row) for row in rows), key=lambda row: row["complete"])
        if pending["complete"] != 0 or complete["complete"] != 1 or pending["body"] != complete["body"]:
            raise ContractError("semantic_conflict")
        before, after = json.loads(pending["receipt"]), json.loads(complete["receipt"])
        validate_receipt(before)
        validate_receipt(after)
        if any(before.get(key) != after.get(key) for key in ("invocation_id", "event_id", "work_id", "project_id")):
            raise ContractError("semantic_conflict")
        connection = connection or self.db
        source = source or self.schemas()[next(i for i, row in enumerate(rows) if row["complete"] == 1)]
        record = connection.execute(f"SELECT body FROM {source}.observations WHERE record_id=? AND measurement_id=?",
                                 (before["receipt_id"], before["event_id"])).fetchone()
        intent = json.loads(complete["body"])
        if record is None:
            raise ContractError("semantic_conflict")
        value = validate(json.loads(record["body"]))
        if value["payload"].get("event") != intent["event"] or value["invocation_id"] != before["invocation_id"]:
            raise ContractError("semantic_conflict")
        if after.get("operation") == "bind":
            binding = connection.execute(f"SELECT body,receipt FROM {source}.bindings WHERE id=?",
                                      (after.get("binding_id"),)).fetchone()
            if binding is None or json.loads(binding["body"]) != intent["binding"] or \
                    json.loads(binding["receipt"]) != after:
                raise ContractError("semantic_conflict")
        elif any(before.get(key) != after.get(key) for key in ("receipt_id", "nonce", "operation")):
            raise ContractError("semantic_conflict")
        return complete

    def _semantic_record_id(self, row, connection):
        """Validate exact key/owner/body; return the original projection identity."""
        intent, receipt = json.loads(row["body"]), json.loads(row["receipt"])
        validate_receipt(receipt)
        if row["complete"] not in (0, 1):
            raise ContractError("semantic_conflict")
        event = intent["event"]
        invocation = connection.execute("SELECT * FROM invocations WHERE id=?",
                                         (receipt["invocation_id"],)).fetchone()
        if invocation is None:
            raise ContractError("semantic_conflict")
        owner = json.loads(invocation["body"])
        if row["namespace"] != self.namespace(owner) + "/" + event["work_id"] or \
                row["event_id"] != event["event_id"] or receipt.get("event_id") != event["event_id"]:
            raise ContractError("semantic_conflict")
        if row["complete"] == 0:
            return receipt["receipt_id"]
        namespace = self.namespace(owner) + "/semantic/" + (
            receipt["work_id"] if event["work_id"] != "kickoff" else "kickoff")
        records = connection.execute("SELECT * FROM observations WHERE namespace=? AND measurement_id=? LIMIT 2",
                                      (namespace, row["event_id"])).fetchall()
        if len(records) != 1:
            raise ContractError("semantic_conflict")
        value = validate(json.loads(records[0]["body"]))
        if value["payload"].get("event") != event or value["invocation_id"] != receipt["invocation_id"] or \
                value["source_instance_id"] != owner["source_instance_id"]:
            raise ContractError("semantic_conflict")
        if receipt["operation"] == "record":
            if receipt["receipt_id"] != value["record_id"]:
                raise ContractError("semantic_conflict")
        else:
            binding = connection.execute("SELECT body,receipt FROM bindings WHERE id=?",
                                          (receipt.get("binding_id"),)).fetchone()
            if binding is None or json.loads(binding["body"]) != intent["binding"] or \
                    json.loads(binding["receipt"]) != receipt:
                raise ContractError("semantic_conflict")
        return value["record_id"]

    def semantic_original(self, namespace, event_id):
        """Resolve original/absence BEFORE reservation. Unknown is never absence.

        A private mapping records an admissible reservation, atomically with its
        intent. Unmarked legacy candidates need accessible canonical evidence;
        reopening an unproven pending row cannot promote it into history.
        """
        if not self.db.in_transaction:
            raise ContractError("internal_error")
        try:
            with self._recovery_budget() as deadline:
                return self._semantic_original(namespace, event_id, deadline)
        except sqlite3.Error as exc:
            raise ContractError("storage_busy" if "locked" in str(exc) or "interrupted" in str(exc)
                                else "storage_unavailable") from None

    def _semantic_original(self, namespace, event_id, deadline):
        old = self.shared_get("semantics", namespace=namespace, event_id=event_id)
        certificate = self.shared_get("mappings", namespace=namespace,
                                      kind="semantic_reservation", logical_id=event_id)
        proved = old is not None and certificate is not None and \
            certificate["mapped_id"] == self._semantic_record_id(old, self.db)
        upstreams = self.db.execute("SELECT path FROM known_ledgers WHERE project_anchor='' LIMIT 9").fetchall()
        if len(upstreams) > 8:
            raise ContractError("storage_busy")
        for upstream in upstreams:
            connection = None
            try:
                if time.monotonic() >= deadline:
                    raise ContractError("storage_busy")
                connection = sqlite3.connect(Path(upstream["path"]).as_uri() + "?mode=ro", uri=True,
                                             timeout=max(0, deadline - time.monotonic()), isolation_level=None)
                connection.row_factory = sqlite3.Row
                connection.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
                connection.execute("BEGIN")
                if connection.execute("PRAGMA user_version").fetchone()[0] != 1:
                    raise ContractError("state_revision_unsupported")
                remote = connection.execute("SELECT * FROM semantics WHERE namespace=? AND event_id=?",
                                             (namespace, event_id)).fetchone()
                nested = connection.execute("SELECT 1 FROM known_ledgers WHERE project_anchor='' LIMIT 1").fetchone()
                if nested:
                    # No recursive discovery: a noncanonical upstream must have
                    # its own exact admissible reservation, not merely a candidate.
                    marker = connection.execute("""SELECT mapped_id FROM mappings WHERE namespace=?
                        AND kind='semantic_reservation' AND logical_id=?""", (namespace, event_id)).fetchone()
                    if remote is None or marker is None or marker[0] != self._semantic_record_id(remote, connection):
                        raise ContractError("storage_unavailable")
                if remote is None:
                    continue
                remote = dict(remote)
                self._semantic_record_id(remote, connection)
                chosen = remote
                if old is not None and old != remote:
                    chosen = self._reconcile_intent([old, remote],
                        connection=connection if remote["complete"] else self.db, source="main")
                if chosen == remote:
                    receipt = json.loads(remote["receipt"])
                    invocation = dict(connection.execute("SELECT * FROM invocations WHERE id=?",
                                                          (receipt["invocation_id"],)).fetchone())
                    existing = self.shared_get("invocations", id=invocation["id"])
                    if existing is not None and existing != invocation:
                        raise ContractError("identity_conflict")
                    if Path(invocation["project_anchor"]).resolve() != self.project_root and \
                            self._invocation_anchor(invocation["id"]) != self.project_root:
                        raise ContractError("storage_unavailable")
                    self.shared_write("invocations", invocation)
                    intent = json.loads(remote["body"])
                    if remote["complete"]:
                        if intent["binding"]:
                            binding = dict(connection.execute("SELECT * FROM bindings WHERE id=?",
                                (intent["binding"]["binding_id"],)).fetchone())
                            existing = self.shared_get("bindings", id=binding["id"])
                            if existing is not None and existing != binding:
                                raise ContractError("binding_conflict")
                            self.shared_write("bindings", binding)
                        record = connection.execute("SELECT * FROM observations WHERE record_id=?",
                            (self._semantic_record_id(remote, connection),)).fetchone()
                        self._copy_observation(dict(record), "main")
                        if self.peer_path is not None:
                            self._copy_observation(dict(record), "continuity")
                    for kind, logical in (("trace", intent["event"]["trace_id"]), ("span", intent["event"]["span_id"])):
                        alias = connection.execute("""SELECT * FROM mappings WHERE namespace=? AND kind=?
                            AND logical_id=?""", (namespace.split("/")[0], kind, logical)).fetchone()
                        if alias:
                            existing = self.shared_get("mappings", namespace=alias["namespace"],
                                                       kind=kind, logical_id=logical)
                            if existing is not None and existing != dict(alias):
                                raise ContractError("identity_conflict")
                            self.shared_write("mappings", dict(alias))
                    self.shared_write("semantics", remote)
                    old = remote
                proved = True
            except (OSError, sqlite3.Error) as exc:
                if not proved:
                    raise ContractError("storage_busy" if "locked" in str(exc) or "interrupted" in str(exc)
                                        else "storage_unavailable") from None
            except ContractError as exc:
                if not proved or str(exc) not in ("storage_busy", "storage_unavailable"):
                    raise
            finally:
                if connection is not None:
                    connection.close()
        if old is None and certificate is not None:
            raise ContractError("storage_unavailable")  # orphan admission is not absence
        if old is not None:
            # Canonical main, proven accessible absence, or an exact prior
            # admission. This is not a flag supplied by the semantic caller.
            identity = self._semantic_record_id(old, self.db)
            if certificate is not None and certificate["mapped_id"] != identity:
                raise ContractError("semantic_conflict")
            self.shared_write("mappings", dict(namespace=namespace, kind="semantic_reservation",
                                               logical_id=event_id, mapped_id=identity))
        if time.monotonic() >= deadline:
            raise ContractError("storage_busy")
        return old

    def admit_semantic(self, project, resolve, reserve):
        """Readonly resolution, locked read-set revalidation, one admitted commit."""
        project = Path(project).resolve()
        main_identity = self._semantic_main_identity(project)
        try:
            with self._recovery_budget() as deadline:
                with _SemanticReadSet(self, project, deadline) as view:
                    resolve(view)
                    before = view.signature()
                # Attachment is deferred until admission. No identity import or
                # bootstrap/known-ledger subcommit is performed by this path.
                self.project_root = project
                peer = project / ".productcoach/observability/outbox.sqlite3"
                if self.peer_path != peer:
                    self._detach()
                    if self.path.resolve() != peer and peer not in self.failed_peers and peer.is_file():
                        try:
                            self.db.execute("ATTACH DATABASE ? AS continuity", (peer.as_uri() + "?mode=rw",))
                            self.db.execute("PRAGMA continuity.synchronous=FULL")
                            self.peer_path = peer
                        except sqlite3.Error:
                            self._detach()
                            self.coverage_degraded = True
                if any(self.db.execute(f"PRAGMA {schema}.journal_mode").fetchone()[0] != "delete"
                       for schema in self.schemas()):
                    raise ContractError("state_revision_unsupported")
                remaining = max(0, min(100, int((deadline - time.monotonic()) * 1000)))
                self.db.execute(f"PRAGMA busy_timeout={remaining}")
                with self.transaction():
                    if self._semantic_main_identity(project) != main_identity:
                        raise ContractError("binding_scope_conflict")
                    with _SemanticReadSet(self, project, deadline, locked=True) as view:
                        plan = resolve(view)
                        if view.signature() != before:
                            raise ContractError("storage_busy")
                        result = reserve(view, plan)
                        if time.monotonic() >= deadline:
                            raise ContractError("storage_busy")
                    return result
        except sqlite3.Error as exc:
            raise ContractError("storage_busy" if "locked" in str(exc) or "interrupted" in str(exc)
                                else "storage_unavailable") from None
        finally:
            self.db.execute("PRAGMA busy_timeout=100")

    def shared_write(self, table, row):
        """Write validated metadata to both local stores, NOT a receiver ack."""
        columns, keys = SHARED_COLUMNS[table], SHARED_KEYS[table]
        if set(row) != set(columns):
            raise ContractError("internal_error")
        if not self.db.in_transaction:
            with self.transaction():
                return self.shared_write(table, row)
        updates = ",".join(key + "=excluded." + key for key in columns if key not in keys)
        statement = (f"({','.join(columns)}) VALUES({','.join('?' for _ in columns)}) "
                     f"ON CONFLICT({','.join(keys)}) DO UPDATE SET {updates}")
        for schema in self.schemas():
            if schema == "continuity" and not self._owned(table, row):
                continue
            self.db.execute(f"INSERT INTO {schema}.{table}" + statement, tuple(row[key] for key in columns))

    @contextlib.contextmanager
    def transaction(self):
        try:
            try:
                self.db.execute("BEGIN IMMEDIATE")
            except sqlite3.Error:
                if self.peer_path is None:
                    raise
                # No body has executed: discard the failed coordination only.
                self._detach()
                self.coverage_degraded = True
                self.db.execute("BEGIN IMMEDIATE")
            yield
            self.db.execute("COMMIT")
        except sqlite3.Error as exc:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            if self.peer_path is not None:
                self.failed_peers.add(self.peer_path)
                self._detach()
                self.coverage_degraded = True
            code = "storage_busy" if "locked" in str(exc) else "storage_unavailable"
            raise ContractError(code) from None
        except Exception:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    @staticmethod
    def namespace(value):
        return value.get("project_id") or value["unresolved_invocation_id"]

    @classmethod
    def dedup_namespace(cls, value):
        project = cls.namespace(value)
        if value["kind"] == "semantic_projection":
            return project + "/semantic/" + value.get("work_id", "kickoff")
        return project + "/" + value["source_instance_id"]

    def enqueue(self, value, *, source_key=None, cursor=None):
        """Return persisted original receipt on replay, BEFORE generating new facts."""
        validate(value)
        if not self.db.in_transaction:
            self.select_invocation(value["invocation_id"])
        namespace = self.dedup_namespace(value)
        if source_key is not None:
            opaque(source_key)
        if cursor:
            if not isinstance(cursor, dict) or set(cursor) != {"source_id", "sequence"}:
                raise ContractError("invalid_cursor")
            opaque(cursor["source_id"])
            if cursor["source_id"] != value["source_instance_id"]:
                raise ContractError("invalid_cursor")
            if type(cursor["sequence"]) is not int or not 0 <= cursor["sequence"] < 2**63:
                raise ContractError("invalid_cursor")
        body = canonical(value)
        comparison = canonical({k: v for k, v in value.items() if k not in ("observed_at", "record_id")})
        revision = value.get("source_revision")
        with contextlib.nullcontext() if self.db.in_transaction else self.transaction():
            if self.peer_path is not None:
                rows = self.db.execute("""SELECT * FROM continuity.observations WHERE namespace=? AND
                    (record_id=? OR measurement_id=? OR (source_key IS NOT NULL AND source_key=?)) LIMIT 100""",
                    (namespace, value["record_id"], value["measurement_id"], source_key)).fetchall()
                for row in rows:
                    if self._owned("observations", row):
                        self._copy_observation(dict(row), "main")
            old = self.db.execute(
                "SELECT * FROM observations WHERE namespace=? AND record_id=?", (namespace, value["record_id"])
            ).fetchone()
            if old:
                if old["body"] != body:
                    raise ContractError("record_conflict")
                if self.peer_path is not None:
                    self._copy_observation(dict(old), "continuity")
                return json.loads(old["body"])
            if source_key:
                revisions = self.db.execute("""SELECT revision FROM observations
                    WHERE namespace=? AND source_key=?""", (namespace, source_key)).fetchall()
                if revisions and (revision is None or any(row["revision"] is None for row in revisions)) and \
                        any(row["revision"] != revision for row in revisions):
                    raise ContractError("source_conflict")
                old = self.db.execute(
                    "SELECT * FROM observations WHERE namespace=? AND source_key=? AND revision IS ?",
                    (namespace, source_key, revision)).fetchone()
                if old:
                    if old["compare_body"] != comparison:
                        raise ContractError("source_conflict")
                    if self.peer_path is not None:
                        self._copy_observation(dict(old), "continuity")
                    return json.loads(old["body"])
            existing = self.db.execute(
                "SELECT * FROM observations WHERE namespace=? AND measurement_id=? AND revision IS ?",
                (namespace, value["measurement_id"], revision)).fetchone()
            if existing and existing["compare_body"] != comparison:
                raise ContractError("revision_conflict")
            if existing:
                if self.peer_path is not None:
                    self._copy_observation(dict(existing), "continuity")
                return json.loads(existing["body"])
            supersedes = value.get("supersedes_record_id")
            if supersedes:
                old = self.db.execute(
                    "SELECT * FROM observations WHERE namespace=? AND record_id=?", (namespace, supersedes)
                ).fetchone()
                if not old or old["measurement_id"] != value["measurement_id"] or revision is None or \
                        old["revision"] is None or revision <= old["revision"]:
                    raise ContractError("invalid_revision")
            semantic_proof = False
            if value["kind"] == "semantic_projection":
                work = "PRD-" + value["work_id"].replace("-", "") if "work_id" in value else "kickoff"
                key = self.namespace(value) + "/" + work
                intent = self.semantic_original(key, value["measurement_id"])
                if intent is not None:
                    original = json.loads(intent["body"])
                    receipt = json.loads(intent["receipt"])
                    semantic_proof = self._semantic_record_id(intent, self.db) == value["record_id"] and \
                        receipt["invocation_id"] == value["invocation_id"] and \
                        original["event"] == value["payload"].get("event") and \
                        source_key in (None, value["measurement_id"])
                    if not semantic_proof:
                        raise ContractError("semantic_conflict")
            for upstream in self.db.execute("SELECT path FROM known_ledgers WHERE project_anchor=''"):
                if semantic_proof:
                    continue
                connection = None
                try:
                    connection = sqlite3.connect(Path(upstream["path"]).as_uri() + "?mode=ro",
                                                 uri=True, timeout=0.1)
                    connection.row_factory = sqlite3.Row
                    original = connection.execute("""SELECT * FROM observations WHERE namespace=?
                        AND (record_id=? OR measurement_id=? OR (source_key IS NOT NULL AND source_key=?))
                        AND revision IS ? LIMIT 1""",
                        (namespace, value["record_id"], value["measurement_id"], source_key, revision)).fetchone()
                    if original:
                        if original["compare_body"] != comparison:
                            raise ContractError("source_conflict")
                        self._copy_observation(dict(original), "main")
                        return json.loads(original["body"])
                except (OSError, sqlite3.Error):
                    # Inaccessible is not absent. Keep the candidate pending.
                    raise ContractError("storage_unavailable") from None
                finally:
                    if connection is not None:
                        connection.close()
            self.db.execute("""
                INSERT INTO observations(namespace,record_id,measurement_id,revision,body,compare_body,
                    source_key,state,cursor_source,cursor_seq) VALUES(?,?,?,?,?,?,?,?,?,?)
            """, (namespace, value["record_id"], value["measurement_id"], revision, body, comparison,
                  source_key, "pending", cursor.get("source_id") if cursor else None,
                  cursor.get("sequence") if cursor else None))
            if self.peer_path is not None:
                row = self.db.execute("SELECT * FROM observations WHERE namespace=? AND record_id=?",
                                      (namespace, value["record_id"])).fetchone()
                self._copy_observation(dict(row), "continuity")
        return value

    def _copy_observation(self, row, target):
        """Only identical facts may share a receipt; retain actual origin delivery state."""
        if target == "continuity" and not self._owned("observations", row):
            return
        old = self.db.execute(f"SELECT * FROM {target}.observations WHERE namespace=? AND record_id=?",
                              (row["namespace"], row["record_id"])).fetchone()
        if old is not None:
            immutable = ("namespace", "record_id", "measurement_id", "revision", "body",
                         "compare_body", "source_key", "cursor_source", "cursor_seq")
            if any(old[key] != row[key] for key in immutable):
                raise ContractError("record_conflict")
            candidates = [dict(old), row]
            acked = [item for item in candidates if item["state"] == "acked"]
            if any(item["ack_at"] is None for item in acked):
                raise ContractError("receipt_conflict")
            if acked:
                chosen = max(acked, key=lambda item: item["ack_at"])
            else:
                rank = {"pending": 0, "retry_due": 1, "in_flight": 2, "blocked": 3, "uncertain_partial": 4}
                chosen = max(candidates, key=lambda item: (item["attempts"], rank[item["state"]],
                                                           item["lease_until"] or 0))
            merged = {**chosen, "attempts": max(item["attempts"] for item in candidates),
                      "due": max(item["due"] for item in candidates)}
            self.db.execute(f"UPDATE {target}.observations SET state=?,attempts=?,due=?,lease_id=?,"
                            "lease_until=?,ack_at=?,reason=? WHERE namespace=? AND record_id=?",
                tuple(merged[key] for key in ("state", "attempts", "due", "lease_id", "lease_until",
                                              "ack_at", "reason", "namespace", "record_id")))
            return
        columns = tuple(row)
        self.db.execute(f"INSERT INTO {target}.observations({','.join(columns)}) "
                        f"VALUES({','.join('?' for _ in columns)})", tuple(row.values()))

    def checkpoint_measurement(self, namespace, measurement_id):
        if self.peer_path is None:
            return
        for source, target in (("main", "continuity"), ("continuity", "main")):
            for row in self.db.execute(f"SELECT * FROM {source}.observations "
                    "WHERE namespace=? AND measurement_id=? LIMIT 100", (namespace, measurement_id)).fetchall():
                if self._owned("observations", row):
                    self._copy_observation(dict(row), target)

    @contextlib.contextmanager
    def _recovery_budget(self):
        deadline = time.monotonic() + 0.1
        self.db.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
        try:
            yield deadline
        finally:
            self.db.set_progress_handler(None, 0)

    def _touch_location(self, identity):
        self.db.execute("UPDATE known_ledgers SET recovery_order="
                        "(SELECT MAX(recovery_order)+1 FROM known_ledgers) WHERE id=?", (identity,))

    def recover_known(self, *, limit=100):
        """Recover one registered location, at most one bounded record batch."""
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ContractError("invalid_budget")
        known = self.db.execute("SELECT * FROM known_ledgers WHERE project_anchor!='' "
                               "ORDER BY recovery_order,id LIMIT 1").fetchone()
        if known is None:
            return {"copied": 0, "remaining": 0}
        if not Path(known["path"]).is_file():
            with self.transaction():
                self._touch_location(known["id"])
            return {"copied": 0, "remaining": None, "reason": "storage_unavailable"}
        worker = None
        try:
            # Recovery owns a distinct connection and attachment for its entire
            # finite lifetime. It cannot replace this operation's B checkpoint.
            worker = State(self.path, clock=self.clock, jitter=self.jitter, existing_only=True)
            worker.project_root = Path(known["project_anchor"]).resolve()
            peer = State(Path(known["path"]), existing_only=True)
            try:
                if peer.ledger_id != known["id"]:
                    raise ContractError("identity_conflict")
            finally:
                peer.close()
            worker.db.execute("ATTACH DATABASE ? AS continuity", (str(known["path"]),))
            worker.db.execute("PRAGMA continuity.synchronous=FULL")
            worker.peer_path = Path(known["path"])
            return worker._recover_selected(known, limit)
        except (ContractError, sqlite3.Error) as exc:
            if str(exc) not in ("storage_busy", "storage_unavailable"):
                if isinstance(exc, ContractError):
                    raise
            with self.transaction():
                self._touch_location(known["id"])
            self.coverage_degraded = True
            return {"copied": 0, "remaining": None,
                    "reason": "storage_busy" if "locked" in str(exc) or str(exc) == "storage_busy"
                              else "storage_unavailable"}
        finally:
            if worker is not None:
                worker.close()

    def _recover_selected(self, known, limit):
        copied = 0
        if any(self.db.execute(f"PRAGMA {schema}.journal_mode").fetchone()[0] != "delete"
               for schema in self.schemas()):
            raise ContractError("state_revision_unsupported")
        with self._recovery_budget() as deadline, self.transaction():
            if self.peer_path is None:
                raise ContractError("storage_busy")
            # Metadata has the same owner as its invocation, not the opener.
            for table in ("invocations", "projects", "checkouts", "mappings", "bindings", "snapshots", "semantics"):
                keys = SHARED_KEYS[table]
                candidates = self.db.execute(
                    f"SELECT p.* FROM continuity.{table} p LEFT JOIN main.{table} m ON " +
                    " AND ".join("p." + key + "=m." + key for key in keys) +
                    " WHERE m." + keys[0] + " IS NULL LIMIT ?", (limit,)).fetchall()
                for row in candidates:
                    if self._owned(table, row):
                        self.shared_get(table, **{key: row[key] for key in keys})
            # Validate bounded alias/intent candidates before admitting queued facts.
            for table, keys in (("mappings", ("namespace", "kind", "logical_id")),
                                ("semantics", ("namespace", "event_id"))):
                different = self.db.execute(
                    f"SELECT p.* FROM continuity.{table} p JOIN main.{table} m ON " +
                    " AND ".join("p." + key + "=m." + key for key in keys) +
                    " WHERE " + " OR ".join("p." + col + " IS NOT m." + col for col in SHARED_COLUMNS[table]) +
                    " LIMIT ?", (limit,)).fetchall()
                for row in different:
                    if self._owned(table, row):
                        self.shared_get(table, **{key: row[key] for key in keys})
            rows = self.db.execute("""SELECT p.* FROM continuity.observations p
                LEFT JOIN main.observations m ON p.namespace=m.namespace AND p.record_id=m.record_id
                WHERE m.record_id IS NULL OR m.body!=p.body OR m.state IS NOT p.state
                    OR m.attempts IS NOT p.attempts OR m.due IS NOT p.due
                    OR m.lease_id IS NOT p.lease_id OR m.lease_until IS NOT p.lease_until
                    OR m.ack_at IS NOT p.ack_at OR m.reason IS NOT p.reason
                ORDER BY p.rowid LIMIT ?""", (limit,)).fetchall()
            for row in rows:
                if time.monotonic() >= deadline:
                    raise ContractError("storage_busy")
                if not self._owned("observations", row):
                    continue
                self._copy_observation(dict(row), "main")
                selected = self.db.execute("SELECT * FROM main.observations WHERE namespace=? AND record_id=?",
                                            (row["namespace"], row["record_id"])).fetchone()
                self._copy_observation(dict(selected), "continuity")
                copied += 1
            self._advance_sources({row["cursor_source"] for row in rows if row["cursor_source"]})
            remaining = self.db.execute("""SELECT COUNT(*) FROM continuity.observations p
                WHERE NOT EXISTS(SELECT 1 FROM main.observations m
                    WHERE m.namespace=p.namespace AND m.record_id=p.record_id AND m.body=p.body)""").fetchone()[0]
            self._touch_location(known["id"])
        return {"copied": copied, "remaining": remaining}

    def current_measurement(self, value):
        rows = self.db.execute(
            "SELECT body,revision FROM observations WHERE namespace=? AND measurement_id=?",
            (self.dedup_namespace(value), value["measurement_id"])).fetchall()
        if not rows:
            return None
        if len(rows) > 1 and any(row["revision"] is None for row in rows):
            raise ContractError("ordering_unknown")
        return json.loads(max(rows, key=lambda row: row["revision"] or 0)["body"])

    def claim(self, *, limit=100, lease_seconds=2.0):
        if not 1 <= limit <= 100 or not 0 < lease_seconds <= 30:
            raise ContractError("invalid_budget")
        now, lease = self.clock(), new_id()
        candidates = self.db.execute("""SELECT * FROM observations WHERE
            (state IN ('pending','retry_due') AND due<=?) OR (state='in_flight' AND lease_until<=?)
            ORDER BY rowid LIMIT ?""", (now, now, limit)).fetchall()
        self._checkpoint_delivery(candidates, refresh=True)
        with self.transaction():
            self.db.execute("""UPDATE observations SET state='retry_due',due=?,lease_id=NULL,lease_until=NULL
                WHERE state='in_flight' AND lease_until<=?""", (now, now))
            rows = self.db.execute("""SELECT rowid,namespace,record_id,body FROM observations
                WHERE state IN ('pending','retry_due') AND due<=? ORDER BY rowid LIMIT ?""",
                                   (now, limit)).fetchall()
            self.db.executemany("""UPDATE observations SET state='in_flight',lease_id=?,lease_until=?
                WHERE rowid=?""", [(lease, now + lease_seconds, row["rowid"]) for row in rows])
            if self.peer_path is not None:
                self.db.executemany("""UPDATE continuity.observations SET state='in_flight',
                    lease_id=?,lease_until=? WHERE namespace=? AND record_id=? AND body=?""",
                    [(lease, now + lease_seconds, row["namespace"], row["record_id"], row["body"]) for row in rows])
        self._checkpoint_delivery(rows)
        return {"lease_id": lease, "records": [json.loads(row["body"]) for row in self.db.execute(
            "SELECT body FROM observations WHERE lease_id=? AND state='in_flight'", (lease,))]}

    def release_tail(self, lease_id, keep):
        """Return unsent batch tail unchanged; oversize singleton is handled by finish."""
        with self.transaction():
            rows = self.db.execute(
                "SELECT rowid,namespace,record_id,body FROM observations WHERE lease_id=? ORDER BY rowid",
                (lease_id,)).fetchall()
            self.db.executemany(
                "UPDATE observations SET state='pending',lease_id=NULL,lease_until=NULL WHERE rowid=?",
                [(row["rowid"],) for row in rows[keep:]])
            if self.peer_path is not None:
                for row in rows[keep:]:
                    self.db.execute("""UPDATE continuity.observations SET state='pending',
                        lease_id=NULL,lease_until=NULL WHERE namespace=? AND record_id=? AND body=? AND lease_id=?""",
                        (row["namespace"], row["record_id"], row["body"], lease_id))
        self._checkpoint_delivery(rows[keep:])

    def finish(self, lease_id, state, *, reason="none", retry_after=0):
        opaque(lease_id)
        if state not in ("acked", "retry_due", "blocked", "uncertain_partial"):
            raise ContractError("invalid_delivery_state")
        if reason not in ("none", "transport_unavailable", "contract_invalid", "ownership_unknown",
                          "record_conflict", "payload_too_large", "partial_success", "permission_denied"):
            raise ContractError("invalid_reason")
        now = self.clock()
        with self.transaction():
            rows = self.db.execute(
                "SELECT * FROM observations WHERE lease_id=? AND state='in_flight'", (lease_id,)).fetchall()
            if not rows or any(row["lease_until"] <= now for row in rows):
                raise ContractError("lease_expired")
            for row in rows:
                attempts = row["attempts"] + 1
                delay = max(min(300, (2 ** min(attempts - 1, 9)) * self.jitter()), retry_after)
                self.db.execute("""UPDATE observations SET state=?,attempts=?,due=?,lease_id=NULL,
                    lease_until=NULL,reason=?,ack_at=? WHERE namespace=? AND record_id=?""",
                                (state, attempts, now + delay, reason, now if state == "acked" else None,
                                 row["namespace"], row["record_id"]))
                if self.peer_path is not None:
                    self.db.execute("""UPDATE continuity.observations SET state=?,attempts=?,due=?,
                        lease_id=NULL,lease_until=NULL,reason=?,ack_at=?
                        WHERE namespace=? AND record_id=? AND body=?""",
                        (state, attempts, now + delay, reason, now if state == "acked" else None,
                         row["namespace"], row["record_id"], row["body"]))
        # The main ack is durable first. Each row then checkpoints only its own
        # ledger; a failed/unknown owner never licenses a source watermark.
        self._checkpoint_delivery(rows, advance=state == "acked")

    def _checkpoint_delivery(self, rows, *, advance=False, refresh=False):
        deadline = time.monotonic() + 0.1
        groups = {}
        for row in rows:
            value = json.loads(row["body"])
            anchor = self._invocation_anchor(value["invocation_id"]) or self.project_root
            groups.setdefault(anchor, []).append(row)
        for anchor, group in groups.items():
            worker = None
            try:
                if time.monotonic() >= deadline:
                    raise ContractError("storage_busy")
                if anchor is None or self.path.resolve() == anchor / ".productcoach/observability/outbox.sqlite3":
                    with self.transaction():
                        if advance:
                            self._advance_sources({row["cursor_source"] for row in group if "cursor_source" in row.keys()
                                                   and row["cursor_source"]})
                    continue
                # Never create a missing registered owner as a side effect of sync.
                worker = State(self.path, clock=self.clock, jitter=self.jitter, existing_only=True)
                worker.project_root = anchor
                path = anchor / ".productcoach/observability/outbox.sqlite3"
                if not path.is_file():
                    raise ContractError("storage_unavailable")
                worker.db.execute("ATTACH DATABASE ? AS continuity", (path.as_uri() + "?mode=rw",))
                worker.db.execute("PRAGMA continuity.synchronous=FULL")
                worker.peer_path = path
                if any(worker.db.execute(f"PRAGMA {schema}.journal_mode").fetchone()[0] != "delete"
                       for schema in worker.schemas()):
                    raise ContractError("state_revision_unsupported")
                if time.monotonic() >= deadline:
                    raise ContractError("storage_busy")
                remaining = max(1, int((deadline - time.monotonic()) * 1000))
                worker.db.execute(f"PRAGMA busy_timeout={min(100, remaining)}")
                worker.db.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
                with worker.transaction():
                    if worker.peer_path is None:
                        raise ContractError("storage_busy")
                    sources = set()
                    for row in group:
                        selected = worker.db.execute("SELECT * FROM main.observations WHERE namespace=? AND record_id=?",
                                                     (row["namespace"], row["record_id"])).fetchone()
                        if not worker._owned("observations", selected):
                            raise ContractError("identity_conflict")
                        previous = worker.db.execute(
                            "SELECT * FROM continuity.observations WHERE namespace=? AND record_id=?",
                            (row["namespace"], row["record_id"])).fetchone()
                        if refresh and previous:
                            worker._copy_observation(dict(previous), "main")
                            selected = worker.db.execute(
                                "SELECT * FROM main.observations WHERE namespace=? AND record_id=?",
                                (row["namespace"], row["record_id"])).fetchone()
                        if previous and previous["state"] == "acked" and selected["state"] != "acked":
                            worker._copy_observation(dict(previous), "main")
                        else:
                            worker._copy_observation(dict(selected), "continuity")
                            # Main is authoritative after its durable mutation.
                            worker.db.execute("""UPDATE continuity.observations SET state=?,attempts=?,due=?,
                                lease_id=?,lease_until=?,ack_at=?,reason=? WHERE namespace=? AND record_id=?""",
                                tuple(selected[key] for key in ("state", "attempts", "due", "lease_id", "lease_until",
                                                                "ack_at", "reason", "namespace", "record_id")))
                        if selected["cursor_source"]:
                            sources.add(selected["cursor_source"])
                    if advance:
                        worker._advance_sources(sources)
            except (OSError, sqlite3.Error, ContractError) as exc:
                if isinstance(exc, ContractError) and str(exc) not in ("storage_busy", "storage_unavailable"):
                    raise
                self.coverage_degraded = True
            finally:
                if worker is not None:
                    worker.close()

    def _advance_sources(self, sources):
        if self.db.execute("SELECT 1 FROM known_ledgers WHERE project_anchor='' LIMIT 1").fetchone():
            return  # fallback has receipts, but not proof of upstream source coverage
        for source in sources:
            missing = [self.db.execute(f"SELECT MIN(cursor_seq) FROM {schema}.observations "
                "WHERE cursor_source=? AND state!='acked'", (source,)).fetchone()[0] for schema in self.schemas()]
            pending = min((value for value in missing if value is not None), default=None)
            for schema in self.schemas():
                if schema == "continuity" and not self.db.execute(
                        "SELECT 1 FROM continuity.observations WHERE cursor_source=? LIMIT 1", (source,)).fetchone():
                    continue
                maximum = self.db.execute(f"SELECT MAX(cursor_seq) FROM {schema}.observations "
                    "WHERE cursor_source=? AND state='acked' AND ack_at IS NOT NULL "
                    "AND (? IS NULL OR cursor_seq<?)", (source, pending, pending)).fetchone()[0]
                if maximum is not None:
                    self.db.execute(f"INSERT INTO {schema}.cursors VALUES(?,?) ON CONFLICT(source) "
                                    "DO UPDATE SET sequence=MAX(sequence,excluded.sequence)", (source, maximum))

    def cursors(self):
        return {row["source"]: row["sequence"] for row in self.db.execute("SELECT * FROM cursors")}

    def record_state(self, record_id):
        opaque(record_id)
        row = self.db.execute("SELECT state FROM observations WHERE record_id=?", (record_id,)).fetchone()
        return row["state"] if row else None

    def status(self):
        counts = {state: 0 for state in QUEUE_STATES}
        counts.update({row["state"]: row["n"] for row in self.db.execute(
            "SELECT state,COUNT(*) AS n FROM observations GROUP BY state")})
        locations, additional, earlier_paths = [], 0, []
        for location in self.db.execute("SELECT * FROM known_ledgers WHERE project_anchor!='' ORDER BY id LIMIT 8").fetchall():
            connection = None
            try:
                connection = sqlite3.connect(Path(location["path"]).as_uri() + "?mode=ro", uri=True, timeout=0.1)
                deadline = time.monotonic() + 0.1
                connection.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
                pending = connection.execute("SELECT COUNT(*) FROM observations WHERE state!='acked'").fetchone()[0]
                connection.execute("ATTACH DATABASE ? AS selected",
                                   (self.path.resolve().as_uri() + "?mode=ro",))
                exclusions = ""
                for index, path in enumerate(earlier_paths):
                    alias = "earlier" + str(index)
                    connection.execute(f"ATTACH DATABASE ? AS {alias}", (path.as_uri() + "?mode=ro",))
                    exclusions += (f" AND NOT EXISTS(SELECT 1 FROM {alias}.observations e "
                                   "WHERE e.namespace=p.namespace AND e.record_id=p.record_id)")
                missing = connection.execute("""SELECT COUNT(*) FROM main.observations p
                    WHERE p.state!='acked' AND NOT EXISTS(SELECT 1 FROM selected.observations m
                        WHERE m.namespace=p.namespace AND m.record_id=p.record_id)""" + exclusions).fetchone()[0]
                additional += missing
                earlier_paths.append(Path(location["path"]))
                locations.append({"location_id": location["id"], "pending": pending,
                                  "recovery_remaining": missing, "as_of": self.clock()})
            except (OSError, sqlite3.Error):
                locations.append({"location_id": location["id"], "pending": None,
                                  "recovery_remaining": None, "reason": "storage_unavailable"})
            finally:
                if connection is not None:
                    connection.close()
        return {"schema": "pc_observation_status.v1", "as_of": self.clock(), "scope": "known_local_ledgers",
                "observations": sum(counts.values()), "queue": counts,
                "backlog": sum(n for state, n in counts.items() if state != "acked") + additional,
                "known_locations": locations,
                "known_locations_remaining": max(0, self.db.execute(
                    "SELECT COUNT(*) FROM known_ledgers").fetchone()[0] - len(locations)),
                "backlog_complete": not self.coverage_degraded and not self.db.execute(
                    "SELECT 1 FROM known_ledgers WHERE project_anchor='' LIMIT 1").fetchone() and
                    all(location["pending"] is not None for location in locations) and
                    self.db.execute("SELECT COUNT(*) FROM known_ledgers").fetchone()[0] <= len(locations),
                "pending_semantics": self.db.execute(
                    "SELECT COUNT(*) FROM semantics WHERE complete=0").fetchone()[0],
                "warnings": [dict(row) for row in self.db.execute(
                    "SELECT code,acknowledged,observed_at FROM warnings ORDER BY code")],
                "storage_bytes": self.path.stat().st_size}

    def warn(self, code):
        if code not in WARNING_CODES:
            raise ContractError("invalid_warning")
        with self.transaction():
            self.db.execute("""INSERT INTO warnings(contract,code,observed_at) VALUES(?,?,?)
                ON CONFLICT(contract,code) DO UPDATE SET observed_at=excluded.observed_at""",
                            (WARNING_CONTRACT, code, self.clock()))
            row = self.db.execute("SELECT acknowledged FROM warnings WHERE contract=? AND code=?",
                                  (WARNING_CONTRACT, code)).fetchone()
        return {"code": code, "notify": not bool(row[0]), "as_of": self.clock()}

    def ack_warning(self, code):
        if code not in WARNING_CODES:
            raise ContractError("invalid_warning")
        with self.transaction():
            self.db.execute("""INSERT INTO warnings VALUES(?,?,1,?)
                ON CONFLICT(contract,code) DO UPDATE SET acknowledged=1,observed_at=excluded.observed_at""",
                            (WARNING_CONTRACT, code, self.clock()))

    def acquire_lease(self, name, *, seconds=2.0):
        if name not in ("lifecycle", "startup") or not 0 < seconds <= 30:
            raise ContractError("invalid_lease")
        owner, now = new_id(), self.clock()
        with self.transaction():
            row = self.db.execute("SELECT * FROM leases WHERE name=?", (name,)).fetchone()
            if row and row["expires"] > now:
                raise ContractError("lifecycle_busy")
            self.db.execute("INSERT OR REPLACE INTO leases VALUES(?,?,?)", (name, owner, now + seconds))
        return owner

    def release_lease(self, name, owner):
        opaque(owner)
        if name not in ("lifecycle", "startup"):
            raise ContractError("invalid_lease")
        with self.transaction():
            self.db.execute("DELETE FROM leases WHERE name=? AND owner=?", (name, owner))

    @contextlib.contextmanager
    def lease(self, name, *, seconds=2.0):
        owner, now = self.acquire_lease(name, seconds=seconds), self.clock()
        try:
            yield owner
            if self.clock() >= now + seconds:
                raise ContractError("lease_expired")
        finally:
            self.release_lease(name, owner)

    def map_otlp(self, namespace, logical_trace, logical_span):
        opaque(namespace)
        opaque(logical_trace)
        opaque(logical_span)
        self._select_namespace(namespace)
        result = {}
        with self.transaction():
            for kind, logical, width in (("trace", logical_trace, 32), ("span", logical_span, 16)):
                row = self.shared_get("mappings", namespace=namespace, kind=kind, logical_id=logical)
                if row:
                    mapped = row["mapped_id"]
                else:
                    for _ in range(5):
                        mapped = new_id().replace("-", "")[:width]
                        if not self.db.execute("SELECT 1 FROM mappings WHERE kind=? AND mapped_id=?",
                                               (kind, mapped)).fetchone():
                            break
                    else:
                        raise ContractError("identity_collision")
                    self.shared_write("mappings", dict(namespace=namespace, kind=kind,
                                                      logical_id=logical, mapped_id=mapped))
                result[kind + "_id"] = mapped
        return result

    def register_native_id(self, source_instance_id, kind, native_id):
        """Private native-ID alias → opaque UUID; never a content fingerprint.

        Accept only documented UUID/hex and host-generated prefixed ID shapes.
        This is not a way to register arbitrary labels/text/paths/account names.
        Unknown custom shapes need an explicit producer-owned opaque receipt.
        """
        opaque(source_instance_id)
        self._select_namespace(source_instance_id)
        if kind not in ("session", "thread", "agent", "request", "attempt", "context", "event", "call"):
            raise ContractError("invalid_identity")
        if not isinstance(native_id, str) or not re.fullmatch(
                r"(?:[a-f0-9]{32}|[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}|"
                r"(?:ses|session|thread|agent|req|request|attempt|ctx|context|evt|event|call|msg)_[A-Za-z0-9]{8,64})",
                native_id):
            raise ContractError("invalid_identity")
        mapped_kind = "native_" + kind
        with self.transaction():
            row = self.shared_get("mappings", namespace=source_instance_id,
                                  kind=mapped_kind, logical_id=native_id)
            if row:
                return row["mapped_id"]
            identity = new_id()
            self.shared_write("mappings", dict(namespace=source_instance_id, kind=mapped_kind,
                                              logical_id=native_id, mapped_id=identity))
        return identity

    def register_work(self, project_namespace, work_id, project_root):
        """Resolve only an explicitly named canonical PRD, never scan directories."""
        import uuid
        self.coordinate(project_root)
        opaque(project_namespace)
        if not isinstance(work_id, str):
            raise ContractError("unregistered_identity")
        if re.fullmatch(r"PRD-[a-f0-9]{32}", work_id):
            return opaque(str(uuid.UUID(work_id[4:])))
        if not re.fullmatch(r"PRD-[A-Za-z0-9][A-Za-z0-9._-]{0,159}", work_id) or not (
                Path(project_root) / "docs/product/v4/PRDs" / (work_id + ".md")).is_file():
            raise ContractError("unregistered_identity")
        with self.transaction():
            row = self.shared_get("mappings", namespace=project_namespace, kind="work", logical_id=work_id)
            if row:
                return row["mapped_id"]
            identity = new_id()
            self.shared_write("mappings", dict(namespace=project_namespace, kind="work",
                                              logical_id=work_id, mapped_id=identity))
        return identity

    def save_invocation(self, value, *, project_root):
        with self.transaction():
            self.shared_write("invocations", dict(id=value["invocation_id"], body=canonical(value),
                                                  project_anchor=str(Path(project_root).resolve())))

    def invocation_project(self, identity):
        opaque(identity)
        row = self.shared_get("invocations", id=identity)
        if row is None:
            raise ContractError("invocation_unknown")
        return self._invocation_anchor(identity)

    def invocation(self, identity):
        opaque(identity)
        row = self.shared_get("invocations", id=identity)
        if not row:
            raise ContractError("invocation_unknown")
        return json.loads(row["body"])

    def bind(self, value, *, event_id=None):
        validate_binding(value)
        if not self.db.in_transaction:
            self.select_invocation(value["invocation_id"])
        if event_id is not None:
            opaque(event_id)
        invocation = self.invocation(value["invocation_id"])
        if self.namespace(value) != self.namespace(invocation):
            raise ContractError("binding_scope_conflict")
        if value["runtime_provenance"] != invocation["runtime_provenance"]:
            raise ContractError("binding_runtime_conflict")
        body = canonical(value)
        with contextlib.nullcontext() if self.db.in_transaction else self.transaction():
            row = self.shared_get("bindings", id=value["binding_id"])
            if row:
                if row["body"] != body:
                    raise ContractError("binding_conflict")
                receipt = json.loads(row["receipt"])
                if event_id is not None and receipt.get("event_id") != event_id:
                    raise ContractError("binding_conflict")
                return receipt
            receipt = {"schema": "pc_binding_receipt.v1", "receipt_id": new_id(), "nonce": new_id(),
                       "invocation_id": value["invocation_id"], "binding_id": value["binding_id"],
                       "outcome": "committed", "operation": "bind"}
            if event_id is not None:
                receipt["event_id"] = event_id
            for key in ("project_id", "work_id", "step_execution_id", "native_source_instance_id", "native_session_id",
                        "native_thread_id", "native_call_id", "registration_revision"):
                if key in value:
                    receipt[key] = value[key]
            validate_receipt(receipt)
            self.shared_write("bindings", dict(id=value["binding_id"], body=body, receipt=canonical(receipt),
                                               ended_at=value.get("effective_end"), acknowledged=0))
            # Aliases registered before dispatch acquire an owner only now.
            for alias in self.db.execute("SELECT * FROM mappings WHERE namespace=? LIMIT 100",
                                         (value["native_source_instance_id"],)).fetchall():
                self.shared_write("mappings", dict(alias))
        return receipt

    def acknowledge_binding(self, receipt, issuer):
        """Native adapter passes verified host issuer tuple, never model arguments.

        This ledger check is necessary, not sufficient, for native trust/locality.
        S4 must establish the approved local channel before calling this method.
        """
        validate_receipt(receipt)
        self.select_invocation(receipt["invocation_id"])
        if receipt.get("operation") != "bind" or "binding_id" not in receipt:
            raise ContractError("receipt_conflict")
        keys = ("native_source_instance_id", "native_session_id", "native_thread_id",
                "native_call_id", "registration_revision")
        if not isinstance(issuer, dict) or set(issuer) != set(keys):
            raise ContractError("issuer_unknown")
        for key in keys:
            opaque(issuer[key])
            if receipt.get(key) != issuer[key]:
                raise ContractError("issuer_conflict")
        with self.transaction():
            row = self.shared_get("bindings", id=receipt["binding_id"])
            if not row or row["receipt"] != canonical(receipt) or row["ended_at"]:
                raise ContractError("receipt_conflict")
            self.shared_write("bindings", {**dict(row), "acknowledged": 1})
        return receipt

    def unbind(self, binding_id, effective_end):
        from observation_contract import timestamp, time_ns
        opaque(binding_id)
        timestamp(effective_end)
        known = self.db.execute("SELECT body FROM bindings WHERE id=?", (binding_id,)).fetchone()
        if known:
            self.select_invocation(json.loads(known["body"])["invocation_id"])
        with self.transaction():
            row = self.shared_get("bindings", id=binding_id)
            if not row:
                raise ContractError("binding_unknown")
            value = json.loads(row["body"])
            if time_ns(effective_end) < time_ns(value["effective_start"]) or \
                    (row["ended_at"] and time_ns(row["ended_at"]) != time_ns(effective_end)):
                raise ContractError("binding_conflict")
            self.shared_write("bindings", {**dict(row), "ended_at": effective_end})

    def snapshot(self, binding_id, request_id, attempt, *, require_ack=False,
                 dispatched_at=None, native_cursor=None):
        """Immutable dispatch snapshot. Ended scopes cannot create NEW snapshots."""
        from observation_contract import time_ns
        opaque(binding_id)
        opaque(request_id)
        known = self.db.execute("SELECT body FROM bindings WHERE id=?", (binding_id,)).fetchone()
        if known:
            self.select_invocation(json.loads(known["body"])["invocation_id"])
        if type(attempt) is not int or attempt < 1:
            raise ContractError("invalid_attempt")
        if dispatched_at is not None:
            time_ns(dispatched_at)
        if native_cursor is not None and (type(native_cursor) is not int or not 0 <= native_cursor < 2**63):
            raise ContractError("invalid_cursor")
        with self.transaction():
            row = self.shared_get("bindings", id=binding_id)
            if not row:
                raise ContractError("binding_unknown")
            value = json.loads(row["body"])
            source = value["native_source_instance_id"]
            old = self.shared_get("snapshots", source=source, request_id=request_id, attempt=attempt)
            if old:
                old_value = json.loads(old["body"])
                if old_value["binding_id"] != binding_id:
                    raise ContractError("snapshot_conflict")
                if (dispatched_at is not None and old_value.get("dispatched_at") != dispatched_at) or \
                        (native_cursor is not None and old_value.get("native_cursor") != native_cursor):
                    raise ContractError("snapshot_conflict")
                return old_value
            if row["ended_at"] or (require_ack and not row["acknowledged"]):
                raise ContractError("binding_inactive")
            if dispatched_at is not None and time_ns(dispatched_at) < time_ns(value["effective_start"]):
                raise ContractError("binding_inactive")
            if any(key in value for key in ("native_start_cursor", "native_end_cursor")) and native_cursor is None:
                raise ContractError("dispatch_snapshot_required")
            if native_cursor is not None and (
                    native_cursor < value.get("native_start_cursor", 0) or
                    native_cursor > value.get("native_end_cursor", 2**63 - 1)):
                raise ContractError("binding_inactive")
            candidates = self.db.execute("SELECT body FROM main.bindings WHERE ended_at IS NULL" +
                (" UNION SELECT body FROM continuity.bindings WHERE ended_at IS NULL"
                 if self.peer_path is not None else "")).fetchall()
            for candidate in candidates:
                other = json.loads(candidate[0])
                same_native = all(other.get(k) == value.get(k) for k in (
                    "native_source_instance_id", "native_session_id", "native_thread_id"))
                if same_native and other["binding_id"] != binding_id:
                    raise ContractError("ambiguous_binding")
            snapshot = {**value, "native_request_id": request_id, "attempt": attempt}
            if dispatched_at is not None:
                snapshot["dispatched_at"] = dispatched_at
            if native_cursor is not None:
                snapshot["native_cursor"] = native_cursor
            self.shared_write("snapshots", dict(source=source, request_id=request_id,
                                                attempt=attempt, body=canonical(snapshot)))
        return snapshot

    def observation_scope(self, value):
        """Check registered native scope; precise attribution needs dispatch snapshot."""
        from observation_contract import time_ns
        binding_id = value.get("binding_id")
        if binding_id is None:
            raise ContractError("scope_unregistered")
        row = self.shared_get("bindings", id=binding_id)
        if not row:
            raise ContractError("scope_unregistered")
        binding = json.loads(row["body"])
        if binding["invocation_id"] != value["invocation_id"] or \
                binding["native_source_instance_id"] != value["source_instance_id"] or \
                self.namespace(binding) != self.namespace(value):
            raise ContractError("binding_scope_conflict")
        for key in ("native_session_id", "native_thread_id", "native_agent_id"):
            if binding.get(key) != value.get(key):
                raise ContractError("binding_scope_conflict")
        snapshot = None
        if "native_request_id" in value and "native_attempt_number" in value:
            stored = self.shared_get("snapshots", source=value["source_instance_id"],
                                     request_id=value["native_request_id"], attempt=value["native_attempt_number"])
            snapshot = json.loads(stored["body"]) if stored else None
            if snapshot and snapshot["binding_id"] != binding_id:
                raise ContractError("snapshot_conflict")
        if not snapshot and row["ended_at"]:
            raise ContractError("binding_inactive")
        if snapshot is None and "source_at" in value and \
                time_ns(value["source_at"]) < time_ns(binding["effective_start"]):
            raise ContractError("binding_inactive")
        if value["attribution_scope"] == "step" or "actor_id" in value:
            if snapshot is None:
                raise ContractError("dispatch_snapshot_required")
            for key in ("actor_id", "role_identity_contract", "step_execution_id", "workflow_id", "work_id"):
                if key in value and value[key] != snapshot.get(key):
                    raise ContractError("snapshot_conflict")
        elif value["attribution_scope"] == "work" and value.get("work_id") != binding.get("work_id"):
            raise ContractError("binding_scope_conflict")
        evidence = snapshot or binding
        for key in ("work_id", "workflow_id", "step_execution_id", "logical_context_id", "runtime_provenance"):
            if key in value and value[key] != evidence.get(key):
                raise ContractError("binding_scope_conflict")
        if snapshot is None and "work_id" in value:
            candidates = self.db.execute("SELECT body FROM main.bindings WHERE ended_at IS NULL" +
                (" UNION SELECT body FROM continuity.bindings WHERE ended_at IS NULL"
                 if self.peer_path is not None else ""))
            for candidate in candidates:
                other = json.loads(candidate[0])
                if all(other.get(key) == binding.get(key) for key in (
                        "native_source_instance_id", "native_session_id", "native_thread_id")) and \
                        other.get("work_id") != binding.get("work_id"):
                    raise ContractError("ambiguous_binding")
        return snapshot or binding


class _SemanticReadSet:
    """Keyed readonly snapshots. Staging never calls copying/allocating getters."""

    def __init__(self, state, project, deadline, *, locked=False):
        self.state, self.project, self.deadline, self.locked = state, project, deadline, locked
        self.views, self.owned_connections, self.cache, self.origins = [], [], {}, {}
        self.staged = set()
        self.reads, self.headers, self.covered = {}, [], True

    def _open(self, path, *, required=False, upstream=False):
        path = Path(path).resolve()
        if any(item[0] == path for item in self.views):
            return
        if time.monotonic() >= self.deadline:
            raise ContractError("storage_busy")
        connection = None
        try:
            if self.locked and path == self.state.path.resolve():
                connection = self.state.db
            else:
                connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True,
                    timeout=max(0, self.deadline - time.monotonic()), isolation_level=None)
                self.owned_connections.append(connection)
                connection.row_factory = sqlite3.Row
                connection.set_progress_handler(lambda: int(time.monotonic() >= self.deadline), 1000)
                connection.execute("BEGIN")
            if connection.execute("PRAGMA user_version").fetchone()[0] != 1:
                raise ContractError("state_revision_unsupported")
            identity = connection.execute("SELECT id FROM ledger_identity WHERE slot=1").fetchone()[0]
            self.views.append((path, connection))
            self.headers.append((str(path), identity))
        except (OSError, sqlite3.Error):
            if required:
                raise ContractError("storage_unavailable") from None
            self.headers.append((str(path), None))
            if upstream:
                self.covered = False

    def __enter__(self):
        try:
            self._open(self.state.path, required=True)
            checkpoint = self.project / ".productcoach/observability/outbox.sqlite3"
            self._open(checkpoint)
            upstreams = set()
            for path, connection in list(self.views):
                rows = connection.execute(
                    "SELECT path FROM known_ledgers WHERE project_anchor='' LIMIT 9").fetchall()
                upstreams.update(Path(row[0]).resolve() for row in rows)
            local = {path for path, _ in self.views}
            upstreams -= local
            if len(upstreams) > 8:
                raise ContractError("storage_busy")
            for path in sorted(upstreams):
                self._open(path, upstream=True)
            available = {path for path, _ in self.views}
            # Do not recursively discover chains. Unknown authority stays unknown.
            for path, connection in self.views:
                links = connection.execute(
                    "SELECT path FROM known_ledgers WHERE project_anchor='' LIMIT 9").fetchall()
                if len(links) > 8 or any(Path(row[0]).resolve() not in available for row in links):
                    self.covered = False
            return self
        except Exception:
            self.__exit__(None, None, None)
            raise

    def __exit__(self, *_):
        for connection in self.owned_connections:
            connection.close()

    def lookup(self, table, *, _stage=True, **criteria):
        columns = SHARED_COLUMNS.get(table, ("namespace", "record_id", "measurement_id"))
        if table not in SHARED_COLUMNS and table != "observations" or not criteria or not set(criteria) <= set(columns):
            raise ContractError("internal_error")
        key = table + "/" + canonical(criteria)
        if _stage:
            self.staged.add(key)
        if key in self.cache:
            return self.cache[key]
        where = " AND ".join(name + " IS ?" for name in criteria)
        candidates, selected, source = [], None, None
        for path, connection in self.views:
            row = connection.execute(f"SELECT * FROM {table} WHERE {where}", tuple(criteria.values())).fetchone()
            value = dict(row) if row is not None else None
            candidates.append((str(path), value))
            if value is None:
                continue
            if selected is not None and value != selected:
                if table == "semantics":
                    complete_connection = connection if value["complete"] else source
                    chosen = self.state._reconcile_intent([selected, value],
                                                          connection=complete_connection, source="main")
                    if chosen == value:
                        source = connection
                    selected = chosen
                elif table == "bindings" and all(value[k] == selected[k] for k in ("id", "body", "receipt")):
                    ends = {item["ended_at"] for item in (selected, value) if item["ended_at"] is not None}
                    if len(ends) > 1:
                        raise ContractError("binding_conflict")
                    selected = {**selected, "ended_at": next(iter(ends), None),
                                "acknowledged": max(selected["acknowledged"], value["acknowledged"])}
                elif table == "observations" and all(value[k] == selected[k] for k in (
                        "namespace", "record_id", "measurement_id", "revision", "body", "compare_body",
                        "source_key", "cursor_source", "cursor_seq")):
                    pass  # actual durable delivery states are merged only at admitted commit
                else:
                    raise ContractError("identity_conflict")
            else:
                selected, source = value, connection
        self.reads[key] = candidates
        self.cache[key] = selected
        if selected is not None:
            self.origins[id(selected)] = source
        return selected

    def invocation(self, identity):
        row = self.lookup("invocations", id=identity)
        if row is None:
            raise ContractError("invocation_unknown")
        anchor = Path(row["project_anchor"]).resolve()
        if anchor != self.project:
            checkpoint = self.project / ".productcoach/observability/outbox.sqlite3"
            retained = any(path == checkpoint and connection.execute(
                "SELECT 1 FROM invocations WHERE id=?", (identity,)).fetchone() for path, connection in self.views)
            try:
                anchor.stat()
            except FileNotFoundError:
                if retained:
                    return json.loads(row["body"])
            except OSError:
                pass
            raise ContractError("binding_scope_conflict")
        return json.loads(row["body"])

    def original(self, namespace, event_id):
        old = self.lookup("semantics", namespace=namespace, event_id=event_id)
        marker = self.lookup("mappings", namespace=namespace, kind="semantic_reservation", logical_id=event_id)
        proved = False
        if old is not None:
            identity = self.state._semantic_record_id(old, self.origins[id(old)])
            if marker is not None and marker["mapped_id"] != identity:
                raise ContractError("semantic_conflict")
            proved = marker is not None
            self.invocation(json.loads(old["receipt"])["invocation_id"])
            if old["complete"]:
                owner = self.invocation(json.loads(old["receipt"])["invocation_id"])
                work = json.loads(old["body"])["event"]["work_id"]
                import uuid
                queue_namespace = self.state.namespace(owner) + "/semantic/" + (
                    str(uuid.UUID(work[4:])) if work != "kickoff" else "kickoff")
                self.lookup("observations", namespace=queue_namespace, record_id=identity)
                binding = json.loads(old["body"])["binding"]
                if binding:
                    self.lookup("bindings", id=binding["binding_id"])
        if not self.covered and not proved or old is None and marker is not None:
            raise ContractError("storage_unavailable")
        return old

    def signature(self):
        return canonical({"reads": self.reads, "headers": self.headers, "covered": self.covered})

    def apply(self):
        """Only after complete resolution and locked read-set revalidation."""
        for table in ("invocations", "mappings", "bindings", "semantics"):
            for key, row in self.cache.items():
                if key in self.staged and key.startswith(table + "/") and row is not None:
                    self.state.shared_write(table, row)
        for key, candidates in self.reads.items():
            if key in self.staged and key.startswith("observations/"):
                for _, row in candidates:
                    if row is not None:
                        self.state._copy_observation(row, "main")
                        if self.state.peer_path is not None:
                            self.state._copy_observation(row, "continuity")


def open_state(observability_root: Path, project_root: Path):
    """Explicit roots only. Never resolves HOME or silently reports durable capture."""
    for path, scope in ((Path(observability_root) / "state.sqlite3", "global"),
                        (Path(project_root) / ".productcoach/observability/outbox.sqlite3", "project_fallback")):
        try:
            state = State(path)
            try:
                state.coordinate(project_root)
                state.recover_known()
            except Exception:
                state.close()
                raise
            return state, scope
        except ContractError as exc:
            if str(exc) not in ("storage_unavailable", "storage_busy"):
                raise
    raise ContractError("storage_unavailable")
