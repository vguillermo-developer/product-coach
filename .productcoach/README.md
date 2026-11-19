# .productcoach workspace

> **v4 note (PRD-product-coach-v4-architecture-split-01):** this workspace still runs the v3 process while v4 is built (`full` PRD path only). `change-contracts/` is deprecated in v4 and ignored for routing (`core/operational-artifacts.md`). `metrics/` and `tools/token_meter.py` are replaced by v4 telemetry in `PRD-product-coach-v4-observability-01`.

Internal working folder for Product Coach artifacts that are not part of the final product docs.

## Structure
- `decision-logs/`: decision records used during analysis/review/replanning.
- `exchanges/`: optional agent-to-agent exchange files.
- `change-contracts/`: lightweight change contracts for `lite` execution (without full PRD).
- `metrics/`: token usage and cost-efficiency telemetry artifacts.
- `tools/`: local operational scripts for telemetry/reporting.
- `tmp/`: temporary files generated during a working session.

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
- For token telemetry, use:
  - `.productcoach/metrics/<work-id>/token-usage-log.csv`
  - `.productcoach/tools/token_meter.py` to record/summarize usage.
- For skill-level memory (cross-project), `token_meter.py` writes global indexes by default to:
  - `~/.codex/skills/product-coach/.metrics/`
- When PID reaches `READY` or PRD reaches `DONE`, use `token_meter.py finalize` to update token tables inside the document.
- When a PRD moves to `DONE`, purge operational artifacts for that PRD from the relevant operational folders.
- Keep `change-contracts` files until `lite` closure is approved; then archive/delete per policy.
- Keep token telemetry while the work item is active; archive or purge after closure decision.
- Keep `tmp/` disposable.
