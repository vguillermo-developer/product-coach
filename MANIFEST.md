# Product Coach Plugin Manifest

- Plugin: `product-coach`
- Plugin version: `3.0.0`
- Local skillset snapshot version: `3.0.0`
- Status: `stable`
- Public entrypoint: `$product-coach`
- Current product PID: `docs/product/v3/PID.md`
- Historical v2 product docs: `docs/product/v2/`

## Scope
- Single entrypoint for product work using canonical `PID` + single `PRD` model with states (`DRAFT`, `TO REFINE`, `READY`, `QA`, `DONE`).
- Orchestrates internal specialist skills with evidence-first routing, interactive questioning, and plan integrity controls.

## Bundled internal modules (included in this repository)
- `internal-skills/definir-pid`
- `internal-skills/normalizar-entrada`
- `internal-skills/analizar-ui-ux`
- `internal-skills/definir-prd`
- `internal-skills/refinar-pid-prd`
- `internal-skills/implementar-prd`

## Release highlights (`3.0.0`)
- Aligned canonical product documentation to v3:
  - current PID lives at `docs/product/v3/PID.md`,
  - v2 product docs remain historical baselines,
  - new v3 PRDs should be created under `docs/product/v3/PRDs/`.
- Added internal input-normalization module `normalizar-entrada`:
  - mandatory first pass from raw user request to `intake_packet`,
  - `intake_packet` becomes the official input for discovery, routing, presets, handoffs, and subskills,
  - `intake_packet.v1` is route-neutral and defines `settings_effective`, `source_context`, `normalized_request`, `field_inventory`, `transparency_summary`, and confidence fields,
  - raw prompt is never operational downstream; debug uses a non-operational `debug_raw_user_prompt` audit block,
  - returns question candidates without silently enriching or rewriting user intent,
  - adds request-scoped `input_normalization_enabled` and `input_normalization_debug` settings for exceptional debug paths.
- Refactored top-level Product Coach into a lighter decision kernel:
  - detailed governance moved into policy references under `references/policies/`,
  - top-level skill now keeps only hard stops, load order, routing workflow, and output contract,
  - route matrix consumes normalized input and policies are authoritative for detailed rules.

## Release highlights (`2.1.1`)
- Fixed internal module resolution for bundled Product Coach modules:
  - internal modules are now resolved by local `internal-skills/.../SKILL.md` path instead of public skill-registry lookup,
  - Product Coach no longer reports "skill not found" for bundled local modules such as `analizar-ui-ux`,
  - execution and route-matrix instructions now explicitly use local module files.

## Release highlights (`2.1.0`)
- Added internal visual-review module `analizar-ui-ux`:
  - mandatory routing for any `visual_slice`,
  - diagnostic, proposal, pre-implementation review, and post-implementation review modes,
  - explicit UI evidence pack and heuristic review rubric.
- Hardened Product Coach orchestration for UI work:
  - visible UI changes now extend request hardening with screen/flow, viewport, states, and visual evidence,
  - `ui-problem-framed` can feed PID refinement,
  - mixed changes split into `visual_slice` and `non_visual_slice`.
- Strengthened downstream traceability and QA gating:
  - PRD and Change Contract flows now preserve visual acceptance criteria and `ui_review_pack_ref`,
  - implementation requires pre-review verdict for visual work,
  - QA requires post-implementation visual validation or explicit `user-risk-override`.

## Release highlights (`2.0.1`)
- Hardened `lite` flow to prevent premature implementation:
  - mandatory request-hardening gate before routing/handoff,
  - `brief_completeness_score` and `scope_freeze_status` required in triage,
  - forced clarification loop for terse asks before specialist handoff.
- Added mandatory `lite` approval gates:
  - triad validation (`PO`, `UX`, `Tech Lead`) in Change Contract,
  - explicit user approval before implementation,
  - escalation to `full` when scope expansions exceed limits.
- Strengthened Change Contract and internal standards:
  - updated `.productcoach` contract template/README with hardening and triad fields,
  - internal implementation module now blocks `lite` execution when validation gates are missing.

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
