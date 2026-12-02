#!/usr/bin/env python3
"""Read-only, stdlib adapter data contract (adapter_capabilities.v1 / adapter_models.v1).

Public API: validate_capabilities(data, harness), validate_models(data, harness)
return key-path errors; load_adapter(adapters, harness) returns {harness,
capabilities, models} or raises AdapterDataError with .errors. Readiness is the
default: unverified cells/models fail. require_ready=False is inspection only,
never authorization to generate. Dates can be checked against an injected as_of.

YAML uses two-space block maps, scalar block lists, single-quoted or plain
scalars, and [] for empty lists. No tags, aliases, flow maps, multiline scalars,
double quotes, tabs, or document streams. The existing YAML parser is reused
after strict lexical/scalar checks. Native metadata is the selected harness's
documented emitted subset, not a union of other harnesses' fields. This module
never fetches evidence, executes tools,
grants permissions, or verifies account access; humans review source claims.

CLI: python3 tools/adapter_data.py [--adapters PATH] [--harness NAME|all]
Outputs JSON; exits 0 when ready, 1 on data/readiness errors, 2 on usage errors.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

if __package__:
    from .resolve_models import HARNESSES, TIERS
    from .yaml_subset import loads
else:
    from resolve_models import HARNESSES, TIERS
    from yaml_subset import loads

DEFAULT_ADAPTERS = Path(__file__).resolve().parent.parent / "adapters"
MAX_BYTES = 256_000
MAX_NUMERIC_DIGITS = 128  # Adapter input budget, independent of interpreter limits.
STATUSES = ("supported", "partial", "absent", "unverified")
SECURITY_DIMENSIONS = (
    "security_command_execution", "security_file_access", "security_secret_access",
    "security_network_access", "security_destructive_operations",
    "security_mcp_connectors", "security_high_impact_confirmation",
)
REQUIRED_DIMENSIONS = (
    "skill_format", "skill_discovery", "agent_format", "agent_discovery",
    "real_subagents", "parallel_subagents", "fresh_context", "per_agent_permissions",
    "native_modes", "mode_switch", "question_ui", "plan_approval_ui",
    "mode_write_restrictions", "token_usage", "available_models", "per_agent_models",
    "installation_scope",
) + SECURITY_DIMENSIONS
OFFICIAL_DOC_ROOTS = {
    "copilot": (("docs.github.com", "/en/copilot/"),),
    "opencode": (("opencode.ai", "/docs/"),),
    "codex": (("developers.openai.com", "/codex/"),
              ("learn.chatgpt.com", "/docs/"),
              ("github.com", "/openai/codex/"),
              ("raw.githubusercontent.com", "/openai/codex/")),
}
# The native subset chosen by TD-ADP-003. These contracts describe projections,
# not every configurable native option; permission/tool/provider grants are excluded.
NATIVE_CONTRACTS = {
    "copilot": {
        "format": "markdown_frontmatter", "extension": ".agent.md",
        "fields": ("name", "description", "model", "include-custom-instructions"),
        "required_fields": ("description", "model", "include-custom-instructions"),
        "instruction_source": "markdown_body", "model_field": "model", "mode_values": (),
    },
    "opencode": {
        "format": "markdown_frontmatter", "extension": ".md",
        "fields": ("description", "mode", "model"),
        "required_fields": ("description", "mode", "model"),
        "instruction_source": "markdown_body_system_prompt", "model_field": "model",
        "mode_values": ("primary", "subagent", "all"),
    },
    "codex": {
        "format": "toml", "extension": ".toml",
        "fields": ("name", "description", "developer_instructions", "model"),
        "required_fields": ("name", "description", "developer_instructions", "model"),
        "instruction_source": "developer_instructions", "model_field": "model", "mode_values": (),
    },
}


class AdapterDataError(ValueError):
    """Invalid/unready adapter data; errors are stable, actionable key paths."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        super().__init__("\n".join(errors))


def parse_data(text: str):
    """Strict adapter YAML subset; reject lossy/ambiguous syntax before parsing."""
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise AdapterDataError([f"(root): exceeds {MAX_BYTES} UTF-8 bytes"])
    stack: list[str] = []
    seen: set[tuple[str, ...]] = set()
    for line_no, raw in enumerate(text.splitlines(), 1):
        content = raw.lstrip(" ")
        if not content or content.startswith("#"):
            continue
        indent = len(raw) - len(content)
        depth = indent // 2
        parent = stack[:depth]
        path = ".".join(parent) or "(root)"
        if "\t" in raw or indent % 2 or depth > 24 or depth > len(stack):
            raise AdapterDataError([f"{path}: line {line_no}: use two-space block indentation (max 24 levels)"])
        if content.startswith("- "):
            value = content[2:]
        else:
            match = re.fullmatch(r"([A-Za-z0-9_-]+):(?: +(.*))?", content)
            if not match:
                raise AdapterDataError([f"{path}: line {line_no}: expected a plain key and block value"])
            key, value = match.groups()
            location = tuple(parent + [key])
            path = ".".join(location)
            if location in seen:
                raise AdapterDataError([f"{path}: line {line_no}: duplicate key"])
            seen.add(location)
            stack = list(location)
            value = value or ""
        if value.startswith("'"):
            valid = re.fullmatch(r"'(?:[^']|'')*'(?: +#.*)?", value) is not None
        else:
            # Only [] is allowed from flow YAML. No inline map/list duplicate-key loss.
            value = re.split(r" +#", value, maxsplit=1)[0].rstrip()
            if re.fullmatch(r"-?\d+(?:\.\d+)?", value) and sum(ch.isdigit() for ch in value) > MAX_NUMERIC_DIGITS:
                raise AdapterDataError([
                    f"{path}: line {line_no}: numeric scalar exceeds {MAX_NUMERIC_DIGITS} digits; quote textual values"
                ])
            valid = (value == "[]" or not value or
                     (value[0] not in "[]{}&*!|>\"%@`?" and not value.startswith("- ") and
                      re.search(r":(?:\s|$)", value) is None))
        if not valid:
            raise AdapterDataError([f"{path}: line {line_no}: unsupported scalar; use a single-quoted string"])
        if value:
            # Validate while the source key path is known. A small file can still
            # exceed Python's numeric conversion limit; never change that limit.
            try:
                loads(f"value: {value}\n")
            except (ValueError, RecursionError) as exc:
                raise AdapterDataError([
                    f"{path}: line {line_no}: scalar cannot be parsed: {exc}; quote textual values"
                ]) from exc
    try:
        return loads(text)
    except (ValueError, RecursionError) as exc:
        raise AdapterDataError([f"(root): YAML does not parse: {exc}"]) from exc


def _map(value, keys, path: str, errors: list[str], optional=()) -> dict:
    if not isinstance(value, dict):
        errors.append(f"{path}: must be a map")
        return {}
    for key in value:
        if key not in keys and key not in optional:
            errors.append(f"{path}.{key}: unknown key")
    for key in keys:
        if key not in value:
            errors.append(f"{path}.{key}: required key is missing")
    return value


def _text(value, path: str, errors: list[str]) -> bool:
    if not isinstance(value, str) or not value.strip() or len(value) > 8_000 or any(
            ord(ch) < 32 for ch in value):
        errors.append(f"{path}: must be a non-empty single-line string (max 8000 characters)")
        return False
    return True


def _enum(value, choices, path: str, errors: list[str]) -> None:
    if not isinstance(value, str) or value not in choices:
        errors.append(f"{path}: expected one of {', '.join(choices) or '(no values allowed)'}")


def _strings(value, path: str, errors: list[str], *, allow_empty=False) -> list:
    if not isinstance(value, list) or len(value) > 64 or (not value and not allow_empty):
        errors.append(f"{path}: must be {'a' if allow_empty else 'a non-empty'} list of strings")
        return []
    seen = set()
    for index, item in enumerate(value):
        if _text(item, f"{path}[{index}]", errors):
            if item in seen:
                errors.append(f"{path}[{index}]: duplicate value")
            seen.add(item)
    return value


def _harness(harness: str) -> list[str]:
    if not isinstance(harness, str) or harness not in HARNESSES:
        return [f"harness: unsupported harness; expected {', '.join(HARNESSES)}"]
    return []


def _evidence(value, harness: str, path: str, errors: list[str], as_of: dt.date) -> None:
    if not isinstance(value, dict) or not value:
        errors.append(f"{path}: must be a non-empty source map with official URL, date, and detail")
        return
    for key, source in value.items():
        sp = f"{path}.{key}"
        if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_-]*", key):
            errors.append(f"{sp}: invalid source identifier")
        source = _map(source, ("url", "date", "detail"), sp, errors)
        url = source.get("url")
        if _text(url, f"{sp}.url", errors):
            try:
                parsed = urlsplit(url)
                official = (parsed.scheme == "https" and not parsed.username and not parsed.password
                            and parsed.port is None and not parsed.query
                            and not any(p in (".", "..") for p in parsed.path.split("/"))
                            and "%" not in parsed.path
                            and any(parsed.netloc == host and parsed.path.startswith(prefix)
                                    for host, prefix in OFFICIAL_DOC_ROOTS[harness]))
            except ValueError:
                official = False
            if not official:
                errors.append(f"{sp}.url: must be a precise official HTTPS documentation/source URL for {harness}")
        date = source.get("date")
        try:
            if not isinstance(date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
                raise ValueError
            if dt.date.fromisoformat(date) > as_of:
                raise ValueError
        except ValueError:
            errors.append(f"{sp}.date: expected a real YYYY-MM-DD verification date no later than {as_of}")
        _text(source.get("detail"), f"{sp}.detail", errors)


def _limitation(cell: dict, path: str, errors: list[str]) -> None:
    if cell.get("status") != "supported" or "limitation" in cell:
        limitation = _map(cell.get("limitation"), ("reason", "fallback", "lost_guarantee"),
                          f"{path}.limitation", errors)
        for key in ("reason", "fallback", "lost_guarantee"):
            _text(limitation.get(key), f"{path}.limitation.{key}", errors)


def _header(data, schema: str, harness: str, keys, path: str, errors: list[str]) -> dict:
    data = _map(data, keys, path, errors)
    if data.get("schema") != schema:
        errors.append(f"{path}.schema: expected {schema}")
    if data.get("harness") != harness:
        errors.append(f"{path}.harness: expected {harness}")
    return data


def validate_capabilities(data, harness: str, *, require_ready=True,
                          as_of: dt.date | None = None) -> list[str]:
    """Validate every required PRD dimension, discovery data, evidence, and limits."""
    errors = _harness(harness)
    if errors:
        return errors
    as_of = as_of or dt.date.today()
    data = _header(data, "adapter_capabilities.v1", harness,
                   ("schema", "harness", "installation", "native_agent", "capabilities"),
                   "capabilities", errors)
    install = _map(data.get("installation"),
                   ("project", "user", "agent_extension", "skill_entrypoint"), "installation", errors)
    for scope in ("project", "user"):
        paths = _map(install.get(scope), ("skills", "agents"), f"installation.{scope}", errors)
        for key in ("skills", "agents"):
            value = paths.get(key)
            path = f"installation.{scope}.{key}"
            if _text(value, path, errors):
                relative = value[2:] if scope == "user" and value.startswith("~/") else value
                parts = PurePosixPath(relative)
                if (parts.is_absolute() or any(p in ("", ".", "..") for p in relative.split("/"))
                        or not re.fullmatch(r"[A-Za-z0-9_.\-/]+", relative)
                        or (scope == "user" and not value.startswith("~/"))):
                    errors.append(f"{path}: expected a safe {'home-relative ~/' if scope == 'user' else 'project-relative'} directory")
    contract = NATIVE_CONTRACTS[harness]
    _enum(install.get("agent_extension"), (contract["extension"],),
          "installation.agent_extension", errors)
    if install.get("skill_entrypoint") != "SKILL.md":
        errors.append("installation.skill_entrypoint: expected SKILL.md")
    native = _map(data.get("native_agent"),
                  ("format", "fields", "instruction_source", "model_field", "mode_values",
                   "repository_instructions", "permissions_emitted"), "native_agent", errors)
    _enum(native.get("format"), (contract["format"],), "native_agent.format", errors)
    fields = _strings(native.get("fields"), "native_agent.fields", errors)
    for index, field in enumerate(fields):
        _enum(field, contract["fields"], f"native_agent.fields[{index}]", errors)
    modes = _strings(native.get("mode_values"), "native_agent.mode_values", errors, allow_empty=True)
    for index, mode in enumerate(modes):
        _enum(mode, contract["mode_values"], f"native_agent.mode_values[{index}]", errors)
    if isinstance(native.get("mode_values"), list) and modes != list(contract["mode_values"]):
        errors.append(f"native_agent.mode_values: expected {list(contract['mode_values'])} for {harness}")
    for field in contract["required_fields"]:
        if field not in fields:
            errors.append(f"native_agent.fields: missing required native field {field}")
    for key in ("instruction_source", "model_field"):
        _enum(native.get(key), (contract[key],), f"native_agent.{key}", errors)
    _text(native.get("repository_instructions"), "native_agent.repository_instructions", errors)
    if native.get("model_field") not in fields:
        errors.append("native_agent.model_field: must name an advertised native field")
    if native.get("permissions_emitted") is not False:
        errors.append("native_agent.permissions_emitted: must be false; adapter never grants user-owned permissions")
    cells = _map(data.get("capabilities"), REQUIRED_DIMENSIONS, "capabilities", errors)
    for dimension in REQUIRED_DIMENSIONS:
        path = f"capabilities.{dimension}"
        keys = ("status", "summary", "evidence")
        if dimension in SECURITY_DIMENSIONS:
            keys += ("security",)
        cell = _map(cells.get(dimension), keys, path, errors, optional=("limitation",))
        _enum(cell.get("status"), STATUSES, f"{path}.status", errors)
        _text(cell.get("summary"), f"{path}.summary", errors)
        _evidence(cell.get("evidence"), harness, f"{path}.evidence", errors, as_of)
        _limitation(cell, path, errors)
        if cell.get("status") == "unverified" and require_ready:
            errors.append(f"{path}.status: unverified evidence blocks readiness; verify the official source before generation")
        if dimension in SECURITY_DIMENSIONS:
            security = _map(cell.get("security"), ("enforcement", "boundary", "conditions"),
                            f"{path}.security", errors)
            enforcement = security.get("enforcement")
            _enum(enforcement, ("os_sandbox", "tool_policy", "approval_policy", "none", "unverified"),
                  f"{path}.security.enforcement", errors)
            for key in ("boundary", "conditions"):
                _text(security.get(key), f"{path}.security.{key}", errors)
            if cell.get("status") == "supported" and enforcement in ("none", "unverified"):
                errors.append(f"{path}.security.enforcement: supported security requires actual harness enforcement")
            if enforcement == "unverified" and cell.get("status") != "unverified":
                errors.append(f"{path}.status: unknown security enforcement must stay unverified")
    return errors


def validate_models(data, harness: str, *, require_ready=True,
                    as_of: dt.date | None = None) -> list[str]:
    """Preserve tiers -> native model strings; validate exact tiers and evidence."""
    errors = _harness(harness)
    if errors:
        return errors
    data = _header(data, "adapter_models.v1", harness,
                   ("schema", "harness", "tiers", "verification"), "models", errors)
    tiers = _map(data.get("tiers"), sorted(TIERS), "tiers", errors)
    verification = _map(data.get("verification"), sorted(TIERS), "verification", errors)
    for tier in sorted(TIERS):
        model = tiers.get(tier)
        if _text(model, f"tiers.{tier}", errors):
            pattern = r"[a-z0-9][a-z0-9.-]*(?:/[A-Za-z0-9][A-Za-z0-9._/-]*)(?:#[A-Za-z0-9_-]+)?" if harness == "opencode" else r"[a-z0-9][a-z0-9.-]*"
            if not re.fullmatch(pattern, model) or ".." in model or "//" in model:
                errors.append(f"tiers.{tier}: invalid native model ID for {harness}")
        path = f"verification.{tier}"
        cell = _map(verification.get(tier),
                    ("model_id", "status", "release_status", "availability_scope", "evidence"), path, errors)
        if cell.get("model_id") != model:
            errors.append(f"{path}.model_id: must equal tiers.{tier}")
        _enum(cell.get("status"), ("verified", "unverified"), f"{path}.status", errors)
        _enum(cell.get("release_status"), ("stable", "unverified"), f"{path}.release_status", errors)
        if cell.get("release_status") == "unverified" and cell.get("status") == "verified":
            errors.append(f"{path}.release_status: verified defaults require stable release evidence")
        _text(cell.get("availability_scope"), f"{path}.availability_scope", errors)
        _evidence(cell.get("evidence"), harness, f"{path}.evidence", errors, as_of or dt.date.today())
        if cell.get("status") == "unverified" and require_ready:
            errors.append(f"{path}.status: unverified model blocks readiness; confirm the native ID and availability")
    return errors


def _read(path: Path, adapters: Path):
    try:
        resolved = path.resolve()
        if not resolved.is_relative_to(adapters.resolve()):
            raise AdapterDataError([f"{path}: symlink escapes adapters directory"])
        if not resolved.is_file():
            raise AdapterDataError([f"{path}: expected an existing regular adapter data file"])
        with resolved.open("rb") as source:
            raw = source.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise AdapterDataError([f"{path}: exceeds {MAX_BYTES} bytes"])
        return parse_data(raw.decode("utf-8"))
    except (OSError, UnicodeError, RuntimeError) as exc:
        raise AdapterDataError([f"{path}: cannot read UTF-8 adapter data: {exc}"]) from exc


def load_adapter(adapters: Path, harness: str, *, require_ready=True,
                 as_of: dt.date | None = None) -> dict:
    """Fail closed before consumers use either file; unsupported names never form paths."""
    errors = _harness(harness)
    if errors:
        raise AdapterDataError(errors)
    adapters = Path(adapters)
    result = {"harness": harness}
    for name, validator in (("capabilities", validate_capabilities), ("models", validate_models)):
        path = adapters / harness / f"{name}.yaml"
        try:
            data = _read(path, adapters)
            result[name] = data
            errors.extend(f"{path}: {error}" for error in validator(
                data, harness, require_ready=require_ready, as_of=as_of))
        except AdapterDataError as exc:
            errors.extend(f"{path}: {error}" for error in exc.errors)
    if errors:
        raise AdapterDataError(errors)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--adapters", type=Path, default=DEFAULT_ADAPTERS)
    parser.add_argument("--harness", choices=HARNESSES + ["all"], default="all")
    args = parser.parse_args(argv)
    results = []
    for harness in HARNESSES if args.harness == "all" else [args.harness]:
        try:
            load_adapter(args.adapters, harness)
            errors = []
        except AdapterDataError as exc:
            errors = exc.errors
        results.append({"harness": harness, "ready": not errors, "errors": errors})
    print(json.dumps({"ready": all(r["ready"] for r in results), "adapters": results}, indent=2))
    return 0 if all(r["ready"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
