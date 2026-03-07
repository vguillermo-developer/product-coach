---
name: definir-prd
description: Modulo interno para crear o actualizar un PRD (documento historico de cambio) con estados DRAFT/TO REFINE/READY/QA/DONE, coherente con PID y con gate de comite para readiness. Solo documentacion de producto.
---

# Definir PRD (Internal Module)

Read `references/pid-prd-standard.md` and `references/memory-protocol.md` before editing.

## Objective
Create or update PRD documents as a combined senior PM + senior UX + Tech Lead function.
Use a single PRD model and manage state transitions coherently.

## Non-negotiable rules
- Modify only product documentation files.
- Never implement code changes.
- Use a single PRD model (no separate PRD document types).
- Enforce PRD states: `DRAFT`, `TO REFINE` (optional), `READY`, `QA`, `DONE`.
- If a `DONE` PRD needs real change, create a new PRD.
- Preserve semantics: PID is canonical current specification; PRD is historical delta.
- If PRD changes PID requirements, document transition (`before -> after`) and mark PID sync intent for closure.
- If `visual_slice=true`, preserve references to `ui_review_pack`, visual acceptance criteria, and visual implementation notes.
- Maintain naming convention `PRD-<slug>-01.md`.
- Stop and ask on contradictions, missing definitions, PRD-state ambiguity, or mixed disconnected scope.
- Use user input language by default; use English when language is unclear.

## Committee readiness gate rules (`TO REFINE -> READY`)
- Committee members: `PO`, `UX`, `Tech Lead`.
- Vote weights: `PO=1`, `UX=1`, `Tech Lead=2`.
- Default rule: unanimity to move to `READY`.
- Register `vote_iteration_count`; enforce `MAX_VOTE_ITERATIONS=3`.
- If iterations 1-2 fail unanimity: keep `TO REFINE` and raise blocking question.
- If iteration 3 fails unanimity: present `dissent-summary` + consequences to user.
- If user accepts consequences, continue via `user-risk-override` and register risk.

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
5. Ask blocking questions before writing.
6. Draft or update PRD content, metadata, acceptance criteria, and traceability.
7. If `visual_slice=true`, include visual evidence references, visual acceptance criteria, and post-implementation visual review requirement.
8. If PRD modifies PID requirements, add `Cambios a requisitos del PID` entries:
- requisito,
- texto/criterio anterior,
- texto/criterio nuevo,
- motivo.
9. Record intended PID updates; apply synchronization in closure workflow after validated implementation.
10. If user approves behavior adaptation, read/write project memory in `<project-root>/.agent-behaviour-memory/`.

## Output format
Return a brief checklist including:
- Operation selected and why.
- PRD state detected (or requested) and evidence.
- Findings (coherence / compatibility / completeness).
- Readiness gate result when applicable (`vote_record`, `weighted_result`, `unanimity_result`, `readiness_decision`).
- Open questions (if any).
- Document changes applied.
- Risks or attention points.
