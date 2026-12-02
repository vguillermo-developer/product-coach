# .productcoach workspace

> **v4 note (PRD-product-coach-v4-architecture-split-01):** this workspace still runs the v3 process while v4 is built (`full` PRD path only). `change-contracts/` is deprecated in v4 and ignored for routing (`core/operational-artifacts.md`). The v3 token metrics are replaced by v4 telemetry (`PRD-product-coach-v4-observability-01`): events in `telemetry/<work-id>/events.jsonl`, recorded, validated, and reported with `tools/telemetry.py`; the v3 metric files are archived read-only in `metrics/_v3-archive/`.

Internal working folder for Product Coach artifacts that are not part of the final product docs.

## Structure
- `decision-logs/`: decision records used during analysis/review/replanning.
- `exchanges/`: optional agent-to-agent exchange files.
- `change-contracts/`: lightweight change contracts for `lite` execution (without full PRD).
- `metrics/_v3-archive/`: archived v3 token metrics (read-only, not used by v4).
- `telemetry/`: v4 telemetry events per work item (gitignored, never purged).
- `tmp/`: temporary files generated during a working session.
- `local-toolset/`: project-local frozen operating toolset, release manifests
  and per-work pins; see its README. Releases are not disposable PRD scratch data.

## Rules
- Store only operational artifacts here (never canonical PID/PRD docs).
- Promote accepted outcomes to canonical docs when needed.
- For self-referential work (`product-coach` over itself), enforce `.productcoach/SELF-REFERENCE-OPERATING-CONTRACT.md`.
- Use per-PRD folders when applicable:
  - `.productcoach/decision-logs/<prd-id>/`
  - `.productcoach/exchanges/<prd-id>/`
  - `.productcoach/tmp/<prd-id>/`
- For `lite` flow without full PRD, use:
  - `.productcoach/change-contracts/<change-contract-id>.md`
- For telemetry, use `python3 tools/telemetry.py record|validate|report` (`skills/record-telemetry/SKILL.md`); events live in `.productcoach/telemetry/<work-id>/events.jsonl`. "Token cost table" sections are an optional summary pasted from `report`.
- When a PRD moves to `DONE`, purge operational artifacts for that PRD from the relevant operational folders.
- Keep `change-contracts` files until `lite` closure is approved; then archive/delete per policy.
- Never purge telemetry; it supports analysis across work items.
- Keep `tmp/` disposable.
- When developing Product Coach itself, follow root `AGENTS.md` and the frozen
  runtime section of `SELF-REFERENCE-OPERATING-CONTRACT.md`: use the installed
  pinned toolset, and refresh for new work only after an accepted PRD closes.
  Do not purge installed releases or pins during per-PRD cleanup.
- This is a development-only exception for this repository, not an installation
  policy for Product Coach users. Local snapshots and their bootstrap stay inside
  this project; never export them to other projects, the user's home, global
  harness locations or official release locations.
