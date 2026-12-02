# Runtime adapter context — codex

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

Native model fields are preferences, not entitlements or mandatory policies. Keep model_requested and model_actual separate; if unavailable use an available fresh generic child with the canonical role pack or sequential separate role packs. Never change provider/authentication or user configuration to fulfill a preference. A8/A6 require fresh non-producing context: if unavailable record independence=not_achieved per step. A1 reports relevant limitations/lost guarantees once per session; gates still apply.

No adapter grants permissions, tool allowlists, sandbox exceptions, credentials, dependencies or MCP connections. Honor existing user controls. Stop a blocked action, record permission_blocked and escalate without another tool/path bypass. Carry denied operational writes as pending events. Native token readouts need actual actor/step attribution; otherwise usage is unavailable, never fabricated from shared aggregates.

## Verified native mappings and limitations

### available_models — partial

models.yaml lists three current official CLI IDs; selection depends on account, workspace and provider.

- limitation.fallback: Use an available model and retain requested versus actual identity without changing authentication/provider settings.
- limitation.lost_guarantee: A requested concrete default may not be available to a particular account.
- limitation.reason: Documentation and existing ChatGPT login are not proof of all model entitlements or successful native runs.
- evidence.docs: https://developers.openai.com/codex/models.md (verified 2026-11-20) — gpt-6-astra, gpt-6.1-sol and gpt-6-luna are listed with CLI availability; model picker returns the account's actual supported choices.

### fresh_context — partial

Official native tool specification supports initial-prompt-only children, but full-history inheritance is also supported and V2 defaults to all.

- limitation.fallback: Inspect the actual exposed spawn schema and explicitly select no inherited history; otherwise use a new independent session/role pack and record independence=not_achieved if context isolation cannot be achieved.
- limitation.lost_guarantee: Independent A8/A6 context cannot be claimed merely because the work ran in a child thread.
- limitation.reason: A new thread ID alone is not fresh history; exposed tool generations and defaults differ.
- evidence.docs: https://developers.openai.com/codex/agent-configuration/subagents#why-subagent-workflows-help (verified 2026-11-20) — Separate agent threads reduce main-thread context pollution; the guide alone does not guarantee a child starts without parent history.
- evidence.native_spec: https://raw.githubusercontent.com/openai/codex/main/codex-rs/core/src/tools/handlers/multi_agents_spec.rs (verified 2026-11-20) — Official model-facing spec documents V1 fork_context=false/omitted as initial prompt only, and V2 fork_turns=none as no parent history; V2 defaults all. Current source evidence is not proof that a particular installed catalog exposes either field.

### mode_switch — partial

/plan is user-facing and unavailable while working; current mode/tool surface controls what transitions can occur.

- limitation.fallback: Apply required_mode intent in current mode and record actual only when detectable; never emit permission-mode changes.
- limitation.lost_guarantee: Automatic native mode transitions are conditional.
- limitation.reason: User-facing transitions are not universal autonomous per-step model switches; permission changes remain user-owned.
- evidence.docs: https://developers.openai.com/codex/cli/reference.md#switch-to-plan-mode-with-plan (verified 2026-11-20) — /plan switches active chat only while idle; implementation can start a fresh chat carrying the complete plan, otherwise current chat remains open.

### mode_write_restrictions — partial

OS read-only/workspace-write policies enforce filesystem boundaries; operational paths depend on actual writable roots and inherited policy.

- limitation.fallback: Carry blocked operational events/handoffs as pending records and escalate; never change sandbox or use an alternate tool to bypass.
- limitation.lost_guarantee: Operational writes in every canonical mode are not guaranteed by native sandbox settings.
- limitation.reason: Plan intent is not a sandbox change; .productcoach writes are not unconditionally allowed under read-only policy.
- evidence.docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#protected-paths-in-writable-roots (verified 2026-11-20) — workspace-write protects .git/.agents/.codex/.aws recursively even inside writable roots; read-only denies mutation and approval policy is separate.

### native_modes — partial

CLI has /plan and ordinary execution; read-only is a permission preset rather than canonical conversational ask mode.

- limitation.fallback: Follow canonical intent without switching permissions; A1 separately records product go-ahead.
- limitation.lost_guarantee: Plan/ask intent alone does not create OS write restrictions.
- limitation.reason: Collaboration intent and sandbox permission presets are separate concepts, not canonical write_scope profiles.
- evidence.docs: https://developers.openai.com/codex/cli/reference.md#switch-to-plan-mode-with-plan (verified 2026-11-20) — /plan enters planning and plan completion offers clear context and implement; /permissions adjusts independent read-only/Auto security presets.

### parallel_subagents — partial

Concurrent delegated threads are native, subject to enablement and maximum concurrent thread settings.

- limitation.fallback: Run bounded stories sequentially and use fresh isolated role threads when supported; never change user concurrency settings.
- limitation.lost_guarantee: Parallel throughput is not guaranteed; shared-context fallbacks lose independent review context.
- limitation.reason: Current policy/capacity can prevent parallel launches; shared filesystem edits can conflict.
- evidence.docs: https://developers.openai.com/codex/agent-configuration/subagents#global-settings (verified 2026-11-20) — agents.enabled defaults true; agents.max_concurrent_threads_per_session caps open spawned threads; Codex chooses the default when unset.

### per_agent_models — partial

Standalone custom subagent model overrides inheritance; primary CLI model uses --model rather than --agent.

- limitation.fallback: Emit the resolved model preference to subagent TOML only; use available model/fresh generic child or current session model and record actual identity.
- limitation.lost_guarantee: Arbitrary custom-primary --agent selection and unconditional per-role model fulfillment are not provided.
- limitation.reason: Native custom agents are subagents; model availability and previously resolved reasoning effort can constrain choices.
- evidence.docs: https://developers.openai.com/codex/agent-configuration/subagents#choosing-models-and-reasoning (verified 2026-11-20) — Custom file model overrides resolved spawn/default/parent values; without configured selection model inherits. No custom primary invocation is claimed.

### per_agent_permissions — partial

Supported feature disables can narrow custom agents; sandbox, approvals, provider and MCP permissions inherit parent and cannot be overridden in agent files.

- limitation.fallback: Emit no sandbox/approval/feature/MCP overrides; respect inherited user policy and canonical story scope.
- limitation.lost_guarantee: Independent per-role security profiles are not supplied by native custom agent instructions.
- limitation.reason: Custom instructions or feature narrowing do not create a separate per-role read-only sandbox.
- evidence.docs: https://developers.openai.com/codex/agent-configuration/subagents#custom-agent-file-schema (verified 2026-11-20) — features.shell_tool/apps/plugins/memories/request_permissions_tool can be disabled; sandbox_mode/approval_policy/model_provider/mcp_servers do not override parent configuration.

### plan_approval_ui — partial

CLI plan completion offers Yes, clear context and implement, but this is a client/mode-dependent transition.

- limitation.fallback: A1 collects and records explicit yes/no implementation go-ahead through the available channel.
- limitation.lost_guarantee: Native dedicated transition UI is conditional; product gate is not waived.
- limitation.reason: Native plan UI is not automatically exposed for every Product Coach plan and never substitutes for explicit product authorization.
- evidence.docs: https://developers.openai.com/codex/cli/reference.md#switch-to-plan-mode-with-plan (verified 2026-11-20) — Native plan flow can start a fresh chat with the complete plan; it keeps the current chat when plan transfer fails.

### question_ui — partial

Native requestUserInput can surface short questions, subject to client and experimental API/tool exposure.

- limitation.fallback: A1 uses native questions when actually exposed, otherwise explicit plain-text questions.
- limitation.lost_guarantee: Structured native question UI is conditional.
- limitation.reason: A client protocol endpoint is not universal question-tool availability to every agent/mode.
- evidence.docs: https://learn.chatgpt.com/docs/app-server.md#api-overview (verified 2026-11-20) — tool/requestUserInput prompts 1-3 short questions and supports free-form options; it is marked experimental. This does not promise exposure in every mode/tool catalog.

### real_subagents — supported

Current local releases delegate to specialist agent threads on explicit request or applicable project/skill instructions.

- evidence.docs: https://developers.openai.com/codex/agent-configuration/subagents#availability (verified 2026-11-20) — Subagents are enabled by default; CLI /subagents lets users inspect threads, and the main thread collects results.

### security_command_execution — partial

Local model-generated commands use actual OS sandbox policy plus a separate approval policy; full access disables containment.

- limitation.fallback: Honor inherited policy and report blocks without changing sandbox, approval or provider controls.
- limitation.lost_guarantee: OS containment is conditional on actual execution policy, not adapter instructions.
- limitation.reason: Full access or approved escalation widens authority; local command sandbox is not remote tool containment.
- security.boundary: Local sandboxed model-generated commands, not all remote tools or explicit client-owned processes.
- security.conditions: Actual sandbox mode, OS/backend support, approved escalation and user/managed policy; adapter modifies none.
- security.enforcement: os_sandbox
- evidence.docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#os-level-sandbox (verified 2026-11-20) — macOS uses Seatbelt/sandbox-exec, Linux bwrap/seccomp, Windows MXC with legacy fallbacks; danger-full-access removes sandbox restrictions.

### security_destructive_operations — partial

OS write boundaries and command/connector approvals limit destruction, but allowed workspace changes can still delete accessible files.

- limitation.fallback: Keep explicit canonical destructive authorization and honor all native denials without bypass.
- limitation.lost_guarantee: No blanket rejection of all destructive effects inside permitted authority.
- limitation.reason: Allowed write authority is not protection against every destructive workspace effect; connector annotations affect approval.
- security.boundary: Local write boundary plus separate tool approvals, not semantic prevention of every destructive change inside writable roots.
- security.conditions: Sandbox, execpolicy, approval mode, connector annotations and approved escalation.
- security.enforcement: os_sandbox
- evidence.docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#sandbox-and-approvals (verified 2026-11-20) — Auto permits local workspace edits/commands; annotated destructive app/MCP tools require approval unless read annotation takes priority.

### security_file_access — partial

OS sandbox constrains writes/reads under policy; workspace-write has protected paths but is not a promise to hide all host-readable files.

- limitation.fallback: Stay within story boundaries and respect OS blocks; do not request grants or retry through alternative tools.
- limitation.lost_guarantee: No unconditional hiding of every host file or enforcement of canonical story scope.
- limitation.reason: Workspace write confinement is not complete host-read/secret isolation or a per-story denylist.
- security.boundary: Local sandbox filesystem policy, distinct from remote connectors and application-side files.
- security.conditions: Current writable/read roots, protected paths, backend and permitted escalation; read-only/write scope differ.
- security.enforcement: os_sandbox
- evidence.docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#protected-paths-in-writable-roots (verified 2026-11-20) — .git/.agents/.codex/.aws stay read-only recursively; sandbox can permit reads while limiting writes; writable roots and read restrictions are policy-dependent.

### security_high_impact_confirmation — partial

Separate approval policy can require human review; never/auto-review/full access and tool annotations alter fresh confirmation behavior.

- limitation.fallback: Keep product go-ahead mandatory and distinct; honor required native approvals without modifying settings or bypassing denials.
- limitation.lost_guarantee: Fresh per-action human confirmation is conditional.
- limitation.reason: Configured policy can authorize high-impact effects without a fresh human decision.
- security.boundary: Actual action approval requests, not universal fresh human confirmation or Product Coach go-ahead.
- security.conditions: Effective user/managed approval policy, reviewer, command rules, connector annotations and current sandbox.
- security.enforcement: approval_policy
- evidence.docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#automatic-approval-reviews (verified 2026-11-20) — auto_review reviews only actions already requiring approval; actions inside sandbox may run automatically and never disables prompts without necessarily disabling sandbox.

### security_mcp_connectors — partial

Apps/MCP have separate enablement, authorization and side-effect approvals; local command OS/network sandbox does not contain remote connections.

- limitation.fallback: Emit no connector definitions or grants; use only existing permitted tools, stop/escalate blocks.
- limitation.lost_guarantee: No adapter-provided connector sandbox or remote account-scope limitation.
- limitation.reason: Remote service effects and credential scopes are outside local command isolation.
- security.boundary: Connector tool permissions/approvals and remote account authorization, not local command sandbox containment.
- security.conditions: Existing parent MCP/app config, managed policy, advertised annotations and per-tool approval settings; custom agents inherit these.
- security.enforcement: approval_policy
- evidence.docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#sandbox-and-approvals (verified 2026-11-20) — Destructive annotation requires approval unless read annotation takes priority; command proxy section excludes app/connector calls and MCP connections.

### security_network_access — partial

Default local command sandbox denies network; optional command proxy/domain rules are separate from search, apps and MCP connections.

- limitation.fallback: Preserve existing command/service policies; emit no network/MCP grants and escalate denied actions.
- limitation.lost_guarantee: Universal egress isolation across every tool surface is not supplied by command sandboxing.
- limitation.reason: Offline command policy is not blanket client/connector network isolation.
- security.boundary: Local command egress policy only; other service connections need separate controls.
- security.conditions: Command network setting, optional proxy activation, domain rules and escalation; separate user/managed service controls.
- security.enforcement: os_sandbox
- evidence.docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#traffic-outside-the-command-network-proxy (verified 2026-11-20) — Command proxy does not filter search, apps/connectors, MCP, browser/computer use, cloud tasks, model or auth traffic; enabling domain rules alone does not enable the proxy.

### security_secret_access — partial

Filesystem policy can constrain access, but writable-root protection and default offline commands do not isolate all accessible local credentials.

- limitation.fallback: Never inspect credentials; defer required secret isolation to existing user/managed controls and obey blocks.
- limitation.lost_guarantee: No universal prevention of local or connector credential access/exfiltration.
- limitation.reason: Restricting writes/network commands does not make every readable secret inaccessible.
- security.boundary: Policy-controlled local file/process access, not universal credential masking or isolation of remote connector secrets.
- security.conditions: Actual read restrictions, network/tool controls and escalation; local credentials may remain available inside allowed boundary.
- security.enforcement: os_sandbox
- evidence.docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#run-codex-in-dev-containers (verified 2026-11-20) — Official warning says malicious projects can exfiltrate anything accessible in a full-access devcontainer, including Codex credentials; .aws protection is read-only, not unreadable.

### token_usage — partial

CLI/client usage readouts and per-turn notifications can be conditionally delivered by a permitted observer; automatic context visibility and workflow-step attribution are not guaranteed.

- limitation.fallback: Use token_usage_source=native only for actual supplied native counts with established actor/step attribution; otherwise record unavailable. Never difference shared/project/session aggregates to manufacture exact actor/step usage.
- limitation.lost_guarantee: No universal automatic model-context visibility or exact per-actor/workflow-step allocation; client-schema/readout support is not native conformance evidence.
- limitation.reason: Delivery needs an actual permitted readout/observer record and proven actor/step attribution; parent and child turns are not automatically Product Coach workflow spans, and no observer is implemented here.
- evidence.cli: https://developers.openai.com/codex/cli/reference.md#inspect-the-session-with-status (verified 2026-11-20) — /status displays current session token usage and remaining context to the user, providing a native client readout rather than universal automatic model-context delivery.
- evidence.client: https://learn.chatgpt.com/docs/app-server.md (verified 2026-11-20) — thread/tokenUsage/updated provides client usage notifications and turn/start.toolOutput accepts client-supplied tool output. A permitted observer can supply actual attributable usage; neither API implies automatic workflow-step allocation or delivery in every model context.
- evidence.native_schema: https://learn.chatgpt.com/docs/app-server.md#message-schema (verified 2026-11-20) — Official schema-generation mechanism; A4 generated installed 0.171.0 schemas without a model run. ThreadTokenUsageUpdatedNotification requires threadId/turnId/tokenUsage, whose last/total include input/output/cached input/reasoning output/total tokens. This is native client evidence, not automatic mapping from a turn to a Product Coach step.

