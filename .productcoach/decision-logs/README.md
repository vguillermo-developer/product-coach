# Decision logs

Use one file per significant decision.

Recommended layout:
- `.productcoach/decision-logs/<prd-id>/YYYY-MM-DD-<short-topic>.md`

Recommended filename:
- `YYYY-MM-DD-<short-topic>.md`

Minimum fields:
- `context`
- `options`
- `decision`
- `rationale`
- `impact`
- `follow_up`
- If decision reverts a previous one, include:
- `decision_action=supersedes`
- `supersedes_decision_id`
- `new_evidence_refs`
- `impact_assessment`

Lifecycle:
- Decision logs are operational artifacts.
- When a PRD moves to `DONE`, remove that PRD folder under `decision-logs/`.
