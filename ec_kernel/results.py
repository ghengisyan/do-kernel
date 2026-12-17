"""Result objects for the EC Kernel.

The result is deliberately verdict-free: hard errors, soft warnings, a gap register, counts,
and a disclaimer. There is no legitimacy score, no De score, no composite verdict, and no
routing mode.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from .version import DISCLAIMER, KERNEL_NAME, KERNEL_STATUS, KERNEL_VERSION, SCHEMA_VERSION

SEVERITY_ERROR = "error"
SEVERITY_WARNING = "warning"

STATUS_CLEAN = "clean"
STATUS_WARNINGS = "warnings"
STATUS_FINDINGS = "findings"
STATUS_INVALID = "invalid"

GAP_STATUS_OPEN = "open"
GAP_SOURCE_STATIC = "static"
GAP_SOURCE_CASE = "case"


@dataclass(frozen=True)
class Finding:
    """A structural finding (hard error or soft warning)."""

    code: str
    module: str
    severity: str
    subject: str
    path: str
    detail: str

    @property
    def is_error(self) -> bool:
        return self.severity == SEVERITY_ERROR

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "module": self.module,
            "severity": self.severity,
            "subject": self.subject,
            "path": self.path,
            "detail": self.detail,
        }


@dataclass(frozen=True)
class Gap:
    """An open research item in the gap register."""

    id: str
    module: str
    type: str
    status: str
    gap: str
    whatWouldFill: str
    blocks: tuple[str, ...]
    source: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "module": self.module,
            "type": self.type,
            "status": self.status,
            "gap": self.gap,
            "whatWouldFill": self.whatWouldFill,
            "blocks": list(self.blocks),
            "source": self.source,
        }


@dataclass
class ModuleReport:
    """Mutable collector handed to one check module."""

    module: str
    findings: list[Finding] = field(default_factory=list)
    gaps: list[Gap] = field(default_factory=list)

    def error(self, code: str, subject: str, path: str, detail: str) -> None:
        self.findings.append(
            Finding(
                code=code,
                module=self.module,
                severity=SEVERITY_ERROR,
                subject=str(subject),
                path=path,
                detail=detail,
            )
        )

    def warning(self, code: str, subject: str, path: str, detail: str) -> None:
        self.findings.append(
            Finding(
                code=code,
                module=self.module,
                severity=SEVERITY_WARNING,
                subject=str(subject),
                path=path,
                detail=detail,
            )
        )

    def add_gap(
        self,
        gap_id: str,
        *,
        gap: str,
        what_would_fill: str,
        blocks: Iterable[str],
        gap_type: str = "empirical",
        source: str = GAP_SOURCE_CASE,
        module: str | None = None,
    ) -> None:
        self.gaps.append(
            Gap(
                id=gap_id,
                module=module or self.module,
                type=gap_type,
                status=GAP_STATUS_OPEN,
                gap=gap,
                whatWouldFill=what_would_fill,
                blocks=tuple(str(b) for b in blocks),
                source=source,
            )
        )


def status_from_counts(*, schema_valid: bool, hard_errors: int, soft_warnings: int) -> str:
    """Return the structural status label (never an ethical verdict)."""
    if not schema_valid:
        return STATUS_INVALID
    if hard_errors:
        return STATUS_FINDINGS
    if soft_warnings:
        return STATUS_WARNINGS
    return STATUS_CLEAN


def build_result(
    *,
    schema_valid: bool,
    checks_run: list[str],
    findings: list[Finding],
    gaps: list[Gap],
    counts: dict[str, Any],
    case: dict[str, Any] | None = None,
    payload_label: str | None = None,
) -> dict[str, Any]:
    """Assemble the stable result dictionary."""
    hard = [f for f in findings if f.severity == SEVERITY_ERROR]
    soft = [f for f in findings if f.severity == SEVERITY_WARNING]
    case_summary = {
        "id": (case or {}).get("id"),
        "title": (case or {}).get("title"),
        "asOf": (case or {}).get("asOf"),
    }
    result: dict[str, Any] = {
        "schemaVersion": SCHEMA_VERSION,
        "kernel": {
            "name": KERNEL_NAME,
            "version": KERNEL_VERSION,
            "status": KERNEL_STATUS,
        },
        "case": case_summary,
        "schemaValid": bool(schema_valid),
        "structuralStatus": status_from_counts(
            schema_valid=schema_valid,
            hard_errors=len(hard),
            soft_warnings=len(soft),
        ),
        "checksRun": list(checks_run),
        "hardErrors": [f.to_dict() for f in hard],
        "softWarnings": [f.to_dict() for f in soft],
        "gapRegister": [g.to_dict() for g in gaps],
        "counts": dict(counts),
        "disclaimer": DISCLAIMER,
    }
    if payload_label is not None:
        result["payload"] = str(payload_label)
    return result
