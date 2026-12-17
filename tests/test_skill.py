from __future__ import annotations

import re
import unittest

from support import PROJECT_ROOT


class SkillTests(unittest.TestCase):
    def test_skill_frontmatter(self) -> None:
        text = (PROJECT_ROOT / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
        self.assertIsNotNone(match)
        frontmatter = match.group(1)
        self.assertIn("name: do-kernel", frontmatter)
        self.assertIn("description:", frontmatter)
        self.assertIn("Use when", frontmatter)
        self.assertIn("license: MIT", frontmatter)

    def test_skill_references_exist(self) -> None:
        for relative in (
            "README.md",
            "LICENSE",
            "kernel/README.md",
            "references/EXTRACTION_PROTOCOL.md",
            "references/COORDINATION_PROTOCOL.md",
            "references/COORDINATION_SCHEMA.md",
            "references/REPORT_PROTOCOL.md",
            "references/PHILOSOPHY_BRIEF.md",
            "references/REPORT_RUBRIC.md",
            "references/actuarial-constitutionalism.md",
            "reports/README.md",
            ".env.example",
        ):
            with self.subTest(path=relative):
                self.assertTrue((PROJECT_ROOT / relative).exists(), relative)

    def test_philosophy_brief_covers_the_three_lenses_and_cautions(self) -> None:
        text = (PROJECT_ROOT / "references" / "PHILOSOPHY_BRIEF.md").read_text(encoding="utf-8")
        lowered = text.lower()
        for needle in (
            "macro-organism",
            "holarchy",
            "de-yi loop",
            "buyer of last resort",
            "functional substitution",
            "upward accountability",
            "nesting",
            "promise",
            "redemption",
            "unknown",
            "no de score",
            "name-dropping",
            "residual",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, lowered)

    def test_report_rubric_covers_gates_and_calibration(self) -> None:
        text = (PROJECT_ROOT / "references" / "REPORT_RUBRIC.md").read_text(encoding="utf-8")
        lowered = text.lower()
        for needle in (
            "g1",
            "g2",
            "g3",
            "g4",
            "g5",
            "g6",
            "g7",
            "g8",
            "g9",
            "g10",
            "calibration",
            "buzzword",
            "functional substitution",
            "symmetry",
            "framework-naive",
            "framework-aware",
            "unknown",
            "all five positions",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, lowered)

    def test_coordination_protocol_references_schema_and_honesty(self) -> None:
        text = (PROJECT_ROOT / "references" / "COORDINATION_PROTOCOL.md").read_text(
            encoding="utf-8"
        )
        lowered = text.lower()
        for needle in (
            "coordination_schema.md",
            "buyer of last resort",
            "is a first-class outcome",
            "redemption is not evidence of default",
            "counterfactual",
            "coverage gaps",
            "self-audit",
            "no inferred",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, lowered)

    def test_docs_cross_reference_the_new_process(self) -> None:
        skill = (PROJECT_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for needle in ("coord", "report brief", "REPORT_RUBRIC.md", "COORDINATION_SCHEMA.md", "v0"):
            with self.subTest(doc="SKILL.md", needle=needle):
                self.assertIn(needle, skill)

        protocol = (PROJECT_ROOT / "references" / "REPORT_PROTOCOL.md").read_text(
            encoding="utf-8"
        )
        for needle in (
            "build_report_brief",
            "report --brief",
            "REPORT_RUBRIC.md",
            "Unknown",
            "run ID",
        ):
            with self.subTest(doc="REPORT_PROTOCOL.md", needle=needle):
                self.assertIn(needle, protocol)

        extraction = (PROJECT_ROOT / "references" / "EXTRACTION_PROTOCOL.md").read_text(
            encoding="utf-8"
        )
        for needle in ("COORDINATION_PROTOCOL.md", "COORDINATION_SCHEMA.md", "coord"):
            with self.subTest(doc="EXTRACTION_PROTOCOL.md", needle=needle):
                self.assertIn(needle, extraction)

        readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
        for needle in ("coord", "report brief", "REPORT_RUBRIC.md", "build_report_brief"):
            with self.subTest(doc="README.md", needle=needle):
                self.assertIn(needle, readme)

        reports_readme = (PROJECT_ROOT / "reports" / "README.md").read_text(encoding="utf-8")
        for needle in ("jack-ma-ant-ipo.md", "chen-jining/essay.md", "REPORT_RUBRIC.md", "Case evidence"):
            with self.subTest(doc="reports/README.md", needle=needle):
                self.assertIn(needle, reports_readme)


if __name__ == "__main__":
    unittest.main()
