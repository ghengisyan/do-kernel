"""Differential tests for the Lean EC structural checker (nested_loop + pin_mu).

The Python EC package remains the schema/evidence/gap oracle.  For the two
modules implemented in Lean, this test requires the Lean findings to agree with
the Python checker on the template, the Chen Jining payload, and every fixture.
"""

from __future__ import annotations

import functools
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
EC_TESTS = ROOT / "ec_tests"
for extra in (SCRIPTS, EC_TESTS):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import ec_verify  # noqa: E402
import support  # noqa: E402

LEAN_FILE = ROOT / "kernel" / "ec" / "ECChecker.lean"
FIXTURES_DIR = ROOT / "ec_tests" / "fixtures"
CHEN_PAYLOAD = ROOT / "reports" / "ec-cases" / "chen-jining" / "payload.json"
TARGET_MODULES = {"nested_loop", "pin_mu"}
LEAN_AVAILABLE = ec_verify.locate_lean() is not None


@functools.lru_cache(maxsize=None)
def _run_lean(path_string: str) -> tuple[int, bytes, bytes]:
    result = ec_verify.run_lean(Path(path_string))
    if result is None:
        raise unittest.SkipTest("Lean executable not found")
    returncode, stdout, stderr, _lean_path = result
    return returncode, stdout, stderr


def _lean_result(path: Path) -> tuple[int, dict]:
    returncode, stdout, stderr = _run_lean(str(path))
    try:
        parsed = json.loads(stdout.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssertionError(
            f"Lean output for {path} is not JSON: {exc}; "
            f"exit={returncode}; stdout={stdout!r}; stderr={stderr!r}"
        ) from exc
    if not isinstance(parsed, dict):
        raise AssertionError(f"Lean output for {path} is not a JSON object")
    return returncode, parsed


def _pairs_from_python(result: dict) -> list[tuple[str, str, str, str]]:
    findings = result["hardErrors"] + result["softWarnings"]
    return sorted(
        (f["module"], f["severity"], f["code"], f["subject"])
        for f in findings
        if f["module"] in TARGET_MODULES
    )


def _pairs_from_lean(result: dict) -> list[tuple[str, str, str, str]]:
    return sorted(
        (f["module"], f["severity"], f["code"], f["subject"])
        for f in result["findings"]
        if f["module"] in TARGET_MODULES
    )


@unittest.skipUnless(LEAN_AVAILABLE, "Lean 4.37.0 executable not available")
class LeanECKernelDifferentialTests(unittest.TestCase):
    def test_template_is_clean(self) -> None:
        path = support.TEMPLATE_PATH
        returncode, lean_result = _lean_result(path)
        self.assertEqual(0, returncode)
        self.assertEqual([], _pairs_from_lean(lean_result))
        self.assertEqual("clean", lean_result["structuralStatus"])
        self.assertNotIn("gapRegister", lean_result)

    def test_chen_jining_payload_is_clean(self) -> None:
        path = CHEN_PAYLOAD
        returncode, lean_result = _lean_result(path)
        self.assertEqual(0, returncode)
        self.assertEqual([], _pairs_from_lean(lean_result))
        self.assertEqual("clean", lean_result["structuralStatus"])

    def test_fixture_findings_match_python_oracle(self) -> None:
        fixtures = sorted(
            path for path in FIXTURES_DIR.glob("*.json") if path.name != "expected.json"
        )
        self.assertTrue(fixtures, "no EC fixtures found")
        for path in fixtures:
            with self.subTest(fixture=path.name):
                payload = json.loads(path.read_text(encoding="utf-8"))
                python_result = support.verify(payload)
                returncode, lean_result = _lean_result(path)
                expected = _pairs_from_python(python_result)
                actual = _pairs_from_lean(lean_result)
                self.assertEqual(
                    expected,
                    actual,
                    f"{path.name}: Python and Lean findings differ",
                )
                # The bridge relies on 1 meaning "hard findings"; 2 is reserved
                # for usage/read/parse/schema failures.
                target_hard = any(
                    f["module"] in TARGET_MODULES
                    and f["severity"] == "error"
                    for f in python_result["hardErrors"]
                )
                expected_exit = 1 if target_hard else 0
                self.assertEqual(
                    expected_exit,
                    returncode,
                    f"{path.name}: unexpected Lean exit code",
                )

    def test_lean_file_has_no_placeholders_or_new_axioms(self) -> None:
        text = LEAN_FILE.read_text(encoding="utf-8")
        self.assertNotRegex(text, r"\bsorry\b")
        self.assertNotRegex(text, r"\badmit\b")
        self.assertNotRegex(text, r"(?m)^\s*axiom\b")

    def test_lean_file_compiles(self) -> None:
        located = ec_verify.locate_lean()
        assert located is not None
        lean_path, env = located
        proc = subprocess.run(
            [str(lean_path), "kernel/ec/ECChecker.lean"],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(
            0,
            proc.returncode,
            proc.stderr.decode("utf-8", errors="replace")
            + proc.stdout.decode("utf-8", errors="replace"),
        )

    def test_bridge_writes_hashes_and_parses(self) -> None:
        payload_path = support.TEMPLATE_PATH
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "lean_result.json"
            wrapper, code = ec_verify.verify(payload_path, out_path=out_path)
            self.assertEqual(0, code)
            self.assertTrue(out_path.is_file())
            parsed = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(wrapper, parsed)
            self.assertEqual("scripts/ec_verify.py", parsed["tool"])
            self.assertEqual("EC Kernel (Lean core)", parsed["kernel"])
            self.assertEqual("kernel/ec/ECChecker.lean", parsed["kernelFile"])
            self.assertEqual(str(payload_path), parsed["payload"])
            expected_payload_sha = hashlib.sha256(payload_path.read_bytes()).hexdigest()
            self.assertEqual(expected_payload_sha, parsed["payloadSha256"])
            _rc, stdout, _stderr = _run_lean(str(payload_path))
            self.assertEqual(
                hashlib.sha256(stdout).hexdigest(), parsed["leanResultSha256"]
            )
            self.assertEqual(64, len(parsed["leanResultSha256"]))
            self.assertIsInstance(parsed["leanResult"], dict)
            self.assertEqual(
                ["nested_loop", "pin_mu"], parsed["leanResult"]["scope"]
            )
            self.assertNotIn("gapRegister", parsed["leanResult"])
            self.assertEqual("clean", parsed["leanResult"]["structuralStatus"])

    def test_bridge_preserves_hard_finding_exit_code(self) -> None:
        payload_path = FIXTURES_DIR / "nested_forward_skip.json"
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "lean_result.json"
            wrapper, code = ec_verify.verify(payload_path, out_path=out_path)
            self.assertEqual(1, code)
            self.assertEqual("findings", wrapper["leanResult"]["structuralStatus"])
            self.assertTrue(
                any(
                    f["code"] == "InvalidAscend"
                    for f in wrapper["leanResult"]["findings"]
                )
            )


if __name__ == "__main__":
    unittest.main()
