# Same S2 / A6 — prerequisite return on a remaining exact-source row

## Result

**Prerequisite incomplete; S2 remains BLOCKED, not A8-ready.** No downstream
runtime work, Docker action, package distribution or review submission occurred
in this continuation. Original iteration1, old closed-escalated span and all
review/finding history are unchanged.

A4's exact crypt disposition was accepted and rechecked offline successfully.
**The amd64 libxcrypt4.5.2 identity is resolved and is not being reopened.**
This return concerns a different remaining binary row in the same native-source
closure family, not a reset or another S2 review rejection.

## Specific blocker: S2-B002-grafana-amd64-glibc-source

The approved amd64 Grafana child manifest is unchanged:
`39ea0b320e028714b493a24fe8b3fc6223bbced72c3af22016fa485e74c0d2f5`.
Its effective filesystem includes seven glibc-compatibility ELF files and one
loader alias, all unowned by the effective APK database. Arm64 does not contain
this compatibility subtree. The exact source/archive/patch/build mapping for
these shipped bytes is not established by the retained inputs.

Primary exact row:

- Path: `usr/glibc-compat/lib/libc.so.6`
- Full SHA256:
  `26007b3ff458ffaa7c3cf515d77ccd09fb51f0bb81d63475e0af0d0542dd5fd9`
- Size:19530088 bytes.
- Approved layer SHA256:
  `98c9a99b259a28ea2190c5da4f69264870e764fe089c04e98975407a132df124`.
- Embedded version lead: `GNU C Library (GNU libc) stable release version 2.40.`
  This identifies a family/version, not exact source/patch/build provenance.

All eight paths, resolved aliases, seven file hashes and retained binaries are
in:
`../validation-sandbox/S2/evidence/A6-native-closure-20261218-01/grafana-amd64-glibc-blocker/blocker-evidence.json`.

Self-check against the **already retained exact Grafana13.4.0 source** found
the cause, not a package-reader inference:

- `Dockerfile:237–251` installs this amd64-only subtree by downloading the
  compiled `https://dl.grafana.com/glibc/glibc-bin-2.40.tar.gz`.
- Its comment gives `sgerrand/glibc-builder 2.40 /usr/glibc-compat`, but not an
  immutable builder digest/commit, source archive hash or complete build/patch
  provenance. A compiled tarball is not the corresponding source.
- Tagged Dockerfile SHA256:
  `5d079b6bc6c777f9588b7d5e74b881ae6b01130be9c5d7638506d73e188a990d`.
  Full extracted recipe and relevant lines are retained beside the evidence.

This is not a changed image pin, an introduced dependency, a CVE finding,
an assertion that the bytes are loaded, a legal infringement verdict or proof
that source cannot be obtained. It is a concrete remaining source/recipe gap
under S2-C2 / dependency-resolution-v2 §7. Product/source-package work stopped
when the row was detected; only evidence capture and this return followed.

## Bounded A4 strategy requested

1. Reuse the retained approved manifest/layer, seven exact binaries, tagged
   Dockerfile and APK ownership inventory. Do not repeat generic PyPI/CI/network
   probes, and do not infer source from a current floating builder.
2. Resolve the specific compiled tarball to these seven hashes, then identify
   its exact GNU source archive/hash, patches and immutable builder recipe/
   compiler/configure/install inputs. A known release string alone is not that
   mapping. An upstream source/build declaration is another bounded path if
   authoritative records are needed; no contact/access expansion is assumed.
3. Positive gate: retain the exact mapped source, full notices/rights and
   build/patch instructions for these binaries in the source companion.
   Source identity is separate from signed publication attestation or
   byte-for-byte source-build reproduction; neither is fabricated.
4. Negative gate: if mapping remains absent/contradictory, retain S2 blocked.
   Do not substitute Debian glibc2.36, guessed GNU2.40 sources, another builder
   artifact or another Grafana image. Removing/replacing the compatibility
   subtree also changes the approved derived profile; A4 owns any required
   dependency/recipe evaluation and authority through A1.

Keep the same original family/loop and producer. Same A4
`ses_da4531ed9ffesQXmSRjU7NBLNr` owns disposition; same independent A8
`ses_d9b00838cffeafL90q7Q2OhKP1` remains uninvoked/nonproducing.

## Concrete prerequisite implementation/evidence delivered

Exact machine-readable matrix:
`../validation-sandbox/S2/evidence/A6-native-closure-20261218-01/prerequisite-matrix.json`.
It includes every currently mapped component's source/version/hash/notices/
recipes and all other service inventories/unresolved rows. It is not a positive
gate or a source/legal verdict.

| Area | Actual result |
|---|---|
| A4 crypt pack | All64 indexed artifacts and prior32 partial source files matched; retained offline verifier passed19 identical sections and zero unexplained changed bytes. |
| Receiver wheels | Enumerated34 native files,17 per target, including three extension modules per target missing from the old library-only list. Exact approved wheel hashes and DT_NEEDED edges retained. Fourteen component source/notice/recipe rows mapped. |
| Receiver native sources | Both targets' exact support source RPMs/patches/specs retained; exact tagged libpq recipe source acquired instead of substituting a differently packaged release archive. Full crypt source/notices, manylinux map patch/scripts, auditwheel notices and LGPL3+GPL3 texts included in map. |
| Python image sources | Approved layers inspected offline with overlay/merged-usr ownership. Sixty exact Debian native source rows, descriptor/archive checksums, copyright notices and complete source/patch archives acquired and integrated, plus CPython3.14.11 full source matching the immutable image recipe's hash. All16 direct external wheel-library references mapped. |
| Source package integration | Explicit allowlist/verifier and source-only scratch draft companions implemented. Draft2 contains335 files and explicitly fails the five remaining required checks; current map has75 components/333 assets after adding two recipe notices. No runtime was distributed. |
| Helper checks | Eleven focused source/overlay contracts passed at their recorded hashes: stale/hash/symlink/traversal/unknown/duplicate/incomplete negatives, whiteouts and merged-usr. Later streaming/Alpine reader changes are **not covered** by that PASS. |
| Service inputs/inventories | Exact PostgreSQL/Grafana layers retained/hash-checked for both targets; base native path inventories are1206/1203 and375/367 respectively. Base inventories are not derived-profile or loaded-process claims. |
| Other remaining work | PostgreSQL/gosu/PGDG and Grafana/Alpine/Go-plugin source integration remains pending. Alpine approved APK origin/version/commit and exact3.5.10 APKBUILD were retained, but its release source/patch companion is not complete. Dynamic replacement instructions exist; required checks and full companion integration remain pending. |

Important qualifications:

- `draft1`/`draft2` and original failed attempts are retained, never rewritten
  as complete output. Arm64 libxcrypt's umbrella metadata was corrected to
  LGPL2.1-or-later from the retained LICENSING, rather than RPM spec shorthand;
  full source and actual license texts were preserved throughout.
- PostgreSQL's pinned base also ships PostgreSQL19 packages, and Grafana's base
  inventory includes bundled plugins scheduled for explicit omission/replacement.
  These are recorded, not silently equated to selected PostgreSQL18 runtime or
  the reviewed derived Grafana profile. No new runtime selection was made.
- Original131 tests/candidate1 runtime evidence still does not validate the
  latest lock/migration/lifecycle/decline-wrapper implementation. No such work
  was resumed before the prerequisite gate.
- Source archive acquisition, static image/source mapping, companion integration,
  actual runtime/PG behavior, legal review and visual/native acceptance remain
  distinct. All five required source-check rows remain pending.

## Exact change/continuity record

- Nine new product files only: five build-time source/inventory helpers,
  `observability/licenses/{README.md,REPLACEMENT.md,source-map.json}` and
  `tests/observability/test_stack_contract.py`. No downstream runtime file edits.
- `S2-prerequisite-change-inventory.json` lists all41 current product files,
  exact hashes and the nine-file continuation delta. Prior32 partial files and
  all17 protected/unmodified S1 files match their retained hashes.
- `S2-prerequisite-partial-delta.patch` SHA256:
  `4048b609ad7429a39050d0fae220adf2fdd29aaf6ff026b35f31b97ada86e181`.
  HEAD unchanged; main-tree work uncommitted. No new context/agent/worktree.
- `../validation-sandbox/S2/evidence/A6-native-closure-20261218-01/current-fingerprints.json`
  contains frozen-helper fingerprints for current source/contracts and the
  source-companion gate, explicitly pending/blocked rather than reusable PASS.
  Exact prior-test hash comparison identifies only `image_inventory.py` changed
  from the eleven-test run; no source test was repeated after the blocker.
- New continuation span
  `w51-a6-S2-native-closure-continuation-20261218-01` links the old immutable
  closed-escalated implementation span. Actual start/acceptance events retained;
  it closes **escalated**, iteration1. No invented gap timing/token counts.
- No Docker action this continuation; last actual own-stack observation remains
  all three services exited at2026-12-18T10:41:58.461667+00:00. No restart/data
  deletion, global/native/provider/browser run, settings/credential changes,
  new dependency/version/hash substitution, commit/push or runtime refresh.
- PRD stays READY; S2 blocked. Committee2/3 fail/continue-search and QA dissent
  remain, as does accepted Docker isolation risk **UNVERIFIED**. No A8-ready,
  QA/global/native/UI/product approval. Preserve every artifact even after DONE.
