# Product Coach Orchestration Playbook

## Single entrypoint policy
- `$product-coach` is the only public entrypoint for this product skillset.
- Specialist behavior is implemented through local internal modules selected by routing logic.
- Route direct specialist requests through Product Coach classification and evidence checks before handoff.
- Internal modules are resolved by local file path under `internal-skills/`, not by public skill registry lookup.

## Canonical document model
- `PID`: canonical current specification of the area (`what`, not `how`).
- `PRD`: single historical change document type.
- PRD states: `DRAFT`, `TO REFINE` (optional), `READY`, `QA`, `DONE`.
- `DONE` PRDs are immutable except editorial errata.
- Future changes over a `DONE` scope require a new PRD.

## PRD state transitions (enforced)
- `DRAFT -> TO REFINE` (optional)
- `DRAFT -> READY`
- `TO REFINE -> READY`
- `READY -> QA` (automatic when implementation of the PRD is completed)
- `QA -> READY` (if QA requests in-scope fixes)
- `QA -> DONE` (scope closed)
- `READY -> DRAFT/TO REFINE` only if pre-implementation scope changes substantially

## Interaction mode policy (v2)
- Runtime mode is `interactive` only.
- `automatic` mode is out of scope and must not be activated or routed.
- If requested, respond with controlled rejection and request a dedicated future PID/PRD.

## Hybrid execution strategy (`lite` / `full`)
- `full`: PRD lifecycle with full specification.
- `lite`: Change Contract lifecycle without full PRD.
- `lite` is reduced documentation, not reduced validation.
- Default flow selection:
- `lite` when `R <= 4`, no structural trigger, and `lite` eligibility checks pass.
- `full` when `R >= 5`.
- If `lite` eligibility fails, stay in clarification state; do not hand off to implementation yet.
- Structural triggers that force `full` even with `R <= 4`:
- states/transitions change,
- API/data/permissions contract change,
- high coupling or multi-module cross-impact,
- real parallel work expected,
- high rollback cost.
- unresolved acceptance criteria after clarification rounds,
- repeated scope expansion on the same item (`MAX_SCOPE_EXPANSIONS` reached).

## Request hardening gate (mandatory before route handoff)
- Treat first ask as draft intent.
- Build `request_brief` with core fields:
- business outcome,
- user/system outcome,
- in-scope/out-of-scope,
- acceptance criteria,
- constraints/non-goals,
- affected areas/dependencies assumptions.
- If visible UI is affected, extend the brief with:
- `visual_slice=true`,
- affected screen/flow,
- viewport/device context,
- visible states affected,
- available visual evidence.
- Compute and report `brief_completeness_score` (`0..1`).
- If `brief_completeness_score < 0.85` or any critical unknown remains, ask clarification questions before routing.
- For terse asks (missing >=2 core fields), enforce at least one clarification round before any specialist handoff.
- Track `scope_freeze_status`:
- `draft` while scope is still evolving through micro-requests,
- `frozen` only when user confirms scope or asks explicit assumption-based implementation.
- `lite` eligibility checks (all required):
- `brief_completeness_score >= 0.85`,
- `scope_freeze_status=frozen` or explicit user instruction to proceed with assumptions,
- Change Contract triad validation present (`PO`, `UX`, `Tech Lead`) plus `user_approval=approved`.

## Visual slice routing policy
- Detect `visual_slice` whenever the change affects any user-visible surface or user interaction.
- Split mixed changes into:
- `visual_slice`
- `non_visual_slice`
- Route every `visual_slice` through `$analizar-ui-ux` before PRD, Change Contract, or implementation handoff.
- `ui-problem-framed` may feed PID maintenance when the output still frames the issue as product/problem definition.
- Require `post-implementation-review` from `$analizar-ui-ux` before QA for every implemented `visual_slice`.
- `Senior Frontend Developer` inside `$analizar-ui-ux` is advisory; `Tech Lead` keeps blocking prerogative.

## Committee gate policy for `PRD:READY`
- Committee members: `PO`, `UX`, `Tech Lead`.
- Vote weights: `PO=1`, `UX=1`, `Tech Lead=2`.
- Default gate rule: unanimity.
- `MAX_VOTE_ITERATIONS=3`:
- iterations 1-2 without unanimity: stay in `TO REFINE`, ask user blocking question.
- iteration 3 without unanimity: escalate dissent and consequences to user.
- If user accepts consequences, continue via `user-risk-override` and register risk.

## Anti-loop operational limits
- `MAX_VOTE_ITERATIONS=3`
- `MAX_REPLAN_CYCLES=3`
- `MAX_QA_FIX_CYCLES=3`
- `MAX_ACK_REJECTIONS=2`
- `MAX_QUESTION_ROUNDS=4`
- `MAX_SCOPE_EXPANSIONS=2`
- `MAX_DECISION_REVERSALS=2`
- `MAX_HOTSPOT_COLLISIONS=2`
- `MAX_EVIDENCE_ROUNDS=2`
- Reversal protocol:
- any reversal requires `decision-supersedes` with `supersedes_decision_id`, `new_evidence_refs`, `impact_assessment`.
- third reversal attempt without incremental evidence escalates to user and freezes further reversal attempts in that iteration.

## Naming conventions
- PID: `PID.md` per area.
- PRD folder: `PRDs/` (single folder for all PRD changes).
- PRD file: `PRD-<slug>-01.md`.
- `-01/-02/...` = sequence by slug (groups related PRDs lexicographically).
- PRD state is metadata, never file-name suffix.

## Route matrix (intent + state -> prompt preset + internal module file)
- `incomplete/terse request` + missing core fields -> `request-hardening` -> no specialist handoff (stay in Product Coach question loop)
- `visible ui or interaction issue` + any state -> `ui-ux-review` -> `internal-skills/analizar-ui-ux/SKILL.md`
- `ui-problem-framed` + PID missing/exists -> `pid-maintain` -> `internal-skills/definir-pid/SKILL.md`
- `ui-ready-for-solutioning` + no PRD yet -> `prd-create-draft` -> `internal-skills/definir-prd/SKILL.md`
- `ui-ready-for-solutioning` + `DRAFT/TO REFINE/READY` -> `prd-refine` -> `internal-skills/refinar-pid-prd/SKILL.md` or `internal-skills/definir-prd/SKILL.md`
- `ui-ready-for-visual-implementation` + implementation requested -> `prd-implement-ready-standard` or `change-contract-implement-lite` -> `internal-skills/implementar-prd/SKILL.md`
- `implemented visual slice pending QA` + any implementation flow -> `ui-ux-review` (`post-implementation-review`) -> `internal-skills/analizar-ui-ux/SKILL.md`
- `create/update canonical requirements` + PID missing/exists -> `pid-maintain` -> `internal-skills/definir-pid/SKILL.md`
- `create change doc` + no PRD yet -> `prd-create-draft` -> `internal-skills/definir-prd/SKILL.md`
- `improve PRD quality` + `DRAFT/TO REFINE/READY` -> `prd-refine` -> `internal-skills/refinar-pid-prd/SKILL.md` (or `internal-skills/definir-prd/SKILL.md` if scope changes)
- `prepare PRD readiness` + `DRAFT/TO REFINE` -> `prd-ready-gate` -> `internal-skills/definir-prd/SKILL.md`
- `implement PRD` + `READY` + `flow=full` -> `prd-implement-ready-standard` -> `internal-skills/implementar-prd/SKILL.md`
- `implement change` + `flow=lite` + approved change contract -> `change-contract-implement-lite` -> `internal-skills/implementar-prd/SKILL.md`
- `QA/fix` + `QA` + in-scope -> `prd-qa-fix` -> `internal-skills/implementar-prd/SKILL.md`
- `close` + `QA` + validated -> `prd-close-done` -> `internal-skills/definir-prd/SKILL.md` and/or `internal-skills/definir-pid/SKILL.md`

## Anti-hallucination decision protocol
For every classified item, produce:
- `evidence`: concrete sources used.
- `classification_confidence`: 0.0 to 1.0.
- `assumption_count`: number of unresolved assumptions.
- `blocking_questions`: questions needed before safe action.
- `brief_completeness_score`: 0.0 to 1.0.
- `scope_freeze_status`: `draft` or `frozen`.
- `missing_core_fields`: core fields still missing in request brief.
- `ux_impact_assessment`: `yes` / `no` / `unknown`.
- `visual_slice`: `true` / `false`.
- `visual_evidence_status`: `provided` / `missing` / `partial` / `not-applicable`.
- `flow_decision`: `lite` or `full` with decision evidence (`R`, triggers, rule id).
- `prd_state` (when PRD exists) and evidence for that state.

Hard rule:
- If `classification_confidence < 0.8`, ask clarifying questions before routing.
- If `brief_completeness_score < 0.85`, ask clarifying questions before routing.
- If routing to implementation, require planner activation before handoff.
- If any critical unknown exists, ask before routing in interactive mode.

Critical unknowns:
- Implemented vs non-implemented status.
- Canonical PID/PRD sources for the area.
- Target user/actor and UX impact.
- Scope boundaries.
- Acceptance criteria/success condition.
- Constraints/non-goals.
- Affected screen/flow, viewport/device, and visible states when `visual_slice=true`.
- Visual evidence availability when `visual_slice=true`.
- PRD state (`DRAFT`/`READY`/`QA`/`DONE`) when a PRD exists.
- Cross-feature impact or known dependency.

## Interactive question loop
- Ask 1 to 3 highest-impact questions per turn.
- Wait for user response before final routing.
- Recompute confidence and assumptions after each response.
- Keep asking until request-hardening gate passes or user explicitly accepts assumption-based continuation.
- Continue loops until no blocking questions remain or user explicitly accepts assumptions.

## Interactive question transport policy (host/runtime aware)
- Default to plain-text questions.
- Native structured question tools/widgets are optional best-effort only.
- If native transport is unavailable or fails, continue silently in plain text (no technical error message).
- Preserve protocol invariants across transports.
- If user requests native-only interaction, stop and request host/mode switch.

## Planner protocol (host-agnostic)
- `global` planner by Tech Lead is mandatory for any implementation.
- `local` planner per slice is mandatory with parallel/handoff or `R >= 5`, optional otherwise.
- Planner state semantics: `pending`, `in_progress`, `completed`.
- Emit `planner_transport`: `native-planner` or `text-fallback`.

## `.productcoach` protocol
- Keep operational artifacts in `.productcoach/`:
- `decision-logs/<work-id>/`
- `exchanges/<work-id>/`
- `tmp/<work-id>/`
- `change-contracts/<change-contract-id>.md` for `lite`
- `metrics/<work-id>/token-usage-log.csv`
- Use `.productcoach/tools/token_meter.py` for telemetry (`record`, `summary`, `finalize`).
- On `PRD:DONE`, purge operational artifacts for that PRD from decision/exchange/tmp.
- Closure QA check for telemetry:
- before `QA -> DONE`, verify local index row exists in `.productcoach/metrics/work-index.csv`.
- verify global summary row exists in global index or fallback index (`.productcoach/metrics/_global-fallback/global-work-summary.csv`).

## Handoff contract
Before handing off to an internal specialist module file, provide:
- Selected prompt preset and why it was selected.
- Flow selection (`lite` or `full`) and decision evidence.
- `request_brief` summary with `brief_completeness_score`, `scope_freeze_status`, and missing fields (if any).
- `visual_slice` status and visual-review outputs when applicable.
- Execution mode requirement (planner mode mandatory for implementation).
- Plan execution integrity requirements:
- task boundaries,
- deferred list,
- reconciliation checkpoints.
- Per-task status schema requirement:
- `current_task`,
- `boundary`,
- `deferred_items`,
- `cross_task_exceptions`,
- `reconciliation_notes`.
- For implementation over `READY` PRDs: state-transition reporting on completion (`READY -> QA`) or explicit reason for non-transition.
- If question rounds were used, include only question content unless user explicitly asks for transport diagnostics.
- For `lite` implementation handoff, include Change Contract validation:
- triad status (`PO`, `UX`, `Tech Lead`),
- UX applicability rationale (`approve` or `n/a`),
- explicit `user_approval` status.
- For implemented `visual_slice`, include:
- `ui_review_pack_ref`,
- `review_verdict` (`ui-ready-for-visual-implementation` or `ui-validated-for-qa`),
- `visual_evidence_status`,
- `user-risk-override` status if visual evidence is missing.
- Compatibility/transition block when applicable:
- `compatibility_impact`, `transition_required`, `before -> after`, regression risks, mitigations.
- Decision-reversal metadata when applicable:
- `decision_action` (`new`/`supersedes`)
- `supersedes_decision_id`
- `new_evidence_refs`
- `impact_assessment`
- Goal, expected output, canonical sources, open questions, and coherence risks.
