# PRD - Product Coach v4 Architecture Split (01)

## Metadata
- id: `PRD-product-coach-v4-architecture-split-01`
- slug: `product-coach-v4-architecture-split`
- sequence: `01`
- state: `DONE`
- owner: `product-coach`
- date: `2026-11-19`
- pid_baseline_from: `docs/product/v4/PID.md@2026-11-19-ready`
- pid_baseline_to: `docs/product/v4/PID.md@2026-11-19-ready` (no PID change expected)
- coverage_delta: `partial` (`FR-004`, `NFR-004`, `NFR-006`, `NFR-009`, `DD-001`)
- depends_on: none (first v4 PRD)

## Summary
Split the monolithic v3 skill (`SKILL.md` + `internal-skills/` + `references/`) into
the v4 layered layout: **core**, **skills**, **agents**, **workflows**, **standards**,
**tools**, and generated **dist** adapters. This PRD defines the layout, the
canonical file format, the load contract, and the migration map from every v3
file. The content of each layer is detailed in the following PRDs.

## Change goal
- One canonical source per concept, with no duplicated rules across files.
- Each agent loads only its own definition, its skills, and the current workflow
  step (`NFR-004`).
- A layout that adapters can project into any supported harness (`NFR-006`).

## Current gap
- `SKILL.md` is a large kernel that mixes runtime rules, routing, and output
  contracts for every role.
- Governance is spread across `references/policies/*`, `orchestration-playbook.md`,
  and `prompt-presets.md`, with precedence rules that resolve conflicts between
  them.
- Internal modules (`internal-skills/*`) are named in Spanish and duplicate
  `memory-protocol.md` and `pid-prd-standard.md` in several folders.
- `agents/openai.yaml` is Codex-specific metadata sitting at the canonical root.

## Scope included
### Target layout
```
product-coach/
  SKILL.md                 # thin public entrypoint -> loads agents/product-coach.md (A1)
  MANIFEST.md              # version 4.0.0
  core/
    principles.md          # P-01..P-11
    document-model.md      # PID/PRD states, increment PRDs, immutability, supersedes
    invariants.md          # interactive runtime, normalization, E2E opt-in, evidence
    limits.md              # anti-loop limits (single source)
    modes.md               # ask / plan / agent profiles and write_scope
    models.md              # model tiers, default assignment, resolution order
    operational-artifacts.md
    schemas/               # versioned contracts (YAML)
      intake_packet.v1.yaml
      stakeholder_brief.v1.yaml
      handoff.v1.yaml
      rejection_feedback.v1.yaml
      vote.v1.yaml
      story.v1.yaml
      change_brief.v1.yaml
      telemetry_event.v1.yaml
      project_config.v1.yaml # .productcoach/config.yaml: standards + models
  skills/<skill-slug>/SKILL.md (+ references/ only when needed)
  agents/<agent-slug>.md   # A1..A8 + overlays.md
  workflows/<Wn>-<slug>.md # W1..W8
  standards/               # default engineering standards (owned by A4)
  tools/                   # build_adapters.py, telemetry.py
  adapters/<harness>/      # capabilities.yaml + templates (Copilot CLI, OpenCode, Codex)
  tests/conformance/       # cross-harness scenarios S1..S5
  dist/<harness>/          # generated, never edited by hand
  docs/product/            # PID/PRDs (unchanged location)
  .productcoach/           # operational workspace of this repo
```

### Canonical file format
- Markdown with YAML frontmatter for skills, agents, and workflows; YAML for schemas.
- Frontmatter keys are machine-read by adapters and by `--check`. The body is the
  instruction text for the model.
- All runtime artifacts are written in English (`NFR-009`).

### Skill catalog and migration map
| v4 skill | Source in v3 | Used by |
|---|---|---|
| `normalize-input` | `internal-skills/normalizar-entrada` + `policies/intake-hardening.md` (normalization part) | `A1` |
| `clarify-and-brief` | `policies/intake-hardening.md` (scoring, question protocol) + preset `request-hardening` | `A1` |
| `maintain-pid` | `internal-skills/definir-pid` | `A2` |
| `write-prd` | `internal-skills/definir-prd` + preset `prd-create-draft` | `A2` |
| `refine-prd` | `internal-skills/refinar-pid-prd` + preset `prd-refine` | `A2`, `A3`, `A4` |
| `vote-readiness` | `policies/delivery-governance.md` (committee) + preset `prd-ready-gate` | `A2`, `A3`, `A4` |
| `review-ui-ux` | `internal-skills/analizar-ui-ux` + `policies/runtime-gates.md` (visual slice) | `A3`, `A7` |
| `design-architecture` | new | `A4` |
| `evaluate-dependency` | `policies/runtime-gates.md` (build-vs-buy) | `A4`, `proposer_engineer`, `qa_security` |
| `decompose-stories` | `policies/delivery-governance.md` (planner) + preset `prd-implement-ready-standard` | `A4` |
| `implement-story` | `internal-skills/implementar-prd` | `A5`, `A7` |
| `review-code` | new | `A8` |
| `validate-technical` | preset `prd-qa-fix` + `policies/runtime-gates.md` (E2E opt-in) | `A6` |
| `validate-functional` | new | `A2` |
| `document-change` | preset `prd-close-done` + `W8.5` rules | `A2` |
| `record-telemetry` | `policies/operational-artifacts.md` (telemetry part) | all |

### v3 files: destination
| v3 file | v4 destination |
|---|---|
| `SKILL.md` | Thin entrypoint + `agents/product-coach.md` + `core/invariants.md` |
| `references/orchestration-playbook.md` | `workflows/*` + `agents/product-coach.md` |
| `references/prompt-presets.md` | Workflow steps (each preset becomes a step definition) |
| `references/agent-orchestration-model.md` | `agents/*` + `workflows/*` |
| `references/agent-catalog.yaml` / `.md` | `agents/*.md` frontmatter (source) + generated index |
| `references/policies/document-governance.md` | `core/document-model.md` |
| `references/policies/delivery-governance.md` | `workflows/*` + `core/limits.md` |
| `references/policies/runtime-gates.md` | `core/invariants.md` + `review-ui-ux` + `evaluate-dependency` + `validate-technical` |
| `references/policies/intake-hardening.md` | `normalize-input` + `clarify-and-brief` |
| `references/policies/operational-artifacts.md` | `core/operational-artifacts.md` + `record-telemetry` |
| `references/policies/flow-selection.md` | **Removed** (`lite`/`full` removed) |
| preset `change-contract-implement-lite` | **Removed** (replaced by `W8`) |
| `internal-skills/*/references/memory-protocol.md`, `pid-prd-standard.md` | Deduplicated into `core/document-model.md` |
| `agents/openai.yaml` | Codex adapter template (`PRD-...-harness-adapters-01`) |
| `.productcoach/tools/token_meter.py` | Replaced by `tools/telemetry.py` (`PRD-...-observability-01`) |
| `.productcoach/change-contracts/` | Deprecated; warned and ignored |

### Load contract
- Each agent file declares `loads`: the core files and skills it needs. A workflow
  step adds only its own step definition.
- No agent loads all of `core/` by default. `principles.md` and `invariants.md`
  are always loaded; the other core files load on demand.

## Scope excluded
- The content of agents, workflows, modes, standards, telemetry, and adapters
  (PRDs 02–07).
- Agent DocIR / machine-first documentation.
- Changes to historical v2/v3 docs.

## Requirements
- `ARCH-001` The repository follows the target layout above.
- `ARCH-002` Every v3 runtime file has an explicit v4 destination or an explicit
  removal; no rule is lost silently.
- `ARCH-003` Each rule has exactly one canonical location; other files reference
  it and do not restate it.
- `ARCH-004` Skills, agents, and workflows use Markdown with YAML frontmatter;
  schemas use versioned YAML.
- `ARCH-005` Skill, agent, and workflow slugs are in English and kebab-case.
- `ARCH-006` The public entrypoint remains a single skill named `product-coach`.
- `ARCH-007` Each agent declares a `loads` list; loading beyond it is a defect.
- `ARCH-008` `dist/` is generated only and is excluded from manual edits.
- `ARCH-009` `MANIFEST.md` moves to `4.0.0` and lists the v3-to-v4 breaking changes.
- `ARCH-010` v3 `internal-skills/`, `references/`, and `agents/openai.yaml` are
  removed once their content is migrated.

## Acceptance criteria
- `AC-ARCH-001` The target layout exists, and every file in the migration tables is
  migrated or removed as stated.
- `AC-ARCH-002` A traceability check lists each v3 normative rule and its v4
  location, with no gaps.
- `AC-ARCH-003` No v4 runtime file references `lite`, `full`, Change Contract,
  `flow-selection`, or Spanish module names.
- `AC-ARCH-004` Each agent's `loads` list resolves to existing files.
- `AC-ARCH-005` `MANIFEST.md` states `4.0.0` and the breaking changes.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: layout, migration map, and config schema cover every v3 rule
- `UX` (weight 1): n/a: no user-visible surface; stakeholder interaction unchanged
- `Tech Lead` (weight 2): approve: Q-ARCH-001/002 resolved; the load contract and models.md placement are implementable
- weighted_result: `3/3` of eligible votes
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- note: committee emulated sequentially by a single model under the v3 process (bootstrap); stakeholder go-ahead is still required before implementation

## Risks
- `R-ARCH-001` Rules lost during migration. Mitigation: `AC-ARCH-002` traceability
  check.
- `R-ARCH-002` Too many small skills increase load overhead. Mitigation: `loads`
  contract and token telemetry per step.

## References and traceability
- PID: `docs/product/v4/PID.md` (`FR-004`, `FR-005`, `FR-006`, `NFR-004`, `NFR-006`,
  `NFR-009`, `DD-001`, `DD-004`).

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-ARCH-001` Is the root `SKILL.md` hand-written canonical or generated per
  harness? Resolved: hand-written, harness-neutral, and projected by adapters.
- `Q-ARCH-002` Should `clarify-and-brief` stay separate from `normalize-input`?
  Resolved: keep them separate, because normalization must stay route-neutral.

## Implementation and QA record (2026-11-19)
- Transition: `READY -> QA` after all stories were implemented and the code review findings were fixed.
- Implementation request: explicit stakeholder request ("planifica e implementa") and plan approval; `phase_lock=implementation` for this PRD only.
- Scope decision (assumption, stakeholder unavailable): faithful migration of v3 rules. Agents and workflows are skeletons whose v4 redesign belongs to PRDs 02 and 03. New-only artifacts are stubs with `owner_prd`.
- Stories: S1 core and schemas; S2 16 skills (13 migrated, 3 stubs); S3 agents A1..A8 plus overlays; S4 workflows W1..W8 plus routing index; S5 thin root `SKILL.md`, `MANIFEST.md` 4.0.0, Codex template, periphery stubs; S6 `tools/check_layout.py` and `docs/product/v4/migration/v3-to-v4-traceability.md`; S7 v3 `internal-skills/`, `references/`, `agents/openai.yaml` removed. S2..S4 ran as parallel subagents.
- Code review (A8 emulated): 6 findings (W5.4 owner, W3 consolidation, duplicated classification targets, story status field names, W8.1 skill, checker line numbers). All fixed.
- Technical QA (A6 emulated):
  - `python3 tools/check_layout.py` -> `OK: 549 checks passed`.
  - A negative test with an injected forbidden term, a missing key, a broken `loads`, and a v3 path detected all 4 problems with correct line numbers.
  - The traceability heading coverage check found no unmapped v3 file or section.

| AC | Result | Evidence |
|---|---|---|
| `AC-ARCH-001` | pass | Checker layout and schema checks; v3 paths absent |
| `AC-ARCH-002` | pass | `docs/product/v4/migration/v3-to-v4-traceability.md` (S1..S4 tables, removed concepts, review fixes) |
| `AC-ARCH-003` | pass | Checker forbidden-term scan of runtime files (excluding `migrated_from`) |
| `AC-ARCH-004` | pass | Checker `loads` resolution for agents and skills |
| `AC-ARCH-005` | pass | `MANIFEST.md` declares `4.0.0` and the breaking changes |

- Notes for later PRDs:
  - Skills under `skills/` carry `name` frontmatter, so harness discovery may expose them as separate skills. Keeping a single public entrypoint (`ARCH-006`) must be enforced by the adapters (`PRD-product-coach-v4-harness-adapters-01`).
  - `.productcoach/` of this repository still uses v3 telemetry until `PRD-product-coach-v4-observability-01`.

## Closure record (W7, 2026-11-19)
- Functional validation and acceptance: confirmed by the stakeholder ("el
  architecture split está ya validado") after the agent roster closure.
- Transition: `QA -> DONE`.
- PID sync: not required (`pid_baseline_to` unchanged).
- This PRD is now immutable except for editorial errata.

## Token cost table
- `status`: `pending-finalize`
- `work_id`: `PRD-product-coach-v4-architecture-split-01`
