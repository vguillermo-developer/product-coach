---
id: W1
name: Intake & Discovery
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
owner: A1
participants: [A1]
entry_criteria:
- Valid project configuration (tools/project_config.py entry W1); missing or invalid routes to W0 (W1 does not start)
- Stakeholder input or feedback received by A1
- Or a W2 rejection of the brief with rejection_feedback (brief_gap)
exit_criteria:
- intake_packet produced (or normalization_status=disabled reported)
- stakeholder_brief meets the gate
- Item classified with one routing label from workflows/README.md
steps:
- step_id: W1.1
  name: Input normalization
  actor: [A1]
  skill: [normalize-input]
  required_mode: ask
  write_scope: none
  inputs:
  - current stakeholder input
  - explicitly supplied context
  - normalization settings
  outputs:
  - intake_packet
  - settings_effective
  - normalization_status
- step_id: W1.2
  name: Clarification and brief
  actor: [A1]
  skill: [clarify-and-brief]
  required_mode: ask
  write_scope: none
  inputs:
  - intake_packet
  - evidence map from docs/code
  - rejection_feedback (brief_gap) from W2 when re-entering
  outputs:
  - question rounds
  - stakeholder_brief
- step_id: W1.3
  name: Brief gate
  actor: [A1]
  skill: [clarify-and-brief]
  required_mode: ask
  write_scope: none
  inputs:
  - stakeholder_brief
  - evidence map
  - routing table (workflows/README.md)
  outputs:
  - classification label
  - rationale and confidence
  - handoff to the target workflow
gate: brief_completeness_score >= 0.85, no critical unknowns, scope frozen
on_accept: stakeholder_brief handed to W2, or to the workflow selected by the routing table (W8.1 for increment candidates)
on_reject: stay in W1 for the next question round
limits: [MAX_QUESTION_ROUNDS, MAX_EVIDENCE_ROUNDS, MAX_ACK_REJECTIONS]
accept_targets: [W0, W2, W4, W6, W7, W8]
reject_targets: [W1]
telemetry_events: [step_start, step_end, handoff, mode_switch, permission_blocked, stakeholder_decision, limit_reached]
migrated_from:
- references/orchestration-playbook.md#bootstrap-sequence
- references/orchestration-playbook.md#classification-inputs
- references/orchestration-playbook.md#routing-assessment
- references/orchestration-playbook.md#route-matrix
- references/agent-orchestration-model.md#spawn-policy-by-phase (intake / request hardening)
- references/prompt-presets.md#intake-normalization
- references/prompt-presets.md#request-hardening
- SKILL.md#orchestration-workflow (steps 1-7, 12, 14)
- SKILL.md#execution-mode (step 1)
---

# W1 Intake & Discovery

## Purpose
`A1` is the single stakeholder interlocutor. It turns stakeholder input or
feedback into an official normalized input, resolves gaps through short question
rounds, and delivers a structured `stakeholder_brief` to `A2`. `A2` never
processes raw stakeholder input.

## Entry check
`W1` starts only with a valid project configuration
(`.productcoach/config.yaml`, `core/schemas/project_config.v1.yaml`). Before
`W1.1`, `A1` runs `tools/project_config.py entry W1`. When the configuration is
missing or invalid, `W1` does not start and `A1` routes to Project Kick-off
(`W0`): `create` mode when it is missing, `edit` mode citing the `validate`
errors when it is invalid. The stakeholder input is kept and `W1` resumes after
`W0`.

## Steps

| Step | Name | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|---|
| `W1.1` | Input normalization | `A1` | `skills/normalize-input` | `ask` | - | `intake_packet` (official input), `settings_effective`, `normalization_status` |
| `W1.2` | Clarification and brief | `A1` | `skills/clarify-and-brief` | `ask` | - | Question rounds, evidence map, `stakeholder_brief` with `brief_completeness_score`, `scope_freeze_status`, `visual_slice`, `open_risks` |
| `W1.3` | Brief gate | `A1` | `skills/clarify-and-brief` | `ask` | - | Classification label (routing table), evidence-backed rationale and confidence, `handoff` to the target workflow |

Sequencing:
- `W1.1` runs before any discovery, classification, question, or handoff
  (bootstrap sequence in `workflows/README.md`).
- `W1.2` repeats question rounds until the gate passes or the limit is reached.
  Questions use the channel preference of the PID (native question UI, then
  `ask`, then plain text).
- `W1.3` explains the classification with evidence references, coherence and
  completeness findings, confidence, and visual-review status when applicable.
- `W1.3` only detects increment candidates; the path is decided in `W8.1`.

## Gate
- `brief_completeness_score >= 0.85`, no critical unknowns, and
  `scope_freeze_status` frozen (scoring and critical unknowns: `skills/clarify-and-brief`).
- Classification confidence meets the threshold in `core/invariants.md`, or the
  stakeholder answered the blocking questions.

## On accept
- `stakeholder_brief` handed to `A2` in `W2`.
- Or the workflow and step selected by the routing table in
  `workflows/README.md` (for example `W4.1` for `ready-for-implementation`,
  `W8.1` for `increment-candidate`, `W0.1` in `edit` mode for
  `kickoff-request`).

## On reject
- Gate not met: stay in `W1` and run the next question round
  (`MAX_QUESTION_ROUNDS`); at the limit, escalate per `core/limits.md`.
- `W2` rejects the brief: re-enter `W1.2` with the `rejection_feedback`
  (`brief_gap`). Rejections require valid `rejection_feedback`
  (`workflows/README.md`, Rejection feedback).
- Stakeholder feedback from `W7` classified as new scope re-enters here as a new
  work item.

## Roster and parallelism
- Owner: `A1`.
- Active roster: logical PO, UX, and Tech Lead lenses (`A2`, `A3`, `A4`) applied
  by `A1` to the `intake_packet` while scoring the brief; they are lenses, not
  stakeholder-facing agents.
- Parallelism: optional; safe to emulate sequentially.
- Consolidation: `A1` first produces one `intake_packet`; that packet is the
  official input for one `stakeholder_brief` and one set of blocking questions.
- The raw prompt is never passed to the lenses; a debug raw-prompt block stays
  restricted as defined in `core/invariants.md`.

## Limits
`MAX_QUESTION_ROUNDS`, `MAX_EVIDENCE_ROUNDS`, `MAX_ACK_REJECTIONS`
(values in `core/limits.md`).

## Migrated from v3
- Preset `intake-normalization` -> `W1.1` (bootstrap step, not a routing entry).
- Preset `request-hardening` -> `W1.2`.
- Route-matrix row "incomplete/terse request + missing core fields -> stay in
  question loop" -> `W1.2` (label `blocked-needs-clarification`).
- Classification step and classification explanation of the v3 kernel -> `W1.3`.
- Spawn policy "Intake / request hardening" -> Roster and parallelism.
