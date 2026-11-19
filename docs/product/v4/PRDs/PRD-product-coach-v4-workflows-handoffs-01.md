# PRD - Product Coach v4 Workflows and Handoffs (01)

## Metadata
- id: `PRD-product-coach-v4-workflows-handoffs-01`
- slug: `product-coach-v4-workflows-handoffs`
- sequence: `01`
- state: `READY`
- owner: `product-coach`
- date: `2026-11-19`
- pid_baseline_from: `docs/product/v4/PID.md@2026-11-19-ready`
- pid_baseline_to: `docs/product/v4/PID.md@2026-11-19-ready` (no PID change expected)
- coverage_delta: `partial` (`FR-006..FR-009`, `FR-013`, `FR-015..FR-023`, `FR-030..FR-035`, `DD-003`, `DD-007`, `DD-008`, `DD-011`)
- depends_on: `PRD-product-coach-v4-agent-roster-01`

## Summary
Define workflows `W1..W8` as declarative files (`workflows/<Wn>-<slug>.md`), together
with the shared contracts that connect them: `stakeholder_brief`, `handoff`,
`rejection_feedback`, `story`, and `change_brief`, plus the anti-loop limits and the
escalation chain. This replaces the v3 route matrix, prompt presets, and
delivery-governance policy.

## Change goal
- Every phase has an explicit owner, entry and exit criteria, gate, and rejection
  target.
- Every boundary is a structured handoff with explicit accept or reject.
- Every rejection carries feedback that changes the next attempt.
- Small changes have their own path (`W8`) with post-delivery documentation.

## Current gap
- v3 routing is a single route matrix plus presets tied to `lite`/`full`.
- Rejections do not require structured feedback, and repeated failures are not
  detected.
- Stories, the stakeholder go-ahead before implementation, and dual validation
  (technical + functional) do not exist as explicit steps.

## Scope included
### Workflow file frontmatter (`workflow.v1`)
Required keys: `id`, `name`, `owner`, `participants`, `entry_criteria`,
`exit_criteria`, `steps` (each with `step_id`, `actor`, `skill`, `required_mode`,
`write_scope`, `inputs`, `outputs`), `gate`, `on_accept`, `on_reject`,
`limits`, `telemetry_events`.

### Workflows
| ID | Steps (actor · skill · mode) | Gate | On accept | On reject |
|---|---|---|---|---|
| `W1` Intake & Discovery | `A1` · `normalize-input` · ask → `A1` · `clarify-and-brief` · ask | `brief_completeness_score >= 0.85`, no critical unknowns, scope frozen | `stakeholder_brief` → `W2` (or `W8` if eligible) | Next question round (`MAX_QUESTION_ROUNDS`) |
| `W2` Definition & Refinement | `A2` · `maintain-pid`/`write-prd` · agent(docs); `A3` · `review-ui-ux` · plan (visual); `A4` · `refine-prd` · plan (feasibility) | PRD complete per `core/document-model.md` | PRD `TO REFINE` → `W3` | `W1` with feedback (`brief_gap`) |
| `W3` Readiness | `A2`, `A3`, `A4` as `committee_member` · `vote-readiness` · plan | Unanimity (weights `PO=1`, `UX=1`, `TL=2` recorded) | PRD `READY` → `W4` | `W2` with consolidated feedback (`MAX_VOTE_ITERATIONS`) |
| `W4` Technical Design & Planning | `A4` · `design-architecture` · plan → `evaluate-dependency` (conditional) → `decompose-stories` · plan, then `agent(tmp)` to persist | Stories have verifiable AC, the plan declares parallelism, and `standards_effective` is recorded | Plan summary → `A1` collects the stakeholder go-ahead → `W5` | `W2` with feedback; PRD `READY -> TO REFINE` |
| `W5` Implementation | `A5*`/`A7*` · `implement-story` · agent(code); `A8` · `review-code` · plan (per story, then integrated) | All stories approved by `A8`, plus the integrated review | PRD `READY -> QA` → `W6` | Story → implementer with feedback (`MAX_REVIEW_CYCLES`); blocking issue → `W4` replan (`MAX_REPLAN_CYCLES`) |
| `W6` Validation | `A6` · `validate-technical` · agent(tmp); `A2` · `validate-functional` · plan; `A3` · `review-ui-ux` post-review (visual) | Both validations pass | Validation report → `W7` | `W5` with feedback (`MAX_QA_FIX_CYCLES`) |
| `W7` Review & Acceptance | `A1` · present · ask; `A2` · `maintain-pid` (sync) · agent(docs) | Explicit stakeholder acceptance | PRD `DONE`, PID synced, tmp purged | `A1` classifies the feedback: definition → `W2`, defect → `W5`, new scope → new PRD via `W1` |
| `W8` Small Change | `W8.1` `A1`+`A4` eligibility · ask/plan → `W8.2` `A4` stories · plan, `A5`/`A7` · agent(code), `A8` · plan → `W8.3` `A6` + `A2` → `W8.4` `A1` · ask → `W8.5` `A2` · `document-change` · agent(docs) | Mandatory eligibility; documentation done | Change closed with `documentation_status=done` | Promotion to `W2` (hard criteria or second scope expansion); size > `MAX_SMALL_CHANGE_STORIES` → recommendation and stakeholder decision |

- UI/UX review is a skill invoked in `W2`, `W4` (pre-review), and `W6` (post-review)
  for visual slices, never a separate workflow.
- Stakeholder go-ahead before `W5` is a product decision recorded as a
  `stakeholder_decision` (`go_ahead`, `work_id`). It is not an execution permission;
  permissions are managed by the harness. Per-PRD pre-authorization is a field in
  the PRD metadata.

### Shared contracts (`core/schemas/`)
- `stakeholder_brief.v1`: `brief_id`, `intake_packet_id`, `problem`, `desired_outcome`,
  `actors`, `scope_in`, `scope_out`, `acceptance_hints`, `constraints`,
  `visual_slice`, `open_risks`, `assumptions_accepted_by_stakeholder`,
  `brief_completeness_score`, `scope_freeze_status`.
- `handoff.v1`: `handoff_id`, `trace_id`, `from_workflow`, `to_workflow`, `sender`,
  `receiver`, `payload_refs`, `expected_outputs`, `attempt`, `change_rationale`
  (required when `attempt > 1`), `pending_events` (see interaction-modes PRD),
  `result` (`accepted` | `rejected`), `rejection_feedback` (required if
  `rejected`).
- `rejection_feedback.v1`: `failed_criteria[]` (ids of AC, rules, or standards),
  `evidence[]`, `required_change`, `prior_attempts[]`, `rejection_category`
  (closed vocabulary in the PID), `suspected_origin_step`, `self_check_result`.
- `story.v1`: `story_id`, `prd_ref`, `requirement_refs[]`, `description`,
  `owner_role` (`A5` | `A7`), `boundaries[]`, `depends_on[]`, `parallel_group`,
  `standards_refs[]`, `acceptance_criteria[]` (technical, verifiable by `A6`),
  `status` (runtime only).
- `change_brief.v1`: `change_id`, `intent`, `acceptance_criteria[]`,
  `eligibility{criterion: pass|fail}`, `estimated_stories`,
  `stakeholder_path_decision`, `documentation_target`, `documentation_status`.

### Rejection and retry rules
- A rejection without a valid `rejection_feedback` is itself rejected by the
  orchestrator and counts as `handoff_incomplete` for the rejecting step.
- `repeated_failure=true` when a new rejection in the same loop has the same
  `rejection_category` and overlapping `failed_criteria` as a previous one. The
  loop escalates immediately.
- Origin attribution follows the PID rules: self-check first, and evidence is
  required to blame an earlier step.

### Escalation
- When a limit is reached or `repeated_failure=true`: implementer → `A4` → `A2` →
  `A1` → stakeholder. `A1` presents a `dissent_summary` with options, including
  `user-risk-override`.

### Limits (`core/limits.md`)
Single source for all limits in the PID table, including `MAX_REVIEW_CYCLES=2`
(per story review and per integrated review) and `MAX_SMALL_CHANGE_STORIES=3`
(advisory).

## Scope excluded
- Mode-switching mechanics (`PRD-...-interaction-modes-01`).
- Telemetry storage and report (`PRD-...-observability-01`).
- Content of the engineering standards (`PRD-...-engineering-standards-01`).

## Requirements
- `WF-001` `W1..W8` exist as workflow files that validate against `workflow.v1`.
- `WF-002` Each step declares actor, skill, `required_mode`, and `write_scope`.
- `WF-003` Every workflow boundary produces a `handoff.v1` with an explicit result.
- `WF-004` Rejections without valid `rejection_feedback` are invalid.
- `WF-005` Retries include `change_rationale`; repeated failures escalate
  immediately.
- `WF-006` `W3` either sets `READY` or returns consolidated feedback to `W2`.
- `WF-007` `W4` produces architecture, `story.v1` files under
  `.productcoach/tmp/<work-id>/stories/`, an execution plan with parallel groups,
  and `standards_effective`.
- `WF-008` `W5` starts only after a recorded stakeholder go-ahead or a per-PRD
  pre-authorization.
- `WF-009` `W5` allows parallel implementers only across disjoint `boundaries`.
- `WF-010` `A8` reviews every story and performs one integrated review before
  `READY -> QA`.
- `WF-011` `W6` requires both technical (`A6`) and functional (`A2`) pass.
- `WF-012` `W7` classifies stakeholder feedback and routes it as specified.
- `WF-013` `W8` implements eligibility, promotion, the advisory size limit, and
  documentation targets exactly as in the PID.
- `WF-014` Stories, change briefs, and other tmp artifacts are purged after `W7`
  acceptance or `W8.5` completion.
- `WF-015` v3 route matrix, prompt presets, and delivery-governance policy are
  removed after migration.

## Acceptance criteria
- `AC-WF-001` Eight workflow files and five schemas exist and validate.
- `AC-WF-002` A walkthrough of each workflow, including at least one rejection
  path, shows a valid handoff and feedback at every boundary.
- `AC-WF-003` A scripted scenario with a repeated failure escalates before the
  loop limit.
- `AC-WF-004` A `W8` scenario covers each documentation target: amendment to an
  open PRD, a new increment PRD, and a PID update.
- `AC-WF-005` A `W8` scenario exceeding 3 stories shows the recommendation and
  respects both stakeholder choices.
- `AC-WF-006` No workflow file references `lite`, `full`, or Change Contract.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: W1..W8, schemas and rejection rules match the PID; all questions resolved
- `UX` (weight 1): approve: visual review checkpoints in W2/W4/W6 and W8 visual eligibility defined
- `Tech Lead` (weight 2): approve: contracts are implementable; the repeated_failure heuristic is covered by R-WF-001
- weighted_result: `4/4`
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- note: committee emulated sequentially by a single model under the v3 process (bootstrap); stakeholder go-ahead is still required before implementation

## Risks
- `R-WF-001` The overlap heuristic for `repeated_failure` produces false positives.
  Mitigation: `A1` can reclassify, and reclassifications are tracked in telemetry.
- `R-WF-002` Large workflow files increase load. Mitigation: agents load only the
  current step definition.

## References and traceability
- PID: Workflows, Small change workflow, Handoff contract, Anti-loop limits,
  Technical stories; `FR-006..FR-023`, `FR-030..FR-035`.

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-WF-001` Does `W1` route directly to `W8`, or does `W8.1` re-run eligibility from
  the brief? Resolved: `W1` detects candidates, and `W8.1` decides.
- `Q-WF-002` Should committee weights still be recorded when unanimity is
  required? Resolved: yes, for analysis only.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-workflows-handoffs-01`
