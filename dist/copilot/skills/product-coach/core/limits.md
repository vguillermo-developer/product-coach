---
id: core-limits
kind: core
title: Anti-loop limits
canonical_for: [limits, escalation]
---

# Anti-loop limits

Single source for every loop limit. Workflows reference these codes; they never restate values. Each limit has a display name, shown to the stakeholder as `Name (code)`, for example "Code review cycles (`MAX_REVIEW_CYCLES`)" (`core/naming.md`).

| Limit | Value | Name | Applies to |
|---|---|---|---|
| `MAX_QUESTION_ROUNDS` | 4 | Clarification rounds | `W1` clarification rounds |
| `MAX_VOTE_ITERATIONS` | 3 | Readiness votes | `W3 -> W2` rejections |
| `MAX_REPLAN_CYCLES` | 3 | Replans | `W4` replans |
| `MAX_REVIEW_CYCLES` | 2 | Code review cycles | `A8` -> implementer rejections in `W5`/`W8.4`, counted separately per story review and for the final integrated review; then escalate to `A4` |
| `MAX_QA_FIX_CYCLES` | 3 | Validation fix cycles | `W6 -> W5` and `W8.5 -> W8.4` rejections (technical or functional) |
| `MAX_ACK_REJECTIONS` | 2 | Handoff rejections | Any handoff rejection at any boundary |
| `MAX_SCOPE_EXPANSIONS` | 2 | Scope expansions | The third non-critical expansion opens a new PRD; in `W8`, any scope change returns to `W8.1`, and the third non-critical expansion goes to a new PRD or increment chosen by the stakeholder |
| `MAX_DECISION_REVERSALS` | 2 | Decision reversals | The third reversal without new evidence escalates |
| `MAX_HOTSPOT_COLLISIONS` | 2 | Parallel collisions | Parallel `A5`/`A7` collisions, integration conflicts of parallel stories included (`W5.3`); the third enforces a temporary single owner |
| `MAX_EVIDENCE_ROUNDS` | 2 | Evidence rounds | The third round without new evidence escalates |
| `MAX_SMALL_CHANGE_STORIES` | 3 | Increment size (advisory) | Increment size (`W8`, advisory); when exceeded, `A1` recommends the standard path and the stakeholder decides |

## Counting
- A limit `N` allows `N` cycles of the loop it applies to; the event that would start cycle `N + 1` escalates instead (`limit_reached`). For example, `MAX_REVIEW_CYCLES=2` returns the first two `A8` rejections of a story to the implementer and escalates the third.
- Exception: `MAX_VOTE_ITERATIONS` counts committee iterations, not retries: iteration 3 without unanimity escalates (Readiness committee specifics below), and there is no fourth vote.
- `MAX_SMALL_CHANGE_STORIES` (Increment size) is advisory: exceeding it never escalates by itself; it triggers the `A1` recommendation and a recorded stakeholder decision. It never forces the standard path.
- Limits are read by `tools/workflow_rules.py` from the table above; never restate values elsewhere.

## Escalation
- When a limit is reached, or a retry repeats the same failure after feedback (`repeated_failure=true`), escalate immediately along the chain: implementer -> `A4` -> `A2` -> `A1` -> stakeholder.
- Include the unresolved defect family, why the previous fix did not close the
  obligation and a bounded verification strategy (`core/delivery.md`). Context
  replacement, finding renaming or reslicing never resets the original loop.
  No research budget by tokens, time, messages, probes or tool calls is added.
- `A1` presents a `dissent_summary` with consequences and options. The stakeholder may continue with an explicit `user-risk-override`, which is recorded with the accepted risk.
- Readiness committee specifics: iterations 1-2 without unanimity keep the PRD in `TO REFINE` and return consolidated feedback to `W2`; iteration 3 without unanimity escalates the dissent summary to the stakeholder.
