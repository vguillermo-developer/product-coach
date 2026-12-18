-- Base query contracts. Later analysis stories extend, not replace these views.
-- The explicit migration runner owns one transaction across both SQL files.
CREATE VIEW pc_read.base_observations AS
SELECT dedup_namespace, record_id, project_id, invocation_id, kind,
       source_at, observed_at, ingested_at, time_basis,
       COALESCE(source_at,observed_at) AS occurrence_at,
       measurement_id,source_revision,work_id,step_execution_id,
       canonical->>'workflow_id' AS workflow_id, canonical->>'step_id' AS step_id,
       canonical->>'actor_id' AS actor_id,
       canonical->>'role_identity_contract' AS role_identity_contract,
       canonical->>'source_kind' AS source_kind,
       canonical->>'source_version' AS source_version,
       canonical->>'recorder_id' AS recorder_id,
       canonical->>'recorder_version' AS recorder_version,
       canonical->>'availability' AS availability,
       canonical->>'coverage' AS coverage,
       canonical->>'reportedness' AS reportedness,
       canonical->>'attribution_scope' AS attribution_scope,
       canonical->>'reason' AS reason,
       canonical->>'harness' AS harness,
       canonical->>'model_id' AS model_id,
       canonical->>'model_profile' AS model_profile,
       canonical->'runtime_provenance'->>'version' AS runtime_version,
       canonical->'runtime_provenance'->>'source_commit' AS runtime_commit,
       canonical->'payload' AS payload
FROM pc_store.observations;

CREATE VIEW pc_read.current_measurements AS
WITH revisions AS (
    SELECT o.*,
           count(*) OVER (PARTITION BY dedup_namespace,measurement_id) AS revision_count,
           count(source_revision) OVER (PARTITION BY dedup_namespace,measurement_id) AS ordered_count,
           max(source_revision) OVER (PARTITION BY dedup_namespace,measurement_id) AS latest_revision
    FROM pc_read.base_observations o
)
SELECT *, CASE WHEN revision_count>1 AND ordered_count<>revision_count
               THEN 'ordering_unknown' ELSE 'known' END AS ordering_status
FROM revisions
WHERE revision_count=1 OR ordered_count<>revision_count OR source_revision=latest_revision;

CREATE VIEW pc_read.semantic_events AS
SELECT *,payload->>'event_type' AS event_type,payload->'event' AS event
FROM pc_read.current_measurements WHERE kind='semantic_projection';
CREATE VIEW pc_read.steps AS SELECT * FROM pc_read.semantic_events WHERE event_type IN ('step_start','step_end');
CREATE VIEW pc_read.handoffs AS SELECT * FROM pc_read.semantic_events WHERE event_type='handoff';
CREATE VIEW pc_read.usage_leaf AS
SELECT * FROM pc_read.current_measurements
WHERE kind='usage' AND payload->>'accounting_scope' IN ('leaf','coarse');
CREATE VIEW pc_read.usage_reconciliation AS
SELECT * FROM pc_read.current_measurements
WHERE kind='usage' AND payload->>'accounting_scope' IN ('parent_reconciliation','aggregate','excluded');
CREATE VIEW pc_read.context_snapshots AS SELECT * FROM pc_read.current_measurements WHERE kind='context';
CREATE VIEW pc_read.context_lifecycle AS SELECT * FROM pc_read.current_measurements WHERE kind='lifecycle';
CREATE VIEW pc_read.calls AS SELECT * FROM pc_read.current_measurements WHERE kind='call';
CREATE VIEW pc_read.observed_edges AS
SELECT * FROM pc_read.current_measurements WHERE kind='correlation';
CREATE VIEW pc_read.work_closures AS SELECT * FROM pc_read.semantic_events WHERE event_type='closure';
CREATE VIEW pc_read.corrections AS SELECT * FROM pc_read.semantic_events WHERE event_type='correction';
CREATE VIEW pc_read.latest_capture_status AS
SELECT DISTINCT ON (dedup_namespace) * FROM pc_read.base_observations
WHERE kind='capture_status' ORDER BY dedup_namespace,occurrence_at DESC,observed_at DESC,record_id;
CREATE VIEW pc_read.history_extent AS
SELECT min(occurrence_at) AS first_occurrence,max(occurrence_at) AS last_occurrence,
       max(ingested_at) AS last_ingested,count(*) AS stored_records
FROM pc_read.base_observations;

CREATE FUNCTION pc_read.matches(value text,filters jsonb,dimension text)
RETURNS boolean LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$
    SELECT COALESCE(filters->dimension ? '__all',false) OR
           COALESCE(filters->dimension ? COALESCE(value,'unknown'),false)
$$;
CREATE FUNCTION pc_read.filtered(range_from timestamptz,range_to timestamptz,filters jsonb)
RETURNS SETOF pc_read.current_measurements LANGUAGE sql STABLE AS $$
SELECT * FROM pc_read.current_measurements o
WHERE occurrence_at BETWEEN range_from AND range_to
 AND pc_read.matches(project_id::text,filters,'project')
 AND pc_read.matches(work_id::text,filters,'work')
 AND pc_read.matches(workflow_id,filters,'workflow')
 AND pc_read.matches(step_id,filters,'step')
 AND pc_read.matches(COALESCE(role_identity_contract,'unknown')||':'||COALESCE(actor_id,'unknown'),filters,'actor')
 AND pc_read.matches(harness,filters,'harness')
 AND pc_read.matches(model_id,filters,'model')
 AND pc_read.matches(model_profile,filters,'profile')
 AND pc_read.matches(runtime_version,filters,'runtime')
 AND pc_read.matches(runtime_commit,filters,'commit')
$$;
GRANT SELECT ON ALL TABLES IN SCHEMA pc_read TO pc_reader;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA pc_read FROM PUBLIC;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA pc_read TO pc_reader;
