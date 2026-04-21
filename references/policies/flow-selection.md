# Flow Selection Policy

## Flows
- `full`: full PRD lifecycle (`DRAFT -> TO REFINE -> READY -> QA -> DONE`).
- `lite`: Change Contract lifecycle (`DRAFT -> APPROVED -> IMPLEMENTED -> QA-VALIDATED -> CLOSED`).
- `lite` is reduced documentation, not reduced validation.

## Default Selection
- Use `lite` when `R <= 4`, no structural trigger is present, and all lite eligibility checks pass.
- Use `full` when `R >= 5`.
- If lite eligibility checks fail, do not hand off or implement; stay in clarification until resolved or the user explicitly requests assumption-based continuation.

## Structural Triggers For `full`
Force `full` even when `R <= 4` if any trigger exists:
- business states/transitions changes,
- API/data/permission contract changes,
- non-trivial coupling across modules,
- true parallel implementation needed,
- high rollback cost,
- unresolved acceptance criteria after clarification rounds,
- repeated scope expansion on the same item (`MAX_SCOPE_EXPANSIONS` reached).

## Lite Eligibility
All checks are mandatory:
- `brief_completeness_score >= 0.85`,
- `scope_freeze_status=frozen` or user explicitly asks to implement with assumptions,
- Change Contract exists at `.productcoach/change-contracts/<change-contract-id>.md`,
- Change Contract includes triad review (`PO`, `UX`, `Tech Lead`),
- explicit `user_approval=approved`.

## Lite Approval Rule
- `PO=approve`.
- `Tech Lead=approve`.
- `UX=approve` when UX impact exists.
- `UX=n/a` is allowed only when UX impact does not exist and the rationale is explicit.
- `UX=n/a` is never allowed for a real `visual_slice`.
