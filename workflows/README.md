---
id: workflows-index
name: Workflows index and routing
kind: workflow-index
status: ready
owner_prd: PRD-product-coach-v4-workflows-handoffs-01
canonical_for: [workflow-index, workflow-names, routing, bootstrap-sequence, handoff-rules, rejection-categories, origin-attribution, execution-modes, session-recovery]
migrated_from:
- references/orchestration-playbook.md#bootstrap-sequence
- references/orchestration-playbook.md#routing-assessment
- references/orchestration-playbook.md#route-matrix
- references/orchestration-playbook.md#actor-resolution
- references/orchestration-playbook.md#handoff-contract
- references/agent-orchestration-model.md#parallelism-and-fallback-policy
- references/prompt-presets.md#shared-mandatory-block
- SKILL.md#orchestration-workflow
- SKILL.md#execution-mode
---

# Workflows

Declarative phase definitions for Product Coach v4. Each workflow file follows
`core/schemas/workflow.v1.yaml`. This index owns the routing table, the bootstrap
sequence, and the shared handoff and rejection rules. The structured `steps` in
each workflow frontmatter are canonical; the body `Steps` table is a readable view
that `tools/check_layout.py` keeps in sync. Agents load only the definition of the
current step. Workflows and steps are presented as `Name (code)`, for example
Freshness check (`W8.3`) (`core/naming.md`, [Names](#names)).

## Index

| ID | Name | File | Owner | Entry | Exit (accepted) |
|---|---|---|---|---|---|
| `W0` | Project Kick-off | `workflows/W0-project-kickoff.md` | Product Coach (`A1`) | No valid project configuration at the entry of `W1` or `W8.1`, or a stakeholder request for a kick-off | Valid `.productcoach/config.yaml` and approved project standard files; the interrupted `W1` or `W8.1` resumes |
| `W1` | Intake & Discovery | `workflows/W1-intake-discovery.md` | Product Coach (`A1`) | Stakeholder input or feedback | `stakeholder_brief` handed to `A2` (or to `W8.1` for an increment candidate) |
| `W2` | Definition & Refinement | `workflows/W2-definition-refinement.md` | Product Owner (`A2`) | Brief from `W1`, or feedback from `W3`/`W4`/`W7` | PRD `TO REFINE` with its PID changes handed to `W3`; a `READY` PID is never edited |
| `W3` | Readiness | `workflows/W3-readiness.md` | Product Coach (`A1`) | PRD `TO REFINE` | PRD `READY` handed to `W4` |
| `W4` | Technical Design & Planning | `workflows/W4-technical-design-planning.md` | Tech Lead (`A4`) | PRD `READY` | Architecture + stories + plan, freshness check, stakeholder go-ahead, handed to `W5` |
| `W5` | Implementation | `workflows/W5-implementation.md` | Tech Lead (`A4`) | Stories + plan + go-ahead | Stories review-approved, parallel stories integrated, PRD `READY -> QA`, handed to `W6` |
| `W6` | Validation | `workflows/W6-validation.md` | QA Engineer (`A6`) | PRD in `QA` | Validation report handed to `W7` |
| `W7` | Review & Acceptance | `workflows/W7-review-acceptance.md` | Product Coach (`A1`) | Validation report | Freshness check, PID changes applied and committed with the PRD, PRD `DONE`, durable decisions recorded, temporary artifacts purged |
| `W8` | Increment | `workflows/W8-increment.md` | Product Coach (`A1`) | Increment candidate | Increment PRD `DONE`, PID changes applied and committed with the PRD, temporary artifacts purged |

The project configuration is mandatory: `W1` and `W8.1` start only with a valid
`.productcoach/config.yaml` (`tools/project_config.py entry`); otherwise `A1`
routes to `W0` (`create` mode when missing, `edit` mode when invalid).

## Names
Every workflow and step has a display name (`name` in the workflow frontmatter;
entries sharing a `step_id` share it). Present them as `Name (code)`.

| Workflow | Steps |
|---|---|
| Project Kick-off (`W0`) | Configuration check (`W0.1`), Path choice (`W0.2`), Models (`W0.3`), Technology and standards (`W0.4`), Review and approval (`W0.5`), Write and validate (`W0.6`) |
| Intake & Discovery (`W1`) | Input normalization (`W1.1`), Clarification and brief (`W1.2`), Brief gate (`W1.3`) |
| Definition & Refinement (`W2`) | UI/UX diagnosis (`W2.1`), PID definition (`W2.2`), PRD draft (`W2.3`), Refinement review (`W2.4`), PRD consolidation (`W2.5`) |
| Readiness (`W3`) | Committee vote (`W3.1`), Vote consolidation (`W3.2`), Readiness record (`W3.3`) |
| Technical Design & Planning (`W4`) | Architecture design (`W4.1`), Dependency evaluation (`W4.2`), UI/UX pre-review (`W4.3`), Story plan (`W4.4`), Story files (`W4.5`), Freshness and go-ahead (`W4.6`) |
| Implementation (`W5`) | Story implementation (`W5.1`), Story review (`W5.2`), Integration and review (`W5.3`), QA transition (`W5.4`) |
| Validation (`W6`) | Technical validation (`W6.1`), UI/UX post-review (`W6.2`), Functional validation (`W6.3`), Validation report (`W6.4`) |
| Review & Acceptance (`W7`) | Stakeholder acceptance (`W7.1`), Freshness and PID changes (`W7.2`), PRD closure (`W7.3`), Closure report and cleanup (`W7.4`) |
| Increment (`W8`) | Definition (`W8.1`), Simplified readiness (`W8.2`), Freshness check (`W8.3`), Implementation (`W8.4`), Validation (`W8.5`), Closure (`W8.6`) |

Agent and overlay names: `agents/INDEX.md`; limit names: `core/limits.md`.

## Bootstrap sequence
Once per session, before the first bootstrap, `A1` lists the open work items from
their progress files and offers to resume them (Session recovery below).

Before `W1` starts, `A1` checks the project configuration
(`tools/project_config.py entry W1`); without a valid configuration, `A1` routes
to Project Kick-off (`W0`) and the input waits until `W0` ends.

Runs once per stakeholder input, before any routing. Rules live in
`core/invariants.md` (Input normalization, Anti-hallucination); this is only the order.

1. Resolve normalization settings (`input_normalization_enabled`,
   `input_normalization_debug`) and record them in `settings_effective`.
2. If normalization is enabled, `A1` runs `skills/normalize-input` (`W1.1`) over the
   current stakeholder input and explicitly supplied context. The `intake_packet`
   becomes the official input for every following step; the raw prompt is never
   passed on.
3. If normalization is disabled, report `normalization_status=disabled` and treat
   the run as the exceptional debug path.
4. Warn once about deprecated v3 operational artifacts and ignore them for routing
   (`core/operational-artifacts.md`, v3 deprecations).
5. Discover context and evidence from docs/code using the official input
   (`core/document-model.md`, context discovery) and build the evidence map
   (`source -> key fact -> confidence`).
6. `A1` builds or refreshes the `stakeholder_brief` (`W1.2`): completeness score,
   scope freeze, `visual_slice` detection, and question rounds when needed.
7. `A1` classifies the item with the routing table below (`W1.3`). Below the
   confidence threshold in `core/invariants.md`, ask first; otherwise state why the
   evidence made the decision safe.
8. Resolve the roster of the target workflow from its `Roster and parallelism`
   section and hand off with a `handoff` record.

Normalization is a bootstrap step, not a routing-table entry. The `intake_packet`
stays route-neutral; routing assessments (`visual_slice`, `ux_impact_assessment`,
classification label, roster) are derived by `A1` after normalization and live
outside the packet.

## Routing table
`A1` assigns exactly one classification label per item after the bootstrap
sequence, then enters the mapped workflow step. The label is runtime state, not a
document state.

| Classification label | Typical evidence | Workflow · entry step | Notes |
|---|---|---|---|
| `blocked-needs-clarification` | Terse or incomplete input, missing core fields, contradictions, confidence below threshold | `W1` · `W1.2` | Stay in the question loop; no handoff to other agents |
| `needs-pid` | Canonical requirements must be created or updated; UI problem framed as user friction | `W2` · `W2.2` | Visual slices pass `W2.1` first |
| `needs-prd` | Change to document and no PRD yet (including UI ready for solutioning) | `W2` · `W2.3` | Visual slices pass `W2.1` first |
| `needs-refinement` | PRD in `DRAFT`, `TO REFINE`, or `READY` needs quality or scope work | `W2` · `W2.4` | Complete PRDs move on to `W3` (`W3.1`); substantial rework of a `READY` PRD returns it to `TO REFINE` |
| `ready-for-implementation` | PRD `READY` and an explicit, unambiguous request to implement | `W4` · `W4.1` | `W5` starts only after the go-ahead in `W4.6` |
| `in-qa-fix` | PRD in `QA` with validation pending or in-scope findings | `W6` · `W6.1` | Fixes loop through `W5`; a bounded authorized blocking standard delta uses `W4`; substantial/unrelated scope uses `W2`/`W1` |
| `ready-to-close` | PRD in `QA` with a passed validation report | `W7` · `W7.1` | Closure needs explicit stakeholder acceptance |
| `kickoff-request` | The stakeholder asks for a kick-off or a change of the project configuration (models, engineering standards, project technology, decisions, or notes) | `W0` · `W0.1` | `edit` mode when a configuration exists; `A1` shows the effective configuration with sources and asks only about changes |
| `increment-candidate` | One bounded functional increment or adjustment that may fit the Increment path | `W8` · `W8.1` | `W1` only detects the candidate; in `W8.1`, `A4` checks eligibility, `A1` recommends, and the stakeholder decides the path |

Rules:
- A `visual_slice` always routes its visual portion through `skills/review-ui-ux`
  at the step listed in the target workflow (`W2.1`, `W4.3`, `W6.2`, `W8.1`, `W8.5`).
- A `READY` PRD may stay idle until an explicit implementation request
  (`core/invariants.md`, Implementation confirmation).
- Stakeholder feedback after delivery enters through `W7`, where `A1` classifies
  it; it is not re-classified from scratch. A rejection of a closed increment
  opens a new increment (or PRD) with `corrects` and the `correction_class` confirmed by
  the stakeholder through `W1`.
- When a classification is ambiguous between `increment-candidate` and a
  standard label, `A1` presents both paths and the stakeholder decides.

## Shared rules

### Steps, modes, and write scope
- Every step declares `required_mode` (`ask` | `plan` | `agent`) and, for `agent`,
  a `write_scope` (`docs` | `tmp` | `code` | `integration` | `config`); see
  `core/modes.md`. `-` means no product or code write. `integration` belongs to
  the Tech Lead (`A4`) only; `config` covers the project configuration and is
  the scope of every `agent` step of `W0`.
- Agents switch modes autonomously; execution permissions and approvals belong to
  the harness. A step never works outside its `required_mode` and `write_scope`.
- If the harness blocks an action, the agent stops that action, records it, does
  not retry it through another tool, and escalates through the chain to `A1`.
- Operational writes (telemetry events, handoff records, temporary context) are
  allowed in any step and mode. If blocked, they travel as `pending_events` in the
  handoff and the next step that can write persists them; a handoff with
  `pending_events` is not complete until they are persisted (`HO-006`).
- Every step execution emits telemetry through `skills/record-telemetry`.
- The stakeholder go-ahead before `W5` (`W4.6`) and in `W8.2` is a product decision
  collected by `A1` (`stakeholder_decision: go_ahead`) or a per-PRD
  pre-authorization recorded in the PRD. It is not an execution permission.
- Git policy (`core/document-model.md`): the only commit to the stakeholder's
  branches without a stakeholder authorization is the closure commit of `A2`
  (PID and closed PRD only). Any other commit there needs
  `stakeholder_decision: commit_authorization`; implemented code otherwise stays
  uncommitted in the main working tree. Exception, operational and local: in
  `W5`, each parallel story is committed by its implementer on its own temporary
  branch `pc/<work-id>/<story-id>` inside its worktree (never pushed), and `A4`
  creates the temporary base branch `pc/<work-id>/base`; `A4` integrates the
  stories as uncommitted changes and removes these branches and worktrees
  (`workflows/W5-implementation.md`, Git policy).

### PID freshness
- Every PRD is pinned to a PID commit (`pid_ref`) and carries its `PID changes`
  (`core/document-model.md`). `skills/check-pid-freshness` runs before the
  go-ahead for `W5` (Freshness and go-ahead (`W4.6`)), before the PID changes
  are applied in Review & Acceptance (Freshness and PID changes (`W7.2`)), and in
  Increment (`W8.3`, `W8.6`).
- A conflict before implementation returns the PRD to `W2` (`READY -> TO REFINE`);
  a conflict at closure keeps the code and returns the PRD to `W2`
  (`QA -> TO REFINE`). Increments return to `W8.1` instead. Deterministic routing:
  `freshness_outcome` in `tools/workflow_rules.py`.
- No step edits a `READY` PID outside `W7.2` and `W8.6`
  (`tools/check_layout.py`).

### Session recovery
- Each open work item has one progress file,
  `.productcoach/tmp/<work-id>/progress.md` (`core/schemas/progress.v1.yaml`,
  `core/operational-artifacts.md`).
- The actor that completes a step or a handoff updates it at every step end and
  handoff: current and last completed step (`Name (code)`), open handoffs,
  active artifacts (stories, worktrees, pending events), pending stakeholder
  decisions, and the next action.
- At session start, `A1` lists the open work items and offers to resume them; a
  resumed session starts at the recorded step and never repeats completed steps
  (`resume_point` in `tools/workflow_rules.py`).

### UI/UX review
- UI/UX review is a skill (`skills/review-ui-ux`), never a workflow. It runs in
  `W2` (diagnosis/proposal), `W4` (pre-implementation review), and `W6`
  (post-implementation review) whenever a `visual_slice` exists, and at the
  equivalent `W8` steps.
- Post-implementation review is a visual-readiness gate, not an authorization for
  automated browser/E2E validation (`core/invariants.md`).

### Escalation chain
- Development-team questions escalate `A5`/`A7` -> `A4` -> `A2` -> `A1` ->
  stakeholder. Only `A1` talks to the stakeholder.
- When a limit is reached or a failure repeats after feedback, follow
  `core/limits.md` (Escalation).

### Roles and executions (all workflows)
- A role (`A1`..`A8` and overlays) is a responsibility with decision rights, not a
  mandatory agent instance (`RED-006`). Execution modes:

| `execution_mode` | Meaning | Independent |
|---|---|---|
| `subagent` | A separate context started through the harness; an assigned A8 review context may be resumed | Yes, when producer-separated |
| `sequential_pack` | Same session, role switched with a separate context pack | No |
| `shared_context` | The role is performed by the agent that already holds the context (for example the Tech Lead (`A4`) implementing a small story) | No |

- Independence is required only for Code Reviewer (`A8`) reviews and QA Engineer
  (`A6`) validation. A8 starts separate from all producers and retains review
  context across retries/stories; real parallel families share one review index.
  A6 retains its fresh independent validation policy. Any other role may share a context
  with another role; each role still produces its own attributable output (vote,
  review, story, report).
- `A1` chooses the simplest mode that meets these rules, and a `subagent` when
  real parallelism or context isolation brings a clear benefit (for example
  parallel stories, or a context that would otherwise grow too large).
- When the harness cannot provide required producer isolation,
  the run continues, the step records `independence: not_achieved`, and `A1`
  informs the stakeholder once per session (`RED-007`).
- Every step records `execution_mode` and `independence` (`achieved` |
  `not_achieved` | `not_required`) in telemetry (`skills/record-telemetry`);
  deterministic outcome: `independence_outcome` in `tools/workflow_rules.py`.
- Joint slicing, bounded scope amendments, durable pending work and impact-based
  verification are defined in `core/delivery.md`. Newly adopted plans use
  planning_version=2; reading old work does not migrate it. Stable context and
  evidence travel by reference with a delta, not repeated complete histories.
- No risk classes or intensity levels: the light path is Increment (`W8`).

### Roster and parallelism (all workflows)
- Multiplicity is expected mainly for `A5` and `A7`; duplicate `A2`, `A3`, `A4`,
  or `A6` only with an explicit reason.
- Parallel stories run in their own git worktrees and temporary branches, and
  the Tech Lead (`A4`) integrates them (`workflows/W5-implementation.md`, Git
  policy).
- Every parallel slice has disjoint ownership, or a declared shared-contract
  dependency with replan rules.
- Parallel analysis is consolidated into one artifact; votes stay attributable;
  a missing required actor invalidates the phase output unless the stakeholder
  accepts the risk (`core/invariants.md`, Decisions).

### Handoff rules
Contract: `core/schemas/handoff.v1.yaml` (rules `HO-001`..`HO-005`). Deterministic
checks: `tools/workflow_rules.py`.
- Every workflow boundary uses one structured `handoff` record: sender, receiver,
  payload refs, expected outputs, attempt, and an explicit receiver result
  (`accepted` | `rejected`). In-workflow boundaries (for example implementer ->
  `A8` in `W5`) use the same record with `from_workflow = to_workflow`.
- Accepted work goes to a workflow in the sender workflow's `accept_targets`;
  rejected work returns to a workflow in the receiver workflow's `reject_targets`.
- The receiver explicitly accepts or rejects any `temporary_context_refs`
  (`core/operational-artifacts.md`).
- On retry, `attempt` grows by one and the sender declares how the new attempt
  differs (`change_rationale`, required when `attempt > 1`).
- Blocked operational writes travel in `pending_events` (see Steps, modes, and
  write scope).

### Rejection feedback
Contract: `core/schemas/rejection_feedback.v1.yaml` (rules `RF-001`..`RF-004`).
- A rejection is invalid without `rejection_feedback`, which includes
  `failed_criteria`, `evidence`, `required_change`, `prior_attempts`,
  `rejection_category`, `detected_in_step`, `suspected_origin_step`, and
  `self_check_result`.
- Before asking for a fix that may cross scope, A2/A4 classify and recommend
  disposition; A1 obtains the stakeholder's extension/risk decision. New tests
  alone do not create new requirements. Bounded blocking standard amendments
  replan through W4.4..W4.6; W8 retains ordinary redefinition.
- A rejection without valid feedback is itself rejected by the orchestrator and
  counts as `handoff_incomplete` for the rejecting step.
- `prior_attempts` lists every earlier attempt of the same loop, so the next
  attempt does not repeat them.

### Repeated failure and loops
- A loop is the sequence of attempts over one boundary (sender step and actor to
  receiver step and actor) for one work unit (for example one story in
  `W5.1 -> W5.2`, or the PRD in `W2 -> W3`).
- `repeated_failure=true` when a new rejection in the same loop has the same
  `rejection_category` and overlapping `failed_criteria` as a previous one. The
  loop escalates immediately, before its limit.
- Diagnose the unresolved family and why the prior fix was insufficient, with a
  bounded positive/negative strategy. Reassignment, finding renaming or reslicing
  does not reset the original loop; genuinely different unblocking work is linked
  and keeps its own loop rather than duplicating the same rejection.
- Otherwise a loop allows as many rejection-and-retry cycles as its limit in
  `core/limits.md`; the next rejection escalates instead of retrying
  (`limit_reached`). Example: with `MAX_REVIEW_CYCLES=2`, the first two `A8`
  rejections of a story return to the implementer and the third escalates to
  `A4`. `MAX_VOTE_ITERATIONS` counts iterations instead: the third failed vote
  escalates (`core/limits.md`, Counting).
- Escalation starts at the agent whose output keeps failing: an actor of the
  effective origin step (origin attribution rules), or the workflow owner for a
  workflow-level origin. It then follows each agent's `escalation_target`
  (implementer -> `A4` -> `A2` -> `A1` -> stakeholder; `A3`, `A6` -> `A1`; `A8` ->
  `A4`). `A1` presents a
  `dissent_summary` with options, including `user-risk-override`
  (`core/limits.md`, Escalation).
- `A1` may reclassify a `repeated_failure` it judges a false positive
  (`R-WF-001`); the reclassification is recorded as `attribution_reclassified`.

### Rejection categories
Canonical location. Closed vocabulary; each category has a default origin step,
used for escape attribution when `suspected_origin_step` is not overridden with
evidence.

| Category | Default origin step |
|---|---|
| `brief_gap` | `W1` |
| `requirement_gap` | `W2` |
| `acceptance_criteria_gap` | `W2` |
| `scope_mismatch` | `W2` |
| `ux_gap` | `W2` |
| `feasibility_issue` | `W2` |
| `architecture_issue` | `W4` |
| `standards_violation` | `W5` |
| `code_defect` | `W5` |
| `test_gap` | `W5` |
| `regression` | `W5` |
| `handoff_incomplete` | Sender step of the rejected handoff |
| `evidence_missing` | Sender step of the rejected handoff |
| `other` | Requires a free-text description; none by default |

- A high `other` rate triggers a vocabulary review in a future PRD.

### Origin attribution rules
Canonical location.
- `suspected_origin_step` is a diagnostic tool, not a way to deflect
  responsibility.
- Before attributing a problem to an earlier step, the detecting agent first
  questions its own step: it rules out its own misreading, missing context, or
  incorrect execution, and records that self-check (`self_check_result`).
- Attribution to an earlier step requires evidence pointing to that step's
  output. Without that evidence, the origin is the current step.
- `A1` may reclassify an attribution during consolidation; reclassifications are
  recorded in telemetry.
- Escapes (problems inherited from an earlier step) are recorded by the agent that
  detects them, following these rules.

## Migrated from v3
- Bootstrap sequence and routing assessment: Bootstrap sequence above.
- Route matrix rows and classification labels: Routing table above; per-row
  mapping in each workflow's `Migrated from v3` section.
- The v3 cost-mode routing, risk scoring, and pre-documented small-path row are
  removed; increments route to `W8` (`increment-candidate`).
- Execution order of the v3 kernel (normalize -> UI/UX -> PID -> PRD -> refine ->
  implement -> QA/fix -> close): `W1.1` -> `W2.1` -> `W2.2` -> `W2.3` -> `W2.4` ->
  `W4`/`W5` -> `W6` -> `W7`.
- Preset id mapping: `intake-normalization` -> `W1.1`; `request-hardening` ->
  `W1.2`; `ui-ux-review` -> `W2.1`/`W4.3`/`W6.2`; `pid-maintain` -> `W2.2`/`W7.2`;
  `prd-create-draft` -> `W2.3`; `prd-refine` -> `W2.4`/`W2.5`; `prd-ready-gate` ->
  `W3.1`/`W3.2`; `prd-implement-ready-standard` -> `W4.4`/`W5.1`; `prd-qa-fix` ->
  `W6.1`/`W6.4` with fixes in `W5.1`; `prd-close-done` -> `W7.1`..`W7.4`. The v3
  small-path implementation preset is removed and replaced by `W8`.
