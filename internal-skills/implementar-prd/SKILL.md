---
name: implementar-prd
description: Modulo interno para planificar e implementar un PRD en estado READY con modo planificador obligatorio, cuando el cambio no requiere analisis de compatibilidad intensivo sobre comportamiento ya implementado. Mantiene coherencia con PID y control de limites de tarea.
---

# Implementar PRD (Internal Module, Standard Mode)

Read `references/pid-prd-standard.md` and `references/memory-protocol.md` before implementation.

## Objective
Plan and implement a `READY` PRD using standard implementation mode.
Use this mode when the PRD does not require a compatibility-focused implementation path over already implemented behavior.

## Canonical implementation protocol
Apply this protocol as canonical behavior:
- Input: canonical PID + PRD (`READY`) and related evidence.
- Analyze PID and PRD critically before closing plan.
- Detect contradictions, ambiguities, compatibility risks, and uncovered requirements.
- Ask clarifying questions when needed.
- Treat PRD as a live document before implementation: propose required text changes first.
- Produce one continuous plan: analysis -> PRD consolidation -> technical planning -> execution.
- Keep explicit traceability between PID/PRD requirements and plan tasks.
- Do not assume unstated requirements.
- Plan output must include PRD adjustments, ordered technical tasks, dependencies, and risks.

## Non-negotiable rules
- Confirm PRD state is `READY` before implementation; if not, stop and reroute.
- Keep awareness of the full approved plan during execution, not only the current task.
- Define and respect task boundaries (`in-scope`, `out-of-scope`, dependencies, done criteria) before executing each task.
- Do not execute work that belongs to later tasks unless it is a hard blocker and has been explicitly approved via replan/confirmation.
- Log discovered future-scope work in a deferred list (parking lot) instead of implementing it opportunistically.
- If current task requires crossing into later-task scope, stop, explain, and request replan or explicit approval.
- Run post-task reconciliation before starting the next task to detect accidental scope consumption from later tasks.
- Always activate planner mode before starting any implementation task (analysis, planning, or coding).
- Validate coherence PID <-> PRD <-> implemented behavior before any code change.
- Collect all needed clarifications; then request explicit user confirmation before coding.
- Skip confirmation only when user explicitly pre-authorized direct implementation.
- Do not finalize PID synchronization here; record pending PID sync items for closure (`QA -> DONE`) if the PRD changes PID requirements.
- Never use one PRD to modify another PRD.
- Use user input language by default; use English when language is unclear.

## Execution workflow
0. Activate planner mode before any implementation analysis or code change.
1. Discover relevant product docs and context heuristically.
2. Confirm PRD state is `READY` and build requirement map from PID requirements to PRD requirements and acceptance criteria.
3. Run coherence, compatibility, and completeness checks against existing code behavior.
4. Ask blocking questions and resolve them.
5. Update PRD text if needed (live PRD) and confirm final implementation scope.
6. Produce detailed implementation plan with file-level task mapping, task boundaries, and explicit task order.
7. Before each task, restate current-task boundary and remaining-task context.
8. Request explicit implementation confirmation (unless pre-authorized).
9. Execute only the current task, deferring later-task work unless approved as a blocker exception.
10. Run post-task reconciliation (what changed, what remains, whether later-task scope was touched) and emit a per-task status block (`current_task`, `boundary`, `deferred_items`, `cross_task_exceptions`, `reconciliation_notes`).
11. If a shared foundation is discovered, stop and propose replan to extract it as its own task before continuing.
12. Transition PRD state recommendation from `READY` to `QA` after implementation output is complete and validation evidence exists.
13. Record pending PID synchronization items (if any) for closure flow.
14. If user approves behavior adaptation, read/write project memory in `<project-root>/.agent-behaviour-memory/`.

## Output format
Return a detailed plan/report with:
- Requirement traceability table.
- PRD adjustments applied.
- Ordered technical tasks.
- Dependencies.
- Risks and mitigations.
- Confirmation checkpoint before coding.
- Planner mode activation checkpoint (confirmed before implementation work).
- Task boundary checkpoints (per task).
- Deferred items (parking lot) and blocker exceptions.
- Post-task reconciliation notes.
- Per-task execution status block schema (repeat per task): `current_task`, `boundary`, `deferred_items`, `cross_task_exceptions`, `reconciliation_notes`.
- PRD state transition recommendation (`READY -> QA`) and pending PID sync notes.
