# Self-Reference Operating Contract (`product-coach` over `product-coach`)

## Purpose
Avoid phase confusion when defining and evolving the same skill that is executing the workflow.

## Active lock
- `phase_lock=definition` by default.
- While `phase_lock=definition` is active, only definition artifacts can be edited.
- Current session lock: `phase_lock=definition` for new work. The scoped implementation/closure of `PRD-product-coach-v4-story-planning-review-efficiency-01` completed on `2026-11-28`; its accepted W7 closure does not unlock another PRD, implementation-code commits, adapters resumption or historical/snapshot migration.
- Completed scoped closure authorization: on `2026-11-28`, explicit stakeholder acceptance ("Acepto el resultado, termina el trabajo") authorized applying this PRD's approved PID delta, marking it DONE, a documentation-only closure commit (PID and this PRD), and cleanup of only its temporary artifacts after the durable decision check. Documentation commit: `b9661e66234e65fea3c7470a7b1d50725bba8aa5`; implementation remains uncommitted.
- Subsequent VCS authorization on `2026-11-28`: stakeholder explicitly requested "comitea y mergea a main". This authorizes committing the accepted SPR implementation remaining in this worktree and integrating its history into local `main`. It does not authorize a push, new implementation, adapters resumption or changes to other worktrees. The earlier uncommitted-code restriction records the state and authorization at documentary closure, not this subsequent grant.
- Initial implementation authorization on `2026-11-27`: PRD READY, readiness unanimity and explicit implementation request; before the subsequent acceptance, no commits or PID closure were authorized.
- Previous scoped implementation lock: `PRD-product-coach-v4-architecture-split-01` (`2026-11-19`, READY + unanimous vote + "planifica e implementa" + plan approval). Other PRDs are not unlocked by the current request.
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
