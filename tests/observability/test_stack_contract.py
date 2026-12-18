"""Build-time S2 source/inventory contracts; no Docker, ELF execution or UI."""
import copy
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import tarfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "observability/receiver"))
import native_inventory
import source_bundle
import image_inventory


class NativeSourceContracts(unittest.TestCase):
    def setUp(self):
        base = ROOT / ".productcoach/tmp/PRD-product-coach-v4-observability-export-01/validation-sandbox/S2/unit-data"
        base.mkdir(parents=True, exist_ok=True)
        self.root = Path(tempfile.mkdtemp(prefix="native-source-", dir=base))
        self.inputs = self.root / "inputs"
        self.inputs.mkdir()
        self.licenses = self.root / "observability/licenses"
        self.licenses.mkdir(parents=True)
        for name in ("README.md", "REPLACEMENT.md"):
            (self.licenses / name).write_text("Fixture-only source companion, not actual conformance.\n")
        self.inventory = {"targets": {arch: {"native_files": [{
            "wheel": arch + ".whl", "member": "library.so", "sha256": "1" * 64}],
            "external_needed": []} for arch in ("amd64", "arm64")}}
        self.map = {"schema": "pc_observability_sources.v1", "assets": {}, "components": [{
            "id": "library", "version": "fixture1", "license": "fixture-only",
            "source_assets": ["source"], "notice_assets": ["notice"], "recipe_assets": ["recipe"],
            "mapping_basis": "Synthetic unit fixture, never actual native evidence", "status": "mapped",
            "native_files": [{"architecture": arch, "wheel": arch + ".whl", "member": "library.so",
                              "sha256": "1" * 64} for arch in ("amd64", "arm64")]}],
            "external_libraries": [], "other_required_rows": []}
        for name, category in (("source", "sources"), ("notice", "notices"), ("recipe", "recipes")):
            raw = (name + "-fixture").encode()
            (self.inputs / (name + ".txt")).write_bytes(raw)
            self.map["assets"][name] = {
                "filename": name + ".txt", "sha256": hashlib.sha256(raw).hexdigest(), "category": category}
        raw = b'{"meaning":"synthetic unit fixture; never actual gate evidence"}\n'
        (self.inputs / "fixture-checks.json").write_bytes(raw)
        self.map["assets"]["fixture-checks"] = {
            "filename": "fixture-checks.json", "sha256": hashlib.sha256(raw).hexdigest(), "category": "maps"}
        self.map["other_required_rows"] = [
            {"id": key, "status": "verified", "evidence": "fixture-checks"}
            for key in sorted(source_bundle.REQUIRED_CHECKS)]
        self.write_map()

    def write_map(self):
        (self.licenses / "source-map.json").write_text(json.dumps(self.map))

    def verify(self):
        with patch.object(source_bundle, "inventory", return_value=self.inventory):
            return source_bundle.verify(self.root, self.root / "wheels", self.inputs)

    def test_bad_elf_profile_and_truncation_rejected_without_loading(self):
        for raw in (b"", b"MZ" + b"x" * 64, b"\x7fELF\x01\x01" + b"\0" * 58):
            with self.assertRaises(ValueError):
                native_inventory.elf_metadata(raw)
        header = struct.pack("<16sHHIQQQIHHHHHH", b"\x7fELF\x02\x01" + b"\0" * 10,
                             3, 62, 1, 0, 0, 4096, 0, 64, 56, 0, 64, 1, 0)
        with self.assertRaisesRegex(ValueError, "truncated_elf"):
            native_inventory.elf_metadata(header)

    def test_complete_fixture_stages_only_explicit_companion_files(self):
        report, selected = self.verify()
        self.assertEqual(report["pending"], [])
        target = self.root / "companion"
        source_bundle.stage(report, selected, target)
        self.assertEqual(sorted(report["files"]), sorted(selected))
        self.assertEqual((target / "sources/source.txt").read_bytes(), b"source-fixture")
        self.assertFalse((target / ".productcoach").exists())
        self.assertFalse((target / "INCOMPLETE-NOT-FOR-DISTRIBUTION").exists())
        self.assertFalse(any("runtime" in name for name in selected))

    def test_hash_mismatch_and_symlink_are_not_source_success(self):
        (self.inputs / "source.txt").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "hash_mismatch"):
            self.verify()
        target = self.inputs / "symlink.txt"
        target.symlink_to(self.inputs / "notice.txt")
        self.map["assets"]["source"]["filename"] = target.name
        self.write_map()
        with self.assertRaisesRegex(ValueError, "symlink"):
            self.verify()

    def test_private_or_traversing_input_paths_rejected(self):
        for name in ("../private", "/absolute", ".productcoach", "sub/file.txt", ""):
            self.map["assets"]["source"]["filename"] = name
            self.write_map()
            with self.assertRaisesRegex(ValueError, "invalid_source_asset"):
                self.verify()

    def test_unknown_native_member_and_changed_hash_fail_closed(self):
        self.map["components"][0]["native_files"][0]["member"] = "nonexistent.so"
        self.write_map()
        with self.assertRaisesRegex(ValueError, "nonexistent_native_file"):
            self.verify()
        self.map["components"][0]["native_files"][0]["member"] = "library.so"
        self.map["components"][0]["native_files"][0]["sha256"] = "2" * 64
        self.write_map()
        with self.assertRaisesRegex(ValueError, "mapping_hash_mismatch"):
            self.verify()

    def test_incomplete_cannot_be_published_as_complete(self):
        self.map["components"][0]["native_files"].pop()
        self.write_map()
        report, selected = self.verify()
        self.assertTrue(report["pending"])
        target = self.root / "not-created"
        with self.assertRaisesRegex(ValueError, "gate_incomplete"):
            source_bundle.stage(report, selected, target)
        self.assertFalse(target.exists())
        draft = self.root / "draft"
        source_bundle.stage(report, selected, draft, draft=True)
        self.assertTrue((draft / "INCOMPLETE-NOT-FOR-DISTRIBUTION").is_file())

    def test_external_libraries_and_required_checks_not_implied_by_wheel_map(self):
        self.inventory["targets"]["amd64"]["external_needed"] = ["libc.so.6"]
        self.map["other_required_rows"][0].update(status="pending", evidence="")
        self.write_map()
        report, _ = self.verify()
        self.assertIn("external:amd64:libc.so.6", report["pending"])
        self.assertIn("required:" + self.map["other_required_rows"][0]["id"], report["pending"])

    def test_required_check_rows_cannot_be_removed_or_replaced_with_unknown(self):
        self.map["other_required_rows"].pop()
        self.write_map()
        with self.assertRaisesRegex(ValueError, "required_source_checks"):
            self.verify()

    def test_duplicate_mapping_rejected_and_existing_target_never_overwritten(self):
        self.map["components"][0]["native_files"].append(
            copy.deepcopy(self.map["components"][0]["native_files"][0]))
        self.write_map()
        with self.assertRaisesRegex(ValueError, "duplicate_native_mapping"):
            self.verify()
        self.map["components"][0]["native_files"].pop()
        self.write_map()
        report, selected = self.verify()
        with self.assertRaisesRegex(ValueError, "must_be_new"):
            source_bundle.stage(report, selected, self.inputs)
        self.assertEqual((self.inputs / "source.txt").read_bytes(), b"source-fixture")

    def layer(self, entries):
        body = io.BytesIO()
        with tarfile.open(fileobj=body, mode="w:gz") as archive:
            for name, value in entries.items():
                member = tarfile.TarInfo(name)
                if isinstance(value, tuple):
                    member.type = tarfile.SYMTYPE
                    member.linkname = value[0]
                    archive.addfile(member)
                else:
                    member.size = len(value)
                    archive.addfile(member, io.BytesIO(value))
        raw = body.getvalue()
        digest = hashlib.sha256(raw).hexdigest()
        (self.inputs / (digest + ".tar.gz")).write_bytes(raw)
        return {"digest": "sha256:" + digest, "size": len(raw)}

    def test_image_overlay_whiteouts_and_merged_usr_ownership(self):
        first = self.layer({"lib": ("usr/lib",), "usr/lib/library.so": b"\x7fELFfixture",
                            "usr/share/doc/old/copyright": b"old",
                            "var/lib/dpkg/status": b"Package: library\nStatus: install ok installed\nVersion: 1\n\n",
                            "var/lib/dpkg/info/library.list": b"/lib/library.so\n"})
        second = self.layer({"usr/share/doc/.wh..wh..opq": b"",
                             "usr/share/doc/new/copyright": b"new"})
        fs, bodies = image_inventory.overlay({"layers": [first, second]}, self.inputs)
        self.assertNotIn("usr/share/doc/old/copyright", fs)
        self.assertEqual(bodies["usr/share/doc/new/copyright"], b"new")
        packages, owners = image_inventory.debian_packages(fs, bodies)
        self.assertEqual(packages["library"]["Version"], "1")
        self.assertEqual(owners["usr/lib/library.so"], "library")
        self.assertEqual(image_inventory.resolve(fs, "lib/library.so"), "usr/lib/library.so")

    def test_image_root_opacity_layer_hash_and_unsafe_paths(self):
        first = self.layer({"old": b"old"})
        second = self.layer({".wh..wh..opq": b"", "new": b"new"})
        fs, _ = image_inventory.overlay({"layers": [first, second]}, self.inputs)
        self.assertNotIn("old", fs)
        self.assertIn("new", fs)
        first["size"] += 1
        with self.assertRaisesRegex(ValueError, "layer_mismatch"):
            image_inventory.overlay({"layers": [first]}, self.inputs)
        for name in ("../escape", "/absolute"):
            with self.assertRaisesRegex(ValueError, "unsafe_image_member"):
                image_inventory.safe_name(name)


if __name__ == "__main__":
    unittest.main()
