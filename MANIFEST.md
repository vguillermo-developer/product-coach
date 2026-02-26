# Product Coach Plugin Manifest

- Plugin: `product-coach`
- Plugin version: `1.3.0`
- Local skillset snapshot version: `1.3`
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

## Release highlights (`1.3.0`)
- Single `READY` implementation mode with compatibility/transition analysis embedded as a conditional gate.
- Host/runtime-aware interactive question transport policy (prefer native question UI/tooling, explicit text fallback when unavailable).
- Automatic `READY -> QA` PRD state transition when implementation completes (with explicit non-transition reason if implementation is incomplete).
