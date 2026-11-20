---
name: document-change
description: Close delivered work in the documentation - PRD closure and PID sync after W7 acceptance, and closure of increment PRDs in W8.6 (PID changes applied, PRD DONE, one commit with the PID and the PRD).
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
Close validated work in the documentation (`FR-023`, `FR-035`). Every change is
documented in a PRD before implementation; this skill records the closure and
keeps the PID in sync. There is no documentation after delivery.

## Operations
- `close-prd` (`W7`): close a PRD from `QA` to `DONE` after stakeholder acceptance and sync the PID when the PRD changed PID requirements.
- `close-increment` (`W8.6`): close an increment PRD from `QA` to `DONE` with delegated acceptance, after its PID changes are applied.

## Inputs
- Validation reports and the PRD. For `close-prd`, the stakeholder acceptance recorded by `A1`; for `close-increment`, the stakeholder OK recorded in `W8.2`.
- `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner`.

## Procedure: `close-prd`
1. Verify closure (`PASS` / `FAIL`): validation evidence and the stakeholder acceptance are consistent; no unresolved deviation or new scope remains.
2. If closure fails, do not close: the PRD stays in `QA` or goes back to `READY` per `core/document-model.md`; out-of-scope items become candidates for a new PRD.
3. Apply or confirm the PID sync before closing when the PRD changed PID requirements (`skills/maintain-pid` `sync`).
4. Write closure notes into the PRD, preserving `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner` explicitly.
5. Set the PRD to `DONE`. `A1` presents the result to the stakeholder.

## Procedure: `close-increment`
1. Verify closure (`PASS` / `FAIL`): the `A8` review and the `A6` validation report (every acceptance criterion, the `A3` verdict included for visual slices) passed, and the stakeholder OK of `W8.2` is recorded.
2. Run the closure freshness check (`skills/check-pid-freshness`). On `conflict`, do not close: the PRD goes `QA -> DRAFT` and returns to `W8.1`; the implemented code is kept and the PID is not touched.
3. Apply the PID changes (`skills/maintain-pid` `apply-increment`); the closure record lists every operation with its status and final ID.
4. Write the closure record and set the PRD `QA -> DONE` with `acceptance_basis=delegated`.
5. Commit only the PID and the increment PRD, in one commit. Code stays in the working tree; `A1` tells the stakeholder to review and commit it.
6. If the stakeholder later rejects the result, the `DONE` PRD is not reopened: a new increment (or PRD) is opened with `corrects: <work_id>`.

## Outputs
- `closure_verification` (`PASS` / `FAIL`) and `final_state_decision` (`DONE`, or back to `READY`/`QA`/`DRAFT`).
- PID changes required or applied; closure record for increments.
- `acceptance_basis=delegated` for increments (kept apart from explicit stakeholder acceptance in `W7`).
- Out-of-scope follow-ups as candidate PRDs.
- Cleanup summary.

## Guardrails
- `DONE` PRDs are immutable (editorial errata excepted); never append a change to a `DONE` PRD.
- An increment PRD is never created in `DONE`; it reaches `DONE` only through `close-increment`.
- After completion, purge temporary artifacts of the work item per `core/operational-artifacts.md` "Cleanup" (telemetry is never purged).
- Write only product documentation (`agent` mode, `write_scope=docs`); the closure commit never stages code.
