"""Shared test helpers for the EC Kernel unittest suite."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ec_kernel.checks import CHECKS  # noqa: E402
from ec_kernel.models import Context  # noqa: E402
from ec_kernel.results import ModuleReport  # noqa: E402
from ec_kernel.verify import verify_payload  # noqa: E402

TEMPLATE_PATH = ROOT / "examples" / "ec" / "_template" / "payload.json"
FIXTURES_DIR = ROOT / "ec_tests" / "fixtures"


def template() -> dict[str, Any]:
    return json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))


def fresh() -> dict[str, Any]:
    return copy.deepcopy(template())


def verify(payload: dict[str, Any], label: str | None = None) -> dict[str, Any]:
    return verify_payload(payload, payload_label=label)


def hard_codes(result: dict[str, Any]) -> set[str]:
    return {f["code"] for f in result["hardErrors"]}


def soft_codes(result: dict[str, Any]) -> set[str]:
    return {f["code"] for f in result["softWarnings"]}


def gap_ids(result: dict[str, Any]) -> set[str]:
    return {g["id"] for g in result["gapRegister"]}


def finding_codes(result: dict[str, Any], module: str | None = None) -> set[str]:
    findings = list(result["hardErrors"]) + list(result["softWarnings"])
    return {f["code"] for f in findings if module is None or f["module"] == module}


def holon(payload: dict[str, Any], hid: str) -> dict[str, Any]:
    return next(h for h in payload["holons"] if h["id"] == hid)


def step(payload: dict[str, Any], hid: str, index: int) -> dict[str, Any]:
    return holon(payload, hid)["fCycle"]["modeHistory"][index]


def closure(payload: dict[str, Any], hid: str, cid: str) -> dict[str, Any]:
    return next(c for c in holon(payload, hid)["fCycle"]["closures"] if c["id"] == cid)


def event(payload: dict[str, Any], eid: str) -> dict[str, Any]:
    return next(e for e in payload["boundaryEvents"] if e["id"] == eid)


def pinmu(payload: dict[str, Any], index: int = 0) -> dict[str, Any]:
    return payload["pinMu"][index]


def run_module(module_id: str, payload: dict[str, Any]) -> ModuleReport:
    """Run one check module directly (even on a payload that may not pass the schema)."""
    function = dict(CHECKS)[module_id]
    report = ModuleReport(module=module_id)
    function(Context(payload), report)
    return report


def report_codes(report: ModuleReport, severity: str = "error") -> set[str]:
    return {f.code for f in report.findings if f.severity == severity}
