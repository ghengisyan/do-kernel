"""Targeted tests for macrosystemic consensus (宏观系体 / SISO / MS f(2)) checks."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402


def ms(payload: dict) -> dict:
    return payload["macrosystemicConsensus"]


class MacroHardTests(unittest.TestCase):
    def test_template_clean(self) -> None:
        result = support.verify(support.template())
        self.assertEqual(set(), support.finding_codes(result, "macrosystemic_consensus"))

    def test_template_contested_claim_gap(self) -> None:
        result = support.verify(support.template())
        self.assertIn("CASE-MS-CONTESTED-MS2", support.gap_ids(result))

    def test_single_perspective_presented_as_ms_f2(self) -> None:
        p = support.fresh()
        f2 = ms(p)["f2"]
        f2["agentF2s"] = [f2["agentF2s"][0]]
        f2["systemicReactions"] = ["R6: transport schedule shifts under the new load"]
        f2["msF2Union"] = [
            "R1: report the stockout upward",
            "R2: reallocate local stock",
            "R6: transport schedule shifts under the new load",
        ]
        result = support.verify(p)
        self.assertIn("SinglePerspectiveAsMsF2", support.hard_codes(result))
        self.assertNotIn("IncompleteMsF2", support.hard_codes(result))
        self.assertEqual([], result["softWarnings"])

    def test_incomplete_union_when_claims_complete(self) -> None:
        p = support.fresh()
        f2 = ms(p)["f2"]
        f2["msF2Union"] = f2["msF2Union"][:-1]  # drop R7, still claimsComplete=True
        result = support.verify(p)
        self.assertIn("IncompleteMsF2", support.hard_codes(result))
        self.assertNotIn("PerspectiveTruncation", support.soft_codes(result))

    def test_ms_native_requires_causal_model(self) -> None:
        p = support.fresh()
        ms(p)["f2"]["basis"] = "ms_native"
        result = support.verify(p)
        self.assertIn("MsNativeF2Unsupported", support.hard_codes(result))
        self.assertNotIn("SinglePerspectiveAsMsF2", support.hard_codes(result))

    def test_ms_native_with_causal_model_is_allowed(self) -> None:
        p = support.fresh()
        ms(p)["f2"]["basis"] = "ms_native"
        ms(p)["f2"]["causalModel"] = "A four-node allocation model calibrated to the two direct datasets."
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])

    def test_agent_f2_requires_evidence(self) -> None:
        p = support.fresh()
        ms(p)["f2"]["agentF2s"][0]["evidence"] = []
        result = support.verify(p)
        self.assertIn("AgentF2WithoutEvidence", support.hard_codes(result))

    def test_ms_f2_requires_evidence(self) -> None:
        p = support.fresh()
        ms(p)["f2"]["evidence"] = []
        result = support.verify(p)
        self.assertIn("MsF2WithoutEvidence", support.hard_codes(result))

    def test_untranslated_foreign_why(self) -> None:
        p = support.fresh()
        ms(p)["whyImports"][0]["translated"] = False
        result = support.verify(p)
        self.assertIn("UntranslatedForeignWhy", support.hard_codes(result))

    def test_empty_why_translation(self) -> None:
        p = support.fresh()
        ms(p)["whyImports"][0]["translation"] = ""
        result = support.verify(p)
        self.assertIn("EmptyWhyTranslation", support.hard_codes(result))

    def test_why_import_requires_evidence(self) -> None:
        p = support.fresh()
        ms(p)["whyImports"][0]["evidence"] = []
        result = support.verify(p)
        self.assertIn("WhyImportWithoutEvidence", support.hard_codes(result))

    def test_empty_why_imports_allowed(self) -> None:
        p = support.fresh()
        ms(p)["whyImports"] = []
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])

    def test_siso_overclaim(self) -> None:
        p = support.fresh()
        ms(p)["siso"]["input"] = {
            "description": "An uncorroborated account of the allocation rule.",
            "status": "alleged",
            "evidence": ["S1"],
        }
        result = support.verify(p)
        self.assertIn("SisoOverclaim", support.hard_codes(result))

    def test_siso_both_unknown_is_gap_only(self) -> None:
        p = support.fresh()
        ms(p)["siso"]["input"] = {"description": "Unknown input.", "status": "unknown", "evidence": []}
        ms(p)["siso"]["output"] = {"description": "Unknown output.", "status": "unknown", "evidence": []}
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertIn("CASE-MS-SISO", support.gap_ids(result))

    def test_siso_requires_evidence(self) -> None:
        p = support.fresh()
        ms(p)["siso"]["input"]["evidence"] = []
        result = support.verify(p)
        self.assertIn("SisoWithoutEvidence", support.hard_codes(result))

    def test_region_mismatch(self) -> None:
        p = support.fresh()
        ms(p)["claims"][0]["region"] = "contested"
        result = support.verify(p)
        self.assertIn("MsRegionMismatch", support.hard_codes(result))

    def test_unclassified_claim(self) -> None:
        p = support.fresh()
        ms(p)["regions"]["periphery"] = []
        result = support.verify(p)
        self.assertIn("UnclassifiedMsClaim", support.hard_codes(result))
        self.assertIn("CASE-MS-PERIPHERY", support.gap_ids(result))

    def test_dangling_region_reference(self) -> None:
        p = support.fresh()
        ms(p)["regions"]["core"].append("MS9")
        result = support.verify(p)
        self.assertIn("DanglingMsClaimRef", support.hard_codes(result))

    def test_claim_in_multiple_regions(self) -> None:
        p = support.fresh()
        ms(p)["regions"]["core"].append("MS2")
        result = support.verify(p)
        self.assertIn("MsClaimInMultipleRegions", support.hard_codes(result))
        self.assertIn("MsRegionMismatch", support.hard_codes(result))

    def test_unknown_core_claim(self) -> None:
        p = support.fresh()
        ms(p)["claims"][0]["status"] = "unknown"
        result = support.verify(p)
        self.assertIn("MsUnknownCoreClaim", support.hard_codes(result))

    def test_core_claim_without_evidence(self) -> None:
        p = support.fresh()
        claim = ms(p)["claims"][0]
        claim["status"] = "alleged"
        claim["confidence"] = "low"
        claim["evidence"] = []
        result = support.verify(p)
        self.assertIn("MsCoreClaimWithoutEvidence", support.hard_codes(result))

    def test_dangling_agent_holon(self) -> None:
        p = support.fresh()
        ms(p)["f2"]["agentF2s"][0]["agentHolon"] = "H9"
        result = support.verify(p)
        self.assertIn("DanglingHolonRef", support.hard_codes(result))

    def test_duplicate_claim_id(self) -> None:
        p = support.fresh()
        ms(p)["claims"][1]["id"] = "MS1"
        result = support.verify(p)
        self.assertIn("DuplicateId", support.hard_codes(result))


class MacroSoftAndGapTests(unittest.TestCase):
    def test_claims_complete_false_without_missing_reactions_is_gap(self) -> None:
        p = support.fresh()
        ms(p)["f2"]["claimsComplete"] = False
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertIn("CASE-MS-PERSPECTIVE", support.gap_ids(result))
        gap = next(g for g in result["gapRegister"] if g["id"] == "CASE-MS-PERSPECTIVE")
        self.assertIn("claimsComplete is false", gap["gap"])

    def test_contested_alleged_claim_gets_gap(self) -> None:
        result = support.verify(support.template())
        self.assertIn("CASE-MS-CONTESTED-MS2", support.gap_ids(result))

    def test_contested_verified_claim_gets_no_contested_gap(self) -> None:
        p = support.fresh()
        ms(p)["claims"][1]["status"] = "verified"
        ms(p)["claims"][1]["confidence"] = "high"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertNotIn("CASE-MS-CONTESTED-MS2", support.gap_ids(result))

    def test_reported_claim_in_contested_region_is_not_a_factual_gap(self) -> None:
        p = support.fresh()
        ms(p)["claims"][1]["status"] = "reported"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertNotIn("CASE-MS-CONTESTED-MS2", support.gap_ids(result))

    def test_siso_reported_ranks_between_alleged_and_verified(self) -> None:
        p = support.fresh()
        ms(p)["siso"]["input"] = {
            "description": "Professional reporting only.",
            "status": "reported",
            "evidence": ["S1"],
        }
        ms(p)["siso"]["output"] = {
            "description": "A verified output from reported input.",
            "status": "verified",
            "evidence": ["S1"],
        }
        result = support.verify(p)
        self.assertIn("SisoOverclaim", support.hard_codes(result))

        p = support.fresh()
        ms(p)["siso"]["output"] = {
            "description": "A reported output from a verified input.",
            "status": "reported",
            "evidence": ["S1"],
        }
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])

    def test_truncated_union_is_soft_and_gap(self) -> None:
        p = support.fresh()
        f2 = ms(p)["f2"]
        f2["msF2Union"] = f2["msF2Union"][:-1]  # drop R7
        f2["claimsComplete"] = False
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("PerspectiveTruncation", support.soft_codes(result))
        self.assertIn("CASE-MS-PERSPECTIVE", support.gap_ids(result))

    def test_unlabeled_union_reaction_is_soft(self) -> None:
        p = support.fresh()
        ms(p)["f2"]["msF2Union"].append("R9: an unattributed systemic effect")
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("UnlabeledMsF2Reaction", support.soft_codes(result))

    def test_no_systemic_reactions_is_soft(self) -> None:
        p = support.fresh()
        f2 = ms(p)["f2"]
        f2["systemicReactions"] = []
        f2["msF2Union"] = f2["msF2Union"][:5]
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("NoSystemicReactions", support.soft_codes(result))

    def test_duplicate_agent_perspective(self) -> None:
        p = support.fresh()
        f2 = ms(p)["f2"]
        f2["agentF2s"].append(
            {"agentHolon": "H2", "reactions": ["R5: revise the shared selection criterion and absorb the contradiction"], "evidence": ["S2"]}
        )
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("DuplicateAgentF2", support.soft_codes(result))

    def test_core_claim_alleged_and_high_confidence(self) -> None:
        p = support.fresh()
        ms(p)["claims"][0]["status"] = "alleged"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("MsAllegedCoreClaim", support.soft_codes(result))
        self.assertIn("MsHighConfidenceAlleged", support.soft_codes(result))

    def test_weak_core_claim(self) -> None:
        p = support.fresh()
        ms(p)["claims"][0]["confidence"] = "medium"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("MsWeakCoreClaim", support.soft_codes(result))

    def test_high_confidence_alleged_claim(self) -> None:
        p = support.fresh()
        ms(p)["claims"][1]["confidence"] = "high"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("MsHighConfidenceAlleged", support.soft_codes(result))

    def test_no_core_claims(self) -> None:
        p = support.fresh()
        regions = ms(p)["regions"]
        regions["core"] = []
        regions["contested"] = ["MS1", "MS2"]
        ms(p)["claims"][0]["region"] = "contested"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("NoMsCoreClaims", support.soft_codes(result))
        self.assertIn("CASE-MS-CORE", support.gap_ids(result))


if __name__ == "__main__":
    unittest.main()
