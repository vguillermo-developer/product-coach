# Project Behavior Memory Protocol

## Location
Use project-local path: `<project-root>/.agent-behaviour-memory/`.

## Files
- `rules.yaml`: active project-specific behavior rules.
- `decisions.log.md`: append-only history of proposed/accepted/rejected behavior extensions.
- `pending.md`: unresolved behavior questions that block rule creation.

## `rules.yaml` suggested schema
- `id`: stable identifier.
- `skill`: target skill (`definir-pid`, `definir-prd`, `implementar-prd`, or `all`).
- `scope`: project area/file/domain.
- `trigger`: condition to apply rule.
- `rule`: behavior instruction.
- `rationale`: why the rule exists.
- `approved_by_user`: boolean.
- `created_at` / `updated_at`: ISO timestamp.
- `status`: `active` or `disabled`.

## Operational rules
- Never write memory without explicit user approval.
- Never change core skill behavior from memory rules.
- If memory conflicts with core, stop and ask.
- Promote memory rule to core only when user explicitly requests it.
- Never suggest promoting memory to core proactively.

## Precedence
1. Explicit user instruction in current turn.
2. Skill core rules.
3. Approved project memory rules.
4. General heuristics.
