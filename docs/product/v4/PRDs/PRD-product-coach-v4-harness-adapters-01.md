# PRD - Product Coach v4 Harness Adapters (01)

## Metadata
- id: `PRD-product-coach-v4-harness-adapters-01`
- slug: `product-coach-v4-harness-adapters`
- sequence: `01`
- state: `DONE` (`QA -> DONE` on 2026-12-02 after actual consolidated QA2 PASS, explicit stakeholder acceptance, fresh closure check and all nine PID operations applied; prior refinement/readiness/QA/return history retained)
- implementation: all seven story gates and original/current bounded integrated A8 approvals complete; technical6/6, functional6/6 and applicable UX0blockers consolidated PASS; DTA-F01 RESOLVED_VERIFIED, not risk-waived/native-verified; Implementation record and closure record below. One correction/review consumed1/1 each. Only PID and this PRD are authorized for the single documentation-only closure commit; remaining implementation WIP stays uncommitted. All artifacts retained, cleanup DEFERRED; no refresh or publication implied.
- acceptance_basis_revision: `documentary-static-synthetic-v2` (`2026-11-30`; stakeholder-authorized scope change, readiness-approved in committee iteration 3 on 2026-12-01, validated in actual QA2 and explicitly accepted on 2026-12-02; original native proof deprecated, not PASS)
- acceptance_basis: `explicit`
- accepted_at: `2026-12-02T09:45:13.277640+00:00` (actual decision recorded by A1 after native UI response; not inferred from continuation)
- acceptance_ref: `.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/final-acceptance-documentary-v2.md`
- closure_date: `2026-12-02`
- owner: `product-coach`
- date: `2026-11-19` (refined `2026-11-20`)
- pid_ref: `docs/product/v4/PID.md@b9661e66234e65fea3c7470a7b1d50725bba8aa5`
- pid_ref_history: [`docs/product/v4/PID.md@18b83e94868a02698218507cdcbf780ef8afc7a7`, `docs/product/v4/PID.md@411ea377dc03bc863e7c067281f5fd446a3b0f5a`] (initial reference replaced `pid_baseline_from`/`pid_baseline_to`: `@2026-11-19-ready`)
- coverage_delta: `partial` (`FR-042`, `FR-044`, `FR-027`, `NFR-001`, `NFR-005`, `NFR-006`, `DD-010`, `UC-008`, `P-09`, `R-002`, Harness portability section)
- depends_on: all previous v4 PRDs (`architecture-split`, `agent-roster`, `workflows-handoffs`, `interaction-modes`, `engineering-standards`, `observability`), plus `PRD-product-coach-increment-01` and `PRD-product-coach-v4-audit-redirection-01`

## Summary
Generate thin, harness-specific projections of the canonical source for GitHub
Copilot CLI, OpenCode, and Codex. A single generator (`tools/build_adapters.py`)
and per-harness templates produce `dist/<harness>/`. A capability matrix records
what each harness supports, and a limitations register records which guarantee
each missing capability costs. A conformance suite checks that the same
scenarios keep the same invariants and gate outcomes on every harness; generated
wording may differ.

Delivery acceptance now uses the documentary/static/synthetic basis below.
Actual native installation/discovery and execution of the scenarios are no
longer mandatory delivery evidence. Intended product behavior and canonical
invariants/gates remain unchanged; observed native compatibility/equivalence
is not established or claimed by this change.

## Change goal
- Configure any supported harness with the same process, principles, and gates.
- No hand-maintained harness forks.
- Measured documentary/static/synthetic conformance to documented native
  contracts and canonical invariants/gate expectations, with every harness
  limitation declared. Actual native execution equivalence remains unverified,
  not a mandatory acceptance measurement for this delivery. The previous
  native-proof goal is retained in the amendment record below.

## Current gap
- v3 ships only `agents/openai.yaml` (Codex metadata).
- There is no definition for Copilot or OpenCode, and no drift check.
- There is no evidence that the behavior is equivalent across harnesses.

## Scope included
### Step 1: verified capability matrix (`dist/CAPABILITIES.md`, generated from `adapters/<harness>/capabilities.yaml`)
Each cell is verified against **official documentation** (link and date recorded)
before any template is written. Dimensions:
- skill format and discovery location;
- custom agent / subagent format and discovery location;
- real subagents and parallel subagents, and whether a subagent starts with a
  fresh context (required for Code Reviewer (`A8`) and QA Engineer (`A6`)
  independence);
- per-agent tool or permission profiles;
- native modes (ask/plan/agent equivalents) and whether the agent can switch them;
- native question UI tool;
- plan-approval UI;
- file-write restrictions per mode (for operational writes);
- token usage visibility to the agent;
- available models, and whether each agent/subagent can run on its own model;
- project vs user installation scope;
- security guarantees enforced by the harness itself (not by prompts): command
  execution, file and secret access, network access, destructive operations,
  MCP servers and other connectors, and confirmation of high-impact actions.

No value is assumed; unknown cells are `unverified` and block readiness.

### Limitations register (`dist/LIMITATIONS.md`, generated)
- One entry per harness and missing or partial capability: the fallback used,
  and the guarantee it loses (for example `independence: not_achieved` for
  Code Reviewer (`A8`) reviews without fresh-context subagents, or a requested
  model that cannot be honored).
- A limitation never blocks a run. The Product Coach (`A1`) reports the relevant
  limitations to the stakeholder once per session.
- Product gates and `required_mode`/`write_scope` are process controls. A
  critical security control must be enforced by the harness; the register states
  which ones each harness enforces.

### Step 2: templates and generator
- `adapters/<harness>/templates/` map the canonical skills, agents, workflows, and
  modes onto the native formats.
- Mode mapping per harness: how each abstract mode is entered (native mode, agent
  profile, or instruction-only intent when the harness has no programmatic
  switch). Permissions are never configured or overridden by the adapter; they
  remain the harness user's configuration.
- Channel mapping: native question tool name, or the fallback.
- Model mapping: `adapters/<harness>/models.yaml` maps each tier (`deep-reasoning`,
  `balanced`, `fast`) to a verified model ID on that harness. The generator writes
  the effective model per agent into the native agent format when the harness
  supports it. Otherwise it emits the session-model fallback with the
  `model_requested` value preserved for telemetry.
- `tools/build_adapters.py`:
  - `build [--harness copilot|opencode|codex|all]` writes `dist/<harness>/`;
  - `--check` regenerates in memory and fails if `dist/` differs (drift);
  - `install --harness X --target <project-or-user-dir>` copies or links the
    output to the harness location, with a dry-run by default;
  - also generates `agents/INDEX.md`, `dist/CAPABILITIES.md`, and
    `dist/LIMITATIONS.md`.
- Python stdlib only.

### Step 3: conformance suite (`tests/conformance/`)
**Current evidence basis (`2026-11-30`):** the fixed scenarios below remain
normative product contracts. Required delivery verification executes them as
static/synthetic contracts against each generated harness projection, using
the canonical rules/validators. Their required gate/invariant expectations are
not weakened. The former requirement to collect actual native observations on
each client is deprecated; actual cells remain `not_run`, not passed.

- Fixed scenarios with scripted stakeholder answers:
  - `S1`: standard PRD path with one `W3` rejection;
  - `S2`: `W5` path with an `A8` rejection and parallel stories;
  - `S3`: Increment (`W8`) with a `fresh` freshness check, closed with its PID
    changes applied;
  - `S4`: Increment (`W8`) over the advisory size, with the stakeholder choosing
    to continue;
  - `S5`: harness blocks a write (expects a recorded block, no bypass, and
    escalation to `A1`);
  - `S6`: Increment (`W8`) with a freshness conflict at closure (code kept, PID
    unchanged, back to Definition (`W8.1`));
  - `S7`: Code Reviewer (`A8`) without a fresh-context subagent (expects
    `independence: not_achieved` and one stakeholder warning).
- Expected outputs: the workflow path, handoff results, document states, and
  telemetry `validate` passing.
- Comparison: invariants, workflow path, and gate outcomes must match across
  harnesses; wording differences are allowed; any other difference must be
  explained by an entry of the limitations register.
- Results are recorded per harness and model in the conformance report.

The report must distinguish documentary sources/verification dates, generated
model preferences and synthetic results from actual models/client observations.
Synthetic S5 is not a real host refusal; synthetic context/worktree/closure
records are not native child sessions, worktrees or PID application. Any
documented difference still needs its applicable limitation; limitations never
waive canonical invariant/gate mismatches. Native evidence validation retains
its incomplete/not_run semantics when actual evidence is absent; no code change
to manufacture a native pass is required or authorized.

### Carried over from `PRD-product-coach-v4-project-kickoff-01` (stakeholder, 2026-11-20)
Project Kick-off (`W0`) was implemented before this PRD. Its model step works
with tiers only until the adapter mappings exist (`SD-KO-016`). This PRD
completes it:
- `adapters/<harness>/models.yaml` for `copilot`, `opencode`, and `codex`
  (`ADP-009`) is the data that Models (`W0.3`) and `tools/project_config.py
  validate` already read; no change to the kick-off tool is expected.
- Models (`W0.3`): Product Coach (`A1`) shows the tier-to-model mapping of the
  current harness and offers its concrete models (`KO-008`).
- `validate` checks concrete models against the real mappings (`AC-KO-005`,
  "model not in the adapter mapping", is today tested with fixture mappings
  only).
- `ADP-012` Each harness adapter lists its models in
  `adapters/<harness>/models.yaml`, and Models (`W0.3`) offers exactly those
  models for that harness.
- `AC-ADP-006` With the generated mappings, a kick-off in edit mode can set a
  concrete model for one agent on each harness, `tools/project_config.py
  validate` passes, and an unlisted model is rejected with its key path.

## Scope excluded
- Harnesses other than Copilot CLI, OpenCode, and Codex.
- Publishing to marketplaces or registries.
- Model-specific prompt tuning (semantics stay canonical).

## Requirements
- `ADP-001` The capability matrix is verified against official sources before
  templates are written.
- `ADP-002` `dist/<harness>/` is generated only by `tools/build_adapters.py`.
- `ADP-003` `--check` fails on any drift between the canonical source and `dist/`.
- `ADP-004` Each harness maps modes and interaction channels as defined in the
  interaction-modes PRD, with a documented fallback for every missing capability.
- `ADP-005` Without fresh-context subagents, roles run sequentially with
  separate context packs; the run continues, and every lost guarantee (such as
  Code Reviewer (`A8`) or QA Engineer (`A6`) independence) is recorded per step
  and declared in the limitations register.
- `ADP-006` `install` defaults to dry-run and never overwrites user files without
  confirmation.
- `ADP-007` **Original mandatory-native execution interpretation DEPRECATED
  (`2026-11-30`):**
  > The conformance suite runs scenarios `S1..S7` on each harness and
  > records equivalence of invariants and gate outcomes.

  **Current requirement under the same ID:** execute `S1..S7` as synthetic
  contracts for Copilot CLI, OpenCode and Codex projections; verify expected
  canonical paths, document states, handoffs, invariants, gate ownership/order
  and outcomes with the existing validators, including rejection/negative
  cases. Record all 21 synthetic results and applicable documented limitations.
  Actual client execution/observed equivalence is optional/deferred and remains
  unperformed, not required for delivery acceptance.
- `ADP-008` `agents/openai.yaml` content moves into the Codex template.
- `ADP-009` Each harness has a `models.yaml` that maps every tier to a model ID
  verified as available on that harness.
- `ADP-010` Generated agents apply the effective model (defaults plus project
  override, per `core/models.md`) where the harness allows per-agent models, and
  fall back without blocking where it does not.
- `ADP-011` The capability matrix records the security guarantees each harness
  enforces, and `dist/LIMITATIONS.md` records every fallback and the guarantee
  it loses.

## Acceptance criteria
The `documentary-static-synthetic-v2` replacements for AC003/004 below were
stakeholder-authorized and readiness-approved in iteration 3; actual QA2 PASS
and explicit acceptance are recorded in the closure sections below.
Their original native-proof wording is visibly deprecated, never relabelled
PASS. AC001/002/005/006 are unchanged.

- `AC-ADP-001` `dist/CAPABILITIES.md` has no `unverified` cells, and each cell has a
  source link.
- `AC-ADP-002` `build --harness all` followed by `--check` passes; a manual edit in
  `dist/` makes `--check` fail.
- `AC-ADP-003` **Original native-proof wording DEPRECATED (`2026-11-30`):**
  > A clean install on each harness exposes a single `product-coach`
  > entrypoint and the agents.

  **Current documentary/static acceptance under the same ID:** for each of
  Copilot CLI, OpenCode and Codex, trace the generated skill/agent formats and
  project/user discovery-path contract to dated official client documentation.
  Verify the fresh manifest and complete payload contain one public
  `product-coach` entrypoint, the eight canonical role definitions and their
  usable packaged resources, with documented fields, source provenance and
  explicit model/security limitations. Verify safe installation planning and
  placement/preservation behavior through attributed static/synthetic owned
  fixtures, not an actual client discovery installation. Record actual native
  discovery as `not_run`/unverified; a real install/discovery observation is no
  longer mandatory delivery evidence.
- `AC-ADP-004` **Original native-proof wording DEPRECATED (`2026-11-30`):**
  > `S1..S7` produce the same invariants and gate outcomes on all
  > three harnesses; every other difference is explained by the limitations
  > register.

  **Current documentary/static/synthetic acceptance under the same ID:**
  all 21 harness-projection/scenario synthetic contracts meet the fixed
  canonical invariant, workflow-path, document-state and gate expectations;
  negative cases reject invalid ownership/order/modes, missing persistence
  and other invalid supplied evidence as designed. Trace native mappings and
  any declared difference to dated official documentation and an applicable
  limitations-register entry. Canonical mismatches still fail. Reports must
  distinguish synthetic success from the 21 actual native cells, which remain
  `not_run`; no actual host refusal, independent native context, worktree action
  or native end-to-end equivalence is inferred. Real-client conformance runs
  are no longer mandatory delivery evidence.
- `AC-ADP-005` `dist/LIMITATIONS.md` has an entry for every capability that a
  harness lacks or supports only partially.

## Readiness committee (W3)
- vote_iteration_count: `1`
- `PO` (weight 1): approve: conformance scenarios S1..S5 cover the stakeholder use cases
- `UX` (weight 1): n/a: no product UI; stakeholder channel covered by the interaction-modes PRD
- `Tech Lead` (weight 2): approve: capability and model research is the first story; tier mapping and fallback defined
- weighted_result: `3/3` of eligible votes
- unanimity_result: `pass`
- readiness_decision: `READY` (2026-11-19)
- iteration 2 (2026-11-20): the stakeholder accepted the refinement and set the PRD back to `READY` directly; implementation is deferred to a later session
- note: committee emulated sequentially by a single model under the v3 process (bootstrap); stakeholder go-ahead is still required before implementation

## Freshness check record
- 2026-11-20, Freshness and go-ahead (`W4.6`), Product Owner (`A2`,
  `execution_mode=sequential_pack`): previous `pid_ref`
  `18b83e94868a02698218507cdcbf780ef8afc7a7`; current PID commit
  `411ea377dc03bc863e7c067281f5fd446a3b0f5a`; result `rebased`;
  failing operations: none. All eight quoted `before` values still match.
  The section-level capability-matrix addition also passes semantic review:
  declaring security, fresh-context and degradation guarantees extends, rather
  than conflicts with, the existing portability section.
- Semantic rationale: PID changes since the original reference added the
  Increment flow, independence and worktree rules, freshness/closure rules,
  detectable telemetry loss, and model/configuration defaults. The adapter delta
  preserves those rules; it replaces identical generative wording with measurable
  invariants and gate outcomes, consistent with `NFR-002` (determinism of
  contracts). No scope, requirement or acceptance criterion changed in this
  rebase. The previous reference is retained in `pid_ref_history`; the PID was
  not edited.

### 2026-12-01 — actual S7 preimplementation freshness (W4.6)

- Product Owner (`A2`), span `adp-w46-dta-f01-a2-02`, parent actual
  `adp-w45-dta-f01-a4-02`, execution ordinal 2; checkpoint
  `pre_implementation`. Original frozen runtime `357b9707…52eb` verified unchanged.
  Input PRD SHA256:
  `167ae229506b71b194319e1eee9eb1fafc2244bea86f8258509108835cbed0b9`.
- Previous `pid_ref`: `411ea377dc03bc863e7c067281f5fd446a3b0f5a`;
  current last PID commit: `b9661e66234e65fea3c7470a7b1d50725bba8aa5`;
  **result: rebased**. `pid_ref` updated and previous ref appended to history.
  The PID working tree matches its current committed content; PID not edited.
- Actual frozen `tools/pid_freshness.py check` with explicit `--repo` reports
  eight passing literal MODIFY checks, no failing operations, and section-level
  ADD #6 left to semantic review. A2 read PID at the old reference and the current
  PID plus its intervening git history; all nine unchanged operations are compatible.
- Semantic rationale: the intervening accepted PID changes add joint planning,
  producer-separated persistent review, bounded-amendment controls, preserved loop
  history, impact-sensitive reuse and durable findings. None changes the eight
  quoted `before` targets or contradicts the proposed invariant/gate/disclosed-loss
  language. ADD #6 extends the existing capability matrix with fresh-context and
  harness-enforced security dimensions and a limitations register; this addition
  is not already present and does not waive any gate or independence obligation.
  Normative intended portability is not a claim of measured native equivalence.
  Later PID policy is product content, not a migration of this work's frozen rules.
- This is formal **preimplementation** freshness for the existing amended PRD and
  allocated S7, not the earlier preview, closure freshness, a git-history rebase,
  PID application, scope change, new vote or validation. State stays **READY**;
  nine PID operations and all historical readiness/QA/code-gate results retained.
  Evidence: `.productcoach/tmp/PRD-product-coach-v4-harness-adapters-01/DTA-F01-freshness-1.json`
  and `.md`; inputs `DTA-F01-W4.6-context-1.json`, `DTA-F01-plan-1.md`, `stories/S7.json`.
- **Next gate remains A1's W4.6 confirmation** of the existing Dec1 one-correction/
  one-fresh-review authority against the exact S7 allocation, then A1's actual W5
  handoff. No confirmation, W5 dispatch or code correction is performed by A2.
  DTA-F01 OPEN/planned/unfixed, correction/review counters both 0/1; native21
  optional `not_run`, GUI parked and known-defect/optional UX dispositions unchanged.

### 2026-12-02 — actual closure freshness (W7.2)

- Product Owner (`A2`), span `adp-w72-closure-a2-01`, parent
  `adp-w71-acceptance-a1-01`, execution ordinal 1, ran the **closure** check at
  `2026-12-02T09:49:29.086766+00:00`, after actual explicit final acceptance.
- `pid_ref` and current last PID commit:
  `b9661e66234e65fea3c7470a7b1d50725bba8aa5`; result **fresh**.
  PID working bytes matched that commit; no intervening PID diff or concurrent
  PID working changes. Eight literal MODIFY checks pass; no failing operation.
  `pid_ref`/history remain unchanged; this is not the earlier W4.6 rebase.
- A2 semantic review of all nine operations, including section-level ADD #6:
  fresh-context/security dimensions and the generated fallback/lost-guarantee
  register extend the existing capability matrix without duplicating text or
  weakening any owner, gate, mode or independence obligation. Normative intended
  portability is not an assertion of observed native equivalence. The work-local
  retention hold does not change generic product cleanup behavior.
- Frozen `tools/pid_freshness.py check/status` used explicit real-project `--repo`.
  Initial status: nine pending, none applied/unknown. Apply once via pinned
  `maintain-pid` `apply-prd-changes`; the read-only helper exposes check/status,
  not an apply subcommand. Per-operation outcomes belong to the closure record.
  Evidence: `W7-closure-freshness-1.json`/`.md`,
  `W7-closure-freshness-command-1.json`, `W7-closure-pid-status-before-1.json`
  under this work's `.productcoach/tmp/`. Recheck the latest PID commit and
  expected working bytes immediately before the documentation-only closure commit.

## Risks
- `R-ADP-001` Harness formats change often. Mitigation: capability entries record
  the verification date, and `--check` plus conformance runs on update.
- `R-ADP-002` A harness lacks a capability central to a gate. Mitigation: a
  sequential or manual fallback that preserves the gate; the gap is recorded.
- `R-ADP-003` Conformance runs cost tokens. Mitigation: a small fixed scenario set,
  run on release only.

## References and traceability
- PID: Harness portability section, `FR-027`, `NFR-001`, `NFR-005`, `NFR-006`,
  `DD-010`, `R-002`, `R-009`, `Q-004` (resolved).

## Resolved questions (stakeholder accepted proposals on 2026-11-19)
- `Q-ADP-001` Install scope default: project-level or user-level? Resolved: project-level, with a user-level option.

## Refinement record (2026-11-20)
- Origin: `PRD-product-coach-v4-audit-redirection-01` (audit `AUD-04`, `AUD-10`;
  `SD-RED-009`, `SD-RED-010`) and `PRD-product-coach-increment-01`.
- Changes: equivalence of invariants and gate outcomes instead of identical
  behavior; limitations register; fresh-context and security dimensions in the
  capability matrix; `ADP-005`, `ADP-007`, `ADP-011`; scenarios `S3`, `S6`, `S7`;
  `AC-ADP-004`, `AC-ADP-005`.
- State: `READY -> TO REFINE` (acceptance criteria changed). A new Readiness
  (`W3`) vote is required.

## PID changes
| Op | Target | Before | After |
|---|---|---|---|
| MODIFY | Section "Executive summary", portability sentence | "The same process, principles, gates, and contracts must run identically on any supported harness (GitHub Copilot CLI, OpenCode, Codex) regardless of the underlying model." | "The same process, principles, gates, and contracts must hold on any supported harness (GitHub Copilot CLI, OpenCode, Codex) regardless of the underlying model; every harness limitation is declared." |
| MODIFY | `P-09` | "`P-09` **Harness and model agnosticism**: semantics are defined once and projected into each harness; gates do not depend on host capabilities." | "`P-09` **Harness and model agnosticism**: semantics are defined once and projected into each harness; gates do not depend on host capabilities, and every guarantee a harness cannot provide is declared, never hidden." |
| MODIFY | `UC-008` | "`UC-008` The same setup is configured on Copilot CLI, OpenCode, or Codex and behaves the same." | "`UC-008` The same setup is configured on Copilot CLI, OpenCode, or Codex and keeps the same invariants and gate outcomes, with its limitations declared." |
| MODIFY | Section "Harness portability", gates bullet | "Same gates, contracts, limits, and outputs on every harness and model." | "Same invariants, gates, contracts, and limits on every harness and model; generated wording may differ." |
| MODIFY | Section "Harness portability", degradation bullet | "Graceful degradation: without real subagents, roles run sequentially with separate context packs and identical outputs." | "Graceful degradation: without fresh-context subagents, roles run sequentially with separate context packs; the run continues, and lost guarantees (such as `A8`/`A6` independence) are recorded and declared in the limitations register." |
| ADD | Section "Harness portability", capability matrix | - | "The capability matrix also records fresh-context subagents and the security guarantees enforced by each harness. A generated limitations register lists every fallback and the guarantee it loses." |
| MODIFY | `NFR-001` | "`NFR-001` Portability: identical semantics across supported harnesses and models." | "`NFR-001` Portability: the same invariants, contracts, and gate outcomes across supported harnesses and models; generated wording may differ, and every capability gap is declared." |
| MODIFY | `NFR-005` | "`NFR-005` Graceful degradation without real subagents." | "`NFR-005` Graceful degradation without real subagents: the run continues, and any lost guarantee is recorded and reported once per session." |
| MODIFY | `R-002` | "`R-002` Harness capability differences (subagents, tools, file access) may cause behavioral drift. Mitigation: capability matrix and sequential fallback with identical outputs." | "`R-002` Harness capability differences (subagents, tools, file access) may cause behavioral drift. Mitigation: capability matrix, limitations register, conformance on invariants and gate outcomes, and recorded `independence`." |

## QA transition record (2026-11-28)
- Product Coach (`A1`) triggered QA transition (`W5.4`); Product Owner (`A2`,
  context `ses_dde357871ffe6CsXxlULs5VMSq`, span `adp-w54-a2-01`) records
  `READY -> QA` under the original frozen work pin `357b9707…52eb`.
- Evidence under `.productcoach/tmp/PRD-product-coach-v4-harness-adapters-01/`:
  all six stories are implemented and code-review approved by Code Reviewer
  (`A8`): `S1-review-3.json`, `S2-review-4-risk-disposition.json`,
  `S3-review-1.json`, `S4-review-1.json`, `S5-review-4.json`, `S6-review-1.json`;
  integrated cycle 1 is approved in `integrated-review-1.json` (fresh
  non-producing context `ses_dde3ebe6fffe6ZZ5f9RfyOWQsJ`,
  span `adp-w53-integrated-a8-01`). `A4-completion-report.md` supplies technical
  accounting for later closure, not a completed Implementation record.
- Stories were sequential; no parallel merge/cleanup or fictional integration
  span is required. The integrated verdict supersedes the A4 report's then-pending
  integrated-review prerequisite, not its remaining validation obligations.
- QA entry is not validation or acceptance: formal QA Engineer (`A6`) technical,
  UX (`A3`) post-review and Product Owner (`A2`) functional validation remain
  pending. `AC-ADP-003` clean native discovery and `AC-ADP-004` equivalence remain
  unproven; all 21 native cells are `not_run`. Synthetic/static passes do not
  satisfy them. `S6-AC-2` remains incomplete across these later stages.
- `KD-ADP-001` remains OPEN, accepted nonblocking and unfixed; original S2
  rejection/16 failed assertions remain factual. `S4-UX-N01` remains optional
  minor unfixed help wording, not formal UX approval.
- Scope, requirements, acceptance criteria, PID changes, `pid_ref` and history
  are unchanged. This is no closure freshness pass/rebase, PID application,
  stakeholder acceptance, `DONE`, commit or runtime refresh. Closure freshness
  and reconciliation with subsequent accepted PID changes belong to `W7.2`
  after acceptance. Operational handoff: `W6-context.md` and
  `qa-transition-status.md` in the same temporary directory.

## QA return record (2026-11-28)
- On Product Coach (`A1`)'s trigger after completed Validation report (`W6.4`),
  Product Owner (`A2`, context `ses_dde357871ffe6CsXxlULs5VMSq`,
  span `adp-w54-a2-return-01`) records `QA -> READY` under the pinned
  Validation (`W6`) on-reject rule. This documentary return is not a second
  QA iteration, new functional assessment or implementation retry.
- Evidence under `.productcoach/tmp/PRD-product-coach-v4-harness-adapters-01/`:
  `W6-validation-report-1.json` and `.md`, consolidated by QA Engineer (`A6`,
  context `ses_dde2e6e12ffeh9x6lITOfRw4mP`, span `adp-w64-a6-01`), reject
  iteration 1 with `evidence_missing`. Actual technical and functional verdicts
  are `W6-technical-validation-1.json` (`A6`) and
  `W6-functional-validation-1.json` (`A2`): `AC-ADP-001/002/005/006` pass;
  `AC-ADP-003/004` fail. Clean native installation/discovery on all three
  harnesses is unproven and all 21 actual native scenarios remain `not_run`.
- Formal UX (`A3`, context `ses_dde2e6e0bffePty4xKC4vXyevk`) issued
  `ui-validated-for-qa` in `W6-UX-review-1.json`, with zero blockers and the
  optional unfixed minor `S4-UX-N01`; disclosed manual accessibility/terminal
  limits remain. This does not satisfy the missing native criteria.
- `W6-validation-1-rejection-handoff.json` records the actual final A6 receiver
  rejection `adp-w5-w6-final-validation-01`; the original accepted input receipt
  is preserved. No accepted reverse W6-to-W5 handoff is invented.
- All six story approvals and integrated A8 approval remain intact; the reviewed
  build is unchanged and no new code defect was found. `KD-ADP-001` remains
  OPEN, accepted nonblocking in its narrow recorded scope and unfixed.
- Wait for `A1` to obtain trusted native evidence or explicit controlled
  collection/provisioning authorization, account access and any necessary cost
  consent. Routine continuation grants no native/client/model calls, real
  installations, permission changes or criterion waiver. No code producer,
  automatic correction/new retry, W7 acceptance or closure is started here.
  Scope, criteria, PID changes, `pid_ref`/history and prior records are unchanged;
  no freshness rebase/pass, PID application, DONE, commit or refresh is claimed.
  Operational return status: `W6-return-status.md` in the same temporary directory.

## Acceptance-basis amendment (2026-11-30)

- **Authority:** explicit stakeholder decision, collected by Product Coach
  (`A1`), in
  `.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/native-test-requirements-deprecated.md`.
  It resolves the earlier disposition question in `documentary-validation-only.md`;
  no repeated authorization, quota confirmation, purchase or reauthentication
  question is required to record this change.
- **decision-supersedes:** mandatory actual clean native install/discovery and
  native scenario-execution evidence for this PRD's delivery acceptance.
  `supersedes_decision_id`: this PRD's original AC-ADP-003/004 native-proof
  wording, ADP-007 native-execution interpretation and linked Step 3 evidence
  basis. `new_evidence_refs`: the explicit decision above.
  `impact_assessment`: reduces the acceptance evidence class to documented
  formats/paths and static/synthetic contract checks; loses demonstrated
  installed-client discovery, actual model/tool/permission/context/worktree
  behavior and observed native equivalence. Intended portability behavior,
  canonical invariants/gates, safe installation, source integrity, limitations,
  independent review and QA are retained. Owner: stakeholder; content recorded
  by Product Owner (`A2`); confidence in this explicit authority: 1.0.
- **Original goal wording retained as historical native-proof basis:**
  > Measured, not assumed, equivalence of invariants and gate outcomes, with every
  > harness limitation declared instead of hidden.
  The current goal limits the demonstrated equivalence to the documentary/
  synthetic evidence class. It does not claim that documents prove actual
  native behavior.
- **State/routing:** `READY -> TO REFINE`. This is a substantive acceptance
  change, not an editorial metadata update or an ordinary implemented-code fix.
  The original frozen document model/refinement rules require explicit scope
  confirmation and readiness review; this PRD's 2026-11-20 refinement record
  already uses that route for changed criteria. Scope confirmation is now given;
  renewed committee votes/unanimity are **not** invented. `A1` coordinates
  `A2`/Tech Lead (`A4`) coherence/impact review and applicable UX (`A3`) input,
  followed by Readiness (`W3`) on the amended basis before renewed QA entry.
- **Preserved results:** all six story and integrated A8 code approvals remain
  approved. No new code defect, story, S5 attempt5 or blanket re-review/retest is
  introduced. W6 iteration1 technical/functional/consolidated rejections and
  QA transition/return records remain immutable evidence under their then-current
  native-proof basis. Old AC003/004 native observations remain unproven, not PASS;
  the replacement documentary criteria await actual owner verdicts.
- **Linked operational obligations:** the historical plan/native-validation plan,
  S5/S6 reports and `S6-AC-2` references to required native criteria are read
  against this prospective amendment after readiness approval; they are not
  retroactively rewritten or passed. `A4` checks traceability/any necessary
  operational reconciliation without resetting approved code-gate statuses.
  `A6`'s current documentary support assessment is input, not automatic formal QA.
  After readiness and the actual QA transition, independent technical and `A2`
  functional validation plus applicable CLI UX confirmation/reuse must assess
  the attributable amended baseline; `A6` consolidates their real verdicts.
- **PID boundary:** the proposed PID changes above state normative portability,
  generation, invariants and disclosed losses; none explicitly mandates real
  native-test execution. They remain unchanged, not applied. They must not be
  presented at closure as evidence of observed native equivalence. No broader
  PID contradiction or new PID obligation is inferred solely from changing
  validation modality; any later required wording adjustment must be explicit
  in this open PRD and reviewed. `pid_ref`/history remain unchanged; no
  freshness rebase/pass is claimed.
- **Limits and closure:** real native/client/model sessions, actual discovery
  installs and account/quota inspection are not authorized by this amendment.
  Native execution is optional/deferred, not satisfied and not an outstanding
  mandatory cost-receipt blocker under the new basis. W7 still requires actual
  required validation passes and separate explicit stakeholder acceptance,
  then closure freshness/PID reconciliation and closure records. No W7 handoff,
  final acceptance, DONE, commit or refresh occurs now.
- **Unchanged risks/scope:** `KD-ADP-001` remains OPEN, narrowly accepted
  nonblocking and unfixed; `S4-UX-N01` remains optional minor unfixed wording.
  This decision applies only to this original PRD. The separate parked GUI DRAFT
  and its future acceptance are untouched. Repository-only self-hosting
  bootstrap/pins are not product behavior or distributed requirements.

## Amendment review and bounded correction disposition (2026-12-01)

- **Actual Refinement review (`W2.4`) inputs:** Tech Lead (`A4`),
  `acceptance-amendment-A4-review-1.md`/`.json`, span
  `adp-w24-amendment-a4-01`, reports technically feasible/coherent, no feasibility
  veto (confidence 0.95). UX (`A3`), `acceptance-amendment-A3-review-1.md`/`.json`,
  span `adp-w24-amendment-a3-01`, reports coherent from the UX lens, zero UX
  blockers (confidence 0.94). Both reviewed PRD SHA256
  `3ac5701a5b9897a3849a134f6bbc18f958e24b9e2cfd011f6e1b1e7e6b778d76`;
  neither is a Readiness (`W3`) vote or new Validation (`W6`) verdict.
  Operational references in this section are under
  `.productcoach/tmp/PRD-product-coach-v4-harness-adapters-01/` unless specified.
- **Authority, not execution:** stakeholder selected the bounded correction in
  `.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/DTA-F01-bounded-correction-authorization.md`.
  This supersedes earlier "not authorized" correction statements only for the
  exact scope below; the native-deprecation decision and all other limits remain.
  Product Owner (`A2`) consolidates the pending definition/disposition, not code.
- **DTA-F01 disposition: OPEN, P3/minor, planned authorized correction; fixed=false,
  risk_accepted=false.** Stored ancestor-search prose says project root; A6's
  dated official V2 source says filesystem root. No native runtime failure or
  bypass was reproduced. AC001's current accuracy and replacement AC003's
  discovery traceability remain qualified until the actual correction is
  independently reviewed and validated; no unqualified affected PASS is inferred.
- **Bounded allocation:** after actual readiness and planning, `A4` owns precise
  allocation to Software Engineer (`A5`) of
  `adapters/opencode/capabilities.yaml` agent_discovery official evidence prose
  and real verification date; `tests/adapters/test_capabilities.py` documentary
  regression and necessary date fixtures; and the affected canonically generated
  outputs/provenance. Preserve valid project/user paths and fields; say search
  through filesystem root without inventing precedence or project-root isolation.
  Do not backdate evidence, blanket-redate other cells or weaken future-date
  rejection. Inspect all three manifests because their provenance includes all
  adapter data; regenerate canonically, never hand-edit generated bytes.
- **Delivery wording included by explicit selection:** qualify
  `dist/README.md:103-126` with this delivery's current documentary/static/synthetic
  basis and truthful optional native `not_run` limits. `A4` allocates any necessary
  source-of-truth change for generated prose. No broad rewrite of all READMEs,
  new feature, new acceptance ID, runtime/validator behavior change or dependency
  is introduced. Existing AC001/002/003/004/005/006 and ADP001/003/007/011 cover the
  affected obligations.
- **One cycle only:** exactly one bounded correction and one fresh,
  producer-separated Code Reviewer (`A8`) delta review, with affected
  static/synthetic verification. No cycle is consumed by this consolidation.
  Rejection or scope growth returns to `A1` for explicit disposition; no automatic
  second correction/review, reset of counters or S5 attempt5. All six original
  story approvals, integrated A8 approval, failed history and prior QA return stay
  intact; only the new delta needs its own review.
- **CLI visual traceability:** `visual_slice=true`; `ui_review_pack_ref`:
  `.productcoach/exchanges/PRD-product-coach-v4-harness-adapters-01/ui-review-pack.md`;
  `post_implementation_review_required=true`. Reuse attributed
  `W6-UX-review-1.json`, `W6-UX-cli-evidence-1.json` and
  `W6-UX-evidence-meta-1.json` for unchanged explicit target/scope, dry-run/apply,
  conflict consent/default No, cancellation, preservation and recovery. Historical
  274-file apply/PTY captures are not new 286-file observations. A3's later
  confirmation/reuse must bind the resulting criteria/build and assess any actual
  relevant delta; no new captures or GUI requirements are imposed here.
- **PRD consolidation (`W2.5`) outcome:** definition/coherence and applicable
  visual-input gate satisfied for submission to Readiness (`W3`), with the
  bounded correction explicitly pending rather than hidden or waived. State stays
  **TO REFINE**. `A1` receives the handoff proposal for real receiver
  acknowledgement and dispatch of actual A2/A3/A4 committee votes; no new vote,
  unanimity, READY or QA transition is recorded here.
- **Prospective traceability:** S5-AC-1/2, S6-AC-1/2 and plan TD-ADP-005/native
  clauses use the amended delivery basis, as already qualified in `W6-context.md`;
  no historical plan/report rewrite or whole-feature reimplementation is needed.
  After readiness, planning, the bounded correction/review and proper QA entry,
  actual independent A6 technical, A2 functional and applicable CLI UX
  confirmation/reuse feed A6 consolidation. Separate explicit stakeholder
  acceptance and closure gates still follow. A6's pre-amendment documentary
  support is not formal QA; original native criteria are deprecated, not PASS,
  and all 21 actual native cells remain optional/deferred `not_run`.
- **PID and scope preservation:** PID table, `pid_ref`/history and old freshness
  records unchanged. `closure-gap-preview-1.md` found a stale compatible reference
  and DONE prerequisites, not formal closure freshness or a performed rebase.
  `KD-ADP-001` remains narrowly accepted OPEN/unfixed; `S4-UX-N01` optional/unfixed;
  GUI DRAFT parked. Frozen runtime and repository-only self-hosting boundary stay.
  Consolidation/handoff context: `acceptance-amendment-consolidation-1.md`/`.json`
  and `acceptance-amendment-W2-W3-handoff-proposal-1.json`.

## Readiness record — committee iteration 3 (2026-12-01)

- Product Owner (`A2`), span `adp-w33-amendment-a2-03`, records actual
  **TO REFINE -> READY** under the original frozen operating pin.
  Authority: Product Coach (`A1`)'s completed Vote consolidation (`W3.2`),
  span `adp-w32-amendment-a1-03`, end event
  `59b96890eaaa466598f950fde4c7b262`; this is not a new vote.
- `vote_record_id`: `adp-readiness-amendment-03`; `vote_iteration_count`: **3**.
  Historical committee iteration 1 and stakeholder-directed iteration 2 above
  remain unchanged; no counters or closed voter spans are reset or reopened.
- Voted PRD SHA256:
  `6fd7a9a7a5e066dd5e01db7b7797e79223cb870224bfa2d8aaf2b92f94baad68`.
  Scope: `documentary-static-synthetic-v2` amendment and the authorized bounded
  DTA-F01 correction definition, not current corrected-code or QA approval.
  Accepted input: `acceptance-amendment-W2-W3-handoff-1.json`.
- Actual `vote_record` (rationales summarized here; full attributable entries
  copied verbatim by A1 into `acceptance-amendment-vote-record-3.json`):

| Member | Vote | Weight | Checklist | Attributed rationale summary |
|---|---|---:|---|---|
| Product Owner (`A2`, PO) | approve | 1 | PASS | Explicitly authorized, testable delivery basis preserves user value, invariants/safety and evidence honesty; bounded OPEN correction is defined, not falsely passed. |
| UX (`A3`, UX) | approve | 1 | PASS | CLI target/consent/preservation and reuse remain explicit; ancestor/delivery wording must disclose limits without native or GUI claims; pending correction is not a claimed fix. |
| Tech Lead (`A4`, TL) | approve | 2 | PASS | Feasible bounded metadata/date-fixture/regression/delivery qualifier, canonical provenance, one fresh delta review and actual amended QA; no broader behavior/dependency change or definition blocker. |

- `weighted_result`: **4/4** (analysis only); `unanimity_result`: **pass**;
  `readiness_decision`: **READY**. `visual_slice=true`; UX is applicable.
  Actual sources: `acceptance-amendment-vote-A2-3.json`,
  `acceptance-amendment-vote-A3-3.json`, `acceptance-amendment-vote-A4-3.json`,
  and A1's `acceptance-amendment-readiness-consolidation-3.md`.
  These operational filenames are under
  `.productcoach/tmp/PRD-product-coach-v4-harness-adapters-01/`.
- **Remaining work:** DTA-F01 stays OPEN/planned, fixed=false/risk_accepted=false.
  The Dec1 bounded-correction decision authorizes exactly one A5 correction and
  one fresh producer-separated A8 delta review; both remain unconsumed.
  A4 receives the W3 -> W4 planning handoff for precise impact-sensitive
  allocation of the already-defined metadata/date/regression/generated-provenance
  and selected delivery-qualifier delta. Rejection or scope growth returns to A1;
  no automatic retry, S5 attempt5 or six-story reimplementation.
- This record supersedes earlier pending-readiness statements only. All six
  original story/integrated approvals and W6 iteration 1 rejection stay intact.
  Proper QA entry, actual independent A6 technical/A2 functional validation and
  applicable CLI UX confirmation/reuse, A6 consolidation, separate explicit
  stakeholder acceptance and later closure remain required. Native proof is
  deprecated **not PASS**; actual discovery and native21 remain optional/deferred
  `not_run`. KD-ADP-001 remains narrowly accepted OPEN/unfixed; S4-UX-N01 optional/
  unfixed; GUI DRAFT parked; self-hosting exception remains repository-local.
- PID table, `pid_ref`/history and prior freshness records are untouched. The
  earlier stale-compatible preview is not formal freshness or a performed rebase.
  No QA transition, PID application, acceptance, DONE, code execution/commit,
  cleanup or refresh occurs here. A4 receiver acknowledgement is still pending;
  handoff proposal: `acceptance-amendment-W3-W4-handoff-proposal-3.json`.

## QA transition — amended iteration 2 (2026-12-01)

- On Product Coach (`A1`)'s actual trigger, Product Owner (`A2`), context
  `ses_dde357871ffe6CsXxlULs5VMSq`, span `adp-w54-amended-qa-a2-02`, records
  **READY -> QA** for Validation (`W6`) iteration **2** on
  `documentary-static-synthetic-v2`. A2 W5.4 execution ordinal is **3**:
  original entry execution 1 and documentary return execution 2 remain closed;
  this does not create QA iteration 3 or reset any previous counter.
- Required A4 completion input is actually complete:
  `DTA-F01-completion-addendum-1.md`/`.json` and `DTA-F01-QA-input-1.json`;
  actual parent span `adp-w54-dta-f01-completion-a4-01`, end event
  `86df2d9cae594ec5b8529658529aed79`. Together with
  `A4-completion-report.md`, these retain TD-ADP-001..012 and TD-DTA-F01-001..003
  rationale for the later Implementation record; new lasting constraints: none.
  Operational filenames here are under
  `.productcoach/tmp/PRD-product-coach-v4-harness-adapters-01/`.
- All seven story gates are approved: the six original effective approvals and
  `integrated-review-1.json` remain intact; actual `S7-review-1.json` and
  `S7-integrated-review-addendum-1.json` approve the bounded current delta.
  Owner: fresh non-producing A8 `ses_dcfe93975ffenNw6PslfFVi0Vl`, separate from
  A5 producer `ses_dcff3858fffeMU7CgyMBLNs4Tq`. Both new gates belong to the same
  one authorized review batch, not another correction/review cycle.
  Sequential work needs no fictional parallel-integration or cleanup execution.
- Readiness iteration 3 and formal W4.6 `rebased` record are retained. The reviewed
  READY PRD SHA256 was
  `57f200617281a4a274b9789427f34d73f39f4c2f02bb2c5cb916330049d6aa87`;
  actual full 538-file reviewed identity:
  `0f3a1b46e5277a896d262fc883623e8d310999e1d37143d2f2a4b6f7e07b7e63`.
  This authorized PRD metadata/transition change is explicitly excluded from the
  subsequent code-continuity comparison; all other 537 reviewed bytes must match.
  `S7-review-1-check-results.json` supplies the exact source/output/manifest ledger;
  unchanged BUILD hash alone does not identify corrected YAML/register/manifests.
- This transition is **not validation**. Actual independent A6 technical, A3
  resulting-README-copy/build confirmation with applicable CLI evidence reuse,
  and A2 functional validation using those actual inputs precede A6 consolidation.
  Revised AC003 and AC004/ADP007 remain mandatory documentary/static/synthetic
  contracts; unchanged AC001/002/005/006 need current owner assessment.
  Original native-proof criteria are deprecated, not PASS; discovery/native21
  remain optional/deferred `not_run`, not mandatory evidence/account blockers.
- DTA-F01 is reconciled by implemented/reviewed correction, but formal closure
  remains pending actual amended QA/disposition. Correction/review counters are
  **1/1 each**; a genuine rejection returns to A1 for explicit disposition, not an
  automatic second fix/review or S5 attempt5. KD-ADP-001 stays narrowly accepted
  OPEN/unfixed; S4-UX-N01 optional/unfixed; GUI DRAFT parked.
- **Retention hold:** retain all temporary/evidence/context/review/plan/progress/
  exchange/transcript/check/decision/telemetry artifacts, including related GUI
  evidence, even at completion/closure, under
  `.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/artifact-retention-hold.md`.
  No purge/delete/cleanup until explicit later stakeholder authorization.
  Durable-decision and closure checks still apply; report cleanup deferred,
  never performed. This is a work-specific instruction, not distributed behavior.
- New inputs: `W6-context-2.md`, `qa-transition-2-status.json` and
  `W6-handoff-proposal-2.json`; attempt 2 materially differs from preserved QA1
  rejection by the authorized/readiness-approved basis and reviewed correction.
  A6 must supply its real receiver acknowledgement; none is fabricated here.
  No tests/builds were repeated, agents launched, criteria/PID changed, QA PASS,
  stakeholder acceptance, DONE, closure commit or runtime refresh claimed.

## Implementation record — accepted delivery (2026-12-02)

Product Owner (`A2`) records the accepted result from Tech Lead (`A4`)'s
`A4-completion-report.md` and `DTA-F01-completion-addendum-1.md`/`.json`, actual
review/QA evidence and A1's final acceptance. Bare evidence filenames in this
record resolve under `.productcoach/tmp/PRD-product-coach-v4-harness-adapters-01/`.
Historical completion reports' pending/native-blocker wording remains history,
superseded prospectively by the amendment, actual reviews/QA and acceptance;
no failed result is rewritten.

### Stories and review gates

| Story | Delivered result | Effective independent A8 gate |
|---|---|---|
| S1 | Dated official capability/model data, readiness rejection of unverified data, security/fallback dimensions and bounded canonical-layout recognition. | `S1-review-3.json` |
| S2 | Deterministic canonical build/check, manifests, private resource packaging and entrypoint relocation, complete prepare-before-publish and shared roster ownership. | `S2-review-4-risk-disposition.json`; original review4 rejection/16 failures retained, KD-ADP-001 accepted only in its narrow recorded scope. |
| S3 | One public skill/eight thin native roles per CLI, model projection/selected-harness context, relocated usable resources and byte-exact optional Codex UI metadata. | `S3-review-1.json` |
| S4 | Default-dry-run installer and CLI/help with explicit target/scope, whole-plan preflight, explicit conflict consent/default No, cancellation, preservation and honest recovery. | `S4-review-1.json`; actual A3 QA2 CLI confirmation is separate. |
| S5 | Fixed S1..S7 conformance contracts for all3 projections, supplied-evidence validation/reporting and canonical gate/owner/order/mode/raw/persistence/limitation negatives. | `S5-review-4.json`; prior rejections/counters retained, no attempt5. |
| S6 | Package the accepted canonical delivery/review-memory/scope resources and `delivery.py`, repair integration inventory and regenerate coherent outputs without loosening private admission. | `S6-review-1.json` |
| S7 | Bounded filesystem-root discovery/date regression, necessary deterministic date fixtures, canonical capability register/all3 provenance and maintained delivery-basis/ancestor-limit copy. | `S7-review-1.json` plus `S7-integrated-review-addendum-1.json`, one authorized fresh review batch. |

Original integrated approval: `integrated-review-1.json`. The fresh
producer-separated S7 review/bounded integrated extension covers the changed
bytes, not a claim that the original review assessed future provenance. All
seven story gates are approved; sequential implementation required no fictional
parallel merge/worktree cleanup or A4 integration execution.

### Technical decisions and rationale

| Decision | Accepted implemented choice and rationale |
|---|---|
| TD-ADP-001 | Validate official capability/model links and dates before projection; unknown cells block readiness and partial capabilities disclose lost guarantees rather than assume support. |
| TD-ADP-002 | One public skill with private support, internal `SKILL.md` to `instructions.md` relocation and thin native wrappers avoids prompt forks and accidental nested discovery. |
| TD-ADP-003 | Minimal verified native fields and owner-resolved model preferences/fallbacks, without provider/security grants; account availability and product go-ahead remain separate. |
| TD-ADP-004 | Source-first deterministic build/check/provenance and non-destructive default-dry-run installation detect drift and preserve user files. Per-file atomic replacement is not a crash-proof multi-directory transaction. |
| TD-ADP-005 | Fixed contracts and supplied-native-evidence validators, not a second harness runtime. Required delivery executes21 synthetic contracts; the approved amendment deprecates mandatory native collection, never its incomplete/not_run truth or canonical mismatch rejection. |
| TD-ADP-006 | Narrow Codex-native-path layout recognition preserves canonical/legacy/lookalike/other-term denial; whole-token checks prevent fragment masking. |
| TD-ADP-007 | Shared original roster selection and compatible helper interfaces with complete prepare-before-publish keep derived INDEX/output from becoming authoritative source. |
| TD-ADP-008 | Recognize complete Markdown/URI spans before exact relocation, using a bounded deterministic scanner without new dependencies; retain positive/negative replays. |
| TD-ADP-009 | Explicit narrow KD-ADP-001 stakeholder risk acceptance with durable known-defect evidence preserves factual failures. It is not a fix, native limitation or general reference/gate waiver. |
| TD-ADP-010 | Byte-exact validated Codex UI metadata and installed selected-harness context preserve root/mode/channel/security/model guidance after relocation. |
| TD-ADP-011 | Reuse installer ABI, fresh verification and explicit target-as-home with whole-scope consent/preflight; no implicit global home/config/model globalization. |
| TD-ADP-012 | Explicitly add `core/delivery.md`, `core/schemas/review_memory.v1.yaml`, `core/schemas/scope_change.v1.yaml` and `tools/delivery.py`, extend build regressions and regenerate. No recursive private admission, duplicate canonical semantics or operating-pin migration. |
| TD-DTA-F01-001 | Retain actual O1 Nov30 official-document attribution and keyed deterministic date/future negatives; no fake fetch, backdating, blanket redating or broadened runtime behavior. |
| TD-DTA-F01-002 | Preserve data/derived ownership: qualify maintained README and canonically regenerate capability register/all3 provenance without builder/runtime edits. |
| TD-DTA-F01-003 | One sequential seven-path correction and one fresh producer-separated review batch preserve six original gates, bounded integrated coverage and loop history; no automatic retry. |

**Lasting new constraints proposed for project standards: NONE.** Existing
61 effective rules and agreed contracts remain; no pending standards approval,
new project/global behavior memory, configuration change or third-party dependency.
These decisions/rationales are durable in this record even though all supporting
artifacts are retained under the work-local hold.

### Verified behavior and attributable tests

Actual final report: `W6-validation-report-2.json`/`.md`, consolidated **PASS**:
technical6/6 (`W6-technical-validation-2.*`), functional6/6
(`W6-functional-validation-2.*`), applicable A3 `ui-validated-for-qa`,
zero blockers (`W6-UX-review-2.*`, `W6-UX-evidence-meta-2.json`).

| Acceptance | Verified behavior and test trace |
|---|---|
| AC001 | All72 dated official capability cells/no unverified values; `tests/adapters/test_capabilities.py`, corrected O1/Nov30 discovery source/register and S7 old-boundary/date counterfactuals/date negatives. |
| AC002 | Current canonical build-all/check twice and fresh293 render/check; `tests/adapters/test_build.py` drift/provenance/prepare-before-publish negatives; current three manifests, not BUILD alone. |
| Replacement AC003 | Sourced formats/fields/project-user paths, one public entry/eight roles per CLI, full95/95/96 usable payload inventories/provenance; `test_projections.py` and `test_install.py` owned-fixture placement/consent/cancel/unsafe-input/preservation, actual current A3 copy/build confirmation. |
| Replacement AC004 / ADP007 | All21 synthetic harness/scenario contracts and canonical owner/order/gate/mode/persistence/raw-evidence/limitation negatives; `tests/conformance/`, `S6-review-1-check-contracts.txt` and `W6-technical-1-check-conformance.txt`, identity-qualified by current QA2. |
| AC005 | All53 partial/absent dimensions have reason/fallback/lost guarantee, current generated register and exact applicable limitation citation enforcement; capability/projection/conformance tests. |
| AC006 | Concrete listed A5 choice validates/projects per harness without rewriting config, offered models match mappings, unlisted value rejects with its key path; `test_projections.py:198-224`, roster/kick-off owner regressions. |

Evidence attribution: S6 A5/A8 actual full453 and focused67, prior A6 conformance81
and S6 A8 synthetic21; current S7 A5 affected84/build-check twice, S7 A8 independent17
capability tests/2 integration-negative tests/layout3027/fresh render, and QA2 A6
42 controls/7 selected tests/2 counterfactuals/fresh293/current provenance.
Counts overlap and are **not additive**. No full453/current-suite/native test
was rerun for documentary closure. QA2 binds current537 non-PRD identity
`0630bf4e828f25aec433e3a78a4e36e256ecea7b1cc7d7877687104b8f9dee4c`;
the accepted QA PRD digest was
`cbfdc43855b69d9b8113b9deb3fca12ca14fbe67343c13e30e9b282ba549af84`.
The closure's authorized PID/PRD edits explicitly differ from those QA bytes,
not new code under test. Preservation receipts retain before/after/minimal diffs.

Original QA1 remains **rejected4/6** under its then-mandatory native-proof basis,
with AC003/004 failures preserved. The amendment, actual readiness3, reviewed
correction and current QA2 are material prospective changes, not a native PASS
or retrospective repair of earlier reports/full-suite failures.

### Compatibility, findings and limits

- DTA-F01 **RESOLVED_VERIFIED** by S7 review, actual technical/UX/functional QA2
  and consolidation; durable A1 record:
  `.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/DTA-F01-verified-resolution.md`.
  Correct filesystem-root search with real Nov30 attribution and explicit
  non-isolation/native-not_run copy is verified documentary correction, not
  risk-waived or a reproduced/verified native runtime failure. Earlier OPEN records stay.
- KD-ADP-001 **OPEN, accepted nonblocking, unfixed** only for the recorded
  scheme-relative bare/angle/code external-URL internal-looking suffix rewrite.
  Original S2 review4 rejection/16 failed assertions retained; authority in
  `KD-ADP-001-accepted.md`, `S2-review-4-risk-disposition.json` and
  `docs/engineering/known-defects.md`. No broader reference/security/gate waiver.
- S4-UX-N01 remains minor/optional/unfixed simulated-home help wording
  (`S4-UX-disposition.md`). No polish scope was added.
- Original native obligations **deprecated, not PASS**; actual discovery on all3
  and native21 remain optional/deferred `not_run`. Synthetic S5 is not a real host
  refusal; synthetic context/worktree/closure records are not observed native
  actions. No native or GUI interoperability/equivalence is established.
- Retained274-file apply/PTY captures are not new286-file apply observations.
  Current286 help/dry-run and unchanged interaction-code/payload continuity support
  qualified A3 reuse. Narrow-terminal/assistive-technology/contrast/focus checks
  remain unperformed; standalone PRESERVE/interruption captures remain indirect
  source/assertion/test support. No accessibility certification.
- Rolling dated documentation/model preferences do not prove installed-client
  compatibility, actual model effort, account/catalog entitlement or quota facts.
  Prompt scopes/fallbacks grant no OS isolation, provider/permission/MCP controls.
- Existing public APIs/CLI/model precedence and source ownership remain; stdlib
  only, no dependency/API/security/model migration. Explicit target and consumer
  config ownership remain. No actual user/global installation was performed.
- GUI integration remains its separate parked incomplete DRAFT, outside this
  initial delivery. Consumer-project extension provisioning is not implied.
  Repository-local frozen-toolset/self-hosting arrangements are not distributed
  consumer requirements or official releases.

## Closure record — explicit acceptance (2026-12-02)

- Closure verification **PASS**: actual consolidated QA2 and all required review
  gates are consistent with explicit stakeholder acceptance, actual fresh closure
  check and nine applied PID operations. Product Owner (`A2`), span
  `adp-w73-closure-a2-01`, parent `adp-w72-closure-a2-01`, records **QA -> DONE**.
- Acceptance: actual native-UI decision recorded by A1 at
  `2026-12-02T09:45:13.277640+00:00`, not inferred from a reminder.
  Authority: `.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/final-acceptance-documentary-v2.md`;
  acceptance event `822b4d479da44b6582fc34b83f008cf9`, W7.1 end
  `45cc3739da0047d69b69864a79b46523`. `acceptance_basis=explicit`.
- Actual closure freshness is **fresh** against PID
  `b9661e66234e65fea3c7470a7b1d50725bba8aa5`; prior refs/history remain unchanged.
  Initial helper status9 pending; after application9 applied,0 pending/unknown.
  No operation was applied twice. Final section locators below are not invented
  requirement IDs; no provisional/new requirement ID was introduced.

| Index | Operation | Target / final ID or section locator | Status |
|---|---|---|---|
| 1 | MODIFY | Executive summary / portability sentence (section text; no requirement ID) | applied |
| 2 | MODIFY | `P-09` (existing ID retained) | applied |
| 3 | MODIFY | `UC-008` (existing ID retained) | applied |
| 4 | MODIFY | Harness portability / gates (section text; no requirement ID) | applied |
| 5 | MODIFY | Harness portability / degradation (section text; no requirement ID) | applied |
| 6 | ADD | Harness portability / capability matrix extension (section text; no new requirement ID) | applied |
| 7 | MODIFY | `NFR-001` (existing ID retained) | applied |
| 8 | MODIFY | `NFR-005` (existing ID retained) | applied |
| 9 | MODIFY | `R-002` (existing ID retained) | applied |

- Exact per-operation before/after/final locators/counts/minimal PID diff:
  `W7-closure-pid-apply-1.json`; original/final helper receipts:
  `W7-closure-pid-status-before-1.json`, `W7-closure-pid-status-after-1.json`.
  The normative PID update does not assert observed native proof.
- PID `baseline: accepted`: all seven other members of the PID's explicit initial
  eight-PRD breakdown are already DONE; this closes the remaining eighth. Declared
  extra increment/audit dependencies are DONE. Separate GUI/export DRAFTs are not
  members of that breakdown and are untouched. Per-member closure evidence is in
  `W7-closure-freshness-1.json`; no unrelated accepted PID content was replaced.
- `qa_validation_mode=documentary-static-synthetic-with-CLI-evidence-reuse`;
  `e2e_validation_status=not_run` (not authorized);
  `manual_validation_owner=A6 technical/consolidation, A2 functional, A3 applicable CLI; A1 coordinates`.
- S6-AC2 review/QA, explicit acceptance and this freshness/PID/Implementation
  record/DONE documentary closure are now evidenced under the prospective amended
  basis. No native verification or completed W7.4 cleanup is inferred.
- Exactly one documentation-only closure commit is authorized, **exclusively**
  `docs/product/v4/PID.md` and this original PRD. Its actual commit ID and exact
  paths belong to `W7-closure-commit-1.json`/`W7-closure-status-1.json`, not a
  self-referential post-commit edit of this closed document. Preserve unrelated
  working bytes/index entries and recheck latest PID commit before committing.
  No implementation-code commit/push/merge/reset/rebase is authorized here.
  Prior S1..S4 user WIP commits remain history; remaining implementation changes
  stay uncommitted for A1 to report/offer separately.
- **Retention hold: ALL artifacts retained even after DONE; cleanup DEFERRED**
  until explicit later stakeholder consent. Preserve temporary/evidence/context/
  review/plan/progress/exchanges/transcript/check/decision/telemetry and related
  GUI artifacts; no purge, delete, archive move or historical overwrite.
  Authority: `.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/artifact-retention-hold.md`.
  This work-local exception does not change generic product cleanup behavior.
- A1 still owns W7.4 durable-decision check, PID/closure presentation, reporting
  uncommitted code and any separately authorized code-commit offer, and the
  repository-only local-runtime refresh **disposition**. Those acts are not
  performed or automatically approved by this closure; no refresh/global install.
  All source WIP, settings, frozen release and pin remain unchanged.

## Token cost table
- `status`: `unavailable` (native usage not exposed; no counts invented)
- `work_id`: `PRD-product-coach-v4-harness-adapters-01`
