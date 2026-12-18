"""S2 generic descriptor/setup inventory; fixtures are not native conformance."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import adapter_build
from observation_contract import ContractError
from observability import integration_descriptor, setup_integration


class SetupInventoryTest(unittest.TestCase):
    def setUp(self):
        base = ROOT / ".productcoach/tmp/PRD-product-coach-v4-observability-export-01/validation-sandbox/S2/unit-data"
        base.mkdir(parents=True, exist_ok=True)
        self.root = Path(tempfile.mkdtemp(prefix="setup-", dir=base))
        self.runtime, self.project = self.root / "runtime", self.root / "project"
        self.runtime.mkdir()
        self.project.mkdir()

    def descriptor(self, harness):
        directory = self.runtime / "adapters" / harness / "observability"
        directory.mkdir(parents=True)
        source = {"opencode": {"index.js": b"export default {id:'pc',setup(){}};\n"},
                  "copilot": {"extension.mjs": b"export {};\n"},
                  "codex": {
                      "hooks.json": json.dumps({"hooks": {"SessionStart": [{"hooks": [{
                          "type": "command",
                          "command": "{{python}} -B {{runtime_root}}/tools/observability.py status",
                          "timeout": 1}]}]}}).encode(),
                      "mcp-registration.json": json.dumps({"transport": "stdio", "command": "{{python}}",
                          "args": ["-B", "{{runtime_root}}/tools/codex_observability_mcp.py"]}).encode()
                  }}[harness]
        kinds = {"index.js": "plugin", "extension.mjs": "extension", "hooks.json": "hooks",
                 "mcp-registration.json": "mcp"}
        artifacts = []
        for name, raw in source.items():
            path = directory / name
            path.write_bytes(raw)
            artifacts.append({"path": path.relative_to(self.runtime).as_posix(),
                              "sha256": hashlib.sha256(raw).hexdigest(), "target_kind": kinds[name]})
        if harness == "codex":
            path = self.runtime / "tools/codex_observability_mcp.py"
            path.parent.mkdir()
            path.write_bytes(b"# controlled fixture; never executed\n")
            artifacts.append({"path": "tools/codex_observability_mcp.py",
                              "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "target_kind": "support"})
        value = {"integration_id": "00000000-0000-4000-8000-000000000101",
                 "revision": "00000000-0000-4000-8000-000000000102",
                 "host_capability_target": "fixture-only", "capabilities": {}, "artifacts": artifacts,
                 "native_setup": {"source": artifacts[0]["path"],
                                  "consent_revision": "00000000-0000-4000-8000-000000000102"}}
        (directory / "capabilities.json").write_text(json.dumps(value))
        return directory, value

    def test_explicit_s1_inventory_and_private_resources_excluded(self):
        self.assertIn("core/schemas/pc_observation.v1.yaml", adapter_build.CANONICAL_RESOURCES)
        self.assertTrue({"observability.py", "observation_contract.py", "observation_state.py"}
                        <= set(adapter_build.RUNTIME_TOOLS))
        rendered = adapter_build.render_build(ROOT, "opencode")
        payload = [path for path in rendered if path.startswith("dist/opencode/")]
        self.assertTrue(any(path.endswith("/tools/observability.py") for path in payload))
        self.assertFalse(any("/.productcoach/" in path or "/AGENTS.md" in path or
                             "/docs/product/" in path or "/local-toolset/" in path for path in payload))

    def test_absence_does_not_invent_assets(self):
        self.assertIsNone(integration_descriptor(self.runtime, "opencode"))
        self.assertEqual(setup_integration(self.runtime, self.project, self.root / "state", "opencode")["status"],
                         "unsupported")
        self.assertEqual(list(self.project.iterdir()), [])

    def test_hash_unknown_source_and_traversal_fail_closed(self):
        directory, value = self.descriptor("opencode")
        (directory / "private.txt").write_text("do not package")
        with self.assertRaises(ContractError):
            integration_descriptor(self.runtime, "opencode")
        # Retain this negative fixture; use a different harness for hash mismatch.
        directory, value = self.descriptor("copilot")
        (directory / "extension.mjs").write_text("changed")
        with self.assertRaises(ContractError):
            integration_descriptor(self.runtime, "copilot")
        value["artifacts"][0]["path"] = "../outside"
        (directory / "capabilities.json").write_text(json.dumps(value))
        with self.assertRaises(ContractError):
            integration_descriptor(self.runtime, "copilot")
        self.assertEqual(list(self.project.iterdir()), [])

    def test_plan_decline_stale_consent_and_apply_preserve_unrelated(self):
        self.descriptor("opencode")
        sentinel = self.project / "opencode.jsonc"
        sentinel.write_bytes(b'{"providers":{"private":"DO_NOT_DISPLAY"},"permissions":{"*":"ask"}}\n')
        before = sentinel.read_bytes()
        plan = setup_integration(self.runtime, self.project, self.root / "state", "opencode")
        self.assertEqual(plan["status"], "planned")
        self.assertNotIn("DO_NOT_DISPLAY", json.dumps(plan))
        self.assertEqual(setup_integration(self.runtime, self.project, self.root / "state",
                                          "opencode", decline=True)["status"], "declined")
        self.assertFalse((self.project / ".opencode").exists())
        with self.assertRaises(ContractError):
            setup_integration(self.runtime, self.project, self.root / "state", "opencode",
                              apply=True, consent="stale")
        result = setup_integration(self.runtime, self.project, self.root / "state", "opencode",
                                   apply=True, consent=plan["consent"])
        self.assertEqual(result["status"], "files_applied_native_trust_pending")
        self.assertEqual(sentinel.read_bytes(), before)
        self.assertTrue((self.project / ".opencode/plugins/productcoach-observability/index.js").is_file())

    def test_changed_target_invalidates_exact_consent(self):
        self.descriptor("copilot")
        plan = setup_integration(self.runtime, self.project, self.root / "state", "copilot")
        target = self.project / ".github/extensions/productcoach-observability/extension.mjs"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"existing unrelated extension")
        with self.assertRaises(ContractError):
            setup_integration(self.runtime, self.project, self.root / "state", "copilot",
                              apply=True, consent=plan["consent"])
        self.assertEqual(target.read_bytes(), b"existing unrelated extension")

    def test_codex_merges_only_own_hooks_and_appends_local_stdio(self):
        self.descriptor("codex")
        directory = self.project / ".codex"
        directory.mkdir()
        config = b'# unchanged prefix\nmodel="existing"\n[mcp_servers.other]\ncommand="sentinel"\n'
        (directory / "config.toml").write_bytes(config)
        existing_hook = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "existing"}]}]}}
        (directory / "hooks.json").write_text(json.dumps(existing_hook))
        plan = setup_integration(self.runtime, self.project, self.root / "state", "codex")
        setup_integration(self.runtime, self.project, self.root / "state", "codex",
                          apply=True, consent=plan["consent"])
        self.assertTrue((directory / "config.toml").read_bytes().startswith(config))
        actual = tomllib.loads((directory / "config.toml").read_text())
        self.assertEqual(actual["mcp_servers"]["other"], {"command": "sentinel"})
        self.assertEqual(actual["mcp_servers"]["productcoach-observability"]["command"], sys.executable)
        self.assertEqual(json.loads((directory / "hooks.json").read_text())["hooks"]["Stop"],
                         existing_hook["hooks"]["Stop"])

    def test_native_disabled_policy_is_never_enabled(self):
        self.descriptor("codex")
        directory = self.project / ".codex"
        directory.mkdir()
        before = b"[features]\nhooks=false\n"
        (directory / "config.toml").write_bytes(before)
        result = setup_integration(self.runtime, self.project, self.root / "state", "codex", apply=True)
        self.assertEqual(result["status"], "disabled")
        self.assertEqual((directory / "config.toml").read_bytes(), before)
        self.assertFalse((directory / "hooks.json").exists())


if __name__ == "__main__":
    unittest.main()
