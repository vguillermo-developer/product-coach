"""Post-fork bounded connections; final-store transaction owns the full ack."""
from pathlib import Path

import psycopg

from observation_contract import ContractError, canonical
from observation_state import State


class StoreUnavailable(Exception):
    pass


def connection():
    """No connection exists at import/fork; no arbitrary payload DSN."""
    password = Path("/run/secrets/writer_password").read_text().strip()
    return psycopg.connect(
        host="postgres", dbname="pc_observations", user="pc_writer", password=password,
        connect_timeout=1, application_name="pc-receiver",
        options="-c statement_timeout=2000 -c lock_timeout=250 "
                "-c idle_in_transaction_session_timeout=3000 -c transaction_timeout=3000",
    )


def ready(instance_id, definition_id):
    try:
        with connection() as db:
            row = db.execute(
                "SELECT instance_id::text, definition_id::text, revision FROM pc_store.instance"
            ).fetchone()
            return row == (instance_id, definition_id, 1)
    except (OSError, psycopg.Error):
        return False


def commit(records):
    """All-or-nothing equality against the committed canonical metadata.

    The primary unique index is the dedup store, updated in the SAME WAL
    transaction as observations. ON CONFLICT acquires the concurrent row lock;
    equality is checked on its returned committed row, not inferred from a
    skipped insert. No 200 is possible before exiting the connection context.
    """
    try:
        with connection() as db:
            # Stable order prevents opposite-order batches deadlocking their
            # measurement locks (timeouts remain a safe retry, never an ack).
            namespaces = {(State.dedup_namespace(v), v["measurement_id"]) for v in records}
            for namespace, measurement in sorted(namespaces):
                db.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s,0))",
                           (namespace + "/" + measurement,))
            for value in records:
                namespace = State.dedup_namespace(value)
                body = canonical(value)
                row = db.execute(
                    """INSERT INTO pc_store.observations
                       (dedup_namespace,record_id,project_id,invocation_id,kind,
                        source_at,observed_at,time_basis,measurement_id,source_revision,
                        work_id,step_execution_id,canonical)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb)
                       ON CONFLICT (dedup_namespace,record_id)
                       DO UPDATE SET record_id=EXCLUDED.record_id
                       RETURNING canonical""",
                    (namespace, value["record_id"], value.get("project_id"),
                     value["invocation_id"], value["kind"], value.get("source_at"),
                     value["observed_at"], value["time_basis"], value["measurement_id"],
                     value.get("source_revision"), value.get("work_id"),
                     value.get("step_execution_id"), body),
                ).fetchone()
                if row[0] != value:
                    raise ContractError("record_conflict")
                if "source_revision" in value:
                    peers = db.execute(
                        """SELECT canonical FROM pc_store.observations
                           WHERE dedup_namespace=%s AND measurement_id=%s
                             AND source_revision=%s AND record_id<>%s""",
                        (namespace, value["measurement_id"], value["source_revision"], value["record_id"]),
                    ).fetchall()
                    if any(peer[0] != value for peer in peers):
                        raise ContractError("record_conflict")
        # Context-manager COMMIT has succeeded, including synchronous WAL flush.
    except (OSError, psycopg.Error):
        raise StoreUnavailable() from None
