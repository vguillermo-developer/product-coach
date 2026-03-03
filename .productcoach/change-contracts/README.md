# Change Contracts (`lite` flow)

`Change Contract` is the minimal pre-implementation agreement when a change runs in `lite` mode (without full PRD).

## When to use
- `R <= 4` and no structural trigger requiring `full` PRD.
- User wants lower documentation overhead while keeping explicit scope and QA traceability.

## Required traceability
- Contract file id: `CC-<yyyy-mm-dd>-<slug>-<nn>`.
- Commits must reference:
  - `change_contract_id`,
  - `pid_baseline_ref`.
- QA must validate against `PID + Change Contract`.

## Lifecycle
1. Draft contract.
2. User approval.
3. Implementation with commit references.
4. QA evidence and user close decision.
5. Archive/delete contract file according to closure policy.
