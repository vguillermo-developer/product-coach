# S2 blocked return — A6 → A4, coordinated by A1

## Outcome

**S2 is blocked, incomplete and not submitted to A8.** This is the same S2
producer execution/iteration1, not a review rejection or a reset of any loop.
The approved S1 freeze and F001–F005 remain intact. PRD remains READY.

Blocker `S2-B001-native-source-provenance` affects S2-C2 and the required
dependency-resolution-v2 §7 source/native closure. The exact approved amd64
psycopg-binary wheel contains
`psycopg_binary.libs/libcrypt-bc2db45e.so.1`, SHA256
`e2a6f6ff300e287a60dfc0c6fdb76ee01e333068df7c60b4e87453d942ccda65`.
Its exact source/version/patch/build mapping is unresolved.

- Wheel SHA256 matches the approved pin exactly; no hash mismatch, substituted
  dependency or new runtime dependency is alleged.
- The wheel's upstream auditwheel SBOM has no crypt component. Its partial
  nature was already acknowledged in the QA/dependency review.
- Exact tagged psycopg3.3.10 source was acquired. Build/cache workflows select
  `manylinux2014` without an exact build-image digest/source mapping; the native
  recipe does not identify this bundled crypt library's source revision.
- ELF string hints identify algorithms/toolchains, **not an exact source
  release**. Guessing a current libxcrypt/glibc release is not verification.
- PyPI's exact wheel provenance endpoint returned HTTP404,
  `No provenance available for <wheel>`. This does not prove that upstream
  provenance/source cannot be obtained elsewhere.

Detailed reproducible evidence:
`../validation-sandbox/S2/evidence/native-source-provenance-blocker.json`.
No legal infringement verdict or universal source-unavailability claim is made.
The blocker is failure to establish the mandatory exact packaging/source
identity without an unauthorized substitution or an invented compliance PASS.

## A4 disposition requested; finite unblocking strategy

1. Trace the **exact approved wheel** to its upstream build/cache run and
   manylinux image/source recipe, or obtain an upstream source/build declaration
   specifically identifying the bundled file/hash. Do not equate today's
   `manylinux2014` with the image used for this artifact.
2. Resolve and retain the component version, exact source archive/commit,
   license/notices and patches/build recipe; verify that provenance covers
   this binary, rather than merely obtaining a similarly named source archive.
3. Positive gate: explicit source-to-binary mapping plus complete retained
   native closure for both targets; then A4 may return the same S2 work to its
   producer. Negative gate: absent/contradictory mapping leaves S2 blocked;
   do not package/distribute, self-approve or convert partial SBOM into a scan.
4. If exact mapping cannot be established, A4 routes a concrete dependency/
   packaging alternative through the existing evaluation/authority chain.
   Rebuilding/replacing a wheel changes the approved artifact/hash and is not
   authorized by this producer. No new dependency/version, waiver or risk
   acceptance is requested implicitly.

This is a specific evidence/packaging decision, not a request to repeat S1 or
broaden product scope. Preserve the same reviewer/context/family/history.
No A4 disposition or A8 receiver acceptance is fabricated here.

## Concrete partial delivery and retained evidence

`S2-partial-change-inventory.json` lists 32 changed product files, exact before/
after hashes and source bases; `S2-partial-delta.patch` is against those bases,
not against an assumed clean HEAD. HEAD remains
`2ee3e11a6174e57f81240abddd4dc2fbd685822e`.
All unmodified S1 frozen sources and protected user-file hashes match.

Implemented partial receiver/auth/OTLP/store/migration/SQL/Compose/package
preparation, three generated base dashboards, lifecycle ownership/generation,
generic descriptor/consent setup, S1 explicit inventory and exact additive
ignore correction. None is claimed complete or approved.

Evidence under `../validation-sandbox/S2/evidence/`:

- `focused-regressions-20261218.json` / `.txt`: **131 tests passed at that
  recorded source state**, including affected S1/helper/legacy and setup/base
  structural tests. Later changes are not covered by that passing result.
- `stack-command-38dc8b5ab96f40f881dad2732e694e71.json` and
  `stack-run-253cb507b2aa47c38a8b356083233411/report.json`: real owned candidate
  checks passed for two distinct projects with repeated work, concurrent equal
  replay, lost full ack after commit, conflict rollback, read-only and injected
  SQLSTATE53100 faults, and reader restrictions. Restart initially failed due to
  the test's immediate readiness loop; that failure is retained.
- `stack-command-35324ccbcfd24e4e834297250ac87f62.json` and
  `stack-run-cc3ac8e9e30842d38a780faca0ce319f/report.json`: focused real receiver
  kill-before-commit/restart check passed after correcting the test readiness
  interval. Not a complete current-source S2 suite.
- `stack-run-5e342ccb7e944376aa055141852bcd82/report.json`: initial unsuccessful
  test fixture/query-error assumptions retained, not erased.
- `plugin-corresponding-source-check.json`: acquired exact PG plugin commit
  source matches its retained signed build manifest source-file hashes.
  Grafana, psycopg, libpq, OpenSSL, Kerberos and LDAP source archives and three
  support source RPMs were acquired/hashed; **this is not full legal closure**.
- `owned-stop-on-blocker-44908aeb79df4717a31958c55f6eb88f.json`: all three
  verified owned services stopped; data/images/evidence were not removed.
  Product `Stack.stop()` inspection first timed out at250ms before mutation.
  The safety stop then used a bounded explicit Docker stop of freshly checked
  exact owned IDs; no harness denial or unrelated service was bypassed.

### Critical evidence qualification

Runtime tests exercised receiver candidate1 image
`sha256:eeb522461310b6672b83c601b9ca919c9c0e59e5113a839b8996222b2f7dcc3a`
and the retained historical SQL definition, **not the latest live source**.
The inventory captures actual stopped-container receiver files to make this
distinction checkable. In earlier reports, `source_sha256` identifies inspected
live source, not a proof of source embedded in the running image.

Current source adds measurement advisory-lock serialization/stable lock order,
narrower writer UPDATE privilege and a single schema migration transaction;
these were not rebuilt/revalidated. Latest lifecycle all-service checks,
start-only-existing behavior and decline-wrapper changes also need focused
tests. No current-source fingerprint may reuse the prior PASS blindly.

## Criterion reconciliation and remaining work

| Criterion | Actual status |
|---|---|
| S2-C1 | Partial real candidate evidence above. Latest code/build, storage restart/persistent-history checks, complete concurrent revision admission and full fault contract still pending. SQLSTATE53100 injection is **not** a physically full disk. |
| S2-C2 | **Blocked** on exact native source provenance. Other source/legal/native inventories, package integration, protocol/slow-client/privacy negatives and `test_stack_contract.py` remain incomplete. |
| S2-C3 | Three generated/provisioned base JSON/API surfaces and structural tests exist; actual complete panel/variable/link/query frames and manual UI/accessibility evidence remain pending. No A3/A7 verdict. |

Generic descriptor/setup logic has fixture-only dry-run/decline/stale-consent/
apply/preservation evidence, not installed native conformance. Generic service
package inventory/provisioning, actual adapter descriptors (later stories),
generated distribution check, README/MANIFEST/dist documentation and final
criterion/fingerprint handoff are incomplete. Ordinary observe/semantic-record
opportunistic drain still needs wiring. No pretend package/setup success.

Compatibility: standalone v1 semantics and S1 schema/ledger contracts remain
unchanged; approved `tools/observability.py` seam is evolving and requires
affected regression/review. Current Compose differs from retained running/tested
definition; do not silently overwrite it or adopt a new generation. A coherent
new candidate needs explicit preparation/owned registration after unblocking.

## Retention, identities and gates

- Producer `ses_d7b594e27ffeYvT3BZV44V8pRB`; existing A8
  `ses_d9b00838cffeafL90q7Q2OhKP1` remains nonproducing/uninvoked.
- Original span `w51-a6-S2-implementation-20261217-01` closes as **escalated**,
  iteration1. Its real elapsed interval includes interruption; no reconstructed
  timing or token counts. A later authorized continuation references this
  execution and blocker without resetting history.
- Owned Compose `pc-obx-s2-d7b594e2`, instance
  `c73dbf31-0b42-4946-865e-93c319239770`, definition
  `a9fcc635-0538-4f14-986c-0d3d7a5e44f0`; all services observed exited at
  `2026-12-18T10:41:58.461667+00:00`. Ports/data/config remain retained.
- Committee2/3, unanimity fail, continue-search and QA dissent stay unchanged.
  Existing Docker isolation risk remains accepted but unverified.
- No subagents/worktrees/commits/pushes, global/home/native/provider/browser
  automation, host settings or credentials changes. No PRD/QA transition.
- Keep all sources, source bases, failed/successful evidence, data, decisions,
  telemetry and history, including after DONE. No snapshot refresh.
