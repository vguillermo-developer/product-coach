# PRD - Product Coach v4 Project Kick-off (01)

## Metadata
- id: `PRD-product-coach-v4-project-kickoff-01`
- slug: `product-coach-v4-project-kickoff`
- sequence: `01`
- state: `DONE` (`READY -> QA -> DONE` on 2026-11-20; `acceptance_basis=delegated`)
- owner: `product-coach`
- date: `2026-11-19`
- pid_ref: `docs/product/v4/PID.md@411ea377dc03bc863e7c067281f5fd446a3b0f5a` (replaces `pid_baseline_from`/`pid_baseline_to`)
- pid_baseline_from (historical): `docs/product/v4/PID.md@2026-11-19-ready`
- pid_baseline_to (historical): `docs/product/v4/PID.md@2026-11-19-ready` with `W0` added during definition (see [PID requirement changes](#pid-requirement-changes)); no closure sync expected
- coverage_delta: `partial` (`FR-007`, `FR-046`..`FR-052`, `UC-014`..`UC-016`, `DD-014`, `Q-011`, Project kick-off section)
- depends_on: `PRD-product-coach-v4-workflows-handoffs-01`, `PRD-product-coach-v4-interaction-modes-01`, `PRD-product-coach-v4-engineering-standards-01`, `PRD-product-coach-v4-observability-01`, `PRD-product-coach-v4-harness-adapters-01` (deferred; tiers only until it is `DONE`: `W0.3` offers tiers, and concrete model IDs only for a harness whose `adapters/<harness>/models.yaml` exists; see `SD-KO-016`)
- visual_slice: `false` (conversational only; no user-visible UI surface)
- implementation pre-authorization: not granted; implementation started on an explicit stakeholder request (2026-11-20)

## Summary
Add the project kick-off workflow `W0`. `A1` guides the stakeholder through
everything a project can already configure: model assignment and engineering
standards, including the project technology, decisions, and notes, which are
recorded as project standard files. `A1` delegates technology and standards to
`A4`, which proposes draft standards from the detected stack in existing
repositories.

The configuration becomes mandatory. If the stakeholder declines the kick-off, a
minimal default configuration is written. Running the kick-off again edits the
existing configuration instead of starting from scratch.

## Stakeholder decisions (2026-11-19)
- `SD-KO-001` The kick-off is part of v4.
- `SD-KO-002` It covers only what is already configurable per project. New
  configurable settings are added later, when needed.
- `SD-KO-003` Storage is chosen by Product Coach (accepted):
  `.productcoach/config.yaml` for the settings agents read, and project standard
  files under `standards.path` for technology, decisions, and notes.
- `SD-KO-004` No backward compatibility is required.
- `SD-KO-005` The kick-off runs once per project. Running it again edits the
  existing configuration.
- `SD-KO-006` `A1` delegates technology and standards to `A4`.
- `SD-KO-007` When no configuration exists, `A1` proposes the kick-off. If the
  stakeholder declines, the defaults are used, but the configuration file must
  exist.
- `SD-KO-008` In existing repositories, the detected stack is proposed as draft
  standards.
- `SD-KO-009` A new `write_scope=config` covers the configuration writes.
- `SD-KO-010` The kick-off is a workflow, `W0`. `W1` and `W8` check the
  configuration on entry.
- `SD-KO-011` This PRD comes last in the v4 breakdown, because model selection
  needs the per-harness models from the adapters PRD. Superseded by `SD-KO-017`.
- `SD-KO-012` The default configuration is minimal (`profile: default`) and
  inherits every omitted value.
- `SD-KO-013` The configuration has a versioned schema and a `validate`
  command. An invalid configuration makes `A1` propose the kick-off in edit
  mode. The agreed name `config.v1` maps to the existing schema
  `project_config.v1`, which is reused.
- `SD-KO-014` Draft standards are written only after stakeholder approval.
- `SD-KO-015` Kick-off telemetry uses `work_id=kickoff`.

## Stakeholder decisions (2026-11-20)
- `SD-KO-016` `PRD-product-coach-v4-harness-adapters-01` is deferred (`READY`,
  not implemented), so no `adapters/<harness>/models.yaml` exists yet. The
  kick-off proceeds anyway: `W0.3` offers tiers (and tier remaps and overrides by
  tier) only; concrete model IDs are offered only for harnesses whose
  `adapters/<harness>/models.yaml` exists; `validate` rejects a concrete model
  for a harness without a mapping, and the error names the missing mapping, so
  `AC-KO-005` ("model not in the adapter mapping") holds. When the adapters PRD
  lands, its mappings are picked up with no change to the kick-off. The
  dependency stays in `depends_on`, marked deferred.
- `SD-KO-017` Reordering: this PRD is implemented before
  `PRD-product-coach-v4-harness-adapters-01`. Supersedes `SD-KO-011`.

## Decision supersedes
- `decision-supersedes`:
  - `supersedes_decision_id`: rule "Missing file or missing keys mean defaults"
    of `core/schemas/project_config.v1.yaml`
    (`PRD-product-coach-v4-architecture-split-01`, `DONE`).
  - `new_evidence_refs`: `SD-KO-007`, `SD-KO-012`.
  - `impact_assessment`: a missing file is no longer valid for `W1`/`W8.1`.
    Missing keys still mean defaults. The `DONE` PRD stays unchanged; this PRD
    updates the schema rule.

## Change goal
- Every project starts from an explicit, validated configuration.
- The stakeholder configures models and standards through a guided
  conversation, not by hand-editing YAML.
- Project technology and decisions reach `A4` (`W4`) and `A8` (`W5`) through the
  existing standards mechanism.

## Current gap
- `.productcoach/config.yaml` is optional, and there is no guided way to create
  or edit it.
- Project technology, decisions, and notes have no defined place, so `A4` must
  rediscover them for every PRD.
- No `write_scope` covers configuration files.
- Nothing validates the configuration, so typos are silently treated as defaults.

## Scope included
### Workflow `W0` (`workflows/W0-project-kickoff.md`)
Steps, owners, and outputs as defined in the PID section "Project kick-off (W0)":

| Step | Actor | `required_mode` | `write_scope` |
|---|---|---|---|
| `W0.1` Configuration check | `A1` | `ask` | none |
| `W0.2` Path choice (only when `missing`) | `A1` | `ask` | none |
| `W0.3` Models | `A1` | `ask` | none |
| `W0.4` Technology and standards | `A4` | `plan` | none |
| `W0.5` Review and approval | `A1` | `ask` | none |
| `W0.6` Write and validate | `A1` (`config.yaml`), `A4` (standard files) | `agent` | `config` |

- Kick-off modes: `create` (no configuration) and `edit` (configuration exists).
  In `edit`, `A1` shows the effective configuration with each value's source
  (`project` | `default`) and asks only about what the stakeholder wants to
  change.
- Explicit trigger: the stakeholder can ask `A1` for a kick-off at any time. A
  routing entry in `W1` sends such requests to `W0` in `edit` mode.
- `A1`→`A4` and `A4`→`A1` boundaries use the `handoff` contract. Rejections carry
  `rejection_feedback`. `MAX_QUESTION_ROUNDS` applies per run.

### Mandatory configuration
- `W1` and `W8.1` gain an entry criterion: a valid `.productcoach/config.yaml`.
  Without it they do not start, and `A1` routes to `W0`.
- Minimal default configuration, written on the `defaults` path:
  ```yaml
  schema: project_config.v1
  models:
    profile: default
  ```
- An invalid configuration is replaced with defaults only after explicit
  stakeholder confirmation.

### Models (`W0.3`)
- `A1` presents the default tier table and the tier-to-model mapping of the
  current harness (`adapters/<harness>/models.yaml`).
- The stakeholder may keep the defaults, rename the `profile`, remap tiers, or
  set a tier or concrete model per agent or overlay.
- Only models listed by the adapter of a harness are offered for that harness.

### Technology and standards (`W0.4`)
- Stack detection in existing repositories, read-only: manifests and lock
  files, build files, linter and formatter configuration, CI configuration, and
  a summary of the repository layout. Each detected fact cites its evidence
  file.
- `A4` proposes `standards.path`, `inherit_defaults`, which default standards to
  replace or extend, and draft project standard files for technology, decisions,
  and notes (file names and areas in `Q-KO-002`). Drafts follow the standard
  file format of `PRD-product-coach-v4-engineering-standards-01`.
- In empty repositories, `A4` asks through `A1` about the intended technology
  instead of detecting it.
- `A4` questions travel through `A1` (`P-01`).

### Write scope `config`
- New `write_scope` value `config`: `.productcoach/config.yaml` and
  `<standards.path>/**`.
- `A1` and `A4` gain `agent(config)` in `allowed_modes`. Their `default_mode`
  does not change.
- `core/schemas/workflow.v1.yaml` accepts `config`; `tools/check_layout.py`
  validates it.

### Validation
- `validate` checks `.productcoach/config.yaml` against `project_config.v1`:
  - required `schema: project_config.v1`;
  - known keys and value types;
  - agent and overlay IDs exist in the roster;
  - tiers exist; concrete models exist in the adapter mapping of their harness;
  - `standards.path` exists when project standards are declared.
- Unknown keys are errors, so typos are not silently treated as defaults.
- Exit code `0` on success; errors list key path and reason.
- Location and command in `Q-KO-001`.

### Schema and contracts
- `core/schemas/project_config.v1.yaml`: the mandatory-file rule (see
  [Decision supersedes](#decision-supersedes)), unknown keys rejected.
- `workflows/README.md`: `W0` in the workflow index and routing table.

### Telemetry
- `work_id=kickoff`, one `trace_id` per run, standard step events for
  `W0.1`..`W0.6`.
- The `work_id` definition gains the reserved value `kickoff`, and telemetry
  `validate` (`PRD-product-coach-v4-observability-01`) is updated to accept it.

## Scope excluded
- New configurable settings: anti-loop limits, `W8` size limit, telemetry
  options, interaction channel, and `telemetry.project_id`
  (`PRD-product-coach-v4-observability-export-01`). They are added to the
  kick-off when they become configurable.
- Harness configuration (permissions, approvals, installation of agents). The
  harness owns it.
- Migration of v3 configurations (`SD-KO-004`).
- Automatic re-detection of the stack after the kick-off.

## Use cases
- `UC-KO-001` (`UC-014`) A new project has no configuration. `A1` proposes the
  kick-off, the stakeholder configures models and standards, approves the
  proposal, and the files are written and validated.
- `UC-KO-002` (`UC-014`) An existing repository with code. `A4` detects the
  stack, cites the evidence, and proposes draft standards. The stakeholder
  corrects one fact and approves.
- `UC-KO-003` (`UC-015`) The stakeholder declines the kick-off. The minimal
  configuration is written, and `W1` starts.
- `UC-KO-004` (`UC-016`) The stakeholder asks for a new kick-off to change the
  `A5` model. `A1` shows the current configuration, changes only `A5`, and
  validates.
- `UC-KO-005` The configuration has a typo. `W1` does not start, and `A1`
  proposes the kick-off in edit mode, citing the `validate` error.

## Requirements
- `KO-001` `workflows/W0-project-kickoff.md` defines `W0.1`..`W0.6` with actor,
  skill, `required_mode`, `write_scope`, inputs, and outputs, and passes
  `tools/check_layout.py`.
- `KO-002` `W1` and `W8.1` declare a valid project configuration as an entry
  criterion and route to `W0` when it is missing or invalid.
- `KO-003` On the `defaults` path, `A1` writes exactly the minimal configuration.
- `KO-004` In `edit` mode, `A1` shows the effective configuration with the
  source of each value, and only the values the stakeholder changes are
  modified. Values that are not set explicitly stay inherited.
- `KO-005` `A4` stack detection cites an evidence file for each detected fact
  and makes no change to the repository.
- `KO-006` Nothing is written before the `W0.5` approval, except on the
  `defaults` path.
- `KO-007` Draft project standards follow the standard file format and the
  precedence rules of `PRD-product-coach-v4-engineering-standards-01`.
- `KO-008` `W0.3` offers only models that the current harness adapter lists.
- `KO-009` `write_scope=config` exists in `core/modes.md` and `workflow.v1`.
  `A1` and `A4` include `agent(config)` in `allowed_modes`.
- `KO-010` `validate` implements the checks of the Validation section and
  rejects unknown keys.
- `KO-011` `project_config.v1` states that the file is mandatory and that missing
  keys mean defaults.
- `KO-012` Kick-off runs emit telemetry with `work_id=kickoff` and one trace per
  run. The reserved `work_id` value `kickoff` is documented with the telemetry
  schema, and telemetry `validate` accepts it.
- `KO-013` `A4` never addresses the stakeholder directly in `W0`.
- `KO-014` The kick-off adds no configurable setting beyond those listed in the
  PID (`SD-KO-002`).

## Acceptance criteria
- `AC-KO-001` In a fixture project without `.productcoach/config.yaml`, a `W1`
  walkthrough does not start and routes to `W0`.
- `AC-KO-002` The `defaults` path produces a file byte-identical to the minimal
  configuration, and `validate` passes.
- `AC-KO-003` An `edit` walkthrough that changes one agent model modifies only
  that key, and every other value keeps its source.
- `AC-KO-004` On a fixture repository with known manifests, the stack
  proposal lists the expected facts, each with its evidence file, and the
  repository is unchanged until approval.
- `AC-KO-005` `validate` rejects an unknown key, an unknown agent ID, an unknown
  tier, a model that is not in the adapter mapping, and a missing `schema`, each
  with its key path.
- `AC-KO-006` `tools/check_layout.py` passes with `W0` and `write_scope=config`,
  and fails if a `W0` step declares a scope other than `config` for `agent`
  mode.
- `AC-KO-007` A kick-off walkthrough produces telemetry events with
  `work_id=kickoff` that pass telemetry `validate`.
- `AC-KO-008` A walkthrough on an invalid configuration proposes `edit` mode and
  does not overwrite the file without explicit confirmation.

## Impact on related PRDs
- `PRD-product-coach-v4-architecture-split-01` (`DONE`): unchanged. Its
  `project_config.v1` rule is superseded by this PRD (see
  [Decision supersedes](#decision-supersedes)).
- `PRD-product-coach-v4-agent-roster-01` (`DONE`): unchanged. This PRD adds
  `agent(config)` to `A1` and `A4`.
- `PRD-product-coach-v4-workflows-handoffs-01` (`DONE`): unchanged. This PRD
  adds `W0` and the `W1`/`W8.1` entry criterion on top of its workflows.
- `PRD-product-coach-v4-interaction-modes-01` (`READY`): unchanged. This PRD
  adds the `config` value to `write_scope`.
- `PRD-product-coach-v4-engineering-standards-01` (`READY`): unchanged. The
  kick-off writes through its override mechanism.
- `PRD-product-coach-v4-observability-01` (`READY`): unchanged. Its `work_id`
  is the PRD id or `W8-<change_id>`; this PRD adds the reserved value `kickoff`
  and updates telemetry `validate` to accept it (`KO-012`, `AC-KO-007`), after
  that PRD is `DONE`.
- `PRD-product-coach-v4-harness-adapters-01` (`READY`): `W0.3` consumes
  `adapters/<harness>/models.yaml`.
- `PRD-product-coach-v4-observability-export-01` (`DRAFT`): when it makes
  `telemetry.project_id` configurable, it adds that question to `W0`.

## PID requirement changes
Applied directly to the PID during definition on 2026-11-19, as was done for
interaction modes and model assignment:
- Scope included: project kick-off (`W0`).
- Operating model and Workflows table: `W0` row; `W1` entry requires a valid
  project configuration.
- New section "Project kick-off (W0)".
- Engineering standards, Model assignment, and Observability: references to
  `W0` and `work_id=kickoff`.
- Interaction modes: `write_scope=config`; `W0` in the `ask` and `plan` rows.
- `FR-007` now covers `W0..W8`; new `FR-046`..`FR-052`; new
  `UC-014`..`UC-016`, `DD-014`, `R-013`, `R-014`, `Q-011`, and a success
  criterion.
- PRD breakdown: this PRD added as item 8.

## Risks
- `R-KO-001` Mandatory configuration adds friction on first use (`R-013`).
  Mitigation: the `defaults` path takes one answer.
- `R-KO-002` Wrong stack detection (`R-014`). Mitigation: evidence per fact and
  approval before writing.
- `R-KO-003` A kick-off during an active PRD changes standards or models in the
  middle of delivery. Mitigation: `Q-KO-003`.
- `R-KO-004` Strict validation blocks work because of a cosmetic error.
  Mitigation: errors name the key path, and edit mode fixes it in one step.

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-KO-001` Location of `validate`. Proposal: a new stdlib tool,
  `tools/project_config.py validate [--project <root>]`, that reuses
  `tools/yaml_subset.py` and the roster and adapter data. Resolved: accepted;
  `A4` may refine internals in `W4` without changing the command.
- `Q-KO-002` Names of the project standard files for technology, decisions, and
  notes. Proposal: `stack.md` (`STD-STK`) for technology and `project.md`
  (`STD-PRJ`) for decisions and project-specific notes. Both extend the
  defaults, because they do not match a default file name. Resolved: accepted.
- `Q-KO-003` Effect of a kick-off on work in progress. Proposal: a PRD that has
  passed `W4` keeps the `standards_effective` it recorded. Model changes apply
  from the next step and are visible in telemetry through `model_profile`. `A1`
  warns the stakeholder when a PRD is in `W4`..`W6`. Resolved: accepted.
- `Q-KO-004` Should `.productcoach/config.yaml` and the project standards be
  version-controlled? Proposal: yes, because they are shared project
  configuration. Telemetry stays gitignored. Resolved: accepted.
- `Q-KO-005` Self-reference: the `product-coach` repository will also need a
  configuration once the v4 runtime governs it. Proposal: run `W0` on this
  repository after this PRD is `DONE`. Resolved: accepted.

## References and traceability
- PID: Project kick-off (W0), Workflows, Engineering standards, Model
  assignment, Interaction modes, Observability, `FR-007`, `FR-046`..`FR-052`,
  `UC-014`..`UC-016`, `DD-014`, `Q-011`.
- Related PRDs: listed in [Impact on related PRDs](#impact-on-related-prds).
- Source: stakeholder conversation on 2026-11-19 (`SD-KO-001`..`SD-KO-015`).

## Readiness committee (W3)
- refinement (`W2`): `Q-KO-001`..`Q-KO-005` resolved (stakeholder accepted the
  proposals); impact on observability (`work_id=kickoff`) and the
  workflows-handoffs state corrected.
- vote_iteration_count: `1`
- `PO` (weight 1): approve: covers every per-project setting the PID allows,
  with a one-answer defaults path and edit mode; scope bounded by `SD-KO-002`
- `UX` (weight 1): approve: the conversation shows value sources in edit mode,
  asks only about changes, and requires approval before writing;
  `visual_slice=false`
- `Tech Lead` (weight 2): approve: stdlib `validate` reusing `yaml_subset.py`;
  `write_scope=config` checked by `check_layout.py`; dependencies on adapters
  (models) and standards (format) explicit; reserved `work_id=kickoff` in scope
- weighted_result: `4/4`
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- note: committee emulated sequentially by a single model (bootstrap);
  implementation starts only after the `depends_on` PRDs are `DONE` and an
  explicit stakeholder request (`phase_lock=definition` stays active)

## PID changes
none

## Freshness check record
- `2026-11-20` before the `QA` transition (`python3 tools/pid_freshness.py check`):
  `pid_ref` `411ea377dc03bc863e7c067281f5fd446a3b0f5a`; current PID commit
  `411ea377dc03bc863e7c067281f5fd446a3b0f5a`; `pid_changed: false`,
  `pid_worktree_dirty: false`; result `fresh`; no operations (`PID changes:
  none`, the PID was updated during definition); semantic check not required.

## Implementation record
Implemented on `2026-11-20` on an explicit stakeholder request, by a single
agent that emulated the roster sequentially (`sequential_pack`, bootstrap):
independence of the Code Reviewer (`A8`) review and the QA Engineer (`A6`)
validation was `not_achieved` for this run and is left to the coordinator. No
code was committed. `W0` was not run on this repository (`Q-KO-005`).

### Summary
- `KO-001`: `workflows/W0-project-kickoff.md` (Project Kick-off): steps
  Configuration check (`W0.1`), Path choice (`W0.2`, `condition:
  config_state=missing`), Models (`W0.3`), Technology and standards (`W0.4`,
  `A4`, `plan`), Review and approval (`W0.5`), Write and validate (`W0.6`, `A1`
  and `A4`, `agent(config)`); `create`/`edit` modes, `A1`<->`A4` handoffs with
  `rejection_feedback`, `MAX_QUESTION_ROUNDS`, gate, and telemetry events.
- New skill `skills/configure-project` (`A1`, `A4`): the procedure of every
  `W0` step over `tools/project_config.py`, the draft standard files `stack.md`
  (`STD-STK`) and `project.md` (`STD-PRJ`) (`Q-KO-002`), and the
  work-in-progress warning (`Q-KO-003`).
- `KO-002`: `W1` and `W8` declare the entry criterion "Valid project
  configuration" (`tools/project_config.py entry W1|W8`) and route to `W0`
  (`create` when missing, `edit` when invalid); `W0` added to their
  `accept_targets`; `workflows/README.md`: `W0` in the index and Names, bootstrap
  note, routing label `kickoff-request` -> `W0` · `W0.1` (`edit` mode).
- `KO-003`, `KO-004`, `KO-005`, `KO-010`: `tools/project_config.py` (stdlib;
  reuses `yaml_subset.py`, the roster and overlays via `resolve_models.py`,
  `standards.py`, and `adapters/<harness>/models.yaml` when present):
  `validate` (every check of the Validation section; unknown keys rejected at
  every level; errors start with the key path; exit `0`/`1`), `effective`
  (values with source `project` | `default`, and `offered_models` per
  harness), `write-default` (exactly the minimal configuration; refuses an
  existing file without `--force`), `set` (edit mode: applies only the given
  keys and `--unset`, validates, writes only when valid, reports the changed
  keys), `entry`, and `detect` (read-only; manifests and lock files, build,
  lint, format, test, container and CI configuration, top-level layout; every
  fact lists its evidence files).
- `KO-009`: `write_scope` `config` in `core/modes.md` (frontmatter list and
  table) and `core/schemas/workflow.v1.yaml`; `A1` and `A4` gain
  `agent(config)` and the skill `configure-project` (default modes unchanged);
  `agents/INDEX.md` regenerated; `tools/check_layout.py` accepts `W0`, requires
  `write_scope: config` for every `agent` step of `W0` (`AC-KO-006`), and checks
  that the `W0` workflow, skill, and tool exist.
- `KO-011`: `core/schemas/project_config.v1.yaml`: mandatory file, missing keys
  mean defaults, unknown keys rejected, `minimal` block, model-mapping and
  `standards.path` rules (see [Decision supersedes](#decision-supersedes)).
- `KO-012`: reserved `work_id` `kickoff` in `telemetry_event.v1` (pattern and
  `work_id_rule`), accepted by `tools/telemetry.py record|validate` (the
  pattern is read from the schema); workflow and step patterns of
  `telemetry_event.v1`, `handoff.v1`, and `rejection_feedback.v1` accept `W0`;
  documented in `skills/record-telemetry` and `core/operational-artifacts.md`.
- `A1` (`agents/product-coach.md`): responsibility for the mandatory
  configuration and `W0`, and a configuration check at session start; `A4`
  (`agents/tech-lead.md`): `W0.4`/`W0.6` responsibilities.

### Files
- New: `workflows/W0-project-kickoff.md`, `skills/configure-project/SKILL.md`,
  `tools/project_config.py`, `tests/kickoff/` (`test_kickoff.py`, fixtures
  `stack-repo/` and `drafts/`).
- Changed: `core/modes.md`, `core/operational-artifacts.md`,
  `core/schemas/project_config.v1.yaml`, `core/schemas/workflow.v1.yaml`,
  `core/schemas/telemetry_event.v1.yaml`, `core/schemas/handoff.v1.yaml`,
  `core/schemas/rejection_feedback.v1.yaml`, `agents/product-coach.md`,
  `agents/tech-lead.md`, `agents/INDEX.md` (generated),
  `workflows/README.md`, `workflows/W1-intake-discovery.md`,
  `workflows/W8-increment.md`, `skills/record-telemetry/SKILL.md`,
  `tools/check_layout.py`, `tools/telemetry.py` (usage text), `SKILL.md`
  (`W0..W8`), `MANIFEST.md` (layout and tools lines),
  `tests/modes/test_modes.py` and `tests/roster/test_roster.py` (expected mode
  vocabulary now includes `config`).

### Decisions
- `D-KO-01` (`SD-KO-016`): models offered and validated against
  `adapters/<harness>/models.yaml` only when it exists; the values of its `tiers`
  map are the models the adapter lists. Without a mapping only tiers are valid,
  and `validate` names the missing mapping. Today no mapping exists, so `W0.3`
  offers tiers only.
- `D-KO-02` (`SD-KO-017`): `SD-KO-011` superseded; this PRD is implemented
  before the adapters PRD.
- `D-KO-03`: one new skill, `configure-project`, shared by `A1` and `A4`,
  instead of separate skills per step; it is added to both roster entries.
- `D-KO-04`: stakeholder decisions of `W0` use the existing
  `stakeholder_decision` values (`accept` | `reject`, `ref` naming the defaults
  path or the proposal); no new telemetry enum value.
- `D-KO-05`: `set` re-serializes the configuration deterministically (key order
  kept, comments not preserved); semantic equality of every unchanged key and
  source is the tested guarantee (`AC-KO-003`).
- `D-KO-06`: the entry check is a deterministic command
  (`tools/project_config.py entry W1|W8`) used by `A1` before `W1.1` and
  `W8.1`.
- `D-KO-07`: `detect` reads only the project root, `.github/workflows/`,
  `.circleci/`, and the content of `package.json`, `pyproject.toml`,
  `requirements*.txt`, `Pipfile`, `setup.py`, `setup.cfg`, and `go.mod`; it
  never writes.

### Tests
- `tests/kickoff/test_kickoff.py` (26 tests): `AC-KO-001` (no config -> `W1`
  and `W8` do not start, route `W0` `create`), `AC-KO-002` (defaults path
  byte-identical, `validate` passes), `AC-KO-003` (edit changes one agent tier,
  every other key keeps value and source; invalid edits not written),
  `AC-KO-004` (fixture repository: expected facts, each with existing evidence
  files; repository bytes and mtimes unchanged; empty and Python repositories),
  `AC-KO-005` (unknown key, unknown agent, unknown tier, unmapped model, model
  not in a mapping, missing `schema`, each with its key path), `AC-KO-006`
  (`check_layout.py` on a copy passes, then fails when a `W0` agent step uses
  `tmp`), `AC-KO-007` (15 kick-off events recorded with `work_id=kickoff` and
  one trace pass `validate`; other work ids rejected), `AC-KO-008` (invalid
  config proposes `edit`, `write-default` refuses without `--force`, file
  unchanged), and `KO-001`, `KO-002`, `KO-007`, `KO-008`, `KO-009`, `KO-011`,
  `KO-013`, `KO-014` definition checks. Scratch projects live under
  `.productcoach/tmp/` and are removed after each test.
- Validation: `python3 tools/check_layout.py` (OK, 2893 checks);
  `python3 tools/build_adapters.py --check` (up to date);
  `python3 -m unittest discover -s tests -t .` (222 tests, OK).

### Follow-ups
- Run `W0` on this repository after this PRD is `DONE` (`Q-KO-005`).
- When `PRD-product-coach-v4-harness-adapters-01` adds
  `adapters/<harness>/models.yaml`, `W0.3` and `validate` use it without change.

## Closure record (2026-11-20)
- Code Reviewer (`A8`), independent subagent: 5 findings, fixed by the
  coordinator: a non-string `tier` crashed `validate` and `entry` (now reported
  with its key path); `set` silently replaced a non-map configuration (now
  refused without explicit confirmation); the Write and validate (`W0.6`) order
  made a new `standards.path` impossible to write (now Tech Lead (`A4`) writes
  the approved standard files first, then Product Coach (`A1`) runs `set` and
  `validate`); a `KO-011` assertion could never fail; the minimal configuration
  was not byte-identical on Windows (bytes are written now). Regression tests
  added.
- QA Engineer (`A6`): `check_layout.py` OK (2893 checks), `build_adapters.py
  --check` OK, full unit suite OK.
- Moved to `PRD-product-coach-v4-harness-adapters-01` (stakeholder, 2026-11-20):
  the part of `KO-008` and Models (`W0.3`) that needs real
  `adapters/<harness>/models.yaml` (showing the current harness mapping,
  offering its concrete models, and validating them against real mappings).
  The mechanism is implemented and tested with fixture mappings.
- Follow-up for the stakeholder: run Project Kick-off (`W0`) on this
  repository (`Q-KO-005`).
- Review & Acceptance (`W7.1`): delegated by the stakeholder ("continue with
  project kick-off", 2026-11-20). Freshness `fresh`; `PID changes: none`.
  `QA -> DONE`.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-project-kickoff-01`
