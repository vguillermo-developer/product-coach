# v3 -> v4 Traceability Map

- PRD: `PRD-product-coach-v4-architecture-split-01` (`AC-ARCH-002`)
- Date: `2026-11-19`
- Purpose: every normative rule of the v3 runtime (`SKILL.md`, `internal-skills/`, `references/`, `agents/openai.yaml`) mapped to its v4 location or to an explicit removal. v3 files were deleted after this map was completed; they remain available in git history (commit `81b5ad5` and earlier).
- Actions: `migrated` (moved, translated if needed), `merged` (deduplicated with another source), `referenced-core` / `referenced` (rule lives in a core file and is referenced), `deferred-workflows` (owned by a workflow file), `removed` (dropped because v4 removed the concept; reason in note).

## Review fixes (code review, 2026-11-19)
- `W5.4` PRD write moved to `A2`; `W3` owner unified as `A1`; voters no longer set PRD state (`skills/vote-readiness`); classification targets single-sourced in `workflows/README.md`; story status field names single-sourced in `skills/implement-story`; `W8.1` uses `skills/decompose-stories`; checker line numbers fixed.

## Workflows and handoffs (PRD-product-coach-v4-workflows-handoffs-01, 2026-11-19)
- `WF-015`: the v3 route matrix (`references/orchestration-playbook.md#route-matrix`), prompt presets (`references/prompt-presets.md`), and delivery-governance policy (`references/policies/delivery-governance.md`) are absent from the runtime (enforced by `tools/check_layout.py`, `REMOVED_V3_PATHS` and forbidden paths); their rules live in `workflows/` as mapped below.
- The interim handoff checklist of `agents/product-coach.md` is replaced by `core/schemas/handoff.v1.yaml`; the v3 roster fields are carried by the workflow step definitions.
- `W8` no longer names the removed v3 small-path sources in its frontmatter (`AC-WF-006`); they are listed only in this map.

## Removed concepts (summary)
- `lite` / `full` flows, risk `R`, structural triggers, lite eligibility and triad approval, `E_lite`/`E_full`, `flow-decision.json` (PID `DD-004`).
- Change Contract and the `change-contract-implement-lite` preset; replaced by `W8` with post-delivery documentation (PID `DD-011`).
- A1 flow selection; A4 code-review gate (moves to A8); A6 PID quality baseline and closure recommendation (A6 = technical validation only).
- v3 readiness rule "dependency evaluation closed before READY": in v4 dependency evaluation runs in `W4`, after `READY` (PID Dependency evaluation).

## S1 — Core, schemas, manifest, Codex template

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| SKILL.md#normative-precedence | core/principles.md#precedence | migrated | Precedence restated for the v4 layers |
| SKILL.md#mandatory-input-normalization | core/invariants.md#input-normalization | migrated | Procedure in skills/normalize-input |
| SKILL.md#normalization-settings-override-contract | core/invariants.md#input-normalization | migrated | |
| SKILL.md#non-negotiable-runtime-rules | core/invariants.md (all sections) | migrated | lite/full, Change Contract rules removed; READY->QA, DONE immutability -> core/document-model.md |
| SKILL.md#non-negotiable-runtime-rules ("never suggest promoting memory") | core/invariants.md#project-behavior-memory | migrated | |
| references/policies/document-governance.md#canonical-model | core/document-model.md#canonical-model, #operations-by-state | migrated | |
| references/policies/document-governance.md#naming | core/document-model.md#naming | migrated | Increment PRD naming added (PID W8) |
| references/policies/document-governance.md#state-transitions | core/document-model.md#prd-transitions | migrated | Triggers mapped to W2..W7 |
| references/policies/document-governance.md#pid-prd-cohesion | core/document-model.md#pid-update-policy, #operations-by-state | migrated | |
| internal-skills/*/references/pid-prd-standard.md#canonical-document-model | core/document-model.md#canonical-model | merged | Three copies deduplicated (definir-prd copy = superset) |
| internal-skills/*/references/pid-prd-standard.md#pid-role | core/document-model.md#pid-role | migrated | |
| internal-skills/*/references/pid-prd-standard.md#prd-role | core/document-model.md#prd-role | migrated | |
| internal-skills/*/references/pid-prd-standard.md#hybrid-execution-support-lite-full | - | removed | lite/full removed in v4 (PID DD-004) |
| internal-skills/*/references/pid-prd-standard.md#structural-triggers-that-force-full | - | removed | lite/full removed in v4 |
| internal-skills/*/references/pid-prd-standard.md#prd-state-model | core/document-model.md#prd-transitions | merged | |
| internal-skills/*/references/pid-prd-standard.md#prd-readiness-committee-gate | skills/vote-readiness, core/limits.md | referenced | Same rules as delivery-governance readiness committee (see S2) |
| internal-skills/*/references/pid-prd-standard.md#naming-conventions | core/document-model.md#naming | merged | |
| internal-skills/*/references/pid-prd-standard.md#core-process-rules | core/document-model.md#prd-role, #coherence-checks | migrated | |
| internal-skills/*/references/pid-prd-standard.md#pid-content-minimum | core/document-model.md#pid-content-minimum | migrated | RF/RN -> FR/NFR |
| internal-skills/*/references/pid-prd-standard.md#prd-content-minimum | core/document-model.md#prd-content-minimum | migrated | |
| internal-skills/definir-prd/references/pid-prd-standard.md#build-vs-buy-minimum | skills/evaluate-dependency | migrated | See S2 |
| internal-skills/*/references/pid-prd-standard.md#change-contract-content-minimum | - | removed | Change Contract removed (PID DD-004) |
| internal-skills/*/references/pid-prd-standard.md#pid-update-policy | core/document-model.md#pid-update-policy | migrated | |
| internal-skills/*/references/pid-prd-standard.md#coherence-checks-required-in-all-skills | core/document-model.md#coherence-checks | migrated | |
| internal-skills/*/references/pid-prd-standard.md#context-discovery-heuristics | core/document-model.md#context-discovery-heuristics | migrated | FR/NFR hints added; legacy hints kept |
| internal-skills/*/references/memory-protocol.md#location, #files, #schema | core/operational-artifacts.md#project-behavior-memory | merged | Three identical copies deduplicated |
| internal-skills/*/references/memory-protocol.md#operational-rules | core/invariants.md#project-behavior-memory | migrated | |
| internal-skills/*/references/memory-protocol.md#precedence | core/principles.md#precedence | merged | |
| references/policies/runtime-gates.md#interactive-mode | core/invariants.md#runtime-mode | migrated | |
| references/policies/runtime-gates.md#anti-hallucination | core/invariants.md#anti-hallucination | migrated | |
| references/policies/runtime-gates.md#visual-slice | core/invariants.md#visual-slice | migrated | Procedure in skills/review-ui-ux |
| references/policies/runtime-gates.md#automated-browser-e2e-validation | core/invariants.md#automated-browser-e2e-validation | migrated | |
| references/policies/runtime-gates.md#dependency-build-vs-buy-gate | core/invariants.md#dependencies + skills/evaluate-dependency | migrated | Renamed to dependency evaluation |
| references/policies/delivery-governance.md#anti-loop-limits | core/limits.md | migrated | MAX_REVIEW_CYCLES and MAX_SMALL_CHANGE_STORIES added (PID) |
| references/policies/delivery-governance.md#anti-loop-limits (decision-supersedes) | core/invariants.md#decisions | migrated | |
| references/policies/flow-selection.md (all sections) | - | removed | lite/full, R, lite eligibility, triad approval removed (PID DD-004); small changes -> workflows/W8-small-change.md |
| references/policies/operational-artifacts.md#storage | core/operational-artifacts.md#storage | migrated | change-contracts and metrics paths deprecated |
| references/policies/operational-artifacts.md#temporary-context, #required-temporary-context-metadata | core/operational-artifacts.md#temporary-context | migrated | |
| references/policies/operational-artifacts.md#telemetry | skills/record-telemetry | migrated | See S2; v4 format owned by observability PRD |
| references/policies/operational-artifacts.md#cleanup | core/operational-artifacts.md#cleanup | migrated | Trigger extended to W8.5 |
| internal-skills/normalizar-entrada/references/intake-packet-schema.md#contract-goals, #routing-agnostic-boundary, #canonical-shape, #field-inventory-item-shapes | core/schemas/intake_packet.v1.yaml | migrated | transparency keys translated; forbidden_fields extended with workflow_id, w8_eligibility |
| internal-skills/normalizar-entrada/references/intake-packet-schema.md#settings-semantics | core/invariants.md#input-normalization | migrated | |
| internal-skills/normalizar-entrada/references/intake-packet-schema.md#guardrails | skills/normalize-input | migrated | See S2 |
| agents/openai.yaml | adapters/codex/templates/openai.yaml | migrated | Description translated to English |
| MANIFEST.md | MANIFEST.md | migrated | 4.0.0 with breaking changes; older highlights referenced from v3 PID and git history |

## S2 — Skills


- PRD: `PRD-product-coach-v4-architecture-split-01` (story S2: v3 module and policy content -> `skills/<slug>/SKILL.md`)
- Date: 2026-11-19
- Scope: every v3 source used for the 16 v4 skills. v3 content owned by other stories (`SKILL.md` root, `references/orchestration-playbook.md`, `references/agent-orchestration-model.md`, `references/agent-catalog.*` canonical actors, `references/policies/document-governance.md`, `references/policies/flow-selection.md`) is listed only where a skill used it.
- Actions: `migrated` (rule now lives in the skill), `merged` (combined with other sources in one skill section), `referenced-core` (rule already canonical in `core/*`; skill references it), `removed` (v4 removed the concept), `other-story` (destination owned by another v4 PRD/story).

### Skill catalog (result)
| Skill | Status | Used by |
|---|---|---|
| `normalize-input` | migrated | A1 |
| `clarify-and-brief` | migrated | A1 |
| `maintain-pid` | migrated | A2 |
| `write-prd` | migrated | A2 |
| `refine-prd` | migrated | A2, A3, A4 |
| `vote-readiness` | migrated | A2, A3, A4 (`committee_member`) |
| `review-ui-ux` (+ `references/ui-review-playbook.md`) | migrated | A3, A7 |
| `evaluate-dependency` | migrated | A4, `proposer_engineer`, `qa_security` |
| `decompose-stories` | migrated | A4 |
| `implement-story` | migrated | A5, A7 |
| `validate-technical` | migrated | A6 |
| `document-change` | migrated | A2 |
| `record-telemetry` | migrated (owner_prd observability) | all agents |
| `design-architecture` | ready (defined by workflows-handoffs) | A4 |
| `review-code` | ready (defined by agent-roster) | A8 |
| `validate-functional` | ready (defined by workflows-handoffs) | A2 |

### Cross-cutting rules (apply to every module below)
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| all modules#"Read references/... before acting" | skill frontmatter `loads` | migrated | Load contract replaces read instructions. |
| all modules#Output format: `agent_roster`, `agent_context_pack_summary`, `spawn_strategy`, `parallelism_mode`, `consolidation_owner`, `consolidation_rule` | workflow step definitions (`workflows/*`) + `handoff.v1` | removed | v4 workflows declare actors per step; runtime roster fields are superseded (other-story: workflows-handoffs PRD). |
| all modules#"Modify only product documentation / never implement code" | each skill `## Guardrails` + `core/modes.md` (`write_scope`) | migrated | Expressed as mode + `write_scope` per skill. |
| all modules#"Use user input language by default; English when unclear" | normalize-input, maintain-pid, write-prd `## Guardrails` | migrated | Applies to stakeholder-facing text and product docs; runtime artifacts are English (`NFR-009`). |
| all modules#"Stop and ask on contradictions/ambiguity" | `core/invariants.md#Anti-hallucination`; skills escalate via chain to A1 | referenced-core | v4: only A1 talks to the stakeholder (`P-01`, `FR-028`). |
| all modules#"read/write project memory if user approves" | `core/operational-artifacts.md#Project behavior memory`, `core/invariants.md#Project behavior memory` | referenced-core | Referenced from maintain-pid, write-prd, refine-prd, implement-story. |
| internal-skills/*/agents/openai.yaml (6 files) | Codex adapter template | other-story | Owned by `PRD-product-coach-v4-harness-adapters-01`; not migrated into skills (Codex-specific metadata, Spanish display names dropped). |

### internal-skills/normalizar-entrada/SKILL.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| SKILL.md#frontmatter (name/description) | skills/normalize-input/SKILL.md#frontmatter | migrated | Renamed `normalize-input`; description translated. |
| SKILL.md#Objective | skills/normalize-input/SKILL.md#Purpose | migrated | |
| SKILL.md#Scope (runs before routing/discovery) | skills/normalize-input/SKILL.md#Scope; `core/invariants.md#Input normalization` | merged | |
| SKILL.md#Scope (raw prompt never downstream input) | `core/invariants.md#Input normalization` | referenced-core | |
| SKILL.md#Scope (routing-agnostic, forbidden outputs) | normalize-input#Scope + `core/schemas/intake_packet.v1.yaml#forbidden_fields` | referenced-core | `flow_decision` kept as forbidden field in core schema. |
| SKILL.md#Scope (no persistence) | normalize-input#Scope | migrated | |
| SKILL.md#Settings (defaults, precedence, request-scoped, disabled -> status) | `core/invariants.md#Input normalization`; normalize-input#Procedure step 1 | referenced-core | |
| SKILL.md#Settings (debug block markers, reader restriction) | normalize-input#Procedure step 9 + #Guardrails | migrated | |
| SKILL.md#Non-Negotiable Rules (all 11 items) | normalize-input#Guardrails | migrated | "Do not include routing fields" -> reference to schema `forbidden_fields`. |
| SKILL.md#Workflow steps 1-10 | normalize-input#Procedure 1-10 | migrated | "Product Coach" -> `A1`. |
| SKILL.md#Output Format | normalize-input#Outputs | migrated | |

### internal-skills/normalizar-entrada/references/intake-packet-schema.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| intro (official input after creation) | `core/invariants.md#Input normalization` | referenced-core | |
| #Contract Goals | `core/schemas/intake_packet.v1.yaml#contract_goals` | referenced-core | |
| #Routing-Agnostic Boundary | `core/schemas/intake_packet.v1.yaml#forbidden_fields` | referenced-core | `likely_flow` dropped (flow removed); `workflow_id`, `w8_eligibility` added in core. |
| #Canonical Shape | `core/schemas/intake_packet.v1.yaml#shape` | referenced-core | `entendido/falta_o_conflicto/pregunta` -> `understood/missing_or_conflict/question`. |
| #Field Inventory Item Shapes (explicit, inferred, unknown, contradictions, assumptions_not_made, question_candidates) | `core/schemas/intake_packet.v1.yaml#item_shapes` | referenced-core | |
| #Settings Semantics | `core/invariants.md#Input normalization`; normalize-input#Procedure 1, 9 | referenced-core | |
| #Guardrails (10 items) | normalize-input#Guardrails | migrated | Including "work on this" != install/release and no AC from best practices. |

### references/policies/intake-hardening.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Core Rule (first ask is draft intent) | skills/clarify-and-brief/SKILL.md#Purpose | migrated | |
| #Core Rule (route from intake_packet; raw prompt not used; debug only for fidelity) | clarify-and-brief#Inputs; `core/invariants.md#Input normalization` | merged | |
| #Request Brief (business/user outcome, scope, AC, constraints, affected areas, dependency assumptions) | clarify-and-brief#Procedure step 1 | migrated | `request_brief` -> `stakeholder_brief` fields (workflows PRD). |
| #Request Brief (source fields of the packet; routing fields derived outside) | clarify-and-brief#Inputs | migrated | |
| #Request Brief (visual extension: screen/flow, viewport, states, evidence) | clarify-and-brief#Procedure step 2 | migrated | Detection rule itself in `core/invariants.md#Visual slice`. |
| #Scoring And Scope Freeze (score, draft/frozen, `< 0.85` asks, terse-ask round) | clarify-and-brief#Procedure steps 3, 5, 6, 8 | migrated | Gate matches W1 gate in workflows PRD. |
| #User Transparency | clarify-and-brief#Transparency | migrated | Keys translated to English. |
| #Critical Unknowns (10 items) | clarify-and-brief#Procedure step 4 | migrated | |
| #Question Protocol | clarify-and-brief#Procedure step 5 | migrated | Bounded by `MAX_QUESTION_ROUNDS` (`core/limits.md`). |
| #Transport (plain text default; native optional) | clarify-and-brief#Question channel | migrated | PID wins: native UI preferred when supported, `ask` mode for long conversations, plain text fallback. Native-only demand -> ask to switch harness/mode kept. |

### references/prompt-presets.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| intro (presets after normalization and route matrix) | `workflows/*` step definitions | removed | Route matrix and presets replaced by workflows (`WF-015`). |
| #Shared Mandatory Block: consume normalized input, not raw prompt | `core/invariants.md#Input normalization` | referenced-core | |
| #Shared Mandatory Block: no packet -> back to normalization; disabled -> report status | `core/invariants.md#Input normalization` | referenced-core | |
| #Shared Mandatory Block: keep unknown visible / inferred evidence-backed | normalize-input#Guardrails; `core/invariants.md#Anti-hallucination` | merged | |
| #Shared Mandatory Block: coherence/compatibility/completeness via policies | `core/document-model.md#Coherence checks` | referenced-core | |
| #Shared Mandatory Block: resolve actors from catalog/orchestration model | `agents/*`, `workflows/*` | other-story | |
| #Shared Mandatory Block: state evidence for decisions | `core/principles.md` (`P-03`), `core/invariants.md#Decisions` | referenced-core | |
| #Shared Mandatory Block: plain-text questions by default | clarify-and-brief#Question channel | migrated | Updated to PID channel preference. |
| #Shared Mandatory Block: policies normative, presets output shape | `core/principles.md#Precedence` | referenced-core | |
| #intake-normalization | skills/normalize-input/SKILL.md | migrated | |
| #request-hardening (purpose, outputs) | skills/clarify-and-brief/SKILL.md#Purpose, #Outputs | migrated | Recommendation `continue clarification`/`ready to route` -> `continue-clarification`/`ready-to-hand-off`. Internal PO/UX/TL "lenses" in W1 removed: v4 W1 is owned by A1 alone. Roster outputs removed (see cross-cutting). |
| #ui-ux-review | skills/review-ui-ux/SKILL.md | migrated | Outputs kept; `ui_review_pack_ref` added to outputs. |
| #pid-maintain | skills/maintain-pid/SKILL.md | migrated | |
| #prd-create-draft | skills/write-prd/SKILL.md | migrated | Build-vs-buy section -> flagged for A4 (`W4`, evaluate-dependency). Flow-selection policy ref removed. |
| #prd-refine | skills/refine-prd/SKILL.md | migrated | |
| #prd-ready-gate | skills/vote-readiness/SKILL.md | migrated | |
| #prd-implement-ready-standard (planning: plan, traceability, dependency/risk summary, impacted files, planner checkpoints) | skills/decompose-stories/SKILL.md | merged | "`full` flow" qualifier removed. |
| #prd-implement-ready-standard (execution: report, per-task status, compatibility assessment, QA fields) | skills/implement-story/SKILL.md | merged | |
| #prd-implement-ready-standard (PRD adjustments if needed) | decompose-stories#Procedure step 3 | migrated | A4 does not edit the PRD; rejects to `W2` with feedback (PRD `READY -> TO REFINE`). |
| #prd-implement-ready-standard (state transition result) | decompose-stories#Replan and coordination | migrated | `READY -> QA` only after A8 approvals (`FR-015`). |
| #change-contract-implement-lite | — | removed | Change Contract and `lite` removed (`DD-004`); replaced by `W8` (other-story: workflows PRD). |
| #prd-qa-fix | skills/validate-technical/SKILL.md (A6) + skills/implement-story/SKILL.md step 12 (fixes) | merged | A6 no longer executes fixes (no code edits); `QA -> DONE` decision moved to W7 acceptance; `QA -> READY` via rejection to W5. |
| #prd-close-done | skills/document-change/SKILL.md#close-prd | migrated | Telemetry/cleanup summary -> record-telemetry + `core/operational-artifacts.md#Cleanup`. |

### internal-skills/definir-pid/SKILL.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Objective | skills/maintain-pid/SKILL.md#Purpose | migrated | PO+UX roster -> A2 with A3 collaboration (procedure step 7). |
| #Non-negotiable: docs only, no code | maintain-pid#Guardrails | migrated | |
| #Non-negotiable: roster A2+A3; A6 for PID READY baseline | maintain-pid#Procedure 7 | migrated / removed | A6 PID quality-baseline removed: v4 narrows A6 to technical validation. |
| #Non-negotiable: QA->DONE PID sync after closure validated, not owning closure | maintain-pid#Operations (`sync`) | migrated | Closure owner now A1 acceptance in W7 + document-change. |
| #Non-negotiable: PID canonical; product behavior not tasks | `core/document-model.md#PID role` | referenced-core | |
| #Non-negotiable: `ui-problem-framed` as evidence | maintain-pid#Inputs; `core/document-model.md#PID role` | merged | |
| #Non-negotiable: numbering RF/RN/DD | `core/document-model.md#Naming` | referenced-core | v4 prefixes `FR/NFR/DD/UC/R/Q`. |
| #Non-negotiable: coverage status | maintain-pid#Procedure 6 | migrated | |
| #Non-negotiable: coherence with PIDs/PRDs/behavior | maintain-pid#Procedure 3 | migrated | Checks in core. |
| #Non-negotiable: stop and ask | maintain-pid#Procedure 4 | migrated | Escalated via A1. |
| #Non-negotiable: language | maintain-pid#Guardrails | migrated | |
| #Workflow 1-7 | maintain-pid#Procedure 1-8 | migrated | Input now `stakeholder_brief` (A2 never consumes raw input). |
| #Output format | maintain-pid#Outputs | migrated | Roster fields removed. |

### internal-skills/definir-prd/SKILL.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Objective (create/update + closure synthesis) | skills/write-prd/SKILL.md#Purpose; skills/document-change/SKILL.md | merged | Split: creation/update -> write-prd; closure -> document-change. |
| #Non-negotiable: docs only | write-prd#Guardrails | migrated | |
| #Non-negotiable: roster per operation; PID sync separate | write-prd#Inputs; document-change#close-prd step 3 | migrated | |
| #Non-negotiable: single PRD model; states; DONE -> new PRD | write-prd#Procedure 2, #Guardrails; `core/document-model.md#States` | merged | |
| #Non-negotiable: PID canonical / PRD delta; `before -> after`; PID sync intent | write-prd#Procedure 6 | migrated | |
| #Non-negotiable: visual slice refs | write-prd#Procedure 7 | migrated | |
| #Non-negotiable: naming `PRD-<slug>-01.md` | `core/document-model.md#Naming` | referenced-core | |
| #Non-negotiable: stop and ask (contradictions, state ambiguity, mixed scope) | write-prd#Procedure 4 | migrated | |
| #Non-negotiable: run `library-evaluation-gate` before finalizing solution intent | write-prd#Procedure 8; skills/evaluate-dependency | migrated | Moved to `W4` (PID: dependency evaluation is an A4 step); write-prd only flags it. Gate renamed `dependency-evaluation-gate`. |
| #Non-negotiable: framework-native first, primary evidence, rejection criteria, unanimous adopt vote | skills/evaluate-dependency/SKILL.md#Procedure | migrated | |
| #Non-negotiable: committee-context temp files | write-prd#Procedure 10; vote-readiness#Procedure 8; `core/operational-artifacts.md` | merged | |
| #Non-negotiable: QA->DONE preserve QA fields | document-change#close-prd step 4 | migrated | |
| #Non-negotiable: language | write-prd#Guardrails | migrated | |
| #Committee readiness gate rules (members, weights, unanimity, iterations, dissent, override) | skills/vote-readiness/SKILL.md; `core/limits.md#Escalation` | merged | Weights recorded for analysis only (`Q-WF-002`). Iterations 1-2: v4 returns consolidated feedback to W2 (instead of asking the user directly). |
| #Committee readiness gate rules (adopt-third-party needs complete build-vs-buy block for READY) | skills/evaluate-dependency (W4) | removed | v4 moves dependency evaluation after READY (`W4`); not a readiness criterion any more. |
| #Operation and state workflow 1-4, 7-8 | write-prd#Procedure 1-5 | migrated | |
| #Operation and state workflow 2 (readiness gate op) | vote-readiness | migrated | |
| #Operation and state workflow 5, 9 (dependency decision and block) | evaluate-dependency | migrated | |
| #Operation and state workflow 6 (QA->DONE validation) | document-change#close-prd | migrated | |
| #Operation and state workflow 10-12 | write-prd#Procedure 6-7 | migrated | Section "Cambios a requisitos del PID" -> "PID requirement changes". |
| #Operation and state workflow 13 (memory) | write-prd#Guardrails | referenced-core | |
| #Output format | write-prd#Outputs; vote-readiness#Outputs; document-change#Outputs; evaluate-dependency#Outputs | merged | |

### internal-skills/*/references/pid-prd-standard.md (3 copies: definir-pid, definir-prd, implementar-prd)
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Canonical document model | `core/document-model.md#Canonical model` | referenced-core | |
| #PID role | `core/document-model.md#PID role` | referenced-core | |
| #PRD role | `core/document-model.md#PRD role` | referenced-core | |
| #Hybrid execution support (`lite` / `full`) | — | removed | `DD-004`. |
| #Structural triggers that force `full` | — | removed | Concept removed; `W8` eligibility criteria (PID) cover shared-contract changes. |
| #PRD state model | `core/document-model.md#PRD transitions` | referenced-core | |
| #PRD readiness committee gate | skills/vote-readiness; `core/limits.md` | merged | |
| #Naming conventions | `core/document-model.md#Naming` | referenced-core | |
| #Core process rules (live docs, critical analysis, traceability) | `core/document-model.md`; decompose-stories#Procedure 3-4 | merged | Change Contract mention removed. |
| #PID content minimum | `core/document-model.md#PID content minimum` | referenced-core | |
| #PRD content minimum | `core/document-model.md#PRD content minimum` | referenced-core | Spanish section names translated in core. |
| #Build-vs-buy minimum (definir-prd/implementar-prd copies) | skills/evaluate-dependency/SKILL.md#Outputs, #Procedure | migrated | Renamed dependency evaluation; `library-evaluation-gate` -> `dependency-evaluation-gate`; decisions unchanged. |
| #Change Contract content minimum | — | removed | `DD-004`. |
| #PID update policy | `core/document-model.md#PID update policy` | referenced-core | |
| #Coherence checks required in all skills | `core/document-model.md#Coherence checks` | referenced-core | |
| #Context discovery heuristics | `core/document-model.md#Context discovery heuristics` | referenced-core | |

### internal-skills/*/references/memory-protocol.md (3 identical copies)
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Location, #Files, #rules.yaml suggested schema | `core/operational-artifacts.md#Project behavior memory` | referenced-core | `skill` field now targets v4 skill slugs. |
| #Operational rules | `core/invariants.md#Project behavior memory` | referenced-core | |
| #Precedence | `core/principles.md#Precedence` | referenced-core | |

### internal-skills/refinar-pid-prd/SKILL.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Objective (roster per doc type) | skills/refine-prd/SKILL.md#Purpose | migrated | Role lenses A2/A3/A4. |
| #Modes (audit/refine, default audit) | refine-prd#Modes | migrated | Only A2 edits (A3/A4 are `plan` mode). |
| #Non-negotiable: docs only; explicit roster | refine-prd#Modes, #Guardrails | migrated | |
| #Non-negotiable: eligibility (not implemented; DRAFT/TO REFINE/READY; QA -> fix; DONE -> new PRD) | refine-prd#Eligibility | migrated | |
| #Non-negotiable: visual criteria preserved | refine-prd#Procedure 3 (visual quality) | migrated | |
| #Non-negotiable: harden build-vs-buy rationale | refine-prd#Procedure 3 (dependency hardening) | migrated | |
| #Non-negotiable: coherence checks; stop and ask; mixed scope; language | refine-prd#Procedure 3, 6 | migrated | |
| #Refinement workflow 1-9 | refine-prd#Procedure 1-7 | migrated | |
| #Output format | refine-prd#Outputs | migrated | Routing values `refinar/qa-fix/nuevo-prd/cerrar` -> `qa-fix/new-prd/close` (+ refined state). |

### internal-skills/refinar-pid-prd/references/refinement-playbook.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Scope of refinement | refine-prd#Purpose, #Eligibility | migrated | |
| #Eligibility gate (eligible / not eligible / mixed) | refine-prd#Eligibility | migrated | |
| #Quality dimensions | refine-prd#Procedure 3 | migrated | |
| #Typical anti-patterns | refine-prd#Procedure 5 | migrated | |
| #PID/PRD-specific checks | refine-prd#Procedure 4 | migrated | Dependency-specific PRD checks merged into step 3. |
| #Discovery heuristics | `core/document-model.md#Context discovery heuristics` | referenced-core | Spanish content hints dropped; legacy hints kept in core. |
| #Routing outcomes when not eligible | refine-prd#Eligibility | migrated | Mapped to v4 loops (`W6->W5`, new PRD via `W1`, `W7`). |
| #Memory protocol | `core/operational-artifacts.md`, `core/invariants.md` | referenced-core | |

### internal-skills/analizar-ui-ux/SKILL.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Objective | skills/review-ui-ux/SKILL.md#Purpose | migrated | |
| #Modes (4, default diagnose) | review-ui-ux#Modes and where they run | migrated | Mapped to W2 / W4 / W6 (PID: UI/UX review is a skill, not a workflow). |
| #Non-negotiable: no code; roster A3+A7, A4 on escalation | review-ui-ux#Purpose, #Guardrails | migrated | |
| #Non-negotiable: activate for any visible change; UX not n/a | `core/invariants.md#Visual slice`; review-ui-ux#Guardrails | merged | |
| #Non-negotiable: ui-review-pack path | review-ui-ux#Procedure 10 | migrated | |
| #Non-negotiable: ui_brief fields; symptom/cause/change/confidence; rubric items | skills/review-ui-ux/references/ui-review-playbook.md; review-ui-ux#Procedure 3-5 | migrated | Single canonical list kept in the playbook (`ARCH-003`). |
| #Non-negotiable: missing evidence handling + override content | review-ui-ux#Guardrails | migrated | |
| #Non-negotiable: Frontend advisory; TL blocking; disagreement escalation | review-ui-ux#Guardrails; playbook#Governance | migrated | |
| #Non-negotiable: post-review is not E2E authorization; residual manual checks | review-ui-ux#Procedure 9, #Guardrails; `core/invariants.md` | merged | |
| #Non-negotiable: language | — | removed | Covered by stakeholder-facing language rule of A1; review artifacts are internal. |
| #Workflow 1-10 | review-ui-ux#Procedure 1-10 | migrated | Questions escalate to A1. |
| #Output format | review-ui-ux#Outputs | migrated | |
| agents/openai.yaml | Codex adapter | other-story | |

### internal-skills/analizar-ui-ux/references/ui-review-playbook.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Activation rules | skills/review-ui-ux/references/ui-review-playbook.md#Activation rules | migrated | |
| #Inputs | playbook#Inputs | migrated | Change Contract replaced by `W8` change brief. |
| #Visual evidence policy | playbook#Visual evidence policy | migrated | |
| #Required ui_brief | playbook#Required `ui_brief` | migrated | |
| #Issue classification | playbook#Issue classification | migrated | |
| #Heuristic review rubric | playbook#Heuristic review rubric | migrated | |
| #Solution policy | playbook#Solution policy | migrated | |
| #Validation mode policy | playbook#Validation mode policy | migrated | Stakeholder asked through A1. |
| #Review verdicts | playbook#Review verdicts | migrated | Values unchanged. |
| #Routing policy | playbook#Routing policy | migrated | Targets mapped to v4 workflows/skills; Change Contract draft removed. |
| #Governance | playbook#Governance | migrated | Role names mapped to A3/A7/A4. |

### internal-skills/implementar-prd/SKILL.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Objective (`full` READY PRD / `lite` Change Contract) | decompose-stories#Inputs; implement-story#Purpose | migrated / removed | `lite` path removed; `W8` change brief is the small-change input. |
| #Canonical implementation protocol (critical analysis, contradictions, questions, no assumptions, traceability) | decompose-stories#Procedure 3-4 | migrated | |
| #Canonical implementation protocol (propose PRD text changes first) | decompose-stories#Procedure 3 | migrated | As rejection to W2 with feedback. |
| #Non-negotiable: artifact validity `full` (READY) | decompose-stories#Procedure 2 | migrated | |
| #Non-negotiable: artifact validity `lite` (Change Contract fields, triad, user_approval) | — | removed | `DD-004`. |
| #Non-negotiable: closed build-vs-buy block fields before implementation | evaluate-dependency#Outputs; implement-story#Preconditions; `core/invariants.md#Dependencies` | merged | |
| #Non-negotiable: visual slice prerequisites before coding | decompose-stories#Inputs; implement-story#Preconditions | merged | |
| #Non-negotiable: explicit execution roster (A4 owner, A5/A7, A6 downstream) | decompose-stories#Procedure 5 (`owner_role`) | migrated | |
| #Non-negotiable: awareness of full plan; task boundaries; no later-task work; parking lot; stop and request replan; post-task reconciliation | implement-story#Procedure 2-5, 9 | migrated | Task = story. |
| #Non-negotiable: planner mode before any analysis/code | decompose-stories#Procedure 1; implement-story#Procedure 1 | migrated | Mapped to `plan` mode (`core/modes.md`). |
| #Non-negotiable: global planner mandatory | decompose-stories#Purpose | migrated | Global plan = W4 execution plan. |
| #Non-negotiable: local planner mandatory for parallel/handoff or `R >= 5` | decompose-stories#Procedure 7; implement-story#Procedure 1 | migrated | `R` part removed; mandatory for parallel or handed-off stories, optional otherwise. |
| #Non-negotiable: `planner_transport` + fallback reason | decompose-stories#Procedure 1 | migrated | Native planning vs text fallback; reason recorded. |
| #Non-negotiable: coherence PID <-> spec <-> behavior | decompose-stories#Procedure 3; `core/document-model.md` | referenced-core | |
| #Non-negotiable: dependency coherence rules | evaluate-dependency#Procedure | migrated | |
| #Non-negotiable: handoff-context temp files and purge | decompose-stories#Replan and coordination; `core/operational-artifacts.md` | merged | |
| #Non-negotiable: explicit confirmation before coding unless pre-authorized | `core/invariants.md#Implementation confirmation`; decompose-stories#Procedure 10; implement-story#Preconditions | referenced-core | Go-ahead collected by A1 (`FR-030`). |
| #Non-negotiable: decision-supersedes | `core/invariants.md#Decisions`; implement-story#Guardrails | referenced-core | |
| #Non-negotiable: never use one PRD to modify another | `core/document-model.md#PID update policy` | referenced-core | |
| #Non-negotiable: language | — | removed | Code/runtime artifacts follow project conventions; stakeholder language handled by A1. |
| #Anti-loop safeguards | `core/limits.md` | referenced-core | Escalation chain per `core/limits.md#Escalation`. |
| #Execution workflow 0 (planner first) | decompose-stories#Procedure 1; implement-story#Procedure 1 | migrated | |
| #Execution workflow 1 (identify flow) | — | removed | No flow selection in v4. |
| #Execution workflow 2 (requirement map) | decompose-stories#Procedure 4 | migrated | |
| #Execution workflow 3 (dependency validation before plan) | evaluate-dependency; decompose-stories#Inputs | merged | |
| #Execution workflow 4-6 (checks, questions, PRD update, confirm scope) | decompose-stories#Procedure 3 | migrated | |
| #Execution workflow 7 (file-level task mapping, order) | decompose-stories#Procedure 5-6 (`boundaries`, plan) | migrated | |
| #Execution workflow 8-11 (boundary restatement, confirmation, current task only, reconciliation) | implement-story#Preconditions, #Procedure 2-9 | migrated | |
| #Execution workflow 12 (shared foundation -> replan) | implement-story#Procedure 5; decompose-stories#Replan and coordination | merged | |
| #Execution workflow 13 (`READY -> QA`) | decompose-stories#Replan and coordination; `core/document-model.md#PRD transitions` | merged | Only after A8 approvals (`FR-015`); implementer never sets states. |
| #Execution workflow 14 (pending PID sync items) | implement-story#Outputs (PID-impacting notes) | migrated | |
| #Execution workflow 15 (`lite` only) | — | removed | `DD-004`. |
| #Execution workflow 16 (visual post-implementation review before QA) | implement-story#Procedure 10; review-ui-ux (post-review in W6) | merged | v4 runs the post-review in `W6`. |
| #Execution workflow 17 (E2E opt-in) | `core/invariants.md#Automated browser/E2E validation`; validate-technical#Procedure 1 | referenced-core | |
| #Execution workflow 18 (memory) | implement-story#Guardrails | referenced-core | |
| #Output format (traceability, tasks, dependencies, risks, planner, boundaries, deferred, reconciliation) | decompose-stories#Outputs; implement-story#Outputs | merged | |
| #Output format (visual review status) | review-ui-ux#Outputs; implement-story#Procedure 10 | merged | |
| #Output format (QA fields) | implement-story#Outputs; validate-technical#Outputs | merged | |
| #Output format (dependency assessment) | evaluate-dependency#Outputs | migrated | `build_vs_buy_decision` -> `decision` in `dependency_evaluation` block. |
| #Output format (per-task status schema) | implement-story#Outputs | migrated | |
| #Output format (compatibility/transition assessment) | implement-story#Outputs | migrated | |
| #Output format (`full` state result / `lite` traceability) | decompose-stories#Outputs / — | migrated / removed | `lite` part removed. |
| QA parts (QA/fix routing via this module) | validate-technical; implement-story#Procedure 11-12 | merged | |

### references/policies/delivery-governance.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Readiness Committee | skills/vote-readiness/SKILL.md; `core/limits.md#Escalation` | merged | Iterations 1-2 return feedback to W2 (v4) instead of asking the stakeholder directly. |
| #Planner (global mandatory) | decompose-stories#Purpose, #Procedure 1 | migrated | |
| #Planner (local mandatory for parallel/handoff or `R >= 5`; optional when `R <= 4` and no parallelism) | decompose-stories#Procedure 7; implement-story#Procedure 1 | migrated | `R` removed: mandatory when parallel or handed off; optional otherwise. |
| #Planner (transport + fallback reason) | decompose-stories#Procedure 1 | migrated | |
| #Implementation Handoff (confirmation unless pre-authorized) | `core/invariants.md#Implementation confirmation` | referenced-core | |
| #Implementation Handoff (planner mode before routing to implementation) | decompose-stories#Procedure 1; implement-story#Procedure 1 | migrated | |
| #Implementation Handoff (report `READY -> QA` or non-transition reason) | decompose-stories#Replan and coordination | migrated | |
| #Implementation Handoff (`lite` structural trigger -> `full`) | — | removed | `DD-004`. |
| #QA/Fix (classify in/out of scope; new scope -> new PRD; preserve intent; compatibility analysis; respect QA strategy/no E2E) | skills/validate-technical/SKILL.md#Procedure; implement-story#Procedure 12 | merged | |
| #Closure (verification + user decision; no close with deviations/new scope; PID sync before closure; DONE consistent with evidence) | skills/document-change/SKILL.md#close-prd | migrated | Stakeholder acceptance collected by A1 in W7. |
| #Anti-Loop Limits | `core/limits.md` | referenced-core | |
| #Anti-Loop Limits (decision-supersedes) | `core/invariants.md#Decisions` | referenced-core | |

### references/policies/runtime-gates.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Interactive Mode | `core/invariants.md#Runtime mode` | referenced-core | |
| #Anti-Hallucination | `core/invariants.md#Anti-hallucination` | referenced-core | |
| #Visual Slice | `core/invariants.md#Visual slice`; skills/review-ui-ux | referenced-core | Change Contract reference removed. |
| #Automated Browser/E2E Validation | `core/invariants.md#Automated browser/E2E validation`; validate-technical#Procedure 1 | referenced-core | |
| #Dependency / Build-Vs-Buy Gate | skills/evaluate-dependency/SKILL.md | migrated | Renamed; scoped to third-party code dependencies (`FR-012`); skip with justification for differentiating capabilities (PID). |

### references/policies/operational-artifacts.md
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #Storage | `core/operational-artifacts.md#Storage` | referenced-core | `change-contracts/` and metrics CSV removed. |
| #Temporary Context | `core/operational-artifacts.md#Temporary context`; vote-readiness#Procedure 8; decompose-stories | referenced-core | |
| #Required Temporary Context Metadata | `core/operational-artifacts.md#Temporary context` | referenced-core | |
| #Telemetry (`token_meter.py` record/summary/finalize) | skills/record-telemetry/SKILL.md | removed | Replaced by agent-appended events + `tools/telemetry.py` (`PRD-product-coach-v4-observability-01`). |
| #Telemetry (local + global summary rows before DONE; `~/.codex` fallback) | skills/record-telemetry#When writing is blocked | removed | Codex path removed; v4 check is "no pending_events left" (`FR-040`). |
| (observability PRD) token source rules | skills/record-telemetry#Token usage | migrated | Native vs estimated vs unavailable; never `0` as placeholder. |
| #Cleanup | `core/operational-artifacts.md#Cleanup`; document-change#Guardrails | referenced-core | Telemetry never purged. |

### references/agent-catalog.yaml (overlays used by skills)
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| #overlays.proposer_engineer (focus, must_check, must_not_do, outputs) | skills/evaluate-dependency#Participants | migrated | `build_vs_buy_input` -> `dependency_evaluation_input`. Overlay definition itself: `agents/overlays.md` (other-story). |
| #overlays.qa_security | skills/evaluate-dependency#Participants | migrated | |
| #overlays.committee_member | skills/vote-readiness#Procedure, #Guardrails | migrated | |

### Other v3 files (not migrated by S2)
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| SKILL.md (root) | thin entrypoint + `agents/product-coach.md` + `core/invariants.md` | other-story | Only consulted for consistency. |
| references/orchestration-playbook.md | `workflows/*` + `agents/product-coach.md` | other-story | #Handoff Contract QA-field pass-through reflected in implement-story#Outputs. |
| references/policies/flow-selection.md | — | removed | Not used by any skill. |

### Rules that could not be placed
- None. Two v3 rules were intentionally dropped as superseded by the PID: the readiness requirement for a closed dependency block (moved to `W4`), and the `A6` PID quality-baseline role (A6 narrowed to technical validation).

## S3 — Agents


- PRD: `PRD-product-coach-v4-architecture-split-01` (story S3), roster content per `PRD-product-coach-v4-agent-roster-01`.
- Scope: `references/agent-catalog.yaml`, `references/agent-catalog.md`, `references/agent-orchestration-model.md`, `references/orchestration-playbook.md`, root `SKILL.md`.
- Abbreviations: `PC` = `agents/product-coach.md`, `OV` = `agents/overlays.md`. Other agent files by slug.
- Actions: `migrated` (moved, possibly re-scoped per PID), `merged` (combined with other content into one v4 section), `referenced-core` (rule lives in `core/*`; agent files reference it), `deferred-workflows` (owned by `workflows/*`, another story), `removed` (v4 removes it).

### references/agent-catalog.yaml

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| agent-catalog.yaml#metadata (id, version, owner, last_updated, purpose) | OV#Roster registry rules > Source of truth; agent frontmatter `migrated_from` | merged | Catalog-level metadata replaced by per-file frontmatter + generated `agents/INDEX.md`. |
| agent-catalog.yaml#metadata.source_of_truth | OV#Roster registry rules > Source of truth | migrated | Agent files are the only editable source. |
| agent-catalog.yaml#metadata.current_mode (static_registry) | PC#Actor resolution > Static registry; OV#Source of truth | migrated | "static registry; no dynamic matching". |
| agent-catalog.yaml#selection_model.current_iteration.mode/description | PC#Actor resolution > Static registry | migrated | |
| agent-catalog.yaml#selection_model.current_iteration.selection_basis | PC#Actor resolution > Static registry | migrated | `phase`/`route_matrix` -> workflow step + roster rules in `agents/` and `workflows/`; TL partitioning kept. |
| agent-catalog.yaml#selection_model.forbidden_in_current_iteration | PC#Actor resolution > Static registry | migrated | |
| agent-catalog.yaml#selection_model.deferred_to_future_iteration | PC#Actor resolution > Static registry | migrated | Also PID scope exclusion. |
| agent-catalog.yaml#catalog_rules.precedence | OV#Source of truth; `core/principles.md#precedence` | merged | Catalog-vs-narrative precedence no longer needed (single source per agent file); global precedence in core. |
| agent-catalog.yaml#catalog_rules.extension_policy.prefer_overlay_over_new_canonical_actor | OV#Extension policy | migrated | |
| agent-catalog.yaml#catalog_rules.extension_policy.add_new_canonical_actor_only_when | OV#Extension policy | migrated | Plus "only through a dedicated PRD" (ROS-009). |
| agent-catalog.yaml#catalog_rules.extension_policy.add_new_overlay_when | OV#Extension policy | migrated | |
| agent-catalog.yaml#catalog_rules.extension_policy.required_fields_for_new_entry | OV#Extension policy | migrated | Canonical agent fields now = `core/schemas/agent.v1.yaml`; overlay fields unchanged. |
| agent-catalog.yaml#catalog_rules.maintenance_rules | OV#Modifying the roster; OV#Extension policy | migrated | |
| agent-catalog.yaml#canonical_actors.A1 (slug, display_name, summary, mission) | PC frontmatter + #Mission | migrated | Re-scoped per PID: single stakeholder interlocutor, hands `stakeholder_brief` to A2. |
| agent-catalog.yaml#canonical_actors.A1.primary_focus | PC frontmatter `primary_focus` | migrated | `user_facing_synthesis` -> `stakeholder_facing_synthesis`; added `stakeholder_interaction`, `input_fidelity`. |
| agent-catalog.yaml#canonical_actors.A1.decision_rights | PC#Decision rights | migrated | `flow_selection` removed (PID "Removed from v3"); `phase_routing` -> `workflow_routing`; added W8 proposal, W7 classification, attribution reclassification. |
| agent-catalog.yaml#canonical_actors.A1.must_check / must_not_do | PC#Must check / #Must not do | migrated | Added brief completeness, handoff validity, model setup; no raw prompt downstream; no PID/PRD writing. |
| agent-catalog.yaml#canonical_actors.A1.expected_outputs | PC#Outputs | migrated | `request_brief` -> `stakeholder_brief`; `spawn_plan` -> `agent_roster` (+ spawn fields); `handoff_pack` -> `handoff`; added `change_brief`, `stakeholder_decision`, `dissent_summary`. |
| agent-catalog.yaml#canonical_actors.A1.default_escalation_target/multiplicity/typical_phases/allowed_overlays | PC frontmatter `escalation_target`, `multiplicity`, `workflows`, `allowed_overlays` | migrated | `user` -> `stakeholder`; phases -> W1..W8 (orchestrator). |
| agent-catalog.yaml#canonical_actors.A2 (all fields) | `agents/product-owner.md` frontmatter + body | migrated | Slug `po` -> `product-owner`; consumes only `stakeholder_brief`; gains PID/PRD content ownership, functional validation (W6/W8.3), W7 PID sync, W8.5 documentation. |
| agent-catalog.yaml#canonical_actors.A3 (all fields) | `agents/ux.md` frontmatter + body | migrated | Unchanged role; hands UX sections to A2 (Q-ROS-001). |
| agent-catalog.yaml#canonical_actors.A4 (all fields) | `agents/tech-lead.md` frontmatter + body | migrated | Gains architecture, standards, dependency evaluation, stories, plan, W8 eligibility. |
| agent-catalog.yaml#canonical_actors.A4.decision_rights.code_review_gate | `agents/code-reviewer.md#Decision rights` | migrated | Moved to A8 (DD-005); A4 explicitly has no code-review right. |
| agent-catalog.yaml#canonical_actors.A4.decision_rights.global_planner_ownership | `agents/tech-lead.md#Decision rights` (story decomposition, execution plan) | migrated | |
| agent-catalog.yaml#canonical_actors.A4.expected_outputs.task_graph_plan | `agents/tech-lead.md#Outputs` (execution plan / task graph) | migrated | |
| agent-catalog.yaml#canonical_actors.A5 (all fields) | `agents/software-engineer.md` frontmatter + body | migrated | Slug `swe` -> `software-engineer`; works from stories; `invade_other_slices` -> stories. |
| agent-catalog.yaml#canonical_actors.A6 (all fields) | `agents/qa-engineer.md` frontmatter + body | migrated | Slug `qa` -> `qa-engineer`; display name translated to English; scope narrowed to technical validation. |
| agent-catalog.yaml#canonical_actors.A6.decision_rights.closure_block / qa_to_ready_or_done_recommendation | `agents/qa-engineer.md#Decision rights` (technical validation verdict / block to W5) | merged | Closure decision is now W7 stakeholder acceptance; DONE recommendation is the validation report to W7. |
| agent-catalog.yaml#canonical_actors.A6.expected_outputs.quality_baseline_plan / closure_recommendation | `agents/qa-engineer.md#Outputs` (technical validation report) | removed | v4 A6 has no PID:READY baseline step (not in PID/PRD02 roster); closure recommendation folded into the validation report. |
| agent-catalog.yaml#canonical_actors.A6.typical_phases | `agents/qa-engineer.md` frontmatter `workflows` [W4, W6, W8] | migrated | `pid_ready` dropped with the baseline plan. |
| agent-catalog.yaml#canonical_actors.A7 (all fields) | `agents/frontend-engineer.md` frontmatter + body | migrated | Slug `frontend` -> `frontend-engineer`; joins UI/UX reviews with implementation-fit lens. |
| agent-catalog.yaml#overlays.proposer_engineer | OV#proposer_engineer | migrated | `build_vs_buy_tradeoff` -> `dependency_evaluation_tradeoff`; `build_vs_buy_input` -> `dependency_evaluation_input`; adds skill `evaluate-dependency`. |
| agent-catalog.yaml#overlays.qa_security | OV#qa_security | migrated | Adds skill `evaluate-dependency`. |
| agent-catalog.yaml#overlays.committee_member | OV#committee_member | migrated | Adds skill `vote-readiness`. |

### references/agent-catalog.md

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| agent-catalog.md#Purpose | OV#Roster registry rules | merged | |
| agent-catalog.md#Canonical source | OV#Source of truth | migrated | Drift rules removed: one editable source (agent files); collaboration semantics in PC + `workflows/*`. |
| agent-catalog.md#Current scope boundary | PC#Actor resolution > Static registry | migrated | |
| agent-catalog.md#What the catalog contains | OV (overlays) + agent files A1..A8 + OV#Extension policy | merged | Roster is now A1..A8. |
| agent-catalog.md#How to consult it | OV#Consulting the roster | migrated | `typical_phases` -> `workflows`. |
| agent-catalog.md#How to modify it | OV#Modifying the roster | migrated | |
| agent-catalog.md#How to extend it | OV#Extension policy | migrated | Update list -> agent.v1 schema, PC, workflows, skills (prompt presets no longer exist). |
| agent-catalog.md#Practical rule | OV#Extension policy (first bullet) | migrated | |

### references/agent-orchestration-model.md

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| agent-orchestration-model.md#Purpose | PC#Actor resolution; PC#Parallelism and fallback policy | merged | |
| agent-orchestration-model.md#Canonical source of truth | OV#Source of truth; PC#Actor resolution > Static registry | merged | |
| agent-orchestration-model.md#Canonical actors | agent files A1..A8 (frontmatter `id`, `slug`, `display_name`) | migrated | A8 added (DD-005). |
| agent-orchestration-model.md#Derived execution modes | OV#Overlay rules + each overlay section | migrated | `base_actor_id` rule kept; "build-vs-buy" wording -> dependency evaluation. |
| agent-orchestration-model.md#Agent context pack contract | PC#Agent context pack contract | migrated | Added `required_mode`/`write_scope` (FR-036) and the stakeholder_brief-only rule (ROS-004). |
| agent-orchestration-model.md#Canonical profiles > A1 Product Coach | PC#Mission..#Escalation | migrated | `flow selection` removed. |
| agent-orchestration-model.md#Canonical profiles > A2 Product Owner | `agents/product-owner.md` | migrated | |
| agent-orchestration-model.md#Canonical profiles > A3 UX | `agents/ux.md` | migrated | |
| agent-orchestration-model.md#Canonical profiles > A4 Tech Lead | `agents/tech-lead.md` | migrated | code-review gate -> A8. |
| agent-orchestration-model.md#Canonical profiles > A5 SWE | `agents/software-engineer.md` | migrated | |
| agent-orchestration-model.md#Canonical profiles > A6 QA | `agents/qa-engineer.md` | migrated | |
| agent-orchestration-model.md#Canonical profiles > A7 Frontend | `agents/frontend-engineer.md` | migrated | |
| agent-orchestration-model.md#Spawn policy by phase | `workflows/README.md`, `workflows/*` (referenced from PC#Actor resolution) | deferred-workflows | Per-phase roster/spawn policy owned by the workflows story. |
| agent-orchestration-model.md#Spawn policy > Intake / request hardening | `workflows/` (W1); raw-prompt rule also in `core/invariants.md` and PC#Agent context pack contract | deferred-workflows | v4: A1 alone with stakeholder; no A2/A3/A4 lenses on raw input. |
| agent-orchestration-model.md#Spawn policy > PID definition and refinement | `workflows/` (W2) | deferred-workflows | Owner becomes A2; optional A6 baseline removed (see A6 row). |
| agent-orchestration-model.md#Spawn policy > UI/UX review | `workflows/` (W2/W4/W6); A3/A7 participation in `agents/ux.md`, `agents/frontend-engineer.md` | deferred-workflows | A4 escalation on A3/A7 disagreement kept in both agent Escalation sections. |
| agent-orchestration-model.md#Spawn policy > PRD drafting and refinement | `workflows/` (W2) | deferred-workflows | Single PRD writer = A2. |
| agent-orchestration-model.md#Spawn policy > PRD readiness gate | `workflows/` (W3) | deferred-workflows | |
| agent-orchestration-model.md#Spawn policy > Implementation | `workflows/` (W4/W5); A4 coordination in `agents/tech-lead.md`; review gate in `agents/code-reviewer.md` | deferred-workflows | code-review-gate moved to A8. |
| agent-orchestration-model.md#Spawn policy > QA and closure | `workflows/` (W6/W7) | deferred-workflows | Validation = A6 technical + A2 functional. |
| agent-orchestration-model.md#Spawn policy > Dependency / build-vs-buy evaluation | `workflows/` (W4); OV#proposer_engineer, OV#qa_security; `agents/tech-lead.md` | deferred-workflows | Owner becomes A4; renamed dependency evaluation. |
| agent-orchestration-model.md#Parallelism and fallback policy | PC#Parallelism and fallback policy | migrated | Multiplicity also expected for A8 (Q-ROS-002); session-model fallback added (core/models.md). |
| agent-orchestration-model.md#Consolidation rules | PC#Consolidation rules; `core/invariants.md#decisions` | merged | Single-artifact consolidation, attributable votes, and missing-actor rule referenced to core; delegation now to A4 (W4/W5) and A6+A2 (W6). |
| agent-orchestration-model.md#Temporary context persistence | `core/operational-artifacts.md#temporary-context` (referenced from PC#Consolidation rules and #Interim handoff checklist) | referenced-core | |

### references/orchestration-playbook.md

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| orchestration-playbook.md#(intro: owns bootstrap, routing, handoff shape) | PC#Knowledge map | merged | |
| orchestration-playbook.md#Bootstrap Sequence | PC#Bootstrap sequence; `core/invariants.md#input-normalization` | merged | Settings/defaults referenced to core. |
| orchestration-playbook.md#Policy Lookup | PC#Knowledge map | migrated | Each policy topic mapped to its v4 core/skill/workflow file; the flow-mode policy entry removed. |
| orchestration-playbook.md#Policy Lookup (conflict rule) | `core/principles.md#precedence` | referenced-core | |
| orchestration-playbook.md#Single Entrypoint | PC#Single entry policy | migrated | Internal modules -> local `skills/`, `agents/`, `workflows/` files. |
| orchestration-playbook.md#Classification Inputs | PC#Classification > Classification inputs | migrated | |
| orchestration-playbook.md#Routing Assessment | PC#Routing assessment | migrated | `flow_decision`, `prompt_preset` removed; `target_workflow` added. |
| orchestration-playbook.md#Actor Resolution | PC#Actor resolution | migrated | Registry sources -> agent files + workflows. |
| orchestration-playbook.md#Route Matrix | `workflows/README.md` | deferred-workflows | Not migrated here; rows tied to flow modes / pre-delivery contracts are removed by the workflows story. Classification values and targets are defined once in README#routing-table. |
| orchestration-playbook.md#Classification Output Contract | PC#Classification output contract | migrated | `flow_decision` removed; `library_evaluation_gate`/`build_vs_buy_decision` -> `dependency_evaluation_gate`/`dependency_evaluation_decision`; `classification`, `target_workflow` added. |
| orchestration-playbook.md#Handoff Contract | PC#Interim handoff checklist | migrated | Interim until `core/schemas/handoff.v1.yaml` (PRD workflows-handoffs-01). Flow-mode item removed; preset -> target workflow/step; planner -> story boundaries; build-vs-buy block -> dependency evaluation block; added accept/reject + rejection_feedback, attempt, change_rationale, pending_events. |
| orchestration-playbook.md#Handoff Contract > Rules | PC#Interim handoff checklist > Rules | migrated | E2E rule references `core/invariants.md`; temporary-context rule references core. |

### SKILL.md (root)

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| SKILL.md#frontmatter (name, description) | PC#Mission; PC#Single entry policy | migrated | Public entrypoint frontmatter belongs to the thin root `SKILL.md` (outside S3). |
| SKILL.md#Product Coach (title) | PC title | migrated | |
| SKILL.md#Load Order | PC frontmatter `loads`; PC#Knowledge map | migrated | v4 load contract: `loads` + current workflow step. |
| SKILL.md#Normative Precedence | `core/principles.md#precedence` | referenced-core | Referenced from PC#Knowledge map. |
| SKILL.md#Objective | PC#Mission | migrated | "select prompt preset/module" replaced by workflow routing. |
| SKILL.md#Single Entry Policy | PC#Single entry policy | migrated | Includes the missing/corrupt file stop rule. |
| SKILL.md#Mandatory Input Normalization | `core/invariants.md#input-normalization`; PC#Bootstrap sequence | referenced-core | `field_inventory` category semantics live in `skills/normalize-input` and `core/schemas/intake_packet.v1.yaml`. |
| SKILL.md#Normalization Settings Override Contract | `core/invariants.md#input-normalization` | referenced-core | |
| SKILL.md#Internal Modules Orchestrated By Product Coach | PC frontmatter `skills`; PC#Knowledge map; `workflows/*` | removed | v3 module list replaced by v4 skill slugs (architecture PRD skill catalog). |
| SKILL.md#Policy Loading Map | PC#Knowledge map | migrated | Flow-mode policy entry removed. |
| SKILL.md#Kernel Responsibilities | PC#Responsibilities | migrated | Flow-mode selection and preset/module selection removed; adds W7/W8/go-ahead/model warning duties. |
| SKILL.md#Kernel Responsibilities (no deep specialist execution) | PC#Responsibilities (closing paragraph) | migrated | |
| SKILL.md#Non-Negotiable Runtime Rules (interactive only, normalization, raw prompt, coherence, stop-and-ask, terse ask, visual slice, UX not n/a, confirmation before implementation, E2E opt-in, dependency gate, decision-supersedes, memory promotion) | `core/invariants.md` | referenced-core | Referenced from PC#Knowledge map and agent Must-not-do sections. |
| SKILL.md#Non-Negotiable Runtime Rules (no IN_PROGRESS, READY -> QA on completion, READY idle, DONE immutable, PID current truth) | `core/document-model.md`, `core/principles.md` (P-04), `core/invariants.md#implementation-confirmation` | referenced-core | READY -> QA now requires A8 approvals (`agents/code-reviewer.md`). |
| SKILL.md#Non-Negotiable Runtime Rules (planner mode before implementation handoff) | `workflows/` (W4 before W5); `agents/tech-lead.md#Responsibilities` | deferred-workflows | |
| SKILL.md#Non-Negotiable Runtime Rules (visual slice before pre-delivery contract) | — | removed | Pre-delivery contract removed in v4; visual-slice rule kept in core. |
| SKILL.md#Orchestration Workflow | PC#Orchestration workflow | migrated | Flow-mode step removed; preset/module selection -> target workflow; dependency evaluation flagged by A1, run by A4; approval step narrowed to the go-ahead before W5/W8.2 (PID). |
| SKILL.md#Orchestration Workflow (step 12 classification values) | README#routing-table (referenced from PC#Classification > Classification values) | migrated | Added `small-change-candidate`; single source after review fix. |
| SKILL.md#Execution Mode | PC#Orchestration workflow (step 13); `workflows/README.md` | deferred-workflows | Ordered module list replaced by workflow sequence; traceability paragraph migrated to PC#Orchestration workflow. |
| SKILL.md#Output Format | PC#Output format | migrated | Preset -> target workflow; per-task -> per-story status; dependency fields renamed. |

## S4 — Workflows


- PRD: `PRD-product-coach-v4-architecture-split-01`, story S4 (workflow skeletons `W1..W8`).
- Scope: route matrix, classification labels, prompt preset ids (mapping only), spawn policy by phase, sequencing rules from delivery governance, bootstrap sequence, kernel orchestration/execution order.
- Canonical precedence: `docs/product/v4/PID.md` > `PRD-product-coach-v4-workflows-handoffs-01` > v3 sources.
- Out of S4 scope (owned by other stories): preset instruction bodies and output fields (skills), actor profiles and consolidation narration (agents), limit values (`core/limits.md`), document states (`core/document-model.md`).

### Route matrix (`references/orchestration-playbook.md#route-matrix`)

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| orchestration-playbook.md#route-matrix "incomplete/terse request + missing core fields -> request-hardening -> stay in question loop -> A1 + lenses A2/A3/A4" | workflows/W1-intake-discovery.md#steps (`W1.2`); workflows/README.md#routing-table (`blocked-needs-clarification`) | migrated | Lenses kept in W1 roster |
| orchestration-playbook.md#route-matrix "visible ui or interaction issue + any state -> ui-ux-review -> A3+A7 (A4 escalation)" | workflows/W2-definition-refinement.md#steps (`W2.1`); README#ui-ux-review | migrated | UI/UX review is a skill invoked in W2/W4/W6 (+W8.1/W8.3), not a route |
| orchestration-playbook.md#route-matrix "ui-problem-framed + PID missing/exists -> pid-maintain -> A2+A3" | W2-definition-refinement.md#steps (`W2.2`); README#routing-table (`needs-pid`) | migrated | |
| orchestration-playbook.md#route-matrix "ui-ready-for-solutioning + no PRD yet -> prd-create-draft -> A2+A3+A4" | W2-definition-refinement.md#steps (`W2.3`); README#routing-table (`needs-prd`) | migrated | |
| orchestration-playbook.md#route-matrix "ui-ready-for-solutioning + DRAFT/TO REFINE/READY -> prd-refine -> A2+A3+A4" | W2-definition-refinement.md#steps (`W2.4`, `W2.5`); README#routing-table (`needs-refinement`) | migrated | |
| orchestration-playbook.md#route-matrix "ui-ready-for-visual-implementation + implementation requested -> prd-implement-ready-standard or change-contract-implement-lite -> A4 then A5/A7" | W4-technical-design-planning.md#steps (`W4.3`, then `W4.4`); W5-implementation.md#steps (`W5.1` with A7) | merged | Change-contract alternative removed (W8 replaces it) |
| orchestration-playbook.md#route-matrix "implemented visual slice pending QA -> ui-ux-review post-implementation-review -> A3+A7" | W6-validation.md#steps (`W6.2`) | migrated | |
| orchestration-playbook.md#route-matrix "create/update canonical requirements + PID missing/exists -> pid-maintain -> A2+A3" | W2-definition-refinement.md#steps (`W2.2`); README#routing-table (`needs-pid`) | migrated | |
| orchestration-playbook.md#route-matrix "create change doc + no PRD yet -> prd-create-draft -> A2+A3+A4" | W2-definition-refinement.md#steps (`W2.3`); README#routing-table (`needs-prd`) | migrated | |
| orchestration-playbook.md#route-matrix "improve PRD quality + DRAFT/TO REFINE/READY -> prd-refine (or definir-prd if scope changes) -> A2+A3+A4" | W2-definition-refinement.md#steps (`W2.4`, `W2.5`; scope change re-enters `W2.2`/`W2.3`) | migrated | |
| orchestration-playbook.md#route-matrix "prepare PRD readiness + DRAFT/TO REFINE -> prd-ready-gate -> A2+A3+A4 committee_member" | W3-readiness.md#steps (`W3.1`..`W3.3`) | migrated | Entered through the W2 -> W3 handoff |
| orchestration-playbook.md#route-matrix "implement PRD + READY + flow=full -> prd-implement-ready-standard -> A4 + A5/A7" | W4-technical-design-planning.md#steps (`W4.1`..`W4.6`); W5-implementation.md#steps; README#routing-table (`ready-for-implementation`) | migrated | `flow=full` condition dropped |
| orchestration-playbook.md#route-matrix "implement change + flow=lite + approved Change Contract -> change-contract-implement-lite -> A4 + A5/A7" | W8-small-change.md (frontmatter `migrated_from`); README#routing-table (`small-change-candidate`) | removed | Replaced by W8 (documentation after delivery) |
| orchestration-playbook.md#route-matrix "QA/fix + QA + in-scope -> prd-qa-fix -> A6 (+A4/A5/A7)" | W6-validation.md#steps (`W6.1`, `W6.4`), fixes in W5-implementation.md#steps (`W5.1`); README#routing-table (`in-qa-fix`) | migrated | |
| orchestration-playbook.md#route-matrix "close + QA + validated -> prd-close-done -> A1+A6, optional sync A2+A3" | W7-review-acceptance.md#steps (`W7.1`..`W7.4`); README#routing-table (`ready-to-close`) | migrated | Documentary sync owned by A2 (PID) |
| orchestration-playbook.md#route-matrix (precondition: use only after intake_packet exists) | workflows/README.md#bootstrap-sequence (step 7-8) | migrated | |

### Classification labels (`SKILL.md#orchestration-workflow` step 12)

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| SKILL.md#orchestration-workflow `needs-pid` | README#routing-table -> `W2.2` | migrated | |
| SKILL.md#orchestration-workflow `needs-prd` | README#routing-table -> `W2.3` | migrated | |
| SKILL.md#orchestration-workflow `needs-refinement` | README#routing-table -> `W2.4` | migrated | |
| SKILL.md#orchestration-workflow `ready-for-implementation` | README#routing-table -> `W4.1` | migrated | W5 only after go-ahead in `W4.6` |
| SKILL.md#orchestration-workflow `in-qa-fix` | README#routing-table -> `W6.1` | migrated | |
| SKILL.md#orchestration-workflow `ready-to-close` | README#routing-table -> `W7.1` | migrated | |
| SKILL.md#orchestration-workflow `blocked-needs-clarification` | README#routing-table -> `W1.2` | migrated | |
| (new, PID W8 + PRD03 Q-WF-001) | README#routing-table `small-change-candidate` -> `W8.1` | migrated | W1 detects, W8.1 decides |

### Prompt preset ids (`references/prompt-presets.md`)

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| prompt-presets.md#intake-normalization | W1-intake-discovery.md#steps (`W1.1`) | migrated | Instruction body -> skills/normalize-input (other story) |
| prompt-presets.md#request-hardening | W1-intake-discovery.md#steps (`W1.2`) | migrated | Body -> skills/clarify-and-brief |
| prompt-presets.md#ui-ux-review | W2#steps (`W2.1`), W4#steps (`W4.3`), W6#steps (`W6.2`), W8#steps (`W8.1`, `W8.3`) | migrated | Body -> skills/review-ui-ux |
| prompt-presets.md#pid-maintain | W2#steps (`W2.2`), W7#steps (`W7.2`) | migrated | Body -> skills/maintain-pid |
| prompt-presets.md#prd-create-draft | W2#steps (`W2.3`) | migrated | Body -> skills/write-prd |
| prompt-presets.md#prd-refine | W2#steps (`W2.4`, `W2.5`) | migrated | Body -> skills/refine-prd |
| prompt-presets.md#prd-ready-gate | W3#steps (`W3.1`..`W3.3`) | migrated | Body -> skills/vote-readiness |
| prompt-presets.md#prd-implement-ready-standard | W4#steps (`W4.4`, `W4.5`), W5#steps (`W5.1`, `W5.4`) | migrated | Planning -> skills/decompose-stories; execution -> skills/implement-story |
| prompt-presets.md#change-contract-implement-lite | W8-small-change.md#migrated-from-v3 (listed here only; `AC-WF-006`) | removed | Replaced by W8 |
| prompt-presets.md#prd-qa-fix | W6#steps (`W6.1`, `W6.4`), fix execution W5#steps (`W5.1`), `QA -> READY` in W6#on-reject | migrated | Body -> skills/validate-technical |
| prompt-presets.md#prd-close-done | W7#steps (`W7.1`, `W7.3`, `W7.4`) | migrated | Body -> skills/document-change |
| prompt-presets.md#shared-mandatory-block (consume official normalized input; return to bootstrap if no intake_packet) | README#bootstrap-sequence | referenced-core | Rule canonical in core/invariants.md#input-normalization |

### Spawn policy by phase (`references/agent-orchestration-model.md#spawn-policy-by-phase`)

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| agent-orchestration-model.md#spawn-policy-by-phase "Intake / request hardening" | W1-intake-discovery.md#roster-and-parallelism | migrated | |
| agent-orchestration-model.md#spawn-policy-by-phase "PID definition and refinement" | W2-definition-refinement.md#roster-and-parallelism | migrated | Consolidation A1 -> A2 (A2 owns PID content in v4); optional A6 quality_baseline_plan removed (A6 = technical validation only, as in S2/S3) |
| agent-orchestration-model.md#spawn-policy-by-phase "UI/UX review" | W2#roster-and-parallelism, W4#roster-and-parallelism, W6#roster-and-parallelism | merged | A3 owns verdict, A7 implementation-fit lens, A4 escalation |
| agent-orchestration-model.md#spawn-policy-by-phase "PRD drafting and refinement" | W2-definition-refinement.md#roster-and-parallelism | migrated | Consolidation A1 -> A2 |
| agent-orchestration-model.md#spawn-policy-by-phase "PRD readiness gate" | W3-readiness.md#roster-and-parallelism | migrated | Consolidation stays with A1 (W3.2); A2 writes the record (W3.3) |
| agent-orchestration-model.md#spawn-policy-by-phase "Implementation" | W4#roster-and-parallelism (planning), W5-implementation.md#roster-and-parallelism | migrated | Code-review gate A4 -> A8 (PID DD-005) |
| agent-orchestration-model.md#spawn-policy-by-phase "QA and closure" | W6-validation.md#roster-and-parallelism (QA), W7-review-acceptance.md#roster-and-parallelism (closure) | merged | Split per PID: W6 validation, W7 acceptance |
| agent-orchestration-model.md#spawn-policy-by-phase "Dependency / build-vs-buy evaluation" | W4-technical-design-planning.md#roster-and-parallelism (`W4.2`) | migrated | Renamed dependency evaluation; owner A4 |
| agent-orchestration-model.md#parallelism-and-fallback-policy | workflows/README.md#roster-and-parallelism-all-workflows | migrated | Sequential fallback also in PID Harness portability |

### Delivery governance sequencing (`references/policies/delivery-governance.md`)

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| delivery-governance.md#readiness-committee (committee gate PO/UX/TL for TO REFINE -> READY) | W3-readiness.md#steps, #gate | migrated | |
| delivery-governance.md#readiness-committee (weights PO=1, UX=1, TL=2; unanimity) | W3-readiness.md#gate | migrated | Weights recorded for analysis only (PRD03 Q-WF-002) |
| delivery-governance.md#readiness-committee (vote_iteration_count, MAX_VOTE_ITERATIONS) | W3-readiness.md#steps (`W3.2`), #limits | referenced-core | Values in core/limits.md |
| delivery-governance.md#readiness-committee (iterations 1-2 ask user blocking question; iteration 3 dissent summary; user-risk-override) | W3-readiness.md#on-reject -> core/limits.md#escalation | referenced-core | v4: iterations 1-2 return consolidated feedback to W2 (core/limits.md) |
| delivery-governance.md#planner (global planner by Tech Lead mandatory for every implementation) | W4-technical-design-planning.md#steps (`W4.4`), #sequencing | migrated | |
| delivery-governance.md#planner (local planner mandatory for parallel/handoff or R >= 5; optional when R <= 4 and no parallelism) | W5-implementation.md#steps (`W5.1` local plan when parallel) | merged | Risk R threshold removed (PID Removed from v3) |
| delivery-governance.md#planner (report planner transport native-planner / text-fallback) | core/modes.md (required_mode=plan); W4#sequencing (`W4.6` native plan-approval UI or explicit question) | referenced-core | Transport reporting deferred to PRD-product-coach-v4-interaction-modes-01 |
| delivery-governance.md#implementation-handoff (explicit confirmation before code unless pre-authorized) | W4-technical-design-planning.md#steps (`W4.6`); README#steps-modes-and-write-scope | migrated | Product decision collected by A1, not a permission |
| delivery-governance.md#implementation-handoff (planner mode before routing to implementation) | W4#sequencing (global plan mandatory before handoff) | migrated | |
| delivery-governance.md#implementation-handoff (READY -> QA on completion or explicit non-transition reason) | W5-implementation.md#steps (`W5.4`), #gate | migrated | Requires all stories + integrated review approved by A8 (PID FR-015) |
| delivery-governance.md#implementation-handoff (structural trigger during lite execution -> escalate to full) | W8-small-change.md#promotion-to-the-standard-path | removed | Replaced by W8 promotion to W2 |
| delivery-governance.md#qa-fix (classify findings in-scope / out-of-scope) | W6-validation.md#steps (`W6.4`), #on-reject | migrated | |
| delivery-governance.md#qa-fix (new scope or changed intent -> stop, propose new PRD) | W6-validation.md#sequencing, #on-reject | migrated | |
| delivery-governance.md#qa-fix (fixes preserve historical PRD intent) | W6-validation.md#sequencing | migrated | Also in core/document-model.md#operations-by-state |
| delivery-governance.md#qa-fix (compatibility/transition analysis when fixes affect behavior) | W6-validation.md#steps (`W6.4`) | migrated | |
| delivery-governance.md#qa-fix (respect QA validation strategy; no E2E without approval) | W6-validation.md#sequencing | referenced-core | Canonical in core/invariants.md#automated-browser-e2e-validation |
| delivery-governance.md#closure (DONE requires closure verification and user decision) | W7-review-acceptance.md#steps (`W7.1`), #gate | migrated | |
| delivery-governance.md#closure (unresolved deviations or new scope -> do not close) | W7-review-acceptance.md#sequencing | migrated | |
| delivery-governance.md#closure (PID sync before closure when PRD changed PID requirements) | W7-review-acceptance.md#steps (`W7.2` before `W7.3`) | migrated | |
| delivery-governance.md#closure (DONE only when QA evidence and user decision are consistent) | W7-review-acceptance.md#sequencing, #gate | migrated | |
| delivery-governance.md#anti-loop-limits (all limits) | Each workflow #limits (names only) | referenced-core | Values in core/limits.md |
| delivery-governance.md#anti-loop-limits (decision-supersedes on reversal) | core/invariants.md#decisions | referenced-core | |

### Orchestration playbook (other sections)

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| orchestration-playbook.md#bootstrap-sequence (steps 1-4) | workflows/README.md#bootstrap-sequence (steps 1-3); W1#steps (`W1.1`) | migrated | Rules referenced in core/invariants.md#input-normalization |
| orchestration-playbook.md#bootstrap-sequence (normalizer is bootstrap, not route item; route-neutral packet; raw prompt non-operational) | README#bootstrap-sequence; core/invariants.md | referenced-core | |
| orchestration-playbook.md#policy-lookup | (none) | removed | Policies replaced by core/skills/workflows; flow-selection entry removed |
| orchestration-playbook.md#single-entrypoint | (none in workflows) | referenced-core | Owned by root SKILL.md / agents (other stories) |
| orchestration-playbook.md#classification-inputs (use only official normalized input; evidence map) | README#bootstrap-sequence (steps 2, 5); W1#steps (`W1.2`) | migrated | Field list owned by skills/clarify-and-brief |
| orchestration-playbook.md#routing-assessment (derived fields outside intake_packet) | README#bootstrap-sequence (closing note) | migrated | `flow_decision` and `prompt_preset` dropped |
| orchestration-playbook.md#actor-resolution (roster/spawn fields before multi-actor handoff; overlays; sequential fallback) | README#bootstrap-sequence (step 8); README#roster-and-parallelism-all-workflows; each Wn#roster-and-parallelism | merged | Field list owned by agents (other story) |
| orchestration-playbook.md#classification-output-contract | (skills/clarify-and-brief, other story) | referenced-core | Not sequencing; `flow_decision` and build-vs-buy field names removed |
| orchestration-playbook.md#handoff-contract (receiver accepts/rejects temporary_context_refs) | README#handoff-rules | migrated | Plus core/operational-artifacts.md#temporary-context |
| orchestration-playbook.md#handoff-contract (flow selection, preset, Change Contract transition fields) | (none) | removed | No cost modes or Change Contract in v4 |
| orchestration-playbook.md#handoff-contract (other payload fields) | README#handoff-rules -> PID Handoff contract / core/schemas/handoff.v1.yaml | referenced-core | Final schema by PRD-product-coach-v4-workflows-handoffs-01 |
| orchestration-playbook.md#handoff-contract (no E2E unless approved) | W6#sequencing | referenced-core | core/invariants.md |

### Root SKILL.md (sequencing only)

| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| SKILL.md#orchestration-workflow steps 1-3 (settings, normalize, official input) | README#bootstrap-sequence (1-3); W1#steps (`W1.1`) | migrated | |
| SKILL.md#orchestration-workflow steps 4-5 (discover context, evidence map) | README#bootstrap-sequence (5) | migrated | Heuristics in core/document-model.md |
| SKILL.md#orchestration-workflow steps 6-7 (brief, scoring, visual_slice, question rounds) | README#bootstrap-sequence (6); W1#steps (`W1.2`) | migrated | |
| SKILL.md#orchestration-workflow step 8 (roster, spawn, consolidation) | README#bootstrap-sequence (8); Wn#roster-and-parallelism | migrated | |
| SKILL.md#orchestration-workflow step 9 (visual slice through UI/UX before solutioning/implementation) | W2#steps (`W2.1`), W4#steps (`W4.3`); README#ui-ux-review | migrated | |
| SKILL.md#orchestration-workflow step 10 (dependency evaluation) | W4#steps (`W4.2`) | migrated | |
| SKILL.md#orchestration-workflow step 11 (select cost-mode flow) | (none) | removed | PID Removed from v3 |
| SKILL.md#orchestration-workflow step 12 (classify into labels) | README#routing-table; W1#steps (`W1.3`) | migrated | |
| SKILL.md#orchestration-workflow step 13 (preset + module via route matrix) | README#routing-table (workflow + step) | merged | Presets become steps |
| SKILL.md#orchestration-workflow step 14 (explain classification with evidence) | W1#sequencing (`W1.3`) | migrated | |
| SKILL.md#orchestration-workflow step 15 (ask approval to use internal modules) | README#steps-modes-and-write-scope | removed | v4: modes switch autonomously, permissions belong to the harness; only the W5 go-ahead remains (product decision) |
| SKILL.md#orchestration-workflow step 16 (continue end-to-end to phase target) | Each Wn#on-accept handoff chain | merged | |
| SKILL.md#execution-mode steps 1-8 (normalize, UI/UX, PID, PRD, refine, implement, QA/fix, close) | README#migrated-from-v3 (order `W1.1` -> `W2.1` -> `W2.2` -> `W2.3` -> `W2.4` -> `W4`/`W5` -> `W6` -> `W7`) | migrated | |
| SKILL.md#non-negotiable-runtime-rules (READY idle until explicit request; READY -> QA automatic on completion) | README#routing-table rules; W5#steps (`W5.4`) | referenced-core | core/invariants.md#implementation-confirmation |

### Removed v3 concepts
| v3 source (file#section) | v4 location (file#section) | action | note |
|---|---|---|---|
| references/policies/flow-selection.md (whole) | W8-small-change.md#migrated-from-v3 (listed here only; `AC-WF-006`) | removed | PID DD-004 |
| prompt-presets.md#change-contract-implement-lite | W8-small-change.md | removed | Replaced by W8 |
| Risk R thresholds in planner rule | W5#steps | removed | |

### Not placed / open notes
- `W3` consolidation owner and `W5.4` state-transition actor are adaptations: v3 had `A1` as consolidator for both. `W3` consolidation stays with `A1` (`W3.2`) and `A2` writes the record (`W3.3`); `W5.4`: `A1` triggers the transition (v3 "A1 performs state transition") and `A2` writes it into the PRD, because `A1` has no docs write scope. Committee consolidation procedure lives in `agents/product-coach.md` (Readiness committee consolidation). PRD03 may refine.
- `W8.1` technical eligibility check uses `skills/decompose-stories` (its "W8 use" section holds the eligibility checklist).
- `W7.1`/`W7.4`/`W4.6`/`W8.4` presentation steps by `A1` have no skill (PRD03 lists them as "present").
- `telemetry_events` frontmatter key from PRD03 not added (not in `workflow.v1` required keys yet).

