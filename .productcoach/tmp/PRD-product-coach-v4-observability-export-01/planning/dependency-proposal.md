# Dependency proposal — W4.2 input, NOT adoption

## Control and decision state

- Work: `PRD-product-coach-v4-observability-export-01`.
- Project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Owner: Tech Lead (A4), context `ses_da4531ed9ffesQXmSRjU7NBLNr`;
  date 2026-12-09; `execution_mode=subagent`, `independence=not_required`.
- Inputs: READY PRD; `architecture.md`; `standards-effective.json` (valid);
  `product-acceptance-input.md` (A2 proposal, not final story approval).
- Permitted destination: this temporary planning artifact only, alongside the
  other two requested outputs. No dependency file, code, configuration, home,
  runtime snapshot, image/package installation or Docker service was changed.
- `dependency_evaluation_gate: opened`.
- `decision: continue-search` — evidence/independent committee review pending.
- `proposed_next_decision: adopt-third-party` only for the exact accepted set
  below **after** attributed unanimous proposer_engineer/A4/qa_security votes.
  No committee vote has been created; neither overlay's judgment is inferred.
- `framework_target_ref`: existing Python-stdlib tools and unittest; generated
  thin adapters; Grafana OSS as required presentation framework.
- `runtime_target_ref`: host's existing Python/Docker/Compose and harnesses;
  isolated receiver Python 3.14.11, PostgreSQL 18.7 and Grafana 13.4.0 containers.
- W5/W6 operating snapshot remains
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`;
  same project/work/root tuple for all future roles. No refresh in flight.
- Provenance evidence below was obtained by read-only HTTP documentation/
  registry/release queries; OSV POST requests were read-only vulnerability
  lookups. No binaries/wheels/plugin archives were installed or executed.

## 1. Native/first-party options considered first

1. **Host Python stdlib** supplies JSON/HTTP/SQLite/UUID/time/process/locking.
   Keep `tools/` free of third-party imports/runtime requirements under
   STD-STK-001. No OTel SDK, requests, PyYAML, ORM, tokenizer or SDK convenience
   dependency in helpers. Existing semantic v1 validation/record/report remain.
2. **Grafana first-party PostgreSQL datasource** supports SQL table/time-series/
   variables/provisioning against real PostgreSQL. This avoids implementing a
   query server or PostgreSQL wire protocol. First-party here means Grafana's
   own integration, not “no dependency evaluation needed”.
3. **Grafana native UI** supplies tables, charts, time/variable controls,
   state timeline and Node graph. Required logical/physical trace tables do
   not require a plugin. Native accessibility still needs actual review.
4. **Native harness surfaces**: OpenCode V2 public plugin/events; Codex native
   model/tool/lifecycle hooks; Copilot CLI-owned, host-injected extension API.
   Do not add a standalone Codex/Copilot session SDK or raw exporter, parse
   transcripts, replace the host or enable a background transport worker.
5. **Receiver protocol plumbing**: stdlib has neither a PostgreSQL driver nor
   generated OTLP message implementation; `http.server` is not the selected
   production server. Propose isolated Gunicorn + Psycopg + official protobuf
   bindings rather than handwrite HTTP parsing, DB wire framing or binary OTLP.
   Two routes do not need FastAPI/Flask/ASGI/ORM and their dependencies.

STD-STK-001 scope is protected: service packages under `observability/` are new
product-deployment dependencies, not replacements for the current host tooling
stack. PRD 793–800 explicitly allows isolated glue/service packaging while
requiring stdlib tools. If security/standards review interprets the standard more
broadly, seek a separately approved scoped clarification; no silent exception.

## 2. Exact proposed candidate set

All versions below are **stable, concrete candidates**, not aliases `latest`,
`main`, beta/dev/RC or automatic host upgrades. Releases published near this
research date need particularly careful independent verification. Registry
digests/hashes below are research observations, not verified downloaded content.

### A. Grafana OSS 13.4.0 + first-party PostgreSQL datasource 14.1.0

- Candidate image:
  `grafana/grafana:13.4.0@sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2`.
- Official sources:
  [download](https://grafana.com/grafana/download/13.4.0),
  [repository/release v13.4.0](https://github.com/grafana/grafana/releases/tag/v13.4.0),
  [registry tag](https://hub.docker.com/v2/repositories/grafana/grafana/tags/13.4.0),
  [license](https://github.com/grafana/grafana/blob/v13.4.0/LICENSE),
  [PostgreSQL docs](https://grafana.com/docs/grafana/latest/datasources/postgres/),
  [provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/).
- Release API reports `prerelease=false`, published 2026-12-08. Registry has
  amd64 and arm64 manifests. Choose OSS image, not `grafana-enterprise`.
- Visible license: AGPL v3 in tagged source; preserve notices/source obligations,
  review container composition/distribution and any modifications. No assumption
  of “permissive because open source”; qa_security must assess visible fit.
- Important current behavior: Grafana **13.2+ externalizes/preinstalls** its
  PostgreSQL datasource and by default updates unpinned preinstalled plugins
  on restart. A base image tag alone does not freeze it.
- Exact first-party plugin candidate: `grafana-postgresql-datasource@14.1.0`.
  [repository](https://github.com/grafana/grafana-postgresql-datasource),
  [stable release](https://github.com/grafana/grafana-postgresql-datasource/releases/tag/v14.1.0),
  [official version metadata](https://grafana.com/api/plugins/grafana-postgresql-datasource/versions/14.1.0),
  [license](https://github.com/grafana/grafana-postgresql-datasource/blob/v14.1.0/LICENSE).
  Release `prerelease=false`, published 2026-12-08; official catalog active,
  `signatureType=grafana`, signed by Grafana Labs. Catalog's separate
  `verified=false` must not be rewritten to “verified downloaded artifact”.
- Plugin release commit `d9af7e6f377b2fc002334b6a841d49c45c4b43d2`.
  Compatibility metadata `grafanaDependency >=12.3.0-0`; 13.4.0 satisfies it
  without choosing a prerelease. Tagged plugin license AGPL v3.
- Official catalog package SHA256:
  - Linux amd64 `7c1afcd550ba1887bd5de6d30674e3ce7ccd452c39639e2488db9a53b34d9d27`.
  - Linux arm64 `f5a207aa40b516b25ee07d0f15986eedf95949c98776b8f056ca9968b90a914f`.
  - [download endpoint](https://grafana.com/api/plugins/grafana-postgresql-datasource/versions/14.1.0/download).
  Packaging selects the actual container architecture, verifies the exact
  package hash/signature and embeds it in a derived image during approved
  initial build/setup. No catalog fetching when ordinary work starts.
- Disable preinstall auto-updates, update/plugin-update checks, usage reporting
  and unrelated Assistant/Cloud behavior. Tagged
  [defaults.ini](https://github.com/grafana/grafana/blob/v13.4.0/conf/defaults.ini)
  confirms `preinstall_auto_update=true` and reporting/update checks by default.
  Final effective config/image content must prove they are off.
- Vulnerability evidence: Grafana v13.4.0 release notes explicitly say
  “Fix CVE-2026-88965”. Attempted per-CVE advisory URL returned 404: **full
  affected-range/mitigation evidence remains open**, not “no vulnerabilities”.
  [official advisory index](https://grafana.com/security/security-advisories/)
  and final image SBOM/OS package inspection are required.
- Plugin v14.1.0 notes fix cross-spawn for CVE-2026-137199. That establishes
  a published fix claim, not absence of all plugin/Go/npm transitive risks.
- Documentation assessment: primary SQL/provisioning and package metadata are
  sufficient for design; no runtime query/accessibility validation yet.
  Community popularity is not adoption rationale.

### B. PostgreSQL 18.7 (maintained stable branch)

- Candidate image:
  `postgres:18.7-bookworm@sha256:e742a2668255221388004f3a42b6150a2103f5054ab3a4a93ae9e4f01e551c35`.
- Official sources:
  [versioning/support](https://www.postgresql.org/support/versioning/),
  [18.7 notes](https://www.postgresql.org/docs/18/release-18-7.html),
  [security](https://www.postgresql.org/support/security/),
  [license](https://www.postgresql.org/about/licence/),
  [Docker Official Image docs](https://hub.docker.com/_/postgres),
  [image sources](https://github.com/docker-library/postgres),
  [registry tag](https://hub.docker.com/v2/repositories/library/postgres/tags/18.7-bookworm).
- Latest **major** stable listed is 19.0 (2026-11-19); choose current maintained
  18.x minor **18.7**, supported until 2030, rather than take a new major for no
  requirement benefit. Do not describe 18.7 as the newest PostgreSQL major.
- Origin distinction: upstream PGDG server, Docker Official Image packaging;
  “official image” is not a signature/SBOM audit. Registry reports active
  amd64/arm64 among other architectures; no OS matrix is proposed.
- Visible PostgreSQL License (BSD/MIT-like), packaging/OS notices separate.
- Official security table lists multiple fixes in 18.7, including
  CVE-2026-120154 and CVE-2026-120151. Review complete affected ranges against
  the image, not only upstream version; no unmitigated-risk approval here.
- Configuration: persistent data mount using PG18 documented layout,
  fsync/synchronous_commit enabled, atomic observation+unique-index transaction;
  no retention jobs/time-series extension. Separate reader/writer/Grafana DB
  roles; no published DB port or superuser query credentials.
- Rationale: ordinary SQL/native Grafana query route and mature durable commit/
  uniqueness semantics satisfy the unusual ack requirement more simply than
  Collector+multiple telemetry stores. No PostgreSQL protocol implementation
  in Product Coach.

### C. Isolated receiver base Python 3.14.11

- Candidate:
  `python:3.14.11-slim-bookworm@sha256:b295aff0442bf828c71e01c8e6f4eab2076635fd84acc31099132efda6baffb7`.
- [upstream release](https://www.python.org/downloads/release/python-31411/),
  [downloads/stable list](https://www.python.org/downloads/),
  [Docker Official Image](https://hub.docker.com/_/python),
  [packaging repository](https://github.com/docker-library/python),
  [registry tag](https://hub.docker.com/v2/repositories/library/python/tags/3.14.11-slim-bookworm).
- 3.14.11 is stable maintenance published 2026-12-08; latest stable upstream
  is 3.15.3, not selected merely because newest. PyPI evidence includes cp314
  Psycopg-binary wheels, making 3.14 a concrete compatible target.
- Python Software Foundation license plus included third-party/OS components.
  [license](https://docs.python.org/3/license.html). Need final image SBOM and
  distro/libssl findings. Release notes are not a complete vulnerability scan.
- This is container base only; no host Python install/upgrade is requested.

### D. Container-only receiver libraries

| Candidate exact pin | Origin / registry / documentation | Visible license; dependency closure |
|---|---|---|
| `gunicorn==27.0.1` | [PyPI version](https://pypi.org/pypi/gunicorn/27.0.1/json), [repo](https://github.com/benoitc/gunicorn), [docs](https://gunicorn.org/), [release notes](https://gunicorn.org/news/) | MIT. Python >=3.10; no required base runtime deps in queried Requires-Dist (extras are not selected). No gevent/http2/fast/testing extras. |
| `psycopg==3.3.10` + `psycopg-binary==3.3.10` (`psycopg[binary]`) | [PyPI](https://pypi.org/pypi/psycopg/3.3.10/json), [binary registry](https://pypi.org/pypi/psycopg-binary/3.3.10/json), [repo](https://github.com/psycopg/psycopg), [docs](https://www.psycopg.org/psycopg3/docs/), [tag license](https://github.com/psycopg/psycopg/blob/3.3.10/LICENSE.txt) | LGPL-3.0-only per PyPI and tagged license; separately review dynamically loadable library, redistribution/relinking/source requirements. Binary bundles libpq and related native libraries: need their exact build/SBOM/licenses/security, not just Python package audit. No pool/test/dev extras. |
| `opentelemetry-proto==1.46.1` | [PyPI](https://pypi.org/pypi/opentelemetry-proto/1.46.1/json), [official repo](https://github.com/open-telemetry/opentelemetry-python), [OTLP spec](https://opentelemetry.io/docs/specs/otlp/) | Apache-2.0. Generated official messages only, no OTel SDK/exporter/Collector. Requires `protobuf>=5,<8`, pinned below. |
| `protobuf==7.37.0` | [PyPI](https://pypi.org/pypi/protobuf/7.37.0/json), [official repo/release](https://github.com/protocolbuffers/protobuf/releases/tag/v37.0), [JSON mapping](https://protobuf.dev/programming-guides/json/) | BSD-3-Clause per PyPI; no required dependencies listed. Stable release `v37.0`, prerelease=false, published 2026-12-09. Generated Python package version uses 7.x numbering. |

Version compatibility: Python 3.14.11 satisfies all >=3.10 constraints;
Psycopg conditional typing-extensions is only Python<3.13, Windows tzdata not
selected in these Linux containers; both packages still pinned explicitly.
opentelemetry-proto 1.46.1 accepts protobuf 7.37.0. Actual resolver/import tests
and full hash locks in the final container are future evidence, not performed.

Example exact official PyPI wheel SHA256 observations (not a complete lock):

- gunicorn 27.0.1 py3-none-any:
  `378b26b9a38adcf4592f28828233c1716acc55e833ea06bf48719782efaa0d10`.
- psycopg 3.3.10 py3-none-any:
  `a0c6910e905c0bf28ece8a5c6374ecacdb21c32938dc376090add4b59b433440`.
- psycopg-binary 3.3.10 cp314 Linux amd64:
  `0ab32f513244d792440112e7b3b43e75de9acfb04cd2c2b6e590aaafe6530e92`;
  Linux arm64:
  `e5760c06f67e009734b6c60dfe715ca5bc00779d9b9720cb272011de1837bed3`.
- opentelemetry-proto 1.46.1 py3-none-any:
  `434cad6e36f5a009a35805abb0feb3fd7a061a9ab43fcf8b33312d2a550b9793`.
- protobuf 7.37.0 Linux arm64 ABI3:
  `368db08a4a6eacc7e49aef867bda17fb7c41cf1e96acab55dd199647717a5a9c`.
  Actual selected wheel/architecture and all hashes still need a locked set;
  don't pin a macOS wheel for a Linux container.

PyPI version metadata returned empty `vulnerabilities` for all five packages.
Exact-version [OSV query](https://api.osv.dev/v1/query) returned no advisories
for those five on 2026-12-09. This is limited database-visible evidence, **not**
independent security approval, transitive/native-lib scan or proof of safety.
Gunicorn strict request/header/body limits, no permissive parser compatibility
flags, no trust in arbitrary forwarding headers and safe logs remain necessary.

Commodity/domain split: HTTP server/PG driver/generated protocol messages are
third-party; PC privacy allowlist, source/correlation/accounting mappings and
atomic final-store acknowledgment logic are product-specific in-house code.
Do not treat their implementation as a general-purpose Collector fork.
OTLP JSON hex IDs/numeric enums/unknown-envelope-field rules differ from plain
protobuf JSON; documented thin mapping and conformance fixtures are mandatory.
Canonical PC body remains strictly validated; no partialSuccess ack.

### E. OpenCode adapter package and host capability targets

- Actual new package candidate: `@opencode/plugin@2.5.0`, MIT,
  [official V2 docs](https://opencode.ai/docs/build/plugins/server),
  [repo/release](https://github.com/anomalyco/opencode/releases/tag/v2.5.0),
  [npm version metadata](https://registry.npmjs.org/@opencode/plugin/2.5.0).
  Stable release published 2026-12-09; npm stable tag at research time 2.5.0.
  Explicit pin, not docs' illustrative `latest`.
- npm `dist.integrity`:
  `sha512-wU8OO4hwgK5KzGvE4jSmWZTsuIpjTN8QrD5GnU+U6l7OyGGG7jMrwUj9upY7riCsXKwQ09SZpi3OVdlmW0CmAg==`.
  Metadata exposes registry signatures and SLSA attestation URL; verification
  was **not** executed. Exact-version OSV query returned no advisory.
- Direct dependency metadata:
  `effect=4.1.0`, `@opencode/ai=2.5.0`, `@opencode/util=2.5.0`,
  `@ai-sdk/provider=3.0.19`, `@opencode/client=2.5.0`,
  `@opencode/schema=2.5.0`, `@opencode/protocol=2.5.0`.
  Peer dependencies include Vite/Electron/Solid/OpenTUI/theme families; their
  optional/required status, server-only installation closure and reachable
  packages **must be independently checked before adoption**. Do not silently
  install UI peers or claim npm metadata is a fully reviewed lock.
- Packaging: only isolated OpenCode glue package, not Python tooling. Prefer
  server-only host interface and no independent client/server sessions.
  proposer_engineer must examine whether a documented host-resolved/type-only
  interface can remove a runtime package without inventing Plugin.define
  semantics; do not assume Copilot's injected resolver applies to OpenCode.
- Tagged source supports design:
  [TokenUsage](https://github.com/anomalyco/opencode/blob/v2.5.0/packages/schema/src/token-usage.ts),
  [usage normalization](https://github.com/anomalyco/opencode/blob/v2.5.0/packages/core/src/session/usage.ts).
  V2 docs and `https://opencode.ai/docs/openapi.json` describe durable IDs/
  sequences and separate primary/auxiliary events. None proves this installed
  provider combination's live capture.

**Existing hosts, not separately adopted SDK packages:**

- Codex target **0.175.0**:
  [stable release](https://github.com/openai/codex/releases/tag/rust-v0.175.0),
  [official hooks](https://developers.openai.com/codex/hooks),
  [tagged request hook schema](https://github.com/openai/codex/blob/rust-v0.175.0/codex-rs/hooks/schema/generated/model-request.command.input.schema.json).
  CLI source Apache-2.0; use already-installed binary and native trust. No
  Codex SDK, binary upgrade, transcript exporter or trust bypass proposed.
- Copilot CLI target **1.0.124**:
  [stable release](https://github.com/github/copilot-cli/releases/tag/v1.0.124),
  [CLI extension docs/reference](https://docs.github.com/en/copilot/reference/cli-command-reference).
  Host-injected extension API reference **2.0.11**:
  [official SDK source/release](https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.11),
  [extension contract](https://github.com/microsoft/copilot-sdk/blob/v2.0.11/nodejs/docs/extensions.md),
  [typed events](https://github.com/microsoft/copilot-sdk/blob/v2.0.11/nodejs/src/generated/session-events.ts).
  CLI/SDK repository origin redirects to Microsoft SDK are explicit; SDK
  license MIT, CLI binary distribution governed by its own product terms.
  No SDK download/install/redistribution; actual host-injected API version is
  observed and recorded, never assumed equal to published SDK 2.0.11.
- Copilot docs label extensions **experimental**. This is a compatibility/
  stability risk of an existing host-injected API, **not** permission to adopt
  a prerelease SDK/replacement session. Feature-detect, version-contract tests,
  decline/managed restrictions and explicit degraded state are necessary.
  Document this clearly for W4.2/W4.6; escalate if required behavior cannot be
  verified without unauthorized host changes. Do not silently enable global
  experimental features/security switches to make tests pass.
- OpenCode/Codex/Copilot release versions above are proposed capability targets,
  not statements of installed versions, provider conformance or upgrade requests.
  Native observed runs remain AC-012 gates for each harness (PO §8).
- Tagged Copilot 2.0.11 schema specifically exposes `assistant.turn_start`,
  `model.call_failure`, `model.call_finished` and `assistant.usage`, but no
  corresponding `model.call_started`; usage has accounting/source session and
  optional request IDs, not a universal turnId join. Baseline native usage is
  therefore coarse where no explicit keyed association is exposed. ParentId
  is chronological, not proof of dispatch ownership. `model.call_finished`
  measures a logical dispatch that may hide reconnect/fallback; it is not N
  physical provider calls. No extra SDK or body interception is proposed to
  manufacture precision.

### F. Existing Docker/Compose environment

- [official Compose docs](https://docs.docker.com/compose/),
  [repository](https://github.com/docker/compose),
  [stable reference release v5.8.1](https://github.com/docker/compose/releases/tag/v5.8.1)
  (`prerelease=false`, 2026-11-27); visible Compose source license Apache-2.0.
  Docker Desktop/product licensing is separate; don't claim everything Docker
  is covered by Compose's source license.
- Existing host tool only; no installation/update/replacement pin imposed on
  the user's Docker environment. Record actual Docker/Compose version during
  future validation and feature-detect the required Compose operations.
  Product assets pin images/plugin/dependencies, not host security settings.
  No context switch, remote engine deployment or OS matrix.

## 3. Alternatives and discard/continue rationale

| Candidate | Primary evidence / stable reference | Decision rationale |
|---|---|---|
| Grafana first-party MySQL datasource + MySQL | [official datasource](https://grafana.com/docs/grafana/latest/datasources/mysql/) | Native route considered before third-party bridges. Viable, but no current framework/DB to reuse and no simplification over selected PG typed metadata/joins/aggregate path. Not adopted; no detailed version selection needed for discarded family. |
| frser SQLite datasource **4.1.3** + stdlib SQLite receiver | [repo/readme](https://github.com/fr-ser/grafana-sqlite-datasource/tree/v4.1.3), [stable release](https://github.com/fr-ser/grafana-sqlite-datasource/releases/tag/v4.1.3), [registry](https://grafana.com/grafana/plugins/frser-sqlite-datasource/) | Apache-2.0 visible; third-party fr-ser origin, prerelease=false (2026-12-06). Smaller DB footprint, but file/WAL mount/concurrency/permissions and plugin filesystem-read surface. Official warnings about ATTACH and Grafana internal DB, default safeguards not universal sandbox. No active-vulnerability clearance established. Fallback only if PG candidate fails evaluation, not automatic switch. |
| Grafana Infinity **4.1.9** + custom HTTP read API + SQLite | [repo](https://github.com/grafana/grafana-infinity-datasource), [release](https://github.com/grafana/grafana-infinity-datasource/releases/tag/v4.1.9), [official docs](https://grafana.com/docs/plugins/yesoreyeram-infinity-datasource/latest/) | Grafana Labs-maintained plugin, visible Apache-2.0; stable 2026-12-08, notes fix allowed-host/base-URL redirect checks. Even first-party-maintained bridge still adds plugin plus PC query API/filter/paging/frame/security maintenance. Discard for minimum implementation, no blanket security clearance. |
| Collector + Loki/Tempo/Prometheus | [Collector resilience](https://opentelemetry.io/docs/collector/resiliency/), [Loki retention](https://grafana.com/docs/loki/latest/operations/storage/retention/), [Tempo configuration](https://grafana.com/docs/tempo/latest/configuration/), [Prometheus storage](https://prometheus.io/docs/prometheus/latest/storage/) | Native Grafana integrations are valid, but multi-store retention defaults and intermediate acknowledgments do not satisfy this PRD's atomic final-store batch/dedup by themselves. Need custom authority layer anyway. Discard topology; no speculative stable images adopted. |
| Standard Collector persistent queue as final ack | [OTLP spec](https://opentelemetry.io/docs/specs/otlp/), Collector resilience above | Queue acceptance does not prove final-query-store commit+dedup. Reject substituting commodity queue durability for PRD contract. |
| Python development HTTP server + custom PG/OTLP binary protocol | [http.server warning](https://docs.python.org/3/library/http.server.html) | Not selected. Keep fixed stdlib JSON sender, use maintained HTTP server/PG driver/generated messages in isolated receiver; no general wire-protocol implementation. |
| tiktoken / OTel Python SDK / FastAPI / SQLAlchemy | [tiktoken official repo](https://github.com/openai/tiktoken) | Not required: byte/codepoint estimate fallback is explicit; native usage is source data; two receiver routes and SQL transactions need no extra framework/ORM. No package/version adoption proposed. |

Documentation assessment: selected candidates have official docs, tagged sources
and stable registry path. Discarded families are compared on contract fit, not
popularity. No community signal is used as the deciding evidence.

## 4. Security review summary — preliminary, independent verdict pending

Known visible posture:

- Stable upstream releases and official origin paths identified; image manifest
  digests and plugin/PyPI/npm integrity metadata observed.
- Important fixed-CVE claims visible in Grafana, datasource and PostgreSQL
  notes. PyPI/OSV direct-package lookups have no listed advisories for selected
  versions, but that is not a complete image or runtime dependency audit.
- Unresolved: image SBOM/OS/native bundled libraries, plugin complete transitive
  closure, OpenCode npm closure/peer behavior, distribution license obligations,
  Grafana CVE detail not retrievable at the guessed per-CVE URL, and actual
  package signature/hash verification. These are **open W4.2 evidence gates**.
- Avoid version floating/auto-plugin install and unsupported prerelease
  dependencies. No Docker socket/host home/provider config mounts; loopback
  endpoints, private DB, separate least-privilege roles and bounded no-CORS
  ingestion. Stack-owned capability/admin secrets never enter telemetry.
- Never forward raw native source/error/context or trust that schema-valid v1
  free-form fields are private. Privacy allowlist enforced before ledger and
  again at receiver. Native SDK/header/body debug logs disabled.
- Lifecycle/setup/package upgrade consent and native trust/permission checks
  are preserved. No host provider/security change is a mitigation.

## 5. Questions for independent participants and finite next steps

**proposer_engineer** (A5/A6 overlay, fresh context arranged by A1):

1. Validate minimum topology and exact receiver WSGI/PG/protobuf contract;
   native SQL datasource output/query route, packaging and no startup fetch.
2. Resolve reviewed OpenCode server-only runtime dependency closure/peers,
   prefer genuinely documented native/type-only host interface if it avoids
   packages; do not assume it works without source evidence.
3. Produce the candidate lock inputs/checksums per actual container arch and
   validate artifact availability/import compatibility, without installation
   outside authorized repository/scratch locations.
4. Check native binding/receipt proposal in architecture against each tagged
   host API, especially Codex PostToolUse→next-dispatch mapping and Copilot
   subagent forwarding. Return explicit capability degradation/contradictions.

**qa_security** (A7 overlay, independent of proposer):

1. Check official source/registry/signatures/provenance and stable channels.
2. Establish complete visible vulnerability posture of image/plugin/native/npm
   closure; exact fixed/affected versions and mitigations, not “no CVEs found”.
3. Assess AGPL Grafana/plugin and LGPL Psycopg binary distribution/notice/source
   obligations, plus bundled libraries and actual CLI terms; flag incompatibility.
4. Review privacy, loopback/local-origin/capability secret, bounded parser/
   decompression, safe errors/SQL, receipt trust/PC-only scope and setup-preservation.
   Experimental host API risk is not a prerelease SDK adoption waiver.

**A4** then consolidates primary evidence, each attributable rationale and one
closed decision. If selected set cannot be cleared, remain `continue-search`
with concrete alternative/delta and impact; do not issue adoption votes for
missing actors. Active unmitigated vulnerabilities or incompatible visible
licenses reject the candidate unless a specific lawful permitted risk decision
is obtained by A1. No generic stakeholder risk override is assumed.

After W4.2: A3/A6 W4.3 fit; joint A2/A4 definitive vertical plan/content review;
freshness/go-ahead W4.6. A2's acceptance-input map is not `planning_agreement`
or a `po_ref` for unread story contents. No story_content_ref approval, native
capture PASS, global installation, W5 start, commit or snapshot refresh follows
from this proposal.
