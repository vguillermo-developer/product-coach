# Self-Reference Operating Contract (`product-coach` over `product-coach`)

## Purpose
Avoid phase confusion when defining and evolving the same skill that is executing the workflow.

## General boundary: self-development versus product behavior

Using Product Coach to develop itself is an intentional working and testing
exception of this repository. It must not become a generic product requirement
or distributed behavior, and consumer projects must not be required to reproduce
this self-hosting setup.

Keep the product under development, its frozen operating toolset and consumer
project artifacts separate. Do not promote local bootstrap, workarounds or test
arrangements into the product merely because they are useful here. Any resulting
general product improvement must be justified for intended consumer use and pass
the normal definition, review and acceptance gates.

Installation and integration concern Product Coach's own package. Skills, agents
or tools developed within consumer projects remain those projects' responsibility,
not an implicit Product Coach extension-provisioning feature.

This boundary applies to every PRD and session in this repository. Root
`AGENTS.md` carries the same rule for future sessions; neither file is a
distributed Product Coach runtime instruction.

## Frozen project-local runtime (stakeholder instruction, 2026-11-23)

**Scope: this repository's development only.** Do not propagate this operating
exception into Product Coach's canonical prompts, rules, workflows, adapter
templates, distributed payloads or installations in other projects. Installation
and refresh writes must stay under this repository; never use the user's home,
global harness directories or official release locations.

When developing this repository, execute Product Coach from the local installed
working copy described in `.productcoach/local-toolset/README.md`, not from the
live product sources. Root `AGENTS.md` supplies the session bootstrap.

- `.productcoach/local-toolset/ACTIVE.json` selects the release for new work.
  A per-work pin selects a fixed release for existing work and all its roles.
- Resolve and verify that release before loading its `SKILL.md`; all role,
  workflow, internal-skill and runtime-tool paths use that ProductCoach root.
- The project root remains this repository for implementation, product
  documents, configuration, progress and telemetry. Reading live product code
  for development is distinct from executing it as the operating toolset.
- Installed snapshots are copied bytes, not source links. They are not updated
  during implementation; no live source edits change an existing release.
- After an accepted PRD reaches `DONE` and closure completes, promote only the
  reviewed/accepted runtime using the local helper. Validation precedes active
  pointer replacement. Keep old snapshots and pins for existing parallel work.
  If unrelated runtime WIP prevents a coherent accepted update, preserve the
  current release and report the deferred update.
- The initial bootstrap is an operational copy of the currently available
  runtime; it is not acceptance of unfinished adapter generation, installation
  conformance or the current PRD, nor an official product release. Exclude the
  unfinished generator and new native adapter builds from the operating runtime;
  never replace a global/stable release with this local working copy.
- These instructions explicitly authorize project-local installation and its
  closure refresh protocol. They do not authorize a further S2 correction/review
  cycle, alter PRD gates, or grant commits/global installation/permission changes.

The local refresh is an explicit closure action by the executing agent, not an
automatic filesystem watcher. A missing or altered snapshot must be reported,
not silently replaced with a live or external toolset.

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
