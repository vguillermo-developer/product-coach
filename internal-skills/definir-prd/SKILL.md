---
name: definir-prd
description: Modulo interno para crear o actualizar un PRD (documento historico de cambio) con estados DRAFT/TO REFINE/READY/QA/DONE, coherente con PID y con gate de comite para readiness. Solo documentacion de producto.
---

# Definir PRD (Internal Module)

Read `references/pid-prd-standard.md`, `references/memory-protocol.md`, and `../../references/agent-orchestration-model.md` before editing.

## Objective
Create or update PRD documents as a combined product-documentation and closure-synthesis function.
Use a single PRD model and manage state transitions coherently.
Operate through:
- `PO + UX + Tech Lead` for PRD creation, refinement, and readiness work.
- `Product Coach + QA` for `QA -> DONE` closure synthesis, with optional PID sync routed separately when needed.

## Non-negotiable rules
- Modify only product documentation files.
- Never implement code changes.
- Active roster depends on operation:
- `A2` + `A3` + `A4` for PRD creation/refinement/readiness.
- `A1` + `A6` for `QA -> DONE` closure synthesis.
- PID sync remains a separate optional handoff to `internal-skills/definir-pid/SKILL.md`.
- Use a single PRD model (no separate PRD document types).
- Enforce PRD states: `DRAFT`, `TO REFINE` (optional), `READY`, `QA`, `DONE`.
- If a `DONE` PRD needs real change, create a new PRD.
- Preserve semantics: PID is canonical current specification; PRD is historical delta.
- If PRD changes PID requirements, document transition (`before -> after`) and mark PID sync intent for closure.
- If `visual_slice=true`, preserve references to `ui_review_pack`, visual acceptance criteria, and visual implementation notes.
- Maintain naming convention `PRD-<slug>-01.md`.
- Stop and ask on contradictions, missing definitions, PRD-state ambiguity, or mixed disconnected scope.
- If the PRD solution may introduce, update, or reject a framework-native/third-party dependency, run and document `library-evaluation-gate` before finalizing solution intent.
- Evaluate `framework-native` or first-party options before recommending third-party adoption.
- Use primary evidence for dependency decisions whenever available (official docs, official repo, official registry, visible maintainers).
- Do not document positive adoption based only on popularity, prerelease/development versions, suspicious origin, active unmitigated vulnerability exposure, or visible incompatible license constraints.
- Positive `adopt-third-party` requires `committee_vote` with unanimous `proposer_engineer`, `Tech Lead`, and `QA-Security Engineer`.
- If committee or refinement discussion needs preserved intermediate context across turns, use temporary files under `.productcoach/tmp/<work-id>/committee-context/` and purge them once `vote_record`, `dissent-summary`, or consolidated PRD decision has been published.
- In `QA -> DONE`, preserve `qa_validation_mode`, `e2e_validation_status`, and `manual_validation_owner` in the closure artifact; do not close with those fields implicit.
- Use user input language by default; use English when language is unclear.

## Committee readiness gate rules (`TO REFINE -> READY`)
- Committee members: `PO`, `UX`, `Tech Lead`.
- Vote weights: `PO=1`, `UX=1`, `Tech Lead=2`.
- Default rule: unanimity to move to `READY`.
- Register `vote_iteration_count`; enforce `MAX_VOTE_ITERATIONS=3`.
- If iterations 1-2 fail unanimity: keep `TO REFINE` and raise blocking question.
- If iteration 3 fails unanimity: present `dissent-summary` + consequences to user.
- If user accepts consequences, continue via `user-risk-override` and register risk.
- When the PRD recommends `adopt-third-party`, readiness also requires a complete `build-vs-buy` block with security/origin review, framework/runtime/version compatibility assessment, stable-version path, and dependency-committee unanimity.

## Operation and state workflow
1. Discover product docs and behavior context using heuristics in `references/pid-prd-standard.md`.
2. Identify whether this is:
- new PRD creation (`DRAFT`),
- PRD update/refinement (non-implemented states),
- readiness gate (`DRAFT`/`TO REFINE` -> `READY`),
- QA closure documentation (`QA` -> `DONE`), or
- invalid mutation over `DONE` (requires new PRD).
3. Confirm PRD state from evidence; if unknown, ask before editing.
4. Analyze coherence, compatibility, and completeness across PID/PRD/code behavior.
5. Decide whether `library-evaluation-gate` applies and whether the correct output is `use-framework-native`, `adopt-third-party`, `build-in-house`, `continue-search`, or `not-applicable`.
6. If operation is `QA -> DONE`, validate `qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner`, closure evidence, and explicit user close decision before writing.
7. Ask blocking questions before writing.
8. Draft or update PRD content, metadata, acceptance criteria, and traceability.
9. If dependency evaluation applies, include a `build-vs-buy` block with gateway result, compatibility/security evidence, and `committee_vote` when adoption is positive.
10. If `visual_slice=true`, include visual evidence references, visual acceptance criteria, and post-implementation visual review requirement.
11. If PRD modifies PID requirements, add `Cambios a requisitos del PID` entries:
- requisito,
- texto/criterio anterior,
- texto/criterio nuevo,
- motivo.
12. Record intended PID updates; apply synchronization in closure workflow after validated implementation.
13. If user approves behavior adaptation, read/write project memory in `<project-root>/.agent-behaviour-memory/`.

## Output format
Return a brief checklist including:
- `agent_roster`
- `agent_context_pack_summary`
- `spawn_strategy`
- `parallelism_mode`
- `consolidation_owner`
- `consolidation_rule`
- Operation selected and why.
- PRD state detected (or requested) and evidence.
- Findings (coherence / compatibility / completeness).
- Dependency decision result when applicable (`library-evaluation-gate`, `build-vs-buy`, `committee_vote`).
- Readiness gate result when applicable (`vote_record`, `weighted_result`, `unanimity_result`, `readiness_decision`).
- Closure validation fields when applicable (`qa_validation_mode`, `e2e_validation_status`, `manual_validation_owner`).
- Closure verification and final state decision when applicable (`closure_verification`, `final_state_decision`).
- Open questions (if any).
- Document changes applied.
- Risks or attention points.
