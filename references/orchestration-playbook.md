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

## Naming conventions
- PID: `PID.md` per area.
- PRD folder: `PRDs/` (single folder for all PRD changes).
- PRD file: `PRD-<slug>-01.md`.
- `-01/-02/...` = sequence by slug (groups related PRDs lexicographically).
- PRD state is metadata, never file-name suffix.

## Partitioning suggestion policy
- Do not require iteration by default.
- Suggest partitioning only when PRD complexity score `S` (0..10) meets threshold `T = 5 + K_PART`.
- Default `K_PART = 2`, so default threshold `T = 7`.
- If partitioning is suggested, keep slug stable and increment sequence (`-01`, `-02`, ...).

## Core classification rules
- `needs-pid`: business problem/scope/use cases are not formally defined in a PID.
- `needs-prd`: a change should be documented as a new PRD (`DRAFT`) before implementation.
- `needs-refinement`: a PRD or PID exists and is not implemented yet, but quality/coherence/completitud is insufficient.
- `ready-for-implementation`: PRD exists, is `READY`, and blocking questions are resolved.
- `in-qa-fix`: PRD is in `QA` and reported changes are within the PRD scope.
- `ready-to-close`: PRD is in `QA`, evidence is sufficient, and scope can move to `DONE`.
- `blocked-needs-clarification`: contradictions, missing acceptance criteria, mixed disconnected scope, unknown PRD state, or unclear ownership decision.

## Refinement vs fix vs new PRD
- `Refinar` applies only to docs not implemented yet (`DRAFT`, `TO REFINE`, `READY`).
- `Fix/Ajuste` applies to PRDs in `QA` and only within current scope.
- If a QA issue reveals new scope or changed intent, stop and create a new PRD instead of extending the old one.
- Do not reopen or mutate a `DONE` PRD except editorial errata.

## Implementation routing policy (single mode for `READY` PRDs)
Use a single implementation handoff mode for `READY` PRDs:
- Route `READY` implementations to `$implementar-prd`.
- Do not create a separate compatibility route/preset. Run compatibility/transition analysis inside the same implementation flow whenever the change impacts implemented behavior.
- When implementation is completed, apply/report the PRD state transition `READY -> QA` automatically in the same implementation flow/handoff.
- Typical compatibility triggers: states/transitions, business rules, permissions/roles, integrations, reports, data/API contracts, or any behavior already in use.
- The document remains a `PRD` (single model).

## Bundled module resolution
- Resolve internal specialist modules from this package first:
- `internal-skills/definir-pid/SKILL.md`
- `internal-skills/definir-prd/SKILL.md`
- `internal-skills/refinar-pid-prd/SKILL.md`
- `internal-skills/implementar-prd/SKILL.md`
- Do not require external installation when bundled modules are present.
- If a bundled module is unavailable, stop and ask before any external fallback.

## Route matrix (intent + state -> prompt preset + internal module)
- `create/update canonical requirements` + PID missing/exists -> `pid-maintain` -> `$definir-pid`
- `create change doc` + no PRD yet -> `prd-create-draft` -> `$definir-prd`
- `improve PRD quality` + `DRAFT/TO REFINE/READY` -> `prd-refine` -> `$refinar-pid-prd` (or `$definir-prd` if scope changes)
- `prepare for implementation` + `DRAFT/TO REFINE` -> `prd-ready-gate` -> `$definir-prd`
- `implement change` + `READY` -> `prd-implement-ready-standard` -> `$implementar-prd` (single implementation mode; compatibility/transition analysis is mandatory when impact triggers are present)
- `QA/fix` + `QA` + in-scope -> `prd-qa-fix` -> `$implementar-prd` (same compatibility/transition analysis rule applies when fixes affect implemented behavior)
- `close` + `QA` + validated -> `prd-close-done` -> `$definir-prd` and/or `$definir-pid` for closure/sync docs

Automatic-mode routing constraints:
- Do not route `automatic` mode to `prd-close-done`.
- In `automatic` mode, stop routing when the PRD first reaches `QA`.

## Anti-hallucination decision protocol
For every classified item, produce:
- `evidence`: concrete sources used.
- `classification_confidence`: 0.0 to 1.0.
- `assumption_count`: number of unresolved assumptions.
- `blocking_questions`: questions needed before safe action.
- `prd_state` (when PRD exists) and evidence for that state.
- `draft_confidence` (0.0 to 1.0) when PRD state is `DRAFT`.

Draft confidence canonical calculation (for `DRAFT` PRDs):
- Score each dimension in `[0.0, 1.0]` using explicit evidence:
- `use_case_coverage` (weight `0.30`): actors/goals/flows/exceptions/postconditions.
- `coherence` (weight `0.25`): internal consistency + consistency with PID/other PRDs.
- `compatibility` (weight `0.20`): states/transitions/rules/permissions/integrations impact clarity.
- `completeness` (weight `0.15`): acceptance criteria, edge/negative cases, dependencies.
- `scope_clarity` (weight `0.10`): in-scope/out-of-scope boundaries and intent clarity.
- Compute base: `base = 0.30*use_case_coverage + 0.25*coherence + 0.20*compatibility + 0.15*completeness + 0.10*scope_clarity`.
- Apply penalties:
- `-0.05` per unresolved critical unknown (max penalty `-0.20`).
- `-0.10` if there is any unresolved contradiction affecting behavior/scope.
- Final: `draft_confidence = clamp(base - penalties, 0.0, 1.0)` rounded to 2 decimals.
- Always emit dimension scores and evidence references used for the score.

Hard rule:
- If `classification_confidence < 0.8`, ask clarifying questions before routing (except when `automatic` mode is active and the autonomous-resolution gate is satisfied).
- If routing to `$implementar-prd` (or a legacy alias), require planner mode activation before handoff.
- If any critical unknown exists, ask before routing in `interactive` mode. In `automatic` mode, self-resolution is allowed only when confidence is `>= 0.9` and stop conditions are not triggered.

Critical unknowns:
- Implemented vs non-implemented status.
- Canonical PID/PRD sources for the area.
- Scope boundaries.
- Acceptance criteria/success condition.
- PRD state (`DRAFT`/`READY`/`QA`/`DONE`) when a PRD exists.
- Cross-feature impact or known dependency.

## Interaction modes (default + optional)
- Default mode: `interactive`.
- Optional mode: `automatic` (manual activation only, current conversation only, never persisted as default).
- `automatic` mode activation source (priority order):
- Structured invocation parameter (if host supports it): `interaction_mode=automatic`.
- Text flag in user message: `Modo automatico` (or `Modo automático`).
- If both exist and conflict, parameter wins.
- `automatic` mode entry gate:
- Start only when the target PRD is in `DRAFT`.
- Require `draft_confidence > 0.85` (`AUTO_ENTRY_DRAFT_CONFIDENCE = 0.85`).
- If the entry gate fails, reject `automatic` activation and continue in `interactive` mode.
- `automatic` mode objective: minimize synchronous user interruptions while carrying execution to implementation completion.
- In `automatic`, execute the full path `DRAFT -> TO REFINE (optional) -> READY -> QA` as needed by quality gates.
- Once `automatic` is activated, do not re-apply the DRAFT entry gate at later states.
- `automatic` mode execution boundary is `DRAFT -> QA` only; it must not transition a PRD to `DONE`.
- In `automatic` mode, self-resolve intermediate blocking questions when evidence is sufficient and confidence meets the gate.
- Autonomous-resolution gate for `automatic` mode:
- `AUTO_MIN_CONFIDENCE = 0.9` for self-resolving blocking questions/unknowns.
- If confidence is below `0.9`, or if the unknown implies scope expansion, destructive action, security/compliance risk, or unresolved contradiction, stop and ask the user.
- When `automatic` mode is active, maintain a resolution log for every self-resolved doubt: `question_or_doubt`, `self_resolution`, `evidence`, `confidence`, `impact`.
- At completion of implementation, produce a final auto-report with: `doubts_detected`, `self_resolutions`, `evidence_used`, `confidence_per_resolution`, `residual_risks`, `suggested_corrections`.

## Interactive question loop
- Default to interactive questioning whenever questions are needed.
- Ask 1 to 3 highest-impact questions per turn.
- Wait for user response before final routing.
- Recompute confidence and assumptions after each response.
- Continue loops until no blocking questions remain or user explicitly accepts assumptions.
- In `automatic` mode, run the same loop internally (no user interruption) while the autonomous-resolution gate is satisfied.

## Interactive question transport policy (host/runtime aware)
- The question loop is part of the skill behavior; the transport is host/runtime dependent (for example, different IDEs may expose different UI frameworks or none).
- Prefer host-native structured question tools/widgets when available in the current runtime/mode.
- Perform a capability check before asking questions; do not assume tool availability from prompt instructions alone.
- If native transport is unavailable, fall back to plain-text questions and explicitly state the fallback reason.
- Never pretend a native question UI was used when the interaction happened in plain text.
- Preserve protocol invariants across transports: 1-3 questions per round, wait for response, recompute confidence/assumptions.
- If the user requests native-only interactive mode, stop and request a host/mode switch instead of silently degrading to text.
- When questions are asked, emit `question_transport` (`native-ui` or `text-fallback`) and `question_transport_reason` (fallback reason when applicable).

## Question strategy
- Prioritize blocking questions before optimization questions.
- Avoid asking what is already evidenced.
- For large backlogs, ask global gating questions first, then item-specific questions.
- If no question is needed, explicitly state why and cite evidence.

## Quality focus (mandatory in prompt selection and review)
Every routed prompt must preserve focus on:
- Cases of use (actors, goals, flows, exceptions, postconditions)
- Coherence (internal + cross-doc + code)
- Compatibility (states, transitions, business rules, reports, permissions, integrations)
- Completeness (acceptance criteria, edge cases, dependencies, QA impact)

## Discovery heuristics (agnostic to file names)
- Search candidate folders: `docs/`, `product/`, `spec/`, `requirements/`, `context/`, `decisions/`, `adr/`.
- Search signals in content: `PID`, `PRD`, `scope`, `RF-`, `RN-`, `DD-`, `use case`, `business rule`, `decision`, `change`, `behavior`, PRD states.
- Also inspect project notes/changelogs for behavior decisions and historical constraints.

## Memory protocol
Use project-local memory folder `<project-root>/.agent-behaviour-memory/`.

Files:
- `rules.yaml`: active project-specific behavior rules.
- `decisions.log.md`: append-only history of behavior-rule proposals/outcomes.
- `pending.md`: unresolved behavior questions.

Operational constraints:
- Never write memory without explicit user approval.
- Never alter skill core from memory rules.
- Stop and ask if memory conflicts with core.
- Promote memory to core only on explicit user request.

## Plan execution integrity protocol
- Keep global-plan awareness active before and after each task.
- Define per-task boundary: `in-scope`, `out-of-scope`, dependencies, done criteria.
- Maintain a deferred work list (parking lot) for future-task findings.
- If current task requires touching later-task scope, stop and request replan or explicit exception approval.
- After each task, reconcile changes vs remaining tasks and detect accidental scope consumption.
- Emit a per-task execution status block after each task: `current_task`, `boundary`, `deferred_items`, `cross_task_exceptions`, `reconciliation_notes`.
- If shared foundation work appears across multiple tasks, propose extracting a dedicated foundation task before continuing.

## Handoff contract
Before handing off to an internal specialist skill, provide:
- Selected prompt preset ID and why it was selected.
- Interaction mode (`interactive` or `automatic`) and whether autonomous resolution is authorized for this run.
- If `automatic` is requested, include activation source (`parameter` or `text-flag`) and entry-gate validation (`prd_state`, `draft_confidence`, pass/fail).
- Execution mode requirement (planner mode is mandatory for implementation skills).
- Plan execution integrity requirement (task boundaries, deferred list, reconciliation checkpoints).
- Per-task execution status schema requirement: `current_task`, `boundary`, `deferred_items`, `cross_task_exceptions` (plus reconciliation notes).
- For implementation handoffs over `READY` PRDs, require automatic state-transition reporting on completion (`READY -> QA`) or an explicit explanation of why implementation did not complete and the state remains `READY`.
- If question rounds were used, include `question_transport` and `question_transport_reason` (if fallback happened).
- If `automatic` mode is active, require final doubt-resolution reporting (`doubts_detected`, `self_resolutions`, `evidence_used`, `confidence_per_resolution`, `residual_risks`, `suggested_corrections`).
- If `automatic` mode is active, require explicit stop reason at boundary (`reached QA`) and confirm no `DONE` transition was attempted.
- For implementation and QA/fix code changes, a compatibility/transition assessment block: `compatibility_impact`, `transition_required`, `before -> after`, regression risks, mitigations (use `none` / `no` / `N/A` when not applicable).
- Goal and expected output.
- Canonical source documents.
- Open questions that must be answered first.
- Coherence risks to verify during execution.
