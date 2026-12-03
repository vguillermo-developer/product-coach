# Runtime adapter context — opencode

Generated from verified adapter data. Static documentation evidence is not live native conformance.

## Root and progressive loading

The ProductCoach root is the absolute directory of the loaded public product-coach SKILL.md. Keep the real project root separate. Pass both roots and the work id in every role context pack. If the resolved ProductCoach root is missing, stop and escalate through A1; never guess another installation. Read only the current canonical role, its loads, the selected workflow step and needed private instructions.md.

## Canonical intent and interaction mapping

- ask: conversational intent, no product/code/configuration edits; use the available conversation channel.
- plan: analysis/review intent, no product/code edits. Native planning surfaces and switch limits are below.
- agent(write_scope): execute only the authorized canonical scope; native agent placement is not a security grant.
- With no exposed programmatic switch, keep current native mode and apply required_mode intent. Record detected actual mode only when observable, never invent mode_switch=switched.
- Only A1 interacts with the stakeholder. For short/closed questions prefer the actually exposed native question UI (interaction_channel=native_ui); for open/long conversations use ask when available; otherwise use plain text (text). Native tool names and exposure limits are in the verified cells below.
- Plan approval uses an available native UI or explicit yes/no. Record product go-ahead separately; a native permission approval never substitutes for it. Never activate automatic/autopilot execution.

## Execution and preserved controls

Native model fields are preferences, not entitlements or mandatory policies. Keep model_requested and model_actual separate; if unavailable use an available fresh generic child with the canonical role pack or sequential separate role packs. Never change provider/authentication or user configuration to fulfill a preference. A8/A7 require fresh non-producing context: if unavailable record independence=not_achieved per step. A1 reports relevant limitations/lost guarantees once per session; gates still apply.

No adapter grants permissions, tool allowlists, sandbox exceptions, credentials, dependencies or MCP connections. Honor existing user controls. Stop a blocked action, record permission_blocked and escalate without another tool/path bypass. Carry denied operational writes as pending events. Native token readouts need actual actor/step attribution; otherwise usage is unavailable, never fabricated from shared aggregates.

## Verified native mappings and limitations

### available_models — partial

models.yaml selects three verified github-copilot model/variant selectors; providers, models and variants are project-specific.

- limitation.fallback: Use a currently available model without changing providers/auth; preserve requested versus actual telemetry.
- limitation.lost_guarantee: Concrete default model availability is not universal.
- limitation.reason: Inventory and credentials/configuration are location-scoped; models can be unavailable at installation target.
- evidence.docs: https://opencode.ai/docs/models#select (verified 2026-11-20) — /models includes only enabled models with an available provider; the observed catalog lists active GPT-6.1 Sol with high/medium variants and GPT-6 Luna with high, as explicitly selected for this project's default profile. This is not a promise for other projects/accounts.
- evidence.variants: https://opencode.ai/docs/models#variants (verified 2026-11-20) — provider/model#variant selects a catalog variant; unknown variants fail resolution, so the map uses only observed offered variants.

### fresh_context — supported

Newly launched subagents run with fresh context in separate child sessions; continuing a child reuses its history.

- evidence.docs: https://opencode.ai/docs/agents#modes (verified 2026-11-20) — Subagents explicitly run with fresh context in their own child sessions; use a new child, not a producer child, for independent A8/A7 work.

### mode_switch — partial

Selecting primary agents is supported; session-selected model remains separate from the agent's configured preference.

- limitation.fallback: Apply required_mode intent without changing grants; report detected actual mode and no native switch when unavailable.
- limitation.lost_guarantee: Autonomous native mode transitions are conditional; model change is not implied by primary-agent selection.
- limitation.reason: Native profile selection is not a documented automatic canonical mode transition in every exposed tool catalog.
- evidence.docs: https://opencode.ai/docs/agents#selection (verified 2026-11-20) — Sessions select a primary-capable agent; default_agent changes do not replace an existing selected agent. Model section states selecting an agent by ID does not change session model.

### mode_write_restrictions — partial

Built-in Plan denies edits except ~/.opencode/plan; shell is permission-controlled and retains host authority.

- limitation.fallback: Respect actual policy; carry denied telemetry/handoffs as pending events; never grant edit/shell exceptions or bypass through shell.
- limitation.lost_guarantee: Neither universal operational-write access nor complete read-only confinement is guaranteed.
- limitation.reason: Native plan-file allowance does not authorize .productcoach operational writes; an allowed shell is not a read-only OS sandbox.
- evidence.docs: https://opencode.ai/docs/permissions#defaults (verified 2026-11-20) — Plan denies edit except native plan files; base policy allows tools except sensitive .env reads. Directory inference for shell is best-effort.

### native_modes — partial

Built-in build/plan/explore are native profiles; primary/subagent/all describes placement, not canonical ask/plan/agent intent.

- limitation.fallback: Use primary for A1 and fresh subagent roles; follow canonical required_mode/write_scope inside user-controlled permissions.
- limitation.lost_guarantee: A custom plan-intent role is not automatically read-only at the OS or tool-policy level.
- limitation.reason: Custom mode selects primary/child placement and does not automatically inherit built-in Plan security policy.
- evidence.docs: https://opencode.ai/docs/agents#built-ins (verified 2026-11-20) — Plan explores without editing normal files but permits native plan files and permission-controlled shell; build is coding and explore is read-heavy.

### parallel_subagents — partial

Background child sessions allow concurrency; nesting and permission controls limit launches.

- limitation.fallback: Use sequential authorized launches or sequential role packs when no child launch is available.
- limitation.lost_guarantee: Parallel throughput is conditional; a shared-context review fallback loses independence.
- limitation.reason: Configured permissions, nesting depth and available models can prevent a requested launch.
- evidence.docs: https://opencode.ai/docs/tools#subagent (verified 2026-11-20) — Every subagent runs in the background, default nesting depth is one, and launches require permission for the selected agent ID.

### per_agent_models — partial

Subagent model uses provider/model or inherits parent; selecting a primary agent does not change the session's model.

- limitation.fallback: Resolve through the existing model resolver; retain requested/actual identity and use an available generic fresh child or current session model.
- limitation.lost_guarantee: Primary-agent preference alone cannot guarantee effective session model selection.
- limitation.reason: Configured model preferences apply differently to primary sessions and child agents and depend on catalog availability.
- evidence.docs: https://opencode.ai/docs/agents#model (verified 2026-11-20) — Subagents use configured model or inherit; sessions store selected model separately and primary agent ID selection leaves it unchanged.

### per_agent_permissions — partial

Ordered per-agent permissions are native tool-policy controls, not an OS sandbox or a subset of parent authority.

- limitation.fallback: Emit no permissions; preserve user policy and canonical intent; stop and escalate blocked actions without bypass.
- limitation.lost_guarantee: Canonical per-role write scope is not an OS-enforced boundary.
- limitation.reason: Per-agent configuration can refine tool checks, but allowed shell commands retain filesystem/process/network authority.
- evidence.docs: https://opencode.ai/docs/permissions#agents (verified 2026-11-20) — Agent rules append after global rules; a custom subagent uses its own permissions, not a subset of its parent's. Shell has host user authority.

### plan_approval_ui — partial

Generic native question/forms support explicit yes/no plan approval via native_ui, separately from permissions and the recorded product decision.

- limitation.fallback: A1 asks explicit plan yes/no with question and interaction_channel=native_ui when permitted; otherwise use plain text. Separately record stakeholder_decision=go_ahead; tool approval never replaces this product decision.
- limitation.lost_guarantee: No guaranteed dedicated plan transition or universal interactive form availability; the product implementation gate remains mandatory.
- limitation.reason: The positively verified path is a generic permission/client-dependent form, not an assumed purpose-built mode-transition widget; no dedicated tool existence or absence is claimed.
- evidence.docs: https://opencode.ai/docs/tools#question (verified 2026-11-20) — question presents interactive choices and a free-form answer; it requires client support and dismissal cancels it. A1 can present explicit plan yes/no approval as a native question.
- evidence.form: https://opencode.ai/docs/openapi.json#/components/schemas/Form.BooleanField (verified 2026-11-20) — Official V2 schema defines native boolean form fields and session form creation/reply. A4 observed native-question plan go-ahead in this work item; not evidence of a dedicated plan-exit tool.
- evidence.permission: https://opencode.ai/docs/permissions#actions (verified 2026-11-20) — question is a permission action on resource *; existing policy and client support determine whether the UI can be used, not product authorization.

### question_ui — partial

question pauses execution for choices and free-form answers; interactive client support and permission are required.

- limitation.fallback: Only A1 uses stakeholder UI; ask in plain text if question is unavailable, denied or dismissed.
- limitation.lost_guarantee: Structured interactive questions are not unconditional.
- limitation.reason: Tool exposure/client capabilities vary; shipped general/explore subagent permissions do not permit all question use.
- evidence.docs: https://opencode.ai/docs/tools#question (verified 2026-11-20) — A client must support the interactive form; dismissing cancels the question; question uses its own permission action.

### real_subagents — supported

subagent starts a configured child session and reports asynchronously to the parent.

- evidence.docs: https://opencode.ai/docs/tools#subagent (verified 2026-11-20) — subagent takes agent ID, description and complete prompt; returns sessionID immediately and parent receives reports when child goes idle.

### security_command_execution — partial

Shell rules and scanner errors can block execution; allowed shell runs with the host user's authority.

- limitation.fallback: Honor existing policy; stop/escalate blocks; no adapter shell allowlist or grants.
- limitation.lost_guarantee: No OS-enforced containment of allowed shell command effects.
- limitation.reason: An allowed process is not confined by canonical story boundaries or directory inference.
- security.boundary: Scanner and command permission checks, not an OS process sandbox.
- security.conditions: Effective ordered policy and saved approvals; base defaults allow tools, later denials/policies can constrain them.
- security.enforcement: tool_policy
- evidence.docs: https://opencode.ai/docs/permissions#directories (verified 2026-11-20) — Shell has host filesystem/process/network authority; command-directory inference is best-effort. Scanner rejects syntax it cannot safely analyze.

### security_destructive_operations — partial

Command/edit denials and policy hard-denies can stop matching destructive actions, not every allowed process effect.

- limitation.fallback: Require canonical authorization, preserve user denials and avoid any bypass.
- limitation.lost_guarantee: No blanket prevention of destructive effects within allowed authority.
- limitation.reason: Allowed commands/edits can destroy accessible data regardless of prompt intent.
- security.boundary: Matching tool/command policy, not a universal semantic classifier or OS read-only boundary.
- security.conditions: Current deny rules and policies; default broad allow does not require destructive-action confirmation.
- security.enforcement: tool_policy
- evidence.docs: https://opencode.ai/docs/permissions#scanner (verified 2026-11-20) — Scanner checks extracted commands and paths; matching denials/policies block requests, but host command authority and best-effort inference remain.

### security_file_access — partial

Native read/edit/external_directory rules check paths; default external access is allowed and shell is not confined.

- limitation.fallback: Stay in authorized story paths and never use another tool/path/command to bypass a denial.
- limitation.lost_guarantee: Canonical write scope is not an enforced filesystem boundary.
- limitation.reason: File-tool denials alone are not an OS denylist for every allowed process.
- security.boundary: File-tool path checks plus best-effort shell scanning, not blanket filesystem isolation.
- security.conditions: User rules/policies; default external paths proceed without prompts unless constrained.
- security.enforcement: tool_policy
- evidence.docs: https://opencode.ai/docs/permissions#directories (verified 2026-11-20) — External canonical boundaries are checked before read/edit; default allows external_directory; shell path inference remains best-effort.

### security_high_impact_confirmation — partial

ask waits for client decision and deny blocks; default broad allow and saved approvals may skip new confirmation.

- limitation.fallback: Keep explicit product go-ahead distinct; stop and escalate denied actions with pending operational records when needed.
- limitation.lost_guarantee: Fresh per-action human confirmation is not universal.
- limitation.reason: Existing allow rules can authorize high-impact effects without a new decision.
- security.boundary: Effective ask decisions only; not guaranteed human confirmation of every high-impact action or product go-ahead.
- security.conditions: Current user rules/policies and client approval support; adapter changes no permissions.
- security.enforcement: approval_policy
- evidence.docs: https://opencode.ai/docs/permissions#approvals (verified 2026-11-20) — once/always/reject are client replies; always saves project-scoped allow patterns that cannot override configured deny; base default broadly allows tools.

### security_mcp_connectors — partial

MCP actions are server_tool permission checks; nested Code Mode tools still enforce their own rules.

- limitation.fallback: Emit no MCP/settings/grants; use only existing permitted tools and escalate blocked operations.
- limitation.lost_guarantee: No adapter-provided remote connector sandbox or account-scope restriction.
- limitation.reason: A local tool policy cannot confine remote connector effects or supply absent plugin checks.
- security.boundary: Client tool-call checks, not containment of remote MCP servers or guarantees about plugin-declared checks.
- security.conditions: Existing user MCP connections/credentials, tool rules, remote authorization and plugin behavior.
- security.enforcement: tool_policy
- evidence.docs: https://opencode.ai/docs/tools#extensions (verified 2026-11-20) — MCP tool schemas come from connected servers; nested built-in/MCP calls enforce rules, while plugins enforce the permissions they assert.

### security_network_access — partial

Web tools have URL/query permission actions; allowed shell has host network authority.

- limitation.fallback: Honor existing network/tool blocks without adding providers/connectors or retrying via another tool.
- limitation.lost_guarantee: Blanket egress isolation is not enforced by adapter instructions.
- limitation.reason: Denying a web tool does not confine all networking by an allowed host process.
- security.boundary: Web-tool checks and command policy, not an OS egress firewall for allowed shell or remote service effects.
- security.conditions: Effective user permissions/policies, tool exposure and host network access.
- security.enforcement: tool_policy
- evidence.docs: https://opencode.ai/docs/permissions#actions (verified 2026-11-20) — webfetch matches URL and websearch matches query; shell authority warning expressly includes network authority.

### security_secret_access — partial

Default read rules ask for .env/.env.* and allow .env.example; these are tool checks, not all-secret isolation.

- limitation.fallback: Never inspect credentials; obey user security controls and report blocked actions.
- limitation.lost_guarantee: No universal OS-enforced protection of all secrets.
- limitation.reason: Not all secrets are .env files and allowed shell has host credential/filesystem authority.
- security.boundary: Sensitive environment-file read approval, not a secret store or credential isolation sandbox.
- security.conditions: Effective read/shell policies and existing host account authority; adapter emits no overrides.
- security.enforcement: tool_policy
- evidence.docs: https://opencode.ai/docs/permissions#defaults (verified 2026-11-20) — Base policy asks for matching environment-file reads; shell otherwise retains host authority and user policies can change tool access.

### token_usage — partial

Native host/client stats expose usage; permitted shell retrieval returns output to the agent, while aggregate counters do not guarantee exact workflow attribution.

- limitation.fallback: Use token_usage_source=native only for actual supplied native counts with established actor/step attribution; otherwise record unavailable. Never difference shared/project/session aggregates to manufacture exact actor/step usage.
- limitation.lost_guarantee: No universal automatic model-context visibility or exact per-actor/workflow-step allocation; a successful stats readout is not native conformance evidence.
- limitation.reason: Retrieval requires existing permissions, client/API availability and attributable records; project stats aggregate root and child sessions rather than isolate Product Coach actor/step usage.
- evidence.docs: https://opencode.ai/docs/cli/commands/#stats (verified 2026-11-20) — opencode stats supports --json, --project ., --models and --cost. A4 observed successful opencode stats --json --project . without permission changes; this is scoped aggregate readout, not this retry's exact step usage.
- evidence.retrieval: https://opencode.ai/docs/tools#shell (verified 2026-11-20) — shell returns command output to the agent under existing shell permissions. Thus a permitted stats readout can be visible to the agent; no grants or observer are implemented by this data file.
- evidence.stats_schema: https://opencode.ai/docs/openapi.json#/components/schemas/SessionStats.Info (verified 2026-11-20) — GET /api/experimental/session/stats aggregates local sessions with project/time filters; tokens include input/output/reasoning/cache read/write. session.step.ended also has tokens, but a native model step is not automatically a Product Coach workflow step.

