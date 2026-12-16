from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from support import PROJECT_ROOT, make_settings

from do_kernel.cli import main as cli_main
from do_kernel.kernel import (
    KernelError,
    run_audit_payload,
    run_coord,
    run_coord_file,
    run_coord_payload,
)
from do_kernel.models import (
    AuditPayload,
    Contradiction,
    CoordinationData,
    CoordinationPromise,
    DeYiAssessment,
    DeYiTest,
    Holon,
    parse_payload,
)

KERNEL_SAMPLES = PROJECT_ROOT / "kernel" / "samples"
KERNEL_TESTS = PROJECT_ROOT / "kernel" / "tests"
CLEAN_SAMPLE = KERNEL_SAMPLES / "coordination_clean.json"
FINDINGS_SAMPLE = KERNEL_SAMPLES / "coordination_findings.json"
EDGE_SAMPLE = KERNEL_TESTS / "coord_edge_cases.json"
BAD_SCHEMA_SAMPLE = KERNEL_TESTS / "coord_bad_schema.json"
OLD_CLEAN_SAMPLE = KERNEL_SAMPLES / "clean.json"

CLEAN_REPORT = {
    "topic": "Regional Grid Buildout: Household Cost-Shift Audit (Dec 2026)",
    "asOf": "2026-12-16",
    "routedMode": "f4_Then",
    "violations": [],
    "holonCount": 4,
    "contradictionCount": 2,
    "promiseCount": 4,
    "deyiCount": 2,
    "unassignedBuyerCount": 0,
    "unassignedDefaultCount": 0,
    "unknownDeYiTestCount": 1,
}

FINDINGS_KINDS = [
    "BlankHolonField",
    "UnknownHolonReference",
    "HolonCycle",
    "HolonCycle",
    "DuplicateHolonId",
    "BlankContradictionField",
    "InsufficientContradictionClaims",
    "UnassignedBuyerOfLastResort",
    "UnsupportedBuyerPerformance",
    "UnknownClaimReference",
    "UnknownHolonReference",
    "UnknownHolonReference",
    "BlankPromiseField",
    "UnknownHolonReference",
    "UnsupportedPromiseStatus",
    "UnassignedDefaultLoss",
    "UnsupportedPromiseStatus",
    "IncompleteDeYiAssessment",
    "UnsupportedDeYiVerdict",
    "InconsistentFailureMode",
    "InconsistentFailureMode",
    "IncompleteDeYiAssessment",
    "UnsupportedDeYiVerdict",
    "InconsistentFailureMode",
    "UnknownHolonReference",
]

EDGE_KINDS = [
    "BlankCoordinationField",
    "BlankHolonField",
    "BlankHolonField",
    "DuplicateHolonId",
    "UnsupportedBuyerPerformance",
    "UnassignedBuyerOfLastResort",
    "DuplicateContradictionId",
    "UnsupportedPromiseStatus",
    "UnsupportedPromiseStatus",
    "UnsupportedPromiseStatus",
    "UnassignedDefaultLoss",
    "BlankPromiseField",
    "DuplicatePromiseId",
    "BlankPromiseField",
    "BlankPromiseField",
    "UnsupportedDeYiVerdict",
    "UnsupportedDeYiVerdict",
    "UnsupportedDeYiVerdict",
    "UnsupportedDeYiVerdict",
    "InconsistentFailureMode",
    "InconsistentFailureMode",
    "InconsistentFailureMode",
    "InconsistentFailureMode",
    "InconsistentFailureMode",
    "IncompleteDeYiAssessment",
    "DuplicateDeYiAssessment",
    "BlankDeYiField",
]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class CoordinationSerializationTests(unittest.TestCase):
    def test_dataclasses_serialize_all_schema_keys(self) -> None:
        coordination = CoordinationData(
            as_of="2026-12-16",
            holons=[
                Holon(
                    id="H0",
                    name="Households",
                    kind="household",
                    coordination_function="absorb fixed costs",
                    basis="billing unit",
                )
            ],
            contradictions=[
                Contradiction(
                    id="X0",
                    description="A conflict.",
                    claim_ids=["C1", "C2"],
                    level_holon_id="H0",
                    resolution="Unknown",
                )
            ],
            promises=[
                CoordinationPromise(
                    id="P0",
                    issuer_holon_id="H0",
                    beneficiary_holon_id="H0",
                    promise="A promise.",
                    unit="unit",
                    horizon="2026",
                    redemption_condition="condition",
                    basis="declared",
                    status="Unknown",
                )
            ],
            deyi=[
                DeYiAssessment(
                    holon_id="H0",
                    tests=[DeYiTest(kind="FunctionalSubstitution", outcome="Unknown")],
                )
            ],
        )
        data = coordination.to_lean_dict()
        self.assertEqual(
            list(data), ["asOf", "holons", "contradictions", "promises", "deyi"]
        )
        self.assertEqual(data["holons"][0]["constituents"], [])
        self.assertEqual(data["holons"][0]["evidenceRefs"], [])
        self.assertEqual(data["contradictions"][0]["buyerOfLastResortHolonId"], "")
        self.assertEqual(data["contradictions"][0]["buyerPerformance"], "Unknown")
        self.assertEqual(data["contradictions"][0]["evidenceRefs"], [])
        self.assertEqual(data["promises"][0]["shortfall"], "")
        self.assertEqual(data["promises"][0]["outcomeBasis"], "")
        self.assertEqual(data["promises"][0]["evidenceRefs"], [])
        self.assertEqual(data["deyi"][0]["tests"][0]["basis"], "")
        self.assertEqual(data["deyi"][0]["tests"][0]["indicators"], [])
        self.assertEqual(data["deyi"][0]["failureModes"], [])
        self.assertEqual(data["deyi"][0]["notes"], "")

        payload = AuditPayload(
            topic="Topic",
            claims=[],
            steps=[],
            positions=[],
            coordination=coordination,
        )
        self.assertEqual(payload.to_lean_dict()["coordination"], data)
        self.assertEqual(payload.to_dict()["coordination"], data)


class CoordinationKernelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.settings = make_settings(Path(self.tmp.name))
        self.clean_raw = _load(CLEAN_SAMPLE)
        self.findings_raw = _load(FINDINGS_SAMPLE)
        self.edge_raw = _load(EDGE_SAMPLE)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_clean_sample_has_no_coordination_findings(self) -> None:
        payload = parse_payload(self.clean_raw)
        report = run_coord(self.settings, payload.to_lean_dict())
        self.assertEqual(list(report), list(CLEAN_REPORT))
        self.assertEqual(report, CLEAN_REPORT)

    def test_findings_sample_reports_all_findings_in_order(self) -> None:
        report = run_coord_file(self.settings, FINDINGS_SAMPLE)
        self.assertEqual(report["routedMode"], "f6_Now")
        violations = report["violations"]
        self.assertEqual(len(violations), 25)
        self.assertEqual([v["kind"] for v in violations], FINDINGS_KINDS)
        for violation in violations:
            self.assertEqual(list(violation), ["kind", "subject", "detail"])
            self.assertTrue(violation["subject"])
            self.assertTrue(violation["detail"])
        self.assertEqual(report["holonCount"], 8)
        self.assertEqual(report["contradictionCount"], 3)
        self.assertEqual(report["promiseCount"], 4)
        self.assertEqual(report["deyiCount"], 3)
        self.assertEqual(report["unassignedBuyerCount"], 1)
        self.assertEqual(report["unassignedDefaultCount"], 1)
        self.assertEqual(report["unknownDeYiTestCount"], 1)

        cycles = [v for v in violations if v["kind"] == "HolonCycle"]
        self.assertEqual([v["subject"] for v in cycles], ["H4", "H6"])
        self.assertEqual(cycles[0]["detail"], "cycle: H4 -> H5 -> H4")
        self.assertEqual(
            cycles[1]["detail"], "self-constitution: 'H6' lists itself as a constituent"
        )

        x1 = [v for v in violations if v["subject"] == "X1"]
        self.assertEqual(
            [v["kind"] for v in x1],
            [
                "BlankContradictionField",
                "InsufficientContradictionClaims",
                "UnassignedBuyerOfLastResort",
                "UnsupportedBuyerPerformance",
            ],
        )
        self.assertEqual(
            x1[2]["detail"],
            "resolution is Resolved but buyerOfLastResortHolonId is blank",
        )

        # Unknown is a first-class outcome: it is not itself a verdict failure, and it
        # does not ground a failure mode.
        self.assertFalse(
            any(
                v["kind"] == "UnsupportedDeYiVerdict"
                and v["subject"] == "H2:FunctionalSubstitution"
                for v in violations
            )
        )
        drift = [
            v
            for v in violations
            if v["kind"] == "InconsistentFailureMode" and "FunctionalDrift" in v["detail"]
        ]
        self.assertEqual(len(drift), 1)
        self.assertEqual(drift[0]["subject"], "H2")
        self.assertIn("got Unknown", drift[0]["detail"])

        h1_fs = [
            v
            for v in violations
            if v["kind"] == "UnsupportedDeYiVerdict"
            and v["subject"] == "H1:FunctionalSubstitution"
        ]
        self.assertEqual(len(h1_fs), 1)
        self.assertEqual(h1_fs[0]["detail"], "outcome Pass requires a non-blank counterfactual")

    def test_edge_cases_keep_unknown_distinct_from_fail(self) -> None:
        report = run_coord_payload(
            self.settings, parse_payload(self.edge_raw).to_lean_dict()
        )
        self.assertEqual(report["routedMode"], "f6_Now")
        violations = report["violations"]
        self.assertEqual([v["kind"] for v in violations], EDGE_KINDS)
        self.assertEqual(report["holonCount"], 5)
        self.assertEqual(report["contradictionCount"], 5)
        self.assertEqual(report["promiseCount"], 10)
        self.assertEqual(report["deyiCount"], 5)
        self.assertEqual(report["unassignedBuyerCount"], 1)
        self.assertEqual(report["unassignedDefaultCount"], 1)
        self.assertEqual(report["unknownDeYiTestCount"], 10)

        # Unknown outcomes support no De-Yi verdict failure and ground no failure mode.
        self.assertFalse(
            any(
                v["kind"] == "UnsupportedDeYiVerdict" and v["subject"].startswith("H1:")
                for v in violations
            )
        )
        h1_modes = [
            v
            for v in violations
            if v["kind"] == "InconsistentFailureMode" and v["subject"] == "H1"
        ]
        self.assertEqual(len(h1_modes), 4)
        self.assertTrue(all("got Unknown" in v["detail"] for v in h1_modes))

        # Unknown resolution with a blank basis/buyer and Deferred without a buyer are clean;
        # the duplicate X0 only trips the duplicate-id check.
        x0 = [v for v in violations if v["subject"] == "X0"]
        self.assertEqual([v["kind"] for v in x0], ["DuplicateContradictionId"])
        self.assertFalse(any(v["subject"] == "X1" for v in violations))

        # Issued with evidence, Unknown status, Defaulted with a residual bearer are clean;
        # Redeemed without an outcome basis and Redeemed with only blank evidence are not.
        self.assertEqual(
            [v["kind"] for v in violations if v["subject"] == "P0"],
            ["DuplicatePromiseId"],
        )
        self.assertFalse(any(v["subject"] in {"P2", "P6"} for v in violations))
        self.assertEqual(
            [
                (v["kind"], v["detail"])
                for v in violations
                if v["subject"] == "P4"
            ],
            [("UnsupportedPromiseStatus", "status Redeemed requires a non-blank outcomeBasis")],
        )

        # Blank id / blank holonId fall back to indexed subjects.
        self.assertEqual(
            [v["subject"] for v in violations if v["kind"] == "BlankHolonField"],
            ["holons[3]", "holons[3]"],
        )
        self.assertEqual(
            [v["subject"] for v in violations if v["kind"] == "BlankDeYiField"],
            ["deyi[4]"],
        )

        h2_verdicts = [
            v
            for v in violations
            if v["kind"] == "UnsupportedDeYiVerdict" and v["subject"].startswith("H2:")
        ]
        self.assertEqual(
            [v["detail"] for v in h2_verdicts],
            [
                "outcome Pass requires a non-blank counterfactual",
                "outcome Partial requires a non-blank basis",
                "outcome Partial requires at least one non-blank indicator",
                "outcome Partial requires at least one non-blank evidenceRef",
            ],
        )

        h0_incomplete = [
            v
            for v in violations
            if v["kind"] == "IncompleteDeYiAssessment" and v["subject"] == "H0"
        ]
        self.assertEqual(
            [v["detail"] for v in h0_incomplete],
            ["missing required core tests: UpwardAccountability, Nesting"],
        )

    def test_coord_rejects_payload_without_coordination(self) -> None:
        with self.assertRaises(KernelError) as ctx:
            run_coord(self.settings, OLD_CLEAN_SAMPLE)
        self.assertIn("no coordination section", str(ctx.exception))

    def test_core_audit_ignores_coordination(self) -> None:
        report = run_audit_payload(
            self.settings, parse_payload(self.findings_raw).to_lean_dict()
        )
        self.assertEqual(report["routedMode"], "f4_Then")
        self.assertEqual(report["riskScore"], 0)
        self.assertEqual(report["validClaims"], 4)
        self.assertEqual(report["totalClaims"], 4)
        self.assertEqual(report["violations"], [])
        self.assertNotIn("asOf", report)


class CoordinationCliTests(unittest.TestCase):
    def test_coord_cli_prints_report_and_writes_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "coord-report.json"
            out, err = StringIO(), StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = cli_main(
                    [
                        "coord",
                        "--payload",
                        str(CLEAN_SAMPLE),
                        "--output",
                        str(out_path),
                    ]
                )
            self.assertEqual(code, 0, err.getvalue())
            self.assertEqual(err.getvalue(), "")
            report = json.loads(out.getvalue())
            self.assertEqual(list(report), list(CLEAN_REPORT))
            self.assertEqual(report, CLEAN_REPORT)
            self.assertEqual(
                json.loads(out_path.read_text(encoding="utf-8")), CLEAN_REPORT
            )

    def test_coord_cli_fails_without_coordination(self) -> None:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli_main(["coord", "--payload", str(OLD_CLEAN_SAMPLE)])
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("no coordination section", err.getvalue())

    def test_coord_cli_fails_on_malformed_coordination(self) -> None:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli_main(["coord", "--payload", str(BAD_SCHEMA_SAMPLE)])
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("coordination.contradictions[0].resolution", err.getvalue())

    def test_coord_cli_fails_on_bad_json_and_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_json = Path(tmp) / "bad.json"
            bad_json.write_text("{not json", encoding="utf-8")
            missing = Path(tmp) / "missing.json"
            for path, expected in (
                (bad_json, "could not read payload"),
                (missing, "could not read payload"),
            ):
                with self.subTest(path=path.name):
                    out, err = StringIO(), StringIO()
                    with redirect_stdout(out), redirect_stderr(err):
                        code = cli_main(["coord", "--payload", str(path)])
                    self.assertEqual(code, 1)
                    self.assertEqual(out.getvalue(), "")
                    self.assertIn(expected, err.getvalue())


if __name__ == "__main__":
    unittest.main()
