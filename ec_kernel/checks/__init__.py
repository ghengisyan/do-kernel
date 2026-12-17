"""Check registry: one module per EC keyword plus cross-cutting evidence discipline.

Each module has the signature ``check(ctx: Context, report: ModuleReport) -> None``. The
order here is the order in which modules are run and in which findings appear in the result.
"""

from __future__ import annotations

from typing import Callable

from ..models import Context
from ..results import Finding, Gap, ModuleReport
from .core_periphery import check_core_periphery
from .de_yi import check_de_yi
from .evidence import check_evidence
from .macrosystemic_consensus import check_macrosystemic_consensus
from .nested_loop import check_nested_loop
from .pin_mu import check_pin_mu
from .stability_gradient import check_stability_gradient

CheckFunction = Callable[[Context, ModuleReport], None]

CHECKS: tuple[tuple[str, CheckFunction], ...] = (
    ("nested_loop", check_nested_loop),
    ("pin_mu", check_pin_mu),
    ("stability_gradient", check_stability_gradient),
    ("core_periphery", check_core_periphery),
    ("de_yi", check_de_yi),
    ("macrosystemic_consensus", check_macrosystemic_consensus),
    ("evidence", check_evidence),
)

MODULE_IDS: tuple[str, ...] = tuple(module_id for module_id, _ in CHECKS)


def run_checks(payload: dict) -> tuple[list[Finding], list[Gap], list[str]]:
    """Run all check modules and return findings, case gaps, and module ids."""
    ctx = Context(payload)
    findings: list[Finding] = []
    gaps: list[Gap] = []
    for module_id, function in CHECKS:
        report = ModuleReport(module=module_id)
        function(ctx, report)
        findings.extend(report.findings)
        gaps.extend(report.gaps)
    return findings, gaps, list(MODULE_IDS)
