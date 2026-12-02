---
name: validate-technical
description: Validate implemented stories and the PRD change technically against acceptance criteria, regressions, and negative cases (in W8, every acceptance criterion of the increment PRD, functional ones included), and return a validation report or actionable feedback.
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
Technical validation in `W6`: verify that the implementation meets the story and PRD acceptance criteria, has no regressions, and handles negative cases.
Functional validation is a separate, also mandatory check by `A2` in `W6` (`skills/validate-functional`).
In `W8.5` (Increment), this skill is the only validation: `A6` validates every acceptance criterion of the increment PRD, functional ones included, and the `A3` post-implementation verdict is part of the report ("`W8` use").

## Inputs
- PRD in `QA` (or the increment PRD in `W8`), stories, and their technical acceptance criteria.
- In `W8.5`: the `A3` post-implementation review verdict for visual slices.
- Implementation evidence and the `A8` review results.
- Recorded validation strategy: `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner`.

## Procedure
1. Respect the recorded validation strategy. Before any automated browser/E2E validation, follow `core/invariants.md` "Automated browser/E2E validation": the stakeholder is asked through `A1` unless approval is already recorded.
   - Approved: record `qa_validation_mode=automated-e2e` or `mixed` and use that evidence path.
   - Declined: record `e2e_validation_status=declined`, set `manual_validation_owner`, and continue on the agreed non-E2E path.
2. Run tests and checks in `agent` mode with `write_scope=tmp`; never edit code. Validate in a fresh context that did not produce the code (`independence: required`); when the harness cannot provide one, continue and record `independence: not_achieved`.
3. Verify each technical acceptance criterion, regressions, and negative cases.
4. Classify every finding as in-scope or out-of-scope.
   - In-scope: return to `W5` with `rejection_feedback` (failed criteria, evidence, required change); the PRD goes `QA -> READY` (`core/document-model.md`). Fixes must preserve the PRD's historical intent.
   - New scope: stop the ordinary fix loop. PO/TL assess and A1 obtains the
     stakeholder disposition. Only a bounded blocking addition to an open
     standard PRD may use the authorized delta path of `core/delivery.md` via
     W4.4..W4.6 and QA -> READY. Changed intent/substantial work uses ordinary
     refinement/new work; W8 scope changes still return to W8.1.
5. When fixes affect implemented behavior, require a compatibility/transition assessment.
6. When a problem was inherited from an earlier step, follow the origin attribution rules (self-check first, evidence required) and record the escape (`skills/record-telemetry`).
7. Loops are bounded by `MAX_QA_FIX_CYCLES` (`core/limits.md`).

## `W8` use
- Validate every acceptance criterion of the increment PRD (functional ones included) plus the story criteria; record `pass` or `fail` with evidence per criterion. A criterion without evidence fails (`evidence_missing`).
- For a visual slice, include the `A3` post-implementation verdict in the report. A blocking `A3` finding fails validation.
- In-scope findings return to `W8.4` with `rejection_feedback` (PRD `QA -> READY`, `MAX_QA_FIX_CYCLES`). New scope or changed intent returns to `W8.1` (scope change) or opens a new PRD or increment.
- One validation report goes to closure (`W8.6`); there is no separate functional validation by `A2` and no stakeholder acceptance step.

## Outputs
- Validation report: per acceptance criterion result, findings classified in-scope / out-of-scope, evidence.
- `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner` (never implicit).
- Compatibility/transition assessment when applicable; decision-reversal metadata when applicable.
- Result: `pass` (report to `W7` together with functional validation, or to `W8.6`) or `rejected` with `rejection_feedback` to `W5` (or `W8.4`).

## Guardrails
- No code edits; fixes belong to `skills/implement-story`.
- Never set `DONE`; `QA -> DONE` requires stakeholder acceptance in `W7`, or the `W8.6` closure by `A2` for increments.
- Questions escalate to `A1`; never to the stakeholder directly.
