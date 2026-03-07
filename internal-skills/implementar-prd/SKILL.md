---
name: implementar-prd
description: Modulo interno para planificar e implementar cambios en modo full (PRD READY) o lite (Change Contract aprobado), con planner dual-layer obligatorio, analisis de compatibilidad cuando aplique y control estricto de limites de tarea.
---

# Implementar PRD / Change Contract (Internal Module)

Read `references/pid-prd-standard.md` and `references/memory-protocol.md` before implementation.

## Objective
Plan and implement product changes through:
- `full` flow: PRD in state `READY`.
- `lite` flow: approved Change Contract.

Maintain coherence with PID, strict task-boundary discipline, and explicit traceability to requirements.

## Canonical implementation protocol
Apply this protocol as canonical behavior:
- Input: canonical PID + (`PRD READY` or approved `Change Contract`) + related evidence.
- Analyze critically before closing the plan.
- Detect contradictions, ambiguities, compatibility risks, and uncovered requirements.
- Ask clarifying questions when needed.
- Treat PRD/contract as live spec before implementation: propose required text changes first.
- Produce one continuous plan: analysis -> spec consolidation -> technical planning -> execution.
- Keep explicit traceability between PID/spec requirements and implementation tasks.
- Do not assume unstated requirements.

## Non-negotiable rules
- Confirm execution artifact validity before implementation:
- `full`: PRD state must be `READY`.
- `lite`: Change Contract must be `APPROVED` and include:
- `change_contract_id` + `pid_baseline_ref`,
- `visual_slice` status,
- `brief_completeness_score >= 0.85`,
- `scope_freeze_status=frozen` or explicit user assumption-based go-ahead,
- triad validation (`PO=approve`, `Tech Lead=approve`, `UX=approve` or `UX=n/a` with rationale),
- `user_approval=approved`.
- If `visual_slice=true`, require:
- `ui_review_pack_ref`,
- `ui_acceptance_criteria`,
- `review_verdict=ui-ready-for-visual-implementation` before coding.
- Keep awareness of the full approved plan during execution, not only the current task.
- Define and respect task boundaries (`in-scope`, `out-of-scope`, dependencies, done criteria) before each task.
- Do not execute work from later tasks unless it is a hard blocker approved through replan.
- Log discovered future-scope work in deferred list (parking lot) instead of implementing opportunistically.
- If current task requires crossing into later-task scope, stop, explain, and request replan/approval.
- Run post-task reconciliation before next task.
- Always activate planner mode before any implementation analysis or code change.
- Planner dual-layer policy:
- `global` planner (Tech Lead) mandatory for every implementation.
- `local` planner per slice mandatory for parallel/handoff or `R >= 5`; optional otherwise.
- Report `planner_transport` (`native-planner` or `text-fallback`) and fallback reason when applicable.
- Validate coherence PID <-> spec <-> implemented behavior before code changes.
- Request explicit user confirmation before coding unless pre-authorized direct implementation.
- If a task proposes reversing a prior decision, require `decision-supersedes` metadata:
- `supersedes_decision_id`
- `new_evidence_refs`
- `impact_assessment`
- Without valid metadata, keep prior decision and escalate.
- Never use one PRD to modify another PRD.
- Use user input language by default; use English when language is unclear.

## Anti-loop safeguards (runtime)
- `MAX_REPLAN_CYCLES=3`
- `MAX_QA_FIX_CYCLES=3`
- `MAX_ACK_REJECTIONS=2`
- `MAX_HOTSPOT_COLLISIONS=2`
- `MAX_EVIDENCE_ROUNDS=2`
- `MAX_DECISION_REVERSALS=2` (third reversal attempt without incremental evidence escalates and blocks further reversals in same iteration)
- On threshold breach, stop and escalate decision to user with options and tradeoffs.

## Execution workflow
0. Activate planner mode before any implementation analysis or code change.
1. Discover relevant docs/context and identify flow (`full` or `lite`).
2. Build requirement map from PID to PRD/contract requirements and acceptance criteria.
3. Run coherence, compatibility, and completeness checks against existing behavior.
4. Ask blocking questions and resolve them.
5. Update PRD/contract text if needed and confirm final implementation scope.
6. Produce detailed implementation plan with file-level task mapping, task boundaries, and order.
7. Before each task, restate current-task boundary and remaining-task context.
8. Request explicit implementation confirmation (unless pre-authorized).
9. Execute only current task, deferring later-task work unless approved as blocker exception.
10. Run post-task reconciliation and emit per-task status block.
11. If shared foundation is discovered, stop and propose replan to extract foundation task.
12. Full flow only: transition PRD state from `READY` to `QA` after complete implementation evidence.
13. Record pending PID sync items (if any) for closure flow.
14. Lite flow only:
- Ensure commits reference `change_contract_id` and `pid_baseline_ref`.
- Prepare QA handoff against `PID + Change Contract`.
- If any lite validation gate is missing during execution, stop and escalate back to Product Coach clarification/contract refinement.
15. If `visual_slice=true`, require `post-implementation-review` before QA:
- request screenshot/equivalent evidence when available,
- allow review without screenshot only with explicit lower-confidence note,
- do not present visual work as QA-ready without `review_verdict=ui-validated-for-qa` or explicit `user-risk-override`.
16. If user approves behavior adaptation, read/write project memory in `<project-root>/.agent-behaviour-memory/`.

## Output format
Return a detailed plan/report with:
- Flow selected (`full` or `lite`) and evidence.
- Requirement traceability table.
- PRD/contract adjustments applied.
- Ordered technical tasks.
- Dependencies.
- Risks and mitigations.
- Confirmation checkpoint before coding.
- Planner activation checkpoint.
- `planner_transport` and fallback reason when applicable.
- Task boundary checkpoints (per task).
- Deferred items and blocker exceptions.
- Post-task reconciliation notes.
- Visual-review handoff/status when `visual_slice=true`:
- `ui_review_pack_ref`
- `pre_review_verdict`
- `post_review_verdict`
- `visual_evidence_status`
- `user-risk-override` if evidence is missing
- Per-task execution status block schema:
- `current_task`, `boundary`, `deferred_items`, `cross_task_exceptions`, `reconciliation_notes`.
- Compatibility/transition assessment:
- `compatibility_impact`, `transition_required`, `before -> after`, regression risks, mitigations.
- Full flow: PRD state transition result (`READY -> QA` or explicit non-transition reason).
- Lite flow: QA handoff and traceability evidence (`change_contract_id`, `pid_baseline_ref`).
