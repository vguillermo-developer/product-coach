---
id: core-models
kind: core
title: Model tiers and resolution
status: stub
owner_prd: PRD-product-coach-v4-agent-roster-01
canonical_for: [model-tiers, model-resolution]
---

# Model tiers (stub)

Defined by `PRD-product-coach-v4-agent-roster-01` (resolution) and
`PRD-product-coach-v4-harness-adapters-01` (tier-to-model mapping per harness).
Until then, the PID "Model assignment" section is authoritative.

- Tiers: `deep-reasoning`, `balanced`, `fast`.
- Agents declare `model_tier` in their frontmatter.
- Project overrides live under `models` in `.productcoach/config.yaml` (`core/schemas/project_config.v1.yaml`).
- Resolution order per agent and harness: project concrete `model` -> project `tier` -> project `tiers` remap -> default tier -> adapter mapping.
