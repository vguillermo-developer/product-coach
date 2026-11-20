---
id: W2
name: Definition & Refinement
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
owner: A2
participants: [A2, A3, A4, A7]
entry_criteria:
- stakeholder_brief accepted from W1
- Or rejection_feedback from W3 (PRD stays TO REFINE) or W4 (PRD READY -> TO REFINE)
- Or W7 feedback classified as a definition gap
- Or an increment the stakeholder moved to the standard path in W8 (increment PRD used as the brief)
exit_criteria:
- PID created or updated when canonical requirements change
- PRD in TO REFINE, complete per core/document-model.md
- ui_review_pack attached for every visual_slice
gate: PRD complete per core/document-model.md (content minimum and coherence checks), visual slices reviewed
on_accept: PRD TO REFINE handed to W3
on_reject: W1 with rejection_feedback (brief_gap) when the brief is insufficient
limits: [MAX_ACK_REJECTIONS, MAX_SCOPE_EXPANSIONS, MAX_DECISION_REVERSALS, MAX_EVIDENCE_ROUNDS]
accept_targets: [W3]
reject_targets: [W1]
telemetry_events: [step_start, step_end, handoff, escape, mode_switch, permission_blocked, limit_reached]
steps:
- step_id: W2.1
  actor: [A3, A7]
  skill: [review-ui-ux]
  required_mode: plan
  write_scope: none
  condition: visual_slice=true
  inputs:
  - stakeholder_brief
  - visual evidence
  outputs:
  - ui_review_pack (diagnosis/proposal)
- step_id: W2.2
  actor: [A2]
  skill: [maintain-pid]
  required_mode: agent
  write_scope: docs
  condition: canonical requirements change
  inputs:
  - stakeholder_brief
  - current PID
  - ui_review_pack when visual
  outputs:
  - PID created or updated
- step_id: W2.3
  actor: [A2]
  skill: [write-prd]
  required_mode: agent
  write_scope: docs
  condition: no PRD exists yet
  inputs:
  - stakeholder_brief
  - PID
  - ui_review_pack when visual
  outputs:
  - PRD in DRAFT
- step_id: W2.4
  actor: [A4, A3]
  skill: [refine-prd]
  required_mode: plan
  write_scope: none
  inputs:
  - PRD
  - PID
  - rejection_feedback from W3/W4 when re-entering
  outputs:
  - feasibility notes (A4)
  - visual acceptance criteria check (A3)
- step_id: W2.5
  actor: [A2]
  skill: [refine-prd]
  required_mode: agent
  write_scope: docs
  inputs:
  - PRD
  - W2.4 findings
  outputs:
  - PRD in TO REFINE
  - handoff to W3
migrated_from:
- references/orchestration-playbook.md#route-matrix
- references/agent-orchestration-model.md#spawn-policy-by-phase (PID definition and refinement; UI/UX review; PRD drafting and refinement)
- references/prompt-presets.md#ui-ux-review
- references/prompt-presets.md#pid-maintain
- references/prompt-presets.md#prd-create-draft
- references/prompt-presets.md#prd-refine
- SKILL.md#orchestration-workflow (step 9)
- SKILL.md#execution-mode (steps 2-5)
---

# W2 Definition & Refinement

## Purpose
`A2` turns the structured brief into requirements: it updates the PID when the
canonical specification changes and writes or refines the PRD for the change.
`A3` covers visual slices and `A4` checks feasibility, so the PRD reaches `W3`
complete and coherent.

## Steps

| Step | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|
| `W2.1` | `A3` (+`A7` fit lens) | `skills/review-ui-ux` | `plan` | - | Diagnosis/proposal `ui_review_pack` (only when `visual_slice=true`) |
| `W2.2` | `A2` | `skills/maintain-pid` | `agent` | `docs` | PID created or updated (only when canonical requirements change) |
| `W2.3` | `A2` | `skills/write-prd` | `agent` | `docs` | PRD in `DRAFT` (only when no PRD exists yet) |
| `W2.4` | `A4` (+`A3` for visual slices) | `skills/refine-prd` | `plan` | - | Feasibility notes (`A4`), visual acceptance criteria check (`A3`) |
| `W2.5` | `A2` | `skills/refine-prd` | `agent` | `docs` | Consolidated PRD in `TO REFINE`, `handoff` to `W3` |

Sequencing:
- `W2.1` runs before PID or PRD solutioning whenever a `visual_slice` exists. A
  diagnosis that still describes user friction may feed the PID (`W2.2`).
- `W2.2` and `W2.3` are conditional; `W2.4` and `W2.5` always run before the
  handoff to `W3`.
- Refinement applies only to PRDs not implemented yet (`DRAFT`, `TO REFINE`,
  `READY`); substantial rework of a `READY` PRD returns it to `TO REFINE`
  (`core/document-model.md`).
- Re-entry from `W3`/`W4` starts at `W2.4` with the received `rejection_feedback`;
  re-entry with a scope change starts at `W2.2` or `W2.3` as needed.

## Gate
- PRD complete per `core/document-model.md` (content minimum, coherence,
  compatibility, completeness).
- Every `visual_slice` carries `ui_review_pack_ref` and visual acceptance criteria;
  UX is never `n/a` for a visual slice.

## On accept
- PRD `TO REFINE` handed to `W3`.

## On reject
- `A2` rejects the brief when it is insufficient: back to `W1` with
  `rejection_feedback` (`brief_gap`). Rejections require valid
  `rejection_feedback` (`workflows/README.md`, Rejection feedback).
- Scope expansions beyond `MAX_SCOPE_EXPANSIONS` open a new PRD through `W1`.

## Roster and parallelism
- PID definition and refinement: required `A2`, `A3` (the v3 optional `A6`
  quality baseline is removed: `A6` does technical validation only). `A2` and `A3` may work in
  parallel on disjoint sections; `A2` consolidates one PID artifact.
- UI/UX review: `A3` owns the verdict; `A7` may review implementation fit in
  parallel against the same evidence pack and never approves UX quality.
  Escalation to `A4` only when feasibility blocks approval or `A3`/`A7` disagree
  materially. One `ui_review_pack` is published.
- PRD drafting and refinement: required `A2`, `A3`, `A4`. Parallel analysis is
  allowed; consolidation is sequential. `A2` publishes one PRD artifact.

## Limits
`MAX_ACK_REJECTIONS`, `MAX_SCOPE_EXPANSIONS`, `MAX_DECISION_REVERSALS`,
`MAX_EVIDENCE_ROUNDS` (values in `core/limits.md`).

## Migrated from v3
- Preset `ui-ux-review` (diagnosis/proposal) -> `W2.1`.
- Preset `pid-maintain` -> `W2.2`.
- Preset `prd-create-draft` -> `W2.3`.
- Preset `prd-refine` -> `W2.4`, `W2.5`.
- Route-matrix rows:
  - "visible UI or interaction issue + any state" -> `W2.1`.
  - "ui-problem-framed + PID missing/exists" -> `W2.2` (`needs-pid`).
  - "create/update canonical requirements + PID missing/exists" -> `W2.2` (`needs-pid`).
  - "ui-ready-for-solutioning + no PRD yet" -> `W2.3` (`needs-prd`).
  - "create change doc + no PRD yet" -> `W2.3` (`needs-prd`).
  - "ui-ready-for-solutioning + DRAFT/TO REFINE/READY" -> `W2.4` (`needs-refinement`).
  - "improve PRD quality + DRAFT/TO REFINE/READY" -> `W2.4` (`needs-refinement`).
- Spawn policies "PID definition and refinement", "UI/UX review", and "PRD
  drafting and refinement" -> Roster and parallelism (consolidation moves from
  `A1` to `A2`, who owns PID/PRD content in v4).
