---
id: W7
name: Review & Acceptance
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
owner: A1
participants: [A1, A2, A6, A4]
entry_criteria:
- Validation report handed from W6 with both validations passed
exit_criteria:
- Explicit stakeholder acceptance recorded
- Closure freshness check fresh or rebased
- PID changes of the PRD applied by A2 (final IDs, closure record) and presented by A1; PRD PID changes none recorded as not applicable
- Implementation record written in the PRD
- PRD QA -> DONE with closure notes
- One closure commit with only the PID and the closed PRD; code left uncommitted unless the stakeholder authorized its commit
- Durable decision check passed, then temporary artifacts of the work item purged
steps:
- step_id: W7.1
  name: Stakeholder acceptance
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
  name: Freshness and PID changes
  actor: [A2]
  skill: [check-pid-freshness, maintain-pid]
  required_mode: agent
  write_scope: docs
  inputs:
  - PRD QA with pid_ref and PID changes
  - PID and its git history
  - stakeholder acceptance
  outputs:
  - closure freshness check record (fresh, rebased, or conflict)
  - "on conflict: PRD QA -> TO REFINE, code kept, rejection_feedback for W2"
  - PID changes applied with final IDs and closure record, or not-applicable record when PID changes are none
  - "baseline: accepted when this PRD closes the target breakdown"
- step_id: W7.3
  name: PRD closure
  actor: [A2]
  skill: [document-change]
  required_mode: agent
  write_scope: docs
  inputs:
  - PRD
  - validation report
  - stakeholder acceptance
  - A4 completion report
  outputs:
  - Implementation record in the PRD
  - "PRD QA -> DONE with closure notes"
  - one closure commit with only the PID and the closed PRD
- step_id: W7.4
  name: Closure report and cleanup
  actor: [A1]
  skill: []
  required_mode: ask
  write_scope: none
  inputs:
  - closure record and closure commit
  - durable decision checklist
  - uncommitted code changes in the main working tree
  outputs:
  - PID changes presented to the stakeholder
  - uncommitted code changes reported and their commit offered
  - stakeholder_decision commit_authorization when granted, and decisions on proposed lasting constraints
- step_id: W7.4
  name: Closure report and cleanup
  actor: [A4]
  skill: []
  required_mode: agent
  write_scope: integration
  condition: stakeholder_decision commit_authorization recorded
  inputs:
  - stakeholder_decision commit_authorization (authorized changes)
  outputs:
  - commit with exactly the authorized code changes
- step_id: W7.4
  name: Closure report and cleanup
  actor: [A1]
  skill: []
  required_mode: agent
  write_scope: tmp
  inputs:
  - durable decision check passed
  - work item tmp paths
  outputs:
  - temporary artifacts purged (progress file and stories included)
  - cleanup summary
gate: Explicit stakeholder acceptance consistent with the validation evidence, closure freshness check fresh or rebased, durable decision check passed before cleanup
on_accept: PID changes applied and committed with the PRD, PRD DONE, durable decisions recorded, temporary artifacts purged (terminal)
on_reject: A1 classifies the feedback (definition gap to W2, implementation defect to W5, new scope to a new PRD via W1); a closure freshness conflict returns to W2 with PRD QA -> TO REFINE and the code kept
limits: [MAX_ACK_REJECTIONS, MAX_SCOPE_EXPANSIONS, MAX_DECISION_REVERSALS]
accept_targets: [terminal]
reject_targets: [W2, W5, W1]
telemetry_events: [step_start, step_end, handoff, escape, mode_switch, permission_blocked, limit_reached, attribution_reclassified, stakeholder_decision, freshness_check, pid_sync, closure]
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
feedback. On acceptance, `A2` checks that the PRD still applies to the current
PID, applies its PID changes, records the implementation, closes the PRD, and
commits only the PID and the closed PRD. `A1` reports the code that is still
uncommitted, checks that durable decisions are recorded, and purges the temporary
artifacts of the work item.

## Steps

| Step | Name | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|---|
| `W7.1` | Stakeholder acceptance | `A1` | - | `ask` | - | Validation report presented; closure verification (`PASS`/`FAIL`); stakeholder acceptance or classified feedback |
| `W7.2` | Freshness and PID changes | `A2` | `skills/check-pid-freshness`, `skills/maintain-pid` | `agent` | `docs` | Closure freshness check record; on `conflict`, PRD `QA -> TO REFINE` and back to `W2` (code kept); otherwise PID changes applied (`apply-prd-changes`: final IDs, closure record), or recorded as not applicable for `PID changes: none`; `baseline: accepted` when the PRD closes the target breakdown |
| `W7.3` | PRD closure | `A2` | `skills/document-change` | `agent` | `docs` | `Implementation record`; PRD `QA -> DONE` with QA/closure notes and out-of-scope follow-ups as new PRD candidates; one closure commit with only the PID and the closed PRD |
| `W7.4` | Closure report and cleanup | `A1` | - | `ask` | - | PID changes presented; uncommitted code changes reported and their commit offered; `stakeholder_decision: commit_authorization` when granted; decisions on proposed lasting constraints |
| `W7.4` | Closure report and cleanup | `A4` (only with a recorded authorization) | - | `agent` | `integration` | Commit with exactly the authorized code changes |
| `W7.4` | Closure report and cleanup | `A1` | - | `agent` | `tmp` | Durable decision check passed; stories, progress file, and other temporary artifacts purged per `core/operational-artifacts.md`; cleanup summary |

Sequencing:
- Do not close while unresolved deviations or new scope exist.
- Freshness and PID changes (`W7.2`) runs only after the stakeholder acceptance
  in `W7.1` and before the PRD is closed (`W7.3`).
- `DONE` is set only when the validation evidence, the stakeholder decision, the
  closure freshness check, and the applied PID changes are consistent.
- The closure commit (`W7.3`) contains only the PID and the closed PRD. Before
  committing, `A2` re-checks the PID commit used by the freshness check; if the
  PID changed in between, the check runs again.
- Purge happens only after acceptance and after the durable decision check
  passes (`core/operational-artifacts.md`, Durable decisions before cleanup);
  PID/PRD, durable decision records, and telemetry are never purged.

## Freshness check at closure
`skills/check-pid-freshness`, run by `A2` in `W7.2` (`RED-005`):
- `fresh` or `rebased` (semantic check recorded; `pid_ref` updated): apply the
  PID changes with `skills/maintain-pid` (`apply-prd-changes`). Closure is atomic
  and resumable: every operation is recorded as `pending` / `applied` with its
  final ID, and an applied operation is never applied twice
  (`python3 tools/pid_freshness.py status <prd>`).
- `conflict`: the implemented code is kept in the working tree; PRD
  `QA -> TO REFINE`; back to Definition & Refinement (`W2`) with
  `rejection_feedback` (failing operations as `failed_criteria`) to revise the
  PID changes. Readiness (`W3`) votes only on the changed parts; Implementation
  (`W5`) and Validation (`W6`) rerun only on what changes. The PID is not changed
  and the PRD is not `DONE` until the conflict is resolved.

## Durable decisions and commits
- Implementation record (`W7.3`): `A2` writes the PRD section `Implementation
  record` from the `A4` completion report: stories summary, technical decisions
  and their rationale, lasting constraints proposed for the project standards
  (and whether the stakeholder approved them), and the tests and validation
  report reference.
- Durable decision check (`W7.4`): `A1` checks the checklist of
  `core/operational-artifacts.md`. Cleanup does not start until it passes
  (`cleanup_allowed` in `tools/workflow_rules.py`).
- Git policy (`core/document-model.md`): implemented code stays uncommitted in
  the main working tree. `A1` lists the uncommitted code changes and offers to
  commit them; only a recorded `stakeholder_decision: commit_authorization` lets
  `A4` commit, and only the authorized changes.

## Gate
- Explicit stakeholder acceptance in `W7.1`, consistent with the `W6` validation
  report.
- Closure freshness check `fresh` or `rebased` (`W7.2`).
- Durable decision check passed before cleanup (`W7.4`).

## On accept
- PID changes applied and committed with the PRD; PRD `DONE` (immutable except
  editorial errata); durable decisions recorded; temporary artifacts purged.
  Terminal outcome for the work item.

## On reject
- The stakeholder rejects or gives feedback: `A1` records `rejection_feedback`
  and classifies it:
  - definition gap -> `W2`;
  - implementation defect -> `W5`;
  - new scope -> new PRD through `W1`.
- Closure freshness conflict (`W7.2`): `A2` rejects the closure to `W2` with
  `rejection_feedback`; PRD `QA -> TO REFINE`; the code is kept.
- Rejections require valid `rejection_feedback`, and attribution follows the
  origin attribution rules (`workflows/README.md`).

## Roster and parallelism
- Owner: `A1`, the public narrator and final consolidator.
- Required actors: `A1`; `A2` for the freshness check, the PID changes, the
  implementation record, and the PRD closure; `A6` evidence from the validation
  report (clarification only); `A4` only with a recorded commit authorization.
- Parallelism: sequential.
- Consolidation: `A1` presents the result and requests the stakeholder closure
  decision.

## Limits
`MAX_ACK_REJECTIONS`, `MAX_SCOPE_EXPANSIONS`, `MAX_DECISION_REVERSALS`
(values in `core/limits.md`).

## Migrated from v3
- Preset `prd-close-done` -> `W7.1` (closure verification), `W7.3` (state
  decision), `W7.4` (cleanup summary).
- Preset `pid-maintain` (closure sync) -> `W7.2` (now the application of the PRD
  `PID changes` after a closure freshness check).
- Route-matrix row "close + QA + validated" -> `W7.1` (`ready-to-close`).
- Closure ordering (no closure with deviations, PID sync before closure, `DONE`
  only with consistent evidence and decision) -> Sequencing.
- Spawn policy "QA and closure" (closure part) -> Roster and parallelism
  (documentary sync moves to `A2`).
