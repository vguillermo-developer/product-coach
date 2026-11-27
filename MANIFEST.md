# Product Coach Plugin Manifest

- Plugin: `product-coach`
- Plugin version: `4.0.0`
- Status: `in-development` (branch `feat/split-skill`; v4 PRDs 04–07 pending implementation)
- Public entrypoint: `$product-coach` (root `SKILL.md`, delegates to `agents/product-coach.md`)
- Current product PID: `docs/product/v4/PID.md`
- Historical product docs: `docs/product/v2/`, `docs/product/v3/`

## Scope
- Portable set of skills, agents, and workflows for agile digital product development.
- The stakeholder talks only to Product Coach (`A1`); a product team (`A2`, `A3`) defines PID/PRDs; a development team (`A4`, `A5`, `A7`, `A8`) designs, implements, and reviews; validation is technical (`A6`) and functional (`A2`).
- Supported harnesses (adapters pending): GitHub Copilot CLI, OpenCode, Codex.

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
- `tools/`: `check_layout.py` (layout, roster, workflow, display-name, independence, PID-edit, commit-policy, and mode validator: mode values from `core/modes.md`, no instruction to request permission for a mode change; default standards format; telemetry schema vs workflow vocabulary, no v3 token meter or metric templates; `write_scope=config` for every agent step of `W0`), `build_adapters.py` (generates `agents/INDEX.md`; harness projections pending), `resolve_models.py` (effective model per agent and harness), `workflow_rules.py` (handoff/feedback/story/brief/vote/progress validation, loops, escalation, W8 Increment rules, freshness routing on both paths, execution independence, worktree and integration plan, session resume point, durable decision check before cleanup, interaction modes: mode transitions, harness-blocked actions, stakeholder channel and plan approval, outstanding `pending_events`, mode walkthroughs; `standards_violation` rule-ID citations and story `standards_refs`; walkthroughs), `standards.py` (engineering standards format validation and `standards_effective` resolution from `.productcoach/config.yaml`), `pid_freshness.py` (PID freshness check and closure status of every PRD pinned with `pid_ref`, standard or increment), `telemetry.py` (telemetry `record` with schema validation and locked appends, `validate` with span-tree and loss detection, deterministic `report` of process-quality, token, Increment, mode, execution, model-profile, and efficacy metrics), `project_config.py` (project configuration: `validate` against `project_config.v1` with key paths, `effective` values with their source, `write-default`, edit-mode `set`, `entry` check of `W1`/`W8.1`, read-only stack `detect`), `yaml_subset.py` (stdlib YAML-subset parser).
- `adapters/<harness>/`, `dist/<harness>/`, `tests/conformance/`: harness projections (pending).
- Run `python3 tools/check_layout.py` to validate the canonical source, `python3 tools/build_adapters.py` after editing agent files, and `python3 -m unittest discover -s tests -t .` for tool tests.
- `tools/delivery.py`: stdlib helpers for joint plans, scope proposals, durable
  revisioned review memory, grouped debt views, content fingerprints, check
  selection and validated handoff/progress assembly. Telemetry `record --context`
  reuses actor-owned metadata without inventing token usage or decisions.

## Release highlights (`4.0.0`)
### Implemented
- `PRD-product-coach-v4-architecture-split-01` (`DONE`): the monolithic v3 skill is split into core / skills / agents / workflows with Markdown + YAML frontmatter, a per-agent `loads` contract, and a v3-to-v4 traceability map (`docs/product/v4/migration/v3-to-v4-traceability.md`).
- `PRD-product-coach-v4-agent-roster-01` (`DONE`): agent roster `A1..A8` with `A8` Code Reviewer as code-review gate owner, re-scoped `A1/A2/A4/A6`, default model tiers and project override resolution (`core/models.md`), generated `agents/INDEX.md`, and roster checks.
- `PRD-product-coach-v4-workflows-handoffs-01` (`DONE`): workflows `W1..W8` with structured steps (actor, skill, `required_mode`, `write_scope`, inputs, outputs), routing targets, and telemetry events; shared contracts `handoff`, `rejection_feedback`, `story`, `stakeholder_brief`, `vote` (its W8 brief contract was later replaced by the increment PRD); repeated-failure and limit escalation; skills `design-architecture` and `validate-functional`.
- `PRD-product-coach-increment-01` (`DONE`, 2026-11-20): replaces the previous `W8` workflow, which documented after delivery, with the Increment workflow (`workflows/W8-increment.md`): increment PRDs written before implementation and pinned to a PID commit (`pid_ref`), simplified states `DRAFT -> READY -> QA -> DONE`, freshness checks (`skills/check-pid-freshness`, `tools/pid_freshness.py`), `A8` + `A6` gates, and PID changes applied atomically at closure with delegated acceptance.
- `PRD-product-coach-v4-audit-redirection-01` (`DONE`, 2026-11-20): applies the v4 audit: `Name (code)` naming (`core/naming.md`, step/overlay/limit names checked), the PID as accepted baseline (`baseline: target | accepted`) with `pid_ref` and `PID changes` on every PRD and freshness checks on the standard path (`W4.6`, `W7.2`), roles vs executions (`execution_mode`, independence required for `A8`/`A6`), git policy (`write_scope=integration`, parallel stories in temporary worktrees), session recovery (`progress.v1`), durable decisions before cleanup, and corrections (`corrects`, `correction_class`).
- `PRD-product-coach-v4-interaction-modes-01` (`DONE`, 2026-11-20): full `core/modes.md` (single source of mode and `write_scope` values), autonomous switching with harness-owned permissions, stakeholder channel selection and plan approval, `pending_events` with detectable losses, and the AC-MODE-003 check against permission requests for mode changes.
- `PRD-product-coach-v4-engineering-standards-01` (`DONE`, 2026-11-20): 11 default stack-agnostic standards under `standards/` with citable `STD-<AREA>-NNN` rules, `tools/standards.py` (`validate`, `effective`) with per-file and per-rule project overrides, `standards_effective` recorded by the Tech Lead (`A4`), and rule IDs required in `standards_violation` rejections.
- `PRD-product-coach-v4-observability-01` (`DONE`, 2026-11-20): local, harness-agnostic telemetry (`telemetry_event.v1`, `.productcoach/telemetry/<work-id>/events.jsonl`) with `tools/telemetry.py` `record` (validated, locked appends), `validate` (schema, span tree, detectable losses), and `report` (process quality, escapes, tokens, Increment health, mode and execution health, model profiles, efficacy metrics).
- `PRD-product-coach-v4-project-kickoff-01` (`DONE`, 2026-11-20): Project Kick-off (`W0`): mandatory, validated `.productcoach/config.yaml` (`tools/project_config.py` `validate`, `effective`, `write-default`, `set`, `entry`, `detect`), `write_scope=config`, create and edit modes, stack detection with evidence. Concrete models per harness wait for the harness adapters PRD (tiers only until then).

### Pending (defined, `READY`)
- `PRD-product-coach-v4-harness-adapters-01` (refined 2026-11-20 after the audit: equivalence of invariants and gate outcomes, limitations register; also completes the concrete-model part of Project Kick-off): implementation deferred.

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
