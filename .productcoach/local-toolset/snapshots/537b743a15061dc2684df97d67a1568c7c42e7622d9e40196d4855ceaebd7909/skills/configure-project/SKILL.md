---
name: configure-project
description: Check, create, or edit the mandatory project configuration (.productcoach/config.yaml and the project standard files) in Project Kick-off (W0) with tools/project_config.py, including read-only stack detection and draft project standards.
kind: skill
status: ready
owner_prd: PRD-product-coach-v4-project-kickoff-01
used_by: [A1, A4]
loads: [core/schemas/project_config.v1.yaml, core/models.md, standards/README.md]
---

# Configure Project

## Purpose
Every project starts from an explicit, validated configuration
(`core/schemas/project_config.v1.yaml`). This skill runs the steps of Project
Kick-off (`W0`, `workflows/W0-project-kickoff.md`): Product Coach (`A1`) owns the
configuration check, the model questions, the review with the stakeholder, and
`.productcoach/config.yaml`; Tech Lead (`A4`) owns the technology and standards
proposal and the project standard files. It covers only what a project can
already configure (`models`, `standards`, and project standard files for
technology, decisions, and notes); it adds no new setting (`SD-KO-002`).

## Tool location
`tools/project_config.py` in the Product Coach skill root, run against the
target project (`--project <root>`, default the current directory). Output is
JSON; exit code `0` on success, `1` otherwise.

| Command | Use |
|---|---|
| `entry W1\|W8` | Entry check of Intake & Discovery (`W1`) and Definition (`W8.1`): starts only with a valid configuration; otherwise routes to `W0` with `kickoff_mode` |
| `validate` | All checks of `project_config.v1`; each error names its key path |
| `effective` | Effective configuration, each value with its source (`project` \| `default`), and the models offered per harness |
| `write-default [--force]` | Writes exactly the minimal configuration; `--force` replaces an existing file and is used only after explicit stakeholder confirmation |
| `set KEY=VALUE ... [--unset KEY]` | Applies only the approved keys, validates the result, and writes it only when valid; `--unset` returns a key to its default |
| `detect` | Read-only stack detection; every fact cites its evidence files |

## Configuration check (`W0.1`, `A1`)
1. Run `validate`. The result sets `config_state`: `missing`, `valid`, or
   `invalid`, and the kick-off mode: `create` when missing, `edit` otherwise.
2. A kick-off requested by the stakeholder while a configuration exists runs in
   `edit` mode (routing table, `workflows/README.md`).
3. `invalid`: cite the `validate` errors and continue in `edit` mode. The file
   is never replaced with defaults without an explicit stakeholder confirmation.
4. When a PRD is in `W4`..`W6`, warn the stakeholder: a PRD that has passed `W4`
   keeps the `standards_effective` it recorded; model changes apply from the next
   step and are visible in telemetry through `model_profile` (`Q-KO-003`).

## Path choice (`W0.2`, `A1`, only when `missing`)
Offer two paths in one closed question: `kickoff` (recommended) or `defaults`.
`defaults` is the approval: go straight to Write and validate (`W0.6`), where
`write-default` writes exactly:

```yaml
schema: project_config.v1
models:
  profile: default
```

## Models (`W0.3`, `A1`)
1. In `edit` mode, show `effective`: each value with its source; ask only about
   what the stakeholder wants to change. In `create` mode, ask every topic.
2. Present the default tier table (`core/models.md`) and, per harness, what
   `effective` lists in `offered_models`: tiers always; concrete model IDs only
   for a harness whose `adapters/<harness>/models.yaml` exists, and only the
   models it lists (`KO-008`). Without a mapping, offer tiers only.
3. The stakeholder may keep the defaults, rename `models.profile`, remap a tier
   (`models.tiers`), or set a tier or concrete model per agent or overlay
   (`models.agents`). Record the answers as key changes; write nothing yet.

## Technology and standards (`W0.4`, `A4`)
`A4` receives a `handoff` from `A1` with the kick-off mode, the effective
`standards` values, and the stakeholder answers so far. `A4` never addresses the
stakeholder; its questions return to `A1` in the handoff (`P-01`, `KO-013`).
1. Existing repository: run `detect`. Detected facts are evidence, not
   decisions; every fact keeps its evidence files. Nothing in the repository
   changes (`KO-005`).
2. Empty repository (`empty: true`): send `A1` the questions about the intended
   technology instead of detecting it.
3. Propose `standards.path` (default `docs/engineering/standards/`),
   `inherit_defaults`, which default standards to replace (same file name) or
   extend (new file), and draft project standard files in the format of
   `standards/README.md`:
   - `stack.md` (`id: STD-STK`): technology (languages, runtimes, frameworks,
     package managers, build, test, lint, and format tools, CI), one rule per
     fact, each rationale citing its evidence file;
   - `project.md` (`id: STD-PRJ`): project decisions and project-specific notes.
   Both extend the defaults, because no default file has these names
   (`Q-KO-002`). A project rule with a default rule ID replaces that rule;
   `level: off` with a rationale disables it (precedence: `standards/README.md`).
4. Return the proposal to `A1`. `A1` rejects it with `rejection_feedback` when
   the stakeholder corrects a fact; `A4` revises within `MAX_QUESTION_ROUNDS`.

## Review and approval (`W0.5`, `A1`)
Present the complete proposal in one view: configuration key changes (key, before,
after, source) and the draft standard files. Record the stakeholder answer as a
`stakeholder_decision` (`accept` or `reject` with the requested changes). Nothing
is written before an `accept` (`KO-006`), except on the `defaults` path.

## Write and validate (`W0.6`, `agent(config)`)
- `A4` first: write the approved draft files under the approved
  `standards.path`, so the directory exists before the configuration names it.
- `A1`: `write-default` on the `defaults` path; otherwise `set` with exactly the
  approved keys (create mode starts from the minimal configuration). Only the
  approved keys change; every other value keeps its source (`KO-004`).
- `A1`: run `validate`; it must pass. It also checks the project standard files
  (format and precedence, `tools/standards.py`). A failure returns to the owning writer
  with the error and its key path.
- The configuration and the project standards are shared project files and
  belong in version control; telemetry stays gitignored (`Q-KO-004`).

## Telemetry
Record every step through `skills/record-telemetry` with `work_id=kickoff` and
one `trace_id` per kick-off run (for example `kickoff-<UTC timestamp>`): standard
`step_start`/`step_end` events for `W0.1`..`W0.6`, `handoff` events for the
`A1`/`A4` boundaries, and `stakeholder_decision` for the path choice and the
approval (`KO-012`).

## Guardrails
- Write only `.productcoach/config.yaml` and files under `standards.path`
  (`write_scope=config`), and only in `W0.6`.
- Never offer or write a concrete model for a harness without an adapter
  mapping; `validate` rejects it and names the missing mapping.
- Never treat an unknown key as a default: `validate` rejects it.
