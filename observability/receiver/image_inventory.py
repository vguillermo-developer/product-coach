#!/usr/bin/env python3
"""Offline approved-image layer/native/source metadata, without Docker or exec.

The caller supplies separately acquired OCI layers named by full SHA256. No
network or filesystem extraction. Overlay whiteouts, merged-usr symlinks and
hardlinks are resolved before package ownership is assigned. This is static
filesystem evidence, not effective network isolation or loaded-process evidence.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import tarfile


IMAGES = {
    "python": ("python:3.14.11-slim-bookworm", "library-python"),
    "postgres": ("postgres:18.7-bookworm", "library-postgres"),
    "grafana": ("grafana/grafana:13.4.0", "grafana-grafana"),
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_name(name):
    name = name.removeprefix("./").rstrip("/")
    if not name or name == ".":
        return ""
    if name.startswith("/") or ".." in PurePosixPath(name).parts:
        raise ValueError("unsafe_image_member")
    return name


def resolve(fs, name):
    path = name.lstrip("/")
    for _ in range(32):
        pieces = path.split("/")
        changed = False
        for i in range(len(pieces)):
            prefix = "/".join(pieces[:i + 1])
            value = fs.get(prefix, {})
            if value.get("kind") == "symlink":
                link = value["link"]
                target = link.lstrip("/") if link.startswith("/") else posixpath.join(posixpath.dirname(prefix), link)
                path = posixpath.normpath(posixpath.join(target, *pieces[i + 1:]))
                if path == ".." or path.startswith("../"):
                    raise ValueError("escaping_image_link")
                changed = True
                break
        if not changed:
            while fs.get(path, {}).get("kind") == "hardlink":
                path = safe_name(fs[path]["link"])
                if path in pieces:
                    raise ValueError("image_link_cycle")
                pieces.append(path)
            return path
    raise ValueError("image_link_cycle")


def overlay(manifest, layers):
    fs, bodies = {}, {}
    for index, row in enumerate(manifest["layers"]):
        sha = row["digest"].removeprefix("sha256:")
        if not re.fullmatch("[a-f0-9]{64}", sha):
            raise ValueError("unsupported_image_digest")
        path = layers / (sha + ".tar.gz")
        if path.is_symlink():
            raise ValueError("image_layer_symlink")
        raw = path.read_bytes()
        if digest(raw) != sha or len(raw) != row["size"]:
            raise ValueError("approved_image_layer_mismatch")
        with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
            members = [(safe_name(m.name), m) for m in archive.getmembers()]
            # Whiteouts operate on lower layers, before additions in this layer.
            for name, member in members:
                basename, parent = posixpath.basename(name), posixpath.dirname(name)
                if basename.startswith(".wh."):
                    prefix = (parent + "/" if parent else "") if basename == ".wh..wh..opq" else \
                        posixpath.join(parent, basename[4:])
                    for old in list(fs):
                        if not prefix or old == prefix or old.startswith(prefix.rstrip("/") + "/"):
                            fs.pop(old)
                            bodies.pop(old, None)
            for name, member in members:
                if not name or posixpath.basename(name).startswith(".wh."):
                    continue
                entry = {"kind": "file" if member.isfile() else (
                    "symlink" if member.issym() else ("hardlink" if member.islnk() else "directory")),
                    "link": member.linkname, "layer_sha256": sha, "layer_index": index}
                bodies.pop(name, None)
                if member.isfile():
                    handle = archive.extractfile(member)
                    prefix = handle.read(4)
                    native = prefix == b"\x7fELF"
                    entry["elf"] = native
                    selected = name in ("var/lib/dpkg/status", "lib/apk/db/installed") or \
                        name.startswith("var/lib/dpkg/info/") and name.endswith(".list") or \
                        name.startswith(("usr/share/doc/", "usr/share/licenses/")) and \
                        name.rsplit("/", 1)[-1].lower().startswith(("copyright", "license", "copying", "notice"))
                    if native:
                        hasher, count = hashlib.sha256(prefix), len(prefix)
                        for chunk in iter(lambda: handle.read(1048576), b""):
                            hasher.update(chunk)
                            count += len(chunk)
                        entry.update(sha256=hasher.hexdigest(), bytes=count)
                    elif selected:
                        body = prefix + handle.read()
                        entry.update(sha256=digest(body), bytes=len(body))
                        bodies[name] = body
                fs[name] = entry
    return fs, bodies


def debian_packages(fs, bodies):
    packages, owners = {}, {}
    for paragraph in bodies.get("var/lib/dpkg/status", b"").decode().split("\n\n"):
        fields = {line.split(": ", 1)[0]: line.split(": ", 1)[1] for line in paragraph.splitlines()
                  if ": " in line and not line.startswith(" ")}
        if fields.get("Status") == "install ok installed":
            packages[fields["Package"]] = fields
    for name, raw in bodies.items():
        if name.startswith("var/lib/dpkg/info/") and name.endswith(".list"):
            package = name.rsplit("/", 1)[1][:-5].split(":")[0]
            for path in raw.decode().splitlines():
                owners[resolve(fs, path)] = package
    return packages, owners


def alpine_packages(fs, bodies):
    packages, owners = {}, {}
    for paragraph in bodies.get("lib/apk/db/installed", b"").decode().split("\n\n"):
        fields, paths, folder = {}, [], ""
        for line in paragraph.splitlines():
            if len(line) < 2 or line[1] != ":":
                continue
            key, value = line[0], line[2:]
            if key == "F":
                folder = value
            elif key == "R":
                paths.append(posixpath.join(folder, value))
            elif key not in ("M", "a", "Z"):
                fields[key] = value
        if "P" not in fields:
            continue
        name = fields["P"]
        packages[name] = {
            "Package": name, "Version": fields["V"], "Architecture": fields.get("A"),
            "Source": fields.get("o", name), "License": fields.get("L"),
            "Source-Commit": fields.get("c"), "Status": "install ok installed"}
        for path in paths:
            owners[resolve(fs, path)] = name
    return packages, owners


def inspect(root, inputs, layers, image, architecture):
    name, prefix = IMAGES[image]
    pins = json.loads((root / "observability/receiver/pins.json").read_text())
    raw = (inputs / (prefix + "-" + architecture + "_sha256.json")).read_bytes()
    expected = pins["images"][name][architecture]
    if digest(raw) != expected:
        raise ValueError("approved_image_manifest_mismatch")
    manifest = json.loads(raw)
    fs, bodies = overlay(manifest, layers)
    packages, owners = debian_packages(fs, bodies)
    if not packages and "lib/apk/db/installed" in bodies:
        packages, owners = alpine_packages(fs, bodies)
    native = []
    for name, value in fs.items():
        resolved = resolve(fs, name)
        actual = fs.get(resolved, {})
        if not actual.get("elf"):
            continue
        package = owners.get(resolved)
        info = packages.get(package, {})
        source = info.get("Source", package)
        source_name, source_version = None, None
        if source:
            match = re.fullmatch(r"([^ ]+)(?: \(([^)]+)\))?", source)
            if not match:
                raise ValueError("invalid_dpkg_source")
            source_name, source_version = match[1], match[2] or info.get("Version")
        native.append({"path": name, "resolved": resolved, "sha256": actual["sha256"],
                       "bytes": actual["bytes"], "layer_sha256": actual["layer_sha256"],
                       "package": package, "package_version": info.get("Version"),
                       "source": source_name, "source_version": source_version})
    result = {"schema": "pc_image_native_inventory.v1", "image": image, "architecture": architecture,
              "manifest_sha256": expected, "layers": manifest["layers"], "packages": packages,
              "native_files": native,
              "notice_files": {name: value["sha256"] for name, value in fs.items()
                               if value.get("sha256") and name.startswith(("usr/share/doc/", "usr/share/licenses/"))},
              "limits": ["Static approved filesystem metadata, not loaded-process or network-isolation proof.",
                         "Unowned/upstream-built libraries require explicit source rows.",
                         "Derived-image package deltas/removals must be applied explicitly; this is the pinned base."]}
    return result, fs, bodies


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "inputs", "layers"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--image", choices=IMAGES, required=True)
    parser.add_argument("--architecture", choices=("amd64", "arm64"), required=True)
    args = parser.parse_args()
    result, _, _ = inspect(args.root, args.inputs, args.layers, args.image, args.architecture)
    print(json.dumps(result, sort_keys=True, indent=2))
