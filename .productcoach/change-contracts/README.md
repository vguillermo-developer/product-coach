# Change Contracts (`lite` flow)

> **Deprecated in v4.** Change Contracts are not used by v4; small changes use workflow `W8` (`workflows/W8-small-change.md`). Existing files are kept for history only.

`Change Contract` is the minimal pre-implementation agreement when a change runs in `lite` mode (without full PRD).

## When to use
- `R <= 4` and no structural trigger requiring `full` PRD.
- User wants lower documentation overhead while keeping explicit scope and QA traceability.
- Request hardening gate passed (`brief_completeness_score >= 0.85` and scope freeze confirmed).

## Mandatory validation gates (`lite`)
- Triad validation must be explicit before implementation:
  - `PO=approve`
  - `Tech Lead=approve`
  - `UX=approve` when UX impact exists, otherwise `UX=n/a` with rationale
- User approval must be explicit (`user_approval=approved`).
- If scope keeps expanding (`MAX_SCOPE_EXPANSIONS` reached), escalate to `full` flow.

## Required traceability
- Contract file id: `CC-<yyyy-mm-dd>-<slug>-<nn>`.
- Commits must reference:
  - `change_contract_id`,
  - `pid_baseline_ref`.
- QA must validate against `PID + Change Contract`.

## Lifecycle
1. Draft contract.
2. Triad validation (`PO/UX/Tech Lead`) and hardening check.
3. User approval.
4. Implementation with commit references.
5. QA evidence and user close decision.
6. Archive/delete contract file according to closure policy.
