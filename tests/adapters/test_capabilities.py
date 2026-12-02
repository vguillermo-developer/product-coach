"""S1 acceptance/negative cases; official evidence is reviewed, never fetched by tests."""

from __future__ import annotations

import contextlib
import copy
import datetime as dt
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools import adapter_data as adapters
from tools.project_config import Context
from tools.resolve_models import HARNESSES, TIERS, load_adapter_tiers, resolve

ROOT = Path(__file__).resolve().parents[2]
AS_OF = dt.date(2026, 11, 30)
DATE_AFTER_AS_OF = (AS_OF + dt.timedelta(days=1)).isoformat()
EVIDENCE_DATES = {("opencode", "agent_discovery", "docs"): "2026-11-30"}


class CapabilityDataTests(unittest.TestCase):
    def setUp(self):
        self.data = {h: adapters.load_adapter(ROOT / "adapters", h, as_of=AS_OF)
                     for h in HARNESSES}

    def assert_error(self, errors, path, message=""):
        self.assertTrue(any(path in error and message in error for error in errors), errors)

    def test_all_prd_dimensions_and_official_dated_sources(self):
        """S1-AC-1: real ready matrix and official evidence, no inferred absence."""
        for harness, pair in self.data.items():
            with self.subTest(harness=harness):
                data = pair["capabilities"]
                self.assertEqual([], adapters.validate_capabilities(data, harness, as_of=AS_OF))
                self.assertEqual(set(adapters.REQUIRED_DIMENSIONS), set(data["capabilities"]))
                unresolved = set()
                for name, cell in data["capabilities"].items():
                    if cell["status"] == "unverified":
                        unresolved.add(name)
                    for source_name, source in cell["evidence"].items():
                        expected_date = EVIDENCE_DATES.get((harness, name, source_name), "2026-11-20")
                        self.assertEqual(expected_date, source["date"])
                        self.assertTrue(source["url"].startswith("https://"))
                        self.assertTrue(source["detail"])
                    if cell["status"] != "supported":
                        self.assertEqual({"reason", "fallback", "lost_guarantee"}, set(cell["limitation"]))
                        self.assertTrue(all(cell["limitation"].values()))
                    if name in adapters.SECURITY_DIMENSIONS:
                        self.assertEqual({"enforcement", "boundary", "conditions"}, set(cell["security"]))
                        self.assertTrue(all(cell["security"].values()))
                self.assertEqual(set(), unresolved)

    def test_injected_unknown_cells_block_readiness_and_loading(self):
        """Unknown cells must never be silently treated as supported, absent or ready."""
        for harness, pair in self.data.items():
            data = copy.deepcopy(pair["capabilities"])
            data["capabilities"]["token_usage"]["status"] = "unverified"
            errors = adapters.validate_capabilities(data, harness, as_of=AS_OF)
            self.assertEqual(1, len(errors), errors)
            self.assert_error(errors, "capabilities.token_usage.status", "blocks readiness")
            self.assertEqual([], adapters.validate_capabilities(data, harness, require_ready=False, as_of=AS_OF))
            with tempfile.TemporaryDirectory() as tmp:
                directory = self.copy_pair(Path(tmp), harness)
                path = directory / harness / "capabilities.yaml"
                text = path.read_text()
                source = "  token_usage:\n    status: partial\n"
                self.assertEqual(1, text.count(source))
                path.write_text(text.replace(source, "  token_usage:\n    status: unverified\n"))
                with self.assertRaises(adapters.AdapterDataError) as caught:
                    adapters.load_adapter(directory, harness, as_of=AS_OF)
                self.assertIn("blocks readiness", str(caught.exception))
                adapters.load_adapter(directory, harness, require_ready=False, as_of=AS_OF)

    def test_opencode_agent_discovery_documentary_contract(self):
        """DTA-F01: retained official V2 documentation read 2026-11-30, not a native run."""
        data = self.data["opencode"]["capabilities"]
        cell = data["capabilities"]["agent_discovery"]
        self.assertEqual("supported", cell["status"])
        self.assertEqual("Native plural agents directories and .md extension are recorded in installation.",
                         cell["summary"])
        self.assertEqual({
            "url": "https://opencode.ai/docs/agents#locations",
            "date": "2026-11-30",
            "detail": ".opencode/agents/<name>.md and ~/.config/opencode/agents/<name>.md; "
                      "project directories are searched from the current directory to the filesystem root "
                      "and nested paths become agent IDs.",
        }, cell["evidence"]["docs"])
        self.assertEqual(".opencode/agents", data["installation"]["project"]["agents"])
        self.assertEqual("~/.config/opencode/agents", data["installation"]["user"]["agents"])
        self.assertEqual(".md", data["installation"]["agent_extension"])
        self.assertEqual(["description", "mode", "model"], data["native_agent"]["fields"])

    def copy_pair(self, base, harness):
        directory = base / "adapters"
        target = directory / harness
        target.mkdir(parents=True)
        for name in ("capabilities", "models"):
            shutil.copyfile(ROOT / "adapters" / harness / f"{name}.yaml", target / f"{name}.yaml")
        return directory

    def test_partial_token_and_generic_plan_capabilities(self):
        for harness, pair in self.data.items():
            cell = pair["capabilities"]["capabilities"]["token_usage"]
            self.assertEqual("partial", cell["status"])
            fallback = cell["limitation"]["fallback"]
            self.assertIn("actual supplied native counts", fallback)
            self.assertIn("established actor/step attribution", fallback)
            self.assertIn("otherwise record unavailable", fallback)
            self.assertIn("Never difference shared/project/session aggregates", fallback)
            self.assertIn("No universal automatic model-context visibility", cell["limitation"]["lost_guarantee"])
        cell = self.data["opencode"]["capabilities"]["capabilities"]["plan_approval_ui"]
        self.assertEqual("partial", cell["status"])
        self.assertIn("interaction_channel=native_ui", cell["limitation"]["fallback"])
        self.assertIn("stakeholder_decision=go_ahead", cell["limitation"]["fallback"])
        self.assertIn("no dedicated tool existence or absence is claimed", cell["limitation"]["reason"])

    def test_model_maps_exact_canonical_tiers_and_existing_consumers(self):
        """S1-AC-2 / ADP-012: existing resolver and kick-off contract unchanged."""
        ctx = Context(ROOT)
        for harness, pair in self.data.items():
            data = pair["models"]
            self.assertEqual([], adapters.validate_models(data, harness, as_of=AS_OF))
            self.assertEqual(TIERS, set(data["tiers"]))
            self.assertEqual(data["tiers"], load_adapter_tiers(ROOT / "adapters", harness))
            self.assertEqual(data["tiers"], ctx.mapping(harness))
            self.assertEqual(sorted(data["tiers"].values()), ctx.offered_models()[harness]["models"])
            for tier, model in data["tiers"].items():
                result = resolve("A5", harness, {"A5": tier}, {}, ROOT / "adapters")
                self.assertEqual(model, result["model"])
                self.assertEqual("adapter_mapping", result["source"])
                self.assertEqual(model, data["verification"][tier]["model_id"])
                self.assertEqual("verified", data["verification"][tier]["status"])
                for source in data["verification"][tier]["evidence"].values():
                    self.assertEqual("2026-11-20", source["date"])

    def test_native_discovery_and_honest_security_contract(self):
        paths = {
            "copilot": (".github/skills", ".github/agents", ".agent.md"),
            "opencode": (".opencode/skills", ".opencode/agents", ".md"),
            "codex": (".agents/skills", ".codex/agents", ".toml"),
        }
        for harness, (skills, agents, extension) in paths.items():
            data = self.data[harness]["capabilities"]
            self.assertEqual(skills, data["installation"]["project"]["skills"])
            self.assertEqual(agents, data["installation"]["project"]["agents"])
            self.assertEqual(extension, data["installation"]["agent_extension"])
            self.assertIs(False, data["native_agent"]["permissions_emitted"])
            self.assertNotIn("permissions", data["native_agent"]["fields"])
        self.assertEqual(["primary", "subagent", "all"], self.data["opencode"]["capabilities"]["native_agent"]["mode_values"])
        self.assertIn("include-custom-instructions=true", self.data["copilot"]["capabilities"]["native_agent"]["repository_instructions"])
        for harness in ("copilot", "opencode"):
            for name in adapters.SECURITY_DIMENSIONS:
                self.assertNotEqual("os_sandbox", self.data[harness]["capabilities"]["capabilities"][name]["security"]["enforcement"])
        self.assertEqual("os_sandbox", self.data["codex"]["capabilities"]["capabilities"]["security_command_execution"]["security"]["enforcement"])

    def test_missing_unknown_keys_and_bad_types(self):
        cases = [
            (("capabilities", "fresh_context"), None, "capabilities.fresh_context", "must be a map"),
            (("capabilities", "extra"), {}, "capabilities.extra", "unknown key"),
            (("capabilities", "skill_format", "status"), "yes", "skill_format.status", "expected one of"),
            (("capabilities", "skill_format", "summary"), True, "skill_format.summary", "string"),
            (("native_agent", "permissions_emitted"), True, "permissions_emitted", "must be false"),
            (("native_agent", "fields"), ["description", "model", "permissions"], "fields[2]", "expected one of"),
            (("native_agent", "mode_values"), ["agent"], "mode_values[0]", "expected one of"),
            (("installation", "agent_extension"), ".yaml", "agent_extension", "expected one of"),
            (("installation", "skill_entrypoint"), "instructions.md", "skill_entrypoint", "SKILL.md"),
        ]
        for keys, value, path, message in cases:
            with self.subTest(keys=keys):
                data = copy.deepcopy(self.data["opencode"]["capabilities"])
                node = data
                for key in keys[:-1]:
                    node = node[key]
                node[keys[-1]] = value
                self.assert_error(adapters.validate_capabilities(data, "opencode", require_ready=False, as_of=AS_OF), path, message)
        data = copy.deepcopy(self.data["copilot"]["capabilities"])
        del data["capabilities"]["skill_format"]
        self.assert_error(adapters.validate_capabilities(data, "copilot", require_ready=False), "capabilities.skill_format", "missing")
        self.assert_error(adapters.validate_capabilities([], "copilot"), "capabilities", "map")

    def test_selected_harness_native_contract_rejects_cross_harness_data(self):
        for harness, pair in self.data.items():
            for other, other_pair in self.data.items():
                if other == harness:
                    continue
                for require_ready in (False, True):
                    with self.subTest(harness=harness, other=other, require_ready=require_ready):
                        data = copy.deepcopy(pair["capabilities"])
                        data["native_agent"] = copy.deepcopy(other_pair["capabilities"]["native_agent"])
                        data["installation"]["agent_extension"] = other_pair["capabilities"]["installation"]["agent_extension"]
                        errors = adapters.validate_capabilities(data, harness, require_ready=require_ready, as_of=AS_OF)
                        self.assert_error(errors, "installation.agent_extension", "expected one of")
                        self.assert_error(errors, "native_agent.instruction_source", "expected one of")
                        with tempfile.TemporaryDirectory() as tmp:
                            directory = self.copy_pair(Path(tmp), harness)
                            path = directory / harness / "capabilities.yaml"
                            source = path.read_text()
                            foreign = (ROOT / "adapters" / other / "capabilities.yaml").read_text()
                            native_block = foreign.split("native_agent:\n", 1)[1].split("\ncapabilities:\n", 1)[0]
                            before, rest = source.split("native_agent:\n", 1)
                            cells = rest.split("\ncapabilities:\n", 1)[1]
                            path.write_text(before + "native_agent:\n" + native_block + "\ncapabilities:\n" + cells)
                            with self.assertRaises(adapters.AdapterDataError) as caught:
                                adapters.load_adapter(directory, harness, require_ready=require_ready, as_of=AS_OF)
                            self.assertIn("native_agent.instruction_source", str(caught.exception))
            contract = adapters.NATIVE_CONTRACTS[harness]
            for field in contract["required_fields"]:
                data = copy.deepcopy(pair["capabilities"])
                data["native_agent"]["fields"].remove(field)
                self.assert_error(adapters.validate_capabilities(data, harness, require_ready=False), "native_agent.fields", f"missing required native field {field}")
            for key, value in (("model_field", "description"), ("instruction_source", "arbitrary_prompt"),
                               ("mode_values", [] if harness == "opencode" else ["primary"])):
                data = copy.deepcopy(pair["capabilities"])
                data["native_agent"][key] = value
                self.assert_error(adapters.validate_capabilities(data, harness, require_ready=False), f"native_agent.{key}", "expected")
        for require_ready in (False, True):
            data = copy.deepcopy(self.data["opencode"]["capabilities"])
            data["native_agent"]["fields"].append("include-custom-instructions")
            self.assert_error(adapters.validate_capabilities(data, "opencode", require_ready=require_ready), "native_agent.fields[3]", "expected one of")

    def test_evidence_negative_cases_have_source_key_paths(self):
        for key, value, message in (
            ("url", "https://docs.github.com.evil.test/en/copilot/agents", "official HTTPS"),
            ("url", "http://docs.github.com/en/copilot/agents", "official HTTPS"),
            ("url", "https://evil@docs.github.com/en/copilot/agents", "official HTTPS"),
            ("url", "https://docs.github.com/en/copilot/../other", "official HTTPS"),
            ("url", "https://docs.github.com/en/copilot/%2e%2e/other", "official HTTPS"),
            ("url", "https://docs.github.com/en/copilot/agents?token=secret", "official HTTPS"),
            ("date", "2026-02-30", "real YYYY-MM-DD"),
            ("date", "not-a-date", "real YYYY-MM-DD"),
            ("date", DATE_AFTER_AS_OF, "real YYYY-MM-DD"),
            ("date", True, "real YYYY-MM-DD"),
            ("detail", "", "non-empty"),
        ):
            data = copy.deepcopy(self.data["copilot"]["capabilities"])
            data["capabilities"]["skill_format"]["evidence"]["docs"][key] = value
            self.assert_error(adapters.validate_capabilities(data, "copilot", require_ready=False, as_of=AS_OF),
                              f"capabilities.skill_format.evidence.docs.{key}", message)
        data["capabilities"]["skill_format"]["evidence"] = {}
        self.assert_error(adapters.validate_capabilities(data, "copilot", require_ready=False), "skill_format.evidence", "non-empty")

    def test_partial_absent_and_security_limits_are_required(self):
        for status in ("partial", "absent", "unverified"):
            for missing in ("reason", "fallback", "lost_guarantee"):
                data = copy.deepcopy(self.data["copilot"]["capabilities"])
                cell = data["capabilities"]["question_ui"]
                cell["status"] = status
                del cell["limitation"][missing]
                self.assert_error(adapters.validate_capabilities(data, "copilot", require_ready=False),
                                  f"question_ui.limitation.{missing}", "missing")
        data = copy.deepcopy(self.data["codex"]["capabilities"])
        cell = data["capabilities"]["security_command_execution"]
        for key in ("boundary", "conditions"):
            broken = copy.deepcopy(data)
            broken["capabilities"]["security_command_execution"]["security"][key] = ""
            self.assert_error(adapters.validate_capabilities(broken, "codex", require_ready=False), f"security.{key}", "non-empty")
        cell["security"]["enforcement"] = "unverified"
        self.assert_error(adapters.validate_capabilities(data, "codex", require_ready=False), "security_command_execution.status", "stay unverified")
        cell["status"] = "supported"
        cell["security"]["enforcement"] = "none"
        self.assert_error(adapters.validate_capabilities(data, "codex", require_ready=False), "security.enforcement", "actual harness enforcement")

    def test_models_missing_extra_mismatched_unverified_and_malformed(self):
        for harness in HARNESSES:
            original = self.data[harness]["models"]
            data = copy.deepcopy(original)
            del data["tiers"]["fast"]
            self.assert_error(adapters.validate_models(data, harness), "tiers.fast", "missing")
            data = copy.deepcopy(original)
            data["tiers"]["ultra"] = "wrong"
            self.assert_error(adapters.validate_models(data, harness), "tiers.ultra", "unknown key")
            data = copy.deepcopy(original)
            data["verification"]["fast"]["model_id"] = "other"
            self.assert_error(adapters.validate_models(data, harness), "verification.fast.model_id", "must equal")
            data = copy.deepcopy(original)
            data["verification"]["fast"]["status"] = "unverified"
            self.assert_error(adapters.validate_models(data, harness), "verification.fast.status", "blocks readiness")
            self.assertEqual([], adapters.validate_models(data, harness, require_ready=False, as_of=AS_OF))
            data["verification"]["fast"]["status"] = "verified"
            data["verification"]["fast"]["release_status"] = "preview"
            self.assert_error(adapters.validate_models(data, harness), "release_status", "stable")
            data["tiers"]["balanced"] = "not a model; echo bad"
            self.assert_error(adapters.validate_models(data, harness), "tiers.balanced", "invalid native")
        data = copy.deepcopy(self.data["opencode"]["models"])
        data["tiers"]["fast"] = "gpt-6-luna"
        self.assert_error(adapters.validate_models(data, "opencode"), "tiers.fast", "invalid native")
        self.assert_error(adapters.validate_models({}, "other"), "harness", "unsupported")

    def test_installation_unsafe_paths_and_inconsistent_formats(self):
        for scope, value in (("project", "../skills"), ("project", "/etc/skills"),
                             ("project", ".github//skills"), ("project", "$(cmd)/skills"),
                             ("user", "home/skills"), ("user", "~/../skills")):
            data = copy.deepcopy(self.data["copilot"]["capabilities"])
            data["installation"][scope]["skills"] = value
            self.assert_error(adapters.validate_capabilities(data, "copilot", require_ready=False), f"installation.{scope}.skills", "safe")
        data = copy.deepcopy(self.data["codex"]["capabilities"])
        data["installation"]["agent_extension"] = ".md"
        self.assert_error(adapters.validate_capabilities(data, "codex", require_ready=False), "agent_extension", ".toml")

    def test_strict_yaml_and_duplicate_key_paths(self):
        valid = "root:\n  text: 'It''s data: not code'\n  values:\n    - item\n  empty: []\n"
        self.assertEqual({"root": {"text": "It's data: not code", "values": ["item"], "empty": []}}, adapters.parse_data(valid))
        bad = (
            "root:\n  key: first\n  key: second\n",
            "root: {key: one, key: two}\n",
            "root: &alias value\n",
            "root: *alias\n",
            "root: !!str value\n",
            "root: |\n  multiline\n",
            "root: [one, two]\n",
            "root: \"bad\\nquote\"\n",
            "root: 'unterminated\n",
            "---\nroot: value\n",
            "root:\n   odd: value\n",
            "root:\n\tkey: value\n",
            "root: value\n  child: invalid\n",
            "root: value\n- extra\n",
        )
        for text in bad:
            with self.subTest(text=text), self.assertRaises(adapters.AdapterDataError):
                adapters.parse_data(text)
        with self.assertRaises(adapters.AdapterDataError) as caught:
            adapters.parse_data(bad[0])
        self.assertIn("root.key", str(caught.exception))
        self.assertIn("duplicate key", str(caught.exception))

    def test_io_unsupported_harness_size_utf8_and_symlink_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            directory = base / "adapters"
            (directory / "copilot").mkdir(parents=True)
            with self.assertRaises(adapters.AdapterDataError) as caught:
                adapters.load_adapter(directory, "../../codex")
            self.assertIn("unsupported harness", str(caught.exception))
            with self.assertRaises(adapters.AdapterDataError) as caught:
                adapters.load_adapter(directory, "copilot")
            self.assertIn("capabilities.yaml", str(caught.exception))
            path = directory / "copilot/capabilities.yaml"
            path.write_bytes(b"x" * (adapters.MAX_BYTES + 1))
            with self.assertRaises(adapters.AdapterDataError) as caught:
                adapters.load_adapter(directory, "copilot")
            self.assertIn("exceeds", str(caught.exception))
            path.write_bytes(b"\xff")
            with self.assertRaises(adapters.AdapterDataError) as caught:
                adapters.load_adapter(directory, "copilot")
            self.assertIn("UTF-8", str(caught.exception))
            path.unlink()
            outside = base / "outside.yaml"
            outside.write_text("schema: malicious\n")
            path.symlink_to(outside)
            with self.assertRaises(adapters.AdapterDataError) as caught:
                adapters.load_adapter(directory, "copilot")
            self.assertIn("symlink escapes", str(caught.exception))
        with self.assertRaises(adapters.AdapterDataError):
            adapters.parse_data("#" * (adapters.MAX_BYTES + 1))

    def test_bounded_oversized_integer_has_parse_load_and_cli_error_contract(self):
        text = "root:\n  number: " + "9" * 5000 + "\n"
        self.assertLess(len(text), adapters.MAX_BYTES)
        with self.assertRaises(adapters.AdapterDataError) as caught:
            adapters.parse_data(text)
        self.assert_error(caught.exception.errors, "root.number", "numeric scalar")
        self.assertEqual({"number": 42}, adapters.parse_data("number: 42\n"))
        self.assertEqual({"number": int("9" * adapters.MAX_NUMERIC_DIGITS)},
                         adapters.parse_data("number: " + "9" * adapters.MAX_NUMERIC_DIGITS + "\n"))
        for value in ("9" * (adapters.MAX_NUMERIC_DIGITS + 1), "-" + "9" * 5000,
                      "9" * 5000 + ".0"):
            with self.assertRaises(adapters.AdapterDataError) as caught:
                adapters.parse_data("number: " + value + "\n")
            self.assert_error(caught.exception.errors, "number", "numeric scalar")
        self.assertEqual({"number": "9" * 5000}, adapters.parse_data("number: '" + "9" * 5000 + "'\n"))
        with tempfile.TemporaryDirectory() as tmp:
            directory = self.copy_pair(Path(tmp), "copilot")
            (directory / "copilot" / "capabilities.yaml").write_text(text)
            with self.assertRaises(adapters.AdapterDataError) as caught:
                adapters.load_adapter(directory, "copilot", as_of=AS_OF)
            self.assert_error(caught.exception.errors, "root.number", "numeric scalar")
            result = subprocess.run([sys.executable, str(ROOT / "tools/adapter_data.py"),
                                     "--adapters", str(directory), "--harness", "copilot"],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(1, result.returncode)
            self.assertEqual("", result.stderr)
            report = json.loads(result.stdout)
            self.assertIs(False, report["ready"])
            self.assert_error(report["adapters"][0]["errors"], "root.number", "numeric scalar")

    def test_shared_parser_value_error_preserves_adapter_key_path_and_cause(self):
        cause = ValueError("numeric conversion rejected")
        with mock.patch.object(adapters, "loads", side_effect=cause):
            with self.assertRaises(adapters.AdapterDataError) as caught:
                adapters.parse_data("root:\n  number: 42\n")
        self.assert_error(caught.exception.errors, "root.number", "numeric conversion rejected")
        self.assertIs(cause, caught.exception.__cause__)

    def test_real_ready_default_loading_and_cli_exit_zero(self):
        for harness in HARNESSES:
            self.assertEqual(self.data[harness], adapters.load_adapter(ROOT / "adapters", harness, as_of=AS_OF))
            with tempfile.TemporaryDirectory() as tmp:
                directory = self.copy_pair(Path(tmp), harness)
                pair = adapters.load_adapter(directory, harness, as_of=AS_OF)
                self.assertEqual(self.data[harness], pair)
                result = subprocess.run([sys.executable, str(ROOT / "tools/adapter_data.py"),
                                         "--adapters", str(directory), "--harness", harness],
                                        capture_output=True, text=True, check=False)
                self.assertEqual(0, result.returncode, result.stderr + result.stdout)
                self.assertIs(True, json.loads(result.stdout)["ready"])
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            status = adapters.main(["--adapters", str(ROOT / "adapters")])
        result = json.loads(stream.getvalue())
        self.assertEqual(0, status)
        self.assertIs(True, result["ready"])
        self.assertEqual(HARNESSES, [item["harness"] for item in result["adapters"]])
        self.assertTrue(all(item["ready"] and not item["errors"] for item in result["adapters"]))


if __name__ == "__main__":
    unittest.main()
