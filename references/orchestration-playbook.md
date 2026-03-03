# Product Coach Orchestration Playbook

## Single entrypoint policy
- `$product-coach` is the only public entrypoint for this product skillset.
- Specialist skills are internal modules selected by routing logic.
- Route direct specialist requests through Product Coach classification and evidence checks before handoff.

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
- Default flow selection:
- `lite` when `R <= 4` and no structural trigger.
- `full` when `R >= 5`.
- Structural triggers that force `full` even with `R <= 4`:
- states/transitions change,
- API/data/permissions contract change,
- high coupling or multi-module cross-impact,
- real parallel work expected,
- high rollback cost.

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

## Route matrix (intent + state -> prompt preset + internal module)
- `create/update canonical requirements` + PID missing/exists -> `pid-maintain` -> `$definir-pid`
- `create change doc` + no PRD yet -> `prd-create-draft` -> `$definir-prd`
- `improve PRD quality` + `DRAFT/TO REFINE/READY` -> `prd-refine` -> `$refinar-pid-prd` (or `$definir-prd` if scope changes)
- `prepare PRD readiness` + `DRAFT/TO REFINE` -> `prd-ready-gate` -> `$definir-prd`
- `implement PRD` + `READY` + `flow=full` -> `prd-implement-ready-standard` -> `$implementar-prd`
- `implement change` + `flow=lite` + approved change contract -> `change-contract-implement-lite` -> `$implementar-prd`
- `QA/fix` + `QA` + in-scope -> `prd-qa-fix` -> `$implementar-prd`
- `close` + `QA` + validated -> `prd-close-done` -> `$definir-prd` and/or `$definir-pid`

## Anti-hallucination decision protocol
For every classified item, produce:
- `evidence`: concrete sources used.
- `classification_confidence`: 0.0 to 1.0.
- `assumption_count`: number of unresolved assumptions.
- `blocking_questions`: questions needed before safe action.
- `flow_decision`: `lite` or `full` with decision evidence (`R`, triggers, rule id).
- `prd_state` (when PRD exists) and evidence for that state.

Hard rule:
- If `classification_confidence < 0.8`, ask clarifying questions before routing.
- If routing to implementation, require planner activation before handoff.
- If any critical unknown exists, ask before routing in interactive mode.

Critical unknowns:
- Implemented vs non-implemented status.
- Canonical PID/PRD sources for the area.
- Scope boundaries.
- Acceptance criteria/success condition.
- PRD state (`DRAFT`/`READY`/`QA`/`DONE`) when a PRD exists.
- Cross-feature impact or known dependency.

## Interactive question loop
- Ask 1 to 3 highest-impact questions per turn.
- Wait for user response before final routing.
- Recompute confidence and assumptions after each response.
- Continue loops until no blocking questions remain or user explicitly accepts assumptions.

## Interactive question transport policy (host/runtime aware)
- Prefer host-native structured question tools/widgets when available.
- If unavailable, fall back to plain text and explicitly state fallback reason.
- Preserve protocol invariants across transports.
- If user requests native-only interaction, stop and request host/mode switch.
- When questions are asked, emit `question_transport` and `question_transport_reason`.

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
Before handing off to an internal specialist skill, provide:
- Selected prompt preset and why it was selected.
- Flow selection (`lite` or `full`) and decision evidence.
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
- If question rounds were used, include `question_transport` and fallback reason.
- Compatibility/transition block when applicable:
- `compatibility_impact`, `transition_required`, `before -> after`, regression risks, mitigations.
- Decision-reversal metadata when applicable:
- `decision_action` (`new`/`supersedes`)
- `supersedes_decision_id`
- `new_evidence_refs`
- `impact_assessment`
- Goal, expected output, canonical sources, open questions, and coherence risks.
