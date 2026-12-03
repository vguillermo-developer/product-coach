# Adapter distribution and usage

This README is human-maintained and preserved by the builder. Payloads,
`BUILD.json`, per-harness `manifest.json`, `CAPABILITIES.md` and `LIMITATIONS.md`
are generated only by `tools/build_adapters.py`; do not edit those by hand.
Owner: `PRD-product-coach-v4-harness-adapters-01` (still READY, not accepted).

## Role identity contract

Current source/builds use `role-id-alignment-v2`: Frontend Engineer (`A6`) and
QA Engineer (`A7`), with unchanged slugs, responsibilities and gates. Previously,
v1 used Frontend (`A7`) / QA (`A6`). This cutover is explicit and incompatible,
not an alias or automatic migration. Match evidence and tools to their source/
installation contract; do not relabel or combine historical actor reports.
Review project-owned code references/overrides before adopting the new package;
do not change an in-flight setup silently. See `core/naming.md` in the packaged
resources and [source transition note](../docs/product/v4/migration/role-id-alignment-v2.md).
The older delivery-status narrative below is retained as historical context,
not a claim that the identity change is accepted or an installation migrated.

## Build and check

Run from the source checkout with Python 3.11+ (stdlib only). `--root` identifies
the Product Coach **source** root, not the consumer project or install destination.

```sh
python3 -B tools/build_adapters.py build --root /absolute/product-coach --harness all
python3 -B tools/build_adapters.py --root /absolute/product-coach --check
```

`--harness` accepts `copilot`, `opencode`, `codex` or `all`. A single-harness check
uses `build --harness X --check` with exactly the build's context. Mixing all and
single contexts reports drift; the tool does not silently discard other outputs.
The no-subcommand invocation without `--check` regenerates only `agents/INDEX.md`.
Check freshly renders canonical inputs and reports missing/changed/extra files;
stored manifests cannot bless manual edits. Unknown output files are preserved
and block publication, not deleted. Preparation is staged before publication;
per-file replacement is atomic, not a crash-proof multi-directory transaction.

### Models and project ownership

Without `--project`, builds use the shipped default profile/mappings. To apply an
existing validated consumer configuration, add `--project /absolute/consumer-project`
to **both build and check**. The consumer owns `.productcoach/config.yaml` and
its standards; generation does not repair or rewrite either.
Effective models follow `core/models.md`: profile/tier defaults, project tier
remaps and per-agent/overlay overrides. Manifest rows retain the effective model,
profile, tier and source. Mappings/preferences are not authentication,
subscriptions, availability or entitlement claims.

At execution retain `model_requested` versus observed `model_actual`. If unavailable,
use the canonical available-model/context-pack fallback; do not claim fulfillment.
Unknown actual mode/effort or unattributable token usage is not invented.
User-scope installation rejects project-specific builds rather than globalizing
project preferences. Project installation of such a build requires the matching
consumer identity/configuration; use a default build for user scope.

## Install: dry-run first

```sh
python3 -B tools/build_adapters.py install --root /absolute/product-coach --harness opencode --target /absolute/consumer-project
python3 -B tools/build_adapters.py install --root /absolute/product-coach --harness opencode --target /absolute/consumer-project --apply
# User-scope example: this target is explicitly the intended home-root directory.
python3 -B tools/build_adapters.py install --root /absolute/product-coach --harness codex --scope user --target /absolute/explicit-user-home-root
```

These are consumer instructions, not permission to write to anyone's home.
`--target` is mandatory. Default `--scope project` resolves discovery paths
beneath that project; `--scope user` resolves documented `~/...` paths beneath
the **explicit target-as-home root**, never implicit host-home selection.
No provider/authentication/permission/sandbox/MCP grants or existing settings are
configured. See each [Copilot](../adapters/copilot/README.md),
[OpenCode](../adapters/opencode/README.md), [Codex](../adapters/codex/README.md)
guide for exact discovery locations.

The installer verifies fresh canonical provenance/build context before planning
all selected harnesses. Default output is `DRY RUN: no files written`, with
`CREATE`, `UNCHANGED`, `CONFLICT` paths and counts. It does not create a missing
target. Even a dry-run listing conflicts may exit0: it has only planned changes,
not approved or installed them. No implicit rebuild occurs.

Only `--apply` writes. Equal files remain unchanged; differing files require
explicit consent: interactive `Overwrite these files? [y/N]` (yes/y), or
`--apply --overwrite`. No/empty/EOF/interrupt cancels; noninteractive conflicts
without overwrite cancel the whole planned install. `--overwrite` alone is invalid.
Unknown/user files and configurations are preserved. Sources and target topology
are rechecked; symlinks/unsafe paths, stale/forged manifests or context mismatch
fail closed. Staging/recheck failure writes nothing. An IO interruption during
publication can leave an explicitly reported written prefix; inspect and dry-run
again rather than assuming rollback.

Exit statuses: 0 = successful build/fresh check/dry-run/apply; 1 = drift or
validation/filesystem failure (read the named error and rerun check/dry-run after
correction); 2 = invalid CLI usage or cancelled installation. A successful apply
reports that native discovery/conformance was **not tested**.

## Capabilities and process fallbacks

[CAPABILITIES.md](CAPABILITIES.md) records official sources/dates; unknown
`unverified` cells block generation. [LIMITATIONS.md](LIMITATIONS.md) lists every
partial/absent dimension, fallback and lost guarantee. Installed
`skills/product-coach/adapter-context.md` carries selected-harness context.
One public `SKILL.md` loads private `instructions.md` resources and eight native
role wrappers progressively; the resolved skill root is passed to specialists.
The runtime includes canonical delivery/review-memory/scope schemas and eight
helpers, including `delivery.py`; developer-only conformance tooling is not shipped.

Native modes, question/approval UI, context freshness and token visibility vary.
Use the declared native mapping when available, otherwise canonical text/channel
or sequential context-pack fallback. Record `independence: not_achieved` when a
fresh independent context is unavailable and warn once per session. Neither
fallbacks nor prompt write scopes waive gates or grant OS security protections.
`KD-ADP-001` stays **open, accepted nonblocking** in its narrow external-reference
scope; it is not fixed and is not a capability/gate waiver.

## Documentary, static and synthetic delivery basis

The current acceptance basis is `documentary-static-synthetic-v2`: official
formats/paths, generated payload/provenance checks, owned-fixture installation
checks and synthetic invariant/gate contracts. Original mandatory native-proof
obligations are **deprecated, not PASS**. Actual native discovery and all
**21 native cases remain optional/deferred `not_run`**, not observed equivalence.
Static fixtures and scratch installs are not native discovery/model runs or
host permission refusals. Historical failed probes remain evidence, not passes.
OpenCode discovery can inherit ancestor agents through the filesystem root;
an explicit installer target is not a native discovery-isolation boundary.

The original six story and integrated code reviews remain approved. The bounded
S7 documentary correction still requires its independent delta review; amended
A6 technical/A2 functional validation, applicable A3 resulting-copy/build CLI UX
confirmation/reuse and explicit stakeholder acceptance remain pending.
No QA/DONE or PID application follows from static success. Optional S4-UX-N01
CLI wording remains unchanged.

Any future actual discovery/native collection requires separate authorization,
including real installs or paid calls, and separately owned clean consumer
projects. Capture actual client versions, requested/actual models, original
manifests, installed bytes and authentic raw evidence using
[tests/conformance](../tests/conformance/README.md). Read-only
`tools/conformance.py validate/report` checks mechanics, not native origin or
acceptance. Independent QA must assess provenance, uncovered/manual dimensions
and cross-client differences; limitations never excuse invariant/gate violations.
