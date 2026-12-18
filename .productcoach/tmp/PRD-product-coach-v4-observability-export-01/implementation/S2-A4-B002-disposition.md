# A4 → A1/A2: S2-B002 exact Grafana glibc source disposition

## Outcome: source/build mapping unresolved — decision needed

**Keep S2 BLOCKED.** The seven amd64 compatibility ELF files and loader alias
are now reproducibly linked to Grafana's compiled tarball. Their exact GNU
source archive/hash, patches and actual immutable builder/toolchain inputs
remain unestablished. Do not mark the prerequisite or S2-C2 passed, or return
the producer to downstream implementation on this evidence.

This is the concrete B002 row in the **original native-source-provenance
family**, not a new review/evidence-history loop. B001's exact crypt mapping
remains resolved and is not reopened. No pins/profile changes or waiver.
Owner: A4, `ses_da4531ed9ffesQXmSRjU7NBLNr`; new actual span
`w51-a4-S2-B002-glibc-provenance-20261218-01` links A6's closed prerequisite
continuation and retains the original S2 iteration1/history.

Confidence: high for the seven-file compiled-artifact identity; high that the
retained evidence does not close the specified source/build gate. This is not
a claim that source is universally unavailable or that a license is infringed.

## Exact evidence and finite investigation

New evidence directory, abbreviated `E/` below:
`.productcoach/tmp/PRD-product-coach-v4-observability-export-01/validation-sandbox/S2/evidence/A4-B002-glibc-20261218-01/`.

1. Reused the complete A6 return, matrix, seven retained binaries, ownership
   inventory, tagged Grafana Dockerfile and approved layer. Child manifest
   `39ea0b320e028714b493a24fe8b3fc6223bbced72c3af22016fa485e74c0d2f5`
   and layer
   `98c9a99b259a28ea2190c5da4f69264870e764fe089c04e98975407a132df124`
   remain unchanged.
2. Acquired the exact recipe URL
   `https://dl.grafana.com/glibc/glibc-bin-2.40.tar.gz`.
   Actual retained SHA256:
   `708e4413b5ebfee30d32415b9eefb100b0abc9a75610e75ccbbb27737ed0139c`,
   52424287 bytes. All **seven full files** match the approved layer and A6's
   retained binaries byte-for-byte; the loader alias is separately verified.
   Primary `libc.so.6` SHA256:
   `26007b3ff458ffaa7c3cf515d77ccd09fb51f0bb81d63475e0af0d0542dd5fd9`.
   Arm64's retained native inventory has no compatibility subtree.
3. Located the specific upstream introduction:
   Grafana PR **99903**, merge commit
   `481f99b07ffce45fd519ca2141e4c4a17d881b48`
   (`https://github.com/grafana/grafana/pull/99903`).
   Its author says these are Grafana's own2.40 binaries, built using the same
   builder image as the former2.35 binaries, with the command in the Dockerfile.
   This corroborates the artifact route. It does **not** identify source
   checksum, patches, builder image digest or toolchain/package snapshot.
   GitHub's verified commit status is not a binary/source attestation.
4. Retained exact content-addressed current builder recipe blobs and historical
   builder source commit
   `85ebad37c0606ce9a7bfecabd1cbeb797df44867`, the latest returned before the
   compiled tar's reported Last-Modified date. **Date selection is a lead,
   not a proof of which image Grafana used.**
   Historical source archive SHA256:
   `9207771d8e6c9e8f018543d54fdfac98cab5307777cc3737b604f5c6788aa925`.
   The recipe streams `glibc-$version.tar.gz` from GNU's mirror without a
   source checksum, configures prefix/lib/libexec and multi-arch/stack-protector,
   and runs make/install. It does not bind that source or an explicit patch
   declaration to the retained compiled tarball/hash.
5. A specific reason not to infer the builder: the shipped libc ELF `.comment`
   reports **GCC Ubuntu9.3.0-17ubuntu1~20.04**. The historical candidate
   Dockerfile uses floating `ubuntu:22.04` with unpinned apt packages; the current
   one uses24.04 and defaults to glibc2.42. These are not established build
   environments for this artifact. No build was attempted, so this is not a
   failed reproduction or proof that a historical compatible image cannot exist.

**Stop here on the negative gate.** The exact public artifact/recipe/origin
leads have yielded new, useful partial evidence but not the missing mapping.
Do not repeat unrelated PyPI/psycopg CI probes, float to today's builder,
download a generic GNU2.40 archive and label it the actual input, or start
another autonomous generic search round. No external contact, private access,
credentials or permission expansion was attempted.

### Offline verification

```sh
python3 -B .productcoach/tmp/PRD-product-coach-v4-observability-export-01/validation-sandbox/S2/evidence/A4-B002-glibc-20261218-01/verify_b002_evidence.py
```

Actual result: `E/verification-run.json`, exit0:
`CONSISTENT_BINARY_EVIDENCE_SOURCE_BUILD_MAPPING_UNRESOLVED`,
`binary_tarball_match=true`, **`exact_source_build_gate=false`**.
Exit0 checks evidence consistency, not source/legal compliance.
The verifier checks full layer/tar hashes, seven byte-identical files, the
alias, retained base ownership/arm64 observations and finite negative checks
on the actual PR/recipe leads. No ELF is executed or rebuilt.
All1596 compiled-tar member records are retained in the result; compiled
headers/debug data do not substitute for the missing corresponding-source map.

Neither signed publication attestation nor byte-identical source-build
reproduction is a synonym for source identity. Neither was obtained or
required as a substitute for the actual missing source/patch/build inputs.
No exact GNU source/notices package is asserted or imported for B002.

## Concrete disposition choices — none adopted

**Recommendation: A1 first arrange an authorized, hash-specific source/build
record request to Grafana through the stakeholder/approved contact route.**
This keeps every approved artifact/profile unchanged. The request should
identify tar SHA708e4413…139c, image child39ea0b32…d2f5 and all seven full
hashes in the verifier result, and ask for:

- exact GNU source archive/commit and checksum, all modifications or explicit
  no-patch declaration, complete applicable notices/rights;
- actual builder image digest and recipe revision, compiler/binutils/package
  versions or snapshot, configure/configparams/install inputs;
- a declaration tying those inputs specifically to the artifact/hash, not a
  generic statement that glibc2.40 source exists.

This request is **not sent here**. A1 needs authority for external contact (or
can ask the stakeholder to obtain the record). A new source record can be
checked by A4 in this same family; absence after that route returns a decision,
not another unbounded search. No new dependency adoption is needed solely to
retain valid source evidence for unchanged shipped bytes.

If that route is unavailable or cannot close the obligation, A1/A2 must choose
whether to commission evaluation of a concrete alternative:

| Candidate, not approved | Required evaluation and authority |
|---|---|
| Same pinned Grafana base, derived profile omitting the seven files and loader alias | A real **recipe/profile change**, not existing omission authority. Prove Grafana and every retained/plugin helper's ELF interpreter/DT_NEEDED/dlopen/exec compatibility for both targets; compare full effective inventory, startup/health/query and required negative contracts. Do not assume Alpine/Go implies unused glibc. A4/proposer/QA must evaluate; A2 resolves scope/criteria, A1 obtains the affected recipe/plan approval before edits. Historical lower-layer bytes/source obligations remain explicit. |
| Controlled source-built compatibility artifact, same glibc version if viable | New artifact hashes and derived recipe/toolchain/source/security/replacement obligations even if the version string stays2.40. Evaluate exact native ABI/loader/plugin compatibility and both-target inventory; approve changed inputs before any build/substitution. |
| Different official Grafana base/profile with package-owned, traceable libc | New base/child pins, OS/transitive package graph and recipe; assess PostgreSQL14.1.0 plugin compatibility, complete source/legal/security closure and existing derived-profile controls. No silent Debian2.36 or different Grafana tag/image substitution. |

These are technical alternatives, not evaluated/approved adoptions. A4 has not
launched any roles or committee. Any dependency/profile change goes through
the applicable existing A4/proposer/QA gate and A1 authority chain; no committee
unanimity or stakeholder risk acceptance is fabricated.

## Compact consolidation of the already-known remaining matrix

This classifies **existing planned work**, not a new audit/research campaign.
Detailed immutable base observations:
`E/remaining-row-inventory-summary.json`, linked to A6's four service inventories.

| Remaining row | Classification and bounded work, under unchanged scope |
|---|---|
| B002 amd64 Grafana glibc | **Concrete evidence blocker**, now artifact-matched but source/build-unresolved. Stop for the disposition above. |
| PostgreSQL base Debian/PGDG sources on both targets | **Ordinary planned mapping/integration, still incomplete**, not an established unavailable-source blocker. Use actual package Source/version and exact descriptor archives/patches/notices, deduplicate only after identity checks. Inventories have158 packages and1206/1203 native paths. Server/client/JIT18 are18.7-1.pgdg12+5, but **libpq5 is19.0-2.pgdg12+1, Source postgresql-19**, on both targets. Preserve this mixed shipped inventory; it is not evidence that a19 server was selected or that only18 source is needed. No downgrade/removal or new runtime-selection guard authorized. |
| `usr/local/bin/gosu` in both PostgreSQL bases | **Ordinary planned explicit unowned-Go-binary mapping task**, not a proved source-unavailability blocker. Map each retained hash to the immutable official-image recipe/gosu source/build metadata and transitive Go notices. If that specific route fails, return the actual row/evidence under this same family, not a new undefined scope or guessed version. |
| Grafana Alpine OS packages and approved SSL delta | **Ordinary planned source/patch/notice integration**, not B002. Base has29 APK packages per target; base libssl3/libcrypto3 are3.5.9-r0. Selected derived profile uses the already-approved exact3.5.10-r0 pair. Retain origin/commit/APKBUILD/source archives and exact offline delta/signature evidence; do not substitute base source for updated packages or mark the incomplete companion passed. |
| Grafana executable and retained bundled Go plugins; selected PG datasource | **Ordinary planned corresponding-source/build/notice integration**. Use retained binaries/build metadata, exact Grafana source and matching plugin source/manifests; do not assume every plugin is either package-owned or the same repository/version. Exact selected PG14.1.0 source-manifest evidence is reusable, not a blanket proof for all base Go binaries. Any concrete mismatch is returned specifically; no new exhaustive campaign ordered here. |
| Approved derived-profile omissions/replacement | **Existing recipe realization/reconciliation**, not additional removal discretion: omit Jaeger, omit Assistant if actually packaged, replace the PostgreSQL plugin with the matching approved artifact, disable installs/updates as already required. Preserve actual base inventories versus selected effective profile; other bundled plugins are not silently omitted. Lower-layer historical bytes do not disappear. No B002 subtree deletion is included in this authority. |
| Receiver/Python mapped75 components/333 assets and companion335-file draft | **Preserve mapped evidence; ordinary completion/integration checks remain**, not75 accepted components. Crypt stays resolved. Both incomplete drafts and failed checks stay retained. Do not redo solved rows as an undefined audit. |

All five existing required checks remain **pending**, unchanged:
`image-source-closure-both-targets`,
`independent-service-corresponding-source`,
`lgpl3-incorporated-gpl3-text`, `source-companion-integration`,
`dynamic-replacement-checks`. Included license texts alone do not mark their
integration/check row passed. Same A6 owns ordinary prerequisite tasks when
A1 authorizes the applicable next step; there is **no positive prerequisite
continuation or downstream dispatch from this B002 return**.

## Preservation, tests and handoff

All41 current partial product files and17 protected/unmodified S1 files match
the A6 inventories; separate preservation results retained in `E/`.
HEAD remains `2ee3e11a6174e57f81240abddd4dc2fbd685822e`.
No product edits/tests, artifact rebuild/substitution/removal, Docker action,
agent/worktree, commit/push, global/home/native/provider/browser execution,
settings/credential/permission change or snapshot refresh.

Eleven tests passed only at their recorded hashes; latest image_inventory
changes are unvalidated. Earlier131/candidate1 evidence is not current-source
proof. Source identity, companion integration, actual runtime behavior,
independent review and legal/UI/native acceptance remain separate.

Same A6 `ses_d7b594e27ffeYvT3BZV44V8pRB`, original closed implementation
and continuation spans, same uninvoked/nonproducing A8
`ses_d9b00838cffeafL90q7Q2OhKP1`, memory22/S1freeze/five rejections
preserved. PRD READY, S2 blocked, no review-ready submission.
Committee2/3 fail/continue-search and QA dissent persist; accepted Docker
isolation risk remains **UNVERIFIED**. Stack retains its last observed
stopped state/data; no fresh Docker observation is claimed.

Own B002 span closes **escalated** to A1 with this concrete disposition, not a
new evidence/review reset or a fabricated limit count. Actual timestamps/model
attribution are recorded; token counts unavailable. Retain all artifacts,
downloads/testdata/patches/sourcebases/history/tmp/exchanges/logs/telemetry
even after DONE.
