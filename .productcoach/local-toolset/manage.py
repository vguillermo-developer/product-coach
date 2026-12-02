#!/usr/bin/env python3
"""Private project-local frozen runtime management; Python standard library only."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import uuid
from contextlib import contextmanager

sys.dont_write_bytecode = True
HOME = ".productcoach/local-toolset"
MAX_BYTES = 2_000_000
MAX_ENTRIES = 1000
MAPS = {f"adapters/{h}/models.yaml" for h in ("codex", "copilot", "opencode")}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def relative(value):
    require(isinstance(value, str) and value and "\\" not in value, "unsafe relative path")
    p = PurePosixPath(value)
    require(not p.is_absolute() and all(x not in ("", ".", "..") for x in value.split("/")),
            f"unsafe relative path: {value}")
    return value


def safe(path):
    """Reject symlinks in every existing component, without resolving them."""
    path = Path(os.path.abspath(path))
    for part in [*reversed(path.parents), path]:
        try:
            mode = part.lstat().st_mode
        except FileNotFoundError:
            continue
        require(not stat.S_ISLNK(mode), f"symlink forbidden: {part.name}")
    return path


def inside(root, rel):
    return safe(root / relative(rel))


def read(path):
    path = safe(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_size <= MAX_BYTES,
                f"not bounded regular file: {path.name}")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            data = stream.read(MAX_BYTES + 1)
        require(len(data) <= MAX_BYTES, "file too large")
        data.decode("utf-8")
        return data
    finally:
        os.close(fd)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(data):
    return (json.dumps(data, sort_keys=True, indent=2) + "\n").encode()


def load(path):
    return json.loads(read(path))


def write_new(path, data):
    path = safe(path)
    safe(path.parent).mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def inventory():
    lines = read(Path(__file__).parent / "inventory.txt").decode().splitlines()
    paths = [relative(x) for x in lines if x and not x.startswith("#")]
    require(len(paths) == len(set(paths)) and len(paths) < MAX_ENTRIES, "invalid inventory")
    return sorted(paths)


def entries(root):
    return [{"path": p, "sha256": digest(data), "size": len(data)}
            for p in inventory() for data in [read(inside(root, p))]]


def content_id(resources):
    return digest(encoded(resources))


def tree_files(root):
    """Inspect all release entries, but never descend into symlinks."""
    found, todo, count = set(), [safe(root)], 0
    while todo:
        directory = todo.pop()
        for path in directory.iterdir():
            count += 1
            require(count <= MAX_ENTRIES, "release entry limit exceeded")
            mode = path.lstat().st_mode
            require(not stat.S_ISLNK(mode), f"symlink forbidden: {path.name}")
            rel = path.relative_to(root).as_posix()
            found.add(rel)
            if stat.S_ISDIR(mode):
                todo.append(path)
            else:
                require(stat.S_ISREG(mode), f"non-regular runtime entry: {rel}")
    return found


def verify_release(root, cid, manifest_hash):
    require(isinstance(manifest_hash, str) and re.fullmatch(r"[a-f0-9]{64}", manifest_hash),
            "invalid manifest hash")
    raw = read(root / "MANIFEST.json")
    require(digest(raw) == manifest_hash, "manifest hash mismatch")
    manifest = json.loads(raw)
    require(isinstance(manifest, dict) and manifest.get("schema") == "local_toolset_manifest.v1",
            "invalid manifest schema")
    resources = manifest["resources"]
    # Existing snapshots own their inventory. The mutable installer inventory
    # controls only new builds, never the validity of an older pinned snapshot.
    require(isinstance(resources, list) and 0 < len(resources) < MAX_ENTRIES,
            "invalid manifest resource count")
    paths = []
    for item in resources:
        require(isinstance(item, dict) and set(item) == {"path", "sha256", "size"},
                "invalid manifest resource record")
        path = relative(item["path"])
        require(len(path) <= 512 and len(path.split("/")) <= 32,
                "manifest resource path exceeds bounds")
        require(path != "MANIFEST.json" and not path.startswith("MANIFEST.json/"),
                "reserved manifest resource path")
        require(type(item["size"]) is int and 0 <= item["size"] <= MAX_BYTES,
                "invalid manifest resource size")
        require(isinstance(item["sha256"], str) and re.fullmatch(r"[a-f0-9]{64}", item["sha256"]),
                "invalid manifest resource hash")
        paths.append(path)
    require(paths == sorted(set(paths)), "manifest resource paths must be unique and sorted")
    path_set = set(paths)
    require(not any(str(parent) in path_set for path in paths
                    for parent in PurePosixPath(path).parents if str(parent) != "."),
            "manifest file/directory path conflict")
    require(isinstance(cid, str) and re.fullmatch(r"[a-f0-9]{64}", cid), "bad content id")
    require(manifest["content_id"] == cid == content_id(resources), "content id mismatch")
    expected = {"MANIFEST.json"}
    for item in resources:
        p = PurePosixPath(relative(item["path"]))
        expected.add(str(p))
        expected.update(str(x) for x in p.parents if str(x) != ".")
        data = read(inside(root, str(p)))
        require(len(data) == item["size"] and digest(data) == item["sha256"],
                f"runtime changed: {p}")
    require(tree_files(root) == expected, "extra or missing runtime resources")
    return manifest


def reference(cid, manifest_hash):
    root = f"{HOME}/snapshots/{cid}"
    return {"schema": "local_toolset_ref.v1", "content_id": cid, "root": root,
            "manifest": f"{root}/MANIFEST.json", "manifest_sha256": manifest_hash}


def verify_ref(project, ref):
    cid = ref["content_id"]
    require(isinstance(cid, str) and re.fullmatch(r"[a-f0-9]{64}", cid), "bad content id")
    require(ref == reference(cid, ref["manifest_sha256"]), "invalid release reference")
    root = inside(project, ref["root"])
    verify_release(root, cid, ref["manifest_sha256"])
    return root


def work_id(value):
    require(bool(re.fullmatch(r"PRD-[A-Za-z0-9][A-Za-z0-9._-]{0,180}", value)),
            "work id must be a bounded PRD id")
    return value


def select(project, work=None):
    filename = f"pins/{work_id(work)}.json" if work else "ACTIVE.json"
    record = load(inside(project, f"{HOME}/{filename}"))
    if work:
        require(record["work_id"] == work, "pin work id mismatch")
        record = record["release"]
    root = verify_ref(project, record)
    return record, root


@contextmanager
def locked(project):
    base = inside(project, HOME)
    base.mkdir(parents=True, exist_ok=True)
    path = base / ".operation-lock"
    write_new(path, b"local-toolset operation\n")
    try:
        yield base
    finally:
        path.unlink()


def provenance(source):
    def git(*args):
        proc = subprocess.run(["git", "-C", str(source), *args], capture_output=True, check=True)
        return proc.stdout.decode().strip()
    head = git("rev-parse", "HEAD")
    # Per-file status avoids collecting unrelated paths, config, or secrets.
    statuses = {p: git("status", "--porcelain=v1", "--untracked-files=all", "--", p)
                for p in inventory()}
    dirty = [p for p, status in statuses.items() if status]
    return {"head": head, "audited_paths_with_changes": dirty,
            "path_status": {p: ("modified_or_untracked" if statuses[p] else "clean")
                            for p in inventory()},
            "source_location": "explicit-source-tree",
            "note": "Git cleanliness is provenance, not acceptance/QA evidence."}


def closed_prd(project, value):
    path = Path(value)
    if path.is_absolute():
        value = path.relative_to(project).as_posix()
    path = inside(project, value)
    require(path.name.startswith("PRD-") and path.suffix == ".md", "expected in-project PRD Markdown")
    text = read(path).decode()
    # Only one authoritative Metadata section and one state field; no DONE prose matching.
    sections = re.findall(r"^## Metadata\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    require(len(sections) == 1, "expected one authoritative Metadata section")
    states = re.findall(r"^- state:\s*`?([A-Z][A-Z ]*?)`?(?:\s+\(.*\))?\s*$",
                        sections[0], re.M)
    require(states == ["DONE"], "authoritative Metadata state must be DONE")
    return {"path": path.relative_to(project).as_posix(), "sha256": digest(read(path)),
            "recorded_state": "DONE", "acceptance_gates_proven_by_helper": False}


def install(project, source, *, refresh=False, closed=None, reviewed=False, initial_maps=False):
    project, source = safe(project), safe(source)
    require(project.is_dir() and source.is_dir(), "project/source must be directories")
    with locked(project) as base:
        active = base / "ACTIVE.json"
        if refresh:
            select(project)  # No replacement of an invalid/unknown pointer.
            closure = closed_prd(project, closed or "")
            require(reviewed, "refresh requires --reviewed-sources acceptance attestation")
            require(not initial_maps, "initial map exception is bootstrap-only")
        else:
            require(not active.exists() and not active.is_symlink(), "active install exists; use check")
            closure = None
        prov = dict(provenance(source))
        dirty = set(prov["audited_paths_with_changes"])
        require(not dirty or (not refresh and initial_maps and dirty <= MAPS),
                "audited runtime WIP: defer refresh or supply a reviewed clean --source tree")
        prov["initial_model_maps"] = (
            "S1-reviewed uncommitted source maps; stakeholder-authorized bootstrap exception; "
            "not accepted final native adapters or a product release"
            if initial_maps else "no initial WIP exception")
        resources = entries(source)
        cid = content_id(resources)
        manifest = {"schema": "local_toolset_manifest.v1", "content_id": cid,
                    "resources": resources, "provenance": prov, "closed_prd": closure,
                    "scope": "repository-local-operational-snapshot-not-official-product-release",
                    "promotion": "accepted-source-attestation" if refresh else "current-runtime-bootstrap"}
        # Unique owned stage; leave failed stages for inspection, never broad-delete.
        stage = base / "staging" / uuid.uuid4().hex
        safe(stage).mkdir(parents=True, exist_ok=False)
        for item in resources:
            data = read(inside(source, item["path"]))
            require(digest(data) == item["sha256"], "source changed during preparation")
            write_new(inside(stage, item["path"]), data)
        raw = encoded(manifest)
        write_new(stage / "MANIFEST.json", raw)
        mh = digest(raw)
        verify_release(stage, cid, mh)
        # Recheck selected source and provenance before publication.
        require(entries(source) == resources and provenance(source) == {
            k: v for k, v in prov.items() if k != "initial_model_maps"},
            "source/provenance changed during preparation")
        release = inside(project, f"{HOME}/snapshots/{cid}")
        release.parent.mkdir(parents=True, exist_ok=True)
        if release.exists():
            # Same bytes reuse the existing immutable manifest/provenance.
            old_raw = read(release / "MANIFEST.json")
            mh = digest(old_raw)
            verify_release(release, cid, mh)
        else:
            os.rename(stage, release)
        ref = reference(cid, mh)
        verify_ref(project, ref)
        temporary = base / f".ACTIVE-{uuid.uuid4().hex}.json"
        write_new(temporary, encoded(ref))
        safe(active)
        os.replace(temporary, active)
        return ref, release


def pin(project, work):
    work_id(work)
    with locked(project) as base:
        path = inside(base, f"pins/{work}.json")
        if path.exists():
            return select(project, work)
        ref, root = select(project)
        temporary = base / f".pin-{uuid.uuid4().hex}.json"
        write_new(temporary, encoded({"work_id": work, "release": ref}))
        path.parent.mkdir(parents=True, exist_ok=True)
        safe(path)
        require(not path.exists(), "pin already exists")
        os.rename(temporary, path)
        return ref, root


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("bootstrap", "refresh", "pin", "check"))
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--source", type=Path, help="explicit reviewed source tree; default project")
    parser.add_argument("--work-id")
    parser.add_argument("--closed-prd")
    parser.add_argument("--reviewed-sources", action="store_true")
    parser.add_argument("--initial-s1-maps", action="store_true")
    args = parser.parse_args()
    try:
        project = safe(args.project)
        local_project = safe(Path(__file__).parent.parent.parent)
        require(project == local_project, "this local CLI may target only its own repository")
        if args.source:
            require(safe(args.source).is_relative_to(project),
                    "explicit source must remain inside this repository")
        if args.command in ("bootstrap", "refresh"):
            ref, root = install(project, args.source or project, refresh=args.command == "refresh",
                                closed=args.closed_prd, reviewed=args.reviewed_sources,
                                initial_maps=args.initial_s1_maps)
        elif args.command == "pin":
            require(args.work_id is not None, "pin requires --work-id")
            ref, root = pin(project, args.work_id)
        else:
            ref, root = select(project, args.work_id)
        print(json.dumps({"valid": True, "content_id": ref["content_id"], "root": str(root),
                          "skill": str(root / "SKILL.md")}, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(f"local-toolset: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
