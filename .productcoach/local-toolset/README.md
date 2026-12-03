# Project-local frozen Product Coach

This is operational setup for developing Product Coach itself, **not** an adapter
installer/conformance result, accepted final native adapters, or product release.
At initial bootstrap (2026-11-23), S2 was blocked after review2
`repeated_failure`; setup did not authorize a third correction/review. Consult
the work item's current progress for its subsequent status.

## Roots and selection

- **Project root:** the real repository. Configuration, PID/PRDs, implementation,
  progress, and telemetry stay here.
- **ProductCoach root:** one private byte-copy release under
  `.productcoach/local-toolset/snapshots/<content-id>/`. Original `SKILL.md` names
  and references are unchanged. No symlinks/hardlinks to live sources.
- `ACTIVE.json` holds only project-relative release/manifest paths and identity.
  `pins/<PRD-id>.json` independently and immutably selects a release for work.
  Existing pins survive every refresh; old releases remain available.

Run from the real project root (or substitute its absolute path for `$PWD`):

```sh
python3 -B .productcoach/local-toolset/manage.py check --project "$PWD"
python3 -B .productcoach/local-toolset/manage.py pin --project "$PWD" --work-id PRD-example-01
python3 -B .productcoach/local-toolset/manage.py check --project "$PWD" --work-id PRD-example-01
```

The JSON `root` is the **exact absolute ProductCoach root** to pass to every
subagent/context pack, alongside the real project root and work id. Read that
root's original `SKILL.md`, then its roles/rules/workflows/internal skills.
Resolve once per work item, not again per role. Missing/tampered resources mean
stop/report; never fall back to live sources or a global skill.

One native discovery entry exists at `.opencode/skills/product-coach/SKILL.md`.
It only redirects; private snapshot assets are outside native discovery trees.
No native role wrappers, provider/security configs, or external packages are
installed. Native discovery/agent obedience is not tested by paid/native runs.

This self-hosting arrangement is a peculiarity of **this repository only**.
Nothing is globally registered or installed in home directories, other projects,
or official product distribution locations. The local manager, inventory, pins,
native shim, root AGENTS, and operational contract are not runtime inventory or
product distribution payloads. No canonical source or product distributor is
modified to implement this behavior.

## First installation

Only when no active installation exists:

```sh
python3 -B .productcoach/local-toolset/manage.py bootstrap --project "$PWD" --initial-s1-maps
```

The explicit initial exception permits only dirty/untracked paths among the
three S1-reviewed `adapters/<harness>/models.yaml` files. Manifest provenance
records their actual status and the current source HEAD, rather than pretending
the runtime is HEAD-clean or the unfinished adapters accepted. Other audited
runtime WIP blocks bootstrap. Project config/providers are never copied/edited.
Repeat bootstrap refuses; use `check` for idempotent verification.

## Closure-only refresh

Finish the required independent review, QA, stakeholder acceptance, and closure
using the **current pinned workflow throughout**. Only after authoritative
Metadata state is `DONE`, promote reviewed/accepted runtime sources for future
work:

```sh
python3 -B .productcoach/local-toolset/manage.py refresh --project "$PWD" \
  --closed-prd docs/product/v4/PRDs/PRD-example-01.md --reviewed-sources
python3 -B .productcoach/local-toolset/manage.py check --project "$PWD"
```

This is agent-invoked, never a watcher, daemon, hook, live-sync, or per-edit step.
`--reviewed-sources` attests that the selected runtime is reviewed and accepted;
the helper verifies recorded DONE, **not all acceptance gates**. It cannot infer
QA acceptance or unrelated WIP from git cleanliness. It conservatively refuses
any dirty/untracked audited runtime path at refresh. If accepted work is still
uncommitted or unrelated runtime WIP exists, retain the old release and report/
defer; never commit just to satisfy this helper. If genuinely needed, explicitly
supply `--source /absolute/PROJECT/in-project-reviewed-source-tree` (a separate
validated git tree inside this repository with the audited paths); its absolute
location is not persisted. The CLI refuses other target projects or external
source trees. A clean
tree still requires human/agent acceptance verification. Inventory additions
require a deliberate audit, not recursive discovery or an adapter builder.

## Integrity and limits

The explicit inventory includes the delivery contract, its scope-change and
review-memory schemas, `tools/delivery.py`, and the generated agent index referenced
by the workflow index. These are frozen byte copies too, not live lookups.
On 2026-12-02 the stakeholder explicitly authorized replacing the incomplete
initial installation and the static-guide work pin before specialist execution.
The previous pointers are retained under `recovery/`; old snapshots are unchanged.
This one-time recovery does not authorize repinning other work or live-sync.

`inventory.txt` is the explicit audited source list: core/schema, canonical
agents plus overlays and their referenced INDEX, all workflows/default standards and
READMEs, all internal skills/original entrypoints plus the UI review asset,
eight runtime helpers, and only three adapter model maps. No project state,
docs, config, `.github`, tests, dist, builder/checker/installer, or repository
recursion. Manifests record paths, SHA-256, byte sizes, source provenance.
Content IDs depend only on path/hash/size, not timestamps or source/temp paths.
Same runtime content reuses its original immutable manifest/provenance.

Every operation rejects symlink components, unsafe relative paths, nonregular
or non-UTF8 resources, and files larger than 2 MB. Release traversal is bounded
to 1000 entries and never follows unknown links. Checks compare against the
release manifest/inventory, **not live source**; missing, changed, and extra
entries (including empty directories) fail. Known ACTIVE is replaced atomically
only after a unique owned stage validates and is atomically published. Pins are
separate immutable records. A fail-fast exclusive operation lock serializes
writers. Failed/duplicate staging directories and orphaned prepared releases are
intentionally retained, as are old releases and unknown local-toolset files.
After a crash, inspect `.operation-lock` before manually removing that exact
stale owned lock. No automatic broad cleanup or pruning is provided.

Immutability is a convention plus integrity checks, **not** chmod/read-only
enforcement, an OS sandbox, hostile concurrent filesystem defense, or signed
provenance. A local attacker able to rewrite this helper/pointers can defeat
checks. Atomic rename protects normal process failures, not a guarantee of
crash/power-loss durability across all filesystems. Pins and release content
must not be manually edited. `.gitignore` does not enforce context exclusion.

## Runtime helpers

Always use `python3 -B` / `PYTHONDONTWRITEBYTECODE=1`. With `PC_ROOT` set to the
verified absolute snapshot root, use:

```sh
python3 -B "$PC_ROOT/tools/project_config.py" validate --project "$PWD"
python3 -B "$PC_ROOT/tools/project_config.py" entry W1 --project "$PWD"
python3 -B "$PC_ROOT/tools/resolve_models.py" --project "$PWD" --harness opencode --json
python3 -B "$PC_ROOT/tools/standards.py" effective --project "$PWD"
python3 -B "$PC_ROOT/tools/telemetry.py" validate --root "$PWD" --work-id PRD-example-01
```

Helpers derive toolset schemas/roles/standards from snapshot `__file__`.
`project_config`/`resolve_models`/`standards` use `--project` for project state;
telemetry's **`--root` means real project**, not ProductCoach root. Workflow rules
use snapshot defaults and explicit real-project input files; PID freshness uses
its documented project input arguments. Never put outputs in a release.
Reading live code to implement/test the product is allowed; executing live
prompt rules/utilities as the operational toolset is not.

The stakeholder's execution override `openai/gpt-6.1-sol#medium` remains explicit
session context, not a saved config/map edit.

## Verification

```sh
python3 -B -m unittest discover -s .productcoach/local-toolset -p 'test_*.py' -v
```

Tests create owned temporary dummy source/project trees only. They cover byte
copies/isolation, deterministic identity/reuse, tampering, DONE guards and
atomic failure preservation, WIP policy, path/link/size/UTF8 limits, stable
pins, and relocated runtime helpers with dummy project metadata. No credentials,
native agent execution, paid model calls, acceptance, or S2 review is performed.
