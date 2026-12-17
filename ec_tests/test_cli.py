"""End-to-end CLI tests via ``python -m ec_kernel`` (subprocess)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402

ROOT = support.ROOT
TEMPLATE = support.TEMPLATE_PATH
FIXTURES = support.FIXTURES_DIR


def run_cli(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "ec_kernel", *args],
        cwd=str(cwd or ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )


class CliVerifyTests(unittest.TestCase):
    def test_version(self) -> None:
        proc = run_cli("version")
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("EC Kernel 0.2.0 (alpha)", proc.stdout)
        self.assertIn("schema 0.2", proc.stdout)

    def test_verify_json_template(self) -> None:
        proc = run_cli("verify", "--payload", str(TEMPLATE))
        self.assertEqual(0, proc.returncode, proc.stderr)
        result = json.loads(proc.stdout)
        self.assertTrue(result["schemaValid"])
        self.assertEqual("clean", result["structuralStatus"])
        self.assertEqual("template-nested-loop", result["case"]["id"])
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertEqual(33, result["counts"]["gaps"])
        self.assertEqual(27, result["counts"]["staticGaps"])
        self.assertEqual(6, result["counts"]["caseGaps"])
        self.assertEqual("0.2", result["schemaVersion"])
        self.assertEqual("0.2.0", result["kernel"]["version"])
        self.assertIn("disclaimer", result)

    def test_verify_text_template(self) -> None:
        proc = run_cli("verify", "--payload", str(TEMPLATE), "--format", "text")
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("EC Kernel 0.2.0 (alpha)", proc.stdout)
        self.assertIn("Structural status: clean", proc.stdout)
        self.assertIn("Hard errors: 0", proc.stdout)
        self.assertIn("No legitimacy score, no De score", proc.stdout)

    def test_verify_out_writes_result(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "nested" / "result.json"
            proc = run_cli("verify", "--payload", str(TEMPLATE), "--out", str(out), "--format", "text")
            self.assertEqual(0, proc.returncode, proc.stderr)
            self.assertTrue(out.exists())
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual("clean", data["structuralStatus"])
            self.assertEqual("wrote result", proc.stderr.strip().split(":")[0])

    def test_verify_schema_invalid_returns_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            payload = support.fresh()
            del payload["case"]
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps(payload), encoding="utf-8")
            proc = run_cli("verify", "--payload", str(bad))
            self.assertEqual(1, proc.returncode)
            result = json.loads(proc.stdout)
            self.assertFalse(result["schemaValid"])
            self.assertEqual("invalid", result["structuralStatus"])
            self.assertEqual([], result["checksRun"])
            self.assertTrue(all(f["code"] == "SchemaViolation" for f in result["hardErrors"]))
            self.assertEqual(27, result["counts"]["gaps"])

    def test_verify_hard_error_returns_1(self) -> None:
        fixture = FIXTURES / "nested_response_before_event.json"
        proc = run_cli("verify", "--payload", str(fixture), "--format", "text")
        self.assertEqual(1, proc.returncode)
        self.assertIn("Structural status: findings", proc.stdout)
        self.assertIn("ResponsePrecedesEvent", proc.stdout)

    def test_verify_warning_only_exit_codes(self) -> None:
        fixture = FIXTURES / "pinmu_inversion.json"
        normal = run_cli("verify", "--payload", str(fixture))
        self.assertEqual(0, normal.returncode, normal.stderr)
        self.assertEqual("warnings", json.loads(normal.stdout)["structuralStatus"])
        strict = run_cli("verify", "--payload", str(fixture), "--strict")
        self.assertEqual(1, strict.returncode)

    def test_verify_missing_file_returns_2(self) -> None:
        proc = run_cli("verify", "--payload", str(ROOT / "does-not-exist.json"))
        self.assertEqual(2, proc.returncode)
        self.assertIn("not found", proc.stderr)


class CliRenderTests(unittest.TestCase):
    def test_brief_stdout(self) -> None:
        proc = run_cli("brief", "--payload", str(TEMPLATE))
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("# EC Kernel brief:", proc.stdout)
        self.assertIn("Internal analysis brief", proc.stdout)
        self.assertIn("not a public essay and not published", proc.stdout)
        self.assertNotIn("the kernel proves", proc.stdout.lower())

    def test_ledger_stdout(self) -> None:
        proc = run_cli("ledger", "--payload", str(TEMPLATE))
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("# EC Kernel claim ledger:", proc.stdout)
        self.assertIn("Internal working ledger", proc.stdout)

    def test_brief_and_ledger_out(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            brief_path = Path(tmp) / "brief.md"
            ledger_path = Path(tmp) / "ledger.md"
            p1 = run_cli("brief", "--payload", str(TEMPLATE), "--out", str(brief_path))
            p2 = run_cli("ledger", "--payload", str(TEMPLATE), "--out", str(ledger_path))
            self.assertEqual(0, p1.returncode, p1.stderr)
            self.assertEqual(0, p2.returncode, p2.stderr)
            self.assertIn("# EC Kernel brief:", brief_path.read_text(encoding="utf-8"))
            self.assertIn("# EC Kernel claim ledger:", ledger_path.read_text(encoding="utf-8"))

    def test_brief_includes_findings_and_still_renders(self) -> None:
        fixture = FIXTURES / "nested_response_before_event.json"
        proc = run_cli("brief", "--payload", str(fixture))
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("ResponsePrecedesEvent", proc.stdout)
        self.assertIn("### Hard errors (1)", proc.stdout)

    def test_brief_schema_invalid_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            payload = support.fresh()
            del payload["falsifiers"]
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps(payload), encoding="utf-8")
            proc = run_cli("brief", "--payload", str(bad))
            self.assertEqual(1, proc.returncode)
            self.assertEqual("", proc.stdout)
            self.assertIn("schema validation", proc.stderr)


class CliMetaTests(unittest.TestCase):
    def test_keywords(self) -> None:
        proc = run_cli("keywords")
        self.assertEqual(0, proc.returncode, proc.stderr)
        for name in (
            "Nested asynchronous loop",
            "Pin mu",
            "Stability gradient",
            "Core and periphery",
            "De-Yi loop",
            "Macrosystemic consensus",
            "Evidence discipline",
        ):
            self.assertIn(name, proc.stdout)

    def test_keywords_json_and_module(self) -> None:
        proc = run_cli("keywords", "--json")
        self.assertEqual(0, proc.returncode, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(7, len(data))
        self.assertEqual("nested_loop", data[0]["id"])
        detail = run_cli("keywords", "--module", "pin_mu")
        self.assertEqual(0, detail.returncode, detail.stderr)
        self.assertIn("hard checks", detail.stdout)
        self.assertIn("NoSelector", detail.stdout)
        bad = run_cli("keywords", "--module", "nope")
        self.assertEqual(2, bad.returncode)

    def test_schema_path_and_print(self) -> None:
        proc = run_cli("schema")
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertTrue(proc.stdout.strip().endswith("ec_payload.schema.json"))
        self.assertTrue(Path(proc.stdout.strip()).exists())
        printed = run_cli("schema", "--print")
        self.assertEqual(0, printed.returncode, printed.stderr)
        schema = json.loads(printed.stdout)
        self.assertEqual("EC Kernel payload (alpha 0.2)", schema["title"])
        self.assertIn("$defs", schema)

    def test_template_command(self) -> None:
        printed = run_cli("template")
        self.assertEqual(0, printed.returncode, printed.stderr)
        self.assertEqual(support.template(), json.loads(printed.stdout))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "payload.json"
            first = run_cli("template", "--out", str(out))
            self.assertEqual(0, first.returncode, first.stderr)
            self.assertEqual(support.template(), json.loads(out.read_text(encoding="utf-8")))
            second = run_cli("template", "--out", str(out))
            self.assertEqual(2, second.returncode)
            self.assertIn("already exists", second.stderr)
            third = run_cli("template", "--out", str(out), "--force")
            self.assertEqual(0, third.returncode, third.stderr)

    def test_no_args_returns_usage_error(self) -> None:
        proc = run_cli()
        self.assertEqual(2, proc.returncode)

    def test_help_mentions_commands(self) -> None:
        proc = run_cli("--help")
        self.assertEqual(0, proc.returncode)
        for command in ("verify", "brief", "ledger", "keywords", "schema", "template", "version"):
            self.assertIn(command, proc.stdout)


if __name__ == "__main__":
    unittest.main()
