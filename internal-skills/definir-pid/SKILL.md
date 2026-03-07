---
name: definir-pid
description: Modulo interno para definir o actualizar un PID como especificacion canonica vigente del area, cubriendo problema, objetivos, alcance, casos de uso y requisitos RF/RN/DD con coherencia frente a PRDs, estados de PRD y comportamiento implementado.
---

# Definir PID (Internal Module)

Read `references/pid-prd-standard.md` and `references/memory-protocol.md` before editing.

## Objective
Define or update the PID as the canonical current specification of a product area.
Capture the `what` (requirements, rules, use cases) without implementation planning or low-level solution details.

## Non-negotiable rules
- Modify only product documentation files.
- Never implement code changes.
- Treat PID as the canonical current specification of the area.
- Keep focus on product behavior and requirements, not implementation tasks.
- `ui-problem-framed` outputs may be used as evidence when they still describe user-facing friction or unmet need rather than solution details.
- Enforce numbering conventions `RF-xxx`, `RN-xxx`, `DD-xxx`.
- Maintain minimal coverage status when available (`pending`, `partial`, `covered`) to support the hybrid PID model.
- Validate coherence with related PIDs, PRDs (all states), and implemented behavior before editing.
- Stop and ask when contradictions, ambiguities, or missing scenarios exist.
- Use user input language by default; use English when language is unclear.

## Workflow
1. Discover candidate product docs and project context using heuristics from `references/pid-prd-standard.md`.
2. Identify canonical files for the target product area; ask if multiple candidates conflict.
3. Analyze business problem, actors, scenarios, and scope boundaries.
4. Evaluate internal/external coherence: PID draft, related PRDs/history, and implemented behavior.
5. Ask blocking questions until scope and requirements are consistent and complete.
6. Create or update PID sections with traceable requirements, use cases, and coverage status metadata where applicable.
7. If user approves behavior adaptation, read/write project memory in `<project-root>/.agent-behaviour-memory/`.

## Output format
Return a brief checklist (free structure) including:
- Findings (coherence / compatibility / completeness).
- Open questions (if any).
- Document changes applied.
- Coverage-state implications (if relevant).
- Risks or attention points.
