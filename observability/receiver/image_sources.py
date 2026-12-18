#!/usr/bin/env python3
"""Integrate checked Debian/CPython image sources into the source companion.

No downloads, Docker or native execution. Reads approved layer inputs and exact
source descriptors; a missing source/notice/recipe fails rather than substituting
another version. The other-images/whole-package gates remain explicit.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tarfile

import image_inventory
import native_inventory


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def extend(root, inputs, layers, sources, image):
    mapping = json.loads((root / "observability/licenses/source-map.json").read_text())
    components = {row["id"]: row for row in mapping["components"]}
    assets = mapping["assets"]
    proofs, row_components = {}, {}

    def add(filename, raw, category):
        key = "asset-" + sha(raw)
        path = sources / filename
        if path.exists() and path.read_bytes() != raw:
            raise ValueError("retained_source_asset_conflict")
        if not path.exists():
            path.write_bytes(raw)
        value = {"filename": filename, "sha256": sha(raw), "category": category}
        if key in assets and assets[key] != value:
            # Identical bytes can legitimately be retained under one original
            # filename; reuse that reviewed content rather than duplicate paths.
            if assets[key]["category"] != category:
                key += "-" + category
            else:
                return key
        assets[key] = value
        return key

    def source_component(name, version):
        key = "debian-" + name + "-" + sha(version.encode())[:12]
        if key in components:
            return key
        filename = name + "_" + version.split(":")[-1] + ".dsc"
        path = sources / filename
        descriptor = path.read_bytes()
        text = descriptor.decode()
        if not re.search(r"^Source: " + re.escape(name) + r"$", text, re.M) or \
                not re.search(r"^Version: " + re.escape(version) + r"$", text, re.M):
            raise ValueError("exact_debian_source_identity_mismatch")
        matches = re.search(r"^Checksums-Sha256:\n((?: [^\n]+\n)+)", text, re.M)
        if not matches:
            raise ValueError("source_hashes_missing")
        archive_ids = []
        for line in matches.group(1).splitlines():
            expected, size, archive = line.split()
            raw = (sources / archive).read_bytes()
            if sha(raw) != expected or len(raw) != int(size):
                raise ValueError("source_archive_hash_mismatch")
            archive_ids.append(add(archive, raw, "sources"))
        recipe = add(filename, descriptor, "recipes")
        components[key] = {
            "id": key, "version": version,
            "license": "File-specific terms in complete Debian copyright notices and retained source archives.",
            "source_assets": archive_ids, "notice_assets": [], "recipe_assets": [recipe],
            "mapping_basis": "Approved OCI layers, effective dpkg source/package/version and ownership; "
                             "exact source descriptor SHA256 archive set, including Debian patches/build scripts. "
                             "Not a source-build reproduction or validated descriptor-signature claim.",
            "status": "mapped", "native_files": []}
        return key

    def cpython():
        key = "cpython-3.14.11"
        if key in components:
            return key
        recipe = (sources / "python-image-Dockerfile").read_bytes()
        expected = re.search(rb"ENV PYTHON_SHA256 ([a-f0-9]{64})", recipe)[1].decode()
        archive = sources / "Python-3.14.11.tar.xz"
        raw = archive.read_bytes()
        if sha(raw) != expected:
            raise ValueError("cpython_recipe_source_mismatch")
        with tarfile.open(archive) as source:
            notice = source.extractfile("Python-3.14.11/LICENSE").read()
        components[key] = {
            "id": key, "version": "3.14.11",
            "license": "PSF-2.0 and complete embedded/file-specific license terms in LICENSE and full sources.",
            "source_assets": [add(archive.name, raw, "sources")],
            "notice_assets": [
                add("CPython-3.14.11-LICENSE.txt", notice, "notices"),
                add("python-image-LICENSE", (sources / "python-image-LICENSE").read_bytes(), "notices")],
            "recipe_assets": [add("python-image-Dockerfile", recipe, "recipes")],
            "mapping_basis": "Approved image manifest's immutable docker-library source revision and recipe "
                             "PYTHON_SHA256 matched to complete CPython archive; includes standard extension sources.",
            "status": "mapped", "native_files": []}
        return key

    for arch in ("amd64", "arm64"):
        proof, fs, bodies = image_inventory.inspect(root, inputs, layers, image, arch)
        proofs[arch] = proof
        for row in proof["native_files"]:
            if row["source"]:
                key = source_component(row["source"], row["source_version"])
                package = row["package"]
                notice_path = image_inventory.resolve(fs, "usr/share/doc/" + package + "/copyright")
                if notice_path not in bodies:
                    raise ValueError("exact_native_package_notice_missing:" + package)
                notice = add("debian-" + package + "-" + sha(bodies[notice_path])[:12] + "-copyright.txt",
                             bodies[notice_path], "notices")
                if notice not in components[key]["notice_assets"]:
                    components[key]["notice_assets"].append(notice)
            elif image == "python" and row["resolved"].startswith("usr/local/"):
                key = cpython()
            else:
                raise ValueError("unmapped_upstream_native:" + row["path"])
            row_components[arch, row["path"]] = key
        blob = (json.dumps(proof, sort_keys=True, indent=2) + "\n").encode()
        add(image + "-" + arch + "-native-source-map.json", blob, "maps")
    if image == "python":
        wheels = native_inventory.inventory(root, inputs)
        # All image-native rows above are source mapped, including transitive
        # libc/libstdc++/libgcc/zlib and Python extension dependencies.
        mapping["external_libraries"] = []
        for arch in ("amd64", "arm64"):
            proof = proofs[arch]
            for soname in wheels["targets"][arch]["external_needed"]:
                rows = [r for r in proof["native_files"]
                        if r["path"].rsplit("/", 1)[-1] == soname]
                if not rows or len({r["sha256"] for r in rows}) != 1:
                    raise ValueError("external_library_missing_or_ambiguous")
                row = rows[0]
                mapping["external_libraries"].append({
                    "architecture": arch, "soname": soname, "status": "mapped",
                    "component_id": row_components[arch, row["path"]],
                    "runtime_image_sha256": proof["manifest_sha256"],
                    "native_sha256": row["sha256"], "runtime_path": row["path"]})
    mapping["components"] = [components[key] for key in sorted(components)]
    return mapping


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "inputs", "layers", "sources"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--image", choices=("python", "postgres"), required=True)
    args = parser.parse_args()
    value = extend(args.root, args.inputs, args.layers, args.sources, args.image)
    (args.root / "observability/licenses/source-map.json").write_text(
        json.dumps(value, sort_keys=True, indent=2) + "\n")
