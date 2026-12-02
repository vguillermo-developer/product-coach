#!/usr/bin/env python3
"""Project configuration (`.productcoach/config.yaml`, `project_config.v1`) for Project Kick-off (W0).

Implements the mechanically checkable parts of PRD-product-coach-v4-project-kickoff-01:
- `validate`: the configuration exists and follows `core/schemas/project_config.v1.yaml`:
  required `schema`, known keys and value types (unknown keys are errors), agent and
  overlay ids from the roster (`agents/`), known tiers and harnesses, concrete models
  listed by the adapter mapping of their harness (`adapters/<harness>/models.yaml`;
  without a mapping only tiers are valid), and `standards.path` present when set, with
  project standard files valid (`tools/standards.py`). Each error names its key path.
- `effective`: the effective configuration, each value with its source (`project` |
  `default`), shown by Product Coach (A1) in edit mode (KO-004).
- `write-default`: writes exactly the minimal configuration (the `defaults` path,
  KO-003); refuses to replace an existing file unless `--force` (explicit stakeholder
  confirmation, AC-KO-008).
- `set`: edit-mode helper; applies only the given keys (`KEY=VALUE`, `--unset KEY`),
  validates the result, and writes it only when valid; every other value keeps its
  source (AC-KO-003). Comments of the file are not preserved.
- `entry`: entry check of Intake & Discovery (W1) and Definition (W8.1): start only with a
  valid configuration, otherwise route to W0 (`create` when missing, `edit` when invalid).
- `detect`: read-only stack detection for Technology and standards (W0.4): manifests and
  lock files, build files, linter, formatter, and test configuration, CI configuration,
  and the top-level layout; every fact cites its evidence files (KO-005).

Python standard library only.

Usage:
  python3 tools/project_config.py validate [--project ROOT]
  python3 tools/project_config.py effective [--project ROOT]
  python3 tools/project_config.py write-default [--project ROOT] [--force]
  python3 tools/project_config.py set [--project ROOT] [KEY=VALUE ...] [--unset KEY ...]
  python3 tools/project_config.py entry W1|W8 [--project ROOT]
  python3 tools/project_config.py detect [--project ROOT]
Common options: --root PATH (Product Coach skill root), --adapters PATH (default <root>/adapters).
`--project` defaults to the current directory. Output is JSON. Exit code 0 when valid
(or written, or allowed to start), 1 otherwise, 2 on usage errors.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import standards as standards_tool  # noqa: E402
from resolve_models import HARNESSES, TIERS, load_agent_tiers, load_overlay_bases  # noqa: E402
from yaml_subset import YamlSubsetError, loads  # noqa: E402

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_REL = ".productcoach/config.yaml"
SCHEMA_ID = "project_config.v1"
MINIMAL = {"schema": SCHEMA_ID, "models": {"profile": "default"}}
MINIMAL_TEXT = "schema: project_config.v1\nmodels:\n  profile: default\n"
DEFAULT_STANDARDS_PATH = standards_tool.DEFAULT_PROJECT_PATH
TOP_KEYS = ("schema", "standards", "models")
STANDARDS_KEYS = ("path", "inherit_defaults")
MODELS_KEYS = ("profile", "tiers", "agents")
AGENT_KEYS = ("tier", "model")
ENTRY_WORKFLOWS = {"W1": "W1.1", "W8": "W8.1"}


class UsageError(Exception):
    pass


# --- Roster and adapter data ---

class Context:
    """Roster ids, overlays, default tiers, and adapter mappings of the Product Coach root."""

    def __init__(self, root: Path = DEFAULT_ROOT, adapters: Path | None = None,
                 *, agent_tiers: dict | None = None, overlays: dict | None = None) -> None:
        self.root = root
        self.adapters = adapters or root / "adapters"
        self.agent_tiers = load_agent_tiers(root) if agent_tiers is None else dict(agent_tiers)
        self.overlays = load_overlay_bases(root) if overlays is None else dict(overlays)

    def mapping(self, harness: str) -> dict | None:
        """Tier -> model of adapters/<harness>/models.yaml; None when the harness has no mapping."""
        path = self.adapters / harness / "models.yaml"
        if not path.is_file():
            return None
        try:
            data = loads(path.read_text()) or {}
        except YamlSubsetError:
            return {}
        tiers = data.get("tiers") if isinstance(data, dict) else None
        return {k: v for k, v in tiers.items() if isinstance(v, str)} if isinstance(tiers, dict) else {}

    def offered_models(self) -> dict:
        """What W0.3 may offer per harness: tiers always; concrete models only when a mapping exists."""
        offer = {}
        for harness in HARNESSES:
            mapping = self.mapping(harness)
            offer[harness] = {"tiers": sorted(TIERS), "mapping": f"adapters/{harness}/models.yaml",
                              "models": sorted(set(mapping.values())) if mapping is not None else None}
        return offer


# --- Validation (KO-010, AC-KO-005) ---

def _unknown(data: dict, allowed, path: str, errors: list[str]) -> None:
    for key in data:
        if key not in allowed:
            errors.append(f"{path}{key}: unknown key (allowed: {', '.join(allowed)})")


def _check_model(harness, model, path: str, ctx: Context, errors: list[str]) -> None:
    if harness not in HARNESSES:
        errors.append(f"{path}: unknown harness '{harness}' (allowed: {', '.join(HARNESSES)})")
        return
    if not isinstance(model, str) or not model.strip():
        errors.append(f"{path}: model id must be a non-empty string")
        return
    mapping = ctx.mapping(harness)
    if mapping is None:
        errors.append(f"{path}: model '{model}' cannot be checked: harness '{harness}' has no adapter mapping "
                      f"(adapters/{harness}/models.yaml); configure a tier instead")
    elif model not in mapping.values():
        errors.append(f"{path}: model '{model}' is not in the adapter mapping adapters/{harness}/models.yaml "
                      f"(listed: {', '.join(sorted(set(mapping.values()))) or 'none'})")


def _check_tier(tier, path: str, errors: list[str]) -> None:
    if not isinstance(tier, str):
        errors.append(f"{path}: must be a tier name ({', '.join(sorted(TIERS))})")
    elif tier not in TIERS:
        errors.append(f"{path}: unknown tier '{tier}' (allowed: {', '.join(sorted(TIERS))})")


def _project_standard_errors(std: dict, project: Path, ctx: Context) -> list[str]:
    """Format and precedence errors of the project standard files (tools/standards.py), for this config."""
    config = {"path": std.get("path", DEFAULT_STANDARDS_PATH), "inherit_defaults": std.get("inherit_defaults", True)}
    pfiles, _, errors = standards_tool.load_project(project, config)
    if config["inherit_defaults"] and pfiles:
        defaults, _ = standards_tool.load_defaults(ctx.root)
        for name, parsed in pfiles.items():
            default = defaults.get(name)
            if default and parsed["area"] and default["area"] and parsed["area"] != default["area"]:
                errors.append(f"{parsed['file']}: replaces {default['file']} and must keep its id "
                              f"STD-{default['area']}, got STD-{parsed['area']}")
    return errors


def validate_data(data, project: Path, ctx: Context) -> list[str]:
    """Errors of a parsed configuration, each starting with its key path."""
    if not isinstance(data, dict):
        return ["(root): the configuration must be a map"]
    errors: list[str] = []
    _unknown(data, TOP_KEYS, "", errors)
    if "schema" not in data:
        errors.append(f"schema: required key is missing (expected '{SCHEMA_ID}')")
    elif data["schema"] != SCHEMA_ID:
        errors.append(f"schema: '{data['schema']}' != '{SCHEMA_ID}'")

    std = data.get("standards", {})
    std_ok = True
    if "standards" in data:
        if not isinstance(std, dict):
            errors.append("standards: must be a map")
            std, std_ok = {}, False
        _unknown(std, STANDARDS_KEYS, "standards.", errors)
        if "path" in std:
            value = std["path"]
            rel = PurePosixPath(value) if isinstance(value, str) and value.strip() else None
            if rel is None or rel.is_absolute() or ".." in rel.parts:
                errors.append(f"standards.path: must be a relative path inside the project, got {value!r}")
                std_ok = False
            elif not (project / value).is_dir():
                errors.append(f"standards.path: directory '{value}' does not exist")
                std_ok = False
        if "inherit_defaults" in std and not isinstance(std["inherit_defaults"], bool):
            errors.append("standards.inherit_defaults: must be a boolean (true | false)")
            std_ok = False
    if std_ok:
        errors.extend(f"standards: {err}" for err in _project_standard_errors(std, project, ctx))

    models = data.get("models")
    if "models" in data:
        if not isinstance(models, dict):
            errors.append("models: must be a map")
            models = {}
        _unknown(models, MODELS_KEYS, "models.", errors)
        if "profile" in models and (not isinstance(models["profile"], str) or not models["profile"].strip()):
            errors.append("models.profile: must be a non-empty string")
        tiers = models.get("tiers")
        if "tiers" in models:
            if not isinstance(tiers, dict):
                errors.append("models.tiers: must be a map tier -> map harness -> model id")
                tiers = {}
            for tier, per_harness in tiers.items():
                path = f"models.tiers.{tier}"
                _check_tier(tier, path, errors)
                if not isinstance(per_harness, dict) or not per_harness:
                    errors.append(f"{path}: must be a non-empty map harness -> model id")
                    continue
                for harness, model in per_harness.items():
                    _check_model(harness, model, f"{path}.{harness}", ctx, errors)
        agents = models.get("agents")
        if "agents" in models:
            if not isinstance(agents, dict):
                errors.append("models.agents: must be a map agent id or overlay -> settings")
                agents = {}
            known = sorted(ctx.agent_tiers, key=lambda a: int(a[1:])) + sorted(ctx.overlays)
            for key, cfg in agents.items():
                path = f"models.agents.{key}"
                if key not in ctx.agent_tiers and key not in ctx.overlays:
                    errors.append(f"{path}: unknown agent id or overlay '{key}' (roster: {', '.join(known)})")
                if not isinstance(cfg, dict) or not cfg:
                    errors.append(f"{path}: must be a map with tier and/or model")
                    continue
                _unknown(cfg, AGENT_KEYS, f"{path}.", errors)
                if "tier" in cfg:
                    _check_tier(cfg["tier"], f"{path}.tier", errors)
                if "model" in cfg:
                    if not isinstance(cfg["model"], dict) or not cfg["model"]:
                        errors.append(f"{path}.model: must be a non-empty map harness -> model id")
                        continue
                    for harness, model in cfg["model"].items():
                        _check_model(harness, model, f"{path}.model.{harness}", ctx, errors)
    return errors


def read_config(project: Path) -> tuple[str, object, list[str]]:
    """(state, data, errors) where state is missing | unparsable | parsed."""
    path = project / CONFIG_REL
    if not path.is_file():
        return "missing", None, [f"{CONFIG_REL}: missing (the configuration is mandatory; run Project Kick-off (W0))"]
    try:
        return "parsed", loads(path.read_text()), []
    except YamlSubsetError as exc:
        return "unparsable", None, [f"(root): {CONFIG_REL} does not parse: {exc}"]


def validate(project: Path, ctx: Context | None = None) -> dict:
    ctx = ctx or Context()
    state, data, errors = read_config(project)
    if state == "parsed":
        errors = validate_data(data, project, ctx)
    config_state = "missing" if state == "missing" else ("valid" if not errors else "invalid")
    return {"config": CONFIG_REL, "project": str(project), "config_state": config_state,
            "errors": errors, "valid": not errors}


# --- Effective configuration (KO-004) ---

def effective_values(data, ctx: Context) -> dict[str, dict]:
    """key path -> {value, source}; tolerant of invalid data (only well-typed values are taken)."""
    data = data if isinstance(data, dict) else {}
    std = data.get("standards") if isinstance(data.get("standards"), dict) else {}
    models = data.get("models") if isinstance(data.get("models"), dict) else {}
    agents = models.get("agents") if isinstance(models.get("agents"), dict) else {}
    tiers = models.get("tiers") if isinstance(models.get("tiers"), dict) else {}
    values: dict[str, dict] = {}

    def put(key: str, present: bool, value, default) -> None:
        values[key] = {"value": value if present else default, "source": "project" if present else "default"}

    put("schema", "schema" in data, data.get("schema"), SCHEMA_ID)
    put("standards.path", "path" in std, std.get("path"), DEFAULT_STANDARDS_PATH)
    put("standards.inherit_defaults", "inherit_defaults" in std, std.get("inherit_defaults"), True)
    put("models.profile", "profile" in models, models.get("profile"), "default")
    for harness in HARNESSES:
        for tier, model in sorted((ctx.mapping(harness) or {}).items()):
            values[f"models.tiers.{tier}.{harness}"] = {"value": model, "source": "default"}
    for tier, per_harness in tiers.items():
        for harness, model in (per_harness.items() if isinstance(per_harness, dict) else []):
            values[f"models.tiers.{tier}.{harness}"] = {"value": model, "source": "project"}
    for agent_id in sorted(ctx.agent_tiers, key=lambda a: int(a[1:])):
        cfg = agents.get(agent_id) if isinstance(agents.get(agent_id), dict) else {}
        put(f"models.agents.{agent_id}.tier", "tier" in cfg, cfg.get("tier"), ctx.agent_tiers[agent_id])
    for key, cfg in agents.items():
        if not isinstance(cfg, dict):
            continue
        if key not in ctx.agent_tiers and "tier" in cfg:
            values[f"models.agents.{key}.tier"] = {"value": cfg["tier"], "source": "project"}
        for harness, model in (cfg["model"].items() if isinstance(cfg.get("model"), dict) else []):
            values[f"models.agents.{key}.model.{harness}"] = {"value": model, "source": "project"}
    return dict(sorted(values.items()))


def effective(project: Path, ctx: Context | None = None) -> dict:
    ctx = ctx or Context()
    result = validate(project, ctx)
    state, data, _ = read_config(project)
    result.update(kickoff_mode="create" if state == "missing" else "edit",
                  values=effective_values(data if state == "parsed" else None, ctx),
                  offered_models=ctx.offered_models())
    return result


# --- Writing (KO-003, KO-004, AC-KO-003, AC-KO-008) ---

def _scalar_text(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value)
    try:
        plain_ok = (text == text.strip() and text != "" and not re.search(r":(\s|$)|\s#", text)
                    and text[0] not in "[]{}&*!|>'\"%@`#,?-" and loads(f"v: {text}") == {"v": text})
    except YamlSubsetError:
        plain_ok = False
    return text if plain_ok else "'" + text.replace("'", "''") + "'"


def dump(data: dict, indent: int = 0) -> str:
    """Deterministic block-map serialization (key order kept) readable by tools/yaml_subset.py."""
    lines = []
    pad = " " * indent
    for key, value in data.items():
        if isinstance(value, dict) and value:
            lines.append(f"{pad}{_scalar_text(key)}:")
            lines.append(dump(value, indent + 2).rstrip("\n"))
        elif isinstance(value, dict):
            lines.append(f"{pad}{_scalar_text(key)}: {{}}")
        elif isinstance(value, list):
            raise UsageError(f"{key}: lists are not part of {SCHEMA_ID}")
        else:
            lines.append(f"{pad}{_scalar_text(key)}: {_scalar_text(value)}")
    return "\n".join(lines) + "\n"


def write_default(project: Path, force: bool = False, ctx: Context | None = None) -> dict:
    path = project / CONFIG_REL
    if path.exists() and not force:
        state = validate(project, ctx)["config_state"]
        return {"config": CONFIG_REL, "written": False, "config_state": state,
                "errors": [f"{CONFIG_REL}: already exists ({state}); it is replaced with the minimal configuration "
                           f"only after explicit stakeholder confirmation (--force)"]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(MINIMAL_TEXT.encode())
    result = validate(project, ctx)
    return {"config": CONFIG_REL, "written": True, "config_state": result["config_state"], "errors": result["errors"]}


def _parse_value(raw: str):
    try:
        return loads(f"v: {raw}")["v"]
    except (YamlSubsetError, KeyError, TypeError):
        return raw


def _path(key: str) -> list[str]:
    parts = key.split(".")
    if not key or any(not p for p in parts):
        raise UsageError(f"invalid key path '{key}'")
    return parts


def apply_changes(data: dict, assignments: list[str], unsets: list[str]) -> dict:
    data = json.loads(json.dumps(data))
    for item in assignments:
        key, sep, raw = item.partition("=")
        if not sep:
            raise UsageError(f"expected KEY=VALUE, got '{item}'")
        parts = _path(key.strip())
        node = data
        for i, part in enumerate(parts[:-1]):
            child = node.get(part)
            if child is None:
                child = node[part] = {}
            if not isinstance(child, dict):
                raise UsageError(f"{'.'.join(parts[:i + 1])}: is not a map; unset it first")
            node = child
        node[parts[-1]] = _parse_value(raw.strip())
    for key in unsets:
        parts = _path(key)
        chain = [data]
        for part in parts[:-1]:
            nxt = chain[-1].get(part) if isinstance(chain[-1], dict) else None
            if not isinstance(nxt, dict):
                break
            chain.append(nxt)
        else:
            chain[-1].pop(parts[-1], None)
            for depth in range(len(parts) - 1, 0, -1):  # prune maps left empty
                if chain[depth] == {}:
                    chain[depth - 1].pop(parts[depth - 1], None)
    return data


def set_values(project: Path, assignments: list[str], unsets: list[str] | None = None,
               ctx: Context | None = None) -> dict:
    ctx = ctx or Context()
    state, data, errors = read_config(project)
    if state == "unparsable":
        return {"config": CONFIG_REL, "written": False, "changed": [], "errors": errors + [
            f"{CONFIG_REL}: edit the keys by hand or replace the file with write-default --force after explicit "
            f"stakeholder confirmation"]}
    if state == "parsed" and not isinstance(data, dict):
        return {"config": CONFIG_REL, "written": False, "changed": [], "errors": [
            f"{CONFIG_REL}: not a map; replace it with write-default --force only after explicit stakeholder "
            f"confirmation"]}
    base = data if state == "parsed" else dict(MINIMAL)
    try:
        new = apply_changes(base, assignments, unsets or [])
        text = dump(new)
    except UsageError as exc:
        return {"config": CONFIG_REL, "written": False, "changed": [], "errors": [str(exc)]}
    errors = validate_data(new, project, ctx)
    before = effective_values(base, ctx)
    after = effective_values(new, ctx)
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    if errors:
        return {"config": CONFIG_REL, "written": False, "changed": changed, "errors": errors}
    path = project / CONFIG_REL
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())
    return {"config": CONFIG_REL, "written": True, "kickoff_mode": "create" if state == "missing" else "edit",
            "changed": [{"key": k, "before": before.get(k), "after": after.get(k)} for k in changed], "errors": []}


# --- Entry check of W1 and W8.1 (KO-002, AC-KO-001, AC-KO-008) ---

def entry(workflow: str, project: Path, ctx: Context | None = None) -> dict:
    if workflow not in ENTRY_WORKFLOWS:
        raise UsageError(f"entry check applies to {sorted(ENTRY_WORKFLOWS)}, got {workflow}")
    result = validate(project, ctx)
    start = result["valid"]
    out = {"workflow": workflow, "entry_step": ENTRY_WORKFLOWS[workflow], "start": start,
           "config_state": result["config_state"], "errors": result["errors"]}
    if not start:
        missing = result["config_state"] == "missing"
        out.update(route="W0", route_step="W0.1", kickoff_mode="create" if missing else "edit",
                   overwrite_without_confirmation=False,
                   proposal=("Propose Project Kick-off (W0); if the stakeholder declines, write the minimal "
                             "configuration (write-default)") if missing else
                            ("Propose Project Kick-off (W0) in edit mode, citing the validate errors; replace the "
                             "file with defaults only after explicit stakeholder confirmation"))
    return out


# --- Read-only stack detection (KO-005, AC-KO-004) ---

AREA_ORDER = ["language", "runtime", "framework", "package_manager", "build", "test", "lint", "format",
              "container", "ci", "layout"]
# file name or glob at the project root -> list of (area, fact)
FILE_FACTS = [
    ("package.json", [("runtime", "Node.js")]),
    ("tsconfig.json", [("language", "TypeScript")]),
    ("package-lock.json", [("package_manager", "npm")]),
    ("yarn.lock", [("package_manager", "Yarn")]),
    ("pnpm-lock.yaml", [("package_manager", "pnpm")]),
    ("bun.lockb", [("package_manager", "Bun")]),
    ("pyproject.toml", [("language", "Python")]),
    ("requirements*.txt", [("language", "Python"), ("package_manager", "pip")]),
    ("setup.py", [("language", "Python")]),
    ("setup.cfg", [("language", "Python")]),
    ("Pipfile", [("language", "Python"), ("package_manager", "Pipenv")]),
    ("poetry.lock", [("package_manager", "Poetry")]),
    ("uv.lock", [("package_manager", "uv")]),
    ("go.mod", [("language", "Go"), ("package_manager", "Go modules")]),
    ("Cargo.toml", [("language", "Rust"), ("package_manager", "Cargo")]),
    ("pom.xml", [("language", "Java"), ("build", "Maven")]),
    ("build.gradle", [("language", "Java"), ("build", "Gradle")]),
    ("build.gradle.kts", [("language", "Kotlin"), ("build", "Gradle")]),
    ("Gemfile", [("language", "Ruby"), ("package_manager", "Bundler")]),
    ("composer.json", [("language", "PHP"), ("package_manager", "Composer")]),
    ("*.csproj", [("language", "C#"), ("build", "MSBuild (.NET)")]),
    ("*.sln", [("build", "MSBuild (.NET)")]),
    ("mix.exs", [("language", "Elixir"), ("build", "Mix")]),
    ("pubspec.yaml", [("language", "Dart"), ("package_manager", "pub")]),
    ("Package.swift", [("language", "Swift"), ("package_manager", "Swift Package Manager")]),
    ("Makefile", [("build", "Make")]),
    ("CMakeLists.txt", [("language", "C/C++"), ("build", "CMake")]),
    ("Dockerfile", [("container", "Docker")]),
    ("docker-compose.y*ml", [("container", "Docker Compose")]),
    ("compose.y*ml", [("container", "Docker Compose")]),
    (".eslintrc*", [("lint", "ESLint")]),
    ("eslint.config.*", [("lint", "ESLint")]),
    (".prettierrc*", [("format", "Prettier")]),
    ("prettier.config.*", [("format", "Prettier")]),
    ("biome.json*", [("lint", "Biome"), ("format", "Biome")]),
    ("ruff.toml", [("lint", "Ruff")]),
    (".ruff.toml", [("lint", "Ruff")]),
    (".flake8", [("lint", "Flake8")]),
    (".pylintrc", [("lint", "Pylint")]),
    ("mypy.ini", [("lint", "mypy")]),
    (".golangci.y*ml", [("lint", "golangci-lint")]),
    ("rustfmt.toml", [("format", "rustfmt")]),
    (".rustfmt.toml", [("format", "rustfmt")]),
    ("clippy.toml", [("lint", "Clippy")]),
    (".rubocop.yml", [("lint", "RuboCop")]),
    (".stylelintrc*", [("lint", "Stylelint")]),
    (".editorconfig", [("format", "EditorConfig")]),
    (".pre-commit-config.yaml", [("lint", "pre-commit hooks")]),
    ("jest.config.*", [("test", "Jest")]),
    ("vitest.config.*", [("test", "Vitest")]),
    ("playwright.config.*", [("test", "Playwright")]),
    ("cypress.config.*", [("test", "Cypress")]),
    ("pytest.ini", [("test", "pytest")]),
    ("tox.ini", [("test", "tox")]),
    (".github/workflows/*.y*ml", [("ci", "GitHub Actions")]),
    (".gitlab-ci.yml", [("ci", "GitLab CI")]),
    (".circleci/config.yml", [("ci", "CircleCI")]),
    ("Jenkinsfile", [("ci", "Jenkins")]),
    ("azure-pipelines.yml", [("ci", "Azure Pipelines")]),
    (".travis.yml", [("ci", "Travis CI")]),
    ("bitbucket-pipelines.yml", [("ci", "Bitbucket Pipelines")]),
]
NPM_DEPS = {
    "react": ("framework", "React"), "next": ("framework", "Next.js"), "vue": ("framework", "Vue"),
    "@angular/core": ("framework", "Angular"), "svelte": ("framework", "Svelte"), "express": ("framework", "Express"),
    "@nestjs/core": ("framework", "NestJS"), "typescript": ("language", "TypeScript"), "jest": ("test", "Jest"),
    "vitest": ("test", "Vitest"), "mocha": ("test", "Mocha"), "eslint": ("lint", "ESLint"),
    "prettier": ("format", "Prettier"),
}
PY_DEPS = {"django": ("framework", "Django"), "flask": ("framework", "Flask"), "fastapi": ("framework", "FastAPI"),
           "pytest": ("test", "pytest"), "ruff": ("lint", "Ruff"), "black": ("format", "Black"),
           "mypy": ("lint", "mypy")}
PYPROJECT_TOOLS = {"ruff": ("lint", "Ruff"), "black": ("format", "Black"), "pytest": ("test", "pytest"),
                   "mypy": ("lint", "mypy"), "poetry": ("package_manager", "Poetry")}
LAYOUT_SKIP = {"node_modules", "vendor", "dist", "build", "target", "out", "__pycache__", "venv"}
MAX_READ = 1_000_000


def _read(path: Path) -> str:
    try:
        return path.read_text(errors="replace")[:MAX_READ] if path.stat().st_size <= MAX_READ else ""
    except OSError:
        return ""


def _content_facts(rel: str, path: Path) -> list[tuple[str, str]]:
    text = _read(path)
    facts: list[tuple[str, str]] = []
    name = path.name
    if name == "package.json":
        try:
            data = json.loads(text)
        except ValueError:
            return facts
        deps = {}
        for key in ("dependencies", "devDependencies", "peerDependencies"):
            if isinstance(data.get(key), dict):
                deps.update(data[key])
        facts += [NPM_DEPS[d] for d in sorted(deps) if d in NPM_DEPS]
        engines = data.get("engines") if isinstance(data.get("engines"), dict) else {}
        if isinstance(engines.get("node"), str):
            facts.append(("runtime", f"Node.js {engines['node']}"))
        if isinstance(data.get("packageManager"), str):
            facts.append(("package_manager", data["packageManager"].split("@")[0]))
    elif name == "pyproject.toml":
        for tool, fact in PYPROJECT_TOOLS.items():
            if re.search(rf"^\[tool\.{tool}(\.|\])", text, re.M):
                facts.append(fact)
        match = re.search(r'^requires-python\s*=\s*"([^"]+)"', text, re.M)
        if match:
            facts.append(("runtime", f"Python {match.group(1)}"))
        facts += _python_deps(text)
    elif name.startswith("requirements") or name in ("Pipfile", "setup.py", "setup.cfg"):
        facts += _python_deps(text)
    elif name == "go.mod":
        match = re.search(r"^go\s+(\d+(?:\.\d+)*)", text, re.M)
        if match:
            facts.append(("runtime", f"Go {match.group(1)}"))
    return facts


def _python_deps(text: str) -> list[tuple[str, str]]:
    return [fact for dep, fact in PY_DEPS.items()
            if re.search(rf"(^|[\s\"'\[,]){dep}([\s\"'<>=~!;,\[\]]|$)", text, re.I | re.M)]


def detect(project: Path) -> dict:
    """Facts {area, fact, evidence[]}; reads files only, never writes."""
    found: dict[tuple[str, str], set[str]] = {}

    def add(area: str, fact: str, rel: str) -> None:
        found.setdefault((area, fact), set()).add(rel)

    for pattern, facts in FILE_FACTS:
        for path in sorted(project.glob(pattern)):
            if not path.is_file() or path.is_symlink():
                continue
            rel = path.relative_to(project).as_posix()
            for area, fact in facts:
                add(area, fact, rel)
    for name in ("package.json", "pyproject.toml", "Pipfile", "setup.py", "setup.cfg", "go.mod"):
        path = project / name
        if path.is_file() and not path.is_symlink():
            for area, fact in _content_facts(name, path):
                add(area, fact, name)
    for path in sorted(project.glob("requirements*.txt")):
        if path.is_file() and not path.is_symlink():
            for area, fact in _content_facts(path.name, path):
                add(area, fact, path.name)
    for path in sorted(project.iterdir()) if project.is_dir() else []:
        if path.is_dir() and not path.name.startswith(".") and path.name not in LAYOUT_SKIP:
            add("layout", f"top-level directory {path.name}/", f"{path.name}/")
    facts = [{"area": area, "fact": fact, "evidence": sorted(evidence)}
             for (area, fact), evidence in found.items()]
    facts.sort(key=lambda f: (AREA_ORDER.index(f["area"]), f["fact"]))
    stack = [f for f in facts if f["area"] != "layout"]
    return {"project": str(project), "empty": not stack, "facts": facts,
            "next": "ask the stakeholder, through A1, about the intended technology" if not stack else
                    "propose the facts as draft project standards (stack.md, project.md) for approval in W0.5"}


# --- CLI ---

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    cmds = {name: sub.add_parser(name) for name in ("validate", "effective", "write-default", "set", "entry", "detect")}
    for cmd in cmds.values():
        cmd.add_argument("--project", type=Path, default=Path("."), help="target project root (default: .)")
        cmd.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="Product Coach skill root")
        cmd.add_argument("--adapters", type=Path, help="adapters directory (default: <root>/adapters)")
    cmds["write-default"].add_argument("--force", action="store_true",
                                       help="replace an existing file (only after explicit stakeholder confirmation)")
    cmds["set"].add_argument("assignments", nargs="*", metavar="KEY=VALUE")
    cmds["set"].add_argument("--unset", action="append", default=[], metavar="KEY")
    cmds["entry"].add_argument("workflow", choices=sorted(ENTRY_WORKFLOWS))
    args = parser.parse_args(argv)
    project = args.project.resolve()
    root = args.root.resolve()
    try:
        if args.command == "detect":
            result, ok = detect(project), True
        else:
            ctx = Context(root, args.adapters.resolve() if args.adapters else None)
            if args.command == "validate":
                result = validate(project, ctx)
                ok = result["valid"]
            elif args.command == "effective":
                result = effective(project, ctx)
                ok = result["valid"]
            elif args.command == "write-default":
                result = write_default(project, args.force, ctx)
                ok = result["written"] and not result["errors"]
            elif args.command == "set":
                if not args.assignments and not args.unset:
                    raise UsageError("nothing to set: pass KEY=VALUE or --unset KEY")
                result = set_values(project, args.assignments, args.unset, ctx)
                ok = result["written"]
            else:
                result = entry(args.workflow, project, ctx)
                ok = result["start"]
    except UsageError as exc:
        print(f"usage error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
