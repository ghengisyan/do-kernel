"""Consistency tests across the check registry, keyword registry, gap register, and docs."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402
from ec_kernel.checks import CHECKS, MODULE_IDS  # noqa: E402
from ec_kernel.gaps import static_gaps  # noqa: E402
from ec_kernel.keywords import KEYWORDS, KEYWORDS_BY_ID, all_codes  # noqa: E402

ROOT = support.ROOT
CHECK_SOURCES = sorted((ROOT / "ec_kernel" / "checks").glob("*.py")) + sorted((ROOT / "ec_kernel").glob("verify.py"))
DOC_PATHS = {
    "readme": ROOT / "docs" / "ec" / "README.md",
    "status": ROOT / "docs" / "ec" / "STATUS.md",
    "authors": ROOT / "docs" / "ec" / "AUTHORS.md",
    "changelog": ROOT / "docs" / "ec" / "CHANGELOG.md",
    "ec_kernel": ROOT / "references" / "ec" / "EC_KERNEL.md",
    "f_steps": ROOT / "references" / "ec" / "F_STEPS.md",
    "keywords": ROOT / "references" / "ec" / "KEYWORDS.md",
    "template_readme": ROOT / "examples" / "ec" / "_template" / "README.md",
    "critic_review": ROOT / "reviews" / "ec" / "critic-chen-jining.md",
    "kernel_response": ROOT / "reviews" / "ec" / "kernel-response.md",
}
VALID_GAP_MODULES = {
    "nested_loop",
    "pin_mu",
    "stability_gradient",
    "core_periphery",
    "de_yi",
    "macrosystemic_consensus",
    "evidence",
    "kernel",
}
VALID_GAP_TYPES = {"empirical", "conceptual", "normative", "institutional", "reflexive"}


class RegistryTests(unittest.TestCase):
    def test_keyword_modules_match_check_modules(self) -> None:
        self.assertEqual(list(MODULE_IDS), [entry["id"] for entry in KEYWORDS])
        self.assertEqual(
            {"nested_loop", "pin_mu", "stability_gradient", "core_periphery", "de_yi", "macrosystemic_consensus", "evidence"},
            set(MODULE_IDS),
        )
        self.assertEqual(len(CHECKS), len(MODULE_IDS))

    def test_registry_codes_match_emitted_codes(self) -> None:
        pattern = re.compile(r'report\.(error|warning)\(\s*"([A-Za-z0-9_]+)"')
        emitted_hard: set[str] = set()
        emitted_soft: set[str] = set()
        for source in CHECK_SOURCES:
            text = source.read_text(encoding="utf-8")
            for severity, code in pattern.findall(text):
                if severity == "error":
                    emitted_hard.add(code)
                else:
                    emitted_soft.add(code)
        # SchemaViolation is emitted by verify.py as a Finding, not via ModuleReport; schema
        # validation is not one of the seven keyword/evidence modules.
        emitted_hard.discard("SchemaViolation")
        self.assertEqual(all_codes("hard"), emitted_hard)
        self.assertEqual(all_codes("soft"), emitted_soft)

    def test_every_module_has_a_source_file(self) -> None:
        checks_dir = ROOT / "ec_kernel" / "checks"
        for module_id in MODULE_IDS:
            self.assertTrue((checks_dir / f"{module_id}.py").exists(), module_id)

    def test_no_code_is_listed_twice_within_a_module(self) -> None:
        for entry in KEYWORDS:
            for kind in ("hard_codes", "soft_codes"):
                codes = entry[kind]
                self.assertEqual(len(codes), len(set(codes)), f"{entry['id']} {kind} has duplicates")
                self.assertEqual(set(), set(entry["hard_codes"]) & set(entry["soft_codes"]), entry["id"])

    def test_static_gaps_are_well_formed(self) -> None:
        gaps = static_gaps()
        self.assertEqual(27, len(gaps))
        ids = [g.id for g in gaps]
        self.assertEqual(len(ids), len(set(ids)))
        for gap in gaps:
            self.assertIn(gap.module, VALID_GAP_MODULES)
            self.assertIn(gap.type, VALID_GAP_TYPES)
            self.assertEqual("open", gap.status)
            self.assertEqual("static", gap.source)
            self.assertTrue(gap.gap)
            self.assertTrue(gap.whatWouldFill)
            self.assertTrue(gap.blocks)

    def test_keyword_gap_ids_exist_and_match_module(self) -> None:
        gaps_by_id = {g.id: g for g in static_gaps()}
        for entry in KEYWORDS:
            self.assertTrue(entry["gap_ids"], entry["id"])
            for gap_id in entry["gap_ids"]:
                self.assertIn(gap_id, gaps_by_id, f"{entry['id']} references unknown gap {gap_id}")
                self.assertEqual(entry["id"], gaps_by_id[gap_id].module)

    def test_required_docs_exist(self) -> None:
        for name, path in DOC_PATHS.items():
            self.assertTrue(path.exists(), f"{name} missing: {path}")
            self.assertGreater(path.stat().st_size, 200, f"{name} is suspiciously small")

    def test_keywords_doc_covers_registry(self) -> None:
        doc = DOC_PATHS["keywords"].read_text(encoding="utf-8")
        for entry in KEYWORDS:
            self.assertIn(entry["id"], doc)
            self.assertIn(entry["name"], doc)
            for code in entry["hard_codes"] + entry["soft_codes"]:
                self.assertIn(code, doc, f"{code} missing from KEYWORDS.md")

    def test_authors_correction(self) -> None:
        authors = DOC_PATHS["authors"].read_text(encoding="utf-8")
        readme = DOC_PATHS["readme"].read_text(encoding="utf-8")
        self.assertIn("Lin Suwen", authors)
        self.assertIn("林素问", authors)
        self.assertIn("provisional", authors.lower())
        self.assertIn("The kernel is a method. The essay is authored by Lin Suwen.", authors)
        self.assertIn("Kairos Vale", authors)  # named as a separate voice
        self.assertIn("The Plain Questions — EC Kernel Essays", authors)
        self.assertIn("EC Commentary", authors)
        self.assertIn("shared umbrella", authors.lower())
        self.assertIn("Lin Suwen", readme)
        self.assertNotIn("EC byline:** [Kairos", readme)
        self.assertIn("The Plain Questions — EC Kernel Essays", readme)
        self.assertIn("EC Commentary", readme)
        self.assertIn("Kairos Vale", readme)
        self.assertIn("female", authors.lower())

    def test_readme_covers_six_modules_and_alpha(self) -> None:
        readme = DOC_PATHS["readme"].read_text(encoding="utf-8")
        for term in (
            "Nested async loop",
            "Pin mu",
            "Stability gradient",
            "Core–periphery",
            "De-Yi loop",
            "Macrosystemic consensus",
            "ALPHA",
            "does not prove",
            "DO Kernel",
            "Lin Suwen",
            "no legitimacy score",
            "auto-publish",
            "open f-cycle",
            "nested asynchronous",
            "ECKernel.lean",
            "paired DO",
            "reported",
            "cycleStatus",
            "selectorScope",
        ):
            self.assertIn(term, readme, term)

    def test_status_covers_beta_exit_and_lean_gap(self) -> None:
        status = DOC_PATHS["status"].read_text(encoding="utf-8")
        self.assertIn("Beta exit criteria", status)
        self.assertIn("Lean", status)
        self.assertIn("alpha", status.lower())
        self.assertIn("The Plain Questions — EC Kernel Essays", status)
        self.assertIn("EC Commentary", status)
        self.assertIn("deferred", status.lower())
        self.assertIn("critic", status.lower())

    def test_fsteps_discloses_f1_and_f6_tensions(self) -> None:
        fsteps = DOC_PATHS["f_steps"].read_text(encoding="utf-8")
        self.assertIn("f(1)", fsteps)
        self.assertIn("f(6)", fsteps)
        self.assertIn("乾", fsteps)
        self.assertIn("兑", fsteps)
        self.assertIn("tension", fsteps.lower())

    def test_kernel_response_covers_critic_items(self) -> None:
        response = DOC_PATHS["kernel_response"].read_text(encoding="utf-8")
        for term in (
            "CoreNotLowEntropy",
            "CASE-MS-CONTESTED",
            "CaptureAssuranceUnsupported",
            "IndirectOnlyEvidence",
            "VagueFalsifier",
            "time-of-day",
            "reported",
            "selectorScope",
            "cycleStatus",
            "claimsComplete",
            "IntegratedTheoryAlleged",
            "CASE-CP-NOAXIS",
            "event model",
            "gapClass",
            "Lean",
            "EC Commentary",
            "Lin Suwen",
            "Fixed",
            "Deferred",
        ):
            self.assertIn(term, response, term)

    def test_ec_kernel_spec_positions_vs_do(self) -> None:
        spec = DOC_PATHS["ec_kernel"].read_text(encoding="utf-8")
        self.assertIn("DO Kernel", spec)
        self.assertIn("delta", spec.lower())
        self.assertIn("ECKernel.lean", spec)
        self.assertIn("0.2.0", spec)

    def test_package_has_no_network_or_subprocess_imports(self) -> None:
        banned = re.compile(
            r"^\s*(?:import|from)\s+(requests|urllib|http|httpx|socket|subprocess|aiohttp|webbrowser|openai|anthropic|ssl)\b",
            re.MULTILINE,
        )
        for source in sorted((ROOT / "ec_kernel").rglob("*.py")):
            text = source.read_text(encoding="utf-8")
            self.assertIsNone(banned.search(text), f"banned import in {source}")
            self.assertNotIn("os.system", text)
            self.assertNotIn("autoPublish =", text)

    def test_package_does_not_publish(self) -> None:
        for source in sorted((ROOT / "ec_kernel").rglob("*.py")):
            text = source.read_text(encoding="utf-8")
            self.assertNotIn("def publish", text)
            self.assertNotIn("def upload", text)
            self.assertNotIn("def post_to", text)


if __name__ == "__main__":
    unittest.main()
