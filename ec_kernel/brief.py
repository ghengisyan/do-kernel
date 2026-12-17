"""Deterministic Markdown rendering: the internal brief and the claim ledger.

These renderers do not call an LLM, do not read a clock, and do not write files themselves.
``brief`` is an internal working document (the analyst/critic reads it); it is not a public
essay and it is not published. ``ledger`` is a compact assertion-and-evidence working ledger.
"""

from __future__ import annotations

from typing import Any, Iterable

from .models import effective_cycle_status, mode_label, safe_dict, safe_list
from .version import KERNEL_NAME, KERNEL_STATUS, KERNEL_VERSION, SCHEMA_VERSION

_INTERNAL_NOTICE = (
    "Internal analysis brief. Deterministic assembly from the submitted payload; not a public "
    "essay and not published. The kernel checks coordination structure and evidence discipline; "
    "it does not establish truth, motive, guilt, or legitimacy. The record wins."
)

_LEDGER_NOTICE = (
    "Internal working ledger. It lists what the payload asserts and which source ids support it; "
    "it is not a verdict and it is not published."
)

_DOES_NOT_CONCLUDE = (
    "That the claims or sources are true, authentic, or complete (see sources; the kernel does not authenticate).",
    "That any person had a particular motive or is guilty of anything; the kernel does not assess motive or guilt.",
    "That an institution is legitimate or illegitimate, or that its De is high or low; the kernel assigns no legitimacy or De score.",
    "That the analyst's holon boundary, level mapping, tempo periods, confidence labels, or entropy labels are the correct frame.",
    "That an open f-cycle snapshot will complete; the kernel records it as an open item, not as a failure.",
    "That a gap in the register has been filled; gaps are the limits of this pass and the agenda for the next one.",
    "That anything is ready to publish; EC Kernel has no publish or distribution path and never auto-publishes.",
)


def _esc(value: Any) -> str:
    if value is None:
        return "—"
    text = str(value).replace("\r", " ").replace("\n", " ").strip()
    text = text.replace("|", "\\|")
    return text or "—"


def _table(headers: Iterable[str], rows: Iterable[Iterable[Any]]) -> str:
    headers = list(headers)
    rows = [list(row) for row in rows]
    lines = [
        "| " + " | ".join(_esc(h) for h in headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        padded = row + ["—"] * (len(headers) - len(row))
        lines.append("| " + " | ".join(_esc(cell) for cell in padded[: len(headers)]) + " |")
    return "\n".join(lines)


def _evidence(items: Any) -> str:
    values = [str(v) for v in safe_list(items) if isinstance(v, str) and v.strip()]
    return ", ".join(values) if values else "—"


def _finding_table(findings: list[dict[str, Any]]) -> str:
    if not findings:
        return "None."
    return _table(
        ("Code", "Module", "Subject", "Path", "Detail"),
        [(f.get("code"), f.get("module"), f.get("subject"), f.get("path"), f.get("detail")) for f in findings],
    )


def _gap_table(gaps: list[dict[str, Any]]) -> str:
    if not gaps:
        return "None."
    return _table(
        ("ID", "Module", "Type", "Source", "Gap", "What would fill it"),
        [
            (g.get("id"), g.get("module"), g.get("type"), g.get("source"), g.get("gap"), g.get("whatWouldFill"))
            for g in gaps
        ],
    )


def _module_finding_counts(result: dict[str, Any]) -> list[tuple[str, int, int]]:
    modules = list(result.get("checksRun") or []) or ["schema"]
    rows: list[tuple[str, int, int]] = []
    for module in modules:
        hard = sum(1 for f in result.get("hardErrors", []) if f.get("module") == module)
        soft = sum(1 for f in result.get("softWarnings", []) if f.get("module") == module)
        rows.append((module, hard, soft))
    return rows


def _mode_history_line(holon: dict[str, Any]) -> str:
    fcycle = safe_dict(holon.get("fCycle"))
    steps = [s for s in safe_list(fcycle.get("modeHistory")) if isinstance(s, dict)]
    parts: list[str] = []
    for step in steps:
        kind = step.get("kind")
        mode = step.get("mode")
        at = step.get("at")
        trigger = step.get("triggerEvent")
        closure = step.get("closureId")
        text = f"{kind} {mode_label(mode)} @ {at}"
        if trigger:
            text += f" [event {trigger}]"
        if closure:
            text += f" [closure {closure}]"
        evidence = [str(e) for e in safe_list(step.get("evidence")) if isinstance(e, str) and e.strip()]
        if evidence:
            text += f" [ev {', '.join(evidence)}]"
        parts.append(text)
    return " → ".join(parts) if parts else "—"


def _holon_table(payload: dict[str, Any]) -> str:
    rows = []
    for holon in safe_list(payload.get("holons")):
        if not isinstance(holon, dict):
            continue
        fcycle = safe_dict(holon.get("fCycle"))
        tempo = safe_dict(holon.get("tempo"))
        closures = [c for c in safe_list(fcycle.get("closures")) if isinstance(c, dict)]
        current = fcycle.get("currentMode")
        is_snapshot = current not in (0, None)
        cycle_status = effective_cycle_status(fcycle, is_open=is_snapshot)
        rows.append(
            (
                holon.get("id"),
                holon.get("name"),
                holon.get("level"),
                holon.get("parent") if holon.get("parent") is not None else "— (root)",
                f"{tempo.get('label', '—')} ({tempo.get('periodHours', '—')} h)",
                mode_label(current),
                fcycle.get("cycleCount"),
                len(closures),
                cycle_status,
            )
        )
    return _table(
        ("Holon", "Name", "Level", "Parent", "Tempo", "Current mode", "Cycles", "Closures", "Cycle status"),
        rows,
    )


def _closure_table(payload: dict[str, Any]) -> str:
    rows = []
    for holon in safe_list(payload.get("holons")):
        if not isinstance(holon, dict):
            continue
        fcycle = safe_dict(holon.get("fCycle"))
        for closure in safe_list(fcycle.get("closures")):
            if not isinstance(closure, dict):
                continue
            learning = safe_dict(closure.get("learning"))
            learning_text = "—"
            if learning:
                learning_text = f"f5: {learning.get('f5', '—')} / f6: {learning.get('f6', '—')} / f7: {learning.get('f7', '—')} / revised: {learning.get('revised', '—')}"
            rows.append(
                (
                    holon.get("id"),
                    closure.get("id"),
                    closure.get("at"),
                    closure.get("kind"),
                    closure.get("residual"),
                    ", ".join(str(m) for m in safe_list(closure.get("modesRun"))),
                    closure.get("claim"),
                    _evidence(closure.get("evidence")),
                    learning_text,
                    _evidence(learning.get("evidence")) if learning else "—",
                )
            )
    if not rows:
        return "None."
    return _table(
        ("Holon", "Closure", "At", "Kind", "Residual", "Modes", "Claim", "Evidence", "Learning (f5/f6/f7/revised)", "Learning evidence"),
        rows,
    )


def _event_table(payload: dict[str, Any]) -> str:
    rows = []
    for event in safe_list(payload.get("boundaryEvents")):
        if not isinstance(event, dict):
            continue
        rows.append(
            (
                event.get("id"),
                event.get("at"),
                f"{event.get('fromHolon') if event.get('fromHolon') is not None else 'external'} → {event.get('toHolon')}",
                event.get("kind"),
                event.get("status"),
                event.get("description"),
                _evidence(event.get("evidence")),
            )
        )
    return _table(("Event", "At", "Ascent", "Kind", "Status", "Description", "Evidence"), rows)


def _pinmu_section(payload: dict[str, Any]) -> str:
    rows = []
    details: list[str] = []
    for entry in safe_list(payload.get("pinMu")):
        if not isinstance(entry, dict):
            continue
        capture = safe_dict(entry.get("capture"))
        rows.append(
            (
                entry.get("id"),
                entry.get("selector"),
                entry.get("selectee"),
                entry.get("direction"),
                entry.get("outcome"),
                _evidence(entry.get("selected")),
                _evidence(entry.get("rejected")),
                _evidence(entry.get("pending")),
                capture.get("status"),
                _evidence(entry.get("evidence")),
            )
        )
        details.append(
            f"- **{_esc(entry.get('id'))}** criterion: {_esc(entry.get('criterion'))} "
            f"(criterion evidence: {_esc(_evidence(entry.get('criterionEvidence')))}). "
            f"Capture note: {_esc(capture.get('note'))}"
        )
    if not rows:
        return "None."
    table = _table(
        ("ID", "Selector (牝)", "Selectee (牡)", "Direction", "Outcome", "Selected", "Rejected", "Pending", "Capture", "Evidence"),
        rows,
    )
    return table + ("\n\n" + "\n".join(details) if details else "")


def _gradient_section(payload: dict[str, Any]) -> str:
    gradient = safe_dict(payload.get("stabilityGradient"))
    arbitration = safe_dict(gradient.get("arbitration"))
    suppression = safe_dict(gradient.get("suppression"))
    lines = [
        f"- **Core selector:** {_esc(gradient.get('coreSelectorHolon'))} — {_esc(gradient.get('coreSelectorName'))} "
        f"(entropy: {_esc(gradient.get('coreEntropy'))})",
        f"- **Gradient direction:** {_esc(gradient.get('gradientDirection'))}",
        f"- **Arbitration (央化):** {_esc(arbitration.get('mechanism'))}",
        f"- **Arbitration mode:** {_esc(arbitration.get('mode'))}; criteria: {_esc(', '.join(str(c) for c in safe_list(arbitration.get('criteria'))))}",
        f"- **Suppression:** {_esc(suppression.get('status'))} — {_esc(suppression.get('note'))}",
        f"- **Module evidence:** {_esc(_evidence(gradient.get('evidence')))}",
    ]
    periphery_rows = [
        (p.get("id"), p.get("name"), p.get("holon"), p.get("entropy"), p.get("variation"), _evidence(p.get("evidence")))
        for p in safe_list(gradient.get("periphery"))
        if isinstance(p, dict)
    ]
    integrated_rows = [
        (i.get("variation"), i.get("into"), i.get("how"), _evidence(i.get("evidence")))
        for i in safe_list(gradient.get("integrated"))
        if isinstance(i, dict)
    ]
    blocks = ["\n".join(lines)]
    blocks.append("**Periphery (牡)**\n\n" + _table(("ID", "Name", "Holon", "Entropy", "Variation", "Evidence"), periphery_rows))
    blocks.append("**Integrated variation**\n\n" + _table(("Variation", "Into", "How", "Evidence"), integrated_rows))
    return "\n\n".join(blocks)


def _core_periphery_section(payload: dict[str, Any]) -> str:
    cp = safe_dict(payload.get("corePeriphery"))
    absorption = safe_dict(cp.get("absorption"))
    lines = [
        f"- **Consensus status (现实):** {_esc(cp.get('consensusStatus'))}",
        f"- **Confidence gradient:** {_esc(cp.get('confidenceGradient'))}",
        f"- **Sensor:** {_esc(cp.get('sensorStatus'))}",
        f"- **Absorption:** {_esc(absorption.get('status'))} — {_esc(absorption.get('note'))}",
        f"- **Module evidence:** {_esc(_evidence(cp.get('evidence')))}",
    ]
    core_rows = [
        (c.get("id"), c.get("proposition"), c.get("confidence"), c.get("status"), _evidence(c.get("evidence")))
        for c in safe_list(cp.get("consensusCore"))
        if isinstance(c, dict)
    ]
    phen_rows = [
        (p.get("id"), p.get("description"), p.get("confidence"), p.get("status"), _evidence(p.get("evidence")))
        for p in safe_list(cp.get("peripheralPhenomena"))
        if isinstance(p, dict)
    ]
    theory_rows = [
        (
            t.get("id"),
            t.get("proposition"),
            _evidence(t.get("fromPhenomena")),
            t.get("confidence"),
            t.get("status"),
            t.get("state"),
            _evidence(t.get("evidence")),
        )
        for t in safe_list(cp.get("theories"))
        if isinstance(t, dict)
    ]
    path_rows = [
        (p.get("id"), p.get("from"), p.get("via"), p.get("to"), p.get("status"), p.get("mechanism"), _evidence(p.get("evidence")))
        for p in safe_list(cp.get("pathToCore"))
        if isinstance(p, dict)
    ]
    contradiction_rows = [
        (x.get("id"), _evidence(x.get("claims")), x.get("status"), x.get("handling"), _evidence(x.get("evidence")))
        for x in safe_list(cp.get("contradictions"))
        if isinstance(x, dict)
    ]
    blocks = ["\n".join(lines)]
    blocks.append("**Consensus core (现实)**\n\n" + _table(("ID", "Proposition", "Confidence", "Status", "Evidence"), core_rows))
    blocks.append("**Peripheral phenomena (现象)**\n\n" + _table(("ID", "Description", "Confidence", "Status", "Evidence"), phen_rows))
    blocks.append("**Theories (理论)**\n\n" + _table(("ID", "Proposition", "From phenomena", "Confidence", "Status", "State", "Evidence"), theory_rows))
    blocks.append("**Paths to core (论理)**\n\n" + _table(("Path", "From", "Via", "To", "Status", "Mechanism", "Evidence"), path_rows))
    blocks.append("**Contradictions**\n\n" + _table(("ID", "Claims", "Status", "Handling", "Evidence"), contradiction_rows))
    return "\n\n".join(blocks)


def _deyi_section(payload: dict[str, Any]) -> str:
    container = safe_dict(payload.get("deYi"))
    levels = [lv for lv in safe_list(container.get("levels")) if isinstance(lv, dict)]
    if not levels:
        return "None."
    blocks: list[str] = []
    for level in levels:
        lid = level.get("id")
        diagnostics = safe_dict(level.get("diagnostics"))
        diag_rows = [
            (
                diag,
                safe_dict(diagnostics.get(diag)).get("finding"),
                safe_dict(diagnostics.get(diag)).get("basis"),
                _evidence(safe_dict(diagnostics.get(diag)).get("evidence")),
            )
            for diag in ("functionalSubstitution", "upwardAccountability", "nesting")
        ]
        mode_rows = [
            (m.get("mode"), m.get("present"), _evidence(m.get("evidence")), m.get("note"))
            for m in safe_list(level.get("failureModes"))
            if isinstance(m, dict)
        ]
        participation_rows = [
            (p.get("who"), p.get("how"), _evidence(p.get("evidence")))
            for p in safe_list(level.get("participation"))
            if isinstance(p, dict)
        ]
        buyer = safe_dict(level.get("buyerOfLastResort"))
        residual = safe_dict(level.get("residualOwner"))
        parts = [
            f"**{_esc(lid)} — holon {_esc(level.get('holon'))}**",
            f"- **Function:** {_esc(level.get('coordinationFunction'))}",
            f"- **De:** {_esc(level.get('de'))}",
            f"- **Yi (一):** {_esc(level.get('yi'))}",
            "**Participation**\n\n" + _table(("Who", "How", "Evidence"), participation_rows),
            "**Diagnostics**\n\n" + _table(("Diagnostic", "Finding", "Basis", "Evidence"), diag_rows),
            "**Failure modes**\n\n" + _table(("Mode", "Present", "Evidence", "Note"), mode_rows),
            (
                f"- **Buyer of last resort:** status {_esc(buyer.get('status'))}; holon {_esc(buyer.get('holon'))}; "
                f"contradiction: {_esc(buyer.get('description'))}; arises at {_esc(buyer.get('arisesAtHolon'))}; "
                f"absorbed {_esc(_evidence(buyer.get('contradictionsAbsorbed')))}; evidence {_esc(_evidence(buyer.get('evidence')))}"
            ),
            (
                f"- **Residual owner:** status {_esc(residual.get('status'))}; owner {_esc(residual.get('owner'))}; "
                f"residual: {_esc(residual.get('residual'))}; evidence {_esc(_evidence(residual.get('evidence')))}"
            ),
        ]
        blocks.append("\n\n".join(parts))
    return "\n\n".join(blocks)


def _ms_section(payload: dict[str, Any]) -> str:
    ms = safe_dict(payload.get("macrosystemicConsensus"))
    siso = safe_dict(ms.get("siso"))
    f2 = safe_dict(ms.get("f2"))
    regions = safe_dict(ms.get("regions"))
    claim_rows = [
        (
            c.get("id"),
            c.get("region"),
            c.get("confidence"),
            c.get("status"),
            c.get("statement"),
            _evidence(c.get("evidence")),
        )
        for c in safe_list(ms.get("claims"))
        if isinstance(c, dict)
    ]
    why_rows = [
        (w.get("id"), w.get("why"), w.get("origin"), w.get("translated"), w.get("translation"), _evidence(w.get("evidence")))
        for w in safe_list(ms.get("whyImports"))
        if isinstance(w, dict)
    ]
    agent_rows = [
        (a.get("agentHolon"), "; ".join(str(r) for r in safe_list(a.get("reactions"))), _evidence(a.get("evidence")))
        for a in safe_list(f2.get("agentF2s"))
        if isinstance(a, dict)
    ]
    lines = [
        f"- **MS holon:** {_esc(ms.get('msHolon'))}",
        f"- **Regions:** core {_esc(_evidence(regions.get('core')))}; contested {_esc(_evidence(regions.get('contested')))}; periphery {_esc(_evidence(regions.get('periphery')))}",
        (
            f"- **SISO:** input {_esc(safe_dict(siso.get('input')).get('status'))} "
            f"({_esc(_evidence(safe_dict(siso.get('input')).get('evidence')))}); output "
            f"{_esc(safe_dict(siso.get('output')).get('status'))} "
            f"({_esc(_evidence(safe_dict(siso.get('output')).get('evidence')))})"
        ),
        f"- **MS f(2):** basis {_esc(f2.get('basis'))}; claimsComplete {_esc(f2.get('claimsComplete'))}; "
        f"{len(safe_list(f2.get('agentF2s')))} agent f(2)(s); {len(safe_list(f2.get('systemicReactions')))} systemic reaction(s); "
        f"{len(safe_list(f2.get('msF2Union')))} in union; evidence {_esc(_evidence(f2.get('evidence')))}",
    ]
    if f2.get("causalModel"):
        lines.append(f"- **Causal model:** {_esc(f2.get('causalModel'))}")
    blocks = [
        "\n".join(lines),
        "**MS claims**\n\n" + _table(("ID", "Region", "Confidence", "Status", "Statement", "Evidence"), claim_rows),
        "**Agent f(2)s**\n\n" + _table(("Agent holon", "Reactions", "Evidence"), agent_rows),
        "**Foreign why imports**\n\n" + _table(("ID", "Why", "Origin", "Translated", "Translation", "Evidence"), why_rows),
    ]
    return "\n\n".join(blocks)


def _sources_table(payload: dict[str, Any]) -> str:
    rows = [
        (s.get("id"), s.get("title"), s.get("kind"), "yes" if s.get("direct") else "no", s.get("locator"), s.get("accessed"))
        for s in safe_list(payload.get("sources"))
        if isinstance(s, dict)
    ]
    return _table(("ID", "Title", "Kind", "Direct", "Locator", "Accessed"), rows)


def _unknowns_table(payload: dict[str, Any]) -> str:
    rows = [
        (u.get("id"), u.get("module"), u.get("type"), u.get("question"), u.get("whyUnresolved"), u.get("whatWouldResolve"))
        for u in safe_list(payload.get("unknowns"))
        if isinstance(u, dict)
    ]
    return _table(("ID", "Module", "Type", "Question", "Why unresolved", "What would resolve it"), rows)


def _falsifiers_table(payload: dict[str, Any]) -> str:
    rows = [
        (f.get("id"), f.get("claim"), f.get("test"), f.get("wouldShow"))
        for f in safe_list(payload.get("falsifiers"))
        if isinstance(f, dict)
    ]
    return _table(("ID", "Claim tested", "Falsifying observation", "What it would show"), rows)


def render_brief(payload: dict[str, Any], result: dict[str, Any]) -> str:
    """Render the internal brief from a payload and its verification result."""
    case = safe_dict(payload.get("case"))
    counts = safe_dict(result.get("counts"))
    gap_register = result.get("gapRegister", [])
    lines: list[str] = []
    lines.append(f"# EC Kernel brief: {case.get('title', 'untitled case')}")
    lines.append("")
    lines.append(f"> {_INTERNAL_NOTICE}")
    lines.append("")
    lines.append(
        f"**Kernel:** {KERNEL_NAME} {KERNEL_VERSION} ({KERNEL_STATUS}) · **Schema:** {SCHEMA_VERSION} · "
        f"**Payload:** {result.get('payload', '—')} · **Structural status:** `{result.get('structuralStatus', '—')}`"
    )
    lines.append("")
    lines.append("## Case")
    lines.append("")
    lines.append(
        _table(
            ("Field", "Value"),
            [
                ("Case id", case.get("id")),
                ("Topic", case.get("topic")),
                ("As of", case.get("asOf")),
                ("Analyst", case.get("analyst")),
                ("Scale", case.get("scale")),
                ("Clock policy", case.get("clockPolicy")),
                ("Coordination question", case.get("coordinationQuestion")),
                ("Claim scope", case.get("claimScope")),
                ("Evidence standard", case.get("evidenceStandard")),
            ],
        )
    )
    lines.append("")
    lines.append("**Limits stated by the analyst**")
    lines.append("")
    for item in safe_list(case.get("limits")):
        lines.append(f"- {_esc(item)}")
    lines.append("")
    lines.append("## Structural result")
    lines.append("")
    lines.append(
        f"- Schema valid: **{result.get('schemaValid')}**; hard errors: **{counts.get('hardErrors', 0)}**; "
        f"soft warnings: **{counts.get('softWarnings', 0)}**; gaps: **{counts.get('gaps', 0)}** "
        f"({counts.get('staticGaps', 0)} static + {counts.get('caseGaps', 0)} case)."
    )
    lines.append(
        f"- Holons: {counts.get('holons', 0)}; boundary events: {counts.get('boundaryEvents', 0)}; "
        f"closures: {counts.get('closures', 0)}; descents: {counts.get('descents', 0)}; "
        f"mode steps: {counts.get('modeSteps', 0)} (load-bearing unsourced: "
        f"{counts.get('loadBearingStepsUnsourced', 0)}); open cycles: {counts.get('openCycles', 0)}; "
        f"dormant cycles: {counts.get('dormantCycles', 0)}; pin-mu selections: {counts.get('pinMu', 0)}; "
        f"De-Yi levels: {counts.get('deYiLevels', 0)}; MS claims: {counts.get('msClaims', 0)}; "
        f"unknowns: {counts.get('unknowns', 0)}; falsifiers: {counts.get('falsifiers', 0)}."
    )
    lines.append("")
    lines.append("**Module findings**")
    lines.append("")
    lines.append(_table(("Module", "Hard", "Soft"), _module_finding_counts(result)))
    lines.append("")
    lines.append(f"### Hard errors ({len(result.get('hardErrors', []))})")
    lines.append("")
    lines.append(_finding_table(result.get("hardErrors", [])))
    lines.append("")
    lines.append(f"### Soft warnings ({len(result.get('softWarnings', []))})")
    lines.append("")
    lines.append(_finding_table(result.get("softWarnings", [])))
    lines.append("")
    lines.append("## Nested asynchronous loop")
    lines.append("")
    lines.append("**Holons and local tempos**")
    lines.append("")
    lines.append(_holon_table(payload))
    lines.append("")
    lines.append("**Mode histories**")
    lines.append("")
    for holon in safe_list(payload.get("holons")):
        if isinstance(holon, dict):
            lines.append(f"- **{_esc(holon.get('id'))} {_esc(holon.get('name'))}:** {_mode_history_line(holon)}")
    lines.append("")
    lines.append("**Closures (f4-only vs f5-f7 learning)**")
    lines.append("")
    lines.append(_closure_table(payload))
    lines.append("")
    lines.append("**Boundary events (物 / 现象)**")
    lines.append("")
    lines.append(_event_table(payload))
    lines.append("")
    lines.append("## Pin mu (牝牡)")
    lines.append("")
    lines.append(_pinmu_section(payload))
    lines.append("")
    lines.append("## Stability gradient (央化)")
    lines.append("")
    lines.append(_gradient_section(payload))
    lines.append("")
    lines.append("## Core and periphery (现实 / 现象 / 理论 / 论理)")
    lines.append("")
    lines.append(_core_periphery_section(payload))
    lines.append("")
    lines.append("## De-Yi loop (德一)")
    lines.append("")
    lines.append(_deyi_section(payload))
    lines.append("")
    lines.append("## Macrosystemic consensus (宏观系体)")
    lines.append("")
    lines.append(_ms_section(payload))
    lines.append("")
    lines.append("## Sources")
    lines.append("")
    lines.append(_sources_table(payload))
    lines.append("")
    lines.append("## Unknowns stated by the analyst")
    lines.append("")
    lines.append(_unknowns_table(payload))
    lines.append("")
    lines.append("## Falsifiers")
    lines.append("")
    lines.append(_falsifiers_table(payload))
    lines.append("")
    lines.append(f"## Gap register ({len(gap_register)})")
    lines.append("")
    lines.append(_gap_table(gap_register))
    lines.append("")
    lines.append("## What this brief does not conclude")
    lines.append("")
    for item in _DOES_NOT_CONCLUDE:
        lines.append(f"- {item}")
    lines.append("")
    lines.append(
        f"*{KERNEL_NAME} {KERNEL_VERSION}-{KERNEL_STATUS}. The kernel is a method; the essay is authored by "
        "Lin Suwen (林素问). Series: The Plain Questions — EC Kernel Essays. The record wins.*"
    )
    lines.append("")
    return "\n".join(lines)


def render_ledger(payload: dict[str, Any], result: dict[str, Any]) -> str:
    """Render a compact claim-and-evidence working ledger."""
    case = safe_dict(payload.get("case"))
    counts = safe_dict(result.get("counts"))
    findings = list(result.get("hardErrors", [])) + list(result.get("softWarnings", []))
    lines: list[str] = []
    lines.append(f"# EC Kernel claim ledger: {case.get('title', 'untitled case')}")
    lines.append("")
    lines.append(f"> {_LEDGER_NOTICE}")
    lines.append("")
    lines.append(
        f"**Case:** {case.get('id', '—')} · **As of:** {case.get('asOf', '—')} · **Analyst:** {case.get('analyst', '—')} · "
        f"**Structural status:** `{result.get('structuralStatus', '—')}` · **Hard/soft/gaps:** "
        f"{counts.get('hardErrors', 0)}/{counts.get('softWarnings', 0)}/{counts.get('gaps', 0)}"
    )
    lines.append("")
    lines.append("## Structural findings")
    lines.append("")
    if findings:
        lines.append(
            _table(
                ("Severity", "Module", "Code", "Subject", "Path", "Detail"),
                [(f.get("severity"), f.get("module"), f.get("code"), f.get("subject"), f.get("path"), f.get("detail")) for f in findings],
            )
        )
    else:
        lines.append("None. (A clean structural result is not a truth or legitimacy verdict.)")
    lines.append("")
    lines.append("## Holons and f-cycles")
    lines.append("")
    lines.append(_holon_table(payload))
    lines.append("")
    lines.append("**Closures**")
    lines.append("")
    lines.append(_closure_table(payload))
    lines.append("")
    lines.append("## Boundary events")
    lines.append("")
    lines.append(_event_table(payload))
    lines.append("")
    lines.append("## Pin mu")
    lines.append("")
    lines.append(_pinmu_section(payload))
    lines.append("")
    lines.append("## Stability gradient")
    lines.append("")
    lines.append(_gradient_section(payload))
    lines.append("")
    lines.append("## Core and periphery")
    lines.append("")
    lines.append(_core_periphery_section(payload))
    lines.append("")
    lines.append("## De-Yi")
    lines.append("")
    lines.append(_deyi_section(payload))
    lines.append("")
    lines.append("## Macrosystemic consensus")
    lines.append("")
    lines.append(_ms_section(payload))
    lines.append("")
    lines.append("## Unknowns and falsifiers")
    lines.append("")
    lines.append(_unknowns_table(payload))
    lines.append("")
    lines.append(_falsifiers_table(payload))
    lines.append("")
    case_gaps = [g for g in result.get("gapRegister", []) if g.get("source") == "case"]
    lines.append(f"## Case gaps ({len(case_gaps)})")
    lines.append("")
    lines.append(_gap_table(case_gaps))
    lines.append("")
    lines.append(
        f"Static kernel gaps: {counts.get('staticGaps', 0)} (see the brief or `verify` output for the full register). "
        f"{KERNEL_NAME} {KERNEL_VERSION}-{KERNEL_STATUS}. The kernel is a method; the essay is authored by "
        "Lin Suwen (林素问). Series: The Plain Questions — EC Kernel Essays."
    )
    lines.append("")
    return "\n".join(lines)
