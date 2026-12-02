#!/usr/bin/env python3
"""Engineering standards: format validation and effective-set resolution.

Implements the mechanically checkable parts of
PRD-product-coach-v4-engineering-standards-01:
- `validate`: the default standard files under `standards/` (the 11 expected
  files, frontmatter keys, rule IDs `STD-<AREA>-NNN` unique and matching the file
  area, levels, rationale and check per rule) and, with `--project`, the project
  standards directory (levels may also be `off`, which requires a rationale);
- `effective`: `standards_effective` = list of `{rule_id, level, source, file}`
  resolved from `.productcoach/config.yaml` (`standards.path`, default
  `docs/engineering/standards/`; `standards.inherit_defaults`, default true):
  a same-name project file replaces the default file, a new file extends the
  set, a project rule with a default rule ID replaces that rule, and
  `level: off` disables a rule (excluded and reported).

Python standard library only.

Usage:
  python3 tools/standards.py validate [--root PATH] [--project PROJECT_ROOT]
  python3 tools/standards.py effective [--root PATH] [--project PROJECT_ROOT]
Both print JSON. Exit code 0 when valid, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yaml_subset import YamlSubsetError, load_frontmatter, loads  # noqa: E402

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
DEFAULTS_DIR = "standards"
DEFAULT_PROJECT_PATH = "docs/engineering/standards/"
CONFIG_REL = ".productcoach/config.yaml"
# File name -> area of the default set (STD-REQ-001).
DEFAULT_FILES = {
    "architecture": "ARC",
    "code-style": "STY",
    "error-handling": "ERR",
    "testing": "TST",
    "security": "SEC",
    "dependencies": "DEP",
    "api-contracts": "API",
    "frontend": "FE",
    "observability": "OBS",
    "documentation": "DOC",
    "version-control": "VCS",
}
REQUIRED_FRONTMATTER = ("id", "title", "version", "applies_to", "stack")
APPLIES_TO = {"A4", "A5", "A7", "A8"}
DEFAULT_LEVELS = ("must", "should")
PROJECT_LEVELS = ("must", "should", "off")
FILE_ID_RE = re.compile(r"^STD-([A-Z]+)$")
RULE_ID_RE = re.compile(r"^STD-[A-Z]+-\d{3}$")
HEADING_RE = re.compile(r"^###\s+(\S+)\s*(.*)$")
FIELD_RE = re.compile(r"^-\s+(level|rule|rationale|check):\s*(.*)$")
SKIPPED_FILES = {"README.md"}


def parse_file(path: Path, display: str, source: str) -> tuple[dict, list[str]]:
    """Parse one standard file; return (parsed, errors). `source` is `default` or `project`."""
    errors: list[str] = []
    text = path.read_text()
    fm = None
    try:
        fm = load_frontmatter(text)
    except YamlSubsetError as exc:
        errors.append(f"{display}: frontmatter does not parse: {exc}")
    fm = fm if isinstance(fm, dict) else {}
    if not fm and not errors:
        errors.append(f"{display}: missing frontmatter")
    for key in REQUIRED_FRONTMATTER:
        if fm and key not in fm:
            errors.append(f"{display}: frontmatter key '{key}' is missing")
    match = FILE_ID_RE.match(str(fm.get("id", "")))
    area = match.group(1) if match else None
    if fm and "id" in fm and not area:
        errors.append(f"{display}: id '{fm.get('id')}' does not match STD-<AREA>")
    if "title" in fm and not str(fm["title"]).strip():
        errors.append(f"{display}: empty title")
    applies = fm.get("applies_to")
    if "applies_to" in fm and (not isinstance(applies, list) or not applies or not set(applies) <= APPLIES_TO):
        errors.append(f"{display}: applies_to must be a non-empty subset of {sorted(APPLIES_TO)}")
    if "stack" in fm and not str(fm["stack"]).strip():
        errors.append(f"{display}: empty stack")

    rules: list[dict] = []
    current: dict | None = None
    field = None
    body = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)
    in_fence = False
    for line in body.splitlines():
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        heading = HEADING_RE.match(line)
        if heading or line.startswith("#"):
            current, field = None, None
            if heading:
                current = {"rule_id": heading.group(1), "title": heading.group(2).strip()}
                rules.append(current)
            continue
        fmatch = FIELD_RE.match(line)
        if current is not None and fmatch:
            field = fmatch.group(1)
            current[field] = fmatch.group(2).strip()
        elif current is not None and field and line.startswith("  ") and line.strip():
            current[field] = f"{current[field]} {line.strip()}".strip()
        elif not line.strip():
            continue
        else:
            field = None

    levels = PROJECT_LEVELS if source == "project" else DEFAULT_LEVELS
    seen: set[str] = set()
    for rule in rules:
        rid = rule["rule_id"]
        where = f"{display}: {rid}"
        if not RULE_ID_RE.match(rid):
            errors.append(f"{where}: rule ID does not match STD-<AREA>-NNN")
        elif area and not rid.startswith(f"STD-{area}-"):
            errors.append(f"{where}: rule ID does not match the file area STD-{area}")
        if rid in seen:
            errors.append(f"{where}: duplicated rule ID")
        seen.add(rid)
        rule["level"] = rule.get("level", "").strip("`").strip()
        if rule["level"] not in levels:
            errors.append(f"{where}: level '{rule['level']}' not in {list(levels)}")
        if not rule.get("rationale"):
            errors.append(f"{where}: missing rationale")
        if rule["level"] != "off":
            for key in ("rule", "check"):
                if not rule.get(key):
                    errors.append(f"{where}: missing {key}")
            if not rule["title"]:
                errors.append(f"{where}: missing title")
    if not rules:
        errors.append(f"{display}: no rules")
    return {"name": path.stem, "file": display, "area": area, "source": source,
            "frontmatter": fm, "rules": rules}, errors


def load_defaults(root: Path) -> tuple[dict[str, dict], list[str]]:
    base = root / DEFAULTS_DIR
    files, errors = {}, []
    for name, area in DEFAULT_FILES.items():
        path = base / f"{name}.md"
        display = f"{DEFAULTS_DIR}/{name}.md"
        if not path.is_file():
            errors.append(f"{display}: default standard file is missing")
            continue
        parsed, errs = parse_file(path, display, "default")
        errors.extend(errs)
        if parsed["area"] and parsed["area"] != area:
            errors.append(f"{display}: id STD-{parsed['area']} != expected STD-{area}")
        files[name] = parsed
    for path in sorted(base.glob("*.md")) if base.is_dir() else []:
        if path.name not in SKIPPED_FILES and path.stem not in DEFAULT_FILES:
            errors.append(f"{DEFAULTS_DIR}/{path.name}: not part of the default set {sorted(DEFAULT_FILES)}")
    errors.extend(_duplicates(files.values(), "default standards"))
    return files, errors


def _duplicates(files, label: str) -> list[str]:
    owners: dict[str, str] = {}
    errors = []
    for parsed in files:
        for rule in parsed["rules"]:
            rid = rule["rule_id"]
            if rid in owners and owners[rid] != parsed["file"]:
                errors.append(f"{parsed['file']}: {rid} already defined in {owners[rid]} ({label})")
            owners.setdefault(rid, parsed["file"])
    return errors


def load_config(project: Path) -> tuple[dict, list[str]]:
    """`standards` settings of the project config with defaults applied."""
    config = {"path": DEFAULT_PROJECT_PATH, "inherit_defaults": True, "config_found": False}
    path = project / CONFIG_REL
    if not path.is_file():
        return config, []
    config["config_found"] = True
    try:
        data = loads(path.read_text()) or {}
    except YamlSubsetError as exc:
        return config, [f"{CONFIG_REL}: does not parse: {exc}"]
    settings = data.get("standards") if isinstance(data, dict) else None
    if settings is None:
        return config, []
    if not isinstance(settings, dict):
        return config, [f"{CONFIG_REL}: 'standards' must be a map"]
    errors = []
    if "path" in settings:
        value = settings["path"]
        rel = PurePosixPath(str(value)) if isinstance(value, str) and value.strip() else None
        if rel is None or rel.is_absolute() or ".." in rel.parts:
            errors.append(f"{CONFIG_REL}: standards.path must be a relative path inside the project, got {value!r}")
        else:
            config["path"] = value
    if "inherit_defaults" in settings:
        if isinstance(settings["inherit_defaults"], bool):
            config["inherit_defaults"] = settings["inherit_defaults"]
        else:
            errors.append(f"{CONFIG_REL}: standards.inherit_defaults must be a boolean")
    return config, errors


def load_project(project: Path, config: dict) -> tuple[dict[str, dict], bool, list[str]]:
    base = project / config["path"]
    rel_base = PurePosixPath(config["path"])
    files, errors = {}, []
    if not base.is_dir():
        return files, False, errors
    for path in sorted(base.glob("*.md")):
        if path.name in SKIPPED_FILES:
            continue
        parsed, errs = parse_file(path, str(rel_base / path.name), "project")
        files[path.stem] = parsed
        errors.extend(errs)
    errors.extend(_duplicates(files.values(), "project standards"))
    return files, True, errors


def validate(root: Path = DEFAULT_ROOT, project: Path | None = None) -> dict:
    defaults, errors = load_defaults(root)
    result = {"defaults": sorted(defaults), "errors": errors}
    if project is not None:
        config, cerrors = load_config(project)
        pfiles, found, perrors = load_project(project, config)
        errors.extend(cerrors + perrors)
        if config["inherit_defaults"]:
            for name, parsed in pfiles.items():
                default = defaults.get(name)
                if default and parsed["area"] and default["area"] and parsed["area"] != default["area"]:
                    errors.append(f"{parsed['file']}: replaces {default['file']} and must keep its id "
                                  f"STD-{default['area']}, got STD-{parsed['area']}")
        result.update(project=str(project), standards_path=config["path"], project_dir_found=found,
                      project_files=sorted(pfiles))
    result["valid"] = not errors
    return result


def effective(root: Path = DEFAULT_ROOT, project: Path | None = None) -> dict:
    """Resolve standards_effective (STD-REQ-003)."""
    config, errors = load_config(project) if project is not None else (
        {"path": DEFAULT_PROJECT_PATH, "inherit_defaults": True, "config_found": False}, [])
    defaults: dict[str, dict] = {}
    if config["inherit_defaults"]:
        defaults, derrors = load_defaults(root)
        errors.extend(derrors)
    pfiles, found, perrors = load_project(project, config) if project is not None else ({}, False, [])
    errors.extend(perrors)

    files: list[dict] = []
    replaced_files = []
    for name, parsed in defaults.items():
        if name in pfiles:
            replacement = pfiles[name]
            if parsed["area"] and replacement["area"] and parsed["area"] != replacement["area"]:
                errors.append(f"{replacement['file']}: replaces {parsed['file']} and must keep its id "
                              f"STD-{parsed['area']}, got STD-{replacement['area']}")
            replaced_files.append({"default": parsed["file"], "project": replacement["file"]})
            files.append(replacement)
        else:
            files.append(parsed)
    files.extend(pfiles[name] for name in sorted(pfiles) if name not in defaults)

    # Ordered map rule_id -> entry; project rules with a known ID replace it in place.
    resolved: dict[str, dict] = {}
    overridden = []
    for parsed in files:
        for rule in parsed["rules"]:
            rid = rule["rule_id"]
            entry = {"rule_id": rid, "level": rule["level"], "source": parsed["source"], "file": parsed["file"],
                     "rationale": rule.get("rationale", "")}
            previous = resolved.get(rid)
            if previous is not None:
                if previous["source"] == "default" and parsed["source"] == "project":
                    overridden.append({"rule_id": rid, "default_file": previous["file"], "project_file": parsed["file"],
                                       "level": rule["level"]})
                else:
                    continue  # duplicates are reported by load_defaults/load_project
            resolved[rid] = entry
    standards_effective = [{k: e[k] for k in ("rule_id", "level", "source", "file")}
                           for e in resolved.values() if e["level"] != "off"]
    disabled = [{"rule_id": e["rule_id"], "source": e["source"], "file": e["file"], "rationale": e["rationale"]}
                for e in resolved.values() if e["level"] == "off"]
    return {
        "project": str(project) if project is not None else None,
        "config_found": config["config_found"],
        "standards_path": config["path"],
        "inherit_defaults": config["inherit_defaults"],
        "project_dir_found": found,
        "standards_effective": standards_effective,
        "none_effective": not standards_effective,
        "disabled": disabled,
        "replaced_files": replaced_files,
        "overridden_rules": overridden,
        "errors": errors,
        "valid": not errors,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "effective"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="Product Coach root (default standards)")
        cmd.add_argument("--project", type=Path, help="target project root containing .productcoach/config.yaml")
    args = parser.parse_args(argv)
    project = args.project.resolve() if args.project else None
    fn = validate if args.command == "validate" else effective
    result = fn(args.root.resolve(), project)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
