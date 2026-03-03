# Token Metrics

Token telemetry artifacts for Product Coach runs.

## Goal
- Measure token usage per work item and phase.
- Distinguish native provider usage from local estimation.
- Support cost/token governance decisions (`lite` vs `full`).
- Persist skill-level historical memory without scanning all project docs.

## Log location
- Per work item:
  - `.productcoach/metrics/<work-id>/token-usage-log.csv`
  - `.productcoach/metrics/<work-id>/flow-decision.json`
- Local summary index:
  - `.productcoach/metrics/work-index.csv`
- Global skill memory (default):
  - `~/.codex/skills/product-coach/.metrics/global-token-events.csv`
  - `~/.codex/skills/product-coach/.metrics/global-work-summary.csv`
- Override global path with env:
  - `PRODUCT_COACH_GLOBAL_METRICS_DIR=/custom/path`
- If global path is not writable, script falls back to:
  - `.productcoach/metrics/_global-fallback/`

## CSV schema
- `timestamp_utc`
- `work_id`
- `phase`
- `flow` (`lite`/`full`)
- `model`
- `usage_source` (`native`/`estimated`)
- `prompt_tokens`
- `completion_tokens`
- `total_tokens`
- `estimation_method` (`native`/`tiktoken`/`char_div_4`/`manual_estimate`)
- `notes`

## Script
- Record one entry:
  - `python3 .productcoach/tools/token_meter.py record --work-id <id> --work-type <pid|prd|change-contract> --phase <phase> --flow <lite|full> --model <model> --prompt-tokens <n> --completion-tokens <n> --source native`
- Record with estimation from text files:
  - `python3 .productcoach/tools/token_meter.py record --work-id <id> --work-type <pid|prd|change-contract> --phase <phase> --flow <lite|full> --model <model> --prompt-text-file <path> --completion-text-file <path> --source estimated`
- Summary:
  - `python3 .productcoach/tools/token_meter.py summary --work-id <id>`
- Finalize and write token table into doc:
  - `python3 .productcoach/tools/token_meter.py finalize --work-id <id> --work-type <pid|prd> --doc-path <path/to/doc.md> --event <state-transition> --state <ready|done>`

## Flow decision snapshot
- Keep one decision snapshot per item with:
  - `selected_flow`
  - `decision_rule_id` (`D1..D9`)
  - `E_lite`, `E_full`, `delta_pct`
  - `decision_inputs_snapshot`

## Document updates
- `finalize` updates section `Tabla de Coste de Tokens` at the end of PID/PRD docs.
- For PRD docs, `finalize` also updates `Coste de Implementacion (Tokens)`.
