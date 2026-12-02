# PRD - Product Coach v4 GUI Integration (01)

## Metadata
- id: `PRD-product-coach-v4-gui-integration-01`
- slug: `product-coach-v4-gui-integration`
- sequence: `01`
- state: `DRAFT`
- owner: `product-coach`
- date: `2026-11-30`
- disposition: `parked / deferred until explicit stakeholder resumption`
- definition_status: `intentionally incomplete; conversation capture only`
- scope_freeze_status: `draft`, not frozen
- pid_ref: `docs/product/v4/PID.md@b9661e66234e65fea3c7470a7b1d50725bba8aa5`
- pid_ref_history: []
- coverage_delta: `TBD` — no coverage claimed
- depends_on: `TBD` — intended reuse of the original harness-adapters base; formal dependency and closure sequencing not decided
- related_work: `PRD-product-coach-v4-harness-adapters-01`
- visual_slice: `true` — GUI setup/use; diagnosis and acceptance definition deferred
- ui_review_pack_ref: `TBD` — no GUI UX review performed or approved
- post_implementation_review_required: `true`
- implementation: not authorized; no implementation/readiness plan or estimate

## Capture status and priority

The stakeholder authorized **only an incomplete parked DRAFT** retaining the
GUI discussion for later definition. This is not a completed brief, a passed
Intake & Discovery (`W1`) gate, a readiness decision, frozen scope or approval
to implement/test. No solution is selected here; open points remain open by
request rather than being filled with assumptions.

Priority remains finishing `PRD-product-coach-v4-harness-adapters-01` at its
**original scope**. GUI-specific work is recorded separately and is not added
to that PRD's completion obligations. Its six story approvals, integrated
code-review approval, actual W6 rejection and failed/native evidence remain
unchanged. Recording this draft neither waives its existing native acceptance
criteria nor resets or reopens those code gates.

GUI implementation/testing remains deferred. The stakeholder separately
authorized resumption of **original-scope native testing only**, recorded in
`.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/original-native-tests-resumed.md`.
Product Coach (`A1`) coordinates that separate thread under its existing limits;
this capture does not execute or expand that authorization.

## Summary and intended outcome

Enable use of Product Coach's own complete package through exactly these
requested graphical clients:

- **Codex Desktop**
- **OpenCode Desktop**
- **GitHub Copilot in IntelliJ** — not VS Code or an unspecified IDE substitute

The intended user outcome is to install, update and activate Product Coach
without manually copying/configuring individual skills, agents, workflows,
helpers and supporting package resources, then develop the consumer's digital
product under its rules.

Use each client's genuine native capabilities as far as supported, including
delegation/subagents and worktree/session facilities. Native mechanisms and
optional features need not be identical across clients; **feature parity is not
the objective**. Preserve required process gates, invariants, independent-role
guarantees where achieved, explicit consent and truthful declared limitations.
No profile or instruction can manufacture a missing native capability.

## Context and reusable base

The original adapters work supplies a reusable deterministic generator, thin
native projections, private canonical resources, safe default-dry-run installer,
model/configuration owners and conformance evidence validators. Reuse is intended;
discarding the approved implementation or duplicating prompts is not justified
by the discussion.

The existing installer already handles a complete selected manifest payload
without file-by-file copying. That does not establish complete GUI onboarding,
activation, safe update/reopen behavior or new-worktree/session availability.
Its current freshness check uses canonical sources; standalone dist-only
installation is not an established capability.

Installation mechanism and everyday execution surface are distinct: a CLI
bootstrap might install files later consumed by a GUI. Whether that is an
acceptable setup experience is **TBD**, not a selected solution. “No manual
component copying” is not consent to silent global writes, credentials/settings
changes or zero-confirmation installation.

Current approved CLI tests and formal CLI UX review do **not** prove GUI
discovery, native delegation, GUI UX or GUI-origin conformance. Original
AC-ADP-003/004 remain unproven and the 21 actual native cases were `not_run`
in the retained W6 result; no GUI success or new runtime defect is inferred.

## Scope intent retained, not a completed definition

### Package-only boundary

Installation/update/activation concerns **Product Coach's own supported package**:
its shipped skills, role definitions, workflow instructions, executable helpers
and supporting resources. Custom skills, agents or tools developed inside a
consumer project belong to that project. Their creation, discovery, publication,
provisioning and lifecycle are outside this request.

Workflows and skills provide instructions. Selecting a custom-agent profile is
not the same as launching a fresh-context delegated subagent. Copying Python
helpers is not registering native tools, GUI commands, a plugin or an MCP
service. Actual helper execution/access, native registration if genuinely needed,
model selection and parent/child behavior require later client-specific design
and evidence.

### Exclusions and non-assumptions

- No assumed three bespoke GUI plugins, MCP servers, typed wrapper per helper,
  new orchestration daemon, marketplace, background updater or watcher.
- No inferred application/Python/dependency installation, provider/authentication
  change, permission grant, sandbox bypass or consumer-extension management.
- No assumed project/user installation scope or setup UX for this GUI work.
  The original project-default/user-option decision is not silently changed;
  applicability to each selected GUI/backend remains to be defined.
- No GUI/browser automation, native/model/client calls, installs or test consent
  follows from this draft. Future validation method and cost consent are TBD.

### Self-development is not consumer behavior

Using Product Coach to develop itself is an intentional **repository-local
working/testing exception**, not the normal consumer workflow. Keep the product
being developed, the frozen installed toolset operating on this repository and
the consumer project's own artifacts distinct.

Consumers must not develop Product Coach or reproduce this repository's setup
to use it. Do not distribute its local bootstrap, pins, frozen snapshots or
self-hosting machinery. Local workarounds/test arrangements do not become
general requirements merely because they are useful here; any general change
needs consumer justification and the normal definition/review/acceptance gates.

## Seven documented gaps to revisit

These are retained discussion/assessment findings, **not accepted implementation
requirements or new acceptance criteria**.

1. **Exact client/surface support.** Supported app/plugin versions and session
   backends are unknown. Codex Desktop must not be silently renamed to the
   ChatGPT desktop app because current official pages redirect or describe a
   related surface. OpenCode Desktop/server version and project Location matter.
   IntelliJ's selected Copilot session may use embedded CLI or another backend;
   documentation of embedded CLI does not establish every IntelliJ chat's behavior.

2. **Complete setup, activation and updates.** Define the acceptable guided setup
   action, prerequisites/inventory, project/user scope, conflict consent,
   activation/reload, safe update/failure recovery and availability after reopen
   or in a new worktree. Existing safe copying is a reusable prerequisite, not
   evidence those GUI lifecycle outcomes already work. Do not prescribe a restart
   or a new GUI-specific file format without client-specific evidence.

3. **Actual delegation, context and models.** Separate installed profile, selected
   session agent, actual independent child, history isolation, parallel capacity
   and observed model/effort. Use genuinely exposed native children where
   supported; record unavailable guarantees/fallbacks without inventing
   independence or weakening gates. Session model and agent preference may differ.

4. **Native worktree/session policy compatibility.** Current canonical parallel
   Git policy uses named `pc/<work-id>/base` and story branches, temporary-index
   snapshots of dirty main trees, local story commits, patch integration preserving
   main HEAD/index, and cleanup only of owned worktrees/branches. Documented Codex
   managed worktrees may instead start detached, associate chat/code through
   Handoff and have app-owned retention/cleanup. OpenCode documents native
   worktree creation/removal and session move with returned directories/strategy
   ownership. These contracts cannot simply be declared equivalent. Later design
   must reconcile dirty-main/index preservation, review/integration evidence,
   session/root association, setup/evidence availability and ownership-safe
   cleanup. Native-first mapping versus explicit Git fallback is undecided.
   Ignored setup files do not automatically travel to a new checkout; distinguish
   actual consumer tracking/setup policy from this repository's ignored local
   operating state. No broad secret/config copying or local snapshot export.
   No failed native operation or data-loss incident was reproduced.

5. **Helpers versus native tools.** The package-only boundary is resolved, but
   helper prerequisites/access from each GUI are not. Existing permitted shell
   execution may suffice; typed native registration/plugin/MCP integration is
   an optional design question requiring justification, not an assumed deliverable
   or permission. A distribution manifest name alone does not create a loadable
   native plugin.

6. **Native questions, modes, consent and GUI UX.** Establish actual widgets/tool
   exposure, activation, cancellation/rejection, plan consent, model picker and
   permission behavior in the chosen GUI/backend. Keep product go-ahead distinct
   from tool permission; do not infer a sandbox from a profile or fabricate
   mode/model fulfillment. GUI UX diagnosis/review is pending, never `n/a`.

7. **GUI-origin acceptance and lifecycle evidence.** Define observations tied to
   the selected GUI/version/backend/project/build and actual discovery, execution,
   child context, worktree, handoff and gate artifacts. Retain update/reopen/
   new-worktree, preservation/conflict and missing-capability cases for later
   definition. Reuse existing validators where appropriate; any changes require
   later allocation. CLI process traces may supplement evidence but cannot be
   relabelled as GUI observations or a GUI acceptance pass.

## Use cases, requirements and acceptance criteria

**TBD — deliberately not defined now.** Intended actors are consumers setting
up/using Product Coach and process owners relying on its gates. Detailed
scenarios, measurable outcomes, requirement IDs and GUI acceptance criteria
remain for stakeholder resumption. No new IDs, test cases, story/hour estimates
or accepted coverage targets are assigned by this capture.

## Open questions and risks

- Exact Codex Desktop/OpenCode Desktop builds, OpenCode server/Location and
  IntelliJ/Copilot plugin version/account-policy/session backend.
- Acceptable setup action/UX and intended scope; activation/reload/update
  expectations and package prerequisites.
- Integration design and native worktree/session ownership/compatibility.
- Whether ordinary native helper execution meets the intended UX, or any
  separately justified registration is needed.
- GUI UX diagnosis, acceptance criteria, test procedure/manual-versus-automated
  evidence, permissions, account access and possible cost consent.
- Living documentation is not installed-client proof. The earlier assessment
  retained a JetBrains skills preview/version matrix versus general-availability
  changelog discrepancy; do not guess a minimum version from it.

These unknowns prevent readiness or implementation commitment, not preservation
of the discussion in this incomplete draft. No immediate clarification round,
research, preflight or testing is requested.

## Dependencies and relationship to original work

Intended to **build on/reuse** `PRD-product-coach-v4-harness-adapters-01`, with
separate future GUI definition and acceptance. Whether formal dependency
sequencing requires its closure is TBD; no absolute closed-dependency rule is
invented. The original PRD retains priority and its original acceptance scope.

Preserve its approved stories/integrated review, W6 evidence_missing rejection,
OPEN accepted-nonblocking/unfixed KD-ADP-001 and optional unfixed S4-UX-N01.
They are not reset, repaired or broadly waived here. New GUI claims are not
lumped into original completion; this document does not amend that PRD.

## PID changes

**TBD — pending proper definition.** No ADD/MODIFY/REMOVE operations or complete
delta are proposed, and this is not a declaration of `PID changes: none`.
The current PID pin records context only; the READY PID is unchanged.

Potential trace context: Harness portability, UC-008, FR-027, FR-042/044,
NFR-001/005/006 and DD-010. Exact affected items, quoted before/after text and
coverage_delta must be assessed when resumed; no coverage is claimed now.

## Readiness and UX record

Not held. No votes, weighted/unanimity result, W1 completeness, scope freeze,
UI-ready verdict or `TO REFINE`/`READY` transition is claimed. GUI visual evidence,
diagnosis/review pack and visual criteria remain TBD before solutioning/readiness.
The prior CLI UX result is not substituted.

## Freshness check record

Capture pin only: last PID commit read with git was
`b9661e66234e65fea3c7470a7b1d50725bba8aa5`; working PID matched that committed
file and had no uncommitted changes. No pre-implementation or closure freshness
verdict, rebase or PID application was performed.

## Implementation record

Not started for this GUI change. No architecture, story plan, effort estimate,
new dependency decision, implementation authorization or GUI validation result.
Previously implemented adapter components are reusable inputs, not completion
of this draft.

## Closure record

Not applicable at capture: no acceptance, DONE, commit, publication or refresh.

## References and evidence status

Source brief: stakeholder-authorized draft capture, collected by Product Coach
(`A1`), 2026-11-30. The material points are retained above so the draft does not
depend solely on temporary conversation links.

Operational provenance:
- `.productcoach/exchanges/PRD-product-coach-v4-gui-integration-01/draft-capture-brief.md`
- Original-work `gui-integration-scope-brief.md` and
  `gui-integration-gap-assessment-1.md` under
  `.productcoach/tmp/PRD-product-coach-v4-harness-adapters-01/`.

Official sources previously inspected in that documentary assessment on
2026-11-30, retained for later verification — **not tested GUI guarantees**:
- OpenCode V2: [agents](https://opencode.ai/docs/agents),
  [skills](https://opencode.ai/docs/skills),
  [tools/sessions/worktrees](https://opencode.ai/docs/tools),
  [API](https://opencode.ai/docs/api).
- OpenAI: [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents.md),
  [worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees.md),
  [skills/plugins](https://learn.chatgpt.com/docs/skills-and-plugins.md).
  These pages' current desktop naming does not establish compatibility with the
  specifically requested Codex Desktop version.
- GitHub: [custom agents in IDEs, JetBrains section](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/use-custom-agents),
  [feature matrix](https://docs.github.com/en/copilot/reference/copilot-feature-matrix),
  [2026-06-02 JetBrains embedded-CLI announcement](https://github.blog/changelog/2026-06-02-introducing-copilot-cli-and-agentic-capabilities-enhancements-in-jetbrains-ides/).
  Backend/version/preview-policy differences remain unresolved.
