# Role identity transition: role-id-alignment-v2

Owner change: `PRD-product-coach-role-id-alignment-01`, decision `RID-D01`.
This note describes the new source contract; acceptance, PID application,
publication and installed-package adoption remain separate lifecycle decisions.

| Contract | Frontend Engineer | QA Engineer |
|---|---|---|
| `role-id-alignment-v1` (previous sources/installations) | `A7` | `A6` |
| `role-id-alignment-v2` (new sources/builds) | `A6` | `A7` |

Only these role codes change. Slugs `frontend-engineer` / `qa-engineer`, names,
missions, model defaults, review/validation independence and workflow semantics
are preserved. Frontend produces visual/interactive work; QA remains the fresh
independent validator. Code Reviewer (`A8`) still owns review; Product Owner
(`A2`) still owns functional validation on the standard path.

## Determine provenance before interpreting a code

Use the source revision/build provenance and the corresponding installation,
not a timestamp or a bare `A6`/`A7`. With insufficient provenance, identity is
undetermined: obtain context rather than guessing. Historical `migrated_from`
anchors, dated migration sections, DONE PRDs and old evidence keep their
original meaning. General A1..A8 enumerations remain the same set of actors.

V2 tools validate/report the v2 contract; they do not promise to interpret v1
evidence. Retain the compatible installation for ongoing v1 work and its reports.
Keep reports separate by contract; do not silently relabel, rewrite, aggregate
or convert old telemetry, approvals, handoffs or plans. No aliases, record-version
metadata, automatic migrator or multi-version runtime is introduced.

## Explicit consumer adoption

Before using a v2 package for new work:

1. Retain the compatible installation/context needed by in-flight v1 work.
2. Review project-owned `A6`/`A7` references, especially `models.agents` overrides,
   engineering standards `applies_to`, automation and new plans. Keep preferences
   with their intended role: old QA A6 becomes QA A7; old frontend A7 becomes
   frontend A6. Do not treat this example as consent to write settings.
3. Use the project's normal approval/configuration process to adopt the changed
   references and new package explicitly. No builder/install silently rewrites
   models, credentials, permissions or consumer artifacts. Tier-only remaps and
   unchanged overlay names need no role-code swap.
4. Generate/validate the new package with identical source/model context. Native
   installation/discovery/conformance still requires its own authorization and
   evidence; a build or this note does not prove it.

The PID continues to express the accepted baseline until this PRD closes after
the required validation/acceptance. Other historical/open PRDs are not rewritten
in bulk; interpret their references with their provenance and review future
definitions when resumed. Public guide labels are coordinated in their own PRD,
not silently edited by this migration.

## Repository-local development exception (not consumer requirements)

This repository's work is operated by a frozen v1 snapshot while developing v2.
Its operational QA is A6 and frontend A7; its emitted evidence remains v1.
Its project config contains only tier remaps, and its own project standards
retain v1 `applies_to` for that helper. They are not distributed runtime defaults
and are not migrated mid-work. A future explicit installation/pin adoption must
review them. Consumers do not need this self-hosting arrangement, manager, pins
or snapshots; none is part of the product migration feature.
