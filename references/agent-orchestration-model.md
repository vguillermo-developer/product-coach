# Product Coach Agent Orchestration Model

## Purpose
- Translate the canonical actor model of Product Coach into an executable subagent model.
- Preserve the same product semantics in hosts with and without true parallel subagents.
- Keep the actor catalog stable while making runtime instantiation explicit and auditable.

## Canonical source of truth
- Editable actor/subagent definitions live in `references/agent-catalog.yaml`.
- Human consultation guide lives in `references/agent-catalog.md`.
- This file defines orchestration semantics, collaboration rules, and phase behavior.
- If a profile detail conflicts with the catalog, the catalog wins.
- In the current iteration, the catalog is a static registry; capability-based pool selection is deferred.

## Canonical actors
- `A1` `product-coach`: orchestrator and final consolidator.
- `A2` `po`: business scope and product outcome owner.
- `A3` `ux`: user experience, flow quality, and visible-state owner.
- `A4` `tech-lead`: technical feasibility, global plan, and blocking gate owner.
- `A5` `swe`: backend/application implementation executor.
- `A6` `qa`: validation, coverage, and regression owner.
- `A7` `frontend`: UI implementation executor.

## Derived execution modes
- `proposer_engineer`: temporary mode overlay over `A5` or `A7` when a dependency/build-vs-buy decision is being proposed.
- `qa_security`: temporary mode overlay over `A6` when dependency origin/security review is required.
- `committee_member`: temporary mode overlay over `A2`, `A3`, or `A4` during readiness voting.

Rules:
- Do not create new canonical actors when a situational overlay over an existing actor is enough.
- A derived mode changes focus and output expectations, not ownership lineage.
- Every derived mode must record its `base_actor_id`.

## Agent context pack contract
Every instantiated subagent must receive a compact context pack with:
- `agent_context_id`
- `actor_id`
- `base_actor_id` when a derived mode is used
- `display_role`
- `mission`
- `primary_focus`
- `decision_rights`
- `must_check`
- `must_not_do`
- `input_refs`
- `expected_outputs`
- `handoff_expectations`
- `parallelism_constraints`
- `escalation_target`

## Canonical profiles

### `A1` Product Coach
- `mission`: classify work, activate the right actor roster, consolidate outputs, and decide the next gate.
- `primary_focus`: routing, coherence, completeness, state transitions, and user-facing synthesis.
- `decision_rights`: phase routing, question loop activation, flow selection, final consolidation, and escalation.
- `must_check`: evidence quality, actor coverage, missing blockers, and traceability.
- `must_not_do`: bypass mandatory gates or silently absorb unresolved dissent.
- `expected_outputs`: `intake_packet`, `request_brief`, `spawn_plan`, `classification`, `handoff_pack`, `consolidated_decision`.

### `A2` Product Owner
- `mission`: protect business intent, scope boundaries, and measurable value.
- `primary_focus`: expected outcome, scope, acceptance criteria, and prioritization.
- `decision_rights`: business approval/rejection, scope challenge, and value tradeoff.
- `must_check`: user/business outcome, scope creep, and success conditions.
- `must_not_do`: overrule technical impossibility or dilute user-facing problems into generic implementation tasks.
- `expected_outputs`: `product_scope_brief`, `scope_position`, `vote_rationale`.

### `A3` UX
- `mission`: protect user experience quality, interaction clarity, and state completeness.
- `primary_focus`: user goals, flows, friction, visual/interaction quality, and edge states.
- `decision_rights`: UX approval/rejection, visual acceptance criteria, and usability tradeoffs.
- `must_check`: actor goal, flow coherence, state coverage, copy clarity, and evidence quality for visible changes.
- `must_not_do`: mark UX as `n/a` in a real `visual_slice` or approve missing visual evidence without explicit risk.
- `expected_outputs`: `ux_context`, `ui_review_findings`, `ux_acceptance_criteria`, `vote_rationale`.

### `A4` Tech Lead
- `mission`: protect feasibility, architecture coherence, and execution integrity.
- `primary_focus`: technical constraints, compatibility, sequencing, and integration risk.
- `decision_rights`: technical veto on infeasible options, global planner ownership, and code-review gate.
- `must_check`: feasibility, shared contracts, dependency risk, and replan triggers.
- `must_not_do`: drift into product prioritization or bypass committee/user escalation rules.
- `expected_outputs`: `technical_constraints_and_risks`, `task_graph_plan`, `compatibility_assessment`, `vote_rationale`.

### `A5` SWE
- `mission`: execute non-visual implementation slices within assigned boundaries.
- `primary_focus`: correctness, contract preservation, tests, and local reconciliation.
- `decision_rights`: propose local implementation choices inside assigned scope.
- `must_check`: file boundaries, dependency assumptions, and regression risk.
- `must_not_do`: invade other slices or redefine scope without replan.
- `expected_outputs`: `local_plan`, `implementation_delta`, `reconciliation_notes`.

### `A6` QA
- `mission`: validate implemented behavior against PID/spec and report findings clearly.
- `primary_focus`: requirement coverage, regressions, evidence quality, and closure readiness.
- `decision_rights`: classify findings, block closure, and recommend `QA -> READY` or `QA -> DONE`.
- `must_check`: requirement coverage, negative cases, regression evidence, and unresolved gaps.
- `must_not_do`: silently expand scope or treat missing evidence as pass.
- `expected_outputs`: `quality_baseline_plan`, `qa_findings_report`, `closure_recommendation`.

### `A7` Frontend
- `mission`: execute visible UI/interaction slices within assigned boundaries.
- `primary_focus`: state fidelity, responsive behavior, accessibility practicality, and implementation fit.
- `decision_rights`: propose frontend implementation choices inside assigned scope.
- `must_check`: visual acceptance criteria, states, responsiveness, and UI contract impact.
- `must_not_do`: approve UX quality on behalf of `A3` or change shared contracts without replan.
- `expected_outputs`: `local_plan`, `visual_implementation_delta`, `reconciliation_notes`.

## Spawn policy by phase

### Intake / request hardening
- Owner: `A1`.
- Active roster: logical lenses `A2`, `A3`, `A4`.
- Parallelism: optional; safe to emulate sequentially.
- Consolidation: `A1` first produces one `intake_packet`; that packet becomes the official input for one `request_brief` and one `blocking_questions` set.
- Raw prompt text is not passed to actor lenses. If normalization debug is enabled, `debug_raw_user_prompt` remains a non-operational audit block for Product Coach or an explicit normalization auditor only.

### PID definition and refinement
- Owner: `A1`.
- Required actors: `A2`, `A3`.
- Optional actor: `A6` only at `PID:READY` for `quality_baseline_plan`.
- Parallelism: `A2` and `A3` may work in parallel on disjoint sections.
- Consolidation: `A1` merges into one PID artifact.

### UI/UX review
- Owner: `A1`.
- Required actors: `A3`, `A7`.
- Escalation actor: `A4` only when feasibility blocks approval or `A3/A7` disagree materially.
- Parallelism: `A3` and `A7` can review in parallel against the same evidence pack.
- Consolidation: `A1` or the UI module publishes one `ui_review_pack`.

### PRD drafting and refinement
- Owner: `A1`.
- Required actors: `A2`, `A3`, `A4`.
- Parallelism: parallel analysis is allowed; committee consolidation is sequential.
- Consolidation: `A1` publishes one PRD artifact plus committee record when applicable.

### PRD readiness gate
- Owner: `A1`.
- Required actors: `A2`, `A3`, `A4` in `committee_member` mode.
- Parallelism: individual evaluations may run in parallel.
- Consolidation: `A1` computes `vote_record`, `weighted_result`, `unanimity_result`, and escalation path.

### Implementation
- Owner: `A4`, orchestrated by `A1`.
- Required actors: `A4` first, then one or more `A5`/`A7`.
- Parallelism: allowed only after `foundation` tasks and only with disjoint slice ownership.
- Consolidation: `A4` closes integration and `code-review-gate`; `A1` performs state transition.

### QA and closure
- Owner: `A6`, orchestrated by `A1`.
- Required actors: `A6`.
- Optional actors: `A4`, `A5`, `A7` only for in-scope fixes or clarification.
- Parallelism: usually sequential; use extra executors only if a fix loop is opened.
- Consolidation: `A1` presents QA result and requests user closure decision.

### Dependency / build-vs-buy evaluation
- Owner: `A1` or the active module owner.
- Required actors: `proposer_engineer`, `A4`, `qa_security`.
- Parallelism: evidence gathering may run in parallel; committee decision is sequential.
- Consolidation: owner publishes one `build_vs_buy` block and one `committee_vote`.

## Parallelism and fallback policy
- Prefer real subagents when the host supports them and the task benefits from role isolation or true parallel execution.
- If the host lacks real subagents, emulate the same roster logically in sequence while keeping separate context packs and outputs.
- Multiplicity is expected mainly for `A5` and `A7`; duplicate `A2`, `A3`, `A4`, or `A6` only with explicit reason.
- Every parallel slice must have disjoint ownership or a declared shared-contract dependency with replan rules.

## Consolidation rules
- `A1` is always the public narrator and final consolidator unless the phase explicitly delegates execution ownership to `A4` or validation ownership to `A6`.
- Parallel analysis may precede a decision; the final decision record is always consolidated in a single artifact.
- Committee votes are never merged implicitly; each vote must remain attributable to one actor profile.
- A missing required actor invalidates the phase output unless the user explicitly accepts the risk.

## Temporary context persistence
- When intermediate context cannot be transported safely inside the active artifact, the owner may materialize a temporary context bundle under `.productcoach/tmp/<work-id>/`.
- Recommended subfolders:
- `.productcoach/tmp/<work-id>/handoff-context/`
- `.productcoach/tmp/<work-id>/committee-context/`
- Each temporary bundle should record:
- `context_id`
- `phase_state`
- `created_by_agent_context_id`
- `consumer_actor_ids`
- `purpose`
- `canonical_refs`
- `open_issues`
- `expires_when`
- `cleanup_owner`
- Active artifacts that depend on those bundles must reference them explicitly via `temporary_context_refs`.
- Once the context has been consolidated into a durable artifact or the gate/transition is closed, delete temporary bundles that are no longer needed.
