"""Tests for the shipped template payload, result shape, and deterministic renderers."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402
from ec_kernel.brief import render_brief, render_ledger  # noqa: E402
from ec_kernel.gaps import static_gap_count, static_gaps  # noqa: E402
from ec_kernel.keywords import KEYWORDS  # noqa: E402
from ec_kernel.results import status_from_counts  # noqa: E402

EXPECTED_STATIC_GAPS = 27
EXPECTED_CASE_GAPS = {
    "CASE-CP-PATH-PT2",
    "CASE-CP-CONTRADICTION-X1",
    "CASE-MS-CONTESTED-MS2",
    "CASE-UNK-U1",
    "CASE-UNK-U2",
    "CASE-UNK-U3",
}


def _all_keys(value) -> set[str]:
    keys: set[str] = set()
    if isinstance(value, dict):
        for key, child in value.items():
            keys.add(str(key))
            keys |= _all_keys(child)
    elif isinstance(value, list):
        for child in value:
            keys |= _all_keys(child)
    return keys


class TemplateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = support.template()
        self.result = support.verify(self.payload, "examples/ec/_template/payload.json")

    def test_template_is_structurally_clean(self) -> None:
        self.assertTrue(self.result["schemaValid"])
        self.assertEqual("clean", self.result["structuralStatus"])
        self.assertEqual([], self.result["hardErrors"])
        self.assertEqual([], self.result["softWarnings"])
        self.assertEqual(0, self.result["counts"]["hardErrors"])
        self.assertEqual(0, self.result["counts"]["softWarnings"])

    def test_checks_run_in_order(self) -> None:
        self.assertEqual(
            [
                "nested_loop",
                "pin_mu",
                "stability_gradient",
                "core_periphery",
                "de_yi",
                "macrosystemic_consensus",
                "evidence",
            ],
            self.result["checksRun"],
        )

    def test_counts(self) -> None:
        counts = self.result["counts"]
        self.assertEqual(3, counts["holons"])
        self.assertEqual(3, counts["boundaryEvents"])
        self.assertEqual(3, counts["closures"])
        self.assertEqual(1, counts["descents"])
        self.assertEqual(0, counts["openCycles"])
        self.assertEqual(1, counts["pinMu"])
        self.assertEqual(1, counts["deYiLevels"])
        self.assertEqual(3, counts["msClaims"])
        self.assertEqual(3, counts["unknowns"])
        self.assertEqual(3, counts["falsifiers"])
        self.assertEqual(26, counts["modeSteps"])
        self.assertEqual(6, counts["loadBearingSteps"])
        self.assertEqual(0, counts["loadBearingStepsUnsourced"])
        self.assertEqual(0, counts["openCycles"])
        self.assertEqual(0, counts["dormantCycles"])
        self.assertEqual(EXPECTED_STATIC_GAPS, counts["staticGaps"])
        self.assertEqual(len(EXPECTED_CASE_GAPS), counts["caseGaps"])
        self.assertEqual(EXPECTED_STATIC_GAPS + len(EXPECTED_CASE_GAPS), counts["gaps"])

    def test_result_identity_and_disclaimer(self) -> None:
        self.assertEqual("EC Kernel", self.result["kernel"]["name"])
        self.assertEqual("0.2.0", self.result["kernel"]["version"])
        self.assertEqual("alpha", self.result["kernel"]["status"])
        self.assertEqual("0.2", self.result["schemaVersion"])
        self.assertEqual("template-nested-loop", self.result["case"]["id"])
        self.assertEqual("2026-12-17", self.result["case"]["asOf"])
        self.assertIn("does not establish truth, motive, guilt, or legitimacy", self.result["disclaimer"])
        self.assertIn("does not publish", self.result["disclaimer"])

    def test_case_gaps(self) -> None:
        ids = support.gap_ids(self.result)
        self.assertTrue(EXPECTED_CASE_GAPS <= ids, EXPECTED_CASE_GAPS - ids)
        for gap in self.result["gapRegister"]:
            self.assertEqual("open", gap["status"])
            self.assertIn(gap["type"], {"empirical", "conceptual", "normative", "institutional", "reflexive"})
            self.assertTrue(gap["gap"])
            self.assertTrue(gap["whatWouldFill"])
            self.assertTrue(gap["blocks"])
        case_gaps = [g for g in self.result["gapRegister"] if g["source"] == "case"]
        self.assertEqual(EXPECTED_CASE_GAPS, {g["id"] for g in case_gaps})

    def test_static_gaps_present(self) -> None:
        ids = support.gap_ids(self.result)
        for gap in static_gaps():
            self.assertIn(gap.id, ids)
        self.assertEqual(EXPECTED_STATIC_GAPS, static_gap_count())

    def test_no_verdict_or_score_fields_in_result(self) -> None:
        keys = _all_keys(self.result)
        for forbidden in ("legitimacyScore", "deScore", "score", "verdict", "guilty", "motive"):
            self.assertNotIn(forbidden, keys)
        dumped = json.dumps(self.result, ensure_ascii=False).lower()
        self.assertNotIn("the kernel proves", dumped)
        self.assertNotIn("autopublish", dumped)
        self.assertIn("does not establish truth, motive, guilt, or legitimacy", dumped)
        # The only occurrence of "legitimacy score" in the result is the KERNEL-03 gap text
        # stating that no legitimacy score exists as a design constraint.
        for gap in self.result["gapRegister"]:
            self.assertNotIn("legitimacyScore", gap)

    def test_result_is_deterministic(self) -> None:
        again = support.verify(support.template(), "examples/ec/_template/payload.json")
        self.assertEqual(self.result, again)

    def test_brief_is_internal_and_complete(self) -> None:
        brief = render_brief(self.payload, self.result)
        self.assertIn("# EC Kernel brief:", brief)
        self.assertIn("Internal analysis brief", brief)
        self.assertIn("not a public essay and not published", brief)
        self.assertIn("Nested asynchronous loop", brief)
        self.assertIn("Pin mu (牝牡)", brief)
        self.assertIn("Stability gradient (央化)", brief)
        self.assertIn("Core and periphery", brief)
        self.assertIn("De-Yi loop", brief)
        self.assertIn("Macrosystemic consensus", brief)
        self.assertIn("Gap register", brief)
        self.assertIn("What this brief does not conclude", brief)
        self.assertNotIn("the kernel proves", brief.lower())
        self.assertNotIn("the kernel demonstrates", brief.lower())

    def test_ledger_is_internal_and_complete(self) -> None:
        ledger = render_ledger(self.payload, self.result)
        self.assertIn("# EC Kernel claim ledger:", ledger)
        self.assertIn("not a verdict and it is not published", ledger)
        self.assertIn("Holons and f-cycles", ledger)
        self.assertIn("Boundary events", ledger)
        self.assertIn("Structural findings", ledger)
        self.assertIn("Case gaps", ledger)
        self.assertNotIn("the kernel proves", ledger.lower())

    def test_brief_and_ledger_are_deterministic(self) -> None:
        first = render_brief(self.payload, self.result)
        second = render_brief(self.payload, support.verify(support.template(), "examples/ec/_template/payload.json"))
        self.assertEqual(first, second)
        self.assertEqual(
            render_ledger(self.payload, self.result),
            render_ledger(self.payload, support.verify(support.template(), "examples/ec/_template/payload.json")),
        )

    def test_template_exercises_all_six_modules(self) -> None:
        self.assertEqual(
            {"nested_loop", "pin_mu", "stability_gradient", "core_periphery", "de_yi", "macrosystemic_consensus"},
            {entry["id"] for entry in KEYWORDS if entry["id"] != "evidence"},
        )
        self.assertEqual("learning", support.closure(self.payload, "H1", "CL2")["kind"])
        self.assertEqual("learning", support.closure(self.payload, "H2", "CL3")["kind"])
        self.assertEqual("f4_only", support.closure(self.payload, "H0", "CL1")["kind"])
        self.assertTrue(support.pinmu(self.payload, 0)["selector"])
        self.assertEqual("core", support.pinmu(self.payload, 0)["selectorScope"])
        self.assertEqual("reported", support.event(self.payload, "E3")["status"])
        self.assertEqual("reported", self.payload["corePeriphery"]["theories"][0]["status"])
        self.assertEqual("closed", support.holon(self.payload, "H2")["fCycle"]["cycleStatus"])
        self.assertTrue(self.payload["stabilityGradient"]["integrated"])
        self.assertIn("consensusCore", self.payload["corePeriphery"])
        self.assertIn("levels", self.payload["deYi"])
        self.assertIn("f2", self.payload["macrosystemicConsensus"])

    def test_status_from_counts(self) -> None:
        self.assertEqual("invalid", status_from_counts(schema_valid=False, hard_errors=0, soft_warnings=0))
        self.assertEqual("findings", status_from_counts(schema_valid=True, hard_errors=1, soft_warnings=0))
        self.assertEqual("warnings", status_from_counts(schema_valid=True, hard_errors=0, soft_warnings=1))
        self.assertEqual("clean", status_from_counts(schema_valid=True, hard_errors=0, soft_warnings=0))


if __name__ == "__main__":
    unittest.main()
