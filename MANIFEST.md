# Product Coach Plugin Manifest

- Plugin: `product-coach`
- Plugin version: `4.0.0`
- Status: `in-development` (branch `feat/split-skill`; v4 PRDs 02–07 pending implementation)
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
- `agents/<slug>.md`: roles `A1..A8` and `overlays.md`.
- `workflows/W1..W8-*.md`: lifecycle workflows and routing index.
- `standards/`: default engineering standards (Tech Lead).
- `tools/`: `check_layout.py` (layout validator); adapter and telemetry tools pending.
- `adapters/<harness>/`, `dist/<harness>/`, `tests/conformance/`: harness projections (pending).
- Run `python3 tools/check_layout.py` to validate the canonical source.

## Release highlights (`4.0.0`)
### Implemented
- `PRD-product-coach-v4-architecture-split-01`: the monolithic v3 skill is split into core / skills / agents / workflows with Markdown + YAML frontmatter, a per-agent `loads` contract, and a v3-to-v4 traceability map (`docs/product/v4/migration/v3-to-v4-traceability.md`).

### Pending (defined, `READY`)
- Agent roster v4 (`A8` Code Reviewer, re-scoped `A1/A2/A4/A6`, model tiers), workflows and handoffs, interaction modes, engineering standards, observability, harness adapters.

## Breaking changes from v3
- `internal-skills/` and `references/` are removed; their content lives in `core/`, `skills/`, `agents/`, and `workflows/`.
- `lite` / `full` flows, risk `R`, the flow-selection policy, and Change Contracts are removed. Small changes use workflow `W8` and are documented afterwards.
- Internal module names change from Spanish to English skill slugs (for example `normalizar-entrada` -> `normalize-input`).
- `build-vs-buy` is renamed to dependency evaluation (`skills/evaluate-dependency`).
- `intake_packet.v1` transparency keys are now `understood`, `missing_or_conflict`, `question`.
- Requirement prefixes `RF-`/`RN-` become `FR-`/`NFR-` in new documents.
- `agents/openai.yaml` moves to `adapters/codex/templates/openai.yaml`.

## Previous releases
See git history and `docs/product/v3/PID.md` for `3.0.0`, `2.1.x`, and `2.0.x` highlights.
