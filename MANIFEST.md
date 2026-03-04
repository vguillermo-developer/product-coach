# Product Coach Plugin Manifest

- Plugin: `product-coach`
- Plugin version: `2.0.0`
- Local skillset snapshot version: `2.0`
- Status: `stable`
- Public entrypoint: `$product-coach`

## Scope
- Single entrypoint for product work using canonical `PID` + single `PRD` model with states (`DRAFT`, `TO REFINE`, `READY`, `QA`, `DONE`).
- Orchestrates internal specialist skills with evidence-first routing, interactive questioning, and plan integrity controls.

## Bundled internal modules (included in this repository)
- `internal-skills/definir-pid`
- `internal-skills/definir-prd`
- `internal-skills/refinar-pid-prd`
- `internal-skills/implementar-prd`

## Release highlights (`2.0.0`)
- Introduced full v2 product process model:
  - problem definition in PID states (`DRAFT -> TO REFINE -> READY`),
  - implementation via `full` PRD flow and `lite` Change Contract flow.
- Runtime aligned to v2 governance:
  - readiness committee with weighted voting (`PO=1`, `UX=1`, `Tech Lead=2`),
  - anti-loop controls and explicit user-risk override gate.
- `automatic` mode removed from v2 operational runtime (kept out of scope until a future dedicated PRD).
- Added dual-layer planner policy (`global` + `local`) with host-agnostic transport reporting.
- Added `.productcoach` operational workspace with:
  - decision logs and exchange contracts,
  - token telemetry (`token_meter.py`, local/global indexes, doc finalize hooks),
  - cleanup policy on `PRD:DONE`.
