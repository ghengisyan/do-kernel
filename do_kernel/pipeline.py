from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from .config import Settings
from .evaluation import compare_payloads
from .feedback import FeedbackError
from .kernel import KernelError, run_audit_payload
from .learning import build_learning_block
from .llm import LLMClient, LLMError
from .models import (
    AuditPayload,
    PayloadValidationError,
    parse_payload,
)
from .prompts import (
    EXTRACTION_SYSTEM,
    PROMPT_VERSION,
    QUERY_GEN_SYSTEM,
    feedback_context_instructions,
)
from .render import render_ledger
from .reporting import generate_public_report as write_public_report
from .search import SearchError, make_search_client
from .sources import (
    FetchedSource,
    SourceError,
    build_source_blocks,
    check_evidence,
    load_source,
)
from .storage import (
    get_run,
    get_sources,
    list_gold_examples,
    save_eval_result,
    save_run,
    new_run_id,
)
from .util import extract_json, shorten_block, utc_now_iso, write_json


class PipelineError(RuntimeError):
    pass


class ExtractionError(PipelineError):
    pass


@dataclass
class AuditResult:
    run_id: str
    created_at: str
    payload: AuditPayload
    report: dict[str, Any]
    ledger_md: str
    sources: list[FetchedSource]
    artifacts_dir: Path
    meta: dict[str, Any] = field(default_factory=dict)
    user_report_md: Optional[str] = None
    user_report_issues: list[str] = field(default_factory=list)


def _combined_source_text(sources: list[FetchedSource], limit: int = 200_000) -> str:
    text = "\n\n".join(source.content for source in sources)
    return text[:limit]


def _source_record(source: FetchedSource) -> dict[str, Any]:
    record = source.to_record()
    record["content"] = source.content
    return record


def _payload_from_override(value: dict[str, Any] | AuditPayload) -> AuditPayload:
    if isinstance(value, AuditPayload):
        return value
    return parse_payload(value)


def _validate_trace_requirement(
    *,
    payload_override: AuditPayload | None,
    declared_specs: list[str],
    trace_specs: list[str],
    auto_trace: bool,
    declared_only: bool,
) -> None:
    if payload_override is not None:
        if auto_trace:
            raise PipelineError("--auto-trace cannot be combined with a pre-extracted payload")
        return
    if not declared_specs:
        raise PipelineError("A declared document/URL is required unless --payload is supplied")
    if len(declared_specs) != 1:
        raise PipelineError("Exactly one declared source is supported per audit")
    if declared_only:
        if trace_specs or auto_trace:
            raise PipelineError("--declared-only cannot be combined with traces or --auto-trace")
    elif not trace_specs and not auto_trace:
        raise PipelineError(
            "Provide --trace (one or more files/URLs), --auto-trace, or explicitly --declared-only"
        )


def _generate_trace_queries(llm: LLMClient, declared_text: str) -> list[str]:
    user = (
        "Generate evidence-search queries for this declared document. "
        "The declared text follows.\n\n"
        + shorten_block(declared_text, 16000)
    )
    try:
        data = llm.complete_json(QUERY_GEN_SYSTEM, user)
    except LLMError as exc:
        raise PipelineError(f"Could not generate trace search queries: {exc}") from exc
    if isinstance(data, list):
        raw_query_list = data
    elif isinstance(data, dict):
        raw_query_list = data.get("queries", [])
    else:
        raw_query_list = []
    queries: list[str] = []
    if isinstance(raw_query_list, list):
        for item in raw_query_list:
            if isinstance(item, dict):
                item = item.get("query", "")
            text = str(item or "").strip()
            if text and text not in queries:
                queries.append(text)
    if not queries:
        raise PipelineError(
            "The LLM returned no search queries. Supply --query explicitly or use --trace."
        )
    return queries[:3]


def fetch_auto_traces(
    *,
    declared_source: FetchedSource,
    llm: Optional[LLMClient],
    settings: Settings,
    queries: Optional[list[str]] = None,
    start_index: int = 0,
    exclude_urls: Optional[set[str]] = None,
) -> tuple[list[FetchedSource], dict[str, Any]]:
    query_list = list(queries or [])
    search_log: dict[str, Any] = {
        "provider": settings.search_provider,
        "queries": [],
        "fetched": [],
        "errors": [],
    }
    if not query_list:
        if llm is None:
            raise PipelineError("Auto-trace search requires an LLM or explicit --query values")
        query_list = _generate_trace_queries(llm, declared_source.content)
    if not query_list:
        raise PipelineError("No search queries available for auto-trace")

    try:
        client = make_search_client(settings)
    except SearchError as exc:
        raise PipelineError(f"Could not create search client: {exc}") from exc

    excluded = set(exclude_urls or set())
    excluded.add(declared_source.uri)
    excluded.add(declared_source.final_uri)
    candidates: list[tuple[str, str]] = []
    seen_urls: set[str] = set(excluded)
    for query in query_list:
        entry: dict[str, Any] = {"query": query, "results": [], "error": None}
        try:
            results = client.search(query, max_results=settings.auto_trace_max_results)
            entry["results"] = [result.to_dict() for result in results]
            for result in results:
                if result.url not in seen_urls:
                    seen_urls.add(result.url)
                    candidates.append((query, result.url))
        except SearchError as exc:
            entry["error"] = str(exc)
            search_log["errors"].append(f"search '{query}': {exc}")
        search_log["queries"].append(entry)

    traces: list[FetchedSource] = []
    final_seen = set(excluded)
    for query, url in candidates:
        if len(traces) >= settings.auto_trace_max_sources:
            break
        source_id = f"T{start_index + len(traces) + 1}"
        try:
            source = load_source(
                url,
                source_id=source_id,
                role="trace",
                settings=settings,
                channel="auto-search",
            )
            if source.final_uri in final_seen:
                search_log["errors"].append(f"skip duplicate final URL {source.final_uri}")
                continue
            source.metadata["searchQuery"] = query
            traces.append(source)
            final_seen.add(source.final_uri)
            search_log["fetched"].append(
                {"source_id": source_id, "url": url, "title": source.title, "query": query}
            )
        except SourceError as exc:
            search_log["errors"].append(f"fetch {url}: {exc}")
    return traces, search_log


def extract_payload(
    sources: list[FetchedSource],
    llm: LLMClient,
    settings: Settings,
    *,
    learning_text: str = "",
    topic_hint: Optional[str] = None,
    max_attempts: Optional[int] = None,
) -> tuple[AuditPayload, int]:
    if not sources:
        raise PipelineError("No source text available for extraction")
    source_block = build_source_blocks(
        sources,
        max_source_chars=settings.max_source_chars,
        max_total_chars=settings.max_total_chars,
    )
    system = EXTRACTION_SYSTEM
    if learning_text.strip():
        system += (
            "\n\n"
            + feedback_context_instructions()
            + "\n\n## Learning context\n"
            + learning_text.strip()
            + "\n"
        )
    topic_line = f"Topic hint (use this as the topic): {topic_hint}\n\n" if topic_hint else ""
    user = (
        topic_line
        + "Audit the following source packet. Extract claims, inference steps and welfare positions.\n\n"
        + source_block
        + "\n\nReturn ONLY the JSON object described in the system prompt."
    )
    attempts = max(1, max_attempts if max_attempts is not None else settings.extraction_attempts)
    last_error: Optional[Exception] = None
    current_user = user
    for attempt in range(1, attempts + 1):
        try:
            raw = llm.complete(system, current_user, json_mode=True)
            data = extract_json(raw)
            if isinstance(data, dict) and topic_hint and not str(data.get("topic", "")).strip():
                data["topic"] = topic_hint
            payload = parse_payload(data)
            if topic_hint:
                payload.topic = topic_hint.strip()
            return payload, attempt
        except (PayloadValidationError, ValueError) as exc:
            last_error = exc
            if attempt >= attempts:
                break
            previous = raw if "raw" in locals() else ""
            current_user = (
                user
                + "\n\n=== PREVIOUS ATTEMPT (invalid) ===\n"
                + str(previous)[:6000]
                + "\n\n=== VALIDATION ERROR ===\n"
                + str(exc)[:1500]
                + "\n\nReturn a corrected JSON object only. Do not change the source facts."
            )
        except LLMError:
            raise
    raise ExtractionError(
        f"Extraction failed after {attempts} attempt(s): {last_error}"
    )


def _load_declared_and_traces(
    *,
    settings: Settings,
    declared_specs: list[str],
    trace_specs: list[str],
) -> tuple[list[FetchedSource], Optional[FetchedSource], list[FetchedSource]]:
    declared: Optional[FetchedSource] = None
    sources: list[FetchedSource] = []
    traces: list[FetchedSource] = []
    try:
        if declared_specs:
            declared = load_source(
                declared_specs[0],
                source_id="D",
                role="declared",
                settings=settings,
                channel="input",
            )
            sources.append(declared)
        for index, spec in enumerate(trace_specs, start=1):
            trace = load_source(
                spec,
                source_id=f"T{index}",
                role="trace",
                settings=settings,
                channel="input",
            )
            traces.append(trace)
            sources.append(trace)
    except SourceError as exc:
        raise PipelineError(str(exc)) from exc
    return sources, declared, traces


def run_audit(
    conn: sqlite3.Connection,
    settings: Settings,
    *,
    llm: Optional[LLMClient] = None,
    declared_specs: Optional[list[str]] = None,
    trace_specs: Optional[list[str]] = None,
    auto_trace: bool = False,
    declared_only: bool = False,
    topic_hint: Optional[str] = None,
    payload_override: Optional[dict[str, Any] | AuditPayload] = None,
    queries: Optional[list[str]] = None,
    save: bool = True,
    generate_public_report: bool = True,
) -> AuditResult:
    declared_list = list(declared_specs or [])
    trace_list = list(trace_specs or [])
    override = _payload_from_override(payload_override) if payload_override is not None else None
    if override is not None and topic_hint:
        override.topic = topic_hint.strip()
    _validate_trace_requirement(
        payload_override=override,
        declared_specs=declared_list,
        trace_specs=trace_list,
        auto_trace=auto_trace,
        declared_only=declared_only,
    )
    if override is None and llm is None:
        raise PipelineError("An LLM client is required for extraction unless --payload is supplied")

    sources, declared_source, manual_traces = _load_declared_and_traces(
        settings=settings,
        declared_specs=declared_list,
        trace_specs=trace_list,
    )
    search_log: Optional[dict[str, Any]] = None
    auto_trace_sources: list[FetchedSource] = []
    if auto_trace and declared_source is not None:
        auto_trace_sources, search_log = fetch_auto_traces(
            declared_source=declared_source,
            llm=llm,
            settings=settings,
            queries=queries,
            start_index=len(manual_traces),
            exclude_urls={s.uri for s in sources} | {s.final_uri for s in sources},
        )
        sources.extend(auto_trace_sources)

    if override is None and not declared_only and not any(s.role == "trace" for s in sources):
        raise PipelineError(
            "No execution trace sources were obtained. Supply --trace files/URLs, upgrade "
            "the trace search, or explicitly use --declared-only."
        )

    created_at = utc_now_iso()
    run_id = new_run_id(created_at)
    learning_meta: dict[str, Any] = {}
    extraction_attempts = 0
    if override is None:
        assert llm is not None
        learning_text, learning_meta = build_learning_block(
            conn,
            _combined_source_text(sources),
            max_raw_feedback=6,
            max_chars=7000,
        )
        payload, extraction_attempts = extract_payload(
            sources,
            llm,
            settings,
            learning_text=learning_text,
            topic_hint=topic_hint,
        )
    else:
        payload = override

    evidence = check_evidence(payload, sources)
    meta: dict[str, Any] = {
        "provider": settings.llm_provider if llm is not None else None,
        "model": settings.llm_model if llm is not None else None,
        "prompt_version": PROMPT_VERSION,
        "payload_override": override is not None,
        "extraction_attempts": extraction_attempts,
        "declared_only": declared_only,
        "learning": learning_meta,
        "evidence": evidence,
        "search": search_log,
        "source_count": len(sources),
        "source_ids": [s.source_id for s in sources],
        "search_queries": queries or [],
    }
    try:
        report = run_audit_payload(settings, payload.to_lean_dict())
    except KernelError as exc:
        raise PipelineError(str(exc)) from exc

    ledger_md = render_ledger(
        payload,
        report,
        sources,
        run_id=run_id,
        created_at=created_at,
        model=settings.llm_model if llm is not None else None,
        prompt_version=PROMPT_VERSION if override is None else None,
        learning_version=learning_meta.get("learning_version"),
        meta=meta,
    )
    user_report_md: Optional[str] = None
    user_report_issues: list[str] = []
    if generate_public_report and llm is not None and sources:
        source_links = [
            {
                "source_id": source.source_id,
                "title": source.title,
                "url": source.final_uri or source.uri,
                "role": source.role,
            }
            for source in sources
        ]
        try:
            public = write_public_report(
                ledger_md,
                llm=llm,
                source_links=source_links,
            )
            user_report_md = public.markdown
            user_report_issues = list(public.issues)
            meta["public_report"] = {
                "model": public.model,
                "issues": public.issues,
                "attempts": public.attempts,
                "prompt_version": public.prompt_version,
            }
        except Exception as exc:
            meta["public_report"] = {"error": str(exc)}
    else:
        meta["public_report"] = {"skipped": True, "reason": "no LLM or no source documents"}
    artifacts_dir = settings.outputs_dir / run_id
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    payload_full = payload.to_dict(evidence=True)
    write_json(artifacts_dir / "payload.json", payload_full)
    write_json(artifacts_dir / "report.json", report)
    write_json(artifacts_dir / "meta.json", meta)
    write_json(
        artifacts_dir / "sources.json",
        [s.to_record() for s in sources],
    )
    (artifacts_dir / "ledger.md").write_text(ledger_md, encoding="utf-8")
    if user_report_md:
        (artifacts_dir / "user_report.md").write_text(user_report_md, encoding="utf-8")

    if save:
        save_run(
            conn,
            run_id=run_id,
            created_at=created_at,
            topic=payload.topic,
            report=report,
            payload=payload_full,
            ledger_md=ledger_md,
            user_report_md=user_report_md,
            sources=[_source_record(s) for s in sources],
            meta=meta,
            declared_specs=declared_list,
            trace_specs=trace_list,
            model=settings.llm_model if llm is not None else None,
            provider=settings.llm_provider if llm is not None else None,
            prompt_version=PROMPT_VERSION if override is None else None,
            learning_version=learning_meta.get("learning_version"),
        )
    return AuditResult(
        run_id=run_id,
        created_at=created_at,
        payload=payload,
        report=report,
        ledger_md=ledger_md,
        sources=sources,
        artifacts_dir=artifacts_dir,
        meta=meta,
        user_report_md=user_report_md,
        user_report_issues=user_report_issues,
    )


def _source_from_row(row: dict[str, Any]) -> FetchedSource:
    return FetchedSource(
        source_id=str(row.get("source_id", "")),
        role=str(row.get("role", "")),
        uri=str(row.get("uri", "")),
        final_uri=str(row.get("final_uri", "")),
        title=str(row.get("title", "")),
        content=str(row.get("content", "")),
        content_type=str(row.get("content_type", "")),
        fetched_at=str(row.get("fetched_at", "")),
        sha256=str(row.get("sha256", "")),
        channel=str(row.get("channel", "")),
        metadata=row.get("metadata") or {},
    )


def evaluate_gold_examples(
    conn: sqlite3.Connection,
    settings: Settings,
    llm: LLMClient,
    *,
    limit: Optional[int] = None,
    use_current_learning: bool = True,
) -> dict[str, Any]:
    gold_examples = list_gold_examples(conn)
    if limit is not None:
        gold_examples = gold_examples[: max(0, limit)]
    if not gold_examples:
        raise PipelineError("No gold examples found. Submit feedback with --corrected-payload first.")
    results: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for gold in gold_examples:
        gold_id = int(gold["id"])
        run_id = gold.get("run_id")
        if not run_id:
            errors.append({"gold_id": gold_id, "error": "gold example has no linked run"})
            continue
        run = get_run(conn, run_id)
        source_rows = get_sources(conn, run_id)
        if run is None or not source_rows:
            errors.append({"gold_id": gold_id, "error": "source documents not found for linked run"})
            continue
        sources = [_source_from_row(row) for row in source_rows]
        try:
            learning_text = ""
            learning_meta: dict[str, Any] = {"learning_version": 0}
            if use_current_learning:
                learning_text, learning_meta = build_learning_block(conn, _combined_source_text(sources))
            pred, _attempts = extract_payload(
                sources,
                llm,
                settings,
                learning_text=learning_text,
                topic_hint=str(run.get("topic") or ""),
            )
            gold_payload = parse_payload(gold["gold_payload"])
            detail = compare_payloads(pred, gold_payload)
            detail["gold_id"] = gold_id
            detail["run_id"] = run_id
            detail["learning_version"] = learning_meta.get("learning_version")
            save_eval_result(
                conn,
                lesson_version=learning_meta.get("learning_version"),
                gold_id=gold_id,
                score=float(detail["score"]),
                detail=detail,
            )
            results.append(detail)
        except Exception as exc:
            errors.append({"gold_id": gold_id, "error": str(exc)})
    summary = {
        "examples": len(results),
        "errors": errors,
        "mean_score": round(sum(float(r["score"]) for r in results) / len(results), 4) if results else None,
        "results": results,
    }
    return summary
