from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from pathlib import Path
from typing import Any, Optional

from . import __version__
from .batch import load_batch_items, run_batch
from .config import Settings
from .feedback import FeedbackError, record_feedback
from .kernel import KernelError, kernel_ready, run_audit_payload, run_contract, run_coord_payload
from .learning import consolidate_feedback, lesson_preview
from .llm import LLMError, llm_description, make_llm
from .models import PayloadValidationError, parse_payload
from .pipeline import (
    ExtractionError,
    PipelineError,
    evaluate_gold_examples,
    run_audit,
)
from .report_brief import build_report_brief
from .reporting import (
    extract_direct_links,
    generate_public_report_from_brief,
    generate_public_report as write_public_report,
    validate_public_report,
)
from .storage import (
    connect,
    export_ranked_csv,
    get_active_lesson_version,
    get_run,
    get_sources,
    list_feedback,
    list_lesson_versions,
    list_runs,
    rollback_learning,
    update_run_user_report,
)
from .suite import (
    SuiteError,
    load_manifest,
    run_suite,
    select_kernel_ids,
    write_suite_outputs,
)
from .story_scope import (
    StoryScopeError,
    load_story_scope,
    validate_story_scope,
    write_story_scope_bundle,
)
from .util import read_json, write_json


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:
            pass


def add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--db", type=Path, help="SQLite database path (default: <project>/var/do_kernel.sqlite3)")
    parser.add_argument("--outputs", type=Path, help="Directory for run artifacts (default: <project>/outputs)")


def add_llm_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--model", help="Override the LLM model name")
    parser.add_argument("--base-url", help="Override the OpenAI-compatible API base URL")


def load_settings(args: argparse.Namespace) -> Settings:
    settings = Settings.load()
    changes: dict[str, Any] = {}
    if getattr(args, "db", None):
        changes["db_path"] = Path(args.db)
    if getattr(args, "outputs", None):
        changes["outputs_dir"] = Path(args.outputs)
    if getattr(args, "model", None):
        changes["llm_model"] = args.model
    if getattr(args, "base_url", None):
        changes["llm_base_url"] = args.base_url
    return settings.with_overrides(**changes) if changes else settings


def make_client_or_none(settings: Settings, *, no_llm: bool = False):
    if no_llm:
        return None
    try:
        return make_llm(settings)
    except LLMError:
        return None


def _connect(settings: Settings):
    return connect(settings.db_path)


def _print_run_summary(result) -> None:
    report = result.report
    print(f"Run: {result.run_id}")
    print(f"Topic: {result.payload.topic}")
    print(f"Route: {report.get('routedMode', '?')}")
    print(
        "Risk score: {risk} | claims {valid}/{total} | unfunded {unfunded} | "
        "box shifts {shifts} | stripped units {stripped} | law inflation {law} | broken refs {refs}".format(
            risk=report.get("riskScore", "?"),
            valid=report.get("validClaims", "?"),
            total=report.get("totalClaims", "?"),
            unfunded=report.get("unfundedCount", "?"),
            shifts=report.get("boxShiftCount", "?"),
            stripped=report.get("strippedCount", "?"),
            law=report.get("lawInflatedCount", "?"),
            refs=report.get("brokenReferenceCount", "?"),
        )
    )
    print(f"Sources: {', '.join(s.source_id for s in result.sources) or '(none)'}")
    print(f"Artifacts: {result.artifacts_dir}")
    warnings = ((result.meta.get("evidence") or {}).get("warnings") or [])
    if warnings:
        print(f"Evidence warnings: {len(warnings)} (see ledger)")
    learning = result.meta.get("learning") or {}
    if learning.get("learning_version") is not None:
        print(f"Learning version used: {learning.get('learning_version')}")
    public = result.meta.get("public_report") or {}
    if result.user_report_md:
        print("Public report: generated")
    elif public.get("error"):
        print(f"Public report: FAILED — {public.get('error')}")
    elif public.get("skipped"):
        print("Public report: skipped")


def cmd_init(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    conn.close()
    ready, why = kernel_ready(settings)
    print(f"Project root: {settings.project_root}")
    print(f"Database: {settings.db_path}")
    print(f"Outputs: {settings.outputs_dir}")
    print(f"Kernel file: {settings.kernel_file}")
    print(f"Lean executable: {settings.lean_bin or '(not found)'}")
    print(f"Lean kernel ready: {'yes' if ready else 'NO — ' + why}")
    print(f"LLM configured: {'yes' if settings.llm_configured() else 'no'}")
    if settings.llm_configured():
        print(f"LLM: {llm_description(settings)}")
    else:
        print(settings.llm_env_hint())
    print(f"Search provider: {settings.search_provider}")
    return 0 if ready else 2


def cmd_audit(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    payload_override = None
    if args.payload:
        try:
            payload_override = read_json(Path(args.payload))
        except Exception as exc:
            print(f"Error: could not read payload {args.payload}: {exc}", file=sys.stderr)
            return 1
    llm = None
    if not settings.llm_configured():
        if payload_override is None:
            print("Error: " + settings.llm_env_hint(), file=sys.stderr)
            return 1
    else:
        try:
            llm = make_llm(settings)
        except LLMError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
    result = run_audit(
        conn,
        settings,
        llm=llm,
        declared_specs=[args.declared] if args.declared else None,
        trace_specs=args.trace or None,
        auto_trace=args.auto_trace,
        declared_only=args.declared_only,
        topic_hint=args.topic,
        payload_override=payload_override,
        queries=args.query or None,
    )
    if args.quiet:
        _print_run_summary(result)
    elif args.internal:
        _print_run_summary(result)
        print()
        print(result.ledger_md)
    else:
        if result.user_report_md:
            print(result.user_report_md)
            for issue in result.user_report_issues:
                print(f"Report warning: {issue}", file=sys.stderr)
            print(f"Saved run {result.run_id}; artifacts: {result.artifacts_dir}", file=sys.stderr)
        else:
            print(
                "No public report was generated. Provide a working LLM and run again, "
                "or use --internal to see the audit ledger.",
                file=sys.stderr,
            )
            conn.close()
            return 2
    conn.close()
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    try:
        data = read_json(Path(args.payload))
        payload = parse_payload(data)
        report = run_audit_payload(settings, payload.to_lean_dict())
    except (PayloadValidationError, KernelError, OSError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.output:
        write_json(Path(args.output), report)
    return 0


def cmd_contract(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    try:
        data = read_json(Path(args.contract))
        report = run_contract(settings, data)
    except (KernelError, OSError, json.JSONDecodeError, KernelError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def cmd_coord(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    try:
        data = read_json(Path(args.payload))
    except Exception as exc:
        print(f"Error: could not read payload {args.payload}: {exc}", file=sys.stderr)
        return 1
    try:
        payload = parse_payload(data)
        if payload.coordination is None:
            raise PayloadValidationError("payload has no coordination section")
        report = run_coord_payload(settings, payload.to_lean_dict())
    except (PayloadValidationError, KernelError, OSError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.output:
        write_json(Path(args.output), report)
    return 0


def cmd_suite(args: argparse.Namespace) -> int:
    settings = load_settings(args)

    if args.list_manifest:
        conflicts = [
            flag
            for flag, present in (
                ("--payload", bool(args.payload)),
                ("--kernel", bool(args.kernels)),
                ("--all", bool(args.all)),
                ("--out-dir", bool(args.out_dir)),
                ("--no-briefs", bool(args.no_briefs)),
            )
            if present
        ]
        if conflicts:
            print(
                "Error: --list cannot be combined with " + ", ".join(conflicts) + ".",
                file=sys.stderr,
            )
            return 1
        try:
            manifest = load_manifest(settings)
        except SuiteError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return 0

    if args.all and args.kernels:
        print(
            "Error: --kernel and --all are mutually exclusive; provide one or neither.",
            file=sys.stderr,
        )
        return 1
    if not args.payload:
        print("Error: provide --payload FILE (or use suite --list).", file=sys.stderr)
        return 1

    try:
        manifest = load_manifest(settings)
        selected = select_kernel_ids(manifest, args.kernels if args.kernels else None)
    except SuiteError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    try:
        data = read_json(Path(args.payload))
    except Exception as exc:
        print(f"Error: could not read payload {args.payload}: {exc}", file=sys.stderr)
        return 1

    try:
        payload = parse_payload(data)
        if payload.coordination is None:
            raise PayloadValidationError("payload has no coordination section")
        suite_result = run_suite(
            settings,
            payload,
            kernel_ids=selected,
            case_label=args.payload,
            manifest=manifest,
        )
        if args.out_dir:
            write_suite_outputs(
                settings,
                payload,
                suite_result,
                manifest,
                args.out_dir,
                case_label=args.payload,
                write_briefs=not args.no_briefs,
            )
    except (SuiteError, PayloadValidationError, KernelError, OSError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not args.quiet:
        output = suite_result["kernels"][0] if len(suite_result["kernels"]) == 1 else suite_result
        print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


def _read_source_records(path: str) -> list[dict[str, Any]]:
    """Load a source-map JSON file in either list or wrapper-object form."""
    data = read_json(Path(path))
    if isinstance(data, list):
        return [row for row in data if isinstance(row, dict)]
    if isinstance(data, dict):
        for key in ("sources", "items", "records"):
            rows = data.get(key)
            if isinstance(rows, list):
                return [row for row in rows if isinstance(row, dict)]
        return [data]
    raise ValueError("sources file must contain a JSON list or object")


def cmd_brief(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    try:
        payload = parse_payload(read_json(Path(args.payload)))
        if payload.coordination is None:
            raise PayloadValidationError("payload has no coordination section")
        payload_dict = payload.to_lean_dict()
        core_report = (
            read_json(Path(args.core_report))
            if args.core_report
            else run_audit_payload(settings, payload_dict)
        )
        coord_report = (
            read_json(Path(args.coord_report))
            if args.coord_report
            else run_coord_payload(settings, payload_dict)
        )
        sources = _read_source_records(args.sources) if args.sources else None
        brief = build_report_brief(
            payload=payload,
            core_report=core_report,
            coord_report=coord_report,
            sources=sources,
            title_hint=args.title or "",
        )
    except (OSError, ValueError, json.JSONDecodeError, PayloadValidationError, KernelError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(brief, encoding="utf-8")
    if not args.quiet:
        print(brief)
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    rows = list_runs(conn, limit=args.limit)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif not rows:
        print("No runs stored yet.")
    else:
        for row in rows:
            print(
                "{run_id}  {created}  {route:<8} risk={risk:<3} "
                "claims={valid}/{total} fb={fb}  {topic}".format(
                    run_id=row.get("run_id"),
                    created=(row.get("created_at") or "")[:19],
                    route=row.get("route"),
                    risk=row.get("risk_score"),
                    valid=row.get("valid_claims"),
                    total=row.get("total_claims"),
                    fb=row.get("feedback_count", 0),
                    topic=(row.get("topic") or "")[:80],
                )
            )
    conn.close()
    return 0


def _print_feedback_rows(rows: list[dict[str, Any]]) -> None:
    for row in rows:
        print(
            "#{id} {created} {verdict} {target} on {run} :: {note}".format(
                id=row.get("id"),
                created=(row.get("created_at") or "")[:19],
                verdict=row.get("verdict"),
                target=row.get("target"),
                run=row.get("run_id"),
                note=(row.get("note") or "")[:160],
            )
        )


def cmd_show(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    run = get_run(conn, args.run_id)
    if run is None:
        print(f"Error: run not found: {args.run_id}", file=sys.stderr)
        conn.close()
        return 1
    sources = get_sources(conn, args.run_id)
    feedback = list_feedback(conn, run_id=args.run_id)
    if args.json:
        print(json.dumps({"run": run, "sources": sources, "feedback": feedback}, ensure_ascii=False, indent=2))
    elif args.internal:
        print(f"Run: {run['run_id']}")
        print(f"Created: {run.get('created_at')}")
        print(f"Topic: {run.get('topic')}")
        print(f"Route: {run.get('route')} | risk {run.get('risk_score')}")
        print(f"Feedback records: {len(feedback)}")
        print()
        print(run.get("ledger_md") or "(no ledger)")
    else:
        public = run.get("user_report_md")
        if not public:
            print(
                f"No public report is stored for run {run.get('run_id')}. "
                f"Generate one with `python -m do_kernel report --run {run.get('run_id')}` "
                "or use --internal for the audit ledger.",
                file=sys.stderr,
            )
            conn.close()
            return 1
        print(public)
        public_meta = (run.get("meta") or {}).get("public_report") or {}
        for issue in public_meta.get("issues") or []:
            print(f"Report warning: {issue}", file=sys.stderr)
    conn.close()
    return 0


def _source_links_for_run(conn, run_id: str) -> list[dict[str, Any]]:
    links: list[dict[str, Any]] = []
    for source in get_sources(conn, run_id):
        url = source.get("final_uri") or source.get("uri")
        if not url:
            continue
        links.append(
            {
                "source_id": source.get("source_id"),
                "title": source.get("title"),
                "url": url,
                "role": source.get("role"),
            }
        )
    return links


def _dedupe_links(links: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    result: list[dict[str, Any]] = []
    for link in links:
        url = str(link.get("url") or "").strip()
        if not url or url in seen:
            continue
        seen.add(url)
        result.append(link)
    return result


def cmd_report(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    if args.primary and args.brief:
        print("Error: provide either --brief or --primary, not both.", file=sys.stderr)
        return 1
    if not args.primary and not args.run_id and not args.brief:
        print("Error: provide --brief FILE, --primary FILE, --run RUN_ID, or a combination.", file=sys.stderr)
        return 1
    if not settings.llm_configured():
        print("Error: report writing needs an LLM. " + settings.llm_env_hint(), file=sys.stderr)
        return 1
    try:
        llm = make_llm(settings)
    except LLMError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    conn = _connect(settings)
    try:
        run = None
        source_links: list[dict[str, Any]] = []
        primary_md: Optional[str] = None
        brief_md: Optional[str] = None
        if args.primary:
            try:
                primary_md = Path(args.primary).read_text(encoding="utf-8-sig")
            except Exception as exc:
                print(f"Error: could not read primary document {args.primary}: {exc}", file=sys.stderr)
                return 1
            source_links.extend(extract_direct_links(primary_md))
        if args.brief:
            try:
                brief_md = Path(args.brief).read_text(encoding="utf-8-sig")
            except Exception as exc:
                print(f"Error: could not read report brief {args.brief}: {exc}", file=sys.stderr)
                return 1
            if not brief_md.strip():
                print("Error: the report brief is empty.", file=sys.stderr)
                return 1
            source_links.extend(extract_direct_links(brief_md))
        if args.run_id:
            run = get_run(conn, args.run_id)
            if run is None:
                print(f"Error: run not found: {args.run_id}", file=sys.stderr)
                return 1
            source_links.extend(_source_links_for_run(conn, args.run_id))
            if primary_md is None and brief_md is None:
                primary_md = run.get("ledger_md") or ""
        if not primary_md and not brief_md:
            print("Error: the primary document is empty.", file=sys.stderr)
            return 1
        if brief_md is not None:
            result = generate_public_report_from_brief(
                brief_md,
                llm=llm,
                title_hint=args.title,
                source_links=_dedupe_links(source_links),
            )
        else:
            result = write_public_report(
                primary_md or "",
                llm=llm,
                title_hint=args.title,
                source_links=_dedupe_links(source_links),
            )
        if args.out:
            out = Path(args.out)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(result.markdown, encoding="utf-8")
        if args.run_id and not args.no_save:
            update_run_user_report(conn, args.run_id, result.markdown)
            artifact = settings.outputs_dir / args.run_id / "user_report.md"
            artifact.parent.mkdir(parents=True, exist_ok=True)
            artifact.write_text(result.markdown, encoding="utf-8")
        if not args.quiet:
            print(result.markdown)
        for issue in result.issues:
            print(f"Report warning: {issue}", file=sys.stderr)
        if args.run_id and not args.no_save:
            print(f"Attached public report to run {args.run_id}.", file=sys.stderr)
        return 0
    finally:
        conn.close()


def cmd_check_report(args: argparse.Namespace) -> int:
    path = Path(args.file)
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        print(f"Error: could not read report {args.file}: {exc}", file=sys.stderr)
        return 1
    issues = validate_public_report(text)
    if issues:
        print(f"Report check failed for {args.file}:", file=sys.stderr)
        for issue in issues:
            print(f"- {issue}", file=sys.stderr)
        return 1
    print(f"Report check passed for {args.file}.")
    return 0


def cmd_story_scope(args: argparse.Namespace) -> int:
    """Validate a story-scope file, or aggregate case story scopes into an index."""
    if args.file:
        try:
            scope = load_story_scope(args.file)
        except StoryScopeError as exc:
            print(f"Story scope check failed: {exc}", file=sys.stderr)
            return 1
        print(
            f"Story scope OK: {scope.get('case_id')} "
            f"({scope.get('scope')}; kernels={','.join(scope.get('kernels', []))})."
        )
        return 0

    cases_dir = Path(args.cases_dir)
    result = write_story_scope_bundle(
        cases_dir,
        out_json=args.out,
        out_markdown=args.markdown,
        philosophy_repo=args.philosophy_repo,
        kernel_repo_url=args.kernel_repo_url,
    )
    if result["issues"]:
        print("Story scope issues:", file=sys.stderr)
        for issue in result["issues"]:
            print(f"- {issue}", file=sys.stderr)
        return 1 if args.check else 0
    if not args.quiet:
        print(
            f"Story scopes OK: {result['count']} case(s) — "
            f"{', '.join(str(c) for c in result['cases']) or 'none'}."
        )
    return 0


def cmd_feedback_add(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    try:
        result = record_feedback(
            conn,
            run_id=args.run_id,
            target=args.target,
            verdict=args.verdict,
            note=args.note or "",
            corrected_payload_path=args.corrected_payload,
        )
    except FeedbackError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        conn.close()
        return 1
    print(f"Feedback stored: #{result['feedback_id']}")
    if result.get("gold_id"):
        print(f"Gold example stored: #{result['gold_id']}")
    if args.learn:
        llm = None
        if settings.llm_configured():
            try:
                llm = make_llm(settings)
            except LLMError:
                llm = None
        learned = consolidate_feedback(
            conn,
            llm=llm,
            use_llm=bool(llm),
            model_name=settings.llm_model or "",
        )
        if learned.get("version"):
            print(f"Consolidated into learning version {learned['version']} ({len(learned['lessons'])} lessons).")
        for warning in learned.get("warnings", []):
            print(f"Warning: {warning}")
    else:
        print("The next extraction will use un-consolidated feedback automatically.")
        print("Run `python -m do_kernel learn` (or feedback add --learn) to consolidate it into versioned lessons.")
    conn.close()
    return 0


def cmd_feedback_list(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    rows = list_feedback(conn, run_id=args.run_id, limit=args.limit)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif not rows:
        print("No feedback recorded yet.")
    else:
        _print_feedback_rows(rows)
    conn.close()
    return 0


def cmd_learn(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    llm = None
    if not args.no_llm and settings.llm_configured():
        try:
            llm = make_llm(settings)
        except LLMError:
            llm = None
    elif not args.no_llm:
        print("Note: no LLM configured; using the deterministic lesson synthesizer.")
    result = consolidate_feedback(
        conn,
        llm=llm,
        max_lessons=args.max_lessons,
        use_llm=not args.no_llm,
        model_name=settings.llm_model or "",
        dry_run=args.dry_run,
    )
    if not result.get("lessons"):
        print("No actionable lessons found.")
        for warning in result.get("warnings", []):
            print(f"Warning: {warning}")
        conn.close()
        return 0
    print(f"Lessons: {len(result['lessons'])} from {len(result.get('feedback_ids', []))} feedback items")
    if result.get("llm_used"):
        print("Synthesized with the configured LLM.")
    for warning in result.get("warnings", []):
        print(f"Warning: {warning}")
    for lesson in result["lessons"]:
        print(" - " + lesson_preview(lesson))
    if result.get("dry_run"):
        print("Dry run: nothing saved.")
    else:
        print(f"Active learning version: {result.get('version')}")
    conn.close()
    return 0


def cmd_lessons_list(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    active = get_active_lesson_version(conn)
    versions = list_lesson_versions(conn)
    if args.json:
        print(json.dumps({"active": active, "versions": versions}, ensure_ascii=False, indent=2))
    else:
        if active:
            print(f"Active version: {active['version']} ({len(active['lessons'])} lessons)")
            for lesson in active["lessons"]:
                print(" - " + lesson_preview(lesson))
        else:
            print("No active lesson version. Feedback is still injected raw on the next run.")
        if versions:
            print("\nVersion history:")
            for version in versions:
                print(
                    f"  v{version['version']}  {version['status']:<11}  "
                    f"{version.get('created_at')}  {version.get('summary') or ''}"
                )
    conn.close()
    return 0


def cmd_lessons_rollback(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    version = rollback_learning(conn)
    if version is None:
        print("No previous lesson version is available to roll back to.")
        conn.close()
        return 1
    print(f"Rolled back to learning version {version}.")
    conn.close()
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    if not settings.llm_configured():
        print("Error: evaluation re-runs extraction and needs an LLM. " + settings.llm_env_hint(), file=sys.stderr)
        return 1
    conn = _connect(settings)
    try:
        llm = make_llm(settings)
        summary = evaluate_gold_examples(
            conn,
            settings,
            llm,
            limit=args.limit,
            use_current_learning=not args.no_learning,
        )
    except (PipelineError, LLMError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        conn.close()
        return 1
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    conn.close()
    return 0


def cmd_export_csv(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    conn = _connect(settings)
    path = export_ranked_csv(conn, args.out or (settings.project_root / "ec_ranked_audits.csv"))
    print(f"Exported: {path}")
    conn.close()
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    settings = load_settings(args)
    try:
        items = load_batch_items(manifest_path=args.manifest, declared_dir=args.declared_dir)
    except PipelineError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    needs_llm = any(not item.get("payload") for item in items)
    if needs_llm and not settings.llm_configured():
        print("Error: batch extraction needs an LLM for items without --payload. " + settings.llm_env_hint(), file=sys.stderr)
        return 1
    conn = _connect(settings)
    try:
        llm = make_llm(settings) if needs_llm else None
        report = run_batch(
            conn,
            settings,
            llm,
            items,
            default_auto_trace=args.auto_trace,
            default_declared_only=args.declared_only,
            csv_path=Path(args.csv) if args.csv else None,
        )
    except LLMError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        conn.close()
        return 1
    finally:
        conn.close()
    print(
        f"Batch {report['batch_id']}: {report['succeeded']} succeeded, "
        f"{report['failed']} failed. CSV: {report['csv']}"
    )
    if report.get("report_path"):
        print(f"Batch report: {report['report_path']}")
    return 0 if report["succeeded"] else 1


def cmd_serve(args: argparse.Namespace) -> int:
    from .web import serve

    settings = load_settings(args)
    return serve(settings, host=args.host, port=args.port)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="do-kernel",
        description="DO Kernel: Discourse Ontology audits with a Lean 4 formal verifier.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="show paths/config and initialize the database")
    add_common(p)
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("audit", help="audit a declared document against execution traces")
    add_common(p)
    add_llm_options(p)
    p.add_argument("--declared", help="declared document path or URL (the rhetoric)")
    p.add_argument("--trace", action="append", help="execution-trace file or URL; repeatable")
    p.add_argument("--auto-trace", action="store_true", help="generate search queries and auto-fetch evidence")
    p.add_argument("--declared-only", action="store_true", help="audit the declared text without a trace")
    p.add_argument("--query", action="append", help="explicit search query for --auto-trace; repeatable")
    p.add_argument("--topic", help="override the topic label")
    p.add_argument("--payload", help="pre-extracted payload JSON; skips LLM extraction")
    p.add_argument("--quiet", action="store_true", help="print only the internal run summary")
    p.add_argument(
        "--internal",
        action="store_true",
        help="print the internal audit summary and ledger instead of the public report",
    )
    p.set_defaults(func=cmd_audit)

    p = sub.add_parser("verify", help="run the Lean kernel on a payload JSON without storing a run")
    add_common(p)
    p.add_argument("--payload", required=True)
    p.add_argument("--output", help="write the report JSON to this path")
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("contract", help="validate a five-condition SocialContract JSON with Lean")
    add_common(p)
    p.add_argument("--contract", required=True)
    p.set_defaults(func=cmd_contract)

    p = sub.add_parser("coord", help="audit the optional coordination layer of a payload JSON with Lean")
    add_common(p)
    p.add_argument("--payload", required=True)
    p.add_argument("--output", help="write the coordination report JSON to this path")
    p.set_defaults(func=cmd_coord)

    p = sub.add_parser(
        "brief",
        help="build the deterministic internal report brief from a full payload and source map",
    )
    add_common(p)
    p.add_argument("--payload", required=True, help="full AuditPayload JSON including coordination")
    p.add_argument("--sources", help="source-map JSON (a list, or an object with sources/items/records)")
    p.add_argument("--core-report", help="existing verify report JSON; computed with Lean if omitted")
    p.add_argument("--coord-report", help="existing coord report JSON; computed with Lean if omitted")
    p.add_argument("--title", help="optional title hint to include in the brief")
    p.add_argument("--out", help="write the report brief Markdown to this path")
    p.add_argument("--quiet", action="store_true", help="do not print the brief")
    p.set_defaults(func=cmd_brief)

    p = sub.add_parser(
        "suite",
        help="run the pilot kernel suite (holon, promise, contradiction, deyi) on a coordination payload",
    )
    p.add_argument(
        "--list",
        dest="list_manifest",
        action="store_true",
        help="print the suite manifest JSON and exit",
    )
    p.add_argument("--payload", help="full AuditPayload JSON including a coordination section")
    p.add_argument(
        "--kernel",
        dest="kernels",
        action="append",
        metavar="ID",
        help="kernel id to run; repeatable (default: all kernels)",
    )
    p.add_argument("--all", action="store_true", help="run every kernel in the manifest")
    p.add_argument(
        "--out-dir",
        help="write kernel results, manifest snapshot, suite result, gap register, and briefs here",
    )
    p.add_argument("--no-briefs", action="store_true", help="with --out-dir: skip the per-kernel briefs")
    p.add_argument("--quiet", action="store_true", help="print nothing on success")
    p.set_defaults(func=cmd_suite)

    p = sub.add_parser("list", help="list stored audits")
    add_common(p)
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("show", help="show the public report for a stored audit")
    add_common(p)
    p.add_argument("--run", dest="run_id", required=True)
    p.add_argument("--json", action="store_true")
    p.add_argument("--internal", action="store_true", help="show the internal ledger instead of the public report")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser(
        "report",
        help="write a clean public report from a report brief, primary document, or stored run",
    )
    add_common(p)
    add_llm_options(p)
    p.add_argument("--brief", help="approved report brief (Markdown) to render as the public report")
    p.add_argument("--primary", help="internal primary document (Markdown) to turn into a public report")
    p.add_argument("--run", dest="run_id", help="use (or attach the report to) a stored run")
    p.add_argument("--title", help="preferred title for the public report")
    p.add_argument("--out", help="write the public report to this Markdown file")
    p.add_argument("--no-save", action="store_true", help="with --run: generate but do not replace the stored public report")
    p.add_argument("--quiet", action="store_true", help="do not print the report")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser(
        "check-report",
        help="check a public report against the one-title, paragraph-only writing contract",
    )
    p.add_argument("--file", required=True, help="Markdown report to check")
    p.set_defaults(func=cmd_check_report)

    p = sub.add_parser(
        "story-scope",
        help="validate a story-scope file, or aggregate case story scopes into an index",
    )
    p.add_argument("--file", help="validate one story-scope.json file")
    p.add_argument(
        "--cases-dir",
        default="reports/cases",
        help="directory containing case folders with story-scope.json (default: reports/cases)",
    )
    p.add_argument("--out", help="write the aggregated JSON bundle to this path")
    p.add_argument("--markdown", help="write the philosophy-repo-facing index to this path")
    p.add_argument("--philosophy-repo", help="philosophy repo root; checks referenced paths exist")
    p.add_argument(
        "--kernel-repo-url",
        default="https://github.com/ghengisyan/do-kernel",
        help="base URL used for companion links in the Markdown index",
    )
    p.add_argument("--check", action="store_true", help="exit non-zero if any scope has issues")
    p.add_argument("--quiet", action="store_true", help="print nothing on success")
    p.set_defaults(func=cmd_story_scope)

    p = sub.add_parser("feedback", help="record or list human feedback")
    fsub = p.add_subparsers(dest="feedback_command", required=True)
    fp = fsub.add_parser("add", help="record feedback on a run, claim, step, position, or violation")
    add_common(fp)
    fp.add_argument("--run", dest="run_id", required=True)
    fp.add_argument("--target", required=True, help="run | claim:<id> | step:<index> | position:<index> | violation:<index>")
    fp.add_argument("--verdict", required=True, help="confirm | false_positive | false_negative | mislabel | note | correction")
    fp.add_argument("--note", help="reviewer explanation")
    fp.add_argument("--corrected-payload", help="JSON file with a complete corrected payload (also creates a gold example)")
    fp.add_argument("--learn", action="store_true", help="consolidate all feedback into a new lesson version immediately")
    fp.set_defaults(func=cmd_feedback_add)
    fp = fsub.add_parser("list", help="list feedback")
    add_common(fp)
    fp.add_argument("--run", dest="run_id")
    fp.add_argument("--limit", type=int, default=200)
    fp.add_argument("--json", action="store_true")
    fp.set_defaults(func=cmd_feedback_list)

    p = sub.add_parser("learn", help="consolidate feedback into versioned extraction lessons")
    add_common(p)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--no-llm", action="store_true", help="use deterministic lesson synthesis")
    p.add_argument("--max-lessons", type=int, default=12)
    p.set_defaults(func=cmd_learn)

    p = sub.add_parser("lessons", help="list or roll back learning versions")
    lsub = p.add_subparsers(dest="lessons_command", required=True)
    lp = lsub.add_parser("list", help="show the active lessons and version history")
    add_common(lp)
    lp.add_argument("--json", action="store_true")
    lp.set_defaults(func=cmd_lessons_list)
    lp = lsub.add_parser("rollback", help="restore the previous learning version")
    add_common(lp)
    lp.set_defaults(func=cmd_lessons_rollback)

    p = sub.add_parser("eval", help="re-run extraction on human-corrected gold examples and score it")
    add_common(p)
    add_llm_options(p)
    p.add_argument("--limit", type=int)
    p.add_argument("--no-learning", action="store_true")
    p.set_defaults(func=cmd_eval)

    p = sub.add_parser("export-csv", help="export ranked audits to CSV")
    add_common(p)
    p.add_argument("--out", help="CSV output path")
    p.set_defaults(func=cmd_export_csv)

    p = sub.add_parser("batch", help="process multiple declared/trace documents or a manifest")
    add_common(p)
    add_llm_options(p)
    p.add_argument("--manifest", help="JSON list of batch items (declared, traces, auto_trace, ...)")
    p.add_argument("--declared-dir", help="Directory of .txt/.md documents; optional <name>.trace.txt pairs")
    p.add_argument("--auto-trace", action="store_true", help="auto-fetch traces for items that lack one")
    p.add_argument("--declared-only", action="store_true", help="audit declared texts without traces")
    p.add_argument("--csv", help="CSV export path")
    p.set_defaults(func=cmd_batch)

    p = sub.add_parser("serve", help="serve a local review and feedback dashboard")
    add_common(p)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.set_defaults(func=cmd_serve)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    except (PipelineError, KernelError, FeedbackError, LLMError, PayloadValidationError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        if os.environ.get("DO_KERNEL_DEBUG", "").lower() in {"1", "true", "yes"}:
            traceback.print_exc()
        return 1
    except Exception as exc:  # unexpected: still friendly, optionally show traceback
        print(f"Error: {exc}", file=sys.stderr)
        if os.environ.get("DO_KERNEL_DEBUG", "").lower() in {"1", "true", "yes"}:
            traceback.print_exc()
        return 1
