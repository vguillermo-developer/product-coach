---
name: document-change
description: Close delivered work in the documentation - implementation record, PRD DONE, and one closure commit with only the PID and the closed PRD, after W7 acceptance (standard PRDs) or in W8.6 (increment PRDs).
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
documented in a PRD before implementation; its `PID changes` are applied by
`skills/maintain-pid` (`apply-prd-changes`) at closure, and this skill records the
implementation, closes the PRD, and makes the closure commit. There is no
documentation after delivery.

## Operations
- `close-prd` (PRD closure (`W7.3`)): close a PRD from `QA` to `DONE` after stakeholder acceptance, the closure freshness check, and the application of its PID changes (`W7.2`).
- `close-increment` (`W8.6`): close an increment PRD from `QA` to `DONE` with delegated acceptance, after its PID changes are applied.

## Inputs
- Validation reports and the PRD. For `close-prd`, the stakeholder acceptance recorded by `A1`; for `close-increment`, the stakeholder OK recorded in `W8.2`.
- The `A4` completion report (technical decisions and rationale, lasting constraints proposed) for the implementation record.
- `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner`.

## Procedure: `close-prd`
1. Verify closure (`PASS` / `FAIL`): validation evidence and the stakeholder acceptance are consistent; no unresolved deviation or new scope remains.
2. If closure fails, do not close: the PRD stays in `QA` or goes back to `READY` per `core/document-model.md`; out-of-scope items become candidates for a new PRD.
3. Confirm that the closure freshness check passed and the PID changes are applied (`W7.2`, closure record complete), or recorded as not applicable for `PID changes: none`. On a freshness conflict the PRD is already `QA -> TO REFINE`; do not close.
4. Write the `Implementation record` (see below) and the closure notes, preserving `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner` explicitly.
5. Set the PRD to `DONE`.
6. Commit only the PID and the closed PRD, in one commit. Code stays uncommitted in the working tree; `A1` reports it to the stakeholder and offers to commit it (a code commit needs `stakeholder_decision: commit_authorization`).

## Procedure: `close-increment`
1. Verify closure (`PASS` / `FAIL`): the `A8` review and the `A6` validation report (every acceptance criterion, the `A3` verdict included for visual slices) passed, and the stakeholder OK of `W8.2` is recorded.
2. Run the closure freshness check (`skills/check-pid-freshness`). On `conflict`, do not close: the PRD goes `QA -> DRAFT` and returns to `W8.1`; the implemented code is kept and the PID is not touched.
3. Apply the PID changes (`skills/maintain-pid` `apply-prd-changes`); the closure record lists every operation with its status and final ID.
4. Write the closure record and the `Implementation record`, and set the PRD `QA -> DONE` with `acceptance_basis=delegated`.
5. Commit only the PID and the increment PRD, in one commit. Code stays uncommitted in the working tree; `A1` reports it and offers to commit it (a code commit needs `stakeholder_decision: commit_authorization`).
6. If the stakeholder later rejects the result, the `DONE` PRD is not reopened: a new increment (or PRD) is opened with `corrects: <work_id>` and `correction_class`.

## Implementation record
PRD section written by `A2` at closure from the `A4` completion report (`RED-011`):
- stories summary (ids, what each delivered);
- technical decisions of this change and their rationale;
- lasting technical constraints proposed for the project standards, with the stakeholder decision (approved and written with `write_scope=config`, or not approved);
- verified behavior: the tests that cover the acceptance criteria and the validation report reference.
- pending/debt summary and grouped future increment proposals, with origin,
  evidence and stakeholder dispositions retained in the PRD or durable decision
  records. Never leave unresolved decisions only in temporary review reports.
`A1` checks it in the durable decision check before any cleanup (`core/operational-artifacts.md`).

## Outputs
- `closure_verification` (`PASS` / `FAIL`) and `final_state_decision` (`DONE`, or back to `READY`/`QA`/`DRAFT`).
- Implementation record; closure record (PID operations with status and final IDs); the closure commit (PID and closed PRD only).
- `acceptance_basis=delegated` for increments (kept apart from explicit stakeholder acceptance in `W7`).
- Out-of-scope follow-ups as candidate PRDs.
- Cleanup summary.

## Guardrails
- `DONE` PRDs are immutable (editorial errata excepted); never append a change to a `DONE` PRD.
- An increment PRD is never created in `DONE`; it reaches `DONE` only through `close-increment`.
- Temporary artifacts are purged by `A1` only after the durable decision check passes (`core/operational-artifacts.md`, "Durable decisions before cleanup" and "Cleanup"); telemetry is never purged.
- Write only product documentation (`agent` mode, `write_scope=docs`); the closure commit never stages code.
