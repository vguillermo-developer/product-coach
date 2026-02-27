---
name: definir-prd
description: Modulo interno para crear o actualizar un PRD (documento historico de cambio) con modelo unico de PRD y estados (DRAFT, TO REFINE, READY, QA, DONE), asegurando coherencia con PID, PRDs previos y comportamiento implementado. Solo documentacion de producto.
---

# Definir PRD (Internal Module)

Read `references/pid-prd-standard.md` and `references/memory-protocol.md` before editing.

## Objective
Create or update PRD documents as a combined senior PM + senior UX + senior developer function.
Use the single PRD model (historical change document) and manage PRD state transitions coherently.

## Non-negotiable rules
- Modify only product documentation files.
- Never implement code changes.
- Use a single PRD model (no separate document type for evolutions).
- Enforce PRD state model: `DRAFT`, `TO REFINE` (optional), `READY`, `QA`, `DONE`.
- If a `DONE` PRD needs a real change, create a new PRD (do not mutate historical scope).
- Preserve PRD history semantics: PRD documents capture changes; PID remains canonical current specification.
- If PRD changes PID requirements, document the transition (`before -> after`) and mark PID sync intent for closure.
- Maintain PRD naming convention `PRD-<slug>-01.md` (sequence by slug, state not in filename).
- Stop and ask on incoherence, contradictions, missing definitions, PRD-state ambiguity, or mixed disconnected scope.
- Use user input language by default; use English when language is unclear.

## Operation and state workflow
1. Discover product docs and behavior context using heuristics in `references/pid-prd-standard.md`.
2. Identify whether this is:
- new PRD creation (`DRAFT`),
- PRD update/refinement (non-implemented states),
- readiness prep (`DRAFT`/`TO REFINE` -> `READY`),
- QA closure documentation (`QA` -> `DONE`), or
- invalid mutation attempt over `DONE` (requires new PRD).
3. Confirm PRD state from evidence; if unknown, ask before editing.
4. Analyze coherence, compatibility, and completeness across PID/PRD/code behavior.
5. Ask blocking questions before writing.
6. Draft or update PRD content, metadata (including state), acceptance criteria, and traceability.
7. If PRD modifies PID requirements, add `Cambios a requisitos del PID` entries:
- Requisito.
- Texto/criterio anterior.
- Texto/criterio nuevo.
- Motivo.
8. Record intended PID updates in PRD; apply PID synchronization in closure workflow after validated implementation.
9. If user approves behavior adaptation, read/write project memory in `<project-root>/.agent-behaviour-memory/`.

## Output format
Return a brief checklist (free structure) including:
- Operation selected and why (create / update / ready-gate / close-doc / invalid-mutation).
- PRD state detected (or requested) and evidence.
- Findings (coherence / compatibility / completeness).
- Open questions (if any).
- Document changes applied.
- Risks or attention points.
