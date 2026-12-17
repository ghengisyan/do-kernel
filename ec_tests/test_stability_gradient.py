"""Targeted tests for the stability gradient (央化) checks."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402


class StabilityGradientHardTests(unittest.TestCase):
    def test_template_clean(self) -> None:
        result = support.verify(support.template())
        self.assertEqual(set(), support.finding_codes(result, "stability_gradient"))

    def test_core_must_be_low_entropy(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["coreEntropy"] = "high"
        result = support.verify(p)
        self.assertIn("CoreNotLowEntropy", support.hard_codes(result))

    def test_core_medium_entropy_is_soft_when_normal_direction(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["coreEntropy"] = "medium"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CoreEntropyNotLow", support.soft_codes(result))
        self.assertNotIn("CoreNotLowEntropy", support.hard_codes(result))

    def test_integration_claim_without_integration(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["integrated"] = []
        result = support.verify(p)
        self.assertIn("IntegrationClaimWithoutIntegration", support.hard_codes(result))

    def test_gradient_requires_evidence(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["evidence"] = []
        result = support.verify(p)
        self.assertIn("GradientWithoutEvidence", support.hard_codes(result))

    def test_periphery_requires_evidence(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["periphery"][0]["evidence"] = []
        result = support.verify(p)
        self.assertIn("PeripheryWithoutEvidence", support.hard_codes(result))

    def test_integrated_requires_evidence(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["integrated"][0]["evidence"] = []
        result = support.verify(p)
        self.assertIn("IntegratedWithoutEvidence", support.hard_codes(result))

    def test_arbitration_requires_evidence(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["arbitration"]["evidence"] = []
        result = support.verify(p)
        self.assertIn("ArbitrationWithoutEvidence", support.hard_codes(result))

    def test_suppression_requires_evidence(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["suppression"]["evidence"] = []
        result = support.verify(p)
        self.assertIn("SuppressionWithoutEvidence", support.hard_codes(result))

    def test_dangling_periphery_holon(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["periphery"][0]["holon"] = "H9"
        result = support.verify(p)
        self.assertIn("DanglingHolonRef", support.hard_codes(result))

    def test_dangling_core_selector(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["coreSelectorHolon"] = "H9"
        result = support.verify(p)
        self.assertIn("DanglingHolonRef", support.hard_codes(result))


class StabilityGradientSoftAndGapTests(unittest.TestCase):
    def test_core_merely_suppresses(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["arbitration"]["mode"] = "suppression"
        p["stabilityGradient"]["integrated"] = []
        p["stabilityGradient"]["suppression"] = {
            "status": "pervasive",
            "evidence": ["S1", "S2"],
        }
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CoreMerelySuppresses", support.soft_codes(result))
        self.assertIn("CASE-GRAD-SUPPRESSION", support.gap_ids(result))

    def test_gradient_inversion_is_soft(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["gradientDirection"] = "inverted"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("GradientInversion", support.soft_codes(result))

    def test_flat_gradient_is_soft(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["gradientDirection"] = "flat"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("FlatGradient", support.soft_codes(result))

    def test_periphery_not_mutating(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["periphery"][0]["entropy"] = "low"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("PeripheryNotMutating", support.soft_codes(result))

    def test_pervasive_suppression_with_integration(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["suppression"] = {"status": "pervasive", "evidence": ["S1"]}
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("SuppressionContradictsIntegrationMode", support.soft_codes(result))
        self.assertIn("PervasiveSuppression", support.soft_codes(result))
        self.assertNotIn("CoreMerelySuppresses", support.soft_codes(result))

    def test_suppression_mode_with_integration_is_flagged(self) -> None:
        p = support.fresh()
        p["stabilityGradient"]["arbitration"]["mode"] = "suppression"
        result = support.verify(p)
        self.assertIn("SuppressionWithIntegration", support.soft_codes(result))
        self.assertEqual([], result["hardErrors"])

    def test_unknown_fields_become_gaps(self) -> None:
        p = support.fresh()
        g = p["stabilityGradient"]
        g["coreEntropy"] = "unknown"
        g["gradientDirection"] = "unknown"
        g["arbitration"]["mode"] = "unknown"
        g["suppression"]["status"] = "unknown"
        g["periphery"][0]["entropy"] = "unknown"
        result = support.verify(p)
        ids = support.gap_ids(result)
        for gap_id in (
            "CASE-GRAD-CORE",
            "CASE-GRAD-DIRECTION",
            "CASE-GRAD-ARBITRATION",
            "CASE-GRAD-SUPPRESSION-STATUS",
            "CASE-GRAD-PERIPHERY-P1",
        ):
            self.assertIn(gap_id, ids)
        self.assertEqual([], result["hardErrors"])

    def test_inverted_gradient_with_medium_core_is_not_core_error(self) -> None:
        p = support.fresh()
        g = p["stabilityGradient"]
        g["gradientDirection"] = "inverted"
        g["coreEntropy"] = "high"
        result = support.verify(p)
        self.assertNotIn("CoreNotLowEntropy", support.hard_codes(result))
        self.assertIn("GradientInversion", support.soft_codes(result))


if __name__ == "__main__":
    unittest.main()
