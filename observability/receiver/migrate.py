"""Explicit setup only: separate roles, credentials, migrations and instance."""
import argparse
import os
from pathlib import Path

import psycopg
from psycopg import sql
from observation_contract import opaque


def migrate(sql_root, instance_id, definition_id):
    opaque(instance_id)
    opaque(definition_id)
    with psycopg.connect(host="postgres", dbname="postgres", user="postgres",
                         password=Path("/run/secrets/admin_password").read_text().strip(),
                         connect_timeout=1, autocommit=True) as db:
        for role, filename in (("pc_writer", "writer_password"), ("pc_reader", "reader_password"),
                               ("pc_grafana", "grafana_db_password")):
            if not db.execute("SELECT 1 FROM pg_roles WHERE rolname=%s", (role,)).fetchone():
                db.execute(sql.SQL("CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION").format(
                    sql.Identifier(role)))
            password = Path("/run/secrets/" + filename).read_text().strip()
            db.execute(sql.SQL("ALTER ROLE {} PASSWORD {}").format(sql.Identifier(role), sql.Literal(password)))
        for database, owner in (("pc_observations", "postgres"), ("pc_grafana", "pc_grafana")):
            if not db.execute("SELECT 1 FROM pg_database WHERE datname=%s", (database,)).fetchone():
                db.execute(sql.SQL("CREATE DATABASE {} OWNER {}").format(
                    sql.Identifier(database), sql.Identifier(owner)))
            db.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(sql.Identifier(database)))
        db.execute("GRANT CONNECT ON DATABASE pc_observations TO pc_writer,pc_reader")
    with psycopg.connect(host="postgres", dbname="pc_observations", user="postgres",
                         password=Path("/run/secrets/admin_password").read_text().strip(),
                         connect_timeout=1) as db:
        # Schema, views, roles' grants and instance identity become visible
        # together. A failed second file must not strand a "migrated" store.
        db.execute("SELECT pg_advisory_xact_lock(1487136621)")
        if db.execute("SELECT to_regclass('pc_store.schema_revision')").fetchone()[0] is None:
            db.execute((sql_root / "001-observations.sql").read_text())
            db.execute((sql_root / "002-analysis.sql").read_text())
            db.execute("INSERT INTO pc_store.instance VALUES (%s,%s,1)", (instance_id, definition_id))
        else:
            row = db.execute("SELECT instance_id::text,definition_id::text,revision FROM pc_store.instance").fetchone()
            if row != (instance_id, definition_id, 1):
                raise ValueError("explicit_migration_required")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sql-root", type=Path, required=True)
    args = parser.parse_args()
    migrate(args.sql_root, os.environ["PC_INSTANCE_ID"], os.environ["PC_DEFINITION_ID"])
