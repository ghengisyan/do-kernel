from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from support import PROJECT_ROOT, make_settings

from do_kernel.llm import ScriptedLLM
from do_kernel.cli import main as cli_main
from do_kernel.models import parse_payload
from do_kernel.pipeline import run_audit
from do_kernel.reporting import generate_public_report, validate_public_report
from do_kernel.storage import connect, get_run

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


class PublicReportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.valid_report = (FIXTURES / "public_report.md").read_text(encoding="utf-8")

    def test_valid_fixture_passes(self) -> None:
        self.assertEqual(validate_public_report(self.valid_report), [])

    def test_committed_public_reports_pass_validation(self) -> None:
        reports_dir = PROJECT_ROOT / "reports"
        for path in sorted(reports_dir.glob("*.md")):
            if path.name.lower() == "readme.md":
                continue
            with self.subTest(report=path.name):
                self.assertEqual(
                    validate_public_report(path.read_text(encoding="utf-8")),
                    [],
                )

    def test_rejects_headings_lists_and_internal_terms(self) -> None:
        bad = (
            self.valid_report
            + "\n\n## Details\n\nThis is an unfunded liability. 1L and f6_Now.\n\n- a list item\n"
        )
        issues = validate_public_report(bad)
        self.assertTrue(any("heading" in issue for issue in issues))
        self.assertTrue(any("internal or legacy term" in issue for issue in issues))
        self.assertTrue(any("lists" in issue for issue in issues))

    def test_rejects_search_links(self) -> None:
        bad = self.valid_report.replace(
            "https://example.org/declaration",
            "https://www.google.com/search?q=grain+reserve",
        )
        issues = validate_public_report(bad)
        self.assertTrue(any("search-engine" in issue for issue in issues))

    def test_generation_with_scripted_llm(self) -> None:
        fake = ScriptedLLM([self.valid_report])
        result = generate_public_report(
            "PRIMARY",
            llm=fake,
            source_links=[{"label": "source", "url": "https://example.org/source"}],
        )
        self.assertEqual(result.issues, [])
        self.assertEqual(result.attempts, 1)
        self.assertIn("# The Empty Chair", result.markdown)

    def test_check_report_cli(self) -> None:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli_main(["check-report", "--file", str(FIXTURES / "public_report.md")])
        self.assertEqual(code, 0)
        self.assertIn("Report check passed", out.getvalue())

    def test_check_report_cli_rejects_bad_report(self) -> None:
        bad = self.valid_report + "\n\n## Extra section\n\n- a list item\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.md"
            path.write_text(bad, encoding="utf-8")
            out, err = StringIO(), StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = cli_main(["check-report", "--file", str(path)])
        self.assertEqual(code, 1)
        self.assertIn("Report check failed", err.getvalue())

    def test_pipeline_stores_public_report(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        try:
            root = Path(tmp.name)
            settings = make_settings(root)
            conn = connect(settings.db_path)
            payload = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))
            fake = ScriptedLLM([json.dumps(payload), self.valid_report])
            result = run_audit(
                conn,
                settings,
                llm=fake,
                declared_specs=[str(FIXTURES / "declared.txt")],
                trace_specs=[str(FIXTURES / "trace.txt")],
            )
            self.assertIsNotNone(result.user_report_md)
            self.assertEqual(result.user_report_issues, [])
            self.assertTrue((result.artifacts_dir / "user_report.md").is_file())
            run = get_run(conn, result.run_id)
            self.assertIn("# The Empty Chair", run["user_report_md"])
            self.assertEqual(len(fake.calls), 2)
            conn.close()
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
