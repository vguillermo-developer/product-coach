#!/usr/bin/env python3
"""Verify/stage an explicit source companion, never a runtime installation.

Inputs are separately acquired immutable sources/notices/recipes. The reviewed
map is the only copy allowlist. No discovery, downloads, Docker, home settings,
artifact replacement or inference from a release string. Drafts are labelled
incomplete; only a fully mapped two-target inventory can pass the source gate.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

from native_inventory import inventory

REQUIRED_CHECKS = frozenset({
    "image-source-closure-both-targets", "independent-service-corresponding-source",
    "lgpl3-incorporated-gpl3-text", "source-companion-integration", "dynamic-replacement-checks",
})


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,127}", value):
        raise ValueError("invalid_source_identifier")
    return value


def checked_asset(inputs, asset):
    if set(asset) != {"filename", "sha256", "category"} or asset["category"] not in (
            "sources", "notices", "recipes", "maps"):
        raise ValueError("invalid_source_asset")
    filename = asset["filename"]
    if not isinstance(filename, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+~-]{0,199}", filename):
        raise ValueError("invalid_source_asset")
    if not re.fullmatch("[a-f0-9]{64}", asset["sha256"]):
        raise ValueError("invalid_source_hash")
    path = inputs / filename
    if any(p.is_symlink() for p in (path, *path.parents)) or not path.is_file():
        raise ValueError("source_asset_missing_or_symlink")
    raw = path.read_bytes()
    if sha(raw) != asset["sha256"]:
        raise ValueError("source_asset_hash_mismatch")
    return asset["category"] + "/" + filename, raw


def verify(root, wheels, inputs):
    map_path = root / "observability/licenses/source-map.json"
    raw_map = map_path.read_bytes()
    mapping = json.loads(raw_map)
    if set(mapping) != {"schema", "assets", "components", "external_libraries", "other_required_rows"} or \
            mapping["schema"] != "pc_observability_sources.v1":
        raise ValueError("invalid_source_map")
    actual = inventory(root, wheels)
    selected, assets = {}, mapping["assets"]
    for key, asset in assets.items():
        identifier(key)
        destination, raw = checked_asset(inputs, asset)
        if destination in selected:
            raise ValueError("duplicate_source_destination")
        selected[destination] = raw
    accounted, pending = {}, []
    for component in mapping["components"]:
        required = {"id", "version", "license", "source_assets", "notice_assets", "recipe_assets",
                    "mapping_basis", "status", "native_files"}
        if not isinstance(component, dict) or set(component) != required:
            raise ValueError("invalid_component_map")
        key = identifier(component["id"])
        if component["status"] not in ("mapped", "pending"):
            raise ValueError("invalid_component_status")
        if component["status"] == "pending":
            pending.append(key)
        for field in ("version", "license", "mapping_basis"):
            if not isinstance(component[field], str) or not component[field]:
                raise ValueError("missing_source_identity")
        for field, category in (("source_assets", "sources"), ("notice_assets", "notices"),
                                ("recipe_assets", "recipes")):
            values = component[field]
            if not isinstance(values, list) or not values:
                pending.append(key + ":" + field)
                continue
            for asset_id in values:
                if asset_id not in assets or assets[asset_id]["category"] != category:
                    raise ValueError("invalid_component_asset")
        for row in component["native_files"]:
            if set(row) != {"architecture", "wheel", "member", "sha256"} or row["architecture"] not in actual["targets"]:
                raise ValueError("invalid_native_mapping")
            identity = (row["architecture"], row["wheel"], row["member"])
            if identity in accounted:
                raise ValueError("duplicate_native_mapping")
            accounted[identity] = (key, row["sha256"])
    for arch, target in actual["targets"].items():
        for row in target["native_files"]:
            identity = arch, row["wheel"], row["member"]
            if identity not in accounted:
                pending.append("unmapped:" + ":".join(identity))
            elif accounted[identity][1] != row["sha256"]:
                raise ValueError("native_source_mapping_hash_mismatch")
        for name in target["external_needed"]:
            rows = [row for row in mapping["external_libraries"]
                    if row["architecture"] == arch and row["soname"] == name]
            if len(rows) != 1 or rows[0].get("status") != "mapped":
                pending.append("external:" + arch + ":" + name)
            elif not rows[0].get("component_id") or not rows[0].get("runtime_image_sha256") or \
                    not rows[0].get("native_sha256"):
                raise ValueError("incomplete_external_source_identity")
            elif rows[0]["component_id"] not in {c["id"] for c in mapping["components"]}:
                raise ValueError("missing_external_component")
    present = {(arch, row["wheel"], row["member"])
               for arch, target in actual["targets"].items() for row in target["native_files"]}
    if set(accounted) - present:
        raise ValueError("source_map_lists_nonexistent_native_file")
    rows = mapping["other_required_rows"]
    if not isinstance(rows, list) or len(rows) != len(REQUIRED_CHECKS) or \
            {row.get("id") for row in rows} != REQUIRED_CHECKS:
        raise ValueError("required_source_checks_missing_or_unknown")
    for row in rows:
        if set(row) != {"id", "status", "evidence"} or row["status"] != "verified":
            pending.append("required:" + row.get("id", "unknown"))
        elif row["evidence"] not in assets or assets[row["evidence"]]["category"] != "maps":
            raise ValueError("missing_required_evidence")
    selected["source-map.json"] = raw_map
    selected["native-inventory.json"] = (json.dumps(actual, sort_keys=True, indent=2) + "\n").encode()
    # These are reviewed source-package instructions, not local operating files.
    for name in ("README.md", "REPLACEMENT.md"):
        path = root / "observability/licenses" / name
        if not path.is_file() or path.is_symlink():
            raise ValueError("source_package_instructions_missing")
        selected[name] = path.read_bytes()
    report = {"schema": "pc_source_companion_check.v1",
              "status": "incomplete" if pending else "complete_source_map_not_legal_verdict",
              "pending": sorted(set(pending)), "source_map_sha256": sha(raw_map),
              "files": {name: sha(raw) for name, raw in sorted(selected.items())},
              "limits": ["No signed provenance, clean security scan or byte-reproducible build claim.",
                         "No runtime install, replacement artifact or whole-S2 approval."]}
    return report, selected


def stage(report, selected, target, *, draft=False):
    if report["pending"] and not draft:
        raise ValueError("native_source_gate_incomplete")
    if target.exists() or target.is_symlink() or any(p.is_symlink() for p in target.parents):
        raise ValueError("source_target_must_be_new_non_symlink")
    target.mkdir(parents=True)
    for relative, raw in selected.items():
        path = target / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    (target / "SOURCE-CHECK.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    if report["pending"]:
        (target / "INCOMPLETE-NOT-FOR-DISTRIBUTION").write_text(
            "Draft source companion only. Complete both-target gate is pending; do not distribute runtime.\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("root", "wheels", "inputs"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--target", type=Path)
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    report, selected = verify(args.root, args.wheels, args.inputs)
    if args.target is not None:
        stage(report, selected, args.target, draft=args.draft)
    print(json.dumps(report, sort_keys=True, indent=2))
    raise SystemExit(1 if report["pending"] else 0)
