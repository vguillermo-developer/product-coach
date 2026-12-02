"""Read-only historical collection; writes only this report's evidence directory."""
from __future__ import annotations

import concurrent.futures
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.parse


PROJECT = Path(__file__).resolve().parents[3]
WORK = "PRD-product-coach-v4-harness-adapters-01"
TMP = PROJECT / ".productcoach/tmp" / WORK
OUT = Path(__file__).resolve().parent / "evidence"
NOW = dt.datetime.now(dt.timezone.utc).isoformat()
SESSION = os.environ["OPENCODE_SESSION_ID"]


def api(path: str) -> dict:
    result = subprocess.run(
        ["opencode", "api", "get", path],
        capture_output=True, text=True, check=True, timeout=90,
    )
    return json.loads(result.stdout)


def messages(session: str, kind: str) -> list[dict]:
    path = f"/api/session/{session}/message?type={kind}&limit=200&order=asc"
    rows: list[dict] = []
    for _ in range(30):
        envelope = api(path)
        rows.extend(envelope.get("data", []))
        cursor = envelope.get("cursor", {}).get("next")
        if not cursor:
            return rows
        path = (
            f"/api/session/{session}/message?type={kind}&limit=200&cursor="
            + urllib.parse.quote(cursor, safe="")
        )
    raise RuntimeError(f"Historical pagination incomplete: {session}/{kind}")


def dump(name: str, value: object) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def child_history(session: str) -> dict:
    result: dict = {"session_id": session, "collected_at": NOW}
    try:
        info = api(f"/api/session/{session}").get("data", {})
        result["session_snapshot_not_historical_fulfillment"] = {
            key: info.get(key)
            for key in ("id", "parentID", "agent", "model", "time", "title", "outcome")
        }
        rows = messages(session, "assistant")
        result["assistant_steps"] = [
            {
                "id": row["id"], "time": row.get("time"),
                "model": row.get("model"), "finish": row.get("finish"),
                "text": [
                    part["text"] for part in row.get("content", [])
                    if part.get("type") == "text" and part.get("text")
                ],
                "error": row.get("error"),
            }
            for row in rows
        ]
        result["complete_assistant_pagination"] = True
    except (subprocess.SubprocessError, ValueError, RuntimeError) as exc:
        result["collection_error"] = str(exc)
    return result


def main() -> None:
    parent = messages(SESSION, "assistant")
    dispatches: list[dict] = []
    for row in parent:
        for part in row.get("content", []):
            if part.get("type") != "tool" or part.get("name") != "subagent":
                continue
            state = part.get("state", {})
            payload = state.get("input", {})
            text = payload.get("prompt", "")
            metadata = state.get("metadata", {})
            child = metadata.get("sessionID") or payload.get("sessionID")
            dispatches.append({
                "parent_message_id": row["id"],
                "parent_time": row.get("time"),
                "parent_model": row.get("model"),
                "tool_time": part.get("time"),
                "tool_status": state.get("status"),
                "child_session_id": child,
                "input_exact": payload,
                "tool_output_exact": state.get("content"),
                "tool_error": state.get("error"),
                "mentions_work_id": WORK in text,
            })
    targets = {
        d["child_session_id"] for d in dispatches
        if d["child_session_id"] and d["mentions_work_id"]
    }
    dispatches = [d for d in dispatches if d["child_session_id"] in targets]
    dump("dispatches-exact.json", {
        "collected_at": NOW, "parent_session_id": SESSION,
        "scope": "Exact subagent tool inputs/launch outputs for this PRD; no reasoning or tool internals.",
        "dispatches": dispatches,
    })
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        children = list(pool.map(child_history, sorted(targets)))
    dump("agent-outputs.json", {
        "collected_at": NOW,
        "scope": "Assistant text outputs and per-step model metadata; excludes reasoning/tool bodies.",
        "children": children,
    })
    events_path = PROJECT / ".productcoach/telemetry" / WORK / "events.jsonl"
    events = [json.loads(line) for line in events_path.read_text().splitlines() if line]
    dump("telemetry-snapshot.json", {"collected_at": NOW, "events": events})
    starts = {e["span_id"]: e for e in events if e["event_type"] == "step_start"}
    ends = {e["span_id"]: e for e in events if e["event_type"] == "step_end"}
    dump("execution-register.json", [{
        "span_id": span, "start": start, "end": ends.get(span),
    } for span, start in starts.items()])
    lines = [
        "# Registro de ejecuciones y despachos",
        "",
        f"PRD: `{WORK}`. Recogido: {NOW}. Horas UTC.",
        "",
        "Las fechas son marcas registradas, no una medida de tiempo de trabajo.",
        "El resultado técnico se obtiene del informe de revisión, no de",
        "`outcome=completed` en telemetría.",
        "",
        "## Spans registrados",
        "",
        "| Span | Rol / paso | Inicio | Fin | Outcome | Contexto registrado | Modelo solicitado → registrado al cierre |",
        "|---|---|---|---|---|---|---|",
    ]
    for span, start in starts.items():
        end = ends.get(span, {})
        lines.append(
            f"| `{span}` | {start.get('actor_id')} / {start.get('step_id')} "
            f"| {start.get('ts')} | {end.get('ts', 'sin cierre')} "
            f"| {end.get('outcome', 'no disponible')} "
            f"| `{start.get('agent_context_id', 'no registrado en este evento')}` "
            f"| `{start.get('model_requested', 'no disponible')}` → "
            f"`{end.get('model_actual', 'no disponible')}` |"
        )
    lines += [
        "", "## Despachos y seguimientos exactos", "",
        "D01 corresponde al primer elemento de `dispatches-exact.json`;",
        "los índices siguientes mantienen el orden del chat principal.",
        "El JSON contiene cada input literal y la respuesta de lanzamiento.",
        "Los textos de salida de los hijos están en `agent-outputs.json`.",
        "",
        "| ID | Fecha UTC | Contexto hijo | Descripción | Selector explícito de la llamada |",
        "|---|---|---|---|---|",
    ]
    for index, dispatch in enumerate(dispatches, 1):
        payload = dispatch["input_exact"]
        created = dispatch.get("parent_time", {}).get("created")
        when = dt.datetime.fromtimestamp(created / 1000, dt.timezone.utc).isoformat()
        lines.append(
            f"| D{index:02} | {when} | `{dispatch['child_session_id']}` "
            f"| {payload.get('description', '')} "
            f"| `{payload.get('model', 'omitido; no equivale a modelo desconocido')}` |"
        )
    (OUT / "execution-register.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    reports = {}
    for file in sorted(TMP.glob("S*-review-*.json")):
        if re.fullmatch(r"S[1-5]-review-\d+(?:-risk-disposition)?\.json", file.name):
            reports[str(file.relative_to(PROJECT))] = json.loads(file.read_text())
    for file in (TMP / "S4-UX-readiness-review.json",):
        if file.exists():
            reports[str(file.relative_to(PROJECT))] = json.loads(file.read_text())
    dump("review-reports-snapshot.json", reports)
    sources = [
        *[PROJECT / p for p in reports],
        events_path, TMP / "plan.md",
        *sorted((PROJECT / ".productcoach/decision-logs" / WORK).glob("*.md")),
        *sorted(TMP.glob("S*-status.md")),
        *sorted(TMP.glob("*interruption.md")),
        *sorted(TMP.glob("*self-check*.md")),
        TMP / "S1-evidence-addendum.md",
        TMP / "provider-history-diagnostic.md",
        TMP / "S2-post-local-runtime-retest.md",
        PROJECT / "docs/product/v4/PRDs" / f"{WORK}.md",
        PROJECT / "docs/engineering/known-defects.md",
        PROJECT / ".productcoach/config.yaml",
        *sorted((TMP / "stories").glob("*.json")),
    ]
    dump("source-index.json", {
        "collected_at": NOW,
        "files": [{
            "path": str(p.relative_to(PROJECT)),
            "bytes": len(p.read_bytes()),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        } for p in sources],
        "note": "Hashes identify captured evidence, not an assertion of product correctness.",
    })
    print(json.dumps({
        "parent_session": SESSION, "dispatch_count": len(dispatches),
        "child_count": len(children),
        "collection_errors": [
            {"session": c["session_id"], "error": c["collection_error"]}
            for c in children if "collection_error" in c
        ],
        "events": len(events), "reports": len(reports),
        "output": str(OUT),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
