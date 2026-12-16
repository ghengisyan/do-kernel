from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path
from typing import Any, Optional, Sequence

from .util import utc_now_iso

SCHEMA_VERSION = 1

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    updated_at TEXT,
    topic TEXT NOT NULL,
    route TEXT NOT NULL,
    risk_score INTEGER NOT NULL DEFAULT 0,
    total_claims INTEGER NOT NULL DEFAULT 0,
    valid_claims INTEGER NOT NULL DEFAULT 0,
    unfunded_count INTEGER NOT NULL DEFAULT 0,
    box_shift_count INTEGER NOT NULL DEFAULT 0,
    stripped_count INTEGER NOT NULL DEFAULT 0,
    law_inflated_count INTEGER NOT NULL DEFAULT 0,
    broken_reference_count INTEGER NOT NULL DEFAULT 0,
    model TEXT,
    provider TEXT,
    prompt_version TEXT,
    learning_version INTEGER,
    status TEXT NOT NULL DEFAULT 'completed',
    error TEXT,
    payload_json TEXT NOT NULL,
    report_json TEXT NOT NULL,
    ledger_md TEXT,
    user_report_md TEXT,
    meta_json TEXT NOT NULL DEFAULT '{}',
    declared_specs_json TEXT NOT NULL DEFAULT '[]',
    trace_specs_json TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS sources (
    run_id TEXT NOT NULL,
    source_id TEXT NOT NULL,
    role TEXT NOT NULL,
    uri TEXT,
    final_uri TEXT,
    title TEXT,
    fetched_at TEXT,
    content_type TEXT,
    sha256 TEXT,
    channel TEXT,
    metadata_json TEXT NOT NULL DEFAULT '{}',
    content TEXT NOT NULL,
    PRIMARY KEY (run_id, source_id),
    FOREIGN KEY (run_id) REFERENCES runs(run_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS violations (
    run_id TEXT NOT NULL,
    idx INTEGER NOT NULL,
    kind TEXT NOT NULL,
    summary TEXT,
    data_json TEXT NOT NULL,
    PRIMARY KEY (run_id, idx),
    FOREIGN KEY (run_id) REFERENCES runs(run_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    target TEXT NOT NULL,
    verdict TEXT NOT NULL,
    note TEXT,
    context_json TEXT NOT NULL DEFAULT '{}',
    corrected_payload_json TEXT,
    source TEXT NOT NULL DEFAULT 'cli',
    created_at TEXT NOT NULL,
    FOREIGN KEY (run_id) REFERENCES runs(run_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS lesson_versions (
    version INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    prompt_version TEXT,
    model TEXT,
    feedback_upto INTEGER NOT NULL DEFAULT 0,
    source_feedback_ids_json TEXT NOT NULL DEFAULT '[]',
    lessons_json TEXT NOT NULL DEFAULT '[]',
    summary TEXT
);

CREATE TABLE IF NOT EXISTS gold_examples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT,
    feedback_id INTEGER,
    title TEXT,
    note TEXT,
    declared_specs_json TEXT NOT NULL DEFAULT '[]',
    trace_specs_json TEXT NOT NULL DEFAULT '[]',
    gold_payload_json TEXT NOT NULL,
    payload_sha TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (run_id) REFERENCES runs(run_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS eval_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    lesson_version INTEGER,
    gold_id INTEGER,
    score REAL NOT NULL,
    detail_json TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_feedback_run ON feedback(run_id);
CREATE INDEX IF NOT EXISTS idx_runs_created ON runs(created_at);
CREATE INDEX IF NOT EXISTS idx_sources_run ON sources(run_id);
CREATE INDEX IF NOT EXISTS idx_eval_gold ON eval_results(gold_id);
"""


def _table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}


def connect(db_path: Path | str) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.execute("PRAGMA journal_mode = WAL")
    except sqlite3.DatabaseError:
        pass
    conn.executescript(SCHEMA)
    # Lightweight forward-compatible migration for columns added after the MVP.
    run_cols = _table_columns(conn, "runs")
    for name, ddl in {
        "law_inflated_count": "INTEGER NOT NULL DEFAULT 0",
        "broken_reference_count": "INTEGER NOT NULL DEFAULT 0",
        "meta_json": "TEXT NOT NULL DEFAULT '{}'",
        "learning_version": "INTEGER",
        "user_report_md": "TEXT",
    }.items():
        if name not in run_cols:
            conn.execute(f"ALTER TABLE runs ADD COLUMN {name} {ddl}")
    conn.execute(
        "INSERT INTO meta(key, value) VALUES('schema_version', ?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (str(SCHEMA_VERSION),),
    )
    conn.commit()
    return conn


def new_run_id(now: Optional[str] = None) -> str:
    import secrets

    stamp = (now or utc_now_iso()).replace("-", "").replace(":", "").replace("Z", "").replace("T", "-")
    # 20261216T123456Z -> 20261216-123456
    stamp = stamp[:15]
    return f"run-{stamp}-{secrets.token_hex(2)}"


def row_to_dict(row: sqlite3.Row | None) -> Optional[dict[str, Any]]:
    return dict(row) if row is not None else None


def save_run(
    conn: sqlite3.Connection,
    *,
    run_id: Optional[str] = None,
    created_at: Optional[str] = None,
    topic: str,
    report: dict[str, Any],
    payload: dict[str, Any],
    ledger_md: str,
    user_report_md: Optional[str] = None,
    sources: Sequence[dict[str, Any]],
    meta: dict[str, Any] | None = None,
    declared_specs: Sequence[str] = (),
    trace_specs: Sequence[str] = (),
    model: Optional[str] = None,
    provider: Optional[str] = None,
    prompt_version: Optional[str] = None,
    learning_version: Optional[int] = None,
    status: str = "completed",
    error: Optional[str] = None,
) -> str:
    rid = run_id or new_run_id(created_at)
    now = created_at or utc_now_iso()
    violations = report.get("violations", [])
    if not isinstance(violations, list):
        violations = []
    conn.execute(
        """
        INSERT INTO runs (
            run_id, created_at, updated_at, topic, route, risk_score, total_claims,
            valid_claims, unfunded_count, box_shift_count, stripped_count,
            law_inflated_count, broken_reference_count, model, provider,
            prompt_version, learning_version, status, error, payload_json,
            report_json, ledger_md, user_report_md, meta_json, declared_specs_json,
            trace_specs_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(run_id) DO UPDATE SET
            created_at=excluded.created_at,
            updated_at=excluded.updated_at,
            topic=excluded.topic,
            route=excluded.route,
            risk_score=excluded.risk_score,
            total_claims=excluded.total_claims,
            valid_claims=excluded.valid_claims,
            unfunded_count=excluded.unfunded_count,
            box_shift_count=excluded.box_shift_count,
            stripped_count=excluded.stripped_count,
            law_inflated_count=excluded.law_inflated_count,
            broken_reference_count=excluded.broken_reference_count,
            model=excluded.model,
            provider=excluded.provider,
            prompt_version=excluded.prompt_version,
            learning_version=excluded.learning_version,
            status=excluded.status,
            error=excluded.error,
            payload_json=excluded.payload_json,
            report_json=excluded.report_json,
            ledger_md=excluded.ledger_md,
            user_report_md=excluded.user_report_md,
            meta_json=excluded.meta_json,
            declared_specs_json=excluded.declared_specs_json,
            trace_specs_json=excluded.trace_specs_json
        """,
        (
            rid,
            now,
            now,
            topic,
            str(report.get("routedMode", "unknown")),
            int(report.get("riskScore", 0)),
            int(report.get("totalClaims", 0)),
            int(report.get("validClaims", 0)),
            int(report.get("unfundedCount", 0)),
            int(report.get("boxShiftCount", 0)),
            int(report.get("strippedCount", 0)),
            int(report.get("lawInflatedCount", 0)),
            int(report.get("brokenReferenceCount", 0)),
            model,
            provider,
            prompt_version,
            learning_version,
            status,
            error,
            json.dumps(payload, ensure_ascii=False),
            json.dumps(report, ensure_ascii=False),
            ledger_md or "",
            user_report_md,
            json.dumps(meta or {}, ensure_ascii=False),
            json.dumps(list(declared_specs), ensure_ascii=False),
            json.dumps(list(trace_specs), ensure_ascii=False),
        ),
    )
    conn.execute("DELETE FROM sources WHERE run_id = ?", (rid,))
    for source in sources:
        conn.execute(
            """
            INSERT INTO sources (
                run_id, source_id, role, uri, final_uri, title, fetched_at,
                content_type, sha256, channel, metadata_json, content
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rid,
                source.get("source_id", ""),
                source.get("role", ""),
                source.get("uri", ""),
                source.get("final_uri", ""),
                source.get("title", ""),
                source.get("fetched_at", ""),
                source.get("content_type", ""),
                source.get("sha256", ""),
                source.get("channel", ""),
                json.dumps(source.get("metadata", {}), ensure_ascii=False),
                source.get("content", ""),
            ),
        )
    conn.execute("DELETE FROM violations WHERE run_id = ?", (rid,))
    for index, violation in enumerate(violations):
        if not isinstance(violation, dict):
            continue
        kind = str(violation.get("kind", ""))
        summary = _violation_summary(violation)
        conn.execute(
            "INSERT INTO violations(run_id, idx, kind, summary, data_json) VALUES (?, ?, ?, ?, ?)",
            (rid, index, kind, summary, json.dumps(violation, ensure_ascii=False)),
        )
    conn.commit()
    return rid


def _violation_summary(violation: dict[str, Any]) -> str:
    kind = str(violation.get("kind", ""))
    if kind == "StrippedUnits":
        return f"{violation.get('claimId', '?')}: stripped units"
    if kind == "LawInflatedAs1P":
        return f"{violation.get('claimId', '?')}: Law inflated as 1P"
    if kind == "UnmarkedBoxShift":
        return (
            f"{violation.get('fromId', '?')}→{violation.get('toId', '?')}: "
            f"{violation.get('fromBox', '?')}→{violation.get('toBox', '?')}"
        )
    if kind == "UnfundedLiability":
        return f"{violation.get('position', '?')}: unfunded liability"
    if kind == "BrokenReference":
        return f"step {violation.get('stepIndex', '?')}: missing {violation.get('refId', '?')}"
    return kind


def get_run(conn: sqlite3.Connection, run_id: str) -> Optional[dict[str, Any]]:
    row = conn.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
    if row is None:
        return None
    data = dict(row)
    for key, target in (
        ("payload_json", "payload"),
        ("report_json", "report"),
        ("meta_json", "meta"),
        ("declared_specs_json", "declared_specs"),
        ("trace_specs_json", "trace_specs"),
    ):
        try:
            data[target] = json.loads(data.get(key) or "null")
        except json.JSONDecodeError:
            data[target] = None
    return data


def update_run_user_report(conn: sqlite3.Connection, run_id: str, user_report_md: str) -> None:
    conn.execute(
        "UPDATE runs SET user_report_md = ?, updated_at = ? WHERE run_id = ?",
        (user_report_md, utc_now_iso(), run_id),
    )
    conn.commit()


def list_runs(conn: sqlite3.Connection, limit: int = 50) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT r.run_id, r.created_at, r.updated_at, r.topic, r.route, r.risk_score,
               r.total_claims, r.valid_claims, r.unfunded_count, r.box_shift_count,
               r.stripped_count, r.law_inflated_count, r.broken_reference_count,
               r.model, r.provider, r.prompt_version, r.learning_version, r.status,
               (SELECT COUNT(*) FROM feedback f WHERE f.run_id = r.run_id) AS feedback_count
        FROM runs r ORDER BY r.created_at DESC LIMIT ?
        """,
        (limit,),
    ).fetchall()
    return [dict(r) for r in rows]


def get_sources(conn: sqlite3.Connection, run_id: str) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT * FROM sources WHERE run_id = ? ORDER BY source_id", (run_id,)).fetchall()
    result: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        try:
            item["metadata"] = json.loads(item.get("metadata_json") or "{}")
        except json.JSONDecodeError:
            item["metadata"] = {}
        result.append(item)
    return result


def get_violations(conn: sqlite3.Connection, run_id: str) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT * FROM violations WHERE run_id = ? ORDER BY idx", (run_id,)).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        try:
            item["data"] = json.loads(item.get("data_json") or "{}")
        except json.JSONDecodeError:
            item["data"] = {}
        result.append(item)
    return result


def add_feedback(
    conn: sqlite3.Connection,
    *,
    run_id: str,
    target: str,
    verdict: str,
    note: str = "",
    context: dict[str, Any] | None = None,
    corrected_payload: dict[str, Any] | None = None,
    source: str = "cli",
    created_at: Optional[str] = None,
) -> int:
    cursor = conn.execute(
        """
        INSERT INTO feedback (
            run_id, target, verdict, note, context_json, corrected_payload_json,
            source, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            run_id,
            target,
            verdict,
            note or "",
            json.dumps(context or {}, ensure_ascii=False),
            json.dumps(corrected_payload, ensure_ascii=False) if corrected_payload is not None else None,
            source,
            created_at or utc_now_iso(),
        ),
    )
    conn.commit()
    return int(cursor.lastrowid)


def _decode_feedback(row: sqlite3.Row) -> dict[str, Any]:
    item = dict(row)
    for key, target in (("context_json", "context"), ("corrected_payload_json", "corrected_payload")):
        try:
            item[target] = json.loads(item.get(key) or "null")
        except json.JSONDecodeError:
            item[target] = None
    return item


def list_feedback(
    conn: sqlite3.Connection,
    *,
    run_id: Optional[str] = None,
    limit: int = 200,
) -> list[dict[str, Any]]:
    if run_id:
        rows = conn.execute(
            "SELECT * FROM feedback WHERE run_id = ? ORDER BY id ASC LIMIT ?", (run_id, limit)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM feedback ORDER BY id ASC LIMIT ?", (limit,)).fetchall()
    return [_decode_feedback(row) for row in rows]


def latest_feedback_id(conn: sqlite3.Connection) -> int:
    row = conn.execute("SELECT COALESCE(MAX(id), 0) AS n FROM feedback").fetchone()
    return int(row["n"]) if row else 0


def get_active_lesson_version(conn: sqlite3.Connection) -> Optional[dict[str, Any]]:
    row = conn.execute("SELECT * FROM lesson_versions WHERE status = 'active' ORDER BY version DESC LIMIT 1").fetchone()
    if row is None:
        return None
    return _decode_lesson_version(row)


def _decode_lesson_version(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    try:
        data["lessons"] = json.loads(data.get("lessons_json") or "[]")
    except json.JSONDecodeError:
        data["lessons"] = []
    try:
        data["source_feedback_ids"] = json.loads(data.get("source_feedback_ids_json") or "[]")
    except json.JSONDecodeError:
        data["source_feedback_ids"] = []
    return data


def list_lesson_versions(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT * FROM lesson_versions ORDER BY version DESC").fetchall()
    return [_decode_lesson_version(row) for row in rows]


def create_lesson_version(
    conn: sqlite3.Connection,
    *,
    lessons: list[dict[str, Any]],
    feedback_upto: int,
    feedback_ids: Sequence[int],
    prompt_version: str,
    model: str,
    summary: str = "",
) -> int:
    row = conn.execute("SELECT COALESCE(MAX(version), 0) AS n FROM lesson_versions").fetchone()
    next_version = int(row["n"]) + 1 if row else 1
    conn.execute("UPDATE lesson_versions SET status = 'superseded' WHERE status = 'active'")
    conn.execute(
        """
        INSERT INTO lesson_versions (
            version, created_at, status, prompt_version, model, feedback_upto,
            source_feedback_ids_json, lessons_json, summary
        ) VALUES (?, ?, 'active', ?, ?, ?, ?, ?, ?)
        """,
        (
            next_version,
            utc_now_iso(),
            prompt_version,
            model,
            int(feedback_upto),
            json.dumps(list(feedback_ids)),
            json.dumps(lessons, ensure_ascii=False),
            summary,
        ),
    )
    conn.commit()
    return next_version


def rollback_learning(conn: sqlite3.Connection) -> Optional[int]:
    active = conn.execute("SELECT version FROM lesson_versions WHERE status = 'active' ORDER BY version DESC LIMIT 1").fetchone()
    if active is None:
        return None
    current = int(active["version"])
    previous = conn.execute(
        "SELECT version FROM lesson_versions WHERE version < ? AND status IN ('superseded', 'rolled_back') "
        "ORDER BY version DESC LIMIT 1",
        (current,),
    ).fetchone()
    if previous is None:
        return None
    prev_version = int(previous["version"])
    conn.execute("UPDATE lesson_versions SET status = 'rolled_back' WHERE version = ?", (current,))
    conn.execute("UPDATE lesson_versions SET status = 'active' WHERE version = ?", (prev_version,))
    conn.commit()
    return prev_version


def add_gold_example(
    conn: sqlite3.Connection,
    *,
    run_id: Optional[str],
    feedback_id: Optional[int],
    title: str,
    note: str,
    declared_specs: Sequence[str],
    trace_specs: Sequence[str],
    gold_payload: dict[str, Any],
) -> int:
    from .util import sha256_text

    cursor = conn.execute(
        """
        INSERT INTO gold_examples (
            run_id, feedback_id, title, note, declared_specs_json, trace_specs_json,
            gold_payload_json, payload_sha, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            run_id,
            feedback_id,
            title,
            note,
            json.dumps(list(declared_specs), ensure_ascii=False),
            json.dumps(list(trace_specs), ensure_ascii=False),
            json.dumps(gold_payload, ensure_ascii=False),
            sha256_text(json.dumps(gold_payload, sort_keys=True, ensure_ascii=False)),
            utc_now_iso(),
        ),
    )
    conn.commit()
    return int(cursor.lastrowid)


def list_gold_examples(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT * FROM gold_examples ORDER BY id ASC").fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["declared_specs"] = json.loads(item.get("declared_specs_json") or "[]")
        item["trace_specs"] = json.loads(item.get("trace_specs_json") or "[]")
        item["gold_payload"] = json.loads(item.get("gold_payload_json") or "{}")
        result.append(item)
    return result


def save_eval_result(
    conn: sqlite3.Connection,
    *,
    lesson_version: Optional[int],
    gold_id: int,
    score: float,
    detail: dict[str, Any],
) -> int:
    cursor = conn.execute(
        "INSERT INTO eval_results(created_at, lesson_version, gold_id, score, detail_json) VALUES (?, ?, ?, ?, ?)",
        (utc_now_iso(), lesson_version, gold_id, float(score), json.dumps(detail, ensure_ascii=False)),
    )
    conn.commit()
    return int(cursor.lastrowid)


def export_ranked_csv(conn: sqlite3.Connection, output_path: Path | str) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = conn.execute(
        """
        SELECT r.run_id, r.created_at, r.topic, r.route, r.risk_score,
               r.unfunded_count, r.box_shift_count, r.stripped_count,
               r.law_inflated_count, r.broken_reference_count,
               r.valid_claims, r.total_claims,
               (SELECT COUNT(*) FROM feedback f WHERE f.run_id = r.run_id) AS feedback_count,
               r.model, r.prompt_version
        FROM runs r
        ORDER BY r.risk_score DESC, r.unfunded_count DESC, r.box_shift_count DESC, r.created_at DESC
        """
    ).fetchall()
    headers = [
        "run_id",
        "created_at",
        "topic",
        "route",
        "risk_score",
        "unfunded_count",
        "box_shift_count",
        "stripped_count",
        "law_inflated_count",
        "broken_reference_count",
        "valid_claims",
        "total_claims",
        "feedback_count",
        "model",
        "prompt_version",
    ]
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        for row in rows:
            writer.writerow([row[header] if header in row.keys() else "" for header in headers])
    return path
