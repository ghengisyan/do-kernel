"""Verification orchestration: schema validation, checks, gap register, result assembly."""

from __future__ import annotations

from typing import Any

from .checks import run_checks
from .gaps import static_gaps
from .models import effective_cycle_status, safe_dict, safe_list
from .paths import load_payload as _load_payload
from .results import Finding, Gap, build_result, SEVERITY_ERROR
from .schema import validate_payload
from .version import KERNEL_VERSION, SCHEMA_VERSION

__all__ = ["verify_payload", "load_payload", "counts_for"]


def load_payload(path: str) -> dict[str, Any]:
    """Load a payload JSON file (re-exported for convenience)."""
    return _load_payload(path)


def _dedupe_gaps(gaps: list[Gap]) -> list[Gap]:
    """Keep gap ids unique and deterministic (rename collisions with a numeric suffix)."""
    seen: dict[str, int] = {}
    result: list[Gap] = []
    for gap in gaps:
        base = gap.id
        if base not in seen:
            seen[base] = 1
            result.append(gap)
            continue
        count = seen[base] + 1
        seen[base] = count
        while f"{base}-{count}" in seen:
            count += 1
            seen[base] = count
        new_id = f"{base}-{count}"
        seen[new_id] = 1
        result.append(
            Gap(
                id=new_id,
                module=gap.module,
                type=gap.type,
                status=gap.status,
                gap=gap.gap,
                whatWouldFill=gap.whatWouldFill,
                blocks=gap.blocks,
                source=gap.source,
            )
        )
    return result


def counts_for(payload: Any, findings: list[Finding], gaps: list[Gap], static_count: int) -> dict[str, Any]:
    """Compute summary counts for the result."""
    data = safe_dict(payload)
    holons = [h for h in safe_list(data.get("holons")) if isinstance(h, dict)]
    closures = 0
    open_cycles = 0
    dormant_cycles = 0
    descents = 0
    mode_steps = 0
    load_bearing = 0
    unsourced_load_bearing = 0
    for holon in holons:
        fcycle = safe_dict(holon.get("fCycle"))
        closures += len([c for c in safe_list(fcycle.get("closures")) if isinstance(c, dict)])
        is_snapshot = fcycle.get("currentMode") not in (0, None)
        cycle_status = effective_cycle_status(fcycle, is_open=is_snapshot)
        if cycle_status == "open":
            open_cycles += 1
        elif cycle_status == "dormant":
            dormant_cycles += 1
        for step in safe_list(fcycle.get("modeHistory")):
            if not isinstance(step, dict):
                continue
            mode_steps += 1
            if step.get("kind") == "descend":
                descents += 1
            step_evidence = [
                e for e in safe_list(step.get("evidence")) if isinstance(e, str) and e.strip()
            ]
            trigger = step.get("triggerEvent")
            is_load_bearing = step.get("kind") in {"descend", "rest", "wrap"} or (
                isinstance(trigger, str) and bool(trigger.strip())
            )
            if is_load_bearing:
                load_bearing += 1
                if not step_evidence:
                    unsourced_load_bearing += 1
    hard = sum(1 for f in findings if f.severity == SEVERITY_ERROR)
    soft = sum(1 for f in findings if f.severity != SEVERITY_ERROR)
    return {
        "schemaVersion": SCHEMA_VERSION,
        "kernelVersion": KERNEL_VERSION,
        "sources": len(safe_list(data.get("sources"))),
        "holons": len(holons),
        "boundaryEvents": len(safe_list(data.get("boundaryEvents"))),
        "closures": closures,
        "descents": descents,
        "modeSteps": mode_steps,
        "loadBearingSteps": load_bearing,
        "loadBearingStepsUnsourced": unsourced_load_bearing,
        "openCycles": open_cycles,
        "dormantCycles": dormant_cycles,
        "pinMu": len(safe_list(data.get("pinMu"))),
        "deYiLevels": len(safe_list(safe_dict(data.get("deYi")).get("levels"))),
        "msClaims": len(safe_list(safe_dict(data.get("macrosystemicConsensus")).get("claims"))),
        "unknowns": len(safe_list(data.get("unknowns"))),
        "falsifiers": len(safe_list(data.get("falsifiers"))),
        "hardErrors": hard,
        "softWarnings": soft,
        "gaps": len(gaps),
        "staticGaps": static_count,
        "caseGaps": max(0, len(gaps) - static_count),
    }


def verify_payload(payload: Any, *, payload_label: str | None = None) -> dict[str, Any]:
    """Verify a payload and return the stable result dictionary.

    If the payload fails schema validation, semantic checks are skipped and the schema
    issues are reported as hard errors (``SchemaViolation``); the gap register carries the
    static kernel gaps only. If schema validation passes, all six keyword modules and the
    evidence-discipline module run.
    """
    static = static_gaps()
    issues = validate_payload(payload)
    case_data = safe_dict(payload.get("case")) if isinstance(payload, dict) else {}

    if issues:
        findings = [
            Finding(
                code="SchemaViolation",
                module="schema",
                severity=SEVERITY_ERROR,
                subject=issue.path,
                path=issue.path,
                detail=issue.message,
            )
            for issue in issues
        ]
        gaps = _dedupe_gaps(static)
        counts = counts_for(payload, findings, gaps, len(static))
        return build_result(
            schema_valid=False,
            checks_run=[],
            findings=findings,
            gaps=gaps,
            counts=counts,
            case=case_data,
            payload_label=payload_label,
        )

    findings, case_gaps, modules = run_checks(payload)
    gaps = _dedupe_gaps(static + case_gaps)
    counts = counts_for(payload, findings, gaps, len(static))
    return build_result(
        schema_valid=True,
        checks_run=modules,
        findings=findings,
        gaps=gaps,
        counts=counts,
        case=case_data,
        payload_label=payload_label,
    )
