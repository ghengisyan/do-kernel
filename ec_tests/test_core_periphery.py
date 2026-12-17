"""Targeted tests for the core-periphery (现实 / 现象 / 理论 / 论理) checks."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402


class CorePeripheryHardTests(unittest.TestCase):
    def test_template_clean(self) -> None:
        result = support.verify(support.template())
        self.assertEqual(set(), support.finding_codes(result, "core_periphery"))

    def test_premature_consensus_settled_over_open_contradiction(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["consensusStatus"] = "settled"
        result = support.verify(p)
        self.assertIn("PrematureConsensus", support.hard_codes(result))

    def test_unknown_core_claim(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["consensusCore"][0]["status"] = "unknown"
        result = support.verify(p)
        self.assertIn("UnknownCoreClaim", support.hard_codes(result))

    def test_completed_path_requires_integrated_theory(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["pathToCore"][0]["via"] = "T3"  # T3 is still a candidate
        result = support.verify(p)
        self.assertIn("CompletedPathTheoryNotIntegrated", support.hard_codes(result))
        self.assertIn("IntegratedTheoryWithoutPath", support.soft_codes(result))

    def test_dangling_references(self) -> None:
        p = support.fresh()
        cp = p["corePeriphery"]
        cp["theories"][0]["fromPhenomena"] = ["P9"]
        cp["pathToCore"][0]["to"] = "C9"
        cp["pathToCore"][1]["via"] = "T9"
        cp["contradictions"][0]["claims"] = ["T1", "X9"]
        result = support.verify(p)
        codes = support.hard_codes(result)
        for code in (
            "DanglingPhenomenonRef",
            "DanglingCoreRef",
            "DanglingTheoryRef",
            "DanglingContradictionClaimRef",
        ):
            self.assertIn(code, codes)

    def test_degenerate_contradiction(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["contradictions"][0]["claims"] = ["T1", "T1"]
        result = support.verify(p)
        self.assertIn("DegenerateContradiction", support.hard_codes(result))

    def test_contradiction_requires_evidence(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["contradictions"][0]["evidence"] = []
        result = support.verify(p)
        self.assertIn("ContradictionWithoutEvidence", support.hard_codes(result))

    def test_active_sensor_without_phenomena(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["peripheralPhenomena"] = []
        result = support.verify(p)
        self.assertIn("ActiveSensorWithoutPhenomena", support.hard_codes(result))
        self.assertIn("NoPeripheralPhenomena", support.soft_codes(result))
        self.assertIn("CASE-CP-PHENOMENA", support.gap_ids(result))

    def test_calcified_sensor_without_module_evidence(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["sensorStatus"] = "calcified"
        p["corePeriphery"]["evidence"] = []
        result = support.verify(p)
        self.assertIn("UnsupportedCorePeripheryFinding", support.hard_codes(result))
        self.assertIn("CalcifiedSensor", support.soft_codes(result))

    def test_core_claim_without_evidence(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["consensusCore"][0]["evidence"] = []
        result = support.verify(p)
        codes = support.hard_codes(result)
        self.assertIn("VerifiedWithoutEvidence", codes)
        self.assertIn("HighConfidenceWithoutEvidence", codes)

    def test_path_requires_evidence(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["pathToCore"][0]["evidence"] = []
        result = support.verify(p)
        self.assertIn("PathWithoutEvidence", support.hard_codes(result))

    def test_theory_requires_phenomenon(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["theories"][0]["fromPhenomena"] = []
        result = support.verify(p)
        self.assertIn("TheoryWithoutPhenomenon", support.hard_codes(result))


class CorePeripherySoftAndGapTests(unittest.TestCase):
    def test_integrated_theory_must_not_be_alleged(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["theories"][0]["status"] = "alleged"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("IntegratedTheoryAlleged", support.soft_codes(result))
        self.assertIn("CASE-CP-INTEGRATED-ALLEGED-T1", support.gap_ids(result))

    def test_integrated_theory_must_not_be_low_confidence(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["theories"][0]["confidence"] = "low"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("WeakIntegratedTheory", support.soft_codes(result))
        self.assertIn("CASE-CP-INTEGRATED-WEAK-T1", support.gap_ids(result))

    def test_template_integrated_theory_is_reported_and_high(self) -> None:
        p = support.fresh()
        theory = p["corePeriphery"]["theories"][0]
        self.assertEqual("reported", theory["status"])
        self.assertEqual("high", theory["confidence"])
        result = support.verify(p)
        self.assertNotIn("IntegratedTheoryAlleged", support.soft_codes(result))
        self.assertNotIn("WeakIntegratedTheory", support.soft_codes(result))

    def test_path_phenomenon_must_be_in_theory_grounding(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["theories"][0]["fromPhenomena"] = ["P2"]
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("PathPhenomenonNotInTheory", support.soft_codes(result))

    def test_open_contradiction_without_any_f6_gap(self) -> None:
        p = support.fresh()
        for hid in ("H1", "H2"):
            fc = support.holon(p, hid)["fCycle"]
            fc["modeHistory"] = fc["modeHistory"][:6]  # stop at f(5)
            fc["closures"] = []
            fc["currentMode"] = 5
            fc["cycleCount"] = 0
            fc.pop("cycleStatus", None)
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CASE-CP-NOAXIS", support.gap_ids(result))

    def test_template_open_contradiction_has_f6(self) -> None:
        result = support.verify(support.template())
        self.assertNotIn("CASE-CP-NOAXIS", support.gap_ids(result))

    def test_premature_consensus_recorded_is_soft(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["consensusStatus"] = "premature"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("PrematureConsensusRecorded", support.soft_codes(result))
        self.assertIn("CASE-CP-PREMATURE", support.gap_ids(result))

    def test_calcified_sensor_is_soft(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["sensorStatus"] = "calcified"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CalcifiedSensor", support.soft_codes(result))
        self.assertIn("CASE-CP-CALCIFIED", support.gap_ids(result))

    def test_over_absorption_is_soft(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["absorption"] = {"status": "over_absorbing", "evidence": ["S1"]}
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("OverAbsorption", support.soft_codes(result))
        self.assertIn("CASE-CP-OVERABSORPTION", support.gap_ids(result))

    def test_weak_consensus_core(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["consensusCore"][0]["confidence"] = "medium"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("WeakConsensusCore", support.soft_codes(result))

    def test_alleged_core_claim(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["consensusCore"][0]["status"] = "alleged"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("AllegedCoreClaim", support.soft_codes(result))

    def test_selectivity_unsupported_when_everything_is_integrated(self) -> None:
        p = support.fresh()
        cp = p["corePeriphery"]
        cp["theories"][1]["state"] = "integrated"  # T2
        cp["theories"][2]["state"] = "integrated"  # T3
        cp["pathToCore"][1]["status"] = "completed"  # PT2 via T3
        cp["pathToCore"].append(
            {
                "id": "PT3",
                "from": "P2",
                "via": "T2",
                "to": "C1",
                "mechanism": "论理 consolidation: T2 was tested and qualified into C1.",
                "status": "completed",
                "evidence": ["S2"],
            }
        )
        cp["contradictions"][0]["status"] = "resolved"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("SelectivityUnsupported", support.soft_codes(result))

    def test_no_path_to_core(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["pathToCore"] = []
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("NoPathToCore", support.soft_codes(result))
        self.assertIn("CASE-CP-PATH", support.gap_ids(result))
        self.assertIn("IntegratedTheoryWithoutPath", support.soft_codes(result))

    def test_completed_path_without_theory(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["pathToCore"][0]["via"] = None
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("CompletedPathWithoutTheory", support.soft_codes(result))
        self.assertIn("IntegratedTheoryWithoutPath", support.soft_codes(result))

    def test_no_theories(self) -> None:
        p = support.fresh()
        cp = p["corePeriphery"]
        cp["theories"] = []
        cp["pathToCore"] = []
        cp["contradictions"] = []
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("NoTheories", support.soft_codes(result))
        self.assertIn("CASE-CP-THEORIES", support.gap_ids(result))

    def test_no_consensus_core(self) -> None:
        p = support.fresh()
        cp = p["corePeriphery"]
        cp["consensusCore"] = []
        cp["pathToCore"] = []
        cp["contradictions"] = []
        cp["theories"][0]["state"] = "candidate"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("NoConsensusCore", support.soft_codes(result))
        self.assertIn("CASE-CP-CORE", support.gap_ids(result))

    def test_confidence_inversion_is_soft(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["confidenceGradient"] = "inverted"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("ConfidenceInversion", support.soft_codes(result))

    def test_flat_confidence_gradient_is_soft(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["confidenceGradient"] = "flat"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("FlatConfidenceGradient", support.soft_codes(result))

    def test_no_confidence_gradient_observed(self) -> None:
        p = support.fresh()
        for theory in p["corePeriphery"]["theories"]:
            theory["confidence"] = "high"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("NoConfidenceGradientObserved", support.soft_codes(result))

    def test_contested_status_without_contest(self) -> None:
        p = support.fresh()
        cp = p["corePeriphery"]
        cp["contradictions"] = []
        cp["theories"][2]["state"] = "rejected"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("ContestedStatusWithoutContest", support.soft_codes(result))

    def test_unknown_statuses_become_gaps(self) -> None:
        p = support.fresh()
        cp = p["corePeriphery"]
        cp["consensusStatus"] = "unknown"
        cp["sensorStatus"] = "unknown"
        cp["absorption"] = {"status": "unknown", "evidence": []}
        cp["confidenceGradient"] = "unknown"
        result = support.verify(p)
        ids = support.gap_ids(result)
        for gap_id in (
            "CASE-CP-CONSENSUS",
            "CASE-CP-SENSOR",
            "CASE-CP-ABSORPTION",
            "CASE-CP-CONFIDENCE",
        ):
            self.assertIn(gap_id, ids)
        self.assertEqual([], result["hardErrors"])


if __name__ == "__main__":
    unittest.main()
