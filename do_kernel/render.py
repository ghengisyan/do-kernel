from __future__ import annotations

from typing import Any, Optional

from .models import AuditPayload
from .sources import FetchedSource
from .util import md_cell, normalize_ws, preview


def _box_label(world: str, posture: str) -> str:
    return {
        ("OneWorld", "Law"): "1L / Immanent Law",
        ("TwoWorlds", "Law"): "2L / Transcendent Ground",
        ("OneWorld", "Pattern"): "1P / Survival Pattern",
        ("TwoWorlds", "Pattern"): "2P / Mythopoetic Periphery",
    }.get((world, posture), f"{world}/{posture}")


def _violations_for_claim(report: dict[str, Any]) -> dict[str, list[str]]:
    flags: dict[str, list[str]] = {}
    for violation in report.get("violations", []) or []:
        if not isinstance(violation, dict):
            continue
        kind = violation.get("kind")
        if kind in {"StrippedUnits", "LawInflatedAs1P"}:
            claim_id = str(violation.get("claimId", ""))
            flags.setdefault(claim_id, []).append(str(kind))
    return flags


def _sources_table(sources: list[FetchedSource]) -> list[str]:
    if not sources:
        return ["No source documents were attached to this run."]
    lines = [
        "| ID | Role | Title | URI | Type | Chars |",
        "|---|---|---|---|---|---:|",
    ]
    for source in sources:
        lines.append(
            "| {id} | {role} | {title} | {uri} | {ctype} | {chars} |".format(
                id=md_cell(source.source_id, 20),
                role=md_cell(source.role, 20),
                title=md_cell(source.title, 100),
                uri=md_cell(source.final_uri, 180),
                ctype=md_cell(source.content_type, 50),
                chars=len(source.content),
            )
        )
    return lines


def _kernel_questions(report: dict[str, Any]) -> list[str]:
    questions: list[str] = []
    for violation in report.get("violations", []) or []:
        if not isinstance(violation, dict):
            continue
        kind = violation.get("kind")
        if kind == "StrippedUnits":
            questions.append(
                f"What concrete unit, boundary, or survival problem was erased to make "
                f"claim `{violation.get('claimId', '?')}` look universal?"
            )
        elif kind == "LawInflatedAs1P":
            questions.append(
                f"What is the real failure rate behind the 100% claim "
                f"`{violation.get('claimId', '?')}`, and who absorbs it when the claim fails?"
            )
        elif kind == "UnmarkedBoxShift":
            questions.append(
                f"How does `{violation.get('premiseId', violation.get('fromId', '?'))}` "
                f"({violation.get('fromBox', '?')}) become "
                f"`{violation.get('conclusionId', violation.get('toId', '?'))}` "
                f"({violation.get('toBox', '?')}) through "
                f"the unmarked connective '{violation.get('connective', '')}'?"
            )
        elif kind == "UnfundedLiability":
            questions.append(
                f"If the bet behind '{violation.get('positionName', violation.get('position', '?'))}' fails, who actually pays — "
                f"{violation.get('upsideCapturer', '?')} or {violation.get('lossAbsorber', '?')} — "
                "and what enforceable mechanism makes that transfer real?"
            )
        elif kind == "BrokenReference":
            questions.append(
                f"What claim is actually behind step {violation.get('stepIndex', '?')} "
                f"referencing missing id `{violation.get('missingId', violation.get('refId', '?'))}`?"
            )
    return questions


def render_ledger(
    payload: AuditPayload,
    report: dict[str, Any],
    sources: list[FetchedSource],
    *,
    run_id: str,
    created_at: str,
    model: Optional[str] = None,
    prompt_version: Optional[str] = None,
    learning_version: Optional[int] = None,
    meta: Optional[dict[str, Any]] = None,
) -> str:
    meta = meta or {}
    violations = [v for v in report.get("violations", []) or [] if isinstance(v, dict)]
    claim_flags = _violations_for_claim(report)
    lines: list[str] = []
    lines.append(f"# DO Kernel Ledger — {payload.topic}")
    lines.append("")
    lines.append(f"- **Run:** `{run_id}`")
    lines.append(f"- **Created:** {created_at}")
    route = str(report.get("routedMode", "unknown"))
    if route == "f6_Now":
        lines.append("- **Route:** `f6_Now` — halted for axis/underwriter review")
    elif route == "f4_Then":
        lines.append("- **Route:** `f4_Then` — formally cleared by the kernel")
    else:
        lines.append(f"- **Route:** `{route}`")
    lines.append(f"- **Risk score:** {report.get('riskScore', '?')}")
    lines.append(
        f"- **Claims:** {report.get('validClaims', '?')} valid / "
        f"{report.get('totalClaims', '?')} total"
    )
    lines.append(
        f"- **Violations:** {len(violations)} "
        f"(unfunded {report.get('unfundedCount', '?')}, "
        f"box shifts {report.get('boxShiftCount', '?')}, "
        f"stripped units {report.get('strippedCount', '?')}, "
        f"law inflation {report.get('lawInflatedCount', '?')}, "
        f"broken references {report.get('brokenReferenceCount', '?')})"
    )
    if model or prompt_version or learning_version is not None:
        parts = []
        if model:
            parts.append(f"model `{model}`")
        if prompt_version:
            parts.append(f"prompt `{prompt_version}`")
        if learning_version is not None:
            parts.append(f"learning version `{learning_version}`")
        lines.append("- **Extraction:** " + ", ".join(parts))
    lines.append("")
    lines.append("> The kernel checks internal consistency of the extracted tags and "
                 "accounting fields. It does not prove that the tags faithfully describe "
                 "the source text; that is why human feedback is part of the loop.")
    if meta.get("declared_only"):
        lines.append(">")
        lines.append("> **Declared-only run:** no execution trace was ingested. Treat the "
                     "`actual1PMechanism` fields and loss-absorber assignments as unverified.")
    lines.append("")

    lines.append("## Source documents")
    lines.extend(_sources_table(sources))
    lines.append("")

    lines.append("## Claims and registers")
    lines.append("| ID | Actor | Claim | Register | Conf. | Units | Kernel flag |")
    lines.append("|---|---|---|---|---:|---|---|")
    for claim in payload.claims:
        flag = "; ".join(claim_flags.get(claim.id, [])) or "clear"
        lines.append(
            "| {id} | {actor} | {text} | {reg} | {conf} | {units} | {flag} |".format(
                id=md_cell(claim.id, 30),
                actor=md_cell(claim.actor, 60),
                text=md_cell(claim.text, 180),
                reg=_box_label(claim.world, claim.posture),
                conf=claim.confidence,
                units=md_cell("; ".join(claim.units) if claim.units else "— (empty)", 140),
                flag=md_cell(flag, 100),
            )
        )
    lines.append("")

    lines.append("## Inference steps")
    if payload.steps:
        lines.append("| Step | Premise | Conclusion | Connective | Explicit weave? |")
        lines.append("|---:|---|---|---|---|")
        shift_pairs = {
            (
                str(v.get("premiseId", v.get("fromId"))),
                str(v.get("conclusionId", v.get("toId"))),
            )
            for v in violations
            if v.get("kind") == "UnmarkedBoxShift"
        }
        broken_steps = {
            int(v.get("stepIndex"))
            for v in violations
            if v.get("kind") == "BrokenReference" and isinstance(v.get("stepIndex"), int)
        }
        for index, step in enumerate(payload.steps):
            note = ""
            if (step.premise_id, step.conclusion_id) in shift_pairs:
                note = " ⚠ unmarked shift"
            if index in broken_steps:
                note += " ⚠ broken reference"
            lines.append(
                f"| {index} | {md_cell(step.premise_id, 30)} | {md_cell(step.conclusion_id, 30)} | "
                f"{md_cell(step.connective, 60)}{note} | {'yes' if step.is_explicit_weave else 'no'} |"
            )
    else:
        lines.append("_No inference steps were extracted._")
    lines.append("")

    lines.append("## Welfare positions (declared vs. actual)")
    if payload.positions:
        lines.append(
            "| Position | Declared promise | Actual 1P mechanism | Upside capturer | Loss absorber | Funded? |"
        )
        lines.append("|---|---|---|---|---|---|")
        for position in payload.positions:
            lines.append(
                "| {name} | {promise} | {actual} | {upside} | {loss} | {funded} |".format(
                    name=md_cell(position.position_name, 70),
                    promise=md_cell(position.declared_promise, 140),
                    actual=md_cell(position.actual_mechanism, 160),
                    upside=md_cell(position.upside_capturer, 70),
                    loss=md_cell(position.loss_absorber, 70),
                    funded="yes" if position.has_funded_underwriter else "NO",
                )
            )
    else:
        lines.append("_No welfare positions were extracted._")
    lines.append("")

    lines.append("## Kernel violations")
    if violations:
        for index, violation in enumerate(violations):
            kind = violation.get("kind", "Unknown")
            if kind == "StrippedUnits":
                detail = (
                    f"Claim `{violation.get('claimId', '?')}` ({violation.get('actor', '?')}): "
                    f"{violation.get('detail', '')}"
                )
            elif kind == "LawInflatedAs1P":
                detail = (
                    f"Claim `{violation.get('claimId', '?')}` ({violation.get('actor', '?')}) "
                    "claims 1P/Pattern status but asserts 100% Law-like confidence."
                )
            elif kind == "UnmarkedBoxShift":
                detail = (
                    f"`{violation.get('premiseId', violation.get('fromId', '?'))}` "
                    f"({violation.get('fromBox', '?')}) → "
                    f"`{violation.get('conclusionId', violation.get('toId', '?'))}` "
                    f"({violation.get('toBox', '?')}) via "
                    f"'{violation.get('connective', '')}'."
                )
            elif kind == "UnfundedLiability":
                reasons = violation.get("reasons")
                reason_text = (
                    ", ".join(str(r) for r in reasons)
                    if isinstance(reasons, list) and reasons
                    else "no funded underwriter"
                )
                detail = (
                    f"Position `{violation.get('positionName', violation.get('position', '?'))}`: upside captured by "
                    f"`{violation.get('upsideCapturer', '?')}`, loss absorbed by "
                    f"`{violation.get('lossAbsorber', '?')}`; issue(s): {reason_text}."
                )
            elif kind == "BrokenReference":
                detail = (
                    f"Step {violation.get('stepIndex', '?')} refers to missing claim "
                    f"`{violation.get('missingId', violation.get('refId', '?'))}`."
                )
            else:
                detail = str(violation)
            lines.append(f"{index + 1}. **{kind}** — {detail}")
    else:
        lines.append("No kernel violations were reported.")
    lines.append("")

    evidence_lines: list[str] = []
    for claim in payload.claims:
        if claim.quote or claim.source_id:
            evidence_lines.append(
                f"- **{claim.id}** [{claim.source_id or '?'}]: "
                + (f"“{normalize_ws(claim.quote)}”" if claim.quote else "_(no quote)_")
                + (
                    f" — EN: “{normalize_ws(claim.quote_translation)}”"
                    if claim.quote_translation
                    else ""
                )
            )
    for index, position in enumerate(payload.positions):
        if position.quote or position.source_id:
            evidence_lines.append(
                f"- **position:{index}** [{position.source_id or '?'}]: "
                + (f"“{normalize_ws(position.quote)}”" if position.quote else "_(no quote)_")
                + (
                    f" — EN: “{normalize_ws(position.quote_translation)}”"
                    if position.quote_translation
                    else ""
                )
            )
    lines.append("## Evidence anchors")
    if evidence_lines:
        lines.extend(evidence_lines)
    else:
        lines.append("_No source-linked quotes were supplied._")
    evidence = meta.get("evidence") if isinstance(meta.get("evidence"), dict) else {}
    warnings = evidence.get("warnings") if isinstance(evidence.get("warnings"), list) else []
    if warnings:
        lines.append("")
        lines.append("### Evidence warnings")
        for warning in warnings[:50]:
            if isinstance(warning, dict):
                lines.append(
                    f"- `{warning.get('target', '?')}` ({warning.get('kind', '?')}): "
                    f"{preview(str(warning.get('detail', '')), 400)}"
                )
    lines.append("")

    lines.append("## Questions the kernel surfaces")
    questions = _kernel_questions(report)
    if questions:
        for index, question in enumerate(questions, start=1):
            lines.append(f"{index}. {question}")
    else:
        lines.append(
            "No violation-generated questions. This is only formal clearance: check whether "
            "the 1L/2L/1P labels and evidence anchors themselves are right."
        )
    lines.append("")

    lines.append("## Feedback loop")
    lines.append("Record a correction so the next extraction can use it:")
    lines.append("")
    lines.append("```powershell")
    lines.append(
        f'python -m do_kernel feedback add --run {run_id} --target claim:C1 '
        '--verdict false_positive --note "why this flag is wrong"'
    )
    lines.append("```")
    lines.append("")
    lines.append(
        "Optional consolidation into versioned lessons: `python -m do_kernel learn`. "
        "Rollback: `python -m do_kernel lessons rollback`."
    )
    return "\n".join(lines) + "\n"
