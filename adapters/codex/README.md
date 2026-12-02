# Codex CLI adapter

Implemented projection, not native acceptance. Owner: `PRD-product-coach-v4-harness-adapters-01`.

`capabilities.yaml` records dated official evidence, discovery and limitations;
`models.yaml` owns model mappings. `templates/agent.toml.tmpl` emits standalone
custom-agent TOML. `templates/openai.yaml` is distinct skill UI metadata,
projected into the public skill's `agents/openai.yaml`, not another custom agent.

```sh
python3 -B tools/build_adapters.py build --root /absolute/product-coach --harness codex
python3 -B tools/build_adapters.py build --root /absolute/product-coach --harness codex --check
python3 -B tools/build_adapters.py install --root /absolute/product-coach --harness codex --target /absolute/consumer-project
```

The dry-run plans project `.agents/skills/product-coach/SKILL.md` and
`.codex/agents/*.toml`. With `--scope user`, `--target` is the explicit home-root;
`.agents/skills/product-coach/` and `.codex/agents/` are relative to that supplied
directory, never an implicitly chosen actual home.

Read [shared usage/safety/model context](../../dist/README.md) before `--apply`.
No approval/sandbox/provider/credential/MCP configuration is emitted or changed.
Native preferences are not a model entitlement. See generated
[capabilities](../../dist/CAPABILITIES.md), [limitations](../../dist/LIMITATIONS.md)
and installed `adapter-context.md` for available modes/channels, fallbacks and
lost guarantees; process gates remain required under every fallback.

Native discovery and seven scenarios per harness still need trusted collection
and independent QA: all21 are `not_run`, AC-ADP-003/004 unproven.
Use the [provisioned acceptance plan](../../dist/README.md#native-acceptance-still-pending);
a copied skill, UI metadata or synthetic pass is not native acceptance.
