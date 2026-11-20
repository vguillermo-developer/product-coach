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
- `core/`: principles, invariants, document model, limits, modes, models, operational artifacts, `schemas/`.
- `skills/<slug>/SKILL.md`: reusable capabilities used by agents.
- `agents/<slug>.md`: roles `A1..A8` and `overlays.md`; `agents/INDEX.md` is generated.
- `workflows/W1..W8-*.md`: lifecycle workflows and routing index.
- `standards/`: default engineering standards (Tech Lead).
- `tools/`: `check_layout.py` (layout, roster, and workflow validator), `build_adapters.py` (generates `agents/INDEX.md`; harness projections pending), `resolve_models.py` (effective model per agent and harness), `workflow_rules.py` (handoff/feedback/story/brief/vote validation, loops, escalation, W8 Increment rules, walkthroughs), `pid_freshness.py` (PID freshness check and closure status of PRDs pinned with `pid_ref`), `yaml_subset.py` (stdlib YAML-subset parser); telemetry tools pending.
- `adapters/<harness>/`, `dist/<harness>/`, `tests/conformance/`: harness projections (pending).
- Run `python3 tools/check_layout.py` to validate the canonical source, `python3 tools/build_adapters.py` after editing agent files, and `python3 -m unittest discover -s tests -t .` for tool tests.

## Release highlights (`4.0.0`)
### Implemented
- `PRD-product-coach-v4-architecture-split-01` (`DONE`): the monolithic v3 skill is split into core / skills / agents / workflows with Markdown + YAML frontmatter, a per-agent `loads` contract, and a v3-to-v4 traceability map (`docs/product/v4/migration/v3-to-v4-traceability.md`).
- `PRD-product-coach-v4-agent-roster-01` (`DONE`): agent roster `A1..A8` with `A8` Code Reviewer as code-review gate owner, re-scoped `A1/A2/A4/A6`, default model tiers and project override resolution (`core/models.md`), generated `agents/INDEX.md`, and roster checks.
- `PRD-product-coach-v4-workflows-handoffs-01` (`DONE`): workflows `W1..W8` with structured steps (actor, skill, `required_mode`, `write_scope`, inputs, outputs), routing targets, and telemetry events; shared contracts `handoff`, `rejection_feedback`, `story`, `stakeholder_brief`, `vote` (its W8 brief contract was later replaced by the increment PRD); repeated-failure and limit escalation; skills `design-architecture` and `validate-functional`.
- `PRD-product-coach-increment-01` (`DONE`, 2026-11-20): replaces the previous `W8` workflow, which documented after delivery, with the Increment workflow (`workflows/W8-increment.md`): increment PRDs written before implementation and pinned to a PID commit (`pid_ref`), simplified states `DRAFT -> READY -> QA -> DONE`, freshness checks (`skills/check-pid-freshness`, `tools/pid_freshness.py`), `A8` + `A6` gates, and PID changes applied atomically at closure with delegated acceptance.

### Pending (defined, `READY`)
- Interaction modes (refined 2026-11-20), engineering standards, project kick-off (`W0`: guided, mandatory per-project configuration of models and standards).

### In refinement (`TO REFINE`, after the v4 audit of 2026-11-19)
- `PRD-product-coach-v4-observability-01`: `record` command, efficacy metrics, execution and independence fields.
- `PRD-product-coach-v4-harness-adapters-01`: equivalence of invariants and gate outcomes, limitations register.

### Draft
- `PRD-product-coach-v4-audit-redirection-01`: applies the v4 audit (`docs/product/product-coach-v4-audit.md`): `Name (code)` naming, PID as accepted baseline with `pid_ref` on every PRD, roles vs agent executions, git policy, session recovery, durable decisions before cleanup. Depends on the increment PRD; stakeholder approved the definition on 2026-11-20.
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
