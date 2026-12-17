"""Targeted tests for pin-mu (牝牡) selection checks."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402


class PinMuHardTests(unittest.TestCase):
    def test_template_clean(self) -> None:
        result = support.verify(support.template())
        self.assertEqual(set(), support.finding_codes(result, "pin_mu"))

    def test_no_selector(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["selector"] = None
        entry["selectorHolon"] = None
        result = support.verify(p)
        self.assertIn("NoSelector", support.hard_codes(result))

    def test_blank_selector_with_holon_still_errors(self) -> None:
        p = support.fresh()
        support.pinmu(p)["selector"] = "   "
        result = support.verify(p)
        self.assertIn("NoSelector", support.hard_codes(result))

    def test_selection_without_criterion(self) -> None:
        p = support.fresh()
        support.pinmu(p)["criterion"] = ""
        result = support.verify(p)
        self.assertIn("SelectionWithoutCriterion", support.hard_codes(result))

    def test_unclassified_selectee(self) -> None:
        p = support.fresh()
        support.pinmu(p)["selected"] = []
        result = support.verify(p)
        self.assertIn("UnclassifiedSelectee", support.hard_codes(result))

    def test_overlapping_outcome_lists(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["selected"] = ["T1"]
        entry["rejected"] = ["T1", "T2"]
        result = support.verify(p)
        self.assertIn("OverlappingSelectionOutcome", support.hard_codes(result))

    def test_mixed_outcome_requires_two_lists(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["outcome"] = "mixed"
        entry["selected"] = ["T1"]
        entry["rejected"] = []
        entry["pending"] = []
        result = support.verify(p)
        self.assertIn("OutcomeListMismatch", support.hard_codes(result))

    def test_selector_is_selectee(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["selectee"] = "H2"
        entry["selected"] = ["H2"]
        entry["rejected"] = ["T2"]
        entry["pending"] = ["T3"]
        result = support.verify(p)
        self.assertIn("SelectorIsSelectee", support.hard_codes(result))

    def test_selector_is_selectee_via_holons(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["selecteeHolon"] = "H2"
        entry["selected"] = ["T1"]
        result = support.verify(p)
        self.assertIn("SelectorIsSelectee", support.hard_codes(result))

    def test_inversion_without_evidence(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["direction"] = "variation_selects_core"
        entry["evidence"] = []
        result = support.verify(p)
        self.assertIn("UnsupportedSelectionFinding", support.hard_codes(result))
        self.assertIn("SelectionWithoutEvidence", support.hard_codes(result))

    def test_capture_observed_without_evidence(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["capture"] = {"status": "observed", "evidence": []}
        result = support.verify(p)
        self.assertIn("UnsupportedSelectionFinding", support.hard_codes(result))

    def test_outcome_contradicts_theory_state(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["outcome"] = "rejected"
        entry["selected"] = []
        entry["rejected"] = ["T1"]
        entry["pending"] = ["T2", "T3"]
        result = support.verify(p)
        self.assertIn("SelectorStateContradiction", support.hard_codes(result))

    def test_pending_outcome_contradicts_integrated_theory(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["outcome"] = "pending"
        entry["selected"] = ["T2"]
        entry["rejected"] = []
        entry["pending"] = ["T1", "T3"]
        result = support.verify(p)
        self.assertIn("SelectorStateContradiction", support.hard_codes(result))

    def test_dangling_selector_holon(self) -> None:
        p = support.fresh()
        support.pinmu(p)["selectorHolon"] = "H9"
        result = support.verify(p)
        self.assertIn("DanglingHolonRef", support.hard_codes(result))


class PinMuSoftAndGapTests(unittest.TestCase):
    def test_criterion_without_evidence(self) -> None:
        p = support.fresh()
        support.pinmu(p)["criterionEvidence"] = []
        result = support.verify(p)
        self.assertIn("CriterionWithoutEvidence", support.soft_codes(result))
        self.assertEqual([], result["hardErrors"])

    def test_selector_inversion_is_soft(self) -> None:
        p = support.fresh()
        support.pinmu(p)["direction"] = "variation_selects_core"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("SelectorInversion", support.soft_codes(result))
        self.assertEqual("warnings", result["structuralStatus"])

    def test_selector_capture_is_soft(self) -> None:
        p = support.fresh()
        support.pinmu(p)["capture"] = {"status": "observed", "evidence": ["S1"]}
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("SelectorCapture", support.soft_codes(result))

    def test_capture_not_observed_without_evidence(self) -> None:
        p = support.fresh()
        support.pinmu(p)["capture"] = {"status": "not_observed", "evidence": []}
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CaptureAssuranceUnsupported", support.soft_codes(result))

    def test_capture_unknown_gap(self) -> None:
        p = support.fresh()
        support.pinmu(p)["capture"] = {"status": "unknown", "evidence": []}
        result = support.verify(p)
        self.assertIn("CASE-PINMU-PM1-CAPTURE", support.gap_ids(result))

    def test_direction_unknown_gap(self) -> None:
        p = support.fresh()
        support.pinmu(p)["direction"] = "unknown"
        result = support.verify(p)
        self.assertIn("CASE-PINMU-PM1-DIRECTION", support.gap_ids(result))

    def test_outcome_unknown_gap(self) -> None:
        p = support.fresh()
        support.pinmu(p)["outcome"] = "unknown"
        result = support.verify(p)
        self.assertIn("CASE-PINMU-PM1-OUTCOME", support.gap_ids(result))
        self.assertEqual([], result["hardErrors"])

    def test_selector_outside_declared_core(self) -> None:
        p = support.fresh()
        support.pinmu(p).pop("selectorScope", None)
        p["stabilityGradient"]["coreSelectorHolon"] = "H1"
        result = support.verify(p)
        self.assertIn("SelectorOutsideDeclaredCore", support.soft_codes(result))

    def test_delegated_selector_descendant_is_allowed(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["selector"] = "H1"
        entry["selectorHolon"] = "H1"
        entry["selectorScope"] = "delegated"
        result = support.verify(p)
        self.assertNotIn("SelectorOutsideDeclaredCore", support.soft_codes(result))
        self.assertEqual([], result["hardErrors"])

    def test_core_scope_must_match_core_holon(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["selector"] = "H1"
        entry["selectorHolon"] = "H1"
        entry["selectorScope"] = "core"
        result = support.verify(p)
        self.assertIn("SelectorScopeMismatch", support.hard_codes(result))

    def test_external_scope_with_core_holon_is_mismatch(self) -> None:
        p = support.fresh()
        support.pinmu(p)["selectorScope"] = "external"  # selectorHolon is H2 (the core)
        result = support.verify(p)
        self.assertIn("SelectorScopeMismatch", support.hard_codes(result))
        self.assertIn("CASE-PINMU-PM1-EXTERNAL", support.gap_ids(result))

    def test_external_scope_with_null_holon_is_gap_not_warning(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["selector"] = "External selector (test)"
        entry["selectorHolon"] = None
        entry["selectorScope"] = "external"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertIn("CASE-PINMU-PM1-EXTERNAL", support.gap_ids(result))
        self.assertNotIn("SelectorScopeUnspecified", support.soft_codes(result))

    def test_missing_scope_and_holon_warns(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["selector"] = "A named selector without a holon"
        entry["selectorHolon"] = None
        entry.pop("selectorScope", None)
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("SelectorScopeUnspecified", support.soft_codes(result))

    def test_capture_basis_or_note_satisfies_negative_assurance(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["capture"] = {
            "status": "not_observed",
            "evidence": [],
            "basis": "Checked appointment, funding, and information channels.",
        }
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertNotIn("CaptureAssuranceUnsupported", support.soft_codes(result))

    def test_capture_evidence_alone_does_not_assure_absence(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["capture"] = {"status": "not_observed", "evidence": ["S1"]}
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CaptureAssuranceUnsupported", support.soft_codes(result))

    def test_selector_blank_and_holon_absent(self) -> None:
        p = support.fresh()
        entry = support.pinmu(p)
        entry["selector"] = None
        entry["selectorHolon"] = None
        report = support.run_module("pin_mu", p)
        self.assertIn("NoSelector", support.report_codes(report, "error"))


if __name__ == "__main__":
    unittest.main()
