#!/usr/bin/env python3
"""Minimal YAML-subset parser for the Product Coach canonical source.

Python standard library only. Supports the subset used in `core/schemas/*.yaml` and
frontmatter blocks:
- block maps (`key: value`, `key:` followed by an indented block);
- block lists (`- scalar`, `- key: value` with continuation lines);
- flow lists `[a, b]` and flow maps `{a: b, c: [d]}` (nested);
- scalars: single-quoted (`''` escape) and double-quoted (no backslash escapes) strings, integers, floats, true/false, null, plain text;
- block scalars `|` and `>` (kept literally, newline-joined);
- full-line comments and ` #` inline comments outside quotes.

Anything outside this subset raises `YamlSubsetError`.
"""

from __future__ import annotations

import re

__all__ = ["YamlSubsetError", "loads", "load_frontmatter"]

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
INT_RE = re.compile(r"^-?\d+$")
FLOAT_RE = re.compile(r"^-?\d+\.\d+$")


class YamlSubsetError(ValueError):
    pass


def _strip_comment(line: str) -> str:
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"" and (i == 0 or line[i - 1] in " \t[{,:"):
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[:i].rstrip()
    return line.rstrip()


def _scalar(text: str):
    text = text.strip()
    if text == "":
        return None
    if text[0] in "'\"":
        if len(text) < 2 or text[-1] != text[0]:
            raise YamlSubsetError(f"unterminated quoted scalar: {text}")
        inner = text[1:-1]
        if text[0] == "'":
            return inner.replace("''", "'")
        if "\\" in inner:
            raise YamlSubsetError(f"escape sequences in double-quoted scalars are not supported; use single quotes: {text}")
        return inner
    if text[0] in "[{":
        value, rest = _flow(text, 0)
        if text[rest:].strip():
            raise YamlSubsetError(f"trailing content after flow value: {text}")
        return value
    lowered = text.lower()
    if lowered in ("true", "false"):
        return lowered == "true"
    if lowered in ("null", "~"):
        return None
    if INT_RE.match(text):
        return int(text)
    if FLOAT_RE.match(text):
        return float(text)
    return text


def _flow(text: str, i: int):
    """Parse a flow list or map starting at text[i]; return (value, next_index)."""
    opener = text[i]
    closer = "]" if opener == "[" else "}"
    i += 1
    items: list = []
    mapping: dict = {}
    while True:
        while i < len(text) and text[i] in " \t":
            i += 1
        if i >= len(text):
            raise YamlSubsetError(f"unterminated flow collection: {text}")
        if text[i] == closer:
            return (items if opener == "[" else mapping), i + 1
        if opener == "{":
            colon = _find_top(text, i, ":")
            key = _scalar(text[i:colon])
            i = colon + 1
        while i < len(text) and text[i] in " \t":
            i += 1
        if text[i] in "[{":
            value, i = _flow(text, i)
        else:
            end = _find_top(text, i, "," + closer)
            value = _scalar(text[i:end])
            i = end
        if opener == "[":
            items.append(value)
        else:
            mapping[key] = value
        while i < len(text) and text[i] in " \t":
            i += 1
        if i < len(text) and text[i] == ",":
            i += 1


def _find_top(text: str, i: int, stops: str) -> int:
    quote = None
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"" and (i == 0 or text[i - 1] in " \t[{,:"):
            quote = ch
        elif ch in stops:
            return i
        i += 1
    raise YamlSubsetError(f"expected one of {stops!r} in: {text}")


def _split_key(content: str):
    """Return (key, rest) when content is `key: ...`, else None."""
    match = re.match(r"^([A-Za-z0-9_.\-/]+|\"[^\"]*\"|'[^']*'):(\s+|$)(.*)$", content)
    if not match:
        return None
    key = match.group(1).strip("'\"")
    return key, match.group(3)


class _Parser:
    def __init__(self, text: str) -> None:
        self.lines: list[tuple[int, str, str]] = []  # (indent, content, raw)
        for raw in text.splitlines():
            self.lines.append((len(raw) - len(raw.lstrip(" ")), raw.strip(), raw))
        self.i = 0

    def _skip_blank(self) -> None:
        while self.i < len(self.lines):
            _, content, _ = self.lines[self.i]
            if content == "" or content.startswith("#"):
                self.i += 1
            else:
                return

    def _peek(self):
        self._skip_blank()
        return self.lines[self.i] if self.i < len(self.lines) else None

    def parse_block(self, indent: int):
        line = self._peek()
        if line is None or line[0] < indent:
            return None
        if line[1].startswith("- ") or line[1] == "-":
            return self._parse_list(line[0])
        return self._parse_map(line[0])

    def _block_scalar(self, parent_indent: int, folded: bool) -> str:
        collected: list[str] = []
        block_indent = None
        while self.i < len(self.lines):
            indent, content, raw = self.lines[self.i]
            if content and indent <= parent_indent:
                break
            if content and block_indent is None:
                block_indent = indent
            collected.append(raw[block_indent:] if content and block_indent is not None else "")
            self.i += 1
        while collected and collected[-1] == "":
            collected.pop()
        return (" " if folded else "\n").join(collected)

    def _value_after_key(self, rest: str, indent: int):
        rest = _strip_comment(rest)
        if rest in ("|", ">", "|-", ">-"):
            return self._block_scalar(indent, rest.startswith(">"))
        if rest == "":
            nxt = self._peek()
            if nxt is not None and (nxt[0] > indent or (nxt[0] == indent and nxt[1].startswith("- "))):
                return self.parse_block(nxt[0])
            return None
        return _scalar(rest)

    def _parse_map(self, indent: int) -> dict:
        result: dict = {}
        while True:
            line = self._peek()
            if line is None or line[0] < indent:
                return result
            if line[0] > indent:
                raise YamlSubsetError(f"unexpected indentation: {line[2]}")
            content = line[1]
            if content.startswith("- "):
                return result
            split = _split_key(content)
            if split is None:
                raise YamlSubsetError(f"expected 'key: value': {line[2]}")
            key, rest = split
            if key in result:
                raise YamlSubsetError(f"duplicate key '{key}'")
            self.i += 1
            result[key] = self._value_after_key(rest, indent)

    def _parse_list(self, indent: int) -> list:
        result: list = []
        while True:
            line = self._peek()
            if line is None or line[0] < indent or line[0] > indent:
                if line is not None and line[0] > indent:
                    raise YamlSubsetError(f"unexpected indentation: {line[2]}")
                return result
            content = line[1]
            if not (content.startswith("- ") or content == "-"):
                return result
            item = _strip_comment(content[2:]) if content != "-" else ""
            self.i += 1
            split = _split_key(item) if item and item[0] not in "'\"[{" else None
            if split is None:
                if item == "":
                    result.append(self.parse_block(indent + 1))
                else:
                    result.append(_scalar(item))
                continue
            # Map item: first key on the dash line, continuation keys at indent + 2.
            child_indent = indent + 2
            key, rest = split
            mapping = {key: self._value_after_key(rest, child_indent)}
            nxt = self._peek()
            if nxt is not None and nxt[0] == child_indent and not nxt[1].startswith("- "):
                more = self._parse_map(child_indent)
                for k, v in more.items():
                    if k in mapping:
                        raise YamlSubsetError(f"duplicate key '{k}'")
                    mapping[k] = v
            result.append(mapping)


def loads(text: str):
    parser = _Parser(text)
    value = parser.parse_block(0)
    if parser._peek() is not None:
        raise YamlSubsetError(f"unparsed content: {parser._peek()[2]}")
    return {} if value is None else value


def load_frontmatter(text: str) -> dict | None:
    """Parse the `---` frontmatter block of a Markdown file; None when absent."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    data = loads(match.group(1))
    if not isinstance(data, dict):
        raise YamlSubsetError("frontmatter must be a map")
    return data
