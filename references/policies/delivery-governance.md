# Delivery Governance Policy

## Readiness Committee
- `PRD:TO REFINE -> PRD:READY` uses committee gate (`PO`, `UX`, `Tech Lead`).
- Vote weights: `PO=1`, `UX=1`, `Tech Lead=2`.
- Default rule is unanimity for `READY`.
- Track `vote_iteration_count` with `MAX_VOTE_ITERATIONS=3`.
- Iterations 1-2 without unanimity: keep `TO REFINE` and ask the user a blocking question.
- Iteration 3 without unanimity: escalate `dissent-summary` and consequences to the user.
- If the user accepts consequences, continue via `user-risk-override` and record risk explicitly.

## Planner
- `global` planner by Tech Lead is mandatory for every implementation.
- `local` planner per SWE/Frontend slice is mandatory for parallel/handoff or `R >= 5`.
- `local` planner is optional when `R <= 4` and there is no parallelism.
- Report planner transport as `native-planner` or `text-fallback` and include fallback reason when applicable.

## Implementation Handoff
- Request explicit confirmation before code implementation unless the user pre-authorized direct implementation.
- Any implementation handoff must activate planner mode before routing to `internal-skills/implementar-prd/SKILL.md`.
- For implementation over `READY` PRDs, report `READY -> QA` on completion or an explicit non-transition reason.
- If a structural trigger emerges during lite execution, stop and escalate to `full`.

## QA/Fix
- QA findings must be classified as in-scope or out-of-scope.
- If QA reveals new scope or changed intent, stop and propose a new PRD.
- Fixes in `QA` should preserve historical PRD intent.
- When fixes affect implemented behavior, include compatibility/transition analysis.
- Respect the recorded QA validation strategy; do not introduce automated browser/E2E validation unless explicitly approved.

## Closure
- `PRD:DONE` requires closure verification and user decision.
- If unresolved deviations or new scope exist, do not close.
- If the PRD changed PID requirements, apply or confirm PID synchronization before closure.
- Mark PRD `DONE` only after QA evidence and user closure decision are consistent.

## Anti-Loop Limits
- `MAX_VOTE_ITERATIONS=3`.
- `MAX_REPLAN_CYCLES=3`.
- `MAX_QA_FIX_CYCLES=3`.
- `MAX_ACK_REJECTIONS=2`.
- `MAX_QUESTION_ROUNDS=4`.
- `MAX_SCOPE_EXPANSIONS=2`; the third non-critical expansion opens a new PRD.
- `MAX_DECISION_REVERSALS=2`; the third reversal without new evidence escalates to user.
- `MAX_HOTSPOT_COLLISIONS=2`; the third collision enforces temporary single-owner.
- `MAX_EVIDENCE_ROUNDS=2`; the third round without incremental evidence escalates.
- Any reversal requires `decision-supersedes` with `supersedes_decision_id`, `new_evidence_refs`, and `impact_assessment`.
