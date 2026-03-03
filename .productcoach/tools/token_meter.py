#!/usr/bin/env python3
"""
Token usage recorder/summarizer for Product Coach telemetry.

Features:
1) Local per-work token logs in .productcoach/metrics/<work-id>/token-usage-log.csv
2) Global skill-level memory in ~/.codex/skills/product-coach/.metrics (configurable)
3) Document finalization that writes token tables into PID/PRD markdown files
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

LOCAL_EVENT_HEADER = [
    "timestamp_utc",
    "work_id",
    "phase",
    "flow",
    "model",
    "usage_source",
    "prompt_tokens",
    "completion_tokens",
    "total_tokens",
    "estimation_method",
    "notes",
]

GLOBAL_EVENT_HEADER = [
    "timestamp_utc",
    "project_root",
    "work_id",
    "work_type",
    "phase",
    "flow",
    "model",
    "usage_source",
    "prompt_tokens",
    "completion_tokens",
    "total_tokens",
    "estimation_method",
    "notes",
]

SUMMARY_HEADER = [
    "timestamp_utc",
    "project_root",
    "work_id",
    "work_type",
    "doc_path",
    "event",
    "state",
    "flow",
    "prompt_total",
    "completion_total",
    "total_tokens",
    "definition_tokens",
    "implementation_tokens",
    "native_tokens",
    "estimated_tokens",
    "notes",
]

ENV_GLOBAL_METRICS_DIR = "PRODUCT_COACH_GLOBAL_METRICS_DIR"

IMPLEMENTATION_PHASE_KEYWORDS = (
    "implement",
    "implementation",
    "code-review",
    "integration",
    "qa",
    "fix",
    "re-implement",
    "reimplement",
)


def utc_now_iso() -> str:
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def project_root() -> Path:
    return Path.cwd().resolve()


def resolve_global_metrics_root() -> Path:
    by_env = os.getenv(ENV_GLOBAL_METRICS_DIR)
    if by_env:
        return Path(by_env).expanduser().resolve()
    return (Path.home() / ".codex" / "skills" / "product-coach" / ".metrics").resolve()


def local_metrics_root() -> Path:
    return Path(".productcoach") / "metrics"


def default_local_log_path(work_id: str) -> Path:
    return local_metrics_root() / work_id / "token-usage-log.csv"


def default_local_summary_index() -> Path:
    return local_metrics_root() / "work-index.csv"


def default_global_event_log(global_root: Path) -> Path:
    return global_root / "global-token-events.csv"


def default_global_summary_index(global_root: Path) -> Path:
    return global_root / "global-work-summary.csv"


def ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    ensure_parent_dir(path)
    path.write_text(content, encoding="utf-8")


def _count_with_tiktoken(text: str, model: str) -> int | None:
    try:
        import tiktoken  # type: ignore
    except Exception:
        return None

    try:
        encoding = tiktoken.encoding_for_model(model)
    except Exception:
        encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))


def estimate_tokens(text: str, model: str) -> Tuple[int, str]:
    by_tiktoken = _count_with_tiktoken(text, model)
    if by_tiktoken is not None:
        return by_tiktoken, "tiktoken"
    return max(1, math.ceil(len(text) / 4)), "char_div_4"


def write_header_if_needed(path: Path, header: List[str]) -> None:
    if path.exists():
        return
    ensure_parent_dir(path)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)


def append_csv_row(path: Path, header: List[str], row: Dict[str, str]) -> None:
    write_header_if_needed(path, header)
    with path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writerow(row)


def append_with_fallback(
    primary: Path, fallback: Path, header: List[str], row: Dict[str, str]
) -> Path:
    try:
        append_csv_row(primary, header, row)
        return primary
    except (PermissionError, OSError):
        append_csv_row(fallback, header, row)
        return fallback


def parse_positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be >= 0")
    return parsed


def resolve_tokens(args: argparse.Namespace) -> Tuple[int, int, int, str]:
    prompt_tokens = args.prompt_tokens
    completion_tokens = args.completion_tokens
    total_tokens = args.total_tokens
    method = "native" if args.source == "native" else "manual_estimate"

    if args.source == "native":
        if total_tokens is not None and prompt_tokens is None and completion_tokens is None:
            prompt_tokens = total_tokens
            completion_tokens = 0
        if prompt_tokens is None or completion_tokens is None:
            raise ValueError(
                "native source requires --prompt-tokens and --completion-tokens "
                "(or --total-tokens only)."
            )
        total = prompt_tokens + completion_tokens if total_tokens is None else total_tokens
        return prompt_tokens, completion_tokens, total, method

    if args.prompt_text_file or args.completion_text_file:
        p_method = "char_div_4"
        c_method = "char_div_4"

        if args.prompt_text_file:
            prompt_text = read_text(Path(args.prompt_text_file))
            prompt_tokens, p_method = estimate_tokens(prompt_text, args.model)
        elif prompt_tokens is None:
            prompt_tokens = 0

        if args.completion_text_file:
            completion_text = read_text(Path(args.completion_text_file))
            completion_tokens, c_method = estimate_tokens(completion_text, args.model)
        elif completion_tokens is None:
            completion_tokens = 0

        method = p_method if p_method == c_method else f"{p_method}+{c_method}"
    else:
        if prompt_tokens is None:
            prompt_tokens = 0
        if completion_tokens is None:
            completion_tokens = 0
        method = "manual_estimate"

    total = prompt_tokens + completion_tokens if total_tokens is None else total_tokens
    return prompt_tokens, completion_tokens, total, method


def load_rows(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(f"log file not found: {path}")
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def sanitize_md_cell(value: str) -> str:
    return (value or "").replace("|", "/").replace("\n", " ").strip()


def phase_bucket(phase: str) -> str:
    lower = (phase or "").lower()
    for keyword in IMPLEMENTATION_PHASE_KEYWORDS:
        if keyword in lower:
            return "implementation"
    return "definition"


def aggregate_rows(rows: List[Dict[str, str]]) -> Dict[str, int]:
    totals = {
        "prompt": 0,
        "completion": 0,
        "total": 0,
        "definition": 0,
        "implementation": 0,
        "native": 0,
        "estimated": 0,
    }
    for row in rows:
        p = int(row.get("prompt_tokens", "0") or "0")
        c = int(row.get("completion_tokens", "0") or "0")
        t = int(row.get("total_tokens", "0") or "0")
        totals["prompt"] += p
        totals["completion"] += c
        totals["total"] += t
        bucket = phase_bucket(row.get("phase", ""))
        totals[bucket] += t
        source = row.get("usage_source", "")
        if source == "native":
            totals["native"] += t
        elif source == "estimated":
            totals["estimated"] += t
    return totals


def build_summary_row(
    *,
    timestamp_utc: str,
    work_id: str,
    work_type: str,
    doc_path: str,
    event: str,
    state: str,
    flow: str,
    notes: str,
    totals: Dict[str, int],
) -> Dict[str, str]:
    return {
        "timestamp_utc": timestamp_utc,
        "project_root": str(project_root()),
        "work_id": work_id,
        "work_type": work_type,
        "doc_path": doc_path,
        "event": event,
        "state": state,
        "flow": flow,
        "prompt_total": str(totals["prompt"]),
        "completion_total": str(totals["completion"]),
        "total_tokens": str(totals["total"]),
        "definition_tokens": str(totals["definition"]),
        "implementation_tokens": str(totals["implementation"]),
        "native_tokens": str(totals["native"]),
        "estimated_tokens": str(totals["estimated"]),
        "notes": notes,
    }


def write_summary_indexes(summary_row: Dict[str, str], disable_global: bool) -> None:
    local_summary = default_local_summary_index()
    append_csv_row(local_summary, SUMMARY_HEADER, summary_row)
    print(f"updated_local_index: {local_summary}")

    if disable_global:
        return

    global_root = resolve_global_metrics_root()
    global_summary = default_global_summary_index(global_root)
    fallback_summary = local_metrics_root() / "_global-fallback" / "global-work-summary.csv"
    used_path = append_with_fallback(global_summary, fallback_summary, SUMMARY_HEADER, summary_row)
    print(f"updated_global_index: {used_path}")


def render_ledger_section(work_id: str, rows: List[Dict[str, str]], totals: Dict[str, int]) -> str:
    lines = [
        f"- `work_id`: `{work_id}`",
        f"- `generated_at_utc`: `{utc_now_iso()}`",
        "",
        "| timestamp_utc | phase | flow | model | usage_source | prompt_tokens | completion_tokens | total_tokens | notes |",
        "|---|---|---|---|---|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            "| {timestamp} | {phase} | {flow} | {model} | {source} | {p} | {c} | {t} | {notes} |".format(
                timestamp=sanitize_md_cell(row.get("timestamp_utc", "")),
                phase=sanitize_md_cell(row.get("phase", "")),
                flow=sanitize_md_cell(row.get("flow", "")),
                model=sanitize_md_cell(row.get("model", "")),
                source=sanitize_md_cell(row.get("usage_source", "")),
                p=sanitize_md_cell(row.get("prompt_tokens", "0")),
                c=sanitize_md_cell(row.get("completion_tokens", "0")),
                t=sanitize_md_cell(row.get("total_tokens", "0")),
                notes=sanitize_md_cell(row.get("notes", "")),
            )
        )
    lines.append(
        f"| **TOTAL** |  |  |  |  | **{totals['prompt']}** | **{totals['completion']}** | **{totals['total']}** | native={totals['native']}, estimated={totals['estimated']} |"
    )
    return "\n".join(lines)


def render_prd_impl_section(totals: Dict[str, int]) -> str:
    total = totals["total"]
    ratio = 0.0 if total == 0 else (totals["implementation"] / total)
    return "\n".join(
        [
            "| definition_tokens | implementation_tokens | total_tokens | implementation_ratio |",
            "|---:|---:|---:|---:|",
            f"| {totals['definition']} | {totals['implementation']} | {totals['total']} | {ratio:.2%} |",
        ]
    )


def upsert_markdown_section(text: str, title: str, body: str) -> str:
    header = f"## {title}"
    replacement = f"{header}\n{body.rstrip()}\n"
    pattern = re.compile(
        rf"(?ms)^##\s+{re.escape(title)}\s*\n.*?(?=^##\s+|\Z)",
        flags=re.MULTILINE,
    )
    if pattern.search(text):
        return pattern.sub(replacement, text, count=1)
    base = text.rstrip() + "\n\n" if text.rstrip() else ""
    return base + replacement


def update_doc_tables(
    doc_path: Path, work_id: str, work_type: str, rows: List[Dict[str, str]], totals: Dict[str, int]
) -> None:
    text = read_text(doc_path) if doc_path.exists() else ""
    ledger = render_ledger_section(work_id, rows, totals)
    text = upsert_markdown_section(text, "Tabla de Coste de Tokens", ledger)
    if work_type == "prd":
        impl = render_prd_impl_section(totals)
        text = upsert_markdown_section(text, "Coste de Implementacion (Tokens)", impl)
    write_text(doc_path, text)


def command_record(args: argparse.Namespace) -> int:
    local_log = Path(args.log_path) if args.log_path else default_local_log_path(args.work_id)
    prompt_tokens, completion_tokens, total_tokens, method = resolve_tokens(args)
    timestamp = args.timestamp_utc or utc_now_iso()

    local_row = {
        "timestamp_utc": timestamp,
        "work_id": args.work_id,
        "phase": args.phase,
        "flow": args.flow,
        "model": args.model,
        "usage_source": args.source,
        "prompt_tokens": str(prompt_tokens),
        "completion_tokens": str(completion_tokens),
        "total_tokens": str(total_tokens),
        "estimation_method": method,
        "notes": args.notes or "",
    }
    append_csv_row(local_log, LOCAL_EVENT_HEADER, local_row)
    print(f"recorded_local: {local_log}")

    # Keep summary indexes warm on every record event to guarantee quick global/local queries.
    snapshot_rows = load_rows(local_log)
    snapshot_totals = aggregate_rows(snapshot_rows)
    snapshot_summary = build_summary_row(
        timestamp_utc=timestamp,
        work_id=args.work_id,
        work_type=args.work_type,
        doc_path="",
        event="record-snapshot",
        state="",
        flow=args.flow,
        notes=args.notes or "",
        totals=snapshot_totals,
    )
    write_summary_indexes(snapshot_summary, args.disable_global)

    if args.disable_global:
        return 0

    global_root = resolve_global_metrics_root()
    global_log = default_global_event_log(global_root)
    fallback_global_log = local_metrics_root() / "_global-fallback" / "global-token-events.csv"
    global_row = {
        "timestamp_utc": timestamp,
        "project_root": str(project_root()),
        "work_id": args.work_id,
        "work_type": args.work_type,
        "phase": args.phase,
        "flow": args.flow,
        "model": args.model,
        "usage_source": args.source,
        "prompt_tokens": str(prompt_tokens),
        "completion_tokens": str(completion_tokens),
        "total_tokens": str(total_tokens),
        "estimation_method": method,
        "notes": args.notes or "",
    }
    used_path = append_with_fallback(
        global_log, fallback_global_log, GLOBAL_EVENT_HEADER, global_row
    )
    print(f"recorded_global: {used_path}")
    return 0


def command_summary(args: argparse.Namespace) -> int:
    local_log = Path(args.log_path) if args.log_path else default_local_log_path(args.work_id)
    rows = load_rows(local_log)
    if not rows:
        print("no rows")
        return 0

    totals = aggregate_rows(rows)
    by_phase = defaultdict(int)
    by_source = defaultdict(int)
    for row in rows:
        by_phase[row.get("phase", "unknown")] += int(row.get("total_tokens", "0") or "0")
        by_source[row.get("usage_source", "unknown")] += int(
            row.get("total_tokens", "0") or "0"
        )

    print(f"log_path: {local_log}")
    print(f"entries: {len(rows)}")
    print(f"prompt_tokens_total: {totals['prompt']}")
    print(f"completion_tokens_total: {totals['completion']}")
    print(f"total_tokens: {totals['total']}")
    print(f"definition_tokens: {totals['definition']}")
    print(f"implementation_tokens: {totals['implementation']}")
    print("by_source:")
    for source, source_total in sorted(by_source.items()):
        print(f"  - {source}: {source_total}")
    print("by_phase:")
    for phase, phase_total in sorted(by_phase.items()):
        print(f"  - {phase}: {phase_total}")
    return 0


def command_finalize(args: argparse.Namespace) -> int:
    local_log = Path(args.log_path) if args.log_path else default_local_log_path(args.work_id)
    rows = load_rows(local_log)
    if not rows:
        raise RuntimeError(f"no token rows for work_id: {args.work_id}")

    totals = aggregate_rows(rows)
    doc_path = Path(args.doc_path).resolve()
    update_doc_tables(doc_path, args.work_id, args.work_type, rows, totals)
    print(f"updated_doc: {doc_path}")

    summary_row = build_summary_row(
        timestamp_utc=args.timestamp_utc or utc_now_iso(),
        work_id=args.work_id,
        work_type=args.work_type,
        doc_path=str(doc_path),
        event=args.event,
        state=args.state or "",
        flow=args.flow or "",
        notes=args.notes or "",
        totals=totals,
    )
    write_summary_indexes(summary_row, args.disable_global)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Token usage meter for Product Coach")
    sub = parser.add_subparsers(dest="command", required=True)

    record = sub.add_parser("record", help="append one token usage event")
    record.add_argument("--work-id", required=True, help="PRD id, PID id, or Change Contract id")
    record.add_argument(
        "--work-type",
        default="unknown",
        choices=["unknown", "pid", "prd", "change-contract"],
        help="work item type for global memory",
    )
    record.add_argument("--phase", required=True, help="execution phase/gate label")
    record.add_argument("--flow", required=True, choices=["lite", "full"])
    record.add_argument("--model", required=True)
    record.add_argument("--source", required=True, choices=["native", "estimated"])
    record.add_argument("--prompt-tokens", type=parse_positive_int)
    record.add_argument("--completion-tokens", type=parse_positive_int)
    record.add_argument("--total-tokens", type=parse_positive_int)
    record.add_argument("--prompt-text-file")
    record.add_argument("--completion-text-file")
    record.add_argument("--notes")
    record.add_argument("--timestamp-utc", help="ISO8601 UTC, defaults to now")
    record.add_argument("--log-path", help="custom local CSV path")
    record.add_argument(
        "--disable-global", action="store_true", help="do not write to global skill memory"
    )
    record.set_defaults(func=command_record)

    summary = sub.add_parser("summary", help="summarize local token usage for a work item")
    summary.add_argument("--work-id", required=True, help="work id")
    summary.add_argument("--log-path", help="custom local CSV path")
    summary.set_defaults(func=command_summary)

    finalize = sub.add_parser(
        "finalize",
        help="write token table into PID/PRD doc and append summary indexes",
    )
    finalize.add_argument("--work-id", required=True, help="work id")
    finalize.add_argument("--work-type", required=True, choices=["pid", "prd"])
    finalize.add_argument("--doc-path", required=True, help="target markdown file path")
    finalize.add_argument("--event", default="state-transition")
    finalize.add_argument("--state")
    finalize.add_argument("--flow", choices=["lite", "full"])
    finalize.add_argument("--notes")
    finalize.add_argument("--timestamp-utc", help="ISO8601 UTC, defaults to now")
    finalize.add_argument("--log-path", help="custom local CSV path")
    finalize.add_argument(
        "--disable-global", action="store_true", help="do not write to global skill memory"
    )
    finalize.set_defaults(func=command_finalize)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
