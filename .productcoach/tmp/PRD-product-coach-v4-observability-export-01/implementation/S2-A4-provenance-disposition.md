# A4 disposition — S2-B001-native-source-provenance

## Result and scope

**Exact amd64 crypt identity resolved; S2 remains blocked pending complete
native/source packaging closure.** Return to A1/A2 for a staged continuation
of the same A6, not a dependency substitution, new review round or S2 approval.

The approved wheel's `libcrypt-bc2db45e.so.1`, SHA256
`e2a6f6ff300e287a60dfc0c6fdb76ee01e333068df7c60b4e87453d942ccda65`,
corresponds to **libxcrypt 4.5.2**, built with manylinux's glibc-compatible
`libcrypt.so.1` recipe and symbol-version-map modification. This is now
binary-specific evidence, not inference from algorithm strings/current tags.

Owner: A4, context `ses_da4531ed9ffesQXmSRjU7NBLNr`. Confidence: high for
this binary correspondence and retained source identity; not a legal verdict,
signed publication attestation or source-build reproducibility claim.
Same work, investigation span `w51-a4-S2-provenance-20261218-01`, iteration1.
A1's current verification of operating snapshot `537b743a…` is reused.

Evidence directory (all paths below relative to it unless stated):
`.productcoach/tmp/PRD-product-coach-v4-observability-export-01/validation-sandbox/S2/evidence/A4-provenance-20261218-01/`.

## Reproducible chain

1. The original wheel SHA256 remains
   `0ab32f513244d792440112e7b3b43e75de9acfb04cd2c2b6e590aaafe6530e92`.
   No artifact bytes, version, runtime dependency or approved pin changed.
2. Retained tag/run/cache evidence identifies release commit
   `e81d4474ef809f272d29ddc6b7cfabefc41091f2`,
   release-build run `47936788261`, amd64/cp314/manylinux job `147039493103`,
   and cache key `libpq-manylinux-x86_64-18.7-3.5.10`, cache ID11598299992.
   The corresponding cache-build run located is `47421027140`.
   These establish a recipe/run lead, not proof of cache contents/publication.
3. Tagged psycopg workflow uses `pypa/cibuildwheel@v4.2.0`.
   Its retained `pinned_docker_images.cfg` resolves `manylinux2014` to
   `quay.io/pypa/manylinux2014_x86_64@sha256:c163a278006f45883c117b4166b93cdc7b574b62e58292ed9e52879579841d77`.
   Downloaded manifest bytes hash to that digest; config bytes match its
   `sha256:0d004dfd19c1765341c5d464e44bf6d4703bd93cf9f204a7de01da8f5e01334d`.
   This is an immutable recipe-selected image, not today's floating tag.
4. Config history identifies libxcrypt4.5.2 and source hash
   `71513a31c01a428bccd5367a32fd95f115d6dac50fb5b60c779d5c7942aec071`.
   Layer14, digest
   `0ed130695b570a3871c0dc35e45a7f4307541729e71c9796279b66eefa34c6db`,
   contains `usr/local/lib/libcrypt.so.1`, full SHA256
   `bc2db45ec146e845246bd2610dd4d8bf8c9176adda585ba15f51dd30dbf36459`.
5. **Direct binary comparison supplies the missing independent link.**
   Auditwheel6.7.0 (the version in the wheel's SBOM) uses the first8 SHA256
   digits of the input library to rename it, then calls patchelf `--set-soname`.
   The exact retained image library yields `bc2db45e`. Beyond that short hash:
   - Nineteen file-backed sections, including all code, read-only data, GOT,
     relocations and version tables, are byte-identical.
   - Dynamic symbols are identical after resolving reordered section indices.
   - `.dynstr` is exactly the original table plus the new SONAME and NUL.
   - Dynamic changes are only DT_SONAME, DT_GNU_HASH, DT_STRTAB and DT_STRSZ.
   - Existing program descriptors survive; one non-executable metadata LOAD
     is added. Header/section changes are enumerated by the verifier.
   - **Zero unaccounted changed existing bytes**; new nonzero bytes are
     confined to relocated hash/string tables.
6. Exact upstream `libxcrypt-4.5.2.tar.xz` was acquired and its full SHA256
   matches the image's build-history source hash. The archive retains all
   source-file notices; separate `LICENSING`, `COPYING.LIB` and `AUTHORS`
   extracts are retained. `LICENSING` identifies LGPL-2.1-or-later overall
   plus file-specific licenses; do not mislabel it as glibc or LGPL3-only.

Recheck without network, installations, execution of ELF, or binary mutation:

```sh
python3 -B .productcoach/tmp/PRD-product-coach-v4-observability-export-01/validation-sandbox/S2/evidence/A4-provenance-20261218-01/verify_crypt_mapping.py
```

Actual result: `crypt-mapping-verification.json`, exit0.
`elf-section-comparison.json` retains the preliminary raw comparison.
The verifier's initial incorrect NUL expectation and correction are preserved
in `verifier-initial-failure.md`, not represented as a product failure.

## Retained source/patch/build recipe

- `libxcrypt-4.5.2.tar.xz`: exact release source and notices.
- `manylinux-layer-13.tar.gz` / `layer13-install-libxcrypt.sh`: actual build
  script from the immutable image history, not a mutable main-branch copy.
- `manylinux-layer-02.tar.gz` / `layer02-build_utils.sh`: pre-build fetch,
  hash check, compiler/linker flags, configure/make/install and strip helpers.
  The pre-build helper matches the later layer20 copy byte-for-byte.
- Script builds `.so.2`, cleans, changes `lib/libcrypt.map.in` with the retained
  sed expressions, then configures `.so.1` with
  `--disable-xcrypt-compat-files --enable-obsolete-api=glibc
  --enable-hashes=all --disable-werror`. It strips and installs the result.
  `libxcrypt-4.5.2-manylinux-so1.patch` is the derived readable map patch.
  It is evidence of the upstream recipe, not a product edit.
- `manylinux-pinned-config.json` retains the build history and environment;
  selected raw layers and extracted scripts are digest-checked.
- `auditwheel-6.7.0-wheel_abi.py` is retained upstream **repair.py** (filename
  is historical to this investigation); `auditwheel-6.7.0-patcher.py` and
  `auditwheel-6.7.0-hashfile.py` explain the packaging metadata transformation.
- `crypt-source-map.json` and `evidence-index.json` provide machine-readable
  scope/identities and hashes. The whole source archive, not three extracted
  notices alone, is the source retention basis.

No source compilation, patchelf invocation, wheel rebuild, replacement library,
new receiver image or Docker action occurred. A complete clean-room build or
byte-for-byte recreation of the wheel has **not** been performed. The proven
binary correspondence is sufficient to identify this component/recipe; it
does not supply a signed upstream publication attestation.

## Negative observations preserved, not repeated or bypassed

Original PyPI exact-wheel provenance404 and partial SBOM omission remain true.
GitHub release API returned404; initial jobs query returned502, while the
specific attempt/jobs endpoint subsequently succeeded. CI logs/artifact ZIP
requests were access-restricted (403/401); public job page adds no binary map.
No credentials, permission change, upstream contact or fabricated declaration
was used. Config build-date labels are not relied upon as publication proof.
The direct immutable-layer/ELF comparison, not cache names or timestamps,
closes the crypt identity gap.

## Staged same-A6 continuation through A1

1. A1 returns this pack to the existing A6
   `ses_d7b594e27ffeYvT3BZV44V8pRB`, retaining its original execution,
   iteration1 and closed-escalated span. A later real continuation event
   references that span/blocker; do not overwrite or reopen its old telemetry.
2. **Prerequisite-only stage:** consume/recheck this exact map and complete
   source/native closure for **both** approved targets under S2-C2 and
   dependency-resolution-v2 §7. Incorporate exact source, component notices,
   manylinux compatibility patch/build recipe and practical dynamic
   replacement/rebuild instructions into the planned package source map.
   Keep modified-source rights, LGPL/GPL and other component obligations
   separate; acquisition alone is not distribution integration or acceptance.
3. The original positive gate remains: complete effective native inventory,
   source/notices/patch/recipe mapping for every native component on both
   targets, package integration and required checks. **A4 does not mark that
   gate passed here.** Until it is evidenced, S2 stays blocked and no
   downstream runtime work, distribution or A8-ready submission is implied.
   If a concrete gap recurs, stop and return it, rather than repeating probes.
4. Only after satisfying that prerequisite, continue the original local plan.
   Reconcile all incomplete S2-C1/C2/C3 items listed in
   `S2-blocker-return.md` §§113–132. Rebuild/test a coherently prepared,
   explicitly owned current candidate under existing authority; never reuse
   candidate1's PASS for later lock/migration/lifecycle/decline-wrapper code.
   This is a strategy for A1 dispatch, not a stack restart in this mission.
5. Same independent A8 `ses_d9b00838cffeafL90q7Q2OhKP1` remains
   nonproducing/uninvoked for S2; A1 retains memory22 exclusions and all S1
   freeze/history/five rejections. Fresh A7 and actual visual gates remain.

No stakeholder dependency decision is needed merely to identify/retain this
already-bundled component under unchanged pins. This is **not** an adoption
vote, committee reversal or legal/source waiver.

## Contingency if remaining closure genuinely cannot be met

Do not silently substitute. A1/A2 must route concrete alternatives to the
existing A4 dependency gate, proposer engineer and QA/security, then collect
any necessary stakeholder decision and affected plan/pin approval:

- **Keep exact approved wheel and seek a maintainer declaration/additional
  source evidence.** No pin delta; requires a specific remaining missing
  component/hash question and authority for upstream contact/access if needed.
  Do not repeat the exhausted generic provenance/CI access probes.
- **Same psycopg release, source-built binary artifact.** New wheel hash/build
  provenance and controlled native toolchain/source/legal/security assessment;
  not authorized by keeping the version string. Both target packages, lock,
  runtime inventory, compatibility and source/replacement paths need review.
- **Pure psycopg + explicitly packaged system libpq route.** Removes the
  psycopg-binary wheel, but changes the approved artifact/dependency and native
  OS/libpq resolution. Evaluate ABI, performance, libpq18.7 requirement,
  transitive OS deltas and both-architecture source/security closure first.
  The current Python image is not evidence that suitable libpq is present.

Recommendation now: use the **unchanged-pin, mapped-source prerequisite
continuation**, not an alternative wheel or a risk waiver. If that still
fails, A1 presents these concrete tradeoffs; A4 does not launch another
committee or open-ended evidence round here.

## Preservation and operational status

`preservation-check.json`: all32 partial files and17 protected/unmodified S1
files match the A6 inventory; HEAD unchanged at
`2ee3e11a6174e57f81240abddd4dc2fbd685822e`.
No product edits/tests, agent launches, native/provider/browser runs,
global/home installs, resource/settings/credential changes, commits or pushes.
Own stack remains at its last observed stopped state; no Docker status claim
was refreshed and no data/images/evidence were deleted.

PRD stays READY; S2 stays blocked/not review-ready. Committee2/3,
unanimity-fail/continue-search and QA dissent remain. Existing Docker isolation
risk remains accepted **UNVERIFIED** with configured127.0.0.1/auth/ownership
obligations intact. All raw failures/successes, downloads/source bases,
patches/telemetry/data/history remain retained, including after DONE.

Own existing span is closed for completed research/disposition, not completed
implementation. Its start/end timestamps are real and include interruption;
continuous active time and token counts are unavailable, not reconstructed.
