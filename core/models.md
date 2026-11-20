---
id: core-models
kind: core
title: Model tiers and resolution
status: ready
owner_prd: PRD-product-coach-v4-agent-roster-01
canonical_for: [model-tiers, model-resolution]
---

# Model tiers and resolution

Each agent can run on a different model, so the stakeholder can tune quality and
cost per role and compare setups. This file owns the tiers, the default
assignment, and the resolution order. The concrete tier-to-model mapping per
harness (`adapters/<harness>/models.yaml`) is owned by
`PRD-product-coach-v4-harness-adapters-01`.

## Tiers
- `deep-reasoning`: requirements quality, architecture, independent review.
- `balanced`: conversation, orchestration, implementation, validation.
- `fast`: not assigned by default; available for overrides and experiments.

Agents declare an abstract `model_tier` in their frontmatter, never a vendor
model ID.

## Default assignment
The default assignment is an experimental hypothesis, to be confirmed or changed
with model profile comparisons in telemetry (`RED-013`,
`PRD-product-coach-v4-observability-01`). It is a starting point, not settled
evidence that a tier fits a role.

| Agent | Default tier |
|---|---|
| `A1` Product Coach | `balanced` |
| `A2` Product Owner | `deep-reasoning` |
| `A3` UX | `balanced` |
| `A4` Tech Lead | `deep-reasoning` |
| `A5` Software Engineer | `balanced` |
| `A6` QA Engineer | `balanced` |
| `A7` Frontend Engineer | `balanced` |
| `A8` Code Reviewer | `deep-reasoning` |

The agent file frontmatter is the source; this table must match it
(`tools/check_layout.py`). Overlays (`agents/overlays.md`) inherit the base
agent's tier unless the project configuration sets one for the overlay.

## Project override
Optional, in `<project>/.productcoach/config.yaml` under `models`
(`core/schemas/project_config.v1.yaml`):

```yaml
models:
  profile: default            # name of this setup, recorded in telemetry
  tiers:                      # optional: remap a tier per harness
    balanced: { copilot: <model-id>, opencode: <provider/model>, codex: <model-id> }
  agents:                     # optional: per agent id or overlay name
    A4: { tier: deep-reasoning }
    A5: { model: { copilot: <model-id> } }   # concrete model, per harness
```

A missing file or missing keys mean defaults. `profile` defaults to `default`.

## Resolution order
For an agent (or overlay instance) and a harness, take the first rule that
yields a value:

1. **Project concrete model**: `models.agents.<key>.model.<harness>`.
2. **Project tier**: `models.agents.<key>.tier` selects the tier.
3. **Project tier remap**: `models.tiers.<tier>.<harness>` maps the tier to a model.
4. **Default tier**: the agent's `model_tier` selects the tier when rule 2 did not.
5. **Adapter mapping**: `adapters/<harness>/models.yaml` maps the tier to a model.

`<key>` is the overlay name for an overlay instance when the configuration sets
it, otherwise the base agent id. If no rule yields a concrete model, the agent
runs on the session model (see [Harness limits](#harness-limits)).

The effective setup of every agent is
`{agent, harness, profile, tier, tier_source, model, source}` where
`tier_source` is `project_tier`, `default_tier`, or `overlay_inherited`, and
`source` is `project_model`, `project_tier_remap`, `adapter_mapping`, or
`session_model`.
`tools/resolve_models.py` implements this order and is the reference for tests.

## Session start
- `A1` reads the effective model setup at session start, before the first
  handoff, and passes each agent's `model_requested` in its context pack.
- Telemetry records `profile`, `model_requested`, and `model_actual`
  (`skills/record-telemetry`).

## Harness limits
- If the harness cannot run an agent on its own model (for example sequential
  emulation in one session, or no per-agent model setting), the agent runs on the
  session model. The run is never blocked.
- `A1` warns the stakeholder once per session when the effective setup cannot be
  honored, naming the affected agents.
