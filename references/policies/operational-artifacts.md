# Operational Artifacts Policy

## Storage
Store operational artifacts under:
- `.productcoach/decision-logs/<work-id>/`
- `.productcoach/exchanges/<work-id>/`
- `.productcoach/tmp/<work-id>/`
- `.productcoach/tmp/<work-id>/handoff-context/`
- `.productcoach/tmp/<work-id>/committee-context/`
- `.productcoach/change-contracts/<change-contract-id>.md` for `lite`
- `.productcoach/metrics/<work-id>/token-usage-log.csv`

## Temporary Context
- Temporary context files are transport aids, not durable decision records.
- Use them only while an active handoff, gate iteration, replan, transition, or unresolved consolidation depends on them.
- Promote durable conclusions into decision logs, exchanges, PRD/PID packs, planners, QA reports, or equivalent artifacts.
- Delete temporary context files once their contents are consolidated and no active artifact still references them.

## Required Temporary Context Metadata
Each temporary context file should include:
- `context_id`
- `phase_state`
- `created_by_agent_context_id`
- `consumer_actor_ids`
- `purpose`
- `canonical_refs`
- `open_issues`
- `expires_when`
- `cleanup_owner`

## Telemetry
- Use `.productcoach/tools/token_meter.py` for token telemetry (`record`, `summary`, `finalize`).
- Before `QA -> DONE`, verify a local summary row exists in `.productcoach/metrics/work-index.csv`.
- Verify a global summary row exists in the global index or fallback index (`.productcoach/metrics/_global-fallback/global-work-summary.csv`).

## Cleanup
- On `PRD:DONE`, purge that PRD's operational artifacts from decision/exchange/tmp folders.
- Do not purge durable product docs or final decision artifacts required for traceability.
