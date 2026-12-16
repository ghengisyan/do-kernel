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
from do_kernel.prompts import (
    COORDINATION_EXTRACTION_SYSTEM,
    PUBLIC_REPORT_SYSTEM,
    PUBLIC_REPORT_VERSION,
)
from do_kernel.report_brief import build_report_brief
from do_kernel.reporting import (
    build_report_system_prompt,
    generate_public_report,
    generate_public_report_from_brief,
    load_philosophy_brief,
    load_register_reference,
    validate_public_report,
)
from do_kernel.sources import FetchedSource
from do_kernel.storage import connect, get_run

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"

# The v0 reports are archived under reports/archive/v0 as calibration anti-examples.
# Current top-level reports must pass strictly; archived v0 must still fail the new checks.
LEGACY_V0_MARKERS = {
    "jack-ma-ant-ipo.md": "all five positions",
    "jensen-huang-ai-chip-controls.md": "the difference is not the issue. The issue is",
}


class PublicReportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.valid_report = (FIXTURES / "public_report.md").read_text(encoding="utf-8")
        self.brief_report = (FIXTURES / "public_report_brief.md").read_text(encoding="utf-8")
        self.payload = json.loads(
            (FIXTURES / "coordination_payload.json").read_text(encoding="utf-8")
        )
        self.core_report = json.loads(
            (FIXTURES / "coordination_core_report.json").read_text(encoding="utf-8")
        )
        self.coord_report = json.loads(
            (FIXTURES / "coordination_report.json").read_text(encoding="utf-8")
        )
        self.sources = json.loads(
            (FIXTURES / "coordination_sources.json").read_text(encoding="utf-8")
        )
        self.brief = build_report_brief(
            payload=self.payload,
            core_report=self.core_report,
            coord_report=self.coord_report,
            sources=self.sources,
        )

    def test_valid_fixture_passes(self) -> None:
        self.assertEqual(validate_public_report(self.valid_report), [])

    def test_brief_derived_fixture_passes(self) -> None:
        self.assertEqual(validate_public_report(self.brief_report), [])

    def test_committed_public_reports_pass_validation(self) -> None:
        reports_dir = PROJECT_ROOT / "reports"
        for path in sorted(reports_dir.glob("*.md")):
            if path.name.lower() == "readme.md":
                continue
            with self.subTest(report=path.name):
                text = path.read_text(encoding="utf-8")
                issues = validate_public_report(text)
                self.assertEqual(issues, [])

    def test_legacy_v0_reports_fail_the_new_checks(self) -> None:
        expected = {
            "jack-ma-ant-ipo.md": {"audit-structure leakage", "antithetical template"},
            "jensen-huang-ai-chip-controls.md": {"antithetical template"},
        }
        checked = 0
        archive_dir = PROJECT_ROOT / "reports" / "archive" / "v0"
        for name, needles in expected.items():
            path = archive_dir / name
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            if LEGACY_V0_MARKERS[name] not in text:
                continue
            checked += 1
            issues = validate_public_report(text)
            for needle in needles:
                with self.subTest(report=name, check=needle):
                    self.assertTrue(
                        any(needle in issue for issue in issues),
                        f"{name}: expected {needle!r} in {issues}",
                    )
        if checked == 0:
            self.skipTest("archived v0 reports are not present")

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

    def test_rejects_antithetical_templates(self) -> None:
        for sentence in (
            "The missing bond was never the problem. The problem was the missing affordability test.",
            "The fee is not the question. The question is who can pass the conflict up.",
            "The difference is not the issue. The issue is who carries the residual.",
        ):
            with self.subTest(sentence=sentence):
                issues = validate_public_report(self.valid_report + "\n\n" + sentence + "\n")
                self.assertTrue(
                    any("antithetical template" in issue for issue in issues),
                    issues,
                )

    def test_rejects_audit_structure_leakage(self) -> None:
        for sentence in (
            "The pattern across all five positions is the same.",
            "The fourth position is the operator.",
            "The report brief lists a buyer.",
            "The kernel found the contradiction.",
        ):
            with self.subTest(sentence=sentence):
                issues = validate_public_report(self.valid_report + "\n\n" + sentence + "\n")
                self.assertTrue(
                    any("audit-structure leakage" in issue for issue in issues),
                    issues,
                )

    def test_rejects_coordination_ids(self) -> None:
        for sentence, expected in (
            ("Holon H2 carries the bill.", "H2"),
            ("Promise P0 was kept.", "P0"),
            ("Contradiction X0 was closed.", "X0"),
        ):
            with self.subTest(sentence=sentence):
                issues = validate_public_report(self.valid_report + "\n\n" + sentence + "\n")
                self.assertTrue(
                    any(
                        "coordination ID" in issue and expected in issue for issue in issues
                    ),
                    issues,
                )

    def test_allows_ordinary_h2_h100_p0_uses(self) -> None:
        sentence = (
            "Nvidia's H100 and H20 chips, the H2 2026 forecast, green H2 production, "
            "the H1 results, a P0 incident, a legal brief, and the X1 model appear in the "
            "record."
        )
        issues = validate_public_report(self.valid_report.rstrip() + "\n\n" + sentence + "\n")
        self.assertEqual(issues, [])

    def test_generation_with_scripted_llm(self) -> None:
        fake = ScriptedLLM([self.valid_report])
        result = generate_public_report(
            "PRIMARY",
            llm=fake,
            source_links=[{"label": "source", "url": "https://example.org/source"}],
        )
        self.assertEqual(result.issues, [])
        self.assertEqual(result.attempts, 1)
        self.assertEqual(result.input_mode, "primary")
        self.assertIn("# The Empty Chair", result.markdown)
        self.assertIn("PHILOSOPHY BRIEF", fake.calls[0]["system"])
        self.assertIn("LEGACY INPUT NOTE", fake.calls[0]["system"])
        self.assertIn("<<<PRIMARY", fake.calls[0]["user"])
        self.assertNotIn("<<<BRIEF", fake.calls[0]["user"])

    def test_brief_generation_with_scripted_llm(self) -> None:
        fake = ScriptedLLM([self.brief_report])
        result = generate_public_report_from_brief(
            self.brief,
            llm=fake,
            source_links=[{"label": "source", "url": "https://example.org/declaration"}],
        )
        self.assertEqual(result.issues, [])
        self.assertEqual(result.attempts, 1)
        self.assertEqual(result.input_mode, "brief")
        self.assertEqual(result.prompt_version, PUBLIC_REPORT_VERSION)
        self.assertIn("# Who Closes the Grid Bill?", result.markdown)
        system = fake.calls[0]["system"]
        self.assertIn("PHILOSOPHY BRIEF", system)
        self.assertIn("ACTUARIAL CONSTITUTIONALISM REGISTER", system)
        self.assertIn("buyer of last resort", system)
        user = fake.calls[0]["user"]
        self.assertIn("APPROVED REPORT BRIEF", user)
        self.assertIn("<<<BRIEF", user)
        self.assertIn("Data-center grid cost shift", user)
        self.assertNotIn("<<<PRIMARY", user)

    def test_generate_public_report_with_brief_keyword(self) -> None:
        fake = ScriptedLLM([self.brief_report])
        result = generate_public_report(
            llm=fake,
            brief=self.brief,
        )
        self.assertEqual(result.issues, [])
        self.assertEqual(result.input_mode, "brief")
        self.assertIn("<<<BRIEF", fake.calls[0]["user"])
        self.assertNotIn("<<<PRIMARY", fake.calls[0]["user"])

    def test_brief_generation_retries_on_leakage(self) -> None:
        bad = (
            self.valid_report.rstrip()
            + "\n\nThe pattern across all five positions is the same.\n"
        )
        fake = ScriptedLLM([bad, self.valid_report])
        result = generate_public_report_from_brief(self.brief, llm=fake)
        self.assertEqual(result.issues, [])
        self.assertEqual(result.attempts, 2)
        self.assertIn("FIX THESE PROBLEMS", fake.calls[1]["user"])
        self.assertIn("audit-structure leakage", fake.calls[1]["user"])
        self.assertIn("Do not add analysis outside the brief", fake.calls[1]["user"])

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


class ReportBriefTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = json.loads(
            (FIXTURES / "coordination_payload.json").read_text(encoding="utf-8")
        )
        self.core_report = json.loads(
            (FIXTURES / "coordination_core_report.json").read_text(encoding="utf-8")
        )
        self.coord_report = json.loads(
            (FIXTURES / "coordination_report.json").read_text(encoding="utf-8")
        )
        self.sources = json.loads(
            (FIXTURES / "coordination_sources.json").read_text(encoding="utf-8")
        )

    def _build(self, **overrides):
        kwargs = {
            "payload": self.payload,
            "core_report": self.core_report,
            "coord_report": self.coord_report,
            "sources": self.sources,
        }
        kwargs.update(overrides)
        return build_report_brief(**kwargs)

    def test_brief_contains_the_coordination_analysis(self) -> None:
        brief = self._build(run_id="run-test-1")
        self.assertIn("# Report Brief — Data-center grid cost shift", brief)
        self.assertIn("**As of:** 2026-12-16", brief)
        self.assertIn("**Run:** `run-test-1`", brief)
        self.assertIn("https://example.org/tariff", brief)
        self.assertIn("H0 — Household ratepayers", brief)
        self.assertIn("H1 — Utility Commission", brief)
        self.assertIn("**Buyer of last resort:** H1 — Utility Commission", brief)
        self.assertIn("**Resolution:** Resolved", brief)
        self.assertIn("**Buyer performance:** Fail", brief)
        self.assertIn("**Self-audit mechanism:**", brief)
        self.assertIn("**Claims in tension:** C2, C5", brief)
        self.assertIn("**Status:** Partial", brief)
        self.assertIn("**Shortfall:**", brief)
        self.assertIn("**Residual bearer:** H0 — Household ratepayers", brief)
        self.assertIn("**Promise:** The new substations will provide reliable shared grid capacity", brief)
        self.assertIn("**Redemption condition:**", brief)
        self.assertIn("FunctionalSubstitution — Unknown", brief)
        self.assertIn("UpwardAccountability — Fail", brief)
        self.assertIn("Nesting — Partial", brief)
        self.assertIn("**Counterfactual:**", brief)
        self.assertIn("**Indicators:** household monthly bill, substation capacity", brief)
        self.assertIn("**Evidence:** T1, T2", brief)
        self.assertIn("**Funded underwriter:** none identified", brief)
        self.assertIn("## Roles named in the record", brief)
        self.assertIn("P1: status is Issued", brief)
        self.assertIn("do not turn unknown into failure", brief.lower())

    def test_brief_marks_unknowns_and_gaps(self) -> None:
        brief = self._build()
        for needle in (
            "P1: status is Issued; no redemption evidence is claimed",
            "H1 / FunctionalSubstitution: outcome is Unknown",
            "H2 / Nesting: outcome is Unknown",
            "C2: the claim names no concrete units",
            "No removal counterfactual and no affordability metric are in the packet",
            "No De score, legitimacy score, or macro-organism health score is computed",
            "Absence of evidence is not default",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, brief)

    def test_brief_is_deterministic(self) -> None:
        first = self._build(run_id="run-test-1")
        second = self._build(run_id="run-test-1")
        self.assertEqual(first, second)

    def test_brief_accepts_parsed_payload_with_coordination(self) -> None:
        parsed = parse_payload(self.payload)
        self.assertEqual(self._build(payload=parsed), self._build())

    def test_brief_reads_flat_coordination_counters_and_findings(self) -> None:
        coord = {
            "topic": "Data-center grid cost shift",
            "asOf": "2026-12-16",
            "routedMode": "f6_Now",
            "violations": [
                {
                    "kind": "UnassignedBuyerOfLastResort",
                    "subject": "X0",
                    "detail": "no buyer named",
                }
            ],
            "holonCount": 3,
            "contradictionCount": 1,
            "promiseCount": 3,
            "deyiCount": 2,
            "unassignedBuyerCount": 1,
            "unknownDeYiTestCount": 4,
        }
        brief = self._build(coord_report=coord)
        self.assertIn("**Coordination audit:** route f6_Now; 1 finding(s)", brief)
        self.assertIn("holonCount: 3", brief)
        self.assertIn("unknownDeYiTestCount: 4", brief)
        self.assertIn("**UnassignedBuyerOfLastResort** `X0` — no buyer named", brief)

    def test_brief_supports_legacy_payload_without_coordination(self) -> None:
        legacy_payload = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))
        parsed = parse_payload(legacy_payload)
        brief = self._build(
            payload=parsed,
            core_report=None,
            coord_report=None,
            sources=[],
        )
        self.assertIn("No coordination layer was supplied", brief)
        self.assertIn("No coordination audit report was supplied", brief)
        self.assertIn("No core audit report was supplied", brief)
        self.assertIn("Household ratepayer", brief)
        self.assertIn("Private data-center operator", brief)
        self.assertIn("No source documents were supplied", brief)

    def test_brief_accepts_fetched_sources(self) -> None:
        legacy_payload = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))
        parsed = parse_payload(legacy_payload)
        sources = [
            FetchedSource(
                source_id="D",
                role="declared",
                uri="https://example.org/declaration",
                final_uri="https://example.org/declaration",
                title="Declared announcement",
                content="x" * 120,
                content_type="text/plain",
                fetched_at="",
                sha256="",
            ),
            FetchedSource(
                source_id="T1",
                role="trace",
                uri="https://example.org/tariff",
                final_uri="https://example.org/tariff",
                title="Tariff sheet",
                content="y" * 80,
                content_type="text/plain",
                fetched_at="",
                sha256="",
            ),
        ]
        brief = self._build(
            payload=parsed,
            core_report=None,
            coord_report=None,
            sources=sources,
        )
        self.assertIn("Declared announcement", brief)
        self.assertIn("https://example.org/tariff", brief)
        self.assertIn("120 chars", brief)
        self.assertIn("80 chars", brief)
        self.assertIn("No coordination layer was supplied", brief)

    def test_brief_reports_unsupported_and_unresolved_items(self) -> None:
        payload = {
            "topic": "Gap case",
            "claims": [
                {
                    "id": "C1",
                    "actor": "Agency",
                    "text": "Claim one.",
                    "world": "OneWorld",
                    "posture": "Pattern",
                    "confidence": 60,
                    "units": ["users"],
                },
                {
                    "id": "C2",
                    "actor": "Agency",
                    "text": "Claim two.",
                    "world": "OneWorld",
                    "posture": "Pattern",
                    "confidence": 60,
                    "units": ["users"],
                },
            ],
            "steps": [],
            "positions": [
                {
                    "positionName": "User",
                    "declaredPromise": "Service.",
                    "actual1PMechanism": "Fee.",
                    "upsideCapturer": "Firm",
                    "lossAbsorber": "User",
                    "hasFundedUnderwriter": False,
                }
            ],
            "coordination": {
                "asOf": "",
                "holons": [
                    {
                        "id": "H0",
                        "name": "Users",
                        "kind": "household",
                        "coordinationFunction": "",
                        "constituents": [],
                        "basis": "",
                        "evidenceRefs": [],
                    }
                ],
                "contradictions": [
                    {
                        "id": "X0",
                        "description": "The promise conflicts with the fee.",
                        "claimIds": ["C1", "C2"],
                        "levelHolonId": "H0",
                        "buyerOfLastResortHolonId": "",
                        "resolution": "Unknown",
                        "resolutionBasis": "",
                        "buyerPerformance": "Unknown",
                        "selfAuditMechanism": "",
                        "evidenceRefs": [],
                    }
                ],
                "promises": [
                    {
                        "id": "P0",
                        "issuerHolonId": "H0",
                        "beneficiaryHolonId": "H0",
                        "promise": "Service.",
                        "unit": "account",
                        "horizon": "2026",
                        "redemptionCondition": "Service delivered.",
                        "basis": "declared",
                        "status": "Unknown",
                        "shortfall": "",
                        "outcomeBasis": "",
                        "residualBearerHolonId": "",
                        "buyerOfLastResortHolonId": "",
                        "evidenceRefs": [],
                    }
                ],
                "deyi": [
                    {
                        "holonId": "H0",
                        "tests": [
                            {
                                "kind": "FunctionalSubstitution",
                                "outcome": "Pass",
                                "basis": "Users report no alternative.",
                                "counterfactual": "",
                                "indicators": ["accounts"],
                                "evidenceRefs": ["T9"],
                            },
                            {
                                "kind": "UpwardAccountability",
                                "outcome": "Unknown",
                                "basis": "No data.",
                                "counterfactual": "",
                                "indicators": [],
                                "evidenceRefs": [],
                            },
                        ],
                        "failureModes": [],
                        "notes": "",
                    }
                ],
            },
        }
        sources = [
            {
                "source_id": "D",
                "role": "declared",
                "title": "Declared document",
                "uri": "https://example.org/doc",
            }
        ]
        brief = build_report_brief(
            payload=payload,
            core_report=None,
            coord_report=None,
            sources=sources,
        )
        for needle in (
            "X0: resolution is Unknown; do not report it as resolved or as a failure.",
            "X0: no buyer of last resort is named; do not assign one.",
            "X0: buyer performance is Unknown; do not score it as a pass or a fail.",
            "X0: no self-audit mechanism is stated in the record; do not claim one exists.",
            "P0: status is Unknown; do not call it Defaulted or Redeemed.",
            "H0 / Nesting: test not supplied; the outcome is Unknown.",
            "H0 / UpwardAccountability: outcome is Unknown (No data.)",
            "H0 / FunctionalSubstitution: outcome is Pass but no removal counterfactual is supplied",
            "Evidence reference T9 (De-Yi H0 / FunctionalSubstitution) is not in the source map",
            "No execution trace source appears in the source map",
            "H0: no coordination function is stated",
            "H0: no basis/perspective is stated",
            "No observation date (asOf) was supplied",
            "No coordination audit report was supplied",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, brief)


class ReportPromptTests(unittest.TestCase):
    def test_public_report_prompt_is_brief_and_philosophy_grounded(self) -> None:
        lowered = PUBLIC_REPORT_SYSTEM.lower()
        for needle in (
            "report brief",
            "buyer of last resort",
            "functional substitution",
            "upward accountability",
            "nesting",
            "promise",
            "unknown",
            "loss absorber",
            "funded underwriter",
            "coordination",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, lowered)
        self.assertNotIn("Translate the older internal code", PUBLIC_REPORT_SYSTEM)
        self.assertNotIn("You are given an internal primary document", PUBLIC_REPORT_SYSTEM)
        self.assertIn("H0", PUBLIC_REPORT_SYSTEM)
        self.assertIn("all five positions", PUBLIC_REPORT_SYSTEM)

    def test_coordination_extraction_prompt_covers_schema_and_honesty(self) -> None:
        for needle in (
            "coordination",
            "holons",
            "contradictions",
            "promises",
            "deyi",
            "FunctionalSubstitution",
            "UpwardAccountability",
            "Nesting",
            "buyerOfLastResortHolonId",
            "residualBearerHolonId",
            "Unknown",
            "Issued",
            "Defaulted",
            "counterfactual",
            "selfAuditMechanism",
            "price",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, COORDINATION_EXTRACTION_SYSTEM)

    def test_system_prompt_attaches_philosophy_and_register(self) -> None:
        philosophy = load_philosophy_brief()
        self.assertIn("Functional substitution", philosophy)
        self.assertIn("buyer of last resort", philosophy.lower())
        self.assertIn("Unknown", philosophy)
        register = load_register_reference()
        self.assertIn("Actuarial Constitutionalism", register)
        brief_prompt = build_report_system_prompt(brief_mode=True)
        self.assertIn("PHILOSOPHY BRIEF", brief_prompt)
        self.assertIn("ACTUARIAL CONSTITUTIONALISM REGISTER", brief_prompt)
        self.assertIn("Functional substitution", brief_prompt)
        self.assertNotIn("LEGACY INPUT NOTE", brief_prompt)
        legacy_prompt = build_report_system_prompt(brief_mode=False)
        self.assertIn("PHILOSOPHY BRIEF", legacy_prompt)
        self.assertIn("LEGACY INPUT NOTE", legacy_prompt)


if __name__ == "__main__":
    unittest.main()
