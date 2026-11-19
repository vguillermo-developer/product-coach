---
name: document-change
description: Close delivered work in the documentation - PRD closure and PID sync after W7 acceptance, and mandatory post-delivery documentation of W8 small changes.
kind: skill
status: migrated
used_by: [A2]
loads: [core/document-model.md, core/operational-artifacts.md]
migrated_from:
  - references/prompt-presets.md#prd-close-done
  - references/policies/delivery-governance.md#closure
  - internal-skills/definir-prd/SKILL.md
---

# Document Change

## Purpose
Make sure every delivered change ends documented in a PRD and/or the PID (`FR-023`, `FR-035`).

## Operations
- `close-prd` (`W7`): close a PRD from `QA` to `DONE` after stakeholder acceptance and sync the PID when the PRD changed PID requirements.
- `document-small-change` (`W8.5`): document a delivered and accepted small change.

## Inputs
- Validation reports (technical and functional), the stakeholder acceptance recorded by `A1`, and the PRD or `change_brief`.
- `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner`.

## Procedure: `close-prd`
1. Verify closure (`PASS` / `FAIL`): validation evidence and the stakeholder acceptance are consistent; no unresolved deviation or new scope remains.
2. If closure fails, do not close: the PRD stays in `QA` or goes back to `READY` per `core/document-model.md`; out-of-scope items become candidates for a new PRD.
3. Apply or confirm the PID sync before closing when the PRD changed PID requirements (`skills/maintain-pid` `sync`).
4. Write closure notes into the PRD, preserving `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner` explicitly.
5. Set the PRD to `DONE`. `A1` presents the result to the stakeholder.

## Procedure: `document-small-change`
Apply the documentation target rules of the PID "Documentation target rules (W8.5)":
1. Existing PRD: if a non-`DONE` PRD clearly covers the change in its scope, append it as a delivered amendment (`delivered_via: W8`). The PRD state does not change and no pending work is added.
2. Increment PRD: otherwise create `PRD-<area>-increment-<NN>` directly in `DONE` with `origin: W8` and references to the validation evidence.
3. PID: if the change alters the current specification (requirements, use cases, behavior), update the PID as well (`skills/maintain-pid`). Both a PRD and the PID may be updated.
4. Fold the `change_brief` into the documentation and set `documentation_status=done`. `A1` presents the result to the stakeholder.

## Outputs
- `closure_verification` (`PASS` / `FAIL`) and `final_state_decision` (`DONE`, or back to `READY`/`QA`).
- PID changes required or applied.
- `documentation_target` (`prd_amendment` | `increment_prd` | `pid`) and `documentation_status`.
- Out-of-scope follow-ups as candidate PRDs.
- Cleanup summary.

## Guardrails
- `DONE` PRDs are immutable; never append a small change to a `DONE` PRD.
- A small change is never closed without `documentation_status=done`.
- After completion, purge temporary artifacts of the work item per `core/operational-artifacts.md` "Cleanup" (telemetry is never purged).
- Write only product documentation (`agent` mode, `write_scope=docs`).
