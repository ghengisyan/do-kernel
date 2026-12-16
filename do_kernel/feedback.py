from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Optional

from .models import PayloadValidationError, parse_payload
from .storage import (
    add_feedback,
    add_gold_example,
    get_run,
    list_feedback,
)
from .util import read_json

VERDICTS = {
    "confirm",
    "false_positive",
    "false_negative",
    "mislabel",
    "note",
    "correction",
}
TARGET_KINDS = {"run", "claim", "step", "position", "violation", "extraction"}


class FeedbackError(RuntimeError):
    pass


def parse_target(target: str) -> tuple[str, str]:
    raw = (target or "").strip()
    if not raw:
        raise FeedbackError("target must be non-empty")
    if ":" in raw:
        kind, value = raw.split(":", 1)
    else:
        kind, value = raw, ""
    kind = kind.strip().lower()
    if kind not in TARGET_KINDS:
        raise FeedbackError(f"Unknown target kind {kind!r}; use one of {sorted(TARGET_KINDS)}")
    if kind != "run" and kind != "extraction" and not value.strip():
        raise FeedbackError(f"target {raw!r} is missing an id/index")
    return kind, value.strip()


def build_feedback_context(run: dict[str, Any], target: str) -> dict[str, Any]:
    kind, value = parse_target(target)
    payload = run.get("payload") or {}
    report = run.get("report") or {}
    summary = {
        "run_id": run.get("run_id"),
        "topic": run.get("topic"),
        "route": run.get("route"),
        "risk_score": run.get("risk_score"),
    }
    if kind in {"run", "extraction"}:
        return {"summary": summary, "target": {"kind": kind}}

    if kind == "claim":
        claims = payload.get("claims", []) if isinstance(payload, dict) else []
        for claim in claims:
            if isinstance(claim, dict) and str(claim.get("id")) == value:
                return {"summary": summary, "target": {"kind": "claim", "id": value}, "item": claim}
        raise FeedbackError(f"claim {value!r} not found in run {run.get('run_id')}")

    if kind == "step":
        try:
            index = int(value)
        except ValueError as exc:
            raise FeedbackError("step target must be an index, e.g. step:0") from exc
        steps = payload.get("steps", []) if isinstance(payload, dict) else []
        if index < 0 or index >= len(steps):
            raise FeedbackError(f"step index {index} out of range")
        return {"summary": summary, "target": {"kind": "step", "index": index}, "item": steps[index]}

    if kind == "position":
        try:
            index = int(value)
        except ValueError as exc:
            raise FeedbackError("position target must be an index, e.g. position:0") from exc
        positions = payload.get("positions", []) if isinstance(payload, dict) else []
        if index < 0 or index >= len(positions):
            raise FeedbackError(f"position index {index} out of range")
        return {
            "summary": summary,
            "target": {"kind": "position", "index": index},
            "item": positions[index],
        }

    if kind == "violation":
        try:
            index = int(value)
        except ValueError as exc:
            raise FeedbackError("violation target must be an index, e.g. violation:0") from exc
        violations = report.get("violations", []) if isinstance(report, dict) else []
        if index < 0 or index >= len(violations):
            raise FeedbackError(f"violation index {index} out of range")
        return {
            "summary": summary,
            "target": {"kind": "violation", "index": index},
            "item": violations[index],
        }

    raise FeedbackError(f"Unsupported target: {target}")


def record_feedback(
    conn: sqlite3.Connection,
    *,
    run_id: str,
    target: str,
    verdict: str,
    note: str = "",
    corrected_payload: Optional[dict[str, Any]] = None,
    corrected_payload_path: Optional[str | Path] = None,
    source: str = "cli",
) -> dict[str, Any]:
    verdict = (verdict or "").strip().lower()
    if verdict not in VERDICTS:
        raise FeedbackError(f"verdict must be one of {sorted(VERDICTS)}")
    run = get_run(conn, run_id)
    if run is None:
        raise FeedbackError(f"run not found: {run_id}")
    context = build_feedback_context(run, target)
    if corrected_payload_path is not None and corrected_payload is None:
        path = Path(corrected_payload_path)
        try:
            corrected_payload = read_json(path)
        except Exception as exc:
            raise FeedbackError(f"could not read corrected payload {path}: {exc}") from exc
    gold_id: Optional[int] = None
    corrected_validated: Optional[dict[str, Any]] = None
    if corrected_payload is not None:
        try:
            parsed = parse_payload(corrected_payload)
        except PayloadValidationError as exc:
            raise FeedbackError(f"corrected payload is invalid: {exc}") from exc
        corrected_validated = parsed.to_dict(evidence=True)
        if verdict == "correction" and not note:
            note = "Full corrected payload supplied."
    elif verdict == "correction":
        raise FeedbackError("verdict 'correction' requires --corrected-payload")

    feedback_id = add_feedback(
        conn,
        run_id=run_id,
        target=target,
        verdict=verdict,
        note=note,
        context=context,
        corrected_payload=corrected_validated,
        source=source,
    )
    if corrected_validated is not None:
        gold_id = add_gold_example(
            conn,
            run_id=run_id,
            feedback_id=feedback_id,
            title=str(run.get("topic") or ""),
            note=note,
            declared_specs=run.get("declared_specs") or [],
            trace_specs=run.get("trace_specs") or [],
            gold_payload=corrected_validated,
        )
    return {"feedback_id": feedback_id, "gold_id": gold_id, "context": context}


def all_feedback_for_learning(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Feedback prior to the active lesson version, plus any newer feedback."""
    rows = list_feedback(conn, limit=5000)
    return rows
