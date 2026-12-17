"""Tests for cross-cutting evidence discipline, case hygiene, and the language lint."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402


class EvidenceHardTests(unittest.TestCase):
    def test_template_clean(self) -> None:
        result = support.verify(support.template())
        self.assertEqual(set(), support.finding_codes(result, "evidence"))

    def test_dangling_evidence_ref(self) -> None:
        p = support.fresh()
        support.event(p, "E1")["evidence"] = ["S9"]
        result = support.verify(p)
        self.assertIn("DanglingEvidenceRef", support.hard_codes(result))

    def test_dangling_criterion_evidence(self) -> None:
        p = support.fresh()
        support.pinmu(p)["criterionEvidence"] = ["S9"]
        result = support.verify(p)
        self.assertIn("DanglingEvidenceRef", support.hard_codes(result))

    def test_unknown_evidence_token(self) -> None:
        p = support.fresh()
        support.event(p, "E1")["evidence"] = ["Unknown"]
        result = support.verify(p)
        self.assertIn("UnknownEvidenceToken", support.hard_codes(result))
        self.assertNotIn("DanglingEvidenceRef", support.hard_codes(result))

    def test_verified_without_evidence(self) -> None:
        p = support.fresh()
        support.event(p, "E1")["evidence"] = []
        result = support.verify(p)
        self.assertIn("VerifiedWithoutEvidence", support.hard_codes(result))

    def test_high_confidence_without_evidence(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["consensusCore"][0]["evidence"] = []
        result = support.verify(p)
        codes = support.hard_codes(result)
        self.assertIn("HighConfidenceWithoutEvidence", codes)
        self.assertIn("VerifiedWithoutEvidence", codes)

    def test_invalid_case_timestamp(self) -> None:
        p = support.fresh()
        p["case"]["asOf"] = "not-a-date"
        result = support.verify(p)
        self.assertIn("InvalidTimestamp", support.hard_codes(result))

    def test_invalid_source_accessed_timestamp(self) -> None:
        p = support.fresh()
        p["sources"][0]["accessed"] = "not-a-date"
        result = support.verify(p)
        self.assertIn("InvalidTimestamp", support.hard_codes(result))

    def test_duplicate_source_id(self) -> None:
        p = support.fresh()
        p["sources"].append(copy.deepcopy(p["sources"][0]))
        result = support.verify(p)
        self.assertIn("DuplicateId", support.hard_codes(result))

    def test_kernel_proves_phrase(self) -> None:
        p = support.fresh()
        p["case"]["claimScope"] = "The kernel proves that the allocation rule caused the shortage."
        result = support.verify(p)
        self.assertIn("KernelProvesPhrase", support.hard_codes(result))

    def test_kernel_proves_phrase_negated_is_allowed(self) -> None:
        p = support.fresh()
        p["case"]["claimScope"] = (
            "This payload does not claim that the kernel proves the case; it states what the record shows."
        )
        result = support.verify(p)
        self.assertNotIn("KernelProvesPhrase", support.hard_codes(result))

    def test_motive_guilt_as_verified_claim_is_hard(self) -> None:
        p = support.fresh()
        p["macrosystemicConsensus"]["claims"][0]["statement"] = "The allocation officer is guilty of hoarding."
        result = support.verify(p)
        self.assertIn("MotiveGuiltAsVerified", support.hard_codes(result))

    def test_forbidden_field_direct_check(self) -> None:
        p = support.fresh()
        p["case"]["legitimacyScore"] = 0.9
        report = support.run_module("evidence", p)
        self.assertIn("ForbiddenField", support.report_codes(report, "error"))
        result = support.verify(p)
        self.assertIn("SchemaViolation", support.hard_codes(result))

    def test_auto_publish_field_direct_check(self) -> None:
        p = support.fresh()
        p["case"]["autoPublish"] = True
        report = support.run_module("evidence", p)
        self.assertIn("ForbiddenField", support.report_codes(report, "error"))

    def test_duplicate_unknown_id(self) -> None:
        p = support.fresh()
        p["unknowns"][1]["id"] = "U1"
        result = support.verify(p)
        self.assertIn("DuplicateId", support.hard_codes(result))

    def test_duplicate_falsifier_id(self) -> None:
        p = support.fresh()
        p["falsifiers"][1]["id"] = "F1"
        result = support.verify(p)
        self.assertIn("DuplicateId", support.hard_codes(result))


class EvidenceSoftAndGapTests(unittest.TestCase):
    def test_reported_claim_requires_a_source(self) -> None:
        p = support.fresh()
        support.event(p, "E1")["status"] = "reported"
        support.event(p, "E1")["evidence"] = []
        result = support.verify(p)
        self.assertIn("ReportedWithoutEvidence", support.hard_codes(result))
        self.assertNotIn("VerifiedWithoutEvidence", support.hard_codes(result))

    def test_reported_claim_with_secondary_source_gets_no_indirect_warning(self) -> None:
        p = support.fresh()
        support.event(p, "E2")["status"] = "reported"
        p["sources"][0]["direct"] = False  # S1
        support.event(p, "E2")["evidence"] = ["S1"]
        # E2 is now reported with only a direct:false source; it must not warn itself.
        findings = support.run_module("evidence", p).findings
        e2_codes = {f.code for f in findings if f.subject == "E2"}
        self.assertNotIn("IndirectOnlyEvidence", e2_codes)
        self.assertNotIn("ReportedWithoutEvidence", e2_codes)
        self.assertNotIn("AllegedWithoutEvidence", e2_codes)

    def test_negation_window_covers_colon_list(self) -> None:
        # Regression for the Chen case false positive: "does not claim: ..., or that the kernel
        # establishes ..." with the negation more than 64 chars before the match.
        p = support.fresh()
        p["case"]["claimScope"] = (
            "This payload does not claim: guilt, motive, the actual trigger, the outcome, or that "
            "the kernel establishes truth or legitimacy."
        )
        result = support.verify(p)
        self.assertNotIn("KernelProvesPhrase", support.hard_codes(result))
        self.assertNotIn("MotiveOrGuiltLanguage", support.soft_codes(result))
        self.assertNotIn("ScoreLanguage", support.soft_codes(result))

    def test_alleged_without_evidence(self) -> None:
        p = support.fresh()
        p["corePeriphery"]["theories"][1]["evidence"] = []  # T2 is alleged
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("AllegedWithoutEvidence", support.soft_codes(result))

    def test_indirect_only_evidence(self) -> None:
        p = support.fresh()
        p["sources"][0]["direct"] = False
        p["sources"][1]["direct"] = False
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("IndirectOnlyEvidence", support.soft_codes(result))
        self.assertNotIn("NoDirectSource", support.soft_codes(result))

    def test_no_direct_source(self) -> None:
        p = support.fresh()
        for source in p["sources"]:
            source["direct"] = False
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("NoDirectSource", support.soft_codes(result))

    def test_motive_language_in_case_limits_is_soft(self) -> None:
        p = support.fresh()
        p["case"]["limits"].append("The official acted from a corrupt motive.")
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("MotiveOrGuiltLanguage", support.soft_codes(result))

    def test_motive_guilt_negation_is_exempt(self) -> None:
        p = support.fresh()
        p["case"]["limits"] = ["The record does not assert guilt or motive."]
        result = support.verify(p)
        self.assertNotIn("MotiveOrGuiltLanguage", support.soft_codes(result))
        self.assertNotIn("MotiveGuiltAsVerified", support.hard_codes(result))

    def test_score_language_is_soft(self) -> None:
        p = support.fresh()
        p["case"]["limits"] = ["This case assigns a legitimacy score to the ministry."]
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("ScoreLanguage", support.soft_codes(result))

    def test_score_language_negation_is_exempt(self) -> None:
        p = support.fresh()
        p["case"]["limits"] = ["This case assigns no legitimacy score and no De score."]
        result = support.verify(p)
        self.assertNotIn("ScoreLanguage", support.soft_codes(result))

    def test_vague_falsifier(self) -> None:
        p = support.fresh()
        p["falsifiers"][0]["test"] = "More research is needed."
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertIn("VagueFalsifier", support.soft_codes(result))

    def test_short_falsifier_is_vague(self) -> None:
        p = support.fresh()
        p["falsifiers"][0]["test"] = "Check records."
        result = support.verify(p)
        self.assertIn("VagueFalsifier", support.soft_codes(result))

    def test_unknown_becomes_case_gap(self) -> None:
        p = support.fresh()
        result = support.verify(p)
        gap = next(g for g in result["gapRegister"] if g["id"] == "CASE-UNK-U1")
        payload_gap = p["unknowns"][0]
        self.assertEqual("case", gap["source"])
        self.assertEqual("core_periphery", gap["module"])
        self.assertEqual("empirical", gap["type"])
        self.assertEqual(payload_gap["question"], gap["gap"])
        self.assertEqual(payload_gap["whatWouldResolve"], gap["whatWouldFill"])
        self.assertEqual(["core_periphery"], gap["blocks"])

    def test_unknown_custom_module_and_type(self) -> None:
        p = support.fresh()
        p["unknowns"][0]["module"] = "evidence"
        p["unknowns"][0]["type"] = "institutional"
        result = support.verify(p)
        gap = next(g for g in result["gapRegister"] if g["id"] == "CASE-UNK-U1")
        self.assertEqual("evidence", gap["module"])
        self.assertEqual("institutional", gap["type"])


if __name__ == "__main__":
    unittest.main()
