"""Command-line interface for EC Kernel.

Commands::

    python -m ec_kernel verify --payload PATH [--out FILE] [--format json|text] [--strict]
    python -m ec_kernel brief --payload PATH [--out FILE]
    python -m ec_kernel ledger --payload PATH [--out FILE]
    python -m ec_kernel keywords [--module ID] [--json]
    python -m ec_kernel schema [--print]
    python -m ec_kernel template [--out FILE] [--force]
    python -m ec_kernel version

Exit codes:

* ``verify``: 0 = schema valid and no hard errors (soft warnings allowed unless ``--strict``);
  1 = schema invalid or at least one hard error (or any soft warning with ``--strict``).
* ``brief`` / ``ledger``: 0 = rendered from a schema-valid payload (hard/soft findings are
  included in the brief and do not prevent rendering); 1 = schema invalid (nothing rendered).
* All commands: 2 = usage, unknown module, unreadable payload, invalid JSON, existing --out
  without --force, or write failure.

Nothing is published or uploaded; --out writes only the file you name.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .brief import render_brief, render_ledger
from .keywords import KEYWORDS, KEYWORDS_BY_ID
from .paths import PayloadError, SCHEMA_PATH, TEMPLATE_PATH, load_json, load_payload
from .schema import load_schema
from .verify import verify_payload
from .version import KERNEL_NAME, KERNEL_STATUS, KERNEL_VERSION, SCHEMA_VERSION

_EXIT_OK = 0
_EXIT_FINDINGS = 1
_EXIT_USAGE = 2


def _print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def _write_text(path: str, text: str) -> Path:
    target = Path(path)
    if target.parent and str(target.parent) not in ("", "."):
        target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    return target


def _format_result_text(result: dict[str, Any]) -> str:
    case = result.get("case", {}) if isinstance(result.get("case"), dict) else {}
    counts = result.get("counts", {}) if isinstance(result.get("counts"), dict) else {}
    lines: list[str] = []
    lines.append(f"{KERNEL_NAME} {KERNEL_VERSION} ({KERNEL_STATUS}) — structural check only")
    if result.get("payload"):
        lines.append(f"Payload: {result['payload']}")
    lines.append(f"Case: {case.get('id', '—')} — {case.get('title', '—')} (as of {case.get('asOf', '—')})")
    lines.append(f"Schema valid: {result.get('schemaValid')}")
    lines.append(f"Structural status: {result.get('structuralStatus')}")
    lines.append(
        f"Hard errors: {counts.get('hardErrors', 0)} | Soft warnings: {counts.get('softWarnings', 0)} | "
        f"Gaps: {counts.get('gaps', 0)} ({counts.get('staticGaps', 0)} static + {counts.get('caseGaps', 0)} case)"
    )
    lines.append(
        f"Holons: {counts.get('holons', 0)} | Events: {counts.get('boundaryEvents', 0)} | Closures: {counts.get('closures', 0)} | "
        f"Descents: {counts.get('descents', 0)} | Open cycles: {counts.get('openCycles', 0)} | "
        f"Dormant: {counts.get('dormantCycles', 0)} | Mode steps: {counts.get('modeSteps', 0)} "
        f"(load-bearing unsourced: {counts.get('loadBearingStepsUnsourced', 0)})"
    )
    hard = result.get("hardErrors", [])
    soft = result.get("softWarnings", [])
    if hard:
        lines.append("")
        lines.append(f"HARD ERRORS ({len(hard)})")
        for finding in hard:
            lines.append(
                f"  - [{finding.get('code')}] {finding.get('module')} · {finding.get('subject')} · {finding.get('path')}"
            )
            lines.append(f"      {finding.get('detail')}")
    if soft:
        lines.append("")
        lines.append(f"SOFT WARNINGS ({len(soft)})")
        for finding in soft:
            lines.append(
                f"  - [{finding.get('code')}] {finding.get('module')} · {finding.get('subject')} · {finding.get('path')}"
            )
            lines.append(f"      {finding.get('detail')}")
    case_gaps = [g for g in result.get("gapRegister", []) if g.get("source") == "case"]
    if case_gaps:
        lines.append("")
        lines.append(f"CASE GAPS ({len(case_gaps)})")
        for gap in case_gaps:
            lines.append(f"  - [{gap.get('id')}] {gap.get('module')}: {gap.get('gap')}")
    lines.append("")
    lines.append(
        "No legitimacy score, no De score, no composite verdict, no auto-publish. "
        "The gap register lists what this pass cannot establish."
    )
    return "\n".join(lines)


def _load_and_verify(payload_path: str) -> tuple[dict[str, Any], dict[str, Any]]:
    payload = load_payload(payload_path)
    result = verify_payload(payload, payload_label=payload_path)
    return payload, result


def _cmd_verify(args: argparse.Namespace) -> int:
    try:
        payload, result = _load_and_verify(args.payload)
    except PayloadError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return _EXIT_USAGE

    if args.out:
        try:
            target = _write_text(args.out, json.dumps(result, indent=2, ensure_ascii=False))
        except OSError as exc:
            print(f"error: cannot write {args.out}: {exc}", file=sys.stderr)
            return _EXIT_USAGE
        print(f"wrote result: {target}", file=sys.stderr)

    if args.format == "json":
        _print_json(result)
    else:
        print(_format_result_text(result))

    if not result.get("schemaValid"):
        return _EXIT_FINDINGS
    if result.get("counts", {}).get("hardErrors", 0):
        return _EXIT_FINDINGS
    if args.strict and result.get("counts", {}).get("softWarnings", 0):
        return _EXIT_FINDINGS
    return _EXIT_OK


def _cmd_render(kind: str, args: argparse.Namespace) -> int:
    try:
        payload, result = _load_and_verify(args.payload)
    except PayloadError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return _EXIT_USAGE

    if not result.get("schemaValid"):
        print(
            f"error: payload failed schema validation ({len(result.get('hardErrors', []))} schema issue(s)); "
            "run `verify` to see them. No brief/ledger was rendered.",
            file=sys.stderr,
        )
        return _EXIT_FINDINGS

    markdown = render_brief(payload, result) if kind == "brief" else render_ledger(payload, result)
    if args.out:
        try:
            target = _write_text(args.out, markdown)
        except OSError as exc:
            print(f"error: cannot write {args.out}: {exc}", file=sys.stderr)
            return _EXIT_USAGE
        print(f"wrote {kind}: {target}", file=sys.stderr)
    else:
        print(markdown)
    return _EXIT_OK


def _cmd_keywords(args: argparse.Namespace) -> int:
    entries = KEYWORDS
    if args.module:
        entry = KEYWORDS_BY_ID.get(args.module)
        if entry is None:
            print(
                f"error: unknown keyword module {args.module!r}; choose from {[e['id'] for e in KEYWORDS]}",
                file=sys.stderr,
            )
            return _EXIT_USAGE
        entries = (entry,)
    if args.json:
        _print_json(list(entries))
        return _EXIT_OK
    for entry in entries:
        print(f"{entry['id']} — {entry['name']} ({entry['chinese']})")
        print(f"  question: {entry['question']}")
        if args.module:
            print(f"  definition: {entry['definition']}")
            print(f"  hard checks ({len(entry['hard_codes'])}): {', '.join(entry['hard_codes'])}")
            print(f"  soft checks ({len(entry['soft_codes'])}): {', '.join(entry['soft_codes'])}")
            print(f"  static gaps: {', '.join(entry['gap_ids'])}")
            print("  failure patterns:")
            for pattern in entry["failure_patterns"]:
                print(f"    - {pattern}")
        print()
    return _EXIT_OK


def _cmd_schema(args: argparse.Namespace) -> int:
    if args.print:
        _print_json(load_schema())
    else:
        print(SCHEMA_PATH)
    return _EXIT_OK


def _cmd_template(args: argparse.Namespace) -> int:
    template = load_json(TEMPLATE_PATH, what="template payload")
    text = json.dumps(template, indent=2, ensure_ascii=False)
    if args.out:
        target = Path(args.out)
        if target.exists() and not args.force:
            print(
                f"error: {target} already exists; pass --force to overwrite (or choose a new path).",
                file=sys.stderr,
            )
            return _EXIT_USAGE
        try:
            _write_text(str(target), text)
        except OSError as exc:
            print(f"error: cannot write {target}: {exc}", file=sys.stderr)
            return _EXIT_USAGE
        print(f"wrote template: {target}")
    else:
        print(text)
    return _EXIT_OK


def _cmd_version(_args: argparse.Namespace) -> int:
    print(f"{KERNEL_NAME} {KERNEL_VERSION} ({KERNEL_STATUS}); schema {SCHEMA_VERSION}")
    return _EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ec_kernel",
        description=(
            "EC Kernel alpha: check the coordination structure of an Evolutionary Cybernetics case "
            "payload (nested async f-cycles, pin mu, stability gradient, core-periphery, De-Yi loop, "
            "macrosystemic consensus). Structural checks only; no truth, motive, guilt, or legitimacy "
            "verdict; no auto-publish."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    verify = sub.add_parser("verify", help="validate a payload and run all structural checks")
    verify.add_argument("--payload", required=True, help="path to the case payload JSON")
    verify.add_argument("--out", help="also write the result JSON to this path")
    verify.add_argument("--format", choices=("json", "text"), default="json", help="stdout format (default: json)")
    verify.add_argument("--strict", action="store_true", help="exit 1 on soft warnings as well as hard errors")
    verify.set_defaults(func=_cmd_verify)

    brief = sub.add_parser("brief", help="render the internal Markdown brief (not a public essay)")
    brief.add_argument("--payload", required=True, help="path to the case payload JSON")
    brief.add_argument("--out", help="write the brief Markdown to this path instead of stdout")
    brief.set_defaults(func=lambda args: _cmd_render("brief", args))

    ledger = sub.add_parser("ledger", help="render the internal Markdown claim ledger")
    ledger.add_argument("--payload", required=True, help="path to the case payload JSON")
    ledger.add_argument("--out", help="write the ledger Markdown to this path instead of stdout")
    ledger.set_defaults(func=lambda args: _cmd_render("ledger", args))

    keywords = sub.add_parser("keywords", help="list the six keyword modules and evidence discipline")
    keywords.add_argument("--module", help="show full detail for one module id")
    keywords.add_argument("--json", action="store_true", help="print the registry as JSON")
    keywords.set_defaults(func=_cmd_keywords)

    schema = sub.add_parser("schema", help="print the schema path (or the schema JSON with --print)")
    schema.add_argument("--print", action="store_true", help="print the schema JSON")
    schema.set_defaults(func=_cmd_schema)

    template = sub.add_parser("template", help="print the template payload or copy it to a path")
    template.add_argument("--out", help="write the template payload to this path")
    template.add_argument("--force", action="store_true", help="overwrite --out if it exists")
    template.set_defaults(func=_cmd_template)

    version = sub.add_parser("version", help="print kernel and schema version")
    version.set_defaults(func=_cmd_version)

    return parser


def main(argv: list[str] | None = None) -> int:
    # The payloads and briefs carry Chinese terms (牝牡, 央化, 现实, ...). Prefer UTF-8 on
    # stdout/stderr so output is stable across Windows code pages and captured logs.
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):  # pragma: no cover - stream-dependent
                pass
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
