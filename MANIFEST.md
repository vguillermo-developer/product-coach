# Product Coach Plugin Manifest

- Plugin: `product-coach`
- Plugin version: `4.0.0`
- Status: `in-development`; harness adapters implemented for independent review,
  native discovery/conformance and acceptance still pending (not a release claim)
- Public entrypoint: `$product-coach` (root `SKILL.md`, delegates to `agents/product-coach.md`)
- Current product PID: `docs/product/v4/PID.md`
- Historical product docs: `docs/product/v2/`, `docs/product/v3/`

## Scope
- Portable set of skills, agents, and workflows for agile digital product development.
- The stakeholder talks only to Product Coach (`A1`); a product team (`A2`, `A3`) defines PID/PRDs; a development team (`A4`, `A5`, `A6`, `A8`) designs, implements, and reviews; validation is technical (`A7`) and functional (`A2`).
- Adapter targets: GitHub Copilot CLI, OpenCode V2, Codex; native acceptance pending.

## Layout
- `SKILL.md`: thin, harness-neutral public entrypoint.
- `core/`: principles, invariants, document model, display names (`naming.md`), limits, interaction modes (`modes.md`: profiles, write scopes, switching, stakeholder channel, operational writes), models, operational artifacts (progress files, story worktrees, durable decisions before cleanup), `schemas/` (including `progress.v1`).
- `core/delivery.md`: joint PO/TL slicing, exact bounded scope dispositions,
  persistent producer-separated A8 reviews, durable shared pending work and
  impact-based evidence reuse. New plans opt into story `planning_version=2`;
  historical and pinned work is not silently migrated.
- `skills/<slug>/SKILL.md`: reusable capabilities used by agents.
- `agents/<slug>.md`: roles `A1..A8` and `overlays.md`; `agents/INDEX.md` is generated.
- `workflows/W0..W8-*.md`: lifecycle workflows and routing index; Project Kick-off (`W0`) creates or edits the mandatory project configuration (`.productcoach/config.yaml`, `project_config.v1`) that `W1` and `W8.1` require on entry.
- `standards/`: default engineering standards (Tech Lead): 11 stack-agnostic files (`architecture`, `code-style`, `error-handling`, `testing`, `security`, `dependencies`, `api-contracts`, `frontend`, `observability`, `documentation`, `version-control`) with citable rule IDs `STD-<AREA>-NNN`; format, project override, and effective standards in `standards/README.md`.
- `tools/`: stdlib `check_layout.py` (canonical structural/rule checks),
  `build_adapters.py` (roster generation, native build/check/install CLI),
  `adapter_build.py` (explicit inventory, deterministic fresh render/provenance,
  fenced staged publication), `adapter_install.py` (safe target planning/copy),
  `adapter_data.py` (verified capability/model data), `resolve_models.py`
  (effective model resolution), `workflow_rules.py` (canonical contracts,
  handoffs, independence, modes, plans, loops and routing), `standards.py`
  (validated effective engineering standards), `pid_freshness.py` (PID deltas
  and closure checks), `telemetry.py` (local validated append/report),
  `project_config.py` (validated project-owned configuration), `yaml_subset.py`
  (bounded-format YAML parsing), and developer-only `conformance.py` (synthetic
  contracts/read-only supplied-evidence comparison, never native acceptance).
- `adapters/<harness>/`: evidence/model data and native templates;
  `dist/<harness>/`: generated single-entry skill packs and eight native agents;
  `tests/conformance/`: developer-only contracts and supplied native-evidence checks.
- Run `python3 -B tools/check_layout.py` and
  `python3 -B -m unittest discover -s tests -t .`. Build all then fresh-check with
  the same explicit source root and model context as documented in
  [dist/README.md](dist/README.md); no-subcommand generation updates only the roster.
- `tools/delivery.py`: stdlib helpers for joint plans, scope proposals, durable
  revisioned review memory, grouped debt views, content fingerprints, check
  selection and validated handoff/progress assembly. Telemetry `record --context`
  reuses actor-owned metadata without inventing token usage or decisions.

## Release highlights (`4.0.0`)
Historical delivery facts below retain the identity contract used at the time.
The current source introduces `role-id-alignment-v2`: Frontend Engineer (`A6`)
and QA Engineer (`A7`), with unchanged functions and slugs. This is not a claim
of accepted closure, publication or migration of existing installations.
See [identity transition](docs/product/v4/migration/role-id-alignment-v2.md) and
`core/naming.md` for the explicit exception, previous v1 map and adoption limits.

### Implemented
- `PRD-product-coach-v4-architecture-split-01` (`DONE`): the monolithic v3 skill is split into core / skills / agents / workflows with Markdown + YAML frontmatter, a per-agent `loads` contract, and a v3-to-v4 traceability map (`docs/product/v4/migration/v3-to-v4-traceability.md`).
- `PRD-product-coach-v4-agent-roster-01` (`DONE`): agent roster `A1..A8` with `A8` Code Reviewer as code-review gate owner, re-scoped `A1/A2/A4/A6`, default model tiers and project override resolution (`core/models.md`), generated `agents/INDEX.md`, and roster checks.
- `PRD-product-coach-v4-workflows-handoffs-01` (`DONE`): workflows `W1..W8` with structured steps (actor, skill, `required_mode`, `write_scope`, inputs, outputs), routing targets, and telemetry events; shared contracts `handoff`, `rejection_feedback`, `story`, `stakeholder_brief`, `vote` (its W8 brief contract was later replaced by the increment PRD); repeated-failure and limit escalation; skills `design-architecture` and `validate-functional`.
- `PRD-product-coach-increment-01` (`DONE`, 2026-11-20): replaces the previous `W8` workflow, which documented after delivery, with the Increment workflow (`workflows/W8-increment.md`): increment PRDs written before implementation and pinned to a PID commit (`pid_ref`), simplified states `DRAFT -> READY -> QA -> DONE`, freshness checks (`skills/check-pid-freshness`, `tools/pid_freshness.py`), `A8` + `A6` gates, and PID changes applied atomically at closure with delegated acceptance.
- `PRD-product-coach-v4-audit-redirection-01` (`DONE`, 2026-11-20): applies the v4 audit: `Name (code)` naming (`core/naming.md`, step/overlay/limit names checked), the PID as accepted baseline (`baseline: target | accepted`) with `pid_ref` and `PID changes` on every PRD and freshness checks on the standard path (`W4.6`, `W7.2`), roles vs executions (`execution_mode`, independence required for `A8`/`A6`), git policy (`write_scope=integration`, parallel stories in temporary worktrees), session recovery (`progress.v1`), durable decisions before cleanup, and corrections (`corrects`, `correction_class`).
- `PRD-product-coach-v4-interaction-modes-01` (`DONE`, 2026-11-20): full `core/modes.md` (single source of mode and `write_scope` values), autonomous switching with harness-owned permissions, stakeholder channel selection and plan approval, `pending_events` with detectable losses, and the AC-MODE-003 check against permission requests for mode changes.
- `PRD-product-coach-v4-engineering-standards-01` (`DONE`, 2026-11-20): 11 default stack-agnostic standards under `standards/` with citable `STD-<AREA>-NNN` rules, `tools/standards.py` (`validate`, `effective`) with per-file and per-rule project overrides, `standards_effective` recorded by the Tech Lead (`A4`), and rule IDs required in `standards_violation` rejections.
- `PRD-product-coach-v4-observability-01` (`DONE`, 2026-11-20): local, harness-agnostic telemetry (`telemetry_event.v1`, `.productcoach/telemetry/<work-id>/events.jsonl`) with `tools/telemetry.py` `record` (validated, locked appends), `validate` (schema, span tree, detectable losses), and `report` (process quality, escapes, tokens, Increment health, mode and execution health, model profiles, efficacy metrics).
- `PRD-product-coach-v4-project-kickoff-01` (`DONE`, 2026-11-20): Project Kick-off
  (`W0`), mandatory validated project configuration, create/edit modes and
  evidence-based stack detection. Adapter mappings now support concrete-model
  validation in developer checks; native adapter acceptance remains pending.

### Harness adapters (implemented, acceptance pending; PRD `READY`)
- `PRD-product-coach-v4-harness-adapters-01`: verified data, deterministic
  generation/provenance, native format/model projections, safe dry-run/explicit
  apply installation and synthetic conformance infrastructure. Current canonical
  delivery resources/helper are included without changing their semantics.
- [Distribution usage](dist/README.md) documents build/check context, project vs
  explicit user-home-root targets, conflicts/cancellation/errors and model
  preferences versus actual execution. Per-harness READMEs provide discovery roots.
- Static packaging and scratch-copy checks are not native acceptance. All21
  native scenarios remain `not_run`; AC-ADP-003/004 are unproven. Fresh story and
  integrated review, technical/functional QA, formal CLI UX review and explicit
  stakeholder acceptance remain required; no DONE/PID application is claimed.
- `KD-ADP-001` remains open accepted nonblocking, not fixed or a capability waiver.

### Draft
- `PRD-product-coach-v4-observability-export-01`: optional local observability service (OpenTelemetry Collector + Grafana) shared by all local projects, fed by the per-agent real-time telemetry files.

## Breaking changes from v3
- `internal-skills/` and `references/` are removed; their content lives in `core/`, `skills/`, `agents/`, and `workflows/`.
- `lite` / `full` flows, risk `R`, the flow-selection policy, and Change Contracts are removed. Increments use workflow `W8` with an increment PRD pinned to a PID commit.
- Internal module names change from Spanish to English skill slugs (for example `normalizar-entrada` -> `normalize-input`).
- `build-vs-buy` is renamed to dependency evaluation (`skills/evaluate-dependency`).
- `intake_packet.v1` transparency keys are now `understood`, `missing_or_conflict`, `question`.
- Requirement prefixes `RF-`/`RN-` become `FR-`/`NFR-` in new documents.
- `agents/openai.yaml` moves to `adapters/codex/templates/openai.yaml`.
- v3 route matrix, prompt presets, and delivery-governance policy are replaced by `workflows/` (routing table in `workflows/README.md`); every boundary is a `handoff.v1` and every rejection needs `rejection_feedback.v1`.

## Previous releases
See git history and `docs/product/v3/PID.md` for `3.0.0`, `2.1.x`, and `2.0.x` highlights.
