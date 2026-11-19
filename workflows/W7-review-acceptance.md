---
id: W7
name: Review & Acceptance
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
owner: A1
participants: [A1, A2, A6]
entry_criteria:
- Validation report handed from W6 with both validations passed
exit_criteria:
- Explicit stakeholder acceptance recorded
- PID synced by A2 when the PRD changed PID requirements, and presented by A1
- PRD QA -> DONE with closure notes
- Temporary artifacts of the work item purged
steps:
- step_id: W7.1
  actor: [A1]
  skill: []
  required_mode: ask
  write_scope: none
  inputs:
  - validation report
  - PRD
  outputs:
  - closure verification
  - stakeholder_decision accept or classified feedback
- step_id: W7.2
  actor: [A2]
  skill: [maintain-pid]
  required_mode: agent
  write_scope: docs
  inputs:
  - PRD
  - PID
  - stakeholder acceptance
  outputs:
  - PID synced or not-applicable record
- step_id: W7.3
  actor: [A2]
  skill: [document-change]
  required_mode: agent
  write_scope: docs
  inputs:
  - PRD
  - validation report
  - stakeholder acceptance
  outputs:
  - "PRD QA -> DONE with closure notes"
- step_id: W7.4
  actor: [A1]
  skill: []
  required_mode: agent
  write_scope: tmp
  inputs:
  - PID sync result
  - work item tmp paths
  outputs:
  - PID sync presented
  - temporary artifacts purged
  - cleanup summary
gate: Explicit stakeholder acceptance, consistent with the validation evidence
on_accept: PRD DONE, PID synced, temporary artifacts purged (terminal)
on_reject: A1 classifies the feedback; definition gap to W2, implementation defect to W5, new scope to a new PRD via W1
limits: [MAX_ACK_REJECTIONS, MAX_SCOPE_EXPANSIONS, MAX_DECISION_REVERSALS]
accept_targets: [terminal]
reject_targets: [W2, W5, W1]
telemetry_events: [step_start, step_end, handoff, escape, mode_switch, permission_blocked, limit_reached, attribution_reclassified, stakeholder_decision]
migrated_from:
- references/orchestration-playbook.md#route-matrix
- references/agent-orchestration-model.md#spawn-policy-by-phase (QA and closure)
- references/prompt-presets.md#prd-close-done
- references/prompt-presets.md#pid-maintain
- references/policies/delivery-governance.md#closure
- SKILL.md#execution-mode (step 8)
---

# W7 Review & Acceptance

## Purpose
`A1` presents the validated result to the stakeholder and collects acceptance or
feedback. On acceptance, `A2` syncs the PID, the PRD moves to `DONE`, and the
temporary artifacts of the work item are purged.

## Steps

| Step | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|
| `W7.1` | `A1` | - | `ask` | - | Validation report presented; closure verification (`PASS`/`FAIL`); stakeholder acceptance or classified feedback |
| `W7.2` | `A2` | `skills/maintain-pid` | `agent` | `docs` | PID synced when the PRD changed PID requirements (otherwise recorded as not applicable) |
| `W7.3` | `A2` | `skills/document-change` | `agent` | `docs` | PRD `QA -> DONE` with QA/closure notes and out-of-scope follow-ups as new PRD candidates |
| `W7.4` | `A1` | - | `agent` | `tmp` | PID sync presented to the stakeholder; stories and other temporary artifacts purged per `core/operational-artifacts.md`; cleanup summary |

Sequencing:
- Do not close while unresolved deviations or new scope exist.
- The PID sync (`W7.2`) is applied or confirmed before closure (`W7.3`).
- `DONE` is set only when the validation evidence and the stakeholder decision
  are consistent.
- Purge happens only after acceptance; PID/PRD, durable decision records, and
  telemetry are never purged.

## Gate
- Explicit stakeholder acceptance in `W7.1`, consistent with the `W6` validation
  report.

## On accept
- PRD `DONE` (immutable except editorial errata), PID synced, temporary artifacts
  purged. Terminal outcome for the work item.

## On reject
- The stakeholder rejects or gives feedback: `A1` records `rejection_feedback`
  and classifies it:
  - definition gap -> `W2`;
  - implementation defect -> `W5`;
  - new scope -> new PRD through `W1`.
- Rejections require valid `rejection_feedback`, and attribution follows the
  origin attribution rules (`workflows/README.md`).

## Roster and parallelism
- Owner: `A1`, the public narrator and final consolidator.
- Required actors: `A1`; `A2` for PID sync and PRD closure; `A6` evidence from
  the validation report (clarification only).
- Parallelism: sequential.
- Consolidation: `A1` presents the result and requests the stakeholder closure
  decision.

## Limits
`MAX_ACK_REJECTIONS`, `MAX_SCOPE_EXPANSIONS`, `MAX_DECISION_REVERSALS`
(values in `core/limits.md`).

## Migrated from v3
- Preset `prd-close-done` -> `W7.1` (closure verification), `W7.3` (state
  decision), `W7.4` (cleanup summary).
- Preset `pid-maintain` (closure sync) -> `W7.2`.
- Route-matrix row "close + QA + validated" -> `W7.1` (`ready-to-close`).
- Closure ordering (no closure with deviations, PID sync before closure, `DONE`
  only with consistent evidence and decision) -> Sequencing.
- Spawn policy "QA and closure" (closure part) -> Roster and parallelism
  (documentary sync moves to `A2`).
