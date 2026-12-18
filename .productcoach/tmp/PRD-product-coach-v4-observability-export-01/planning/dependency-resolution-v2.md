# W4.2 — A4 dependency resolution v2 (proposal, not adoption)

## 1. Authority, preserved rejection and review target

- Work: `PRD-product-coach-v4-observability-export-01`; date `2026-12-10`.
- Project / live W4 source:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- A4 context `ses_da4531ed9ffesQXmSRjU7NBLNr`, execution `subagent`,
  independence `not_required`; requested `github-copilot/gpt-6.1-sol#high`,
  actual inherited `openai/gpt-6.1-sol`, tier `deep-reasoning`, source `project`,
  profile `default`. No native per-role selection/conformance claim.
- Current authorized writes: this file, `architecture.md`, own telemetry only.
  No product/config/PRD/PID/stories, installation, Docker, native/browser run,
  home/global write, snapshot refresh, commit or new/polled agent.
- Future W5/W6 root remains
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  This W4 correction does not require checking/bootstraping that snapshot.
- Read original A5 and A7 review/vote contributions and A3 pre-review.
  A5 and A7 **reject iteration 1 of the original set**; preserve both votes,
  feedback and original proposal verbatim. Usage-limit resumptions do not add
  a replan or evidence round. Revision v2 is the correction of that rejection,
  not an erased first attempt.
- Original proposal SHA256:
  `3684435a49e0b65558a793d449961f2b123f58dfdae397f86b12401e6a29a118`;
  architecture reviewed originally:
  `22b474d6203dbd5f31a8252e823f16a5789fde890ec7377cd66eee0f4c98870c`.
  Neither old vote applies as approval of this revision.

**dependency_evaluation_gate: opened; decision: continue-search.**
A4 recommends this concrete revised set for attributable A5/qa_security review.
No committee unanimity or `adopt-third-party` result is recorded. D1's native
choice is resolved below; the aggregate third-party gate remains open.
Review target is §2's exact set **plus the mandatory §§3–8 profiles and current
architecture**, not the base image tags alone. Full document/architecture
hashes accompany the handoff; set hash is reproducible independently.
Current architecture SHA256:
`89ce46de507285454b5b26f9588dfabd5d6a61d86682dea7dca1c404608ed740`.
This resolution's full-file hash is provided externally to avoid self-reference.

## 2. Exact candidate-set-v2

The following single JSON block is the normative dependency identity.
Hash rule: parse this block, serialize UTF-8 with Python
`json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`,
no terminal newline, SHA256. Arrays retain order. The set hash excludes this
prose and avoids self-reference; reviewers also identify the full documents.
All `sha256` values below omit the `sha256:` prefix.

```json
{
  "schema": "pc_dependency_candidate_set.v2",
  "work_id": "PRD-product-coach-v4-observability-export-01",
  "revision": 2,
  "targets": ["linux/amd64", "linux/arm64"],
  "images": [
    {
      "name": "grafana/grafana:13.4.0",
      "index_sha256": "0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2",
      "amd64_sha256": "39ea0b320e028714b493a24fe8b3fc6223bbced72c3af22016fa485e74c0d2f5",
      "arm64_sha256": "29478ca8425f05ea44b0ddb1499d8fa856dcdbe272bf0ca2a225645d9436b1f9",
      "derived_recipe": "pc-grafana-13.4.0-r2"
    },
    {
      "name": "postgres:18.7-bookworm",
      "index_sha256": "e742a2668255221388004f3a42b6150a2103f5054ab3a4a93ae9e4f01e551c35",
      "amd64_sha256": "e7213419f07ddec4185ba84d357ab644cf19c52e7ef95ac59ff37cb6c8e1c763",
      "arm64_sha256": "d7248351f1bd64a582662497b1a447f970d384fd386e095e44ef0b8170a69ed7"
    },
    {
      "name": "python:3.14.11-slim-bookworm",
      "index_sha256": "b295aff0442bf828c71e01c8e6f4eab2076635fd84acc31099132efda6baffb7",
      "amd64_sha256": "8113e7fe6bf6713f1db2c837e440008dee31fa8455f28f7cc9b087044436edba",
      "arm64_sha256": "50cd40b67cca53cd2d1a860661893145a5e44e81d3beadcddb9577f0d28e69dc",
      "python_target": "CPython 3.14 conventional glibc, not free-threaded or musl"
    }
  ],
  "datasource": {
    "name": "grafana-postgresql-datasource",
    "version": "14.1.0",
    "source_commit": "d9af7e6f377b2fc002334b6a841d49c45c4b43d2",
    "amd64_sha256": "7c1afcd550ba1887bd5de6d30674e3ce7ccd452c39639e2488db9a53b34d9d27",
    "arm64_sha256": "f5a207aa40b516b25ee07d0f15986eedf95949c98776b8f056ca9968b90a914f"
  },
  "receiver_wheels": [
    {
      "file": "gunicorn-27.0.1-py3-none-any.whl",
      "sha256": "378b26b9a38adcf4592f28828233c1716acc55e833ea06bf48719782efaa0d10"
    },
    {
      "file": "psycopg-3.3.10-py3-none-any.whl",
      "sha256": "a0c6910e905c0bf28ece8a5c6374ecacdb21c32938dc376090add4b59b433440"
    },
    {
      "file": "psycopg_binary-3.3.10-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.whl",
      "sha256": "0ab32f513244d792440112e7b3b43e75de9acfb04cd2c2b6e590aaafe6530e92"
    },
    {
      "file": "psycopg_binary-3.3.10-cp314-cp314-manylinux_2_27_aarch64.manylinux_2_28_aarch64.whl",
      "sha256": "e5760c06f67e009734b6c60dfe715ca5bc00779d9b9720cb272011de1837bed3"
    },
    {
      "file": "opentelemetry_proto-1.46.1-py3-none-any.whl",
      "sha256": "434cad6e36f5a009a35805abb0feb3fd7a061a9ab43fcf8b33312d2a550b9793"
    },
    {
      "file": "protobuf-7.37.0-cp310-abi3-manylinux2014_x86_64.whl",
      "sha256": "b711b8fea9ed92527a2239b1fc22b6f70a05ef1d58ff602d4698e35f10b271c7"
    },
    {
      "file": "protobuf-7.37.0-cp310-abi3-manylinux2014_aarch64.whl",
      "sha256": "368db08a4a6eacc7e49aef867bda17fb7c41cf1e96acab55dd199647717a5a9c"
    }
  ],
  "grafana_os_delta": [
    {
      "file": "libssl3-3.5.10-r0.apk",
      "arch": "x86_64",
      "sha256": "f854b75592662f5cf4057386deda2af70b88cf24c688ab516c45bb08039534a4"
    },
    {
      "file": "libcrypto3-3.5.10-r0.apk",
      "arch": "x86_64",
      "sha256": "4d83ddbbfb98473a7a203abcef0388a1ded210d9e08d9605cc3efb1f5904c817"
    },
    {
      "file": "libssl3-3.5.10-r0.apk",
      "arch": "aarch64",
      "sha256": "48f49e5943321632c10d331fe6b27e4e5340df1573f5ee3a42fbe37b63311dc4"
    },
    {
      "file": "libcrypto3-3.5.10-r0.apk",
      "arch": "aarch64",
      "sha256": "98038bb712e8e3e9c89e892760c509c4ae2f48a8052d5a5d10973b69c0379ee2"
    }
  ],
  "host_capability_targets": {
    "opencode": "2.5.0 native local ESM default id/setup, no npm runtime",
    "codex": "0.175.0 rust-v0.175.0 hooks and local stdio MCP 2025-06-18",
    "copilot_cli": "1.0.124 existing host",
    "copilot_api_reference": "2.0.11 host-injected, not separately installed",
    "docker_compose": "existing approved host, not redistributed or upgraded"
  },
  "npm_runtime_dependencies": [],
  "required_profiles": [
    "D1-native-esm-v2",
    "D2-codex-native-issuer-v2",
    "pc-grafana-13.4.0-r2",
    "pc-http-auth-bounds-v2",
    "pc-independent-process-license-v2",
    "A3-preimplementation-sections-4-9"
  ]
}
```

Set SHA256:
`19fec3094423e5ca7e8c2fa9a6713de51d749c02fca071676657215fe5b65266`.

**Unchanged pins:** all three base images, PostgreSQL datasource and five Python
distributions (seven architecture-specific wheel artifacts total). Per target
there are five wheels, not seven Python distributions. A5 §§62–164 supplies
official URLs/metadata and computed wheel hashes; QA §§2/4 corroborates origin
and native-closure evidence. No repeated scans/image investigation here.
Only dependency delta added is the explicit QA Alpine SSL/crypto update;
OpenCode npm installation is removed. Host versions are capability references,
not upgrade orders or redistributable SDKs.

Receiver closure: no Gunicorn extras; psycopg `binary` selects only the matching
psycopg-binary distribution. typing-extensions marker false on Python3.14,
tzdata marker false on Linux. OTel proto requires protobuf>=5,<8. No pool,
packaging, googleapis-common-protos, OTel SDK, tokenizer, ORM or web framework.
Generate/verify service lock with manager and hashes in authorized packaging;
never hand-edit a generated lock or install service deps under `tools/`.
Bookworm glibc satisfies manylinux floors; no cp314t/PyPy/musl substitution.

## 3. SEC-DEP-01 — exact derived Grafana recipe

Recipe identity `pc-grafana-13.4.0-r2`, required on either target:

1. Select the §2 pinned base child manifest matching the build architecture.
   Record original base package/plugin inventory before modifications.
2. Obtain the two exact APKs for that target from
   `https://dl-cdn.alpinelinux.org/alpine/v3.24/main/<arch>/<file>`.
   Verify §2 SHA256 and Alpine signatures using the pinned base's trusted keys,
   with no `--allow-untrusted`. Save inputs/provenance for rebuilding. During
   approved build, install those local files with network disabled
   (`apk --no-network add` of both verified files); no floating apk upgrade/
   repository resolution or startup install. libssl3 requires
   libcrypto3=3.5.10-r0 and the existing musl sonames; libcrypto3 requires only
   existing musl. Solver/package-diff must show exactly these two upgrades,
   no other OS change; conflict/missing input stops, not silent broad upgrade.
3. Inventory plugin roots from the pinned image and resolved plugin.json IDs.
   Omit the effective package directories/manifests for ID **`jaeger`** from the
   derived runtime filesystem, including bundled/preinstall roots if present.
   Freeze this resolved path/inventory list in build provenance. Also omit
   Assistant app if packaged. Do not copy any Jaeger package from the catalog.
   Base lower layers may still contain historical bytes; no claim of erasing
   upstream layer history. Required mitigation is absence from effective
   runtime/load paths plus disabled loader and no configured datasource.
4. Copy only the matching verified PostgreSQL14.1.0 plugin artifact, from
   `https://grafana.com/api/plugins/grafana-postgresql-datasource/versions/14.1.0/download?os=linux&arch=<amd64|arm64>`.
   Check hash, expected ID/version/manifest, architecture and Grafana signature.
   No unsigned-plugin allowance, rebuild of upstream plugin, UI npm toolchain
   or URL with embedded credentials. Catalog says `verified=false`; do not
   relabel that as locally verified before packaging.
5. Bake reviewed configuration/provisioning:
   - `[plugins] disable_plugins=jaeger,grafana-assistant-app`;
     `preinstall_disabled=true`, `preinstall_auto_update=false`,
     `preinstall=` and `preinstall_sync=` empty;
     `plugin_admin_enabled=false`, `plugin_admin_external_manage_enabled=false`,
     `allow_loading_unsigned_plugins=` empty. `GF_INSTALL_PLUGINS` **absent**.
   - No plugin installation/update at start, no writable catalog-admin workflow.
     Fixed installed plugin inventory; PostgreSQL is the only added datasource.
     No Jaeger datasource/Assistant app provisioned; no way to add them via
     plugin-admin APIs in this profile. Ordinary image use forbids pull/build.
   - `[analytics] reporting_enabled=false`, `check_for_updates=false`,
     `check_for_plugin_updates=false`; `[cloud_migration] enabled=false`.
     Disable Faro/frontend export endpoints/instrumentation, Assistant and
     cloud integrations; leave their keys/endpoints unset, no native OTel/
     tracing exporter. Generated admin password, signup/anonymous editing off.
     Only internal PostgreSQL SQL egress required, no catalog/runtime downloads.
6. Emit effective OS/plugin inventories and derived image digest/definition
   hash after approved build, retain base/input hashes and legal/source bundle.
   Assert loaded plugin list has no Jaeger/Assistant, exact PG version, empty
   startup install lists and no outbound install/update; mismatch stops release.
   Do not invent a derived image digest or claim byte-reproducible output now.

**Evidence newly completed, not a rescan:** tagged Grafana13.4.0
`docs/sources/datasources/jaeger/_index.md` uses `[plugin.jaeger]` and
`preinstall_sync=jaeger`; catalog `https://grafana.com/api/plugins/jaeger`
returns slug `jaeger` (numeric catalog record ID812 is not loader ID).
`grafana-jaeger-datasource` is not that ID; its catalog lookup was404.
Tagged defaults.ini states `disable_plugins` prevents loading, including core
plugins. The four exact APKs were GET/read/hashed in memory on2026-12-10;
both stable APKINDEXs identify3.5.10-r0 and dependencies above. No extraction to
disk, installation, imported downloaded code or signature validation executed.

**Advisory disposition (QA evidence reused, no new scan):**
- CVE-2026-88965 advisory is retrievable and corrected ranges include13.4.0.
  Signup disabled remains defense-in-depth, not a claimed missing upstream fix.
- CVE-2026-89048 has no fixed Jaeger package for13.2+ in the reviewed advisory:
  profile eliminates Jaeger load/install/configuration, not just its UI button.
- CVE-2026-111006 corrected ranges do not include13.4.0: empty startup install
  lists, no GF_INSTALL_PLUGINS/no credentialed URLs eliminate the precondition.
- Alpine SSL/crypto3.5.9-r0 is replaced by exact3.5.10-r0. No forced BusyBox,
  zlib, bubblewrap or major-image changes from unrelated CVE name matches.

QA's SBOM matches were **not** a clean runtime scan. Build/dev packages,
source SBOM, shipped JS/backend and actual OS inventory remain distinct.
The reviewed PG/Python native-library exposure controls stay fixed: no arbitrary
DSNs/SQL/extensions/DB/WAL imports, GSS/LDAP services selected by payload or
configurable TLS/CMS/DANE/DTLS inputs. New discrepancy/advisory before release
is re-reviewed, not covered by a blanket "zero CVEs" claim.

## 4. D2 / SEC-TRUST-03 — native Codex sender and issuer contract

### Selected path and bounded protocol

Use the existing host's approved **project-local stdio MCP registration**,
server name `productcoach-observability`, one tool `semantic_record`, backed by
PC-owned `tools/codex_observability_mcp.py`. This is metadata recording/binding,
not a provider tool proxy or general MCP framework. It calls the same safe
combined semantic recorder/ledger as other adapters. There is no shell sender
fallback for establishing native issuer, SDK dependency, HTTP listener,
separate inference call, transport daemon or idle drain. Host starts/stops the
stdio process as an ordinary tool server; it does not send telemetry on a timer.

Codex docs allow command/args stdio in trusted project MCP configuration.
Freeze only JSON-RPC2 stdio **2025-06-18** initialize/initialized, ping, tools/list,
tools/call for this single tool; no resources/prompts/sampling/network/OAuth/
task protocol/experimental discovery. `rmcp-client/src/protocol_mode.rs` in
rust-v0.175.0 defaults Legacy to2025-06-18, not2025-11-25 or2026-07-28.
Unknown methods fail safely; no protocol negotiation upward. Bound every input
line/JSON to64KiB, depth16, one in-flight call per sender, result≤4KiB,
receipt≤2KiB, no stdout logging other than protocol. stderr only safe enum/count.
The JSON Schema accepts allowlisted semantic IDs/enums/counts, never free-form
command/content or caller-supplied native issuer/source/registration IDs.

Dependency evaluation for glue: choose native hooks/host MCP transport first.
PC-specific narrow dispatch/receipt logic is `build-in-house` domain glue using
stdlib json/io/sqlite3; not replacement commodity SDK/HTTP/DB/protobuf engine.
The existing host implements transport discovery/permissions; a full MCP SDK
adds unnecessary dependency closure for this fixed single-tool profile.
If implementation needs a general SDK or broader protocol, reevaluate, do not
silently grow this candidate. This profile needs future conformance fixtures.

### Trusted registration and native issuer

1. Approved setup records exact server registration/source revision,
   absolute PC executable/root, fixed args, packaged file hash, stdio transport,
   trusted project and runtime build identity. `mcp-registration.json` is PC's
   proposed inventory/diff descriptor, **not** a Codex config syntax.
   Apply only documented native project configuration under ordinary trust/
   consent; no global feature toggle or replacement of unrelated MCP/hooks.
   Verify effective registration has no HTTP/remote/proxy override. Location/
   cwd/server name alone do not prove this.
2. Trusted synchronous SessionStart hook creates/reuses an unambiguous local
   native-source epoch for approved registration + native session_id. Store
   random `source_instance_id`, executing runtime revision and invocation
   association. A resumed epoch is reused only with supported continuity;
   conflicting live epochs are ambiguous. Sender resolves that registered epoch
   using host session metadata, not tool arguments. Missing epoch/registration/
   launch ownership prevents native binding; keep safe semantic record and gap.
3. Codex MCP dispatch injects `_meta.callId` from actual call_id and
   `_meta.threadId`/`sessionId` from actual session/thread objects. Sender accepts
   those **host request-level** fields only, never namesakes in tool arguments.
   The approved local stdio channel, protected local registration/ledger and
   host injection establish issuer within the local-user boundary; random
   receipt existence alone does not. No claim against a same-UID attacker able
   to replace launch config/forge hook stdin/read ledger.
4. Store one receipt against
   `(source_instance_id, registration_revision, native_session_id,
   native_thread_id, native_call_id)` plus invocation/project/work/step/actor
   metadata, random nonce, safe semantic event ID, runtime provenance and
   operation (`bind`, `unbind` or record-only). Native IDs derive only from
   request metadata; semantic actor/decision remains producer-owned, not a
   measured role inferred from native agent name. No response before local
   receipt commit. v1 append and ledger are not a fictitious cross-file atomic
   transaction: stable semantic event ID reconciles a crash between commits;
   no duplicate v1 event and no activation until both required commits exist.

### Exact receipt, synchronous acknowledgement and next request

Sender returns an MCP CallToolResult with `isError=false`, `content=[]`,
`structuredContent={"receipt":"<one compact pc_binding_receipt.v1 JSON>"}`.
The receipt string contains only closed-schema IDs/revision/nonce/outcome,
no content or arbitrary extra fields. It is parsed as **one whole JSON value**,
not searched in prose. No trailing text, duplicate keys, second receipt or
multiple JSON values. Receipt echoes actual native session/thread/call and
source instance/revision so all are compared to committed issuer data.

Synchronous PostToolUse hook:

- Require exact qualified native MCP server/tool under approved mapping and
  expected tool type, effective local stdio registration/revision, successful
  supported **whole CallToolResult object**, unique structured receipt. The
  hook's own output is empty success, not receipt/additionalContext/updated
  tool output. Never treat a hook response contract as input control.
- Match host `tool_use_id` to receipt/native `callId`, host `session_id` to
  native session and unique source epoch; use `turn_id` as effective turn
  boundary. Resolve native_thread_id from the committed host-MCP issuer tuple.
  Check optional agent_id against any evidenced spawn mapping. There is **no**
  invented thread_id in PostToolUse and no session→thread default.
- Validate launch/locality independently of the optional
  `tool_target_is_remote`: true is disqualifying; false alone is not sufficient;
  absence needs the approved effective local-stdio proof above. Unknown or
  remotely overridden registration gives no local-ledger lookup/bind.
- Atomically consume/acknowledge `(receipt, issuer tuple)` and activate the
  binding only after synchronous verification. Exact same-context replay is
  idempotent and cannot reopen an ended interval; cross-context reuse fails.
  Two distinct incompatible pending receipts/active scopes for one issuer
  are ambiguous, not last-writer-wins.
- Next PreModelRequest freezes
  `(source_instance_id, thread_id, request_id, attempt_number)` with native
  session/turn/kind, binding ID/revision, source scope, semantic step/actor if
  evidenced and runtime provenance. First use must match acknowledged turn/
  native thread and ordered effective bounds; no racing hook is assumed done.
  Same start replay reuses snapshot; conflicting same key is blocked. Retry/
  fallback has a separate attempt snapshot; old attempt is not rewritten.
  Late PostModelRequest uses that persisted snapshot, never current actor.

The request that **called the registration tool** was already dispatched:
do not retroattribute it. Explicit unbind/step-end or native turn/stop closes
scope. Baseline binding covers the acknowledged PC turn after activation;
continuation to another turn requires a new evidenced PC turn binding, not
session-wide lifetime inference. A dedicated PC-only invocation may retain
broader work scope only with explicit exclusive ownership; ordinary mixed use
does not. No model request per measurement: semantic tool replaces the existing
step recording action; model pre/post hooks capture counters automatically.

### Root, spawn, hosted and negative fixtures

| Case | Accepted evidence / result |
|---|---|
| Root positive | Known local registration/epoch, MCP metadata session S/thread R/call C; PostToolUse S/turn T/tool_use C, one matching receipt. Next PreModelRequest thread R/session S/turn T freezes step binding; native I1000/O200 may yield qualified T1200. Earlier request remains unbound. |
| ThreadSpawn positive | MCP metadata thread C under shared session S, call D; optional Post agent_id must match evidenced child C. Native parent/fork mapping links to R only if actually supplied. Own child receipt + next child model request captures child step; shared session does not donate parent identity/counters. |
| Hosted positive | A hosted issuer exposing the **same approved local stdio path** and real distinct native thread H is resolved by unique call receipt even if Post agent_id is absent. Next model hook must expose matching H/S; explicit child PC binding is required. No fabricated root/parent edge. |
| Hosted/remote not evidenced | If hosted path cannot access/verify that registration/ledger, remote flag true, metadata or matching thread-model hook missing: no precise join. Retain safe known PC-only work/session usage only where independently evidenced, otherwise exclude unknown/mixed usage and report coverage reason. Not blanket all-unavailable for supported local root/spawn. |
| Replay same issuer | Same canonical receipt/call/context ack is no-op, stable semantic/observation IDs and observed timestamp reused. No new usage or new interval. |
| Replay another issuer | Same receipt from another session/thread/call/epoch/project/revision fails, even if copied verbatim; no binding. |
| Malformed/untrusted | Reject truncated receipt, extra text/JSON/keys, duplicated keys/receipts, isError/absent result, changed same-key semantic fields, stale registration or nonce, unknown tool/wrapper/locality, concurrent incompatible scope. No raw error/output retention. |
| Bash/Code Mode/forged meta | Bash string (even valid-looking receipt), long-running Bash with absent post payload, Code Mode result object, receipts printed by arbitrary tools, and caller-supplied native IDs are **not** accepted binding paths. Do not interpret shell scripts/arguments/stdout, search JSON in text or inspect transcripts. |
| Ordering/mixed | Post missing/late vs next Pre, overlapping works/roles, ended interval or cross-turn without renewed PC evidence cannot produce precise scope. Earlier dispatch remains gap; no sharing one aggregate between several works or non-PC. |

Positive and negative source fixtures prove specified adapter logic only.
Real observed root/spawn/provider capture with version/trust/accounting evidence
remains AC-012; fixture success is not native support certification.

### Decisive tagged sources (research already completed, not repeated)

All Codex paths below are under
`https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/`:

- `core/src/mcp_tool_call.rs:646–677,1526–1537,1640–1671`: host-injected
  callId/threadId/sessionId, independent of model-selected tool arguments.
- `core/src/session/session.rs:686–694`: concrete thread distinct from shared
  root/descendant session. `core/src/hook_runtime.rs:399–423,1199–1227`:
  spawn agent mapping is conditional, not universal hosted-thread evidence.
- `core/src/tools/context.rs:185–259`: MCP PostToolUse serializes full
  CallToolResult; `521–579`: Bash truncable string/omission vs distinct Code
  Mode object. `core/src/tools/handlers/mcp.rs:614–663` links tool_use_id to
  actual call_id.
- `hooks/schema/generated/post-tool-use.command.input.schema.json`:
  session/turn/tool_use, optional agent, no thread. Adjacent
  `model-request.command.input.schema.json`: real thread/session/request/attempt.
- `rmcp-client/src/protocol_mode.rs`: legacy MCP2025-06-18.
- `https://developers.openai.com/codex/mcp.md`: approved stdio command/args
  registration. These are documentary capability targets, not installed runs.

## 5. D1 / SEC-DEP-02 — OpenCode native interface selected

`decision=use-framework-native` for this integration choice.
Local ESM JavaScript `index.js` default `{id, setup}`; server-only uses host `ctx`,
JSON Schema literals and built-in runtime facilities. **Zero npm runtime
imports, dependencies, peers, resolver, @opencode/plugin adoption or npm lock.**
Optional own package.json declares only module/exports metadata, no dependencies.
No typecheck/build tool installation is hidden inside this decision.

The prior package boundary with package-lock.json is superseded in architecture
§4; host capability target remains2.5.0. Feature-detect subscriptions/tool
registration/cleanup/abort; unsupported host degrades and never self-upgrades.
Scope by registered session, not plugin location. Accounting and late snapshots
unchanged. No TUI/GUI host changes or copied SDK.

Sources already checked with mandatory OpenCode skill:
`https://opencode.ai/docs/build/plugins/server` default-export compatibility;
`https://opencode.ai/docs/build/plugins` local entrypoints;
v2.5.0 `packages/plugin/src/promise/plugin.ts:69–76` define returns object,
`packages/core/src/plugin/module.ts:97–109,184–201` accepts/adapts default
id/setup without brand. A5 and QA independently corroborate this; neither old
vote automatically approves the new set. Optional npm UI peers never justified
ignoring normal dependencies; **the package itself is now removed**.

Copilot remains host-injected API reference2.0.11, no SDK install. No
model.call_started in researched schema; assistant.usage lacks universal turnId.
Keep accounting-origin dedup and coarse PC-only scope where no keyed usage→turn
join exists. ParentId chronological, not causal; native agentId is not PC actor.
Forwarded original usage and parent reconciliation are not extra additive leaves.

## 6. SEC-HTTP-04 and origin authentication — selected policy

Mandatory exact contract is **architecture §14**, included in this review:
sync2 workers/1 thread, timeout5/graceful5/backlog8/keepalive0; strict bounded
headers/parser/body/decompression/JSON and post-fork per-worker DB timeouts.
Sync processing has no in-request heartbeat; tagged Gunicorn27.0.1
`gunicorn/workers/sync.py` and `gunicorn/arbiter.py:603–622` support kill of
silent worker (SIGABRT then SIGKILL), unlike an invented gthread total deadline.
Bytes do not alone bound slow headers/body. Preauth and application handling
share the worker occupancy bound; queued clients have helper total1s deadline.
Finite resource/recycle bounds are not DoS immunity or strict request SLA.
Tagged deploy docs explicitly warn sync direct slow-client DoS; residual
continuous same-machine flood availability is reported, not called solved.

WSGI OTLP errors are fixed safe google.rpc.Status JSON message profile,
application/json and413 for oversize, no details/common-protos package.
Pre-WSGI parser/kill may disconnect; retry uncertainty/dedup handles it. 200{}
only after durable atomic COMMIT. No full general-purpose OTLP conformance claim.

Server authentication is also fixed in architecture§14: private separate
Kproof/Kingest; fresh nonce-only challenge with HMAC-SHA256/constant-time verify
**before any capability or observation POST**, bounded exact loopback endpoint,
no ambient proxy/redirect. Health instance ID alone never authorizes a send.
Because sync closes connections, challenge is not channel-bound; require current
verified registered Docker publication/container generation plus lifecycle
lease through drain, no reusable proof after restart. A fake first occupant,
wrong key/nonce/definition, unknown ownership, redirected endpoint or changed
generation blocks send. No promise against same-UID/Docker-admin interception/
key theft/lifecycle races, no invented TLS and no secret in challenge/URL/log.

Privacy/security implementation obligations remain concrete:
selection before combined v1 append/ledger/subprocess; bounded opaque registered
IDs; no content hashes or arbitrary exceptions; receiver closed body allowlist,
unknown envelope fields only discarded; reject unexpected/null Origin and exact
Host mismatches, no CORS/preflight bypass; DB reader SELECT on pc_read only,
no PUBLIC CREATE/file/program roles, fixed SQL variables via sqlstring/bind
parameters, no raw identifiers/DSN input. No provider/home/project/Docker-socket
mounts, host network/privilege or shared native credentials. Setup dry-run/diff/
fresh consent and existing trust preserved. No TTL/automatic deletion.

## 7. Legal/source and native-closure packaging contract

Adopt QA's **compliant independent-process distribution route**, not a waiver
request or assertion that AGPL/LGPL are permissive:

- Preserve Grafana/plugin AGPLv3 notices; distribute exact Corresponding Source,
  build/install scripts and modifications matching binaries/derived recipe.
  Source accompanies distribution or equivalent accessible source with clear
  instructions, not a mutable main link. Modified AGPL remote-interaction
  versions additionally offer source under§13; observations/private user data
  are never "source" to publish.
- Psycopg/binary LGPL-3.0-only: include LGPLv3 **and incorporated GPLv3**, notices,
  exact library/source/modifications and compatible dynamic replacement/rebuild
  instructions. Do not seal against replacement or prohibit debugging/reverse
  engineering modifications; otherwise fulfill applicable relink/Application
  Code route. No automatic relicensing of unrelated consumer/PC code claimed.
- Native closure needs own source/notices/licenses, including libpq18.7 and
  its GSS-default patch, OpenSSL3.5.10, Kerberos1.22.2, OpenLDAP2.6.16 and
  architecture-specific SASL/keyutils/com_err/crypt documented by QA. Their
  partial auditwheel SBOM is not exhaustive or a clean scan. Save exact native
  build recipe/patches and verify effective inventory before distribution.
- Preserve MIT/Apache2/BSD3/PSF/PostgreSQL and transitive OS notices/required
  sources; Apache NOTICE where present. Keep package/source map alongside
  distribution. Do not change PC license or assume a nonexistent root EULA.
  Existing Docker/Codex/Copilot hosts are not redistributed.

These are viable deliverables within packaging/review, not an unexplained
stakeholder license blocker. Any future embedding/copying/linkage outside these
boundaries needs new review. No source bundle/notices have been built now.

## 8. UI/UX incorporation, traceability and finite handoff

A3 returned `ui-ready-for-visual-implementation`, `blocking_ux_findings=[]`.
This is static documented fit, not actual accessibility/UI validation.
Architecture§15 incorporates A3§§4–9 concretely: eight supplied views, qualified
selectors and repeated URL params, analytical filters distinct from detail
focus, from/to/timezone/back/reset, same-response frame query_as_of/scope,
superior-scope coarse warnings, applicable status/filter handling, full
population arithmetic/nulls/orthogonal states, required logical/physical tables
and optional graph. All seven manual visual checks and ownership are preserved:
A6 real capture, A3 decision, fresh independent A7 validation, A8 code review;
browser/E2E still not authorized. No new UX blocker, requirement or story added.

| Original finding | v2 correction | Realization/evidence still future |
|---|---|---|
| A5 B1/D1, SEC-DEP-02 | §5 + architecture§4/7: remove npm adoption/lock, native2.5.0 target | Installed local plugin discovery/cleanup and native counters |
| A5 B2/D2, SEC-TRUST-03 | §4: approved local stdio native issuer, exact receipt/join/order and positive/negative root/spawn/hosted scope | Source fixtures + authorized native observed/provider evidence |
| SEC-DEP-01 Jaeger/catalog/URLs | §3: actual ID jaeger omitted/disabled, startup installs/admin off | Effective filesystem/plugin list/config/no outbound download |
| SEC-DEP-01 Alpine | §2/3: four exact3.5.10-r0 APK hashes, offline two-package delta | Signature/solver/inventory/derived digest verification |
| QA health identity §6 | Architecture§14 + §6: challenge before secrets/metadata, verified generation/lease | Fake listener/nonce/replay/restart/ownership negative tests |
| SEC-HTTP-04, OTLP errors | Architecture§14 + §6: sync finite occupancy/queue/parser/DB and safe Status | Trickle/preauth/oversize/kill/atomic lost-ack replay tests |
| QA licenses/native closure | §7 preserves source/notices/replacement and limited native threat profile | Build/distribution inventory/legal source review |
| UI-PRE-01..05 | Architecture§15, delivered A3 pre-fit, manual gates retained | VIS-01..07 real manual evidence/post-review |

**Finite residual, ordered, not new product-definition blockers:**
1. A5 and qa_security issue their own attributable votes on §2 set hash + full
   resolution/architecture revision. A4 consolidates under existing W4.2 loop;
   no adoption until unanimous required committee result. This document does
   not cast their votes or convert old rejects into approvals.
2. A2/A4 agree definitive vertical contents/acceptance/story_content_ref and
   shared ownership/resource sequencing; F+V1 remains recommendation, not
   PO-approved stories. A1 handles W4.6 freshness/presentation/go-ahead.
3. Only after authorization, W5 packages exact locked artifacts/derived image
   and legal/source inventory; mismatch invokes bounded re-review, not silent
   version changes. W6 fresh validation proves durability/SQL/auth/privacy/
   native scope and manual UI separately; no synthetic/native equivalence.

No scans, native run, Docker build/start, browser, dependency installation or
source implementation was executed for this correction. No PRD/PID/status/
standards/story/config/runtime snapshot changed. Original rejection and evidence
remain intact. Deliver these two artifacts/hashes to coordination; do not
launch or poll review agents from this context.

## 9. Own telemetry continuity

Existing finalization start: event `81ab3f0a8fc045d49b1800d2c174259d`,
span `w42-a4-resolution-v2-finalization-20261210-01`. That span alone was closed
via tools/telemetry.py, event `cabdce08486b4d26b30aba0444b3fcab`,
outcome completed, token_usage_source unavailable, no counters or errors.
No new start/round was created on resumption. Its existing
iteration2 records correction after the original rejection, **not** an extra
round caused by this resumption; original participant votes stay iteration1.
Completed means A4 documentation delivered, not W4.2 adoption/W4.6 completion.
