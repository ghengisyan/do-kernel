"""Tests for the public-tree guard and its path rules."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

from support import PROJECT_ROOT

sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import public_tree_guard as guard  # noqa: E402


class PublicTreeGuardTests(unittest.TestCase):
    def test_blocks_internal_working_paths(self) -> None:
        blocked = [
            "reviews/ec/critic-chen-jining-lean-r4.md",
            "reports/ec-cases/chen-jining/brief.md",
            "reports/ec-cases/chen-jining/notes.md",
            "reports/ec-cases/chen-jining/writer-note.md",
            "reports/ec-cases/chen-jining/writer-run/essay.md",
            "reports/ec-cases/chen-jining/writer-input/sources.json",
            "reports/ec-cases/chen-jining/draft-pre-lean/essay.md",
            "reports/ec-cases/chen-jining/writing_checks.json",
            "reports/ec-cases/chen-jining/writer-input-manifest.json",
            "reports/cases/ant/brief.md",
            "reports/cases/ant/suite/briefs/holon.md",
            "reports/archive/v0/jack-ma-ant-ipo.md",
            "docs/ec/STATUS.md",
            "docs/ec/CHANGELOG.md",
            "STATUS.md",
            "MERGE-NOTE.md",
            "Kernel Applied to Jensen Case.md",
            "reports/ec-cases/chen-jining/private/notes.md",
        ]
        for path in blocked:
            with self.subTest(path=path):
                self.assertIsNotNone(guard.internal_reason(path), path)

    def test_allows_public_paths(self) -> None:
        allowed = [
            "README.md",
            "SKILL.md",
            "CONTRIBUTING.md",
            "CORPUS.md",
            "What to use DO kernel for.md",
            "docs/ec/README.md",
            "docs/ec/FRAMEWORK.md",
            "reports/README.md",
            "reports/jack-ma-ant-ipo.md",
            "reports/ec-cases/chen-jining/essay.md",
            "reports/ec-cases/chen-jining/thread.md",
            "reports/ec-cases/chen-jining/payload.json",
            "reports/ec-cases/chen-jining/sources.json",
            "reports/ec-cases/chen-jining/verify_result.json",
            "reports/ec-cases/chen-jining/lean_result.json",
            "writers/README.md",
            "writers/sanity-checks.md",
            "skills/staff-writer/SKILL.md",
            "tests/test_public_tree_guard.py",
            "scripts/public_tree_guard.py",
        ]
        for path in allowed:
            with self.subTest(path=path):
                self.assertIsNone(guard.internal_reason(path), path)

    def test_tracked_tree_is_clean(self) -> None:
        paths = guard._paths("tracked")
        self.assertGreater(len(paths), 0)
        self.assertEqual([], guard.violations(paths))

    def test_tracked_markdown_has_no_removed_internal_docs(self) -> None:
        paths = guard._paths("tracked")
        self.assertFalse(any(p.startswith("reviews/") for p in paths))
        self.assertFalse(any(p.startswith("reports/archive/") for p in paths))
        self.assertNotIn("STATUS.md", paths)
        self.assertNotIn("docs/ec/STATUS.md", paths)
        self.assertFalse(any(p.startswith("reports/ec-cases/") and p.endswith("/README.md") for p in paths))


if __name__ == "__main__":
    unittest.main()
