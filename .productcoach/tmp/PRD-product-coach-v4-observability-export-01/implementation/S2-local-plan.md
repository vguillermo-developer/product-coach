# S2 local plan — Frontend Engineer (A6), before product edits

## Authority and ownership

- Work: `PRD-product-coach-v4-observability-export-01`, W5.1, sequential,
  sole producer `ses_d7b594e27ffeYvT3BZV44V8pRB`. No agents spawned.
- Project: `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus`.
- Operating root:
  `/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/local-toolset/snapshots/537b743a15061dc2684df97d67a1568c7c42e7622d9e40196d4855ceaebd7909`.
  Reuse A1's valid verification. No alternate resolution, refresh or bootstrap.
- Accept `A4-S2-READY-20261217-01` under original go-ahead and renewed
  `S1-approved-S2-continuation.json`; not a new plan/definition.
- Plan SHA256 `95fb43513ce932a4598ea2d2db406e9ecb39f70d344a473dd3a80caac2cef601`;
  S2 content_ref `sha256:bbdfeb4d2a82f14f30363a5f892600ea258a77a4ac9f46355a7f462187f24249`.
- Consume freeze `obx-S1-6731b0a4c2684dbd`: all declared source, contract
  supplement and review hashes compared successfully before this plan.
  Original/fix1..5 precedence and resolved F001–F005 remain intact.
- A6 owns backend/receiver/SQL/Docker tests as well as base dashboards and
  generic inventory/setup. A4 owns escalations, A8 independent code review,
  A3 visual decision, A7 fresh validation, A2 product acceptance.
  A1 dispatch registration/memory22 is supplemental; no rewriting memory21.

## Boundaries and source/package targets

Only exact S2 boundaries in `stories/S2.json`: observability Compose, receiver
tree, Grafana Dockerfile/provisioning and overview/coverage/work-detail JSON,
SQL001/002, dependency lock/metrics/README/licenses, stack test, approved
tools/observability.py integration seam, adapter build/install/build_adapters,
MANIFEST, dist README, three S2 unittest modules, and additive `.gitignore`.
Generated payloads are produced only through approved build flow, not hand edits.

Source execution is the real project; container package includes the same
approved observation contract, isolated third-party receiver distributions and
explicit SQL/provisioning. Generated adapter packages explicitly inventory the
S1 schema and three helpers. Own optional per-adapter descriptors only; reject
unknown/private assets and arbitrary-copy paths. Never distribute self-hosting
AGENTS/bootstrap/local-toolset, project documents, credentials or test state.

Out of scope: S3–S10, global/home/native installation, paid/native/provider runs,
automated browser/E2E, host Docker installation/config/context/firewall changes,
provider/permission/trust changes, commits/push, runtime refresh, own review or
PRD/QA transitions. All changes remain uncommitted in current working tree.

## Dirty-base preservation

HEAD `2ee3e11a6174e57f81240abddd4dc2fbd685822e`.
Existing tracked modifications: SKILL, project/stack standards, PRD,
record-telemetry skill, telemetry.py. Existing untracked S1 schema/helpers and
tests/observability remain preserved. No reset/revert/discard/index mutation.
Capture exact affected source bases before editing; compare current bytes again
at edits. No write to assignment/reviewer-assignment or producer handoff.

## Serialized resources (reserved before any start)

Sandbox absolute root:
`/Users/domn/.local/share/opencode/worktree/649932/calm-cactus/.productcoach/tmp/PRD-product-coach-v4-observability-export-01/validation-sandbox/S2`.

- Compose identity: `pc-obx-s2-d7b594e2`; no unrelated Compose project touched.
- Instance UUID: `c73dbf31-0b42-4946-865e-93c319239770`.
- Definition UUID: `a9fcc635-0538-4f14-986c-0d3d7a5e44f0`.
- Receiver `127.0.0.1:24318`, Grafana `127.0.0.1:23000`; both bind-available
  at preflight, not held permanently. Recheck before start. DB has no host port.
- Explicit sandbox-relative paths: `common/registry.json`,
  `common/state.sqlite3`, `common/secrets/`, `common/data/postgres/`,
  `common/data/grafana/`, `common/releases/<definition UUID>/`,
  `package-inputs/`, `source-bases/`, `evidence/`, `generated/`,
  `setup-targets/<harness>/`, `projects/{a,b}/same-name/`.
- Shared resource IDs scratch:stack-serial, docker:approved-daemon-serialized,
  ports:scratch-serial, db:scratch-pc-serial, registry:scratch-serial.
  A6 serializes build/start/query/fault/setup and stops only own services,
  retaining all data/evidence. No running stack allocated yet.

## Execution and exact criterion/check map

1. **Dependency prerequisite, S2-C2 / CHK-S2-PACKAGE-AUTH.** First fetch/verify
   exact approved artifacts (§2 resolution, both targets) before product wiring:
   image index/child digests, five selected wheels per conventional CPython3.14
   glibc target, signed PG14.1.0, exact two-package APK delta and source/legal
   inventory closure. Manager-generated requirements/locks, hash/signature and
   offline solver checks, effective OS/plugin/native inventory, matching
   AGPL Corresponding Source and LGPL+GPL source/replace-rebuild rights.
   No silent version/hash/architecture substitutions. A concrete availability,
   hash/signature/solver/inventory mismatch stops to A4 before downstream edits.
2. **S2-C1 / CHK-S2-DURABLE-QUERY.** Within frozen seams implement actual
   lifecycle lease/ownership/generation, challenge-before-secret, explicit
   migrations/reader/writer roles, bounded OTLP parser and transaction store.
   Whole observations+dedup COMMIT precedes one correct Content-Length 200{}.
   Owned real-stack test: two projects/repeated work, concurrent invocations,
   exact ID SQL counts and Grafana /api/ds/query frames, equal replay vs
   conflict atomic rollback, crash/lost ack before/after COMMIT, DB unavailable/
   full/read-only, receiver/store restart and persistent history. No error ack.
3. **S2-C2 protocol/privacy facet / CHK-S2-PACKAGE-AUTH.** Focused contracts
   plus authorized owned-stack tests: worker/header/body/preauth trickle bounds,
   malformed length/TE, gzip/JSON budgets, safe Status/disconnect, wrong auth/
   nonce/key/generation/ownership/Host/Origin/redirect/fake listener, marker and
   SQL-injection negatives, finite DB connections/timeouts/SELECT-only reader.
   Configured127.0.0.1 is not effective isolation evidence.
4. **S2-C3 / CHK-S2-BASE-UI.** Real SQL-backed overview, coverage, work detail,
   source vs actor, per-response range/scope/as-of/population/applicability,
   orthogonal missing/zero/partial/reportedness, store-empty vs filter-empty,
   safe errors/loading/old-frame states, qualified selectors/detail focus,
   repeated multivalue URL params, back/reset/all-history, refresh SELECT only,
   no auto-refresh, stop/start retention. Static tests plus actual datasource
   frames do not prove visual quality. Obtain actual manual/operator capture
   only if available; otherwise explicitly pending to A1 for A3/A7.
5. **Assigned baseline integration, S2-C2.** Immediately check original ignore
   SHA256 `9fba04d15e3db898b4f56ac6e05e8d5f1f8fa770b1c5049ff8844093947be17a`,
   then append exactly `.productcoach/telemetry/\n`, preserving every byte.
   Expected SHA256 `56daded361424a2b5c4dd54ff070abe69ad0621fdbffe95da865c32311482f6c`.
   Run focused test_gitignore, full legacy telemetry, check_layout, check-ignore,
   setup/inventory tests and generated build --check after integration.
6. **Reconciliation/handoff.** Select affected S1/helper/legacy regressions by
   actual edits; no repeat of unchanged campaigns. Capture commands, expected/
   observed, exit status, exact source/environment fingerprints and diff/base.
   Return criterion mapping, compatibility before→after, remaining gates and
   candidate strict W5.1→W5.2 handoff to SAME A8 via A1. No producer approval.

## Evidence and gate limits

Applicable exact standards_refs are those in S2 and standards-effective.json;
their source text was read from frozen defaults and effective project standards.
Receiver deps stay container-isolated; tools and unittest remain stdlib.

Dependency committee2/3, unanimity fail, continue-search and QA reject are
preserved. Existing scoped Docker risk exception only, not a new Engine/routing
guard, security PASS or AC006 PASS. No blanket waiver for new discrepancies.
Fixtures, package verification, real SQL/Grafana frames, native observation and
actual visual review have distinct statuses.

Manual mode: planned_manual_visual_plus_non_e2e_contract_checks;
E2E not_authorized_not_run; A6 capture, A3 decision, fresh A7 validation.
No browser automation or native run. Retain all tmp/exchanges/decision logs,
telemetry, source bases, inputs and conflicting historical evidence even at DONE.

Model requested `github-copilot/gpt-6.1-sol#medium`, actual harness-reported
`openai/gpt-6.1-sol`; usage unavailable, no invented counts.
