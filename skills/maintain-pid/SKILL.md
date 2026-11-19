---
name: maintain-pid
description: Create, update, or sync the canonical PID of a product area from the stakeholder_brief and validated PRDs.
kind: skill
status: migrated
used_by: [A2]
loads: [core/document-model.md, core/operational-artifacts.md]
migrated_from:
  - internal-skills/definir-pid/SKILL.md
  - internal-skills/definir-pid/references/pid-prd-standard.md
  - internal-skills/definir-pid/references/memory-protocol.md
  - references/prompt-presets.md#pid-maintain
---

# Maintain PID

## Purpose
Define or update the PID as the canonical current specification of a product area (`core/document-model.md` "PID role").
Capture the `what` (problem, objectives, scope, use cases, requirements, rules, decisions) without implementation planning or low-level solution details.

## Operations
- `define` / `update` (`W2`): create or change the PID from the `stakeholder_brief`.
- `sync` (`W7` after stakeholder acceptance, or `W8.5`): apply the PID requirement changes recorded in a PRD (`before -> after`). Sync is documentary: it runs only after validation and acceptance are recorded and does not own the closure decision.

## Inputs
- `stakeholder_brief` from `W1` (never raw stakeholder input or the `intake_packet`).
- Existing PID, related PIDs, PRDs in any state, and implemented behavior.
- `skills/review-ui-ux` outputs with verdict `ui-problem-framed`, usable as evidence while they still describe user-facing friction or an unmet need rather than a solution.
- For `sync`: the PRD "PID requirement changes" section and the validation evidence.

## Procedure
1. Discover candidate product docs and context with the heuristics in `core/document-model.md`. Identify the canonical files for the area; if several candidates conflict, stop and ask.
2. Analyze the business problem, actors, scenarios, and scope boundaries.
3. Run the coherence checks in `core/document-model.md` against the PID draft, related PRDs (all states), and implemented behavior.
4. Escalate blocking questions to `A1` until scope and requirements are consistent and complete. Stop on contradictions, ambiguity, or missing scenarios.
5. Create or update PID sections with traceable requirements and use cases, following "PID content minimum" and the ID prefixes in `core/document-model.md`. Keep numbering stable.
6. Maintain minimal coverage status (`pending`, `partial`, `covered`) when it is useful, coherent with implementation evidence.
7. Collaborate with `A3` (via `skills/review-ui-ux`) when the area has user-visible behavior.
8. Hand off with the PRD work (`skills/write-prd`) when the change also needs a PRD.

## Outputs
- Findings: coherence, compatibility, completeness.
- Open questions escalated to `A1`.
- PID changes proposed or applied, and coverage-status implications.
- Risks or attention points.

## Guardrails
- Write only product documentation (`agent` mode, `write_scope=docs`); never change code.
- Never use one PRD to silently rewrite another PRD's history or to rewrite the PID outside a recorded transition.
- Project behavior memory follows `core/operational-artifacts.md` and `core/invariants.md`: read or write it only with explicit stakeholder approval.
- Write the PID in the stakeholder's language by default; use English when unclear.
