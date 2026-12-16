from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Optional

from .config import Settings
from .llm import LLMClient
from .pipeline import PipelineError, run_audit
from .storage import export_ranked_csv
from .util import read_json, utc_now_iso, write_json


def _resolve_spec(value: str, base: Path) -> str:
    if value.startswith(("http://", "https://")):
        return value
    path = Path(value)
    if not path.is_absolute():
        path = base / path
    return str(path)


def load_batch_items(
    *,
    manifest_path: Optional[str] = None,
    declared_dir: Optional[str] = None,
) -> list[dict[str, Any]]:
    if bool(manifest_path) == bool(declared_dir):
        raise PipelineError("Provide exactly one of --manifest or --declared-dir")
    if manifest_path:
        path = Path(manifest_path)
        try:
            data = read_json(path)
        except Exception as exc:
            raise PipelineError(f"Could not read manifest {path}: {exc}") from exc
        if isinstance(data, dict):
            raw_items = data.get("items", [])
        elif isinstance(data, list):
            raw_items = data
        else:
            raise PipelineError("Manifest must be a JSON list or an object with an 'items' list")
        if not isinstance(raw_items, list):
            raise PipelineError("Manifest 'items' must be a list")
        base = path.parent
        items: list[dict[str, Any]] = []
        for index, raw in enumerate(raw_items):
            if not isinstance(raw, dict):
                raise PipelineError(f"Manifest item {index} must be an object")
            item = dict(raw)
            if item.get("declared"):
                item["declared"] = _resolve_spec(str(item["declared"]), base)
            traces = item.get("traces")
            if traces is None and item.get("trace"):
                traces = [item["trace"]]
            if isinstance(traces, str):
                traces = [traces]
            if traces:
                item["traces"] = [_resolve_spec(str(t), base) for t in traces]
            if item.get("payload"):
                item["payload"] = _resolve_spec(str(item["payload"]), base)
            items.append(item)
        return items

    directory = Path(declared_dir or "")
    if not directory.is_dir():
        raise PipelineError(f"Not a directory: {directory}")
    items = []
    for path in sorted(directory.iterdir()):
        if not path.is_file() or path.suffix.lower() not in {".txt", ".md"}:
            continue
        if ".trace." in path.name:
            continue
        traces = []
        for suffix in (".trace.txt", ".trace.md"):
            candidate = path.with_name(path.stem + suffix)
            if candidate.is_file():
                traces.append(str(candidate))
                break
        items.append(
            {
                "declared": str(path),
                "traces": traces,
                "topic": path.stem,
            }
        )
    if not items:
        raise PipelineError("No .txt or .md documents found for batching")
    return items


def run_batch(
    conn: sqlite3.Connection,
    settings: Settings,
    llm: Optional[LLMClient],
    items: list[dict[str, Any]],
    *,
    default_auto_trace: bool = False,
    default_declared_only: bool = False,
    csv_path: Optional[Path] = None,
) -> dict[str, Any]:
    successes: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    started = utc_now_iso()
    for index, item in enumerate(items, start=1):
        label = item.get("topic") or item.get("declared") or f"item-{index}"
        try:
            payload_override = read_json(Path(item["payload"])) if item.get("payload") else None
            result = run_audit(
                conn,
                settings,
                llm=llm,
                declared_specs=[str(item["declared"])] if item.get("declared") else None,
                trace_specs=[str(t) for t in item.get("traces", [])] or None,
                auto_trace=bool(item.get("auto_trace", default_auto_trace)),
                declared_only=bool(item.get("declared_only", default_declared_only)),
                topic_hint=item.get("topic"),
                payload_override=payload_override,
                queries=item.get("queries") or None,
            )
            successes.append(
                {
                    "run_id": result.run_id,
                    "label": label,
                    "route": result.report.get("routedMode"),
                    "risk_score": result.report.get("riskScore"),
                    "run_topic": result.payload.topic,
                }
            )
            print(
                f"[{index}/{len(items)}] {result.run_id} route={result.report.get('routedMode')} "
                f"risk={result.report.get('riskScore')} :: {result.payload.topic[:90]}"
            )
        except Exception as exc:
            errors.append({"label": label, "error": str(exc)})
            print(f"[{index}/{len(items)}] ERROR {label}: {exc}")

    csv_output = export_ranked_csv(conn, csv_path or (settings.project_root / "ec_ranked_audits.csv"))
    batch_id = started.replace("-", "").replace(":", "").replace("Z", "").replace("T", "-")[:15]
    report_path = settings.outputs_dir / "batches" / f"batch-{batch_id}.json"
    report = {
        "batch_id": batch_id,
        "started_at": started,
        "completed_at": utc_now_iso(),
        "items": len(items),
        "succeeded": len(successes),
        "failed": len(errors),
        "successes": successes,
        "errors": errors,
        "csv": str(csv_output),
    }
    try:
        write_json(report_path, report)
        report["report_path"] = str(report_path)
    except OSError:
        pass
    return report
