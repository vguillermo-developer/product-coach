# Product Coach Plugin Manifest

- Plugin: `product-coach`
- Plugin version: `1.5.0`
- Local skillset snapshot version: `1.5`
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

## Release highlights (`1.5.0`)
- Product Coach now bundles required internal modules in-repo under `internal-skills/`, removing dependency on external installation for:
  - `definir-pid`
  - `definir-prd`
  - `refinar-pid-prd`
  - `implementar-prd`
- Removed residual references to `implementar-prd-evolutivo` from bundled module references.
- Preserved `Modo automatico` behavior from `1.4.x` (activation gate, confidence model, and boundary at `QA`).
