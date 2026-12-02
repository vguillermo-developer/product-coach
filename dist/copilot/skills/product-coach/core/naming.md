---
id: core-naming
kind: core
title: Display names (Name (code))
canonical_for: [display-names]
owner_prd: PRD-product-coach-v4-audit-redirection-01
---

# Display names

Codes (`A4`, `W6.2`, `MAX_QA_FIX_CYCLES`) are stable identifiers for tools,
telemetry, and cross-references. People read names. Every agent, overlay,
workflow, workflow step, and limit has a display name, and documents and runtime
output present it as `Name (code)` (`RED-001`).

## Where names live
| Element | Name source | Example |
|---|---|---|
| Agent | `display_name` in `agents/<slug>.md` frontmatter | Code Reviewer (`A8`) |
| Overlay | `<overlay>_display_name` in `agents/overlays.md` frontmatter | QA-Security Engineer (`qa_security`) |
| Workflow | `name` in `workflows/<Wn>-*.md` frontmatter | Review & Acceptance (`W7`) |
| Workflow step | `name` of each entry in the workflow `steps` (entries sharing a `step_id` share the name) | Freshness check (`W8.3`) |
| Limit | Name column of `core/limits.md` | Validation fix cycles (`MAX_QA_FIX_CYCLES`) |

The full list of workflow and step names is in `workflows/README.md` (Names).
`tools/check_layout.py` fails when one of these elements has no display name.

## Presentation rules
- Product Coach (`A1`) always presents agents, overlays, workflows, steps, and
  limits to the stakeholder as `Name (code)`, for example "QA Engineer (`A6`)
  rejected Validation (`W6`)".
- Requirement IDs (`FR-`, `NFR-`, `DD-`, `UC-`, `R-`, `Q-`) keep their codes.
  When `A1` mentions one to the stakeholder, it adds a short description, for
  example "`FR-013` (parallel stories in worktrees)".
- Documents use `Name (code)` in prose and headings. Tables may use a Name column
  next to a Code column instead.
- Telemetry keeps codes; reports show `Name (code)`.
- Names are applied to new and edited text. Historical documents (v2, v3, and
  `DONE` PRDs) are not rewritten, and existing runtime text is updated when it is
  edited, not in bulk.
- Codes are never renamed.
