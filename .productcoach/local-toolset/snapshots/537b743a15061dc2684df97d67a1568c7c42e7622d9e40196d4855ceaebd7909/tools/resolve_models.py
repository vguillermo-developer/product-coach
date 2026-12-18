#!/usr/bin/env python3
"""Resolve the effective model of every agent per harness (core/models.md).

Reads agent tiers from agents/*.md, the optional project override
(<project>/.productcoach/config.yaml, key `models`), and the optional adapter
mappings (adapters/<harness>/models.yaml, key `tiers`). Python standard library only.

Usage:
  python3 tools/resolve_models.py [--root PATH] [--project PATH] [--adapters PATH]
                                  [--harness NAME ...] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HARNESSES = ["copilot", "opencode", "codex"]
TIERS = {"deep-reasoning", "balanced", "fast"}
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)


# --- Minimal YAML subset: block maps, block lists of scalars, inline {..} and [..] ---

def _strip_comment(line: str) -> str:
    quote = None
    for i, ch in enumerate(line):
        if ch in "'\"":
            quote = None if quote == ch else (quote or ch)
        elif ch == "#" and quote is None and (i == 0 or line[i - 1] in " \t"):
            return line[:i].rstrip()
    return line.rstrip()


def _scalar(text: str):
    text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"":
        return text[1:-1]
    if text in ("true", "false"):
        return text == "true"
    if text in ("null", "~", ""):
        return None
    return text


def _parse_flow(text: str, pos: int = 0):
    """Parse an inline value starting at pos; return (value, next_pos)."""
    while pos < len(text) and text[pos] == " ":
        pos += 1
    if pos < len(text) and text[pos] in "{[":
        closing = "}" if text[pos] == "{" else "]"
        is_map = text[pos] == "{"
        result: dict | list = {} if is_map else []
        pos += 1
        while True:
            while pos < len(text) and text[pos] in " ,":
                pos += 1
            if pos >= len(text):
                raise ValueError(f"unterminated flow collection: {text}")
            if text[pos] == closing:
                return result, pos + 1
            if is_map:
                colon = text.index(":", pos)
                key = _scalar(text[pos:colon])
                value, pos = _parse_flow(text, colon + 1)
                result[key] = value
            else:
                value, pos = _parse_flow(text, pos)
                result.append(value)
    if pos < len(text) and text[pos] in "'\"":
        close = text.find(text[pos], pos + 1)
        if close == -1:
            raise ValueError(f"unterminated quoted scalar: {text}")
        return text[pos + 1:close], close + 1
    end = pos
    while end < len(text) and text[end] not in ",}]":
        end += 1
    return _scalar(text[pos:end]), end


def parse_yaml(text: str):
    lines = []
    for raw in text.splitlines():
        line = _strip_comment(raw)
        if line.strip() and line.strip() != "---":
            lines.append((len(line) - len(line.lstrip(" ")), line.strip()))

    def block(i: int, indent: int):
        if i < len(lines) and lines[i][1].startswith("- "):
            items = []
            while i < len(lines) and lines[i][0] == indent and lines[i][1].startswith("- "):
                items.append(_parse_flow(lines[i][1][2:])[0])
                i += 1
            return items, i
        mapping: dict = {}
        while i < len(lines) and lines[i][0] == indent:
            content = lines[i][1]
            key, sep, rest = content.partition(":")
            if not sep:
                raise ValueError(f"expected 'key: value', got: {content}")
            key, rest = _scalar(key), rest.strip()
            i += 1
            if rest == "" and i < len(lines) and lines[i][0] > indent:
                mapping[key], i = block(i, lines[i][0])
            elif rest in ("|", ">"):
                while i < len(lines) and lines[i][0] > indent:
                    i += 1
                mapping[key] = None
            else:
                mapping[key] = _parse_flow(rest)[0] if rest else None
        return mapping, i

    if not lines:
        return {}
    value, _ = block(0, lines[0][0])
    return value


# --- Resolution (core/models.md#resolution-order) ---

def canonical_agent_paths(root: Path) -> list[Path]:
    """Original roster documents only; the generated index is never an input."""
    return [path for path in sorted((root / "agents").glob("*.md"))
            if path.name != "INDEX.md"]


def load_agent_tiers(root: Path) -> dict[str, str]:
    tiers = {}
    for agent_md in canonical_agent_paths(root):
        match = FRONTMATTER_RE.match(agent_md.read_text())
        if not match:
            continue
        fm = {}
        for line in match.group(1).splitlines():
            if not line.startswith((" ", "-")) and ":" in line:
                k, _, v = line.partition(":")
                fm[k.strip()] = v.strip()
        if fm.get("kind") == "agent":
            tiers[fm["id"]] = fm.get("model_tier", "")
    return tiers


def load_overlay_bases(root: Path) -> dict[str, list[str]]:
    path = root / "agents/overlays.md"
    match = FRONTMATTER_RE.match(path.read_text()) if path.is_file() else None
    data = parse_yaml(match.group(1)) if match else {}
    return {name: data.get(f"{name}_base_actors", []) for name in data.get("overlays", []) or []}


def load_project_models(project: Path | None) -> dict:
    if project is None:
        return {}
    path = project / ".productcoach/config.yaml"
    if not path.is_file():
        return {}
    return (parse_yaml(path.read_text()) or {}).get("models") or {}


def load_adapter_tiers(adapters: Path, harness: str) -> dict:
    path = adapters / harness / "models.yaml"
    if not path.is_file():
        return {}
    return (parse_yaml(path.read_text()) or {}).get("tiers") or {}


def resolve(agent_id: str, harness: str, agent_tiers: dict, project_models: dict,
            adapters: Path, overlay: str | None = None) -> dict:
    agents_cfg = project_models.get("agents") or {}
    key = overlay if overlay and overlay in agents_cfg else agent_id
    cfg = agents_cfg.get(key) or {}
    result = {
        "agent": agent_id if not overlay else f"{agent_id}:{overlay}",
        "harness": harness,
        "profile": project_models.get("profile") or "default",
    }

    concrete = (cfg.get("model") or {}).get(harness) if isinstance(cfg.get("model"), dict) else None
    if cfg.get("tier"):
        tier, tier_source = cfg["tier"], "project_tier"
    else:
        tier, tier_source = agent_tiers[agent_id], "overlay_inherited" if overlay else "default_tier"
    if tier not in TIERS:
        raise ValueError(f"{result['agent']}: unknown tier '{tier}'")
    result.update(tier=tier, tier_source=tier_source)

    if concrete:
        return {**result, "model": concrete, "source": "project_model"}
    remap = ((project_models.get("tiers") or {}).get(tier) or {}).get(harness)
    if remap:
        return {**result, "model": remap, "source": "project_tier_remap"}
    mapped = load_adapter_tiers(adapters, harness).get(tier)
    if mapped:
        return {**result, "model": mapped, "source": "adapter_mapping"}
    return {**result, "model": None, "source": "session_model"}


def resolve_all(root: Path, project: Path | None, adapters: Path, harnesses: list[str],
                *, agent_tiers: dict | None = None, overlays: dict | None = None) -> list[dict]:
    """Resolve normally, or reuse a caller's already selected canonical roster."""
    agent_tiers = load_agent_tiers(root) if agent_tiers is None else agent_tiers
    overlays = load_overlay_bases(root) if overlays is None else overlays
    project_models = load_project_models(project)
    rows = []
    for harness in harnesses:
        for agent_id in sorted(agent_tiers, key=lambda a: int(a[1:])):
            rows.append(resolve(agent_id, harness, agent_tiers, project_models, adapters))
        for overlay, bases in overlays.items():
            for base in bases:
                rows.append(resolve(base, harness, agent_tiers, project_models, adapters, overlay))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    root_default = Path(__file__).resolve().parent.parent
    parser.add_argument("--root", default=root_default, type=Path, help="Product Coach skill root")
    parser.add_argument("--project", type=Path, help="target project root containing .productcoach/config.yaml")
    parser.add_argument("--adapters", type=Path, help="adapters directory (default: <root>/adapters)")
    parser.add_argument("--harness", action="append", choices=HARNESSES, help="limit to one or more harnesses")
    parser.add_argument("--json", action="store_true", help="print JSON instead of a table")
    args = parser.parse_args()
    root = args.root.resolve()
    rows = resolve_all(root, args.project, args.adapters or root / "adapters", args.harness or HARNESSES)
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    print(f"profile: {rows[0]['profile'] if rows else 'default'}")
    print(f"{'agent':<22} {'harness':<9} {'tier':<15} {'tier_source':<18} {'source':<19} model")
    for r in rows:
        print(f"{r['agent']:<22} {r['harness']:<9} {r['tier']:<15} {r['tier_source']:<18} {r['source']:<19} {r['model'] or '(session model)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
