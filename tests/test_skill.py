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
            "references/REPORT_PROTOCOL.md",
            "references/actuarial-constitutionalism.md",
            "reports/README.md",
            ".env.example",
        ):
            with self.subTest(path=relative):
                self.assertTrue((PROJECT_ROOT / relative).exists(), relative)


if __name__ == "__main__":
    unittest.main()
