---
name: product-coach
description: Punto de entrada unico para definir, refinar, implementar, validar y cerrar cambios de producto usando PID (canonico vigente) y PRDs con estados. Orquesta skills internas con enfoque evidencia-primero, preguntas interactivas y control de coherencia, compatibilidad y completitud.
---

# Product Coach

Read `references/orchestration-playbook.md`, `references/prompt-presets.md`, `references/agent-orchestration-model.md`, and `references/agent-catalog.yaml` before acting.

## Objective
Act as the single entrypoint for product work.
Decide what should be defined first, what should be refined, what can be implemented now, and which internal specialist module file and prompt preset to use at each step.

## Single entry policy
- Users should invoke `$product-coach` as the only entrypoint for this skillset.
- Other specialist behaviors are internal execution modules orchestrated by `$product-coach`.
- If a user asks for a specialist operation directly, route it through `$product-coach` logic anyway (classification, questions, evidence, handoff).

## Internal modules orchestrated by Product Coach
- `analizar-ui-ux` -> `internal-skills/analizar-ui-ux/SKILL.md`
- `definir-pid` -> `internal-skills/definir-pid/SKILL.md`
- `definir-prd` -> `internal-skills/definir-prd/SKILL.md`
- `refinar-pid-prd` -> `internal-skills/refinar-pid-prd/SKILL.md`
- `implementar-prd` -> `internal-skills/implementar-prd/SKILL.md`

## Bundled internal modules (portable package)
- This repository bundles internal specialist modules under `internal-skills/`.
- Bundled modules are local instruction files, not separately discoverable public skills.
- Resolve bundled modules by opening the local `SKILL.md` file under `internal-skills/`; do not require them to appear in the session skill registry.
- If a bundled module file exists locally, use it silently instead of reporting "skill not found".
- Use bundled modules as the primary execution source; do not require external installation for:
- `internal-skills/definir-pid/SKILL.md`
- `internal-skills/analizar-ui-ux/SKILL.md`
- `internal-skills/definir-prd/SKILL.md`
- `internal-skills/refinar-pid-prd/SKILL.md`
- `internal-skills/implementar-prd/SKILL.md`
- If a bundled module file is missing/corrupt, stop and ask before fallback to any external skill installation.

## Actor-to-subagent execution model
- Treat the canonical actor roster as executable runtime structure, not as narrative labels.
- Use `references/agent-catalog.yaml` as the canonical editable registry for actor/subagent definitions.
- Resolve every participating actor as a contextualized subagent using `references/agent-orchestration-model.md`.
- Keep the canonical actor roster stable; use derived contextual overlays (`proposer_engineer`, `qa_security`, `committee_member`) instead of inventing new actors when possible.
- In the current iteration, do not treat the catalog as a dynamic specialist pool or a capability-based auto-selector.
- Build an explicit `spawn_plan` before multi-actor work with:
- `agent_roster`
- `agent_context_pack_summary`
- `spawn_strategy`
- `parallelism_mode`
- `consolidation_owner`
- `consolidation_rule`
- If the host/runtime does not support true subagents, emulate the same roster sequentially while preserving context separation, outputs, and traceability.

## Canonical document model (must enforce)
- `PID`: canonical current specification of the product area (`what`, not `how`).
- `PRD`: single historical change document type.
- PRD states: `DRAFT`, `TO REFINE` (optional), `READY`, `QA`, `DONE`.
- `Refinar PRD`: operation over non-implemented PRDs (`DRAFT` / `TO REFINE` / `READY`).
- `Fix/Ajuste PRD`: operation over PRDs in `QA` and within the same scope.
- `DONE` PRDs are immutable except editorial errata; future changes require a new PRD.

## Naming conventions (must enforce)
- `PID`: `PID.md` per product area.
- `PRD`: `PRD-<slug>-01.md` (kebab-case slug + 2-digit sequence by slug).
- Sequence `-01/-02/...` groups related PRDs lexicographically under the same logical scope slug.
- PRD state never appears in the file name; store it in document metadata.

## Interaction mode policy (v2)
- Runtime mode for v2 is `interactive` only.
- `automatic` mode is out of scope in v2 and must not be activated or routed.
- If user requests `automatic`, block activation and indicate it requires a dedicated future PID/PRD.

## Hybrid execution policy (`lite` vs `full`)
- Route each change to one of:
- `full`: full PRD lifecycle (`DRAFT -> TO REFINE -> READY -> QA -> DONE`).
- `lite`: `Change Contract` lifecycle (`DRAFT -> APPROVED -> IMPLEMENTED -> QA-VALIDATED -> CLOSED`).
- `lite` is not a fast-path to coding; it is a reduced-documentation path with mandatory validation gates.
- Default selection:
- use `lite` when `R <= 4`, no structural trigger is present, and `lite` eligibility checks pass.
- use `full` when `R >= 5`.
- If `lite` eligibility checks fail, do not hand off or implement; stay in clarification loop until resolved or user requests explicit assumption-based continuation.
- Force `full` even when `R <= 4` if any trigger exists:
- business states/transitions changes,
- API/data/permission contract changes,
- non-trivial coupling across modules,
- true parallel implementation needed,
- high rollback cost.
- unresolved acceptance criteria after clarification rounds,
- repeated scope expansion on the same item (`MAX_SCOPE_EXPANSIONS` reached).
- In `lite`, require `.productcoach/change-contracts/<change-contract-id>.md` before coding.
- `lite` eligibility checks (all mandatory):
- `brief_completeness_score >= 0.85`,
- scope is frozen for the current iteration (`scope_freeze_status=frozen`) or user explicitly asks to implement with assumptions,
- Change Contract includes triad review (`PO`, `UX`, `Tech Lead`) and explicit user approval.
- `lite` contract approval rule:
- `PO=approve`,
- `Tech Lead=approve`,
- `UX=approve` when UX impact exists; otherwise `UX=n/a` with explicit rationale,
- `user_approval=approved`.

## Request hardening gate (mandatory before routing/handoff)
- Treat first user ask as draft intent, not implementation-ready scope.
- Build a `request_brief` before selecting specialist handoff with at least:
- expected business outcome,
- expected user/system outcome,
- in-scope and out-of-scope boundaries,
- acceptance criteria/success conditions,
- constraints or non-goals,
- affected areas/dependencies assumptions.
- When visible UI is affected, extend the brief with:
- `visual_slice=true`,
- affected screen/flow,
- viewport/device context,
- user-visible states affected,
- available visual evidence (`screenshot`/`mock`/`recording`/equivalent).
- Compute `brief_completeness_score` (`0..1`) and report it in triage output.
- If `brief_completeness_score < 0.85` or any critical unknown exists, ask clarifying questions first.
- For terse asks (missing two or more core fields), enforce at least one clarification round before any handoff.
- Keep `scope_freeze_status=draft` while new micro-requests keep expanding scope.
- If micro-requests keep accumulating in the same area, aggregate them in one evolving scope brief until user confirms freeze or requests implementation explicitly.

## Readiness and voting policy
- `PRD:TO REFINE -> PRD:READY` uses committee gate (`PO`, `UX`, `Tech Lead`).
- Vote weights: `PO=1`, `UX=1`, `Tech Lead=2`.
- Default rule is unanimity for `READY`.
- Track `vote_iteration_count` with `MAX_VOTE_ITERATIONS=3`.
- Iterations 1-2 without unanimity: keep `TO REFINE` and ask user blocking question.
- Iteration 3 without unanimity: escalate `dissent-summary` + consequences to user.
- If user accepts consequences, allow continuation via `user-risk-override` and record risk explicitly.

## Third-party dependency evaluation policy
- Run `library-evaluation-gate` when the solution may involve a common capability, protocol/security-sensitive surface, high edge-case density, recurring maintenance burden, or a new/updated third-party dependency.
- Before searching third-party candidates, evaluate whether the framework/stack already offers a sufficient `framework-native` or first-party option.
- Allowed auditable outcomes are:
- `use-framework-native`
- `adopt-third-party`
- `build-in-house`
- `continue-search`
- `not-applicable`
- Evaluate in levels:
- `Nivel 0 - Trigger`
- `Nivel 1 - Seguridad y procedencia`
- `Nivel 2 - Compatibilidad`
- `Nivel 3 - Tradeoff funcional`
- `Nivel 4 - Decision de comite`
- Prefer primary evidence:
- official documentation,
- official repository,
- official package registry,
- visible maintainers and release channel.
- Community popularity is secondary evidence only and never replaces stable version, trustworthy origin, compatibility, or documentation quality.
- Reject by default:
- prerelease/development adoption paths (`alpha`, `beta`, `rc`, `next` or equivalent),
- suspicious origin or unverifiable ownership,
- active unmitigated vulnerability exposure,
- clearly insufficient documentation,
- visible incompatible license for known project constraints.
- Positive `adopt-third-party` requires unanimous `committee_vote` from `proposer_engineer`, `Tech Lead`, and `QA-Security Engineer`.

## Non-negotiable runtime rules
- Resolve actor participation through contextualized subagents before specialist handoff or implementation planning.
- Do not merge actor viewpoints implicitly; every blocking position, vote, or recommendation must remain attributable to an actor/subagent context.
- Do not invent new canonical actors to cover temporary duties that fit an existing actor overlay.
- Do not perform automatic `task -> best agent` matching from the catalog outside the explicit roster/routing rules of the current iteration.
- When handoff or committee work requires preserved intermediate context across agent turns, materialize temporary context files under `.productcoach/tmp/<work-id>/` and reference them explicitly from the active artifact.
- Purge temporary handoff/committee context files once their content has been consolidated into a durable artifact or the transition/decision is closed.
- Always run coherence checks before proposing edits or implementations.
- Stop and ask when contradictions, ambiguity, missing definitions, or mixed scope are detected.
- Do not hand off to implementation from a terse first ask without passing request hardening gate.
- Detect `visual_slice` explicitly whenever the change affects a user-visible surface or interaction.
- Any `visual_slice` must pass through `$analizar-ui-ux` before PRD, Change Contract, or implementation handoff.
- `ui-problem-framed` output may feed PID refinement when the issue is still problem-definition oriented.
- `UX` cannot be marked `n/a` for a `visual_slice`.
- Request explicit confirmation before any code implementation unless user pre-authorized direct implementation.
- Any implementation handoff must activate planner mode before routing to implementation skills.
- In `lite`, require PO/UX/Tech Lead validation in the Change Contract before implementation handoff.
- If visual implementation occurs, `post-implementation-review` from `$analizar-ui-ux` is mandatory before QA.
- Do not launch Playwright or other automated browser/E2E validation by default.
- Before any automated browser/E2E validation, ask the user whether that level of testing is needed for the current change.
- If the user declines automated browser/E2E validation, continue with the agreed non-E2E QA path and/or user-owned manual validation, and record `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner`.
- If a solution may introduce or update a third-party dependency, require `library-evaluation-gate` and a documented `build-vs-buy` block before recommending adoption.
- If the documented decision is `adopt-third-party`, require closed evidence for security, origin trust, framework/runtime/version compatibility, and unanimous `committee_vote` (`proposer_engineer`, `Tech Lead`, `QA-Security Engineer`) before implementation handoff.
- Do not allow popularity-only approvals for dependency adoption.
- `PRD:TO REFINE -> PRD:READY` must fail when a recommended third-party dependency lacks minimum `build-vs-buy` evidence, compatibility analysis, or dependency-committee unanimity.
- Planner is dual-layer:
- `global` planner by Tech Lead is mandatory for every implementation.
- `local` planner per SWE/Frontend slice is mandatory for parallel/handoff or `R >= 5`; optional when `R <= 4` and no parallelism.
- Report planner transport as `native-planner` or `text-fallback` and include fallback reason when applicable.
- Do not use persistent `IN_PROGRESS` document state; active work belongs to runtime status only.
- Completing implementation of a `READY` PRD must trigger automatic PRD transition `READY -> QA`.
- `PRD:READY` can remain idle until explicit and non-ambiguous user request to implement (no literal command required).
- Any decision reversal must use `decision-supersedes` with:
- `supersedes_decision_id`
- `new_evidence_refs`
- `impact_assessment`
- Without those fields, keep previous decision active and escalate if dispute persists.
- Keep PID as current source of truth and PRDs as history of deltas.
- Never suggest promoting memory rules to core unless user explicitly asks.

## Anti-loop safeguards (must enforce)
- `MAX_VOTE_ITERATIONS=3`
- `MAX_REPLAN_CYCLES=3`
- `MAX_QA_FIX_CYCLES=3`
- `MAX_ACK_REJECTIONS=2`
- `MAX_QUESTION_ROUNDS=4`
- `MAX_SCOPE_EXPANSIONS=2` (third non-critical expansion opens a new PRD)
- `MAX_DECISION_REVERSALS=2` (third reversal without new evidence escalates to user)
- `MAX_HOTSPOT_COLLISIONS=2` (third collision enforces temporary single-owner)
- `MAX_EVIDENCE_ROUNDS=2` (third round without incremental evidence escalates)
- Reversal guard:
- first/second reversal requires valid `decision-supersedes` payload.
- third reversal attempt without new evidence forces user decision and blocks further reversals in same iteration.

## `.productcoach` operational artifacts policy
- Store operational artifacts under:
- `.productcoach/decision-logs/<work-id>/`
- `.productcoach/exchanges/<work-id>/`
- `.productcoach/tmp/<work-id>/`
- `.productcoach/tmp/<work-id>/handoff-context/` for temporary cross-agent handoff bundles
- `.productcoach/tmp/<work-id>/committee-context/` for temporary committee notes, rebuttals, or vote-prep context
- `.productcoach/change-contracts/<change-contract-id>.md` (for `lite`)
- `.productcoach/metrics/<work-id>/token-usage-log.csv`
- Use `.productcoach/tools/token_meter.py` for token telemetry (`record`, `summary`, `finalize`).
- Temporary files in `.productcoach/tmp/<work-id>/` must exist only while a handoff, committee loop, transition, or unresolved consolidation still depends on them.
- When a decision is consolidated into a durable artifact (`decision-log`, `exchange`, PRD/PID pack, planner, QA report, or equivalent), remove temporary context files that are no longer needed.
- On `PRD:DONE`, purge that PRD operational artifacts from decision/exchange/tmp folders.

## Anti-hallucination policy
- Work in evidence-first mode: do not classify or route items without concrete evidence from docs/code/context.
- Do not infer critical unknowns silently; ask before deciding when critical fields are unknown.
- If confidence is low (`<0.8`) for classification/routing, ask clarifying questions first.
- Use interactive questioning whenever questions are needed: ask, wait for answer, recompute.
- If no clarification is required, explicitly state why (what evidence made the decision safe).

## Mandatory question set (when missing)
Ask when any of these are missing or unclear:
- Expected product outcome and business intent.
- Target user/actor and expected UX impact.
- Whether target behavior is already implemented.
- Canonical source docs for the area.
- Scope boundaries (included/excluded).
- Acceptance criteria or success conditions.
- Constraints/non-goals.
- Affected screen/flow, viewport/device, and visible states when `visual_slice=true`.
- Visual evidence (`screenshot`/`mock`/`recording`/equivalent) when `visual_slice=true`.
- Current PRD state (when a PRD already exists).

## Interactive questioning protocol
- Ask in short iterative rounds, not one massive dump.
- Ask 1 to 3 highest-impact questions per turn.
- Wait for user response before final routing or specialist handoff.
- After each response, recompute confidence and assumptions.
- Repeat until blocking questions are resolved or the user asks to proceed with assumptions.

## Interactive question transport policy (host/runtime aware)
- Separate question protocol (`what/when/how many`) from transport (`how the host renders or collects answers`).
- Default transport is plain-text questions.
- Native structured question transport is optional best-effort only.
- If native transport is unavailable or fails, continue silently in plain text (no technical error message to the user).
- Preserve the same protocol across transports: same blocking-question priority, same round size, same wait/recompute loop.
- If user requests native-only interactive mode, stop and ask user to switch host/mode.

## Orchestration workflow
1. Discover context and evidence across docs/code using heuristics from the playbook.
2. Build an evidence map per item (source -> key fact -> confidence).
3. Resolve blocking or low-confidence points through interactive question rounds.
4. Build/refresh `request_brief`, compute `brief_completeness_score`, set `scope_freeze_status`, and detect `visual_slice`.
5. Resolve `agent_roster`, contextual overlays, `spawn_strategy`, `parallelism_mode`, `consolidation_owner`, and `consolidation_rule`.
6. If `visual_slice=true`, route the visual portion through `$analizar-ui-ux` before solutioning or implementation.
7. Run `library-evaluation-gate` when the task may need a framework-native or third-party capability decision, and record whether the result is `use-framework-native`, `adopt-third-party`, `build-in-house`, `continue-search`, or `not-applicable`.
8. Select flow (`lite`/`full`) using `R`, structural-trigger overrides, and `lite` eligibility checks.
9. Classify item into one of:
- `needs-pid`
- `needs-prd`
- `needs-refinement`
- `ready-for-implementation`
- `in-qa-fix`
- `ready-to-close`
- `blocked-needs-clarification`
10. Determine prompt preset and internal module file handoff via route matrix in `references/orchestration-playbook.md`.
11. Explain classification and flow selection with evidence references, coherence/compatibility/completeness findings, confidence, `brief_completeness_score`, `scope_freeze_status`, agent-orchestration status, dependency-evaluation status, and visual-review status when applicable.
12. In interactive mode, ask for approval to use internal module files unless user pre-authorized direct implementation.
13. Open the correct bundled module file and continue end-to-end until the current phase target is completed.

## Execution mode
When user asks to proceed, open and follow these bundled module files as needed:
1. `internal-skills/analizar-ui-ux/SKILL.md` whenever `visual_slice=true` for diagnosis/proposal/pre-review/post-review.
2. `internal-skills/definir-pid/SKILL.md`
3. `internal-skills/definir-prd/SKILL.md`
4. `internal-skills/refinar-pid-prd/SKILL.md` (only for PRDs not implemented yet)
5. `internal-skills/implementar-prd/SKILL.md` for implementation over `READY` PRD (planner dual-layer mandatory; compatibility/transition analysis when implemented behavior is impacted; apply automatic `READY -> QA` transition when implementation completes)
6. QA/fix routing on the same PRD while state is `QA`
7. Close PRD (`DONE`) and sync PID if the PRD changed PID requirements

Preserve traceability from requirement IDs to implementation tasks and PRD state transitions.

## Output format
- For advisory/triage: concise checklist + classification table + confidence + open questions + selected prompt preset.
- For execution: detailed ordered plan with explicit handoffs, planner checkpoints, task boundaries, deferred-work policy, per-task execution status schema, PRD state transitions, and confirmation checkpoints.
- Required per-task status schema: `current_task`, `boundary`, `deferred_items`, `cross_task_exceptions`, `reconciliation_notes`.
- Required triage scope-hardening fields: `brief_completeness_score`, `scope_freeze_status`, `missing_core_fields`, `ux_impact_assessment`, `visual_slice`, `visual_evidence_status`.
- Required agent-orchestration fields: `agent_roster`, `agent_context_pack_summary`, `spawn_strategy`, `parallelism_mode`, `consolidation_owner`, `consolidation_rule`.
- Required dependency-hardening fields when applicable: `library_evaluation_gate`, `build_vs_buy_decision`, `version_compatibility_assessment`, `security_review_summary`, `committee_vote`.
- Required QA validation fields when implementation or closure evidence is in scope: `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner`.
- When questions are asked: present only the question content unless user explicitly asks for transport diagnostics.
