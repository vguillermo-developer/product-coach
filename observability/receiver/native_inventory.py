#!/usr/bin/env python3
"""Offline inventory of the approved receiver wheels; never executes native code.

This is build-time metadata inspection, not runtime ELF loading, a security scan
or a source-build reproducibility proof. All ELF members are enumerated, including
extension modules omitted from upstream partial auditwheel SBOMs. A dependency
outside the wheel is labelled external, never silently counted as resolved.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import struct
import zipfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def elf_metadata(raw):
    if len(raw) < 64 or raw[:6] != b"\x7fELF\x02\x01":
        raise ValueError("unsupported_elf_profile")
    header = struct.unpack_from("<16sHHIQQQIHHHHHH", raw)
    if header[2] not in (62, 183) or header[11] != 64 or not 1 <= header[12] <= 4096:
        raise ValueError("unsupported_elf_profile")
    if header[6] + header[11] * header[12] > len(raw):
        raise ValueError("truncated_elf")
    sections = [struct.unpack_from("<IIQQQQIIQQ", raw, header[6] + i * 64)
                for i in range(header[12])]
    needed, soname, rpath = [], None, []
    for section in sections:
        if section[1] != 6:  # SHT_DYNAMIC
            continue
        if section[6] >= len(sections) or section[5] % 16:
            raise ValueError("invalid_dynamic_table")
        strings = sections[section[6]]
        if strings[4] + strings[5] > len(raw) or section[4] + section[5] > len(raw):
            raise ValueError("truncated_elf")
        table = raw[strings[4]:strings[4] + strings[5]]
        for tag, value in struct.iter_unpack("<qQ", raw[section[4]:section[4] + section[5]]):
            if tag not in (1, 14, 15, 29):
                continue
            if value >= len(table) or b"\0" not in table[value:]:
                raise ValueError("invalid_dynamic_string")
            text = table[value:].split(b"\0", 1)[0].decode("ascii")
            if tag == 1:
                needed.append(text)
            elif tag == 14:
                soname = text
            else:
                rpath.extend(text.split(":"))
    return {"architecture": {62: "amd64", 183: "arm64"}[header[2]],
            "needed": sorted(needed), "soname": soname, "search_paths": rpath}


def inventory(root, inputs):
    pins = json.loads((root / "observability/receiver/pins.json").read_text())
    targets = {arch: {"wheels": {}, "native_files": [], "external_needed": []}
               for arch in ("amd64", "arm64")}
    for name, expected in sorted(pins["wheels"].items()):
        path = inputs / name
        if path.is_symlink() or sha(path.read_bytes()) != expected:
            raise ValueError("approved_wheel_hash_mismatch")
        architectures = ["arm64"] if "aarch64" in name else (
            ["amd64"] if "x86_64" in name else ["amd64", "arm64"])
        members, sboms = [], []
        with zipfile.ZipFile(path) as archive:
            seen = set()
            for entry in archive.infolist():
                relative = PurePosixPath(entry.filename)
                if relative.is_absolute() or ".." in relative.parts or entry.filename in seen:
                    raise ValueError("invalid_wheel_member")
                seen.add(entry.filename)
                if entry.is_dir():
                    continue
                raw = archive.read(entry)
                if raw[:4] == b"\x7fELF":
                    metadata = elf_metadata(raw)
                    if architectures != [metadata["architecture"]]:
                        raise ValueError("wheel_architecture_mismatch")
                    members.append({"wheel": name, "member": entry.filename,
                                    "sha256": sha(raw), "bytes": len(raw), **metadata})
                if "/sboms/" in entry.filename and entry.filename.endswith(".json"):
                    sboms.append({"member": entry.filename, "sha256": sha(raw),
                                  "document": json.loads(raw)})
        for arch in architectures:
            targets[arch]["wheels"][name] = {"sha256": expected, "sboms": sboms}
            targets[arch]["native_files"].extend(members)
    for arch, target in targets.items():
        by_soname = {}
        for member in target["native_files"]:
            soname = member["soname"] or PurePosixPath(member["member"]).name
            if soname in by_soname:
                raise ValueError("duplicate_native_soname")
            by_soname[soname] = member["member"]
        external = set()
        for member in target["native_files"]:
            member["dependency_edges"] = []
            for name in member["needed"]:
                bundled = by_soname.get(name)
                member["dependency_edges"].append(
                    {"soname": name, "kind": "bundled" if bundled else "external",
                     "member": bundled})
                if not bundled:
                    external.add(name)
        target["external_needed"] = sorted(external)
        target["native_files"].sort(key=lambda value: (value["wheel"], value["member"]))
    return {"schema": "pc_receiver_native_inventory.v1", "targets": targets,
            "limits": ["Static wheel inventory, not runtime load verification or security scan.",
                       "External libraries require the exact runtime image's own source/inventory map.",
                       "No complete source, legal or S2 acceptance is asserted."]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(inventory(args.root, args.inputs), sort_keys=True, indent=2))
