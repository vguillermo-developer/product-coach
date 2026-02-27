# Product Coach Plugin Manifest

- Plugin: `product-coach`
- Plugin version: `1.4.0`
- Local skillset snapshot version: `1.4`
- Status: `stable`
- Public entrypoint: `$product-coach`

## Scope
- Single entrypoint for product work using canonical `PID` + single `PRD` model with states (`DRAFT`, `TO REFINE`, `READY`, `QA`, `DONE`).
- Orchestrates internal specialist skills with evidence-first routing, interactive questioning, and plan integrity controls.

## Internal dependencies (expected in the local skill environment)
- `definir-pid`
- `definir-prd`
- `refinar-pid-prd`
- `implementar-prd`
- `implementar-prd-evolutivo` (legacy alias, not selected by default)

## Release highlights (`1.4.0`)
- Added `Modo automatico` as a deliberate execution exception for uninterrupted runs from `DRAFT` through `QA` (including intermediate states).
- Automatic mode activation supports structured parameter (`interaction_mode=automatic`) and text flag (`Modo automatico` / `Modo automático`).
- Automatic mode entry gate requires `PRD state = DRAFT` and `draft_confidence > 0.85`.
- Added canonical `draft_confidence` scoring model (weighted dimensions + penalties) with mandatory evidence references.
- Automatic mode remains bounded to `QA` and never closes PRDs to `DONE`.
