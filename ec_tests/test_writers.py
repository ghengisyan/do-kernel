"""The staff-writer roster is repository-resident and wired to the writing gate."""

from __future__ import annotations

import json
import hashlib
import importlib.util
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class WriterRosterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.writers_dir = ROOT / "writers"
        cls.staff = json.loads((cls.writers_dir / "staff.json").read_text(encoding="utf-8"))
        cls.by_id = {entry["id"]: entry for entry in cls.staff["writers"]}

    def test_roster_has_the_three_staff_writers(self) -> None:
        self.assertEqual({"yan-yan", "kairos-vale", "lin-suwen"}, set(self.by_id))

    def test_every_writer_has_a_guide_file(self) -> None:
        for entry in self.staff["writers"]:
            guide = self.writers_dir / entry["voiceFile"]
            self.assertTrue(guide.exists(), guide)
            self.assertGreater(guide.stat().st_size, 200, guide)

    def test_public_series_are_separated(self) -> None:
        lin = self.by_id["lin-suwen"]
        kairos = self.by_id["kairos-vale"]
        yan = self.by_id["yan-yan"]
        self.assertEqual("female", lin["gender"])
        self.assertTrue(lin["public"])
        self.assertEqual(["The Plain Questions — EC Kernel Essays"], lin["series"])
        self.assertNotIn("EC Commentary", lin["series"])
        self.assertEqual("male", kairos["gender"])
        self.assertTrue(kairos["public"])
        self.assertEqual(["EC Commentary"], kairos["series"])
        self.assertFalse(yan["public"])
        self.assertNotIn("The Plain Questions — EC Kernel Essays", yan["series"])

    def test_series_registry_points_to_the_right_writer_and_kernel(self) -> None:
        series = {entry["id"]: entry for entry in self.staff["series"]}
        self.assertEqual("lin-suwen", series["the-plain-questions"]["writerId"])
        self.assertEqual("ec_kernel", series["the-plain-questions"]["kernel"])
        self.assertEqual("kairos-vale", series["ec-commentary"]["writerId"])
        self.assertEqual("do_kernel", series["ec-commentary"]["kernel"])

    def test_pipeline_order_puts_lean_and_brief_before_writing(self) -> None:
        order = self.staff["pipeline"]["order"]
        self.assertLess(order.index("lean-verification"), order.index("brief"))
        self.assertLess(order.index("brief"), order.index("writer-note"))
        self.assertLess(order.index("writer-note"), order.index("essay-and-thread"))
        self.assertLess(order.index("essay-and-thread"), order.index("writing-gate"))
        self.assertEqual("writers/sanity-checks.md", self.staff["pipeline"]["writingGate"])

    def test_required_guides_prompts_and_skills_exist(self) -> None:
        for name in (
            "README.md",
            "staff.json",
            "yan-yan.md",
            "kairos-vale.md",
            "lin-suwen.md",
            "sanity-checks.md",
            "prompts/ec-brief.md",
            "prompts/ec-essay.md",
            "prompts/ec-critic.md",
        ):
            path = self.writers_dir / name
            self.assertTrue(path.exists(), path)
        for name in ("ec-research", "ec-kernel", "staff-writer", "ec-publish"):
            self.assertTrue((ROOT / "skills" / name / "SKILL.md").exists(), name)

    def test_writer_guide_is_plain_english_and_requires_the_note(self) -> None:
        lin = (self.writers_dir / "lin-suwen.md").read_text(encoding="utf-8")
        for phrase in (
            "writer-note.md",
            "Thesis",
            "Perspective",
            "What I am arguing against",
            "What would change my mind",
            "Anchor scene",
            "What I will not claim",
            "The Plain Questions — EC Kernel Essays",
            "no framework jargon",
        ):
            self.assertIn(phrase, lin)

    def test_sanity_checks_contain_the_user_named_checks(self) -> None:
        gate = (self.writers_dir / "sanity-checks.md").read_text(encoding="utf-8")
        for phrase in (
            "Context-window hygiene",
            "Jargon and plain language",
            "Point and perspective",
            "Evidence and ethics",
            "Process and format",
            "what would change my mind",
            "the kernel proves",
        ):
            self.assertIn(phrase.lower(), gate.lower(), phrase)

    def test_writing_checks_script_exists(self) -> None:
        self.assertTrue((ROOT / "scripts" / "writing_checks.py").exists())


class PrepareWriterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        spec = importlib.util.spec_from_file_location(
            "prepare_writer", ROOT / "scripts" / "prepare_writer.py"
        )
        assert spec and spec.loader
        cls.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.module)

    def test_writer_bundle_has_exactly_four_files_and_checks_payload_hash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            case = Path(tmp)
            payload = case / "payload.json"
            payload.write_text("{}", encoding="utf-8")
            (case / "brief.md").write_text(
                "# Brief\n\nBrief status: READY FOR WRITER — lin-suwen — Lean result abc123\nLean result cited.\n",
                encoding="utf-8",
            )
            (case / "sources.json").write_text("{}", encoding="utf-8")
            (case / "verify_result.json").write_text("{}", encoding="utf-8")
            (case / "lean_result.json").write_text(
                json.dumps(
                    {
                        "payloadSha256": hashlib.sha256(payload.read_bytes()).hexdigest(),
                        "leanResultSha256": "abc",
                        "leanResult": {"counts": {"hardErrors": 0, "softWarnings": 0}},
                    }
                ),
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                code = self.module.main(["--case", str(case), "--writer", "lin-suwen"])
            self.assertEqual(0, code)
            files = sorted(p.name for p in (case / "writer-input").iterdir())
            self.assertEqual(["brief.md", "lin-suwen.md", "sanity-checks.md", "sources.json"], files)
            self.assertTrue((case / "writer-input-manifest.json").exists())

            payload.write_text('{"changed": true}', encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                code = self.module.main(["--case", str(case), "--writer", "lin-suwen"])
            self.assertEqual(2, code)


if __name__ == "__main__":
    unittest.main()
