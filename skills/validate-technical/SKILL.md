---
name: validate-technical
description: Validate implemented stories and the PRD change technically against acceptance criteria, regressions, and negative cases, and return a validation report or actionable feedback.
kind: skill
status: migrated
used_by: [A6]
loads: [core/document-model.md, core/limits.md]
migrated_from:
  - references/prompt-presets.md#prd-qa-fix
  - references/policies/delivery-governance.md#qa-fix
  - references/policies/runtime-gates.md#automated-browser-e2e-validation
  - internal-skills/implementar-prd/SKILL.md
---

# Validate Technical

## Purpose
Technical validation in `W6` (and `W8.3`): verify that the implementation meets the story and PRD (or change brief) acceptance criteria, has no regressions, and handles negative cases.
Functional validation is a separate, also mandatory check by `A2` (`skills/validate-functional`).

## Inputs
- PRD in `QA` (or the `W8` change brief), stories, and their technical acceptance criteria.
- Implementation evidence and the `A8` review results.
- Recorded validation strategy: `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner`.

## Procedure
1. Respect the recorded validation strategy. Before any automated browser/E2E validation, follow `core/invariants.md` "Automated browser/E2E validation": the stakeholder is asked through `A1` unless approval is already recorded.
   - Approved: record `qa_validation_mode=automated-e2e` or `mixed` and use that evidence path.
   - Declined: record `e2e_validation_status=declined`, set `manual_validation_owner`, and continue on the agreed non-E2E path.
2. Run tests and checks in `agent` mode with `write_scope=tmp`; never edit code.
3. Verify each technical acceptance criterion, regressions, and negative cases.
4. Classify every finding as in-scope or out-of-scope.
   - In-scope: return to `W5` with `rejection_feedback` (failed criteria, evidence, required change); the PRD goes `QA -> READY` (`core/document-model.md`). Fixes must preserve the PRD's historical intent.
   - New scope or changed intent: stop and propose a new PRD through the chain to `A1`.
5. When fixes affect implemented behavior, require a compatibility/transition assessment.
6. When a problem was inherited from an earlier step, follow the origin attribution rules (self-check first, evidence required) and record the escape (`skills/record-telemetry`).
7. Loops are bounded by `MAX_QA_FIX_CYCLES` (`core/limits.md`).

## Outputs
- Validation report: per acceptance criterion result, findings classified in-scope / out-of-scope, evidence.
- `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner` (never implicit).
- Compatibility/transition assessment when applicable; decision-reversal metadata when applicable.
- Result: `pass` (report to `W7` together with functional validation) or `rejected` with `rejection_feedback` to `W5`.

## Guardrails
- No code edits; fixes belong to `skills/implement-story`.
- Never set `DONE`; `QA -> DONE` requires stakeholder acceptance in `W7`.
- Questions escalate to `A1`; never to the stakeholder directly.
