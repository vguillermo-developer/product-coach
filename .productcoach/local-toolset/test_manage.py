"""Run: python3 -B -m unittest discover -s .productcoach/local-toolset -p 'test_*.py' -v"""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent.parent
spec = importlib.util.spec_from_file_location("local_manage", HERE / "manage.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="productcoach-local-test-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.project = self.base / "project"
        self.source = self.base / "source"
        self.project.mkdir()
        self.source.mkdir()
        for p in m.inventory():
            target = self.source / p
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(m.read(SOURCE / p))
        self.provenance = patch.object(m, "provenance", return_value={
            "head": "owned-fixture-not-a-real-git-commit",
            "audited_paths_with_changes": [], "path_status": {},
            "source_location": "explicit-source-tree"})
        self.provenance.start()
        self.addCleanup(self.provenance.stop)

    def boot(self):
        return m.install(self.project, self.source)

    def done(self, state="DONE", extra=""):
        path = self.project / "docs/PRD-owned-test-01.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"# Owned test\n\n## Metadata\n- state: `{state}`\n\n## Notes\n{extra}\n")
        return path

    def refresh(self, path=None):
        return m.install(self.project, self.source, refresh=True,
                         closed=str(path or self.done()), reviewed=True)

    def test_bootstrap_bytes_not_links_isolated_and_repeatable(self):
        ref, root = self.boot()
        self.assertEqual(len(m.inventory()), len(m.entries(root)))
        for p in m.inventory():
            self.assertEqual((root / p).read_bytes(), (self.source / p).read_bytes())
            self.assertFalse((root / p).is_symlink())
            self.assertEqual((root / p).stat().st_nlink, 1)
            self.assertNotEqual((root / p).stat().st_ino, (self.source / p).stat().st_ino)
        with self.assertRaises(ValueError):
            self.boot()
        ref2, root2 = self.refresh()
        self.assertEqual((ref, root), (ref2, root2))
        (self.source / "SKILL.md").write_text("edited live source\n")
        self.assertEqual(m.select(self.project)[0], ref)
        other = self.base / "other-project"
        other.mkdir()
        # Timestamp, location, and provenance do not define runtime content id.
        os.utime(self.source / "core/limits.md", (100, 100))
        (self.source / "SKILL.md").write_bytes((root / "SKILL.md").read_bytes())
        self.assertEqual(m.install(other, self.source)[0]["content_id"], ref["content_id"])

    def test_missing_changed_extra_files_and_directories(self):
        ref, root = self.boot()
        skill = root / "SKILL.md"
        original = skill.read_bytes()
        skill.unlink()
        with self.assertRaises(OSError):
            m.select(self.project)
        skill.write_bytes(b"tampered\n")
        with self.assertRaises(ValueError):
            m.select(self.project)
        skill.write_bytes(original)
        extra = root / "extra"
        extra.mkdir()
        with self.assertRaises(ValueError):
            m.select(self.project)
        extra.rmdir()
        extra.write_text("unknown preserve me")
        with self.assertRaises(ValueError):
            m.select(self.project)
        self.assertEqual(extra.read_text(), "unknown preserve me")

    def test_pin_stable_through_refresh_and_tamper_checks_pin(self):
        old, oldroot = self.boot()
        work = "PRD-owned-pinned-01"
        self.assertEqual(m.pin(self.project, work)[0], old)
        before = (self.project / m.HOME / f"pins/{work}.json").read_bytes()
        (self.source / "SKILL.md").write_bytes((self.source / "SKILL.md").read_bytes() + b"\n")
        new, _ = self.refresh()
        self.assertNotEqual(old["content_id"], new["content_id"])
        self.assertEqual(m.pin(self.project, work)[0], old)
        self.assertEqual(m.select(self.project, work)[1], oldroot)
        self.assertEqual((self.project / m.HOME / f"pins/{work}.json").read_bytes(), before)
        (oldroot / "SKILL.md").write_text("tamper")
        m.select(self.project)
        with self.assertRaises(ValueError):
            m.select(self.project, work)

    def test_inventory_evolution_does_not_invalidate_existing_pin(self):
        old, oldroot = self.boot()
        work = "PRD-owned-inventory-evolution-01"
        m.pin(self.project, work)
        before = (self.project / m.HOME / f"pins/{work}.json").read_bytes()
        paths = m.inventory()
        removed = "standards/README.md"
        added = "core/owned-new-runtime.md"
        (self.source / added).write_text("owned reviewed new runtime resource\n")
        evolved = sorted((set(paths) - {removed}) | {added})
        with patch.object(m, "inventory", return_value=evolved):
            new, newroot = self.refresh()
            self.assertNotEqual(new["content_id"], old["content_id"])
            self.assertTrue((newroot / added).is_file())
            self.assertFalse((newroot / removed).exists())
            self.assertEqual(m.select(self.project, work), (old, oldroot))
            self.assertEqual(m.select(self.project), (new, newroot))
        # Both directions are independent of the currently installed inventory.
        self.assertEqual(m.select(self.project), (new, newroot))
        self.assertEqual(m.select(self.project, work), (old, oldroot))
        self.assertEqual((self.project / m.HOME / f"pins/{work}.json").read_bytes(), before)

    def test_manifest_resource_validation(self):
        _, root = self.boot()
        manifest = m.load(root / "MANIFEST.json")
        original = manifest["resources"]
        bad_records = [
            None, [], original + [original[-1]], list(reversed(original)),
            [{"path": "../outside", "size": 0, "sha256": "a" * 64}],
            [{"path": "/outside", "size": 0, "sha256": "a" * 64}],
            [{"path": "MANIFEST.json", "size": 0, "sha256": "a" * 64}],
            [{"path": "a" * 513, "size": 0, "sha256": "a" * 64}],
            [{"path": "a", "size": True, "sha256": "a" * 64}],
            [{"path": "a", "size": -1, "sha256": "a" * 64}],
            [{"path": "a", "size": m.MAX_BYTES + 1, "sha256": "a" * 64}],
            [{"path": "a", "size": 0, "sha256": "not-a-hash"}],
            [{"path": "a", "size": 0, "sha256": 123}],
            [{"path": "a", "size": 0, "sha256": "a" * 64, "unknown": True}],
            [{"path": p, "size": 0, "sha256": "a" * 64} for p in ("a", "a/b")],
            [original[0]] * m.MAX_ENTRIES,
        ]
        for records in bad_records:
            with self.subTest(records=str(records)[:100]):
                changed = {**manifest, "resources": records,
                           "content_id": m.content_id(records)}
                raw = m.encoded(changed)
                (root / "MANIFEST.json").write_bytes(raw)
                with self.assertRaises(ValueError):
                    m.verify_release(root, changed["content_id"], m.digest(raw))

    def test_done_metadata_only_and_failures_preserve_active(self):
        ref, _ = self.boot()
        active = self.project / m.HOME / "ACTIVE.json"
        before = active.read_bytes()
        for state, extra in [("READY", "DONE"), ("QA", "- state: `DONE`"), ("DRAFT", "## DONE")]:
            with self.assertRaises(ValueError):
                self.refresh(self.done(state, extra))
            self.assertEqual(active.read_bytes(), before)
        for text in ["# DONE", "## Metadata\n- state: `DONE`\n- state: `READY`\n",
                     "## Metadata\n- state: `DONE`\n## Metadata\n- state: `DONE`\n"]:
            path = self.done()
            path.write_text(text)
            with self.assertRaises(ValueError):
                self.refresh(path)
        (self.source / "SKILL.md").write_text("new accepted bytes")
        original_verify = m.verify_release

        def fail_stage(root, *args):
            if "staging" in root.parts:
                raise ValueError("injected stage validation failure")
            return original_verify(root, *args)
        with patch.object(m, "verify_release", side_effect=fail_stage):
            with self.assertRaises(ValueError):
                self.refresh()
        self.assertEqual(active.read_bytes(), before)
        with patch.object(m.os, "replace", side_effect=OSError("injected activation failure")):
            with self.assertRaises(OSError):
                self.refresh()
        self.assertEqual(active.read_bytes(), before)
        self.assertEqual(m.select(self.project)[0], ref)

    def test_wip_policy_and_attestation(self):
        prov = {"head": "fixture", "audited_paths_with_changes": ["tools/telemetry.py"]}
        with patch.object(m, "provenance", return_value=prov):
            with self.assertRaises(ValueError):
                m.install(self.project, self.source, initial_maps=True)
        prov["audited_paths_with_changes"] = sorted(m.MAPS)
        with patch.object(m, "provenance", return_value=prov):
            ref, root = m.install(self.project, self.source, initial_maps=True)
            self.assertIn("S1-reviewed uncommitted", m.load(root / "MANIFEST.json")["provenance"]["initial_model_maps"])
            with self.assertRaises(ValueError):
                self.refresh()
        with self.assertRaises(ValueError):
            m.install(self.project, self.source, refresh=True, closed=str(self.done()))
        self.assertEqual(m.select(self.project)[0], ref)

    def test_safe_paths_bounded_utf8_and_symlinks(self):
        for value in ["../x", "/x", "a/../x", "a//x", "./x", "a\\x"]:
            with self.assertRaises(ValueError):
                m.inside(self.project, value)
        for value in ["../x", "PRD-x/../../x", "PRD-" + "a" * 200]:
            with self.assertRaises(ValueError):
                m.pin(self.project, value)
        path = self.source / "SKILL.md"
        original = path.read_bytes()
        for data in [b"\xff", b"a" * (m.MAX_BYTES + 1)]:
            path.write_bytes(data)
            with self.assertRaises(ValueError):
                self.boot()
        path.unlink()
        path.symlink_to(SOURCE / "SKILL.md")
        with self.assertRaises(ValueError):
            self.boot()
        path.unlink()
        path.write_bytes(original)
        target = self.project / m.HOME / "snapshots"
        target.symlink_to(self.base, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.boot()
        target.unlink()
        ref, root = self.boot()
        (root / "outside").symlink_to(self.base, target_is_directory=True)
        with self.assertRaises(ValueError):
            m.select(self.project)
        with self.assertRaises(ValueError):
            self.refresh(self.base / "PRD-outside.md")

    def test_unknown_files_preserved(self):
        base = self.project / m.HOME
        base.mkdir(parents=True)
        unknown = base / "unknown.txt"
        unknown.write_text("user content")
        self.boot()
        self.assertEqual(unknown.read_text(), "user content")
        active = base / "ACTIVE.json"
        active.write_text('{"unknown":"pointer"}')
        before = active.read_bytes()
        with self.assertRaises(KeyError):
            self.refresh()
        self.assertEqual(active.read_bytes(), before)

    def test_inventory_excludes_operational_and_unfinished_product_payloads(self):
        paths = m.inventory()
        self.assertEqual(set(p for p in paths if p.startswith("adapters/")), m.MAPS)
        self.assertEqual(set(p for p in paths if p.startswith("tools/")), {
            f"tools/{name}.py" for name in ("project_config", "resolve_models", "standards",
                                          "yaml_subset", "workflow_rules", "pid_freshness",
                                          "telemetry", "delivery")})
        for required in ("agents/INDEX.md", "core/delivery.md",
                         "core/schemas/review_memory.v1.yaml",
                         "core/schemas/scope_change.v1.yaml"):
            self.assertIn(required, paths)
        for p in paths:
            self.assertFalse(p.startswith((".productcoach/", ".opencode/", ".github/",
                                           "docs/", "tests/", "dist/")))
            self.assertNotEqual(p, "AGENTS.md")
        self.assertIn("skills/review-ui-ux/references/ui-review-playbook.md", paths)
        proc = subprocess.run([sys.executable, "-B", str(HERE / "manage.py"), "bootstrap",
                               "--project", str(self.project)], capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("only its own repository", proc.stderr)
        self.assertFalse((self.project / m.HOME).exists())

    def test_relocated_runtime_helpers_against_real_dummy_project(self):
        _, root = self.boot()
        config = self.project / ".productcoach/config.yaml"
        config.write_text("schema: project_config.v1\nmodels:\n  profile: default\n")
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}

        def run(tool, *args):
            proc = subprocess.run([sys.executable, "-B", str(root / "tools" / tool), *map(str, args)],
                                  cwd=self.base, env=env, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            return json.loads(proc.stdout)
        self.assertTrue(run("project_config.py", "validate", "--project", self.project)["valid"])
        self.assertTrue(run("project_config.py", "entry", "W1", "--project", self.project)["start"])
        self.assertTrue(run("project_config.py", "entry", "W8", "--project", self.project)["start"])
        models = run("resolve_models.py", "--project", self.project, "--json")
        self.assertTrue(any(r["source"] == "adapter_mapping" for r in models))
        self.assertTrue(run("standards.py", "validate", "--project", self.project)["valid"])
        self.assertTrue(run("standards.py", "effective", "--project", self.project)["standards_effective"])
        # Import in an isolated interpreter: assert __file__ defaults and canonical workflow assets.
        code = (
            "import sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
            "import workflow_rules as w, telemetry as t, pid_freshness as p; "
            "r=w.Repo(); assert len(r.agents)==8; assert len(r.workflows)==9; "
            "assert r.limits; assert w.escalation_path('A5')[-1]=='stakeholder'; "
            "assert t.SKILL_ROOT==r.root; assert r.schema('progress'); "
            "print('ok')"
        )
        proc = subprocess.run([sys.executable, "-B", "-c", code, str(root / "tools")],
                              cwd=self.base, env=env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        run("telemetry.py", "validate", "--root", self.project, "--all")
        m.select(self.project)  # Helpers must not create bytecode or project state in release.
        self.assertFalse((root / ".productcoach").exists())


if __name__ == "__main__":
    unittest.main()
