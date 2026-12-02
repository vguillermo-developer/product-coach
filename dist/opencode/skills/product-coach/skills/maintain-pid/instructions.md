---
name: maintain-pid
description: Define the PID of a product area while it is DRAFT or TO REFINE, and apply the PID changes of a closing PRD (standard or increment) to the accepted PID.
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
Define the PID and keep it as the accepted current specification of a product area (`core/document-model.md` "PID role", "PID update policy"). A `READY` PID changes only when a closing PRD's `PID changes` are applied.
Capture the `what` (problem, objectives, scope, use cases, requirements, rules, decisions) without implementation planning or low-level solution details.

## Operations
- `define` / `update` (PID definition (`W2.2`)): create or change the PID from the `stakeholder_brief`, only while the PID is `DRAFT` or `TO REFINE` (its own definition). A new product may close its definition with the PID `READY` and `baseline: target` (with `target_scope`: the PRDs of its initial breakdown). A `READY` PID is never edited here: changes go into the PRD `PID changes` (`skills/write-prd`).
- `apply-prd-changes` (Freshness and PID changes (`W7.2`) for standard PRDs, Closure (`W8.6`) for increments): apply the `PID changes` table of the closing PRD after the closure freshness check (`skills/check-pid-freshness`) passed. It runs only after validation and acceptance (or the delegated acceptance of an increment) are recorded and does not own the closure decision. See "Procedure: `apply-prd-changes`".

## Inputs
- `stakeholder_brief` from `W1` (never raw stakeholder input or the `intake_packet`).
- Existing PID, related PIDs, PRDs in any state, and implemented behavior.
- `skills/review-ui-ux` outputs with verdict `ui-problem-framed`, usable as evidence while they still describe user-facing friction or an unmet need rather than a solution.
- For `apply-prd-changes`: the closing PRD (`PID changes`, closure freshness check record, closure record) and the validation report (`W6` or `W8.5`). Older PRDs without a `PID changes` table use their "PID requirement changes" section (`before -> after`) the same way.

## Procedure
1. Discover candidate product docs and context with the heuristics in `core/document-model.md`. Identify the canonical files for the area; if several candidates conflict, stop and ask.
2. Analyze the business problem, actors, scenarios, and scope boundaries.
3. Run the coherence checks in `core/document-model.md` against the PID draft, related PRDs (all states), and implemented behavior.
4. Escalate blocking questions to `A1` until scope and requirements are consistent and complete. Stop on contradictions, ambiguity, or missing scenarios.
5. Create or update PID sections with traceable requirements and use cases, following "PID content minimum" and the ID prefixes in `core/document-model.md`. Keep numbering stable.
6. Maintain minimal coverage status (`pending`, `partial`, `covered`) when it is useful, coherent with implementation evidence.
7. Collaborate with `A3` (via `skills/review-ui-ux`) when the area has user-visible behavior.
8. Hand off with the PRD work (`skills/write-prd`) when the change also needs a PRD.

## Procedure: `apply-prd-changes`
1. Confirm that the closure freshness check returned `fresh` or `rebased`, and note the PID commit it used. With `PID changes: none`, record "not applicable" in the closure record and skip to step 7.
2. Run `python3 tools/pid_freshness.py status <prd.md>`. Operations already `applied` are not applied again (idempotent resume after an interruption).
3. Apply each `pending` operation in table order: `MODIFY` replaces the quoted `before` with the `after`; `REMOVE` deletes the item; `ADD` inserts the item in its section. `unknown` operations are section-level rows with summarized text: `A2` checks them against the PID by hand and applies them when they are not applied yet. Keep the PID style and numbering.
4. Give provisional IDs (`FR-NEW-1`) the next free final IDs of their prefix, and rewrite references to them inside the same PRD's `after` texts.
5. Record every operation in the PRD closure record: index, target, final ID, status (`applied`).
6. Before committing, if the last PID commit changed since the closure check, rerun the check (`skills/check-pid-freshness`); a `conflict` stops the closure and the PID changes in the working tree are reverted.
7. When this PRD is the last open PRD of a `baseline: target` breakdown (`target_scope`), set the PID `baseline: accepted`.
8. Commit only the PID and the closed PRD, in one commit (`skills/document-change` sets the PRD `DONE` and writes the implementation record first). Never stage code.

## Outputs
- Findings: coherence, compatibility, completeness.
- Open questions escalated to `A1`.
- PID changes proposed or applied, and coverage-status implications.
- Risks or attention points.

## Guardrails
- Write only product documentation (`agent` mode, `write_scope=docs`); never change code.
- Never use one PRD to silently rewrite another PRD's history or to rewrite the PID outside a recorded transition.
- Never edit a `READY` PID outside closure (`W7.2`, `W8.6`); PID changes travel in the PRD until then (`RED-002`).
- Project behavior memory follows `core/operational-artifacts.md` and `core/invariants.md`: read or write it only with explicit stakeholder approval.
- Write the PID in the stakeholder's language by default; use English when unclear.
