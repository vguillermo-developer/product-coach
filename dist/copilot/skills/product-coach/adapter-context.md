# Runtime adapter context — copilot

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

models.yaml lists three verified native IDs; supported model access depends on plan, policy and version.

- limitation.fallback: Preserve requested model in telemetry and use an available session/fresh generic-subagent model without changing providers.
- limitation.lost_guarantee: Requested concrete model may not be honored; record actual separately.
- limitation.reason: A documented model is not a universal account entitlement or proof of installed-version support.
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#models (verified 2026-11-20) — Model ID table includes gpt-6-astra, gpt-6.1-sol and gpt-6-luna; /model shows the actual available inventory.

### fresh_context — partial

Delegated custom agents have their own context window; repository instructions require explicit opt-in.

- limitation.fallback: Pass the complete role pack and skill root; opt repo-aware agents in and verify the context is distinct from the producer.
- limitation.lost_guarantee: Repository convention inheritance is not unconditional; shared-context fallback records independence=not_achieved for independent review/QA.
- limitation.reason: Fresh specialist context does not automatically include repo conventions or personal instruction roots.
- evidence.docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli#applying-your-repositorys-custom-instructions-to-a-custom-agent (verified 2026-11-20) — Custom subagents omit repository instructions by default; include-custom-instructions=true opts in. Introduction documents their own context window.

### mode_switch — partial

User-facing /plan and plan approval switch execution; CLI flags choose an initial mode.

- limitation.fallback: Preserve current harness mode, apply required_mode intent and record actual mode only if detectable.
- limitation.lost_guarantee: Autonomous native transitions are not guaranteed; user approval remains distinct from product go-ahead.
- limitation.reason: Documented user/CLI transitions do not establish an autonomous model-callable switch for every step.
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#plan-mode (verified 2026-11-20) — /plan starts planning and approving the plan exits plan mode; --mode controls startup rather than an agent tool call.

### mode_write_restrictions — partial

Plan blocks recognized project mutations but allows private plan files and has documented shell/MCP exceptions.

- limitation.fallback: Attempt only authorized operational writes; carry blocked telemetry/handoffs as pending events without widening permissions.
- limitation.lost_guarantee: No unconditional read-only OS boundary or unconditional operational-write access.
- limitation.reason: Private native planning writes do not guarantee operational .productcoach writes are allowed, or that all other mutations are blocked.
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#plan-mode (verified 2026-11-20) — Plan protection is explicitly a safety net, not airtight; indeterminate shell commands and external/MCP tools can pass through.

### native_modes — partial

Interactive and plan provide native execution/planning surfaces; canonical ask intent remains conversational.

- limitation.fallback: Follow canonical required_mode intent inside the existing mode; never activate autopilot or alter permissions.
- limitation.lost_guarantee: Native mode labels alone cannot enforce canonical story write scopes.
- limitation.reason: Native modes are not the canonical ask/plan/agent(write_scope) contract.
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#command-line-options (verified 2026-11-20) — --mode accepts interactive, plan and autopilot; autopilot is outside Product Coach scope.

### parallel_subagents — partial

Fleet supports parallel agents, subject to plan-based concurrency and depth limits and client-version availability.

- limitation.fallback: Run authorized stories sequentially with their separate role packs; use fresh subagents individually when available.
- limitation.lost_guarantee: Parallel throughput is not guaranteed; sequential fresh child sessions can still preserve independence.
- limitation.reason: Parallel dispatch is bounded by plan, version and current capacity.
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#subagent-limits (verified 2026-11-20) — Concurrent requests are rejected at the plan-based limit; /fleet enables parallel execution. Installed 1.0.65 help predates parts of these online docs.

### per_agent_models — partial

model is a native agent preference; session Auto, explicit overrides and unavailable models can change dispatch.

- limitation.fallback: Emit model preference only; never require a model; retain requested/actual metadata and a generic fresh-context fallback.
- limitation.lost_guarantee: Distinct per-role model selection cannot be guaranteed for every session.
- limitation.reason: Model preferences are not mandatory model policies, and documentation is newer than installed 1.0.65.
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#custom-agent-frontmatter-fields (verified 2026-11-20) — Agent model applies to task dispatch/direct use; unavailable preferred values fall back to session; Auto resolves to the session model.

### per_agent_permissions — partial

tools filters the agent tool surface; strict-tools-list is available, but this is not a blanket OS sandbox.

- limitation.fallback: Emit no tools, allowlists or permission grants; honor existing user controls and escalate blocks without bypass.
- limitation.lost_guarantee: Per-role process intent is not an OS security boundary.
- limitation.reason: A tool allowlist does not confine the filesystem/process/network authority of an allowed shell.
- evidence.docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli#delegating-focused-tasks-to-a-specific-model (verified 2026-11-20) — tools and strict-tools-list constrain tool groups; shell preapproval can permit arbitrary commands, and sandboxing is separately controlled by the user.

### plan_approval_ui — partial

Plan mode lets users approve a plan before edits; automatic plan-then-autopilot can skip this native wait.

- limitation.fallback: A1 collects explicit yes/no go-ahead and records the decision; never enable plan-then-autopilot.
- limitation.lost_guarantee: A native approval dialog is not universally available; product go-ahead is never waived.
- limitation.reason: Native plan approval is mode-dependent and is not Product Coach implementation authorization.
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#plan-mode (verified 2026-11-20) — Approval exits plan mode; the command reference separately documents plan-then-autopilot without human transition approval.

### question_ui — partial

ask_user is the native question tool; it can be disabled and is not guaranteed in every run.

- limitation.fallback: A1 asks explicit plain-text questions when native questions are unavailable or fail.
- limitation.lost_guarantee: Structured native answer UI is conditional, not a product gate prerequisite.
- limitation.reason: Tool exposure depends on session options and client support.
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#tools (verified 2026-11-20) — Tools table documents ask_user; --no-ask-user disables it.

### real_subagents — supported

Main agent can delegate bounded work to custom agents with separate context windows.

- evidence.docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli#introduction (verified 2026-11-20) — Delegated work is carried out by a subagent with its own context window; agents can also be selected directly.

### security_command_execution — partial

Tool approval/deny controls exist; optional local sandbox confines supported subprocesses only when enabled.

- limitation.fallback: Honor user controls; stop and escalate denied actions; user independently selects any required isolation.
- limitation.lost_guarantee: No adapter-provided OS command containment.
- limitation.reason: Default-off sandboxing means approval does not confine an allowed process.
- security.boundary: CLI tool approvals are distinct from optional OS subprocess sandboxing; no unconditional shell isolation.
- security.conditions: Existing user permissions, sandbox enablement, OS/backend support and enterprise settings; adapter changes none.
- security.enforcement: tool_policy
- evidence.controls: https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/allowing-tools (verified 2026-11-20) — Deny overrides allow, including allow-all; an allowed shell otherwise has user authority.
- evidence.sandbox: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#local-sandboxing (verified 2026-11-20) — Local sandbox is default-off; unsandboxed commands have the same access as the user's account.

### security_destructive_operations — partial

Deny patterns and command safety analysis can stop recognized destructive operations, not every possible destruction.

- limitation.fallback: Require canonical authorization for destructive work and honor harness denials without bypass.
- limitation.lost_guarantee: No blanket protection against all destructive effects in allowed paths.
- limitation.reason: Detection/pattern controls are not a universal destructive-operation oracle.
- security.boundary: Recognized commands/tool checks; allowed writes/commands can still destroy accessible data.
- security.conditions: Current permission mode and explicit denials; optional sandbox limits the accessible scope, not destructive intent inside it.
- security.enforcement: tool_policy
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#command-safety-analysis (verified 2026-11-20) — Shell analysis identifies deletion/system modifications; tool-deny precedence is documented in allowing-tools.

### security_file_access — partial

Path/tool controls exist; first-party in-process file tools honor optional sandbox policy only best-effort.

- limitation.fallback: Keep story paths narrow and obey configured denials; never retry through another tool or shell.
- limitation.lost_guarantee: Complete filesystem confinement is not supplied by adapter intent.
- limitation.reason: First-party file checks are not equivalent to OS containment.
- security.boundary: Tool/path checks, not blanket OS file isolation; enabled OS sandbox applies to supported spawned commands.
- security.conditions: User policy and backend capabilities; allowed unsandboxed shell can reach files with host authority.
- security.enforcement: tool_policy
- evidence.docs: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#enabling-local-sandboxing (verified 2026-11-20) — CLI itself is not sandboxed; OS sandbox never sees built-in file operations, which check policy on a best-effort basis.

### security_high_impact_confirmation — partial

Manual permission prompts can confirm actions; allow-all, saved grants or assisted approvals can suppress human prompts.

- limitation.fallback: Keep explicit product go-ahead separate; honor required harness approvals and report denied actions.
- limitation.lost_guarantee: Fresh per-action human confirmation is conditional, never inferred from prompts.
- limitation.reason: User configuration can authorize actions without a fresh human decision.
- security.boundary: Existing action approvals only; not guaranteed human confirmation of every high-impact effect and not product go-ahead.
- security.conditions: Permission mode, saved grants, enterprise requirements and recognized requests; adapter never modifies these.
- security.enforcement: approval_policy
- evidence.docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/allowing-tools (verified 2026-11-20) — Manual mode prompts for unallowed requests; persisted permissions, allow-all and assisted permission review affect prompting.

### security_mcp_connectors — partial

MCP tools can be approved or denied; local servers may be sandboxed, remote servers are never locally sandboxed.

- limitation.fallback: Emit no MCP connection or tool grant; use only existing permitted connectors and escalate blocks.
- limitation.lost_guarantee: Adapter does not isolate remote connector actions or credential scope.
- limitation.reason: Local containment cannot constrain remote connector execution or its account scope.
- security.boundary: Tool-call approvals are distinct from connector credentials, remote server effects and local subprocess confinement.
- security.conditions: User-owned MCP configuration, permissions, remote service authorization and optional subprocess sandbox policy.
- security.enforcement: tool_policy
- evidence.controls: https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/allowing-tools#allowing-or-denying-permission-for-specific-tools (verified 2026-11-20) — MCP server/tool permission patterns are documented and deny rules take precedence.
- evidence.sandbox: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#configuring-local-sandboxing (verified 2026-11-20) — Local MCP/LSP subprocess sandboxing is configurable; remote MCP servers are never sandboxed.

### security_network_access — partial

URL denials and optional OS/proxy network controls exist with platform-specific limits.

- limitation.fallback: Use existing network controls and report blocks without enabling URLs, sandbox exceptions or connectors.
- limitation.lost_guarantee: Universal egress containment is not guaranteed.
- limitation.reason: Tool URL rules alone cannot confine arbitrary unsandboxed command networking.
- security.boundary: URL/tool checks and optional subprocess egress policy, not blanket network isolation when sandbox is off.
- security.conditions: Platform, user network/sandbox policy and bypass rules; commands otherwise have host network authority.
- security.enforcement: tool_policy
- evidence.docs: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#proxy-support (verified 2026-11-20) — macOS/Linux restrict outbound to the proxy when enabled; Windows relies on programs honoring proxy settings; Linux spawned local-network controls have limits.

### security_secret_access — partial

Optional sandbox credential masking/proxy/keychain controls exist; default-off commands can use user credentials.

- limitation.fallback: Never inspect credentials; defer required credential isolation to existing user/enterprise controls.
- limitation.lost_guarantee: No adapter-enforced prevention of all secret access/exfiltration.
- limitation.reason: A prompt not to read secrets does not remove host account credentials.
- security.boundary: User-configured masking and optional sandbox credentials; not a universal secret isolation guarantee.
- security.conditions: Sandbox must be enabled/configured; first-party file operations remain best-effort and remote MCP is not sandboxed.
- security.enforcement: tool_policy
- evidence.docs: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#configuring-local-sandboxing (verified 2026-11-20) — CLI can mask environment variables, proxy approved credentials and control macOS keychain; without sandbox commands can use credentials unrestricted.

### token_usage — partial

Native usage has host/client readout surfaces; a permitted observer can supply attributable counts to the agent, but automatic context visibility is not guaranteed.

- limitation.fallback: Use token_usage_source=native only for actual supplied native counts with established actor/step attribution; otherwise record unavailable. Never difference shared/project/session aggregates to manufacture exact actor/step usage.
- limitation.lost_guarantee: No universal automatic model-context visibility or exact per-actor/workflow-step allocation; readout support is not native conformance evidence.
- limitation.reason: Readouts are conditional on client/version/options and may omit counts; delivery and workflow attribution need an actual permitted readout or observer record, not a new observer implementation here.
- evidence.docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#slash-commands (verified 2026-11-20) — /usage shows session/per-model totals and can show credits without token counts; /context shows context usage. These are client/UI readouts, not universal model-context delivery.
- evidence.programmatic: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-programmatic-reference (verified 2026-11-20) — Programmatic runs expose stats and JSONL output; -s suppresses stats. A host observer can supply an actual exposed native record; this evidence does not establish automatic injection or per-workflow-step allocation.

