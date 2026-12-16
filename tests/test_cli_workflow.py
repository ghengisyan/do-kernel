from __future__ import annotations

import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from support import PROJECT_ROOT

from do_kernel.cli import main as cli_main
from do_kernel.config import Settings
from do_kernel.llm import ScriptedLLM

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


class CliWorkflowTests(unittest.TestCase):
    def test_brief_cli_builds_a_report_brief(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "brief.md"
            out, err = StringIO(), StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = cli_main(
                    [
                        "brief",
                        "--payload",
                        str(FIXTURES / "coordination_payload.json"),
                        "--sources",
                        str(FIXTURES / "coordination_sources.json"),
                        "--core-report",
                        str(FIXTURES / "coordination_core_report.json"),
                        "--coord-report",
                        str(FIXTURES / "coordination_report.json"),
                        "--out",
                        str(out_path),
                        "--quiet",
                    ]
                )
            self.assertEqual(code, 0, err.getvalue())
            self.assertEqual(err.getvalue(), "")
            text = out_path.read_text(encoding="utf-8")
            for needle in ("Holon map", "Promise ledger", "De-Yi assessments", "Explicit Unknowns"):
                self.assertIn(needle, text)

    def test_brief_cli_requires_a_coordination_layer(self) -> None:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli_main(["brief", "--payload", str(FIXTURES / "payload.json"), "--quiet"])
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("no coordination section", err.getvalue())

    def test_report_cli_renders_a_brief_with_the_configured_writer(self) -> None:
        fixture_report = (FIXTURES / "public_report_brief.md").read_text(encoding="utf-8")
        fake = ScriptedLLM([fixture_report])
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "report.md"
            db_path = Path(tmp) / "test.sqlite3"
            outputs_dir = Path(tmp) / "outputs"
            out, err = StringIO(), StringIO()
            with (
                patch.object(Settings, "llm_configured", return_value=True),
                patch("do_kernel.cli.make_llm", return_value=fake),
                redirect_stdout(out),
                redirect_stderr(err),
            ):
                code = cli_main(
                    [
                        "report",
                        "--brief",
                        str(FIXTURES / "public_report_brief.md"),
                        "--out",
                        str(out_path),
                        "--db",
                        str(db_path),
                        "--outputs",
                        str(outputs_dir),
                        "--quiet",
                    ]
                )
            self.assertEqual(code, 0, err.getvalue())
            self.assertEqual(out.getvalue(), "")
            self.assertEqual(err.getvalue(), "")
            self.assertEqual(out_path.read_text(encoding="utf-8").strip(), fixture_report.strip())
            self.assertEqual(fake.calls[0]["system"].count("PHILOSOPHY BRIEF"), 1)
            self.assertIn("APPROVED REPORT BRIEF", fake.calls[0]["user"])


if __name__ == "__main__":
    unittest.main()
