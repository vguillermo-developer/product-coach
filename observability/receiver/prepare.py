#!/usr/bin/env python3
"""Prepare ONLY declared build inputs in a new explicit package directory.

No whole-project Docker context, native setup, installation, network or host
settings. Downloaded inputs and resulting sources/evidence remain caller-owned.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import zipfile


def prepare(root, inputs, target):
    root, inputs, target = root.resolve(), inputs.resolve(), target.absolute()
    if target.exists() or target.is_symlink() or target == root or root in target.parents and \
            not target.is_relative_to(root / ".productcoach/tmp"):
        raise ValueError("package_target_must_be_new_explicit_scratch")
    sys.path.insert(0, str(root / "tools"))
    import adapter_build
    expected = adapter_build.render_build(root, "opencode")
    lock = json.loads((root / "observability/dependencies.lock.json").read_text())
    target.mkdir(parents=True)
    receipts = {}

    def put(rel, raw):
        destination = target / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        receipts[rel] = hashlib.sha256(raw).hexdigest()

    for rel, expected_hash in lock["artifacts"].items():
        path = inputs / rel
        raw = path.read_bytes()
        if path.is_symlink() or hashlib.sha256(raw).hexdigest() != expected_hash:
            raise ValueError("package_input_hash_mismatch")
        if rel.endswith(".whl"):
            put("receiver/wheels/" + rel, raw)
        elif rel.endswith(".apk"):
            arch = rel.split("-", 1)[0]
            put("grafana/apk/" + arch + "/" + rel[len(arch) + 1:], raw)
        elif rel.endswith(".zip"):
            arch = rel.removesuffix(".zip").rsplit("-", 1)[1]
            with zipfile.ZipFile(path) as archive:
                for name in archive.namelist():
                    if name.endswith("/"):
                        continue
                    parts = Path(name).parts
                    if not parts or parts[0] != "grafana-postgresql-datasource" or \
                            ".." in parts or Path(name).is_absolute():
                        raise ValueError("plugin_path_mismatch")
                    put("grafana/plugin/" + arch + "/" + "/".join(parts[1:]), archive.read(name))
                    mode = archive.getinfo(name).external_attr >> 16
                    if mode & 0o111:
                        (target / ("grafana/plugin/" + arch + "/" + "/".join(parts[1:]))).chmod(0o755)
    for rel, raw in expected.items():
        prefix = "dist/opencode/skills/product-coach/"
        if rel.startswith(prefix):
            put("receiver/productcoach/" + rel[len(prefix):], raw)
    for name in ("app.py", "store.py", "otlp.py", "gunicorn.conf.py", "migrate.py"):
        put("receiver/receiver/" + name, (root / "observability/receiver" / name).read_bytes())
    for name in ("Dockerfile", "requirements-amd64.lock", "requirements-arm64.lock"):
        put("receiver/" + name, (root / "observability/receiver" / name).read_bytes())
    put("grafana/Dockerfile", (root / "observability/grafana/Dockerfile").read_bytes())
    put("package-input-manifest.json", (json.dumps(receipts, sort_keys=True, indent=2) + "\n").encode())
    return receipts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "inputs", "target"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps({"files": len(prepare(args.root, args.inputs, args.target))}))
