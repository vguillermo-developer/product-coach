---
id: W3
name: Readiness
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
owner: A1
participants: [A2, A3, A4, committee_member, A1]
entry_criteria:
- PRD in TO REFINE (or DRAFT) handed from W2 with an accepted handoff
exit_criteria:
- Readiness committee record in the PRD (vote_record, weighted_result, unanimity_result)
- PRD set to READY on unanimity
steps:
- step_id: W3.1
  name: Committee vote
  actor: [A2, A3, A4]
  overlays: [committee_member]
  skill: [vote-readiness]
  required_mode: plan
  write_scope: none
  inputs:
  - PRD in TO REFINE
  - refinement findings
  - previous votes and rejection_feedback
  outputs:
  - one vote.v1 entry per member with rationale
  - rejection_feedback when not approving
- step_id: W3.2
  name: Vote consolidation
  actor: [A1]
  skill: []
  required_mode: plan
  write_scope: none
  inputs:
  - attributable votes
  - vote_iteration_count
  outputs:
  - "vote.v1 record (weighted_result, unanimity_result)"
  - decision READY or consolidated rejection_feedback
- step_id: W3.3
  name: Readiness record
  actor: [A2]
  skill: [write-prd]
  required_mode: agent
  write_scope: docs
  inputs:
  - vote.v1 record
  - PRD
  outputs:
  - committee record in the PRD
  - PRD READY on unanimity
gate: Unanimity of the committee (weights PO=1, UX=1, TL=2 recorded for analysis only)
on_accept: PRD READY handed to W4
on_reject: W2 with consolidated rejection_feedback; PRD stays TO REFINE
limits: [MAX_VOTE_ITERATIONS, MAX_ACK_REJECTIONS, MAX_DECISION_REVERSALS]
accept_targets: [W4]
reject_targets: [W2]
telemetry_events: [step_start, step_end, handoff, escape, mode_switch, permission_blocked, limit_reached, attribution_reclassified, stakeholder_decision]
migrated_from:
- references/orchestration-playbook.md#route-matrix
- references/agent-orchestration-model.md#spawn-policy-by-phase (PRD readiness gate)
- references/prompt-presets.md#prd-ready-gate
- references/policies/delivery-governance.md#readiness-committee
---

# W3 Readiness

## Purpose
The readiness committee decides whether a PRD can be implemented. It either sets
the PRD to `READY` or returns consolidated, actionable feedback to `W2`.

## Steps

| Step | Name | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|---|
| `W3.1` | Committee vote | `A2`, `A3`, `A4` as `committee_member` | `skills/vote-readiness` | `plan` | - | One attributable `vote` per member, with rationale and `rejection_feedback` when not approving |
| `W3.2` | Vote consolidation | `A1` | - (`agents/product-coach.md`, Readiness committee consolidation) | `plan` | - | `vote_iteration_count`, `vote_record`, `weighted_result`, `unanimity_result`; decision `READY` or consolidated `rejection_feedback` |
| `W3.3` | Readiness record | `A2` | `skills/write-prd` | `agent` | `docs` | Committee record written in the PRD; PRD state set to `READY` on unanimity |

Sequencing:
- `W3.1` votes may run in parallel; `W3.2` consolidates sequentially; `W3.3` records the result.
- The UX vote cannot be `n/a` for a `visual_slice`.
- Votes are never merged implicitly; each stays attributable to one actor.

- After a freshness conflict at closure (Freshness and PID changes (`W7.2`)),
  the committee votes only on the parts of the PRD that changed; the implemented
  code is kept.

## Gate
- Unanimity for `READY`. Weights `PO=1`, `UX=1`, `TL=2` are recorded for analysis
  only.

## On accept
- PRD `DRAFT/TO REFINE -> READY` and handed to `W4`. `W4` starts right after,
  without producing code.

## On reject
- No unanimity: PRD stays `TO REFINE`; consolidated `rejection_feedback` goes back
  to `W2`. Rejections require valid `rejection_feedback`
  (`workflows/README.md`, Rejection feedback).
- Iteration count and escalation of the dissent summary through `A1` follow
  `core/limits.md` (Escalation, readiness committee specifics), including
  `user-risk-override`.

## Roster and parallelism
- Required actors: `A2`, `A3`, `A4` in `committee_member` overlay.
- Parallelism: individual evaluations may run in parallel.
- Consolidation: `A1` (not a voter) computes `vote_record`, `weighted_result`,
  `unanimity_result`, and the escalation path, and presents any dissent summary
  to the stakeholder; `A2` writes the record into the PRD.

## Limits
`MAX_VOTE_ITERATIONS`, `MAX_ACK_REJECTIONS`, `MAX_DECISION_REVERSALS`
(values in `core/limits.md`).

## Migrated from v3
- Preset `prd-ready-gate` -> `W3.1`, `W3.2`, `W3.3`.
- Route-matrix row "prepare PRD readiness + DRAFT/TO REFINE" -> `W3.1` (entered
  through the `W2` handoff).
- Readiness committee sequencing (weights, unanimity, iteration tracking) ->
  Gate and On reject; iteration limits and escalation referenced from
  `core/limits.md`.
- Spawn policy "PRD readiness gate" -> Roster and parallelism (consolidation stays
  with `A1`; `A2` writes the record because it owns PRD content).
