---
id: W0
name: Project Kick-off
kind: workflow
status: ready
owner_prd: PRD-product-coach-v4-project-kickoff-01
owner: A1
participants: [A1, A4]
entry_criteria:
- Intake & Discovery (W1) or Definition (W8.1) found no valid .productcoach/config.yaml (tools/project_config.py entry)
- Or the stakeholder asks A1 for a kick-off or a configuration change (routing label kickoff-request)
exit_criteria:
- .productcoach/config.yaml exists and tools/project_config.py validate passes
- Approved project standard files written under standards.path and valid (tools/standards.py validate --project)
- Stakeholder informed; the interrupted W1 or W8.1 resumes
steps:
- step_id: W0.1
  name: Configuration check
  actor: [A1]
  skill: [configure-project]
  required_mode: ask
  write_scope: none
  inputs:
  - .productcoach/config.yaml when present
  - tools/project_config.py validate result
  - stakeholder request for a kick-off when explicit
  - open work items (PRDs in W4..W6)
  outputs:
  - config_state (missing, valid, invalid) with the validate errors
  - kickoff_mode (create, edit)
  - warning when a PRD is in W4..W6
- step_id: W0.2
  name: Path choice
  actor: [A1]
  skill: [configure-project]
  required_mode: ask
  write_scope: none
  condition: config_state=missing
  inputs:
  - config_state
  - minimal configuration (core/schemas/project_config.v1.yaml)
  outputs:
  - stakeholder path choice (kickoff or defaults)
  - stakeholder_decision (defaults is the approval and goes to W0.6)
- step_id: W0.3
  name: Models
  actor: [A1]
  skill: [configure-project]
  required_mode: ask
  write_scope: none
  inputs:
  - tools/project_config.py effective (values with source project or default, offered_models)
  - default tier table (core/models.md)
  - adapters/<harness>/models.yaml when present
  outputs:
  - models key changes (profile, tiers remap, per agent or overlay tier or concrete model)
- step_id: W0.4
  name: Technology and standards
  actor: [A4]
  skill: [configure-project]
  required_mode: plan
  write_scope: none
  inputs:
  - handoff from A1 (kickoff_mode, effective standards values, stakeholder answers)
  - tools/project_config.py detect (existing repositories)
  - default standards (standards/README.md)
  - rejection_feedback when re-entering
  outputs:
  - detected stack facts, each with its evidence files
  - questions for A1 (intended technology in empty repositories)
  - proposed standards.path, inherit_defaults, replaced or extended defaults
  - draft project standard files (stack.md STD-STK, project.md STD-PRJ)
- step_id: W0.5
  name: Review and approval
  actor: [A1]
  skill: [configure-project]
  required_mode: ask
  write_scope: none
  inputs:
  - models key changes
  - A4 proposal and draft standard files
  outputs:
  - complete proposal shown to the stakeholder (key, before, after, source; drafts)
  - stakeholder_decision (accept, or reject with the requested changes)
- step_id: W0.6
  name: Write and validate
  actor: [A4]
  skill: [configure-project]
  required_mode: agent
  write_scope: config
  condition: approved draft project standard files
  inputs:
  - approved draft project standard files
  - approved standards.path
  outputs:
  - project standard files under the approved standards.path (validated by the A1 set and validate that follow)
- step_id: W0.6
  name: Write and validate
  actor: [A1]
  skill: [configure-project]
  required_mode: agent
  write_scope: config
  inputs:
  - approved key changes, or the defaults path choice
  - stakeholder confirmation when an invalid file is replaced with defaults
  outputs:
  - .productcoach/config.yaml written (write-default or set with the approved keys only)
  - passing tools/project_config.py validate
gate: tools/project_config.py validate passes after W0.6; nothing written before the W0.5 approval except on the defaults path
on_accept: configuration valid; the stakeholder is informed and the interrupted W1 or W8.1 resumes (or terminal for an explicit kick-off request)
on_reject: stakeholder changes in W0.5 return to W0.3 or W0.4 with rejection_feedback; a validate failure in W0.6 returns to the owning writer
limits: [MAX_QUESTION_ROUNDS, MAX_ACK_REJECTIONS]
accept_targets: [W1, W8, terminal]
reject_targets: [W0]
telemetry_events: [step_start, step_end, handoff, mode_switch, permission_blocked, stakeholder_decision, limit_reached]
---

# W0 Project Kick-off

## Purpose
Initialize, once per project, everything a project can already configure:
model assignment and engineering standards, including the project technology,
decisions, and notes, recorded as project standard files under
`standards.path`. Running the kick-off again edits the existing configuration.
It adds no new configurable setting (`SD-KO-002`). Product Coach (`A1`) guides
the stakeholder; Tech Lead (`A4`) proposes technology and standards through
`A1`.

## Steps

| Step | Name | Actor | Skill | required_mode | write_scope | Outputs |
|---|---|---|---|---|---|---|
| `W0.1` | Configuration check | `A1` | `skills/configure-project` | `ask` | - | `config_state` (`missing` / `valid` / `invalid`) with the `validate` errors, kick-off mode (`create` / `edit`), warning when a PRD is in `W4`..`W6` |
| `W0.2` | Path choice | `A1` (only when `missing`) | `skills/configure-project` | `ask` | - | `kickoff` or `defaults`; `defaults` is the approval and goes straight to `W0.6` with the minimal configuration |
| `W0.3` | Models | `A1` | `skills/configure-project` | `ask` | - | `profile` and model key changes; tiers for every harness, concrete models only from an existing adapter mapping |
| `W0.4` | Technology and standards | `A4` | `skills/configure-project` | `plan` | - | Detected stack with evidence files, `standards.path`, `inherit_defaults`, draft `stack.md` and `project.md` |
| `W0.5` | Review and approval | `A1` | `skills/configure-project` | `ask` | - | Complete proposal and `stakeholder_decision` |
| `W0.6` | Write and validate | `A4` (approved drafts) | `skills/configure-project` | `agent` | `config` | Project standard files under the approved `standards.path`, written first |
| `W0.6` | Write and validate | `A1` | `skills/configure-project` | `agent` | `config` | `.productcoach/config.yaml` and a passing `validate` |

Sequencing:
- `W0.1` always runs first. `missing` -> `W0.2` (`create` mode); `valid` or
  `invalid` -> `W0.3` (`edit` mode). For `invalid`, `A1` cites the `validate`
  errors.
- `W0.2` `defaults` -> `W0.6` (`A1`, `write-default`); `kickoff` -> `W0.3`.
- In `W0.6`, `A4` writes the approved standard files first, so the approved
  `standards.path` exists; then `A1` runs `set` and `validate`, which also
  checks the project standard files.
- `W0.3` -> `W0.4` (`handoff` `A1` -> `A4`) -> `W0.5` (`handoff` `A4` -> `A1`).
  `A4` questions for the stakeholder travel in its handoff; `A1` relays them and
  returns the answers in a new handoff.
- `W0.5` `accept` -> `W0.6`; `reject` -> `W0.3` (models) or `W0.4` (`A1` rejects
  the `A4` proposal with `rejection_feedback`).
- In `edit` mode, `A1` shows the effective configuration with each value's source
  (`tools/project_config.py effective`) and asks only about what the stakeholder
  wants to change; only those keys are written (`set`).

## Kick-off modes
- `create`: no configuration exists; every topic is asked.
- `edit`: a configuration exists (valid or invalid). Values the stakeholder does
  not change stay as they are; values never set stay inherited.

## Gate
- Nothing is written before the `W0.5` approval, except on the `defaults` path,
  where the `W0.2` choice is the approval (`KO-006`).
- An invalid configuration is replaced with defaults only after an explicit
  stakeholder confirmation (`write-default --force`).
- After `W0.6`, `tools/project_config.py validate` passes.

## On accept
- The stakeholder is informed of the written files. The interrupted `W1` or
  `W8.1` resumes; an explicit kick-off request ends here (`terminal`).

## On reject
- Stakeholder changes in `W0.5` return to `W0.3` or `W0.4` with
  `rejection_feedback` (handoff contract, `workflows/README.md`).
- A `validate` failure in `W0.6` returns to the owning writer with the error and
  its key path.
- At `MAX_QUESTION_ROUNDS`, `A1` escalates to the stakeholder (`core/limits.md`)
  and offers the `defaults` path when no configuration exists.

## Models
- `W0.3` offers tiers for every harness. Concrete model IDs are offered only for
  a harness whose `adapters/<harness>/models.yaml` exists, and only the models it
  lists (`KO-008`). `validate` rejects a concrete model for a harness without a
  mapping and names the missing mapping. While
  `PRD-product-coach-v4-harness-adapters-01` is not implemented, no mapping
  exists, so the kick-off offers tiers only; the mappings are picked up when they
  land.

## Roster and parallelism
- Owner: `A1`; participant: `A4`.
- `A4` never addresses the stakeholder (`P-01`, `KO-013`).
- Parallelism: none; sequential. `A4` may run as a sub-agent or in a sequential
  context pack.

## Limits
`MAX_QUESTION_ROUNDS` per run, `MAX_ACK_REJECTIONS` (values in
`core/limits.md`).

## Telemetry
`work_id=kickoff`, one `trace_id` per run, standard step events for
`W0.1`..`W0.6`, `handoff` events for the `A1`/`A4` boundaries, and
`stakeholder_decision` for the path choice and the approval
(`skills/record-telemetry`, `KO-012`).
