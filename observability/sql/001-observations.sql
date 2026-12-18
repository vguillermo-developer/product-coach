-- Explicit setup migration, never run by an ingestion request or normal start.
-- The explicit migration runner owns one transaction across both SQL files.
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE SCHEMA pc_store;
CREATE SCHEMA pc_read;
CREATE TABLE pc_store.schema_revision (revision integer PRIMARY KEY CHECK (revision=1));
INSERT INTO pc_store.schema_revision VALUES (1);
CREATE TABLE pc_store.instance (
    instance_id uuid PRIMARY KEY, definition_id uuid NOT NULL,
    revision integer NOT NULL REFERENCES pc_store.schema_revision
);
CREATE TABLE pc_store.observations (
    dedup_namespace text NOT NULL,
    record_id uuid NOT NULL,
    project_id uuid,
    invocation_id uuid NOT NULL,
    kind text NOT NULL,
    source_at timestamptz,
    observed_at timestamptz NOT NULL,
    ingested_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    time_basis text NOT NULL CHECK (time_basis IN ('source','observed')),
    measurement_id uuid NOT NULL,
    source_revision bigint CHECK (source_revision>=0),
    work_id uuid,
    step_execution_id uuid,
    canonical jsonb NOT NULL,
    PRIMARY KEY (dedup_namespace,record_id)
);
CREATE INDEX observations_project_work ON pc_store.observations(project_id,work_id);
CREATE INDEX observations_source ON pc_store.observations(COALESCE(source_at,observed_at));
CREATE INDEX observations_measurement ON pc_store.observations(dedup_namespace,measurement_id,source_revision);
-- These roles are provisioned with generated secrets by the explicit setup job.
GRANT USAGE ON SCHEMA pc_store TO pc_writer;
GRANT SELECT, INSERT ON pc_store.observations TO pc_writer;
GRANT UPDATE(record_id) ON pc_store.observations TO pc_writer;
GRANT SELECT ON pc_store.instance, pc_store.schema_revision TO pc_writer;
GRANT USAGE ON SCHEMA pc_read TO pc_reader;
ALTER ROLE pc_reader SET default_transaction_read_only=on;
ALTER ROLE pc_reader SET statement_timeout='2s';
ALTER ROLE pc_reader SET lock_timeout='250ms';
ALTER ROLE pc_reader SET idle_in_transaction_session_timeout='3s';
ALTER ROLE pc_reader SET transaction_timeout='3s';
