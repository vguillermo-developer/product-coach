# Self-Reference Operating Contract (`product-coach` over `product-coach`)

## Purpose
Avoid phase confusion when defining and evolving the same skill that is executing the workflow.

## Active lock
- `phase_lock=definition` by default.
- While `phase_lock=definition` is active, only definition artifacts can be edited.
- Current session lock: `phase_lock=implementation` for `PRD-product-coach-v4-architecture-split-01` only (unlocked on `2026-11-19`: PRD `READY` + `unanimity_result=pass` + explicit stakeholder request "planifica e implementa" + plan approval). Other v4 PRDs remain under `phase_lock=definition`.
- Previous lock: `phase_lock=definition` (set on `2026-11-19` to start v4 definition).
- Previous lock: `phase_lock=implementation` (unlocked on `2026-03-03` after `PRD:READY` + committee pass + explicit implementation request from user).

## Allowed paths in `phase_lock=definition`
- `/Users/domn/personal_repos/skills/product-coach/docs/product/**`
- `/Users/domn/personal_repos/skills/product-coach/.productcoach/**`

## Blocked paths in `phase_lock=definition`
- `/Users/domn/personal_repos/skills/product-coach/SKILL.md`
- `/Users/domn/personal_repos/skills/product-coach/references/**`
- `/Users/domn/personal_repos/skills/product-coach/internal-skills/**`

## Unlock conditions for implementation phase
All conditions are required:
- Target PRD state is `READY`.
- Readiness evidence exists in the PRD:
- `vote_record`
- `unanimity_result=pass`
- explicit and non-ambiguous user implementation request (natural language is valid; no literal command is required).

## Command interpretation policy
- `adelante` and `vamos` do not change phase; they continue within current `phase_lock`.
- `adelante`/`vamos` are valid as unlock request only when they are an explicit response to a direct implementation-start confirmation in the same thread context.
- If phase is ambiguous, stop and ask before editing.

## Pre-edit guard
- Before each edit, state target file and why it is allowed by the active lock.

## Effective date
- Effective from: `2026-02-28`
- Scope: current repository and current conversation unless superseded by explicit user instruction.
