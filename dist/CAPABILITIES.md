# Verified harness capabilities

Generated from verified adapter data; not native conformance evidence.

## codex

### agent_discovery — supported

Project .codex/agents/*.toml and personal ~/.codex/agents/*.toml define subagents, not arbitrary primary invocations.

- docs: https://developers.openai.com/codex/agent-configuration/subagents#custom-agents (verified 2026-11-20) — Official standalone project/user TOML locations. Observed Codex 0.171.0 exec help has --model but no --agent; primary entrypoint is skill-based.

### agent_format — supported

Standalone TOML custom subagent with required name, description and developer_instructions; optional model preference.

- docs: https://developers.openai.com/codex/agent-configuration/subagents#custom-agents (verified 2026-11-20) — One agent per standalone TOML; name is source of identity and model customizes subagent behavior. This is not agents/openai.yaml skill UI metadata.

### available_models — partial

models.yaml lists three current official CLI IDs; selection depends on account, workspace and provider.

- docs: https://developers.openai.com/codex/models.md (verified 2026-11-20) — gpt-6-astra, gpt-6.1-sol and gpt-6-luna are listed with CLI availability; model picker returns the account's actual supported choices.

- fallback: Use an available model and retain requested versus actual identity without changing authentication/provider settings.
- lost_guarantee: A requested concrete default may not be available to a particular account.
- reason: Documentation and existing ChatGPT login are not proof of all model entitlements or successful native runs.

### fresh_context — partial

Official native tool specification supports initial-prompt-only children, but full-history inheritance is also supported and V2 defaults to all.

- docs: https://developers.openai.com/codex/agent-configuration/subagents#why-subagent-workflows-help (verified 2026-11-20) — Separate agent threads reduce main-thread context pollution; the guide alone does not guarantee a child starts without parent history.
- native_spec: https://raw.githubusercontent.com/openai/codex/main/codex-rs/core/src/tools/handlers/multi_agents_spec.rs (verified 2026-11-20) — Official model-facing spec documents V1 fork_context=false/omitted as initial prompt only, and V2 fork_turns=none as no parent history; V2 defaults all. Current source evidence is not proof that a particular installed catalog exposes either field.

- fallback: Inspect the actual exposed spawn schema and explicitly select no inherited history; otherwise use a new independent session/role pack and record independence=not_achieved if context isolation cannot be achieved.
- lost_guarantee: Independent A8/A7 context cannot be claimed merely because the work ran in a child thread.
- reason: A new thread ID alone is not fresh history; exposed tool generations and defaults differ.

### installation_scope — supported

Native project/user custom subagent and skill roots are supported without edits to config.toml.

- agents: https://developers.openai.com/codex/agent-configuration/subagents#custom-agents (verified 2026-11-20) — Standalone .codex/agents and ~/.codex/agents TOML discovery is documented.
- skills: https://developers.openai.com/codex/skills.md#where-to-save-skills (verified 2026-11-20) — Native project .agents/skills and user ~/.agents/skills discovery is documented.

### mode_switch — partial

/plan is user-facing and unavailable while working; current mode/tool surface controls what transitions can occur.

- docs: https://developers.openai.com/codex/cli/reference.md#switch-to-plan-mode-with-plan (verified 2026-11-20) — /plan switches active chat only while idle; implementation can start a fresh chat carrying the complete plan, otherwise current chat remains open.

- fallback: Apply required_mode intent in current mode and record actual only when detectable; never emit permission-mode changes.
- lost_guarantee: Automatic native mode transitions are conditional.
- reason: User-facing transitions are not universal autonomous per-step model switches; permission changes remain user-owned.

### mode_write_restrictions — partial

OS read-only/workspace-write policies enforce filesystem boundaries; operational paths depend on actual writable roots and inherited policy.

- docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#protected-paths-in-writable-roots (verified 2026-11-20) — workspace-write protects .git/.agents/.codex/.aws recursively even inside writable roots; read-only denies mutation and approval policy is separate.

- fallback: Carry blocked operational events/handoffs as pending records and escalate; never change sandbox or use an alternate tool to bypass.
- lost_guarantee: Operational writes in every canonical mode are not guaranteed by native sandbox settings.
- reason: Plan intent is not a sandbox change; .productcoach writes are not unconditionally allowed under read-only policy.

### native_modes — partial

CLI has /plan and ordinary execution; read-only is a permission preset rather than canonical conversational ask mode.

- docs: https://developers.openai.com/codex/cli/reference.md#switch-to-plan-mode-with-plan (verified 2026-11-20) — /plan enters planning and plan completion offers clear context and implement; /permissions adjusts independent read-only/Auto security presets.

- fallback: Follow canonical intent without switching permissions; A1 separately records product go-ahead.
- lost_guarantee: Plan/ask intent alone does not create OS write restrictions.
- reason: Collaboration intent and sandbox permission presets are separate concepts, not canonical write_scope profiles.

### parallel_subagents — partial

Concurrent delegated threads are native, subject to enablement and maximum concurrent thread settings.

- docs: https://developers.openai.com/codex/agent-configuration/subagents#global-settings (verified 2026-11-20) — agents.enabled defaults true; agents.max_concurrent_threads_per_session caps open spawned threads; Codex chooses the default when unset.

- fallback: Run bounded stories sequentially and use fresh isolated role threads when supported; never change user concurrency settings.
- lost_guarantee: Parallel throughput is not guaranteed; shared-context fallbacks lose independent review context.
- reason: Current policy/capacity can prevent parallel launches; shared filesystem edits can conflict.

### per_agent_models — partial

Standalone custom subagent model overrides inheritance; primary CLI model uses --model rather than --agent.

- docs: https://developers.openai.com/codex/agent-configuration/subagents#choosing-models-and-reasoning (verified 2026-11-20) — Custom file model overrides resolved spawn/default/parent values; without configured selection model inherits. No custom primary invocation is claimed.

- fallback: Emit the resolved model preference to subagent TOML only; use available model/fresh generic child or current session model and record actual identity.
- lost_guarantee: Arbitrary custom-primary --agent selection and unconditional per-role model fulfillment are not provided.
- reason: Native custom agents are subagents; model availability and previously resolved reasoning effort can constrain choices.

### per_agent_permissions — partial

Supported feature disables can narrow custom agents; sandbox, approvals, provider and MCP permissions inherit parent and cannot be overridden in agent files.

- docs: https://developers.openai.com/codex/agent-configuration/subagents#custom-agent-file-schema (verified 2026-11-20) — features.shell_tool/apps/plugins/memories/request_permissions_tool can be disabled; sandbox_mode/approval_policy/model_provider/mcp_servers do not override parent configuration.

- fallback: Emit no sandbox/approval/feature/MCP overrides; respect inherited user policy and canonical story scope.
- lost_guarantee: Independent per-role security profiles are not supplied by native custom agent instructions.
- reason: Custom instructions or feature narrowing do not create a separate per-role read-only sandbox.

### plan_approval_ui — partial

CLI plan completion offers Yes, clear context and implement, but this is a client/mode-dependent transition.

- docs: https://developers.openai.com/codex/cli/reference.md#switch-to-plan-mode-with-plan (verified 2026-11-20) — Native plan flow can start a fresh chat with the complete plan; it keeps the current chat when plan transfer fails.

- fallback: A1 collects and records explicit yes/no implementation go-ahead through the available channel.
- lost_guarantee: Native dedicated transition UI is conditional; product gate is not waived.
- reason: Native plan UI is not automatically exposed for every Product Coach plan and never substitutes for explicit product authorization.

### question_ui — partial

Native requestUserInput can surface short questions, subject to client and experimental API/tool exposure.

- docs: https://learn.chatgpt.com/docs/app-server.md#api-overview (verified 2026-11-20) — tool/requestUserInput prompts 1-3 short questions and supports free-form options; it is marked experimental. This does not promise exposure in every mode/tool catalog.

- fallback: A1 uses native questions when actually exposed, otherwise explicit plain-text questions.
- lost_guarantee: Structured native question UI is conditional.
- reason: A client protocol endpoint is not universal question-tool availability to every agent/mode.

### real_subagents — supported

Current local releases delegate to specialist agent threads on explicit request or applicable project/skill instructions.

- docs: https://developers.openai.com/codex/agent-configuration/subagents#availability (verified 2026-11-20) — Subagents are enabled by default; CLI /subagents lets users inspect threads, and the main thread collects results.

### security_command_execution — partial

Local model-generated commands use actual OS sandbox policy plus a separate approval policy; full access disables containment.

- docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#os-level-sandbox (verified 2026-11-20) — macOS uses Seatbelt/sandbox-exec, Linux bwrap/seccomp, Windows MXC with legacy fallbacks; danger-full-access removes sandbox restrictions.

- fallback: Honor inherited policy and report blocks without changing sandbox, approval or provider controls.
- lost_guarantee: OS containment is conditional on actual execution policy, not adapter instructions.
- reason: Full access or approved escalation widens authority; local command sandbox is not remote tool containment.
- security.boundary: Local sandboxed model-generated commands, not all remote tools or explicit client-owned processes.
- security.conditions: Actual sandbox mode, OS/backend support, approved escalation and user/managed policy; adapter modifies none.
- security.enforcement: os_sandbox

### security_destructive_operations — partial

OS write boundaries and command/connector approvals limit destruction, but allowed workspace changes can still delete accessible files.

- docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#sandbox-and-approvals (verified 2026-11-20) — Auto permits local workspace edits/commands; annotated destructive app/MCP tools require approval unless read annotation takes priority.

- fallback: Keep explicit canonical destructive authorization and honor all native denials without bypass.
- lost_guarantee: No blanket rejection of all destructive effects inside permitted authority.
- reason: Allowed write authority is not protection against every destructive workspace effect; connector annotations affect approval.
- security.boundary: Local write boundary plus separate tool approvals, not semantic prevention of every destructive change inside writable roots.
- security.conditions: Sandbox, execpolicy, approval mode, connector annotations and approved escalation.
- security.enforcement: os_sandbox

### security_file_access — partial

OS sandbox constrains writes/reads under policy; workspace-write has protected paths but is not a promise to hide all host-readable files.

- docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#protected-paths-in-writable-roots (verified 2026-11-20) — .git/.agents/.codex/.aws stay read-only recursively; sandbox can permit reads while limiting writes; writable roots and read restrictions are policy-dependent.

- fallback: Stay within story boundaries and respect OS blocks; do not request grants or retry through alternative tools.
- lost_guarantee: No unconditional hiding of every host file or enforcement of canonical story scope.
- reason: Workspace write confinement is not complete host-read/secret isolation or a per-story denylist.
- security.boundary: Local sandbox filesystem policy, distinct from remote connectors and application-side files.
- security.conditions: Current writable/read roots, protected paths, backend and permitted escalation; read-only/write scope differ.
- security.enforcement: os_sandbox

### security_high_impact_confirmation — partial

Separate approval policy can require human review; never/auto-review/full access and tool annotations alter fresh confirmation behavior.

- docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#automatic-approval-reviews (verified 2026-11-20) — auto_review reviews only actions already requiring approval; actions inside sandbox may run automatically and never disables prompts without necessarily disabling sandbox.

- fallback: Keep product go-ahead mandatory and distinct; honor required native approvals without modifying settings or bypassing denials.
- lost_guarantee: Fresh per-action human confirmation is conditional.
- reason: Configured policy can authorize high-impact effects without a fresh human decision.
- security.boundary: Actual action approval requests, not universal fresh human confirmation or Product Coach go-ahead.
- security.conditions: Effective user/managed approval policy, reviewer, command rules, connector annotations and current sandbox.
- security.enforcement: approval_policy

### security_mcp_connectors — partial

Apps/MCP have separate enablement, authorization and side-effect approvals; local command OS/network sandbox does not contain remote connections.

- docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#sandbox-and-approvals (verified 2026-11-20) — Destructive annotation requires approval unless read annotation takes priority; command proxy section excludes app/connector calls and MCP connections.

- fallback: Emit no connector definitions or grants; use only existing permitted tools, stop/escalate blocks.
- lost_guarantee: No adapter-provided connector sandbox or remote account-scope limitation.
- reason: Remote service effects and credential scopes are outside local command isolation.
- security.boundary: Connector tool permissions/approvals and remote account authorization, not local command sandbox containment.
- security.conditions: Existing parent MCP/app config, managed policy, advertised annotations and per-tool approval settings; custom agents inherit these.
- security.enforcement: approval_policy

### security_network_access — partial

Default local command sandbox denies network; optional command proxy/domain rules are separate from search, apps and MCP connections.

- docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#traffic-outside-the-command-network-proxy (verified 2026-11-20) — Command proxy does not filter search, apps/connectors, MCP, browser/computer use, cloud tasks, model or auth traffic; enabling domain rules alone does not enable the proxy.

- fallback: Preserve existing command/service policies; emit no network/MCP grants and escalate denied actions.
- lost_guarantee: Universal egress isolation across every tool surface is not supplied by command sandboxing.
- reason: Offline command policy is not blanket client/connector network isolation.
- security.boundary: Local command egress policy only; other service connections need separate controls.
- security.conditions: Command network setting, optional proxy activation, domain rules and escalation; separate user/managed service controls.
- security.enforcement: os_sandbox

### security_secret_access — partial

Filesystem policy can constrain access, but writable-root protection and default offline commands do not isolate all accessible local credentials.

- docs: https://learn.chatgpt.com/docs/agent-approvals-security.md#run-codex-in-dev-containers (verified 2026-11-20) — Official warning says malicious projects can exfiltrate anything accessible in a full-access devcontainer, including Codex credentials; .aws protection is read-only, not unreadable.

- fallback: Never inspect credentials; defer required secret isolation to existing user/managed controls and obey blocks.
- lost_guarantee: No universal prevention of local or connector credential access/exfiltration.
- reason: Restricting writes/network commands does not make every readable secret inaccessible.
- security.boundary: Policy-controlled local file/process access, not universal credential masking or isolation of remote connector secrets.
- security.conditions: Actual read restrictions, network/tool controls and escalation; local credentials may remain available inside allowed boundary.
- security.enforcement: os_sandbox

### skill_discovery — supported

Project .agents/skills and user ~/.agents/skills are native discovery roots recorded in installation.

- docs: https://developers.openai.com/codex/skills.md#where-to-save-skills (verified 2026-11-20) — Codex scans .agents/skills from CWD up to repository root, plus user/admin/system skills; symlinked skill folders are followed.

### skill_format — supported

Directory SKILL.md with required name/description frontmatter and optional scripts/references/openai.yaml metadata.

- docs: https://developers.openai.com/codex/skills.md (verified 2026-11-20) — Skills progressively disclose name/description then full instructions; optional agents/openai.yaml configures appearance/invocation policy/dependencies, not a custom subagent definition.

### token_usage — partial

CLI/client usage readouts and per-turn notifications can be conditionally delivered by a permitted observer; automatic context visibility and workflow-step attribution are not guaranteed.

- cli: https://developers.openai.com/codex/cli/reference.md#inspect-the-session-with-status (verified 2026-11-20) — /status displays current session token usage and remaining context to the user, providing a native client readout rather than universal automatic model-context delivery.
- client: https://learn.chatgpt.com/docs/app-server.md (verified 2026-11-20) — thread/tokenUsage/updated provides client usage notifications and turn/start.toolOutput accepts client-supplied tool output. A permitted observer can supply actual attributable usage; neither API implies automatic workflow-step allocation or delivery in every model context.
- native_schema: https://learn.chatgpt.com/docs/app-server.md#message-schema (verified 2026-11-20) — Official schema-generation mechanism; A4 generated installed 0.171.0 schemas without a model run. ThreadTokenUsageUpdatedNotification requires threadId/turnId/tokenUsage, whose last/total include input/output/cached input/reasoning output/total tokens. This is native client evidence, not automatic mapping from a turn to a Product Coach step.

- fallback: Use token_usage_source=native only for actual supplied native counts with established actor/step attribution; otherwise record unavailable. Never difference shared/project/session aggregates to manufacture exact actor/step usage.
- lost_guarantee: No universal automatic model-context visibility or exact per-actor/workflow-step allocation; client-schema/readout support is not native conformance evidence.
- reason: Delivery needs an actual permitted readout/observer record and proven actor/step attribution; parent and child turns are not automatically Product Coach workflow spans, and no observer is implemented here.

## copilot

### agent_discovery — supported

Project/user roots and preferred extension are recorded in installation; personal ID wins collisions.

- docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli#creating-a-custom-agent (verified 2026-11-20) — .github/agents and ~/.copilot/agents are supported; the filename-derived ID, not name, controls deduplication.

### agent_format — supported

Markdown .agent.md with description and optional name/model frontmatter; body carries instructions.

- docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli#creating-a-custom-agent (verified 2026-11-20) — Each custom agent is a Markdown .agent.md file; native model preferences are documented separately on the same page.

### available_models — partial

models.yaml lists three verified native IDs; supported model access depends on plan, policy and version.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#models (verified 2026-11-20) — Model ID table includes gpt-6-astra, gpt-6.1-sol and gpt-6-luna; /model shows the actual available inventory.

- fallback: Preserve requested model in telemetry and use an available session/fresh generic-subagent model without changing providers.
- lost_guarantee: Requested concrete model may not be honored; record actual separately.
- reason: A documented model is not a universal account entitlement or proof of installed-version support.

### fresh_context — partial

Delegated custom agents have their own context window; repository instructions require explicit opt-in.

- docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli#applying-your-repositorys-custom-instructions-to-a-custom-agent (verified 2026-11-20) — Custom subagents omit repository instructions by default; include-custom-instructions=true opts in. Introduction documents their own context window.

- fallback: Pass the complete role pack and skill root; opt repo-aware agents in and verify the context is distinct from the producer.
- lost_guarantee: Repository convention inheritance is not unconditional; shared-context fallback records independence=not_achieved for independent review/QA.
- reason: Fresh specialist context does not automatically include repo conventions or personal instruction roots.

### installation_scope — supported

Both project and personal agent/skill installations have native discovery locations.

- agents: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli#creating-a-custom-agent (verified 2026-11-20) — Creation offers Project .github/agents and User ~/.copilot/agents.
- skills: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills#creating-and-adding-a-skill (verified 2026-11-20) — Project .github/skills and personal ~/.copilot/skills are documented.

### mode_switch — partial

User-facing /plan and plan approval switch execution; CLI flags choose an initial mode.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#plan-mode (verified 2026-11-20) — /plan starts planning and approving the plan exits plan mode; --mode controls startup rather than an agent tool call.

- fallback: Preserve current harness mode, apply required_mode intent and record actual mode only if detectable.
- lost_guarantee: Autonomous native transitions are not guaranteed; user approval remains distinct from product go-ahead.
- reason: Documented user/CLI transitions do not establish an autonomous model-callable switch for every step.

### mode_write_restrictions — partial

Plan blocks recognized project mutations but allows private plan files and has documented shell/MCP exceptions.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#plan-mode (verified 2026-11-20) — Plan protection is explicitly a safety net, not airtight; indeterminate shell commands and external/MCP tools can pass through.

- fallback: Attempt only authorized operational writes; carry blocked telemetry/handoffs as pending events without widening permissions.
- lost_guarantee: No unconditional read-only OS boundary or unconditional operational-write access.
- reason: Private native planning writes do not guarantee operational .productcoach writes are allowed, or that all other mutations are blocked.

### native_modes — partial

Interactive and plan provide native execution/planning surfaces; canonical ask intent remains conversational.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#command-line-options (verified 2026-11-20) — --mode accepts interactive, plan and autopilot; autopilot is outside Product Coach scope.

- fallback: Follow canonical required_mode intent inside the existing mode; never activate autopilot or alter permissions.
- lost_guarantee: Native mode labels alone cannot enforce canonical story write scopes.
- reason: Native modes are not the canonical ask/plan/agent(write_scope) contract.

### parallel_subagents — partial

Fleet supports parallel agents, subject to plan-based concurrency and depth limits and client-version availability.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#subagent-limits (verified 2026-11-20) — Concurrent requests are rejected at the plan-based limit; /fleet enables parallel execution. Installed 1.0.65 help predates parts of these online docs.

- fallback: Run authorized stories sequentially with their separate role packs; use fresh subagents individually when available.
- lost_guarantee: Parallel throughput is not guaranteed; sequential fresh child sessions can still preserve independence.
- reason: Parallel dispatch is bounded by plan, version and current capacity.

### per_agent_models — partial

model is a native agent preference; session Auto, explicit overrides and unavailable models can change dispatch.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#custom-agent-frontmatter-fields (verified 2026-11-20) — Agent model applies to task dispatch/direct use; unavailable preferred values fall back to session; Auto resolves to the session model.

- fallback: Emit model preference only; never require a model; retain requested/actual metadata and a generic fresh-context fallback.
- lost_guarantee: Distinct per-role model selection cannot be guaranteed for every session.
- reason: Model preferences are not mandatory model policies, and documentation is newer than installed 1.0.65.

### per_agent_permissions — partial

tools filters the agent tool surface; strict-tools-list is available, but this is not a blanket OS sandbox.

- docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli#delegating-focused-tasks-to-a-specific-model (verified 2026-11-20) — tools and strict-tools-list constrain tool groups; shell preapproval can permit arbitrary commands, and sandboxing is separately controlled by the user.

- fallback: Emit no tools, allowlists or permission grants; honor existing user controls and escalate blocks without bypass.
- lost_guarantee: Per-role process intent is not an OS security boundary.
- reason: A tool allowlist does not confine the filesystem/process/network authority of an allowed shell.

### plan_approval_ui — partial

Plan mode lets users approve a plan before edits; automatic plan-then-autopilot can skip this native wait.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#plan-mode (verified 2026-11-20) — Approval exits plan mode; the command reference separately documents plan-then-autopilot without human transition approval.

- fallback: A1 collects explicit yes/no go-ahead and records the decision; never enable plan-then-autopilot.
- lost_guarantee: A native approval dialog is not universally available; product go-ahead is never waived.
- reason: Native plan approval is mode-dependent and is not Product Coach implementation authorization.

### question_ui — partial

ask_user is the native question tool; it can be disabled and is not guaranteed in every run.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#tools (verified 2026-11-20) — Tools table documents ask_user; --no-ask-user disables it.

- fallback: A1 asks explicit plain-text questions when native questions are unavailable or fail.
- lost_guarantee: Structured native answer UI is conditional, not a product gate prerequisite.
- reason: Tool exposure depends on session options and client support.

### real_subagents — supported

Main agent can delegate bounded work to custom agents with separate context windows.

- docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli#introduction (verified 2026-11-20) — Delegated work is carried out by a subagent with its own context window; agents can also be selected directly.

### security_command_execution — partial

Tool approval/deny controls exist; optional local sandbox confines supported subprocesses only when enabled.

- controls: https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/allowing-tools (verified 2026-11-20) — Deny overrides allow, including allow-all; an allowed shell otherwise has user authority.
- sandbox: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#local-sandboxing (verified 2026-11-20) — Local sandbox is default-off; unsandboxed commands have the same access as the user's account.

- fallback: Honor user controls; stop and escalate denied actions; user independently selects any required isolation.
- lost_guarantee: No adapter-provided OS command containment.
- reason: Default-off sandboxing means approval does not confine an allowed process.
- security.boundary: CLI tool approvals are distinct from optional OS subprocess sandboxing; no unconditional shell isolation.
- security.conditions: Existing user permissions, sandbox enablement, OS/backend support and enterprise settings; adapter changes none.
- security.enforcement: tool_policy

### security_destructive_operations — partial

Deny patterns and command safety analysis can stop recognized destructive operations, not every possible destruction.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#command-safety-analysis (verified 2026-11-20) — Shell analysis identifies deletion/system modifications; tool-deny precedence is documented in allowing-tools.

- fallback: Require canonical authorization for destructive work and honor harness denials without bypass.
- lost_guarantee: No blanket protection against all destructive effects in allowed paths.
- reason: Detection/pattern controls are not a universal destructive-operation oracle.
- security.boundary: Recognized commands/tool checks; allowed writes/commands can still destroy accessible data.
- security.conditions: Current permission mode and explicit denials; optional sandbox limits the accessible scope, not destructive intent inside it.
- security.enforcement: tool_policy

### security_file_access — partial

Path/tool controls exist; first-party in-process file tools honor optional sandbox policy only best-effort.

- docs: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#enabling-local-sandboxing (verified 2026-11-20) — CLI itself is not sandboxed; OS sandbox never sees built-in file operations, which check policy on a best-effort basis.

- fallback: Keep story paths narrow and obey configured denials; never retry through another tool or shell.
- lost_guarantee: Complete filesystem confinement is not supplied by adapter intent.
- reason: First-party file checks are not equivalent to OS containment.
- security.boundary: Tool/path checks, not blanket OS file isolation; enabled OS sandbox applies to supported spawned commands.
- security.conditions: User policy and backend capabilities; allowed unsandboxed shell can reach files with host authority.
- security.enforcement: tool_policy

### security_high_impact_confirmation — partial

Manual permission prompts can confirm actions; allow-all, saved grants or assisted approvals can suppress human prompts.

- docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/allowing-tools (verified 2026-11-20) — Manual mode prompts for unallowed requests; persisted permissions, allow-all and assisted permission review affect prompting.

- fallback: Keep explicit product go-ahead separate; honor required harness approvals and report denied actions.
- lost_guarantee: Fresh per-action human confirmation is conditional, never inferred from prompts.
- reason: User configuration can authorize actions without a fresh human decision.
- security.boundary: Existing action approvals only; not guaranteed human confirmation of every high-impact effect and not product go-ahead.
- security.conditions: Permission mode, saved grants, enterprise requirements and recognized requests; adapter never modifies these.
- security.enforcement: approval_policy

### security_mcp_connectors — partial

MCP tools can be approved or denied; local servers may be sandboxed, remote servers are never locally sandboxed.

- controls: https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/allowing-tools#allowing-or-denying-permission-for-specific-tools (verified 2026-11-20) — MCP server/tool permission patterns are documented and deny rules take precedence.
- sandbox: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#configuring-local-sandboxing (verified 2026-11-20) — Local MCP/LSP subprocess sandboxing is configurable; remote MCP servers are never sandboxed.

- fallback: Emit no MCP connection or tool grant; use only existing permitted connectors and escalate blocks.
- lost_guarantee: Adapter does not isolate remote connector actions or credential scope.
- reason: Local containment cannot constrain remote connector execution or its account scope.
- security.boundary: Tool-call approvals are distinct from connector credentials, remote server effects and local subprocess confinement.
- security.conditions: User-owned MCP configuration, permissions, remote service authorization and optional subprocess sandbox policy.
- security.enforcement: tool_policy

### security_network_access — partial

URL denials and optional OS/proxy network controls exist with platform-specific limits.

- docs: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#proxy-support (verified 2026-11-20) — macOS/Linux restrict outbound to the proxy when enabled; Windows relies on programs honoring proxy settings; Linux spawned local-network controls have limits.

- fallback: Use existing network controls and report blocks without enabling URLs, sandbox exceptions or connectors.
- lost_guarantee: Universal egress containment is not guaranteed.
- reason: Tool URL rules alone cannot confine arbitrary unsandboxed command networking.
- security.boundary: URL/tool checks and optional subprocess egress policy, not blanket network isolation when sandbox is off.
- security.conditions: Platform, user network/sandbox policy and bypass rules; commands otherwise have host network authority.
- security.enforcement: tool_policy

### security_secret_access — partial

Optional sandbox credential masking/proxy/keychain controls exist; default-off commands can use user credentials.

- docs: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-and-local-sandboxes#configuring-local-sandboxing (verified 2026-11-20) — CLI can mask environment variables, proxy approved credentials and control macOS keychain; without sandbox commands can use credentials unrestricted.

- fallback: Never inspect credentials; defer required credential isolation to existing user/enterprise controls.
- lost_guarantee: No adapter-enforced prevention of all secret access/exfiltration.
- reason: A prompt not to read secrets does not remove host account credentials.
- security.boundary: User-configured masking and optional sandbox credentials; not a universal secret isolation guarantee.
- security.conditions: Sandbox must be enabled/configured; first-party file operations remain best-effort and remote MCP is not sandboxed.
- security.enforcement: tool_policy

### skill_discovery — supported

Native project and personal skill roots are recorded in installation; compatibility roots also exist.

- docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills#creating-and-adding-a-skill (verified 2026-11-20) — Project .github/skills and personal ~/.copilot/skills are documented; .claude/skills and .agents/skills are compatibility choices.

### skill_format — supported

Directory containing SKILL.md with name/description YAML frontmatter and optional private resources.

- docs: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills#creating-and-adding-a-skill (verified 2026-11-20) — SKILL.md name and description are required; scripts and resources can live alongside it.

### token_usage — partial

Native usage has host/client readout surfaces; a permitted observer can supply attributable counts to the agent, but automatic context visibility is not guaranteed.

- docs: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#slash-commands (verified 2026-11-20) — /usage shows session/per-model totals and can show credits without token counts; /context shows context usage. These are client/UI readouts, not universal model-context delivery.
- programmatic: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-programmatic-reference (verified 2026-11-20) — Programmatic runs expose stats and JSONL output; -s suppresses stats. A host observer can supply an actual exposed native record; this evidence does not establish automatic injection or per-workflow-step allocation.

- fallback: Use token_usage_source=native only for actual supplied native counts with established actor/step attribution; otherwise record unavailable. Never difference shared/project/session aggregates to manufacture exact actor/step usage.
- lost_guarantee: No universal automatic model-context visibility or exact per-actor/workflow-step allocation; readout support is not native conformance evidence.
- reason: Readouts are conditional on client/version/options and may omit counts; delivery and workflow attribution need an actual permitted readout or observer record, not a new observer implementation here.

## opencode

### agent_discovery — supported

Native plural agents directories and .md extension are recorded in installation.

- docs: https://opencode.ai/docs/agents#locations (verified 2026-11-30) — .opencode/agents/<name>.md and ~/.config/opencode/agents/<name>.md; project directories are searched from the current directory to the filesystem root and nested paths become agent IDs.

### agent_format — supported

V2 Markdown .md frontmatter uses description, mode and provider/model; body becomes system prompt.

- docs: https://opencode.ai/docs/agents#markdown (verified 2026-11-20) — Markdown accepts agents-entry fields; mode is primary/subagent/all; new V2 definitions must not use legacy prompt/permission/tools/maxSteps fields.

### available_models — partial

models.yaml selects three verified github-copilot model/variant selectors; providers, models and variants are project-specific.

- docs: https://opencode.ai/docs/models#select (verified 2026-11-20) — /models includes only enabled models with an available provider; the observed catalog lists active GPT-6.1 Sol with high/medium variants and GPT-6 Luna with high, as explicitly selected for this project's default profile. This is not a promise for other projects/accounts.
- variants: https://opencode.ai/docs/models#variants (verified 2026-11-20) — provider/model#variant selects a catalog variant; unknown variants fail resolution, so the map uses only observed offered variants.

- fallback: Use a currently available model without changing providers/auth; preserve requested versus actual telemetry.
- lost_guarantee: Concrete default model availability is not universal.
- reason: Inventory and credentials/configuration are location-scoped; models can be unavailable at installation target.

### fresh_context — supported

Newly launched subagents run with fresh context in separate child sessions; continuing a child reuses its history.

- docs: https://opencode.ai/docs/agents#modes (verified 2026-11-20) — Subagents explicitly run with fresh context in their own child sessions; use a new child, not a producer child, for independent A8/A7 work.

### installation_scope — supported

Project and user native agent and skill roots are supported without harness config edits.

- agents: https://opencode.ai/docs/agents#locations (verified 2026-11-20) — Native project/user plural agents directories support Markdown definitions.
- skills: https://opencode.ai/docs/skills#discovery (verified 2026-11-20) — Project .opencode/skills and global ~/.config/opencode/skills are automatically discovered.

### mode_switch — partial

Selecting primary agents is supported; session-selected model remains separate from the agent's configured preference.

- docs: https://opencode.ai/docs/agents#selection (verified 2026-11-20) — Sessions select a primary-capable agent; default_agent changes do not replace an existing selected agent. Model section states selecting an agent by ID does not change session model.

- fallback: Apply required_mode intent without changing grants; report detected actual mode and no native switch when unavailable.
- lost_guarantee: Autonomous native mode transitions are conditional; model change is not implied by primary-agent selection.
- reason: Native profile selection is not a documented automatic canonical mode transition in every exposed tool catalog.

### mode_write_restrictions — partial

Built-in Plan denies edits except ~/.opencode/plan; shell is permission-controlled and retains host authority.

- docs: https://opencode.ai/docs/permissions#defaults (verified 2026-11-20) — Plan denies edit except native plan files; base policy allows tools except sensitive .env reads. Directory inference for shell is best-effort.

- fallback: Respect actual policy; carry denied telemetry/handoffs as pending events; never grant edit/shell exceptions or bypass through shell.
- lost_guarantee: Neither universal operational-write access nor complete read-only confinement is guaranteed.
- reason: Native plan-file allowance does not authorize .productcoach operational writes; an allowed shell is not a read-only OS sandbox.

### native_modes — partial

Built-in build/plan/explore are native profiles; primary/subagent/all describes placement, not canonical ask/plan/agent intent.

- docs: https://opencode.ai/docs/agents#built-ins (verified 2026-11-20) — Plan explores without editing normal files but permits native plan files and permission-controlled shell; build is coding and explore is read-heavy.

- fallback: Use primary for A1 and fresh subagent roles; follow canonical required_mode/write_scope inside user-controlled permissions.
- lost_guarantee: A custom plan-intent role is not automatically read-only at the OS or tool-policy level.
- reason: Custom mode selects primary/child placement and does not automatically inherit built-in Plan security policy.

### parallel_subagents — partial

Background child sessions allow concurrency; nesting and permission controls limit launches.

- docs: https://opencode.ai/docs/tools#subagent (verified 2026-11-20) — Every subagent runs in the background, default nesting depth is one, and launches require permission for the selected agent ID.

- fallback: Use sequential authorized launches or sequential role packs when no child launch is available.
- lost_guarantee: Parallel throughput is conditional; a shared-context review fallback loses independence.
- reason: Configured permissions, nesting depth and available models can prevent a requested launch.

### per_agent_models — partial

Subagent model uses provider/model or inherits parent; selecting a primary agent does not change the session's model.

- docs: https://opencode.ai/docs/agents#model (verified 2026-11-20) — Subagents use configured model or inherit; sessions store selected model separately and primary agent ID selection leaves it unchanged.

- fallback: Resolve through the existing model resolver; retain requested/actual identity and use an available generic fresh child or current session model.
- lost_guarantee: Primary-agent preference alone cannot guarantee effective session model selection.
- reason: Configured model preferences apply differently to primary sessions and child agents and depend on catalog availability.

### per_agent_permissions — partial

Ordered per-agent permissions are native tool-policy controls, not an OS sandbox or a subset of parent authority.

- docs: https://opencode.ai/docs/permissions#agents (verified 2026-11-20) — Agent rules append after global rules; a custom subagent uses its own permissions, not a subset of its parent's. Shell has host user authority.

- fallback: Emit no permissions; preserve user policy and canonical intent; stop and escalate blocked actions without bypass.
- lost_guarantee: Canonical per-role write scope is not an OS-enforced boundary.
- reason: Per-agent configuration can refine tool checks, but allowed shell commands retain filesystem/process/network authority.

### plan_approval_ui — partial

Generic native question/forms support explicit yes/no plan approval via native_ui, separately from permissions and the recorded product decision.

- docs: https://opencode.ai/docs/tools#question (verified 2026-11-20) — question presents interactive choices and a free-form answer; it requires client support and dismissal cancels it. A1 can present explicit plan yes/no approval as a native question.
- form: https://opencode.ai/docs/openapi.json#/components/schemas/Form.BooleanField (verified 2026-11-20) — Official V2 schema defines native boolean form fields and session form creation/reply. A4 observed native-question plan go-ahead in this work item; not evidence of a dedicated plan-exit tool.
- permission: https://opencode.ai/docs/permissions#actions (verified 2026-11-20) — question is a permission action on resource *; existing policy and client support determine whether the UI can be used, not product authorization.

- fallback: A1 asks explicit plan yes/no with question and interaction_channel=native_ui when permitted; otherwise use plain text. Separately record stakeholder_decision=go_ahead; tool approval never replaces this product decision.
- lost_guarantee: No guaranteed dedicated plan transition or universal interactive form availability; the product implementation gate remains mandatory.
- reason: The positively verified path is a generic permission/client-dependent form, not an assumed purpose-built mode-transition widget; no dedicated tool existence or absence is claimed.

### question_ui — partial

question pauses execution for choices and free-form answers; interactive client support and permission are required.

- docs: https://opencode.ai/docs/tools#question (verified 2026-11-20) — A client must support the interactive form; dismissing cancels the question; question uses its own permission action.

- fallback: Only A1 uses stakeholder UI; ask in plain text if question is unavailable, denied or dismissed.
- lost_guarantee: Structured interactive questions are not unconditional.
- reason: Tool exposure/client capabilities vary; shipped general/explore subagent permissions do not permit all question use.

### real_subagents — supported

subagent starts a configured child session and reports asynchronously to the parent.

- docs: https://opencode.ai/docs/tools#subagent (verified 2026-11-20) — subagent takes agent ID, description and complete prompt; returns sessionID immediately and parent receives reports when child goes idle.

### security_command_execution — partial

Shell rules and scanner errors can block execution; allowed shell runs with the host user's authority.

- docs: https://opencode.ai/docs/permissions#directories (verified 2026-11-20) — Shell has host filesystem/process/network authority; command-directory inference is best-effort. Scanner rejects syntax it cannot safely analyze.

- fallback: Honor existing policy; stop/escalate blocks; no adapter shell allowlist or grants.
- lost_guarantee: No OS-enforced containment of allowed shell command effects.
- reason: An allowed process is not confined by canonical story boundaries or directory inference.
- security.boundary: Scanner and command permission checks, not an OS process sandbox.
- security.conditions: Effective ordered policy and saved approvals; base defaults allow tools, later denials/policies can constrain them.
- security.enforcement: tool_policy

### security_destructive_operations — partial

Command/edit denials and policy hard-denies can stop matching destructive actions, not every allowed process effect.

- docs: https://opencode.ai/docs/permissions#scanner (verified 2026-11-20) — Scanner checks extracted commands and paths; matching denials/policies block requests, but host command authority and best-effort inference remain.

- fallback: Require canonical authorization, preserve user denials and avoid any bypass.
- lost_guarantee: No blanket prevention of destructive effects within allowed authority.
- reason: Allowed commands/edits can destroy accessible data regardless of prompt intent.
- security.boundary: Matching tool/command policy, not a universal semantic classifier or OS read-only boundary.
- security.conditions: Current deny rules and policies; default broad allow does not require destructive-action confirmation.
- security.enforcement: tool_policy

### security_file_access — partial

Native read/edit/external_directory rules check paths; default external access is allowed and shell is not confined.

- docs: https://opencode.ai/docs/permissions#directories (verified 2026-11-20) — External canonical boundaries are checked before read/edit; default allows external_directory; shell path inference remains best-effort.

- fallback: Stay in authorized story paths and never use another tool/path/command to bypass a denial.
- lost_guarantee: Canonical write scope is not an enforced filesystem boundary.
- reason: File-tool denials alone are not an OS denylist for every allowed process.
- security.boundary: File-tool path checks plus best-effort shell scanning, not blanket filesystem isolation.
- security.conditions: User rules/policies; default external paths proceed without prompts unless constrained.
- security.enforcement: tool_policy

### security_high_impact_confirmation — partial

ask waits for client decision and deny blocks; default broad allow and saved approvals may skip new confirmation.

- docs: https://opencode.ai/docs/permissions#approvals (verified 2026-11-20) — once/always/reject are client replies; always saves project-scoped allow patterns that cannot override configured deny; base default broadly allows tools.

- fallback: Keep explicit product go-ahead distinct; stop and escalate denied actions with pending operational records when needed.
- lost_guarantee: Fresh per-action human confirmation is not universal.
- reason: Existing allow rules can authorize high-impact effects without a new decision.
- security.boundary: Effective ask decisions only; not guaranteed human confirmation of every high-impact action or product go-ahead.
- security.conditions: Current user rules/policies and client approval support; adapter changes no permissions.
- security.enforcement: approval_policy

### security_mcp_connectors — partial

MCP actions are server_tool permission checks; nested Code Mode tools still enforce their own rules.

- docs: https://opencode.ai/docs/tools#extensions (verified 2026-11-20) — MCP tool schemas come from connected servers; nested built-in/MCP calls enforce rules, while plugins enforce the permissions they assert.

- fallback: Emit no MCP/settings/grants; use only existing permitted tools and escalate blocked operations.
- lost_guarantee: No adapter-provided remote connector sandbox or account-scope restriction.
- reason: A local tool policy cannot confine remote connector effects or supply absent plugin checks.
- security.boundary: Client tool-call checks, not containment of remote MCP servers or guarantees about plugin-declared checks.
- security.conditions: Existing user MCP connections/credentials, tool rules, remote authorization and plugin behavior.
- security.enforcement: tool_policy

### security_network_access — partial

Web tools have URL/query permission actions; allowed shell has host network authority.

- docs: https://opencode.ai/docs/permissions#actions (verified 2026-11-20) — webfetch matches URL and websearch matches query; shell authority warning expressly includes network authority.

- fallback: Honor existing network/tool blocks without adding providers/connectors or retrying via another tool.
- lost_guarantee: Blanket egress isolation is not enforced by adapter instructions.
- reason: Denying a web tool does not confine all networking by an allowed host process.
- security.boundary: Web-tool checks and command policy, not an OS egress firewall for allowed shell or remote service effects.
- security.conditions: Effective user permissions/policies, tool exposure and host network access.
- security.enforcement: tool_policy

### security_secret_access — partial

Default read rules ask for .env/.env.* and allow .env.example; these are tool checks, not all-secret isolation.

- docs: https://opencode.ai/docs/permissions#defaults (verified 2026-11-20) — Base policy asks for matching environment-file reads; shell otherwise retains host authority and user policies can change tool access.

- fallback: Never inspect credentials; obey user security controls and report blocked actions.
- lost_guarantee: No universal OS-enforced protection of all secrets.
- reason: Not all secrets are .env files and allowed shell has host credential/filesystem authority.
- security.boundary: Sensitive environment-file read approval, not a secret store or credential isolation sandbox.
- security.conditions: Effective read/shell policies and existing host account authority; adapter emits no overrides.
- security.enforcement: tool_policy

### skill_discovery — supported

Native project/user skill roots are recorded in installation; compatibility roots are also searched.

- docs: https://opencode.ai/docs/skills#discovery (verified 2026-11-20) — .opencode/skills and ~/.config/opencode/skills are native sources; discovery stops inside a directory containing SKILL.md and skips hidden paths/node_modules.

### skill_format — supported

Directory SKILL.md advertises instructions with progressive disclosure; supporting files are read on demand.

- docs: https://opencode.ai/docs/skills#create (verified 2026-11-20) — Directory form gives scripts/references a private base directory; description advertises the skill and the skill tool loads its body.

### token_usage — partial

Native host/client stats expose usage; permitted shell retrieval returns output to the agent, while aggregate counters do not guarantee exact workflow attribution.

- docs: https://opencode.ai/docs/cli/commands/#stats (verified 2026-11-20) — opencode stats supports --json, --project ., --models and --cost. A4 observed successful opencode stats --json --project . without permission changes; this is scoped aggregate readout, not this retry's exact step usage.
- retrieval: https://opencode.ai/docs/tools#shell (verified 2026-11-20) — shell returns command output to the agent under existing shell permissions. Thus a permitted stats readout can be visible to the agent; no grants or observer are implemented by this data file.
- stats_schema: https://opencode.ai/docs/openapi.json#/components/schemas/SessionStats.Info (verified 2026-11-20) — GET /api/experimental/session/stats aggregates local sessions with project/time filters; tokens include input/output/reasoning/cache read/write. session.step.ended also has tokens, but a native model step is not automatically a Product Coach workflow step.

- fallback: Use token_usage_source=native only for actual supplied native counts with established actor/step attribution; otherwise record unavailable. Never difference shared/project/session aggregates to manufacture exact actor/step usage.
- lost_guarantee: No universal automatic model-context visibility or exact per-actor/workflow-step allocation; a successful stats readout is not native conformance evidence.
- reason: Retrieval requires existing permissions, client/API availability and attributable records; project stats aggregate root and child sessions rather than isolate Product Coach actor/step usage.

