"""Cross-cutting evidence discipline and case hygiene checks.

This module runs over the whole payload and does the things every keyword module relies on:

* source ids are unique and every evidence reference resolves to a declared source;
* verified and high-confidence assertions cite evidence, and directness is labeled;
* no legitimacy/De score, no auto-publish field, no "the kernel proves" phrase, and no
  motive/guilt assertion (the language lint is heuristic and exempts negated contexts);
* Unknowns become case gaps; falsifiers must be concrete rather than "more research";
* timestamps parse and the analysis cutoff is stated.

It never decides whether a source is authentic or a claim true.
"""

from __future__ import annotations

import re
from typing import Any, Iterator

from ..models import Context, parse_timestamp, safe_dict, safe_list
from ..results import ModuleReport
from .common import duplicate_ids, gap_slug

MODULE = "evidence"

_FORBIDDEN_KEYS = {
    "legitimacyscore",
    "legitimatescore",
    "descore",
    "deyiscore",
    "score",
    "scores",
    "verdict",
    "masterverdict",
    "guilt",
    "guilty",
    "motive",
    "motives",
    "intent",
    "intentions",
    "criminalintent",
    "corruptintent",
    "badfaith",
    "autopublish",
    "publish",
    "publishnow",
    "schedulepublish",
    "postto",
    "upload",
    "distribution",
}

_KERNEL_PROVES_RE = re.compile(
    r"\b(?:ec\s+)?kernel\s+(?:proves|proved|demonstrates|establishes|certifies)\b",
    re.IGNORECASE,
)
_SCORE_RE = re.compile(
    r"\b(?:legitimacy|legitimate|de|deyi|de-yi)[\s_-]*(?:score|scores|rating|verdict)\b",
    re.IGNORECASE,
)
_MOTIVE_GUILT_RE = re.compile(
    r"\b(?:guilty|guilt|motive|motives|bad\s+faith|criminal\s+intent|corrupt\s+intent)\b",
    re.IGNORECASE,
)
_NEGATION_RE = re.compile(
    r"\b(?:not|no|never|without|cannot|can't|neither|nor|avoid|avoids|avoiding|reject|rejects|"
    r"rejected|forbidden|prohibited|refuse|refuses|refused|absence|free\s+of|instead\s+of|"
    r"rather\s+than|do\s+not|does\s+not|did\s+not|is\s+not|are\s+not|was\s+not|were\s+not|"
    r"no\s+claim)\b",
    re.IGNORECASE,
)
_VAGUE_FALSIFIER_RE = re.compile(
    r"\b(?:further|more|additional|future)\s+(?:research|study|data|investigation|work)\b|"
    r"\bto\s+be\s+determined\b|\btbd\b|\bneeds?\s+more\s+data\b|\bmore\s+information\s+is\s+needed\b",
    re.IGNORECASE,
)
_VAGUE_FALSIFIER_TRIGGERS = (
    "further research",
    "more research",
    "further study",
    "more study",
    "future work",
    "further investigation",
    "additional research",
    "more data",
    "to be determined",
    "tbd",
)


def _child(path: str, key: str) -> str:
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
        return f"{path}.{key}"
    return f"{path}[{key!r}]"


def _subject(owner: dict[str, Any], path: str) -> str:
    if isinstance(owner.get("id"), (str, int)):
        return str(owner["id"])
    return path


def _iter_dicts(value: Any, path: str = "$") -> Iterator[tuple[str, dict[str, Any]]]:
    if isinstance(value, dict):
        yield path, value
        for key, child in value.items():
            yield from _iter_dicts(child, _child(path, key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _iter_dicts(item, f"{path}[{index}]")


def _iter_strings(value: Any, path: str = "$", parent: dict[str, Any] | None = None) -> Iterator[tuple[str, str, dict[str, Any] | None]]:
    if isinstance(value, dict):
        for key, child in value.items():
            yield from _iter_strings(child, _child(path, key), value)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _iter_strings(item, f"{path}[{index}]", parent)
    elif isinstance(value, str):
        yield path, value, parent


def _is_negated(text: str, start: int) -> bool:
    # A wide window so a negation introducing a colon list ("It does not claim: a, b, ..., or
    # that the kernel establishes ...") still covers later items. Only sentence boundaries
    # reset the window; semicolons/colons inside a list do not.
    window = text[max(0, start - 200):start]
    for stop in (". ", ".\n", "\n", " | "):
        pos = window.rfind(stop)
        if pos != -1:
            window = window[pos + len(stop):]
    return _NEGATION_RE.search(window) is not None


def _strings(value: Any) -> list[str]:
    return [v for v in safe_list(value) if isinstance(v, str) and v.strip()]


def check_evidence(ctx: Context, report: ModuleReport) -> None:
    payload = ctx.payload
    as_of = ctx.as_of_date()

    # ---- case cutoff / source metadata ------------------------------------------------------
    case = safe_dict(payload.get("case"))
    as_of_raw = case.get("asOf")
    if parse_timestamp(as_of_raw) is None:
        report.error(
            "InvalidTimestamp",
            "case",
            "$.case.asOf",
            f"asOf {as_of_raw!r} is not an ISO date or datetime.",
        )

    for sid, indices in duplicate_ids(ctx.sources).items():
        report.error(
            "DuplicateId",
            sid,
            f"$.sources[{indices[0]}].id",
            f"source id {sid!r} appears {len(indices)} times (indices {indices}).",
        )

    for index, source in enumerate(ctx.sources):
        sid = str(source.get("id"))
        accessed = source.get("accessed")
        if accessed is not None and parse_timestamp(accessed) is None:
            report.error(
                "InvalidTimestamp",
                sid,
                f"$.sources[{index}].accessed",
                f"accessed {accessed!r} is not an ISO date or datetime.",
            )

    if ctx.sources and not any(s.get("direct") is True for s in ctx.sources):
        report.warning(
            "NoDirectSource",
            "sources",
            "$.sources",
            "no source is marked direct (direct: true); the case rests on secondary material only.",
        )

    # ---- forbidden fields -----------------------------------------------------------------
    for path, node in _iter_dicts(payload):
        for key in node:
            normalized = re.sub(r"[^a-z0-9]", "", str(key).lower())
            if normalized in _FORBIDDEN_KEYS:
                report.error(
                    "ForbiddenField",
                    path,
                    f"{_child(path, str(key))}",
                    (
                        f"forbidden field {key!r}: the kernel does not produce or accept a legitimacy "
                        "score, De score, verdict, motive/guilt field, or auto-publish control."
                    ),
                )

    # ---- evidence references and status discipline ----------------------------------------
    for path, node in _iter_dicts(payload):
        subject = _subject(node, path)
        for key in ("evidence", "criterionEvidence"):
            if key not in node or not isinstance(node[key], list):
                continue
            for index, token in enumerate(node[key]):
                if not isinstance(token, str):
                    continue
                token_path = f"{_child(path, key)}[{index}]"
                normalized = token.strip().lower()
                if normalized in {"unknown", "unknowns", "n/a", "na", "none"}:
                    report.error(
                        "UnknownEvidenceToken",
                        subject,
                        token_path,
                        (
                            f"evidence token {token!r} is not a source id; use status='unknown' with an "
                            "empty evidence list instead of an Unknown token."
                        ),
                    )
                elif token.strip() not in ctx.source_ids:
                    report.error(
                        "DanglingEvidenceRef",
                        subject,
                        token_path,
                        f"evidence reference {token!r} does not match any declared source id {sorted(ctx.source_ids)}.",
                    )

        evidence = _strings(node.get("evidence"))
        status = node.get("status")
        confidence = node.get("confidence")

        if status == "verified" and not evidence:
            report.error(
                "VerifiedWithoutEvidence",
                subject,
                _child(path, "evidence"),
                "an assertion is recorded as verified but cites no source.",
            )
        if status == "reported" and not evidence:
            report.error(
                "ReportedWithoutEvidence",
                subject,
                _child(path, "evidence"),
                (
                    "an assertion is recorded as reported but cites no source; name the report or "
                    "reproduced document it rests on."
                ),
            )
        if confidence == "high" and not evidence:
            report.error(
                "HighConfidenceWithoutEvidence",
                subject,
                _child(path, "evidence"),
                "an assertion is recorded as high-confidence but cites no source.",
            )
        if status == "alleged" and not evidence:
            report.warning(
                "AllegedWithoutEvidence",
                subject,
                _child(path, "evidence"),
                "an assertion is recorded as alleged but cites no source; record where the allegation comes from.",
            )
        if (status == "verified" or (confidence == "high" and status != "reported")) and evidence:
            resolved = [ctx.source_by_id[t] for t in evidence if t in ctx.source_by_id]
            if resolved and all(s.get("direct") is False for s in resolved):
                report.warning(
                    "IndirectOnlyEvidence",
                    subject,
                    _child(path, "evidence"),
                    (
                        "all cited sources for a verified/high-confidence assertion are marked "
                        "direct: false; cite a direct source, lower the status/confidence, or use "
                        "status='reported'. (The check is all-or-nothing: one direct source suppresses "
                        "it, and 'direct' is analyst-assigned; see gap EVID-01.)"
                    ),
                )

    # ---- language lint ---------------------------------------------------------------------
    for path, text, owner in _iter_strings(payload):
        for match in _KERNEL_PROVES_RE.finditer(text):
            if not _is_negated(text, match.start()):
                report.error(
                    "KernelProvesPhrase",
                    _subject(owner, path) if owner else path,
                    path,
                    (
                        "the text says the kernel proves/demonstrates something; the kernel checks "
                        "coordination structure and does not prove truth, guilt, or legitimacy."
                    ),
                )
                break
        for match in _SCORE_RE.finditer(text):
            if not _is_negated(text, match.start()):
                report.warning(
                    "ScoreLanguage",
                    _subject(owner, path) if owner else path,
                    path,
                    "the text uses legitimacy/De score language; the kernel assigns no legitimacy or De score.",
                )
                break
        for match in _MOTIVE_GUILT_RE.finditer(text):
            if _is_negated(text, match.start()):
                continue
            owner_status = owner.get("status") if isinstance(owner, dict) else None
            owner_confidence = owner.get("confidence") if isinstance(owner, dict) else None
            if owner_status == "verified" or owner_confidence == "high":
                report.error(
                    "MotiveGuiltAsVerified",
                    _subject(owner, path) if owner else path,
                    path,
                    (
                        "a verified/high-confidence claim uses motive/guilt language; the kernel does "
                        "not establish motive or guilt, and such an assertion must be alleged at most."
                    ),
                )
            else:
                report.warning(
                    "MotiveOrGuiltLanguage",
                    _subject(owner, path) if owner else path,
                    path,
                    (
                        "the text uses motive/guilt language; assert conduct or records, not motive or "
                        "guilt, or mark it clearly as an alleged claim of the source."
                    ),
                )
            break

    # ---- unknowns --------------------------------------------------------------------------
    unknowns = [u for u in safe_list(payload.get("unknowns")) if isinstance(u, dict)]
    for uid, indices in duplicate_ids(unknowns).items():
        report.error(
            "DuplicateId",
            uid,
            f"$.unknowns[{indices[0]}].id",
            f"unknown id {uid!r} appears {len(indices)} times.",
        )
    for index, unknown in enumerate(unknowns):
        uid = str(unknown.get("id")) if unknown.get("id") is not None else f"unknown[{index}]"
        module = str(unknown.get("module") or "case")
        report.add_gap(
            f"CASE-UNK-{gap_slug(uid)}",
            gap=str(unknown.get("question")),
            what_would_fill=str(unknown.get("whatWouldResolve")),
            blocks=(module,),
            gap_type=str(unknown.get("type") or "empirical"),
            module=module,
        )

    # ---- falsifiers ------------------------------------------------------------------------
    falsifiers = [f for f in safe_list(payload.get("falsifiers")) if isinstance(f, dict)]
    for fid, indices in duplicate_ids(falsifiers).items():
        report.error(
            "DuplicateId",
            fid,
            f"$.falsifiers[{indices[0]}].id",
            f"falsifier id {fid!r} appears {len(indices)} times.",
        )
    for index, falsifier in enumerate(falsifiers):
        fid = str(falsifier.get("id")) if falsifier.get("id") is not None else f"falsifier[{index}]"
        test = falsifier.get("test") if isinstance(falsifier.get("test"), str) else ""
        lowered = test.lower()
        vague = any(trigger in lowered for trigger in _VAGUE_FALSIFIER_TRIGGERS) or (
            _VAGUE_FALSIFIER_RE.search(test) is not None
        )
        if vague or len(test.strip()) < 25:
            report.warning(
                "VagueFalsifier",
                fid,
                f"$.falsifiers[{index}].test",
                (
                    "the falsifier test is vague or too short; state a concrete record or observation "
                    "that would show the claim is false."
                ),
            )

    # Event/history cutoff checks live in nested_loop; Unknowns carry no timestamp in 0.1.
