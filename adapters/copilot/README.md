# GitHub Copilot CLI adapter

Implemented projection, not native acceptance. Owner: `PRD-product-coach-v4-harness-adapters-01`.

`capabilities.yaml` records dated official evidence, limitations and installation
roots; `models.yaml` owns verified model mappings; `templates/` owns native
`.agent.md` formatting. Canonical process semantics are not forked here.

```sh
python3 -B tools/build_adapters.py build --root /absolute/product-coach --harness copilot
python3 -B tools/build_adapters.py build --root /absolute/product-coach --harness copilot --check
python3 -B tools/build_adapters.py install --root /absolute/product-coach --harness copilot --target /absolute/consumer-project
```

The last command is a dry-run. Project destinations are
`.github/skills/product-coach/SKILL.md` and `.github/agents/*.agent.md`.
For `--scope user`, `--target` is an explicitly supplied home-root directory:
destinations are `.copilot/skills/product-coach/` and `.copilot/agents/` beneath
that root, not an implicitly selected host home.

Read [build/install safety, model context and exit statuses](../../dist/README.md)
before using `--apply` or `--overwrite`. No provider, credential, tool grant,
permission or unrelated `.github` configuration is installed.
See generated [capabilities](../../dist/CAPABILITIES.md),
[limitations](../../dist/LIMITATIONS.md) and the installed `adapter-context.md`
for native modes/channels and fallbacks. Prompt intent is not an OS sandbox.

Native discovery and seven native conformance scenarios remain unproven here;
the 21 cross-harness cases are `not_run`. Follow the
[provisioned acceptance plan](../../dist/README.md#native-acceptance-still-pending);
synthetic contracts do not establish native success.
