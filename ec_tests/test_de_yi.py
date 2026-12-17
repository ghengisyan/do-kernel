"""Targeted tests for the De-Yi loop (德一) checks."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402


def level(payload: dict) -> dict:
    return payload["deYi"]["levels"][0]


class DeYiHardTests(unittest.TestCase):
    def test_template_clean(self) -> None:
        result = support.verify(support.template())
        self.assertEqual(set(), support.finding_codes(result, "de_yi"))

    def test_missing_removal_counterfactual(self) -> None:
        p = support.fresh()
        level(p)["diagnostics"]["functionalSubstitution"]["removalCounterfactual"] = ""
        result = support.verify(p)
        self.assertIn("MissingRemovalCounterfactual", support.hard_codes(result))

    def test_missing_accountability_dependence(self) -> None:
        p = support.fresh()
        level(p)["diagnostics"]["upwardAccountability"]["dependence"] = ""
        result = support.verify(p)
        self.assertIn("MissingAccountabilityDependence", support.hard_codes(result))

    def test_missing_nesting_lower_de(self) -> None:
        p = support.fresh()
        level(p)["diagnostics"]["nesting"]["lowerDe"] = ""
        result = support.verify(p)
        self.assertIn("MissingNestingLowerDe", support.hard_codes(result))

    def test_diagnostic_requires_basis_and_evidence(self) -> None:
        p = support.fresh()
        diag = level(p)["diagnostics"]["nesting"]
        diag["basis"] = ""
        diag["evidence"] = []
        result = support.verify(p)
        self.assertIn("DeYiDiagnosticUnsupported", support.hard_codes(result))

    def test_unknown_diagnostic_does_not_require_counterfactual(self) -> None:
        p = support.fresh()
        diag = level(p)["diagnostics"]["functionalSubstitution"]
        diag["finding"] = "unknown"
        diag["basis"] = ""
        diag["evidence"] = []
        diag["removalCounterfactual"] = ""
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CASE-DEYI-DY1-functionalSubstitution", support.gap_ids(result))

    def test_incomplete_failure_mode_assessment(self) -> None:
        p = support.fresh()
        level(p)["failureModes"].pop()  # drop calcification
        result = support.verify(p)
        self.assertIn("IncompleteFailureModeAssessment", support.hard_codes(result))

    def test_duplicate_failure_mode(self) -> None:
        p = support.fresh()
        level(p)["failureModes"][3]["mode"] = "functional_drift"
        result = support.verify(p)
        self.assertIn("IncompleteFailureModeAssessment", support.hard_codes(result))

    def test_failure_mode_requires_evidence(self) -> None:
        p = support.fresh()
        fm = level(p)["failureModes"][0]  # functional_drift
        fm["present"] = True
        fm["evidence"] = []
        result = support.verify(p)
        self.assertIn("FailureModeWithoutEvidence", support.hard_codes(result))

    def test_failure_mode_present_contradicts_passing_diagnostic(self) -> None:
        p = support.fresh()
        fm = level(p)["failureModes"][2]  # nesting_inversion -> nesting
        fm["present"] = True
        result = support.verify(p)
        self.assertIn("FailureModeContradictsDiagnostic", support.hard_codes(result))

    def test_buyer_below_contradiction(self) -> None:
        p = support.fresh()
        buyer = level(p)["buyerOfLastResort"]
        buyer["holon"] = "H1"
        buyer["arisesAtHolon"] = "H2"
        result = support.verify(p)
        self.assertIn("BuyerBelowContradiction", support.hard_codes(result))

    def test_buyer_without_evidence(self) -> None:
        p = support.fresh()
        level(p)["buyerOfLastResort"]["evidence"] = []
        result = support.verify(p)
        self.assertIn("BuyerWithoutEvidence", support.hard_codes(result))

    def test_buyer_without_holon(self) -> None:
        p = support.fresh()
        level(p)["buyerOfLastResort"]["holon"] = None
        result = support.verify(p)
        self.assertIn("BuyerWithoutHolon", support.hard_codes(result))

    def test_residual_named_without_owner(self) -> None:
        p = support.fresh()
        residual = level(p)["residualOwner"]
        residual["owner"] = ""
        residual["ownerHolon"] = None
        result = support.verify(p)
        self.assertIn("ResidualOwnerNamedWithoutOwner", support.hard_codes(result))

    def test_residual_named_without_evidence(self) -> None:
        p = support.fresh()
        level(p)["residualOwner"]["evidence"] = []
        result = support.verify(p)
        self.assertIn("ResidualOwnerWithoutEvidence", support.hard_codes(result))

    def test_participation_without_evidence(self) -> None:
        p = support.fresh()
        level(p)["participation"][0]["evidence"] = []
        result = support.verify(p)
        self.assertIn("ParticipationWithoutEvidence", support.hard_codes(result))

    def test_dangling_level_holon(self) -> None:
        p = support.fresh()
        level(p)["holon"] = "H9"
        result = support.verify(p)
        self.assertIn("DanglingHolonRef", support.hard_codes(result))


class DeYiSoftAndGapTests(unittest.TestCase):
    def test_named_buyer_without_origin_warns(self) -> None:
        p = support.fresh()
        level(p)["buyerOfLastResort"].pop("arisesAtHolon")
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("BuyerWithoutOrigin", support.soft_codes(result))

    def test_distributed_residual_is_gap_not_warning(self) -> None:
        p = support.fresh()
        level(p)["residualOwner"] = {
            "status": "distributed",
            "owner": "H1 regional body and H0 frontline unit",
            "ownerHolons": ["H1", "H0"],
            "residual": "The boundary district and regional body share the monitoring cost.",
            "evidence": ["S2", "S3"],
        }
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        gap = next(g for g in result["gapRegister"] if g["id"] == "CASE-DEYI-DY1-RESIDUAL")
        self.assertIn("distributed", gap["gap"])
        self.assertIn("H1, H0", gap["gap"])

    def test_distributed_residual_requires_carriers(self) -> None:
        p = support.fresh()
        level(p)["residualOwner"] = {
            "status": "distributed",
            "owner": "",
            "ownerHolons": [],
            "residual": "No carrier named.",
            "evidence": ["S2"],
        }
        result = support.verify(p)
        self.assertIn("ResidualOwnerWithoutCarrier", support.hard_codes(result))

    def test_distributed_residual_requires_evidence(self) -> None:
        p = support.fresh()
        level(p)["residualOwner"] = {
            "status": "distributed",
            "owner": "H1 and H0",
            "ownerHolons": ["H1", "H0"],
            "residual": "Shared cost.",
            "evidence": [],
        }
        result = support.verify(p)
        self.assertIn("ResidualOwnerWithoutEvidence", support.hard_codes(result))

    def test_distributed_residual_dangling_carrier(self) -> None:
        p = support.fresh()
        level(p)["residualOwner"]["status"] = "distributed"
        level(p)["residualOwner"]["ownerHolons"] = ["H9"]
        result = support.verify(p)
        self.assertIn("DanglingHolonRef", support.hard_codes(result))

    def test_failed_diagnostic_without_mapped_failure_mode(self) -> None:
        p = support.fresh()
        level(p)["diagnostics"]["functionalSubstitution"]["finding"] = "fail"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("FailedDiagnosticWithoutFailureMode", support.soft_codes(result))

    def test_calcification_contradicts_passing_nesting_is_soft(self) -> None:
        p = support.fresh()
        fm = level(p)["failureModes"][3]  # calcification
        fm["present"] = True
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CalcificationContradictsNesting", support.soft_codes(result))

    def test_buyer_absent_is_soft_and_gap(self) -> None:
        p = support.fresh()
        level(p)["buyerOfLastResort"]["status"] = "absent"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("NoBuyerOfLastResort", support.soft_codes(result))
        self.assertIn("CASE-DEYI-DY1-BUYER", support.gap_ids(result))

    def test_buyer_unknown_is_gap_only(self) -> None:
        p = support.fresh()
        level(p)["buyerOfLastResort"]["status"] = "unknown"
        level(p)["buyerOfLastResort"]["evidence"] = []
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertIn("CASE-DEYI-DY1-BUYER", support.gap_ids(result))

    def test_residual_unowned_is_soft_and_gap(self) -> None:
        p = support.fresh()
        level(p)["residualOwner"] = {
            "status": "unowned",
            "owner": "",
            "ownerHolon": None,
            "residual": "The boundary district carries the cost with no named owner.",
            "evidence": ["S2"],
        }
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("UnownedResidual", support.soft_codes(result))
        self.assertIn("CASE-DEYI-DY1-RESIDUAL", support.gap_ids(result))

    def test_residual_unknown_is_gap_only(self) -> None:
        p = support.fresh()
        level(p)["residualOwner"] = {
            "status": "unknown",
            "owner": "",
            "ownerHolon": None,
            "residual": "Who carries the monitoring cost is not established.",
            "evidence": [],
        }
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertIn("CASE-DEYI-DY1-RESIDUAL", support.gap_ids(result))

    def test_unknown_failure_mode_is_gap_only(self) -> None:
        p = support.fresh()
        fm = level(p)["failureModes"][3]  # calcification
        fm["present"] = "unknown"
        fm["evidence"] = []
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CASE-DEYI-DY1-calcification", support.gap_ids(result))

    def test_duplicate_holon_assessment_warns(self) -> None:
        p = support.fresh()
        extra = copy.deepcopy(level(p))
        extra["id"] = "DY2"
        p["deYi"]["levels"].append(extra)
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("DuplicateDeYiHolon", support.soft_codes(result))

    def test_unknown_diagnostic_what_would_resolve_is_used(self) -> None:
        p = support.fresh()
        diag = level(p)["diagnostics"]["upwardAccountability"]
        diag["finding"] = "unknown"
        diag["evidence"] = []
        diag["whatWouldResolve"] = "A funding or appointment record that shows whether H2 depends on H1."
        result = support.verify(p)
        gap = next(g for g in result["gapRegister"] if g["id"] == "CASE-DEYI-DY1-upwardAccountability")
        self.assertIn("funding or appointment", gap["whatWouldFill"])
        self.assertEqual("de_yi", gap["module"])


if __name__ == "__main__":
    unittest.main()
