# OpenCode V2 adapter

Implemented projection, not native acceptance. Owner: `PRD-product-coach-v4-harness-adapters-01`.

`capabilities.yaml` owns dated official evidence and limitations; `models.yaml`
owns verified tier/model mappings; `templates/` emits native Markdown agents.
The installed skill carries canonical roles/workflows and private instructions.

```sh
python3 -B tools/build_adapters.py build --root /absolute/product-coach --harness opencode
python3 -B tools/build_adapters.py build --root /absolute/product-coach --harness opencode --check
python3 -B tools/build_adapters.py install --root /absolute/product-coach --harness opencode --target /absolute/consumer-project
```

Installation defaults to dry-run and project scope:
`.opencode/skills/product-coach/SKILL.md` and `.opencode/agents/*.md`.
For `--scope user`, supply a home-root explicitly as `--target`; paths become
`.config/opencode/skills/product-coach/` and `.config/opencode/agents/` beneath
it. The tool never chooses the actual host home implicitly.

Read [shared usage and safety](../../dist/README.md) for `--apply`, conflict
confirmation/cancellation, exit codes and project-specific build identity.
Model preferences do not provision provider access; no provider, permission,
credential, MCP or existing harness settings are changed.
The generated [capability matrix](../../dist/CAPABILITIES.md),
[limitations](../../dist/LIMITATIONS.md) and installed `adapter-context.md`
describe native mode/channel mappings and sequential-pack fallbacks. Unknown
actual model/mode/token usage stays unknown, not a claimed native guarantee.

AC-ADP-003/004 remain unproven; all21 native cases remain `not_run`.
See the [provisioned acceptance plan](../../dist/README.md#native-acceptance-still-pending).
Code review, QA and formal UX validation are separate gates, not implied by build.
