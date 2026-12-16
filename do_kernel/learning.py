from __future__ import annotations

import json
from typing import Any, Optional

from .feedback import VERDICTS
from .prompts import LESSON_SYNTHESIS_SYSTEM, PROMPT_VERSION
from .storage import (
    create_lesson_version,
    get_active_lesson_version,
    latest_feedback_id,
    list_feedback,
)
from .util import text_similarity, utc_now_iso

LESSON_KINDS = {"classification", "units", "box_shift", "underwriter", "steps", "evidence", "general"}


def _feedback_target_text(feedback: dict[str, Any]) -> str:
    context = feedback.get("context") or {}
    target = context.get("target") or {}
    item = context.get("item")
    kind = str(target.get("kind", "?"))
    if kind == "violation" and isinstance(item, dict):
        return "violation: " + str(item.get("kind", "?"))
    if kind == "claim" and isinstance(item, dict):
        return f"claim {item.get('id', '?')}: {item.get('text', '')}"
    if kind == "position" and isinstance(item, dict):
        return f"position: {item.get('positionName', '?')}"
    if kind == "step" and isinstance(item, dict):
        return f"step: {item.get('premiseId', '?')}->{item.get('conclusionId', '?')}"
    return kind


def format_feedback_for_prompt(feedback: dict[str, Any], max_note: int = 900) -> str:
    context = feedback.get("context") or {}
    summary = context.get("summary") or {}
    note = (feedback.get("note") or "").strip()
    if len(note) > max_note:
        note = note[: max_note - 1].rstrip() + "…"
    parts = [
        f"#{feedback.get('id')}",
        f"verdict={feedback.get('verdict')}",
        f"target={_feedback_target_text(feedback)}",
        f"topic={summary.get('topic', '?')}",
    ]
    if note:
        parts.append(f"reviewer_note={note!r}")
    if feedback.get("corrected_payload") is not None:
        parts.append("full corrected payload stored as a gold example")
    return "; ".join(parts)


def _feedback_context_blob(feedback: dict[str, Any]) -> str:
    context = feedback.get("context") or {}
    return " ".join(
        str(part)
        for part in (
            context.get("summary", {}).get("topic", ""),
            _feedback_target_text(feedback),
            feedback.get("note", ""),
        )
    )


def build_learning_block(
    conn,
    document_text: str = "",
    *,
    max_raw_feedback: int = 6,
    max_chars: int = 7000,
) -> tuple[str, dict[str, Any]]:
    active = get_active_lesson_version(conn)
    lesson_version = int(active["version"]) if active else 0
    lessons = active["lessons"] if active else []
    learned_feedback_ids = {int(i) for i in (active.get("source_feedback_ids") or [])} if active else set()

    lesson_lines: list[str] = []
    if lessons:
        ranked_lessons = sorted(
            enumerate(lessons),
            key=lambda pair: (
                -text_similarity(str(pair[1].get("text", "")), document_text),
                pair[0],
            ),
        )
        lesson_lines.append(f"## Consolidated lessons (version {lesson_version})")
        for _index, lesson in ranked_lessons:
            kind = lesson.get("kind", "general")
            text = str(lesson.get("text", "")).strip()
            if text:
                lesson_lines.append(f"- [{kind}] {text}")

    raw_rows = [
        row
        for row in list_feedback(conn, limit=5000)
        if int(row["id"]) not in learned_feedback_ids
        and row.get("verdict") in VERDICTS
        and row.get("verdict") != "confirm"
    ]
    raw_rows.sort(
        key=lambda row: (-text_similarity(_feedback_context_blob(row), document_text), -int(row["id"]))
    )
    chosen = raw_rows[:max_raw_feedback]
    raw_lines: list[str] = []
    if chosen:
        raw_lines.append("## Recent human feedback (not yet consolidated)")
        for row in sorted(chosen, key=lambda r: int(r["id"])):
            raw_lines.append("- " + format_feedback_for_prompt(row))

    blocks = ["\n".join(lesson_lines), "\n".join(raw_lines)]
    text = "\n\n".join(block for block in blocks if block)
    if len(text) > max_chars:
        text = text[:max_chars].rstrip() + "\n\n[LEARNING CONTEXT TRUNCATED]"
    return text, {
        "learning_version": lesson_version,
        "lesson_count": len(lessons),
        "raw_feedback_ids": sorted(int(row["id"]) for row in chosen),
        "raw_feedback_total_available": len(raw_rows),
        "chars": len(text),
    }


def _deterministic_lessons(feedback_rows: list[dict[str, Any]], max_lessons: int) -> list[dict[str, Any]]:
    lessons: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in feedback_rows:
        verdict = str(row.get("verdict", ""))
        note = " ".join((row.get("note") or "").split())
        topic = (row.get("context") or {}).get("summary", {}).get("topic", "a previous audit")
        target = _feedback_target_text(row)
        if verdict == "confirm" and not note:
            continue
        if verdict == "false_positive":
            text = (
                f"A reviewer marked a prior finding ({target}) on '{topic}' as a false positive. "
                "Before emitting a similar flag, check it against the rubric and supporting evidence. "
                f"{('Reviewer note: ' + note) if note else 'Do not repeat the over-trigger.'}"
            )
            kind = "general"
        elif verdict == "false_negative":
            text = (
                f"A reviewer said a prior audit missed an issue. Look explicitly for it on future runs. "
                f"{('Reviewer note: ' + note) if note else ''}"
            )
            kind = "evidence"
        elif verdict == "mislabel":
            text = (
                f"A reviewer flagged a register/classification error ({target}) on '{topic}'. "
                "Re-check the quadrant and confidence tags against the source before emitting them. "
                f"{('Reviewer note: ' + note) if note else ''}"
            )
            kind = "classification"
        elif verdict == "correction":
            text = (
                f"Use the human-corrected payload for '{topic}' as calibration for extraction "
                "strictness and field completeness. "
                f"{('Reviewer note: ' + note) if note else ''}"
            )
            kind = "general"
        else:
            if not note:
                continue
            text = f"Apply this reviewer note from an earlier audit: {note}"
            kind = "general"
        text = " ".join(text.split()).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        lessons.append(
            {
                "kind": kind,
                "text": text,
                "feedback_ids": [int(row["id"])],
            }
        )
        if len(lessons) >= max_lessons:
            break
    return lessons


def _clean_lessons(
    raw: Any,
    known_feedback_ids: set[int],
    max_lessons: int,
) -> list[dict[str, Any]]:
    if isinstance(raw, dict):
        raw = raw.get("lessons", [])
    if not isinstance(raw, list):
        return []
    cleaned: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw:
        if not isinstance(item, dict):
            continue
        text = " ".join(str(item.get("text", "")).split()).strip()
        kind = str(item.get("kind", "general")).strip().lower()
        if kind not in LESSON_KINDS:
            kind = "general"
        if not text or text in seen:
            continue
        ids: list[int] = []
        raw_ids = item.get("feedback_ids", item.get("feedbackIds", []))
        if isinstance(raw_ids, list):
            for value in raw_ids:
                try:
                    number = int(value)
                except (TypeError, ValueError):
                    continue
                if number in known_feedback_ids:
                    ids.append(number)
        seen.add(text)
        cleaned.append({"kind": kind, "text": text, "feedback_ids": sorted(set(ids))})
        if len(cleaned) >= max_lessons:
            break
    return cleaned


def synthesize_lessons(
    conn,
    llm=None,
    *,
    max_lessons: int = 12,
    use_llm: bool = True,
    model_name: str = "",
) -> dict[str, Any]:
    feedback_rows = list_feedback(conn, limit=5000)
    if not feedback_rows:
        return {
            "lessons": [],
            "feedback_ids": [],
            "feedback_upto": latest_feedback_id(conn),
            "llm_used": False,
            "warnings": ["No feedback yet; nothing to learn."],
            "model": model_name,
        }
    # Keep only the most recent feedback in a bounded LLM prompt, but retain the full set
    # for deterministic fallback and for the feedback_upto watermark.
    max_for_prompt = 120
    chosen = feedback_rows[-max_for_prompt:]
    known_ids = {int(row["id"]) for row in feedback_rows}
    active = get_active_lesson_version(conn)
    existing_lessons = active["lessons"] if active else []
    feedback_upto = max(int(row["id"]) for row in chosen)
    feedback_ids = sorted(known_ids)
    warnings: list[str] = []
    lessons: list[dict[str, Any]] = []
    llm_used = False

    if use_llm and llm is not None:
        payload = []
        for row in chosen:
            payload.append(
                {
                    "id": int(row["id"]),
                    "verdict": row.get("verdict"),
                    "target": _feedback_target_text(row),
                    "topic": (row.get("context") or {}).get("summary", {}).get("topic", ""),
                    "reviewer_note": (row.get("note") or "")[:1200],
                    "has_corrected_payload": row.get("corrected_payload") is not None,
                }
            )
        user = (
            "Here is the human feedback from previous DO Kernel audits:\n"
            + json.dumps(payload, ensure_ascii=False, indent=2)
            + "\n\nCurrent active lessons (preserve/refine useful ones):\n"
            + json.dumps(existing_lessons, ensure_ascii=False, indent=2)
            + f"\n\nReturn at most {max_lessons} reusable lessons as JSON."
        )
        try:
            raw = llm.complete_json(LESSON_SYNTHESIS_SYSTEM, user)
            lessons = _clean_lessons(raw, known_ids, max_lessons)
            llm_used = bool(lessons)
            if not lessons:
                warnings.append("LLM returned no usable lessons; using deterministic fallback.")
        except Exception as exc:
            warnings.append(f"LLM lesson synthesis failed; using deterministic fallback: {exc}")

    if not lessons:
        lessons = _clean_lessons(_deterministic_lessons(chosen, max_lessons), known_ids, max_lessons)

    return {
        "lessons": lessons,
        "feedback_ids": sorted({int(i) for lesson in lessons for i in lesson.get("feedback_ids", [])}),
        "feedback_upto": feedback_upto,
        "llm_used": llm_used,
        "warnings": warnings,
        "model": model_name,
    }


def consolidate_feedback(
    conn,
    *,
    llm=None,
    max_lessons: int = 12,
    use_llm: bool = True,
    model_name: str = "",
    dry_run: bool = False,
) -> dict[str, Any]:
    result = synthesize_lessons(
        conn,
        llm=llm,
        max_lessons=max_lessons,
        use_llm=use_llm,
        model_name=model_name,
    )
    if not result["lessons"]:
        return result
    if dry_run:
        result["version"] = None
        result["dry_run"] = True
        return result
    version = create_lesson_version(
        conn,
        lessons=result["lessons"],
        feedback_upto=result["feedback_upto"],
        feedback_ids=result["feedback_ids"],
        prompt_version=PROMPT_VERSION,
        model=model_name,
        summary=f"{len(result['lessons'])} lessons from {len(result['feedback_ids'])} feedback items",
    )
    result["version"] = version
    result["dry_run"] = False
    return result


def lesson_preview(lesson: dict[str, Any]) -> str:
    return f"[{lesson.get('kind', 'general')}] {lesson.get('text', '')}"
