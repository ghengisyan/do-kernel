from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from support import PROJECT_ROOT, make_settings

from do_kernel.feedback import record_feedback
from do_kernel.learning import build_learning_block
from do_kernel.llm import ScriptedLLM
from do_kernel.pipeline import PipelineError, evaluate_gold_examples, run_audit
from do_kernel.storage import connect, get_run, get_sources

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


class PipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.settings = make_settings(self.root)
        self.conn = connect(self.settings.db_path)
        self.declared = Path(FIXTURES / "declared.txt")
        self.trace = Path(FIXTURES / "trace.txt")
        self.payload = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))

    def tearDown(self) -> None:
        self.conn.close()
        self.tmp.cleanup()

    def test_run_audit_with_fake_llm(self) -> None:
        fake = ScriptedLLM([json.dumps(self.payload)])
        result = run_audit(
            self.conn,
            self.settings,
            llm=fake,
            declared_specs=[str(self.declared)],
            trace_specs=[str(self.trace)],
            generate_public_report=False,
        )
        report = result.report
        kinds = [v.get("kind") for v in report.get("violations", [])]
        self.assertEqual(report["routedMode"], "f6_Now")
        self.assertEqual(report["riskScore"], 6)
        self.assertEqual(report["totalClaims"], 2)
        self.assertEqual(report["validClaims"], 1)
        self.assertEqual(report["unfundedCount"], 1)
        self.assertEqual(report["boxShiftCount"], 1)
        self.assertEqual(report["strippedCount"], 1)
        self.assertIn("StrippedUnits", kinds)
        self.assertIn("UnmarkedBoxShift", kinds)
        self.assertIn("UnfundedLiability", kinds)
        self.assertTrue((result.artifacts_dir / "ledger.md").is_file())
        self.assertTrue((result.artifacts_dir / "payload.json").is_file())
        run = get_run(self.conn, result.run_id)
        self.assertIsNotNone(run)
        self.assertEqual(run["report"]["riskScore"], 6)
        self.assertEqual(len(get_sources(self.conn, result.run_id)), 2)
        self.assertEqual(len(fake.calls), 1)
        self.assertIn("SOURCE [D]", fake.calls[0]["user"])
        self.assertIn("SOURCE [T1]", fake.calls[0]["user"])
        self.assertEqual(result.meta["evidence"]["warnings"], [])

    def test_feedback_is_injected_on_next_run(self) -> None:
        first_fake = ScriptedLLM([json.dumps(self.payload)])
        first = run_audit(
            self.conn,
            self.settings,
            llm=first_fake,
            declared_specs=[str(self.declared)],
            trace_specs=[str(self.trace)],
            generate_public_report=False,
        )
        note = "The Commission is reporting a claim it rejects; do not tag it as the speaker's own 1L."
        record_feedback(self.conn, run_id=first.run_id, target="claim:C1", verdict="mislabel", note=note)
        second_fake = ScriptedLLM([json.dumps(self.payload)])
        second = run_audit(
            self.conn,
            self.settings,
            llm=second_fake,
            declared_specs=[str(self.declared)],
            trace_specs=[str(self.trace)],
            generate_public_report=False,
        )
        self.assertIn("Recent human feedback", second_fake.calls[0]["system"])
        self.assertIn(note, second_fake.calls[0]["system"])
        self.assertEqual(second.meta["learning"]["learning_version"], 0)

    def test_trace_requirement(self) -> None:
        fake = ScriptedLLM([json.dumps(self.payload)])
        with self.assertRaises(PipelineError):
            run_audit(
                self.conn,
                self.settings,
                llm=fake,
                declared_specs=[str(self.declared)],
                generate_public_report=False,
            )

    def test_declared_only(self) -> None:
        fake = ScriptedLLM([json.dumps(self.payload)])
        result = run_audit(
            self.conn,
            self.settings,
            llm=fake,
            declared_specs=[str(self.declared)],
            declared_only=True,
            generate_public_report=False,
        )
        self.assertEqual(result.report["routedMode"], "f6_Now")
        self.assertEqual(len(result.sources), 1)

    def test_payload_override_without_llm(self) -> None:
        result = run_audit(
            self.conn,
            self.settings,
            payload_override=self.payload,
        )
        self.assertEqual(result.report["riskScore"], 6)
        self.assertEqual(result.payload.topic, "Data-center cost shift")
        self.assertEqual(result.meta["payload_override"], True)
        self.assertEqual(len(result.sources), 0)

    def test_eval_against_corrected_gold(self) -> None:
        first_fake = ScriptedLLM([json.dumps(self.payload)])
        first = run_audit(
            self.conn,
            self.settings,
            llm=first_fake,
            declared_specs=[str(self.declared)],
            trace_specs=[str(self.trace)],
            generate_public_report=False,
        )
        corrected = json.loads(json.dumps(self.payload))
        corrected["claims"][1]["units"] = ["residential_kwh"]
        record_feedback(
            self.conn,
            run_id=first.run_id,
            target="violation:0",
            verdict="correction",
            note="Corrected units",
            corrected_payload=corrected,
        )
        second_fake = ScriptedLLM([json.dumps(corrected)])
        summary = evaluate_gold_examples(self.conn, self.settings, second_fake)
        self.assertEqual(summary["examples"], 1)
        self.assertEqual(summary["mean_score"], 1.0)
        self.assertEqual(summary["errors"], [])


if __name__ == "__main__":
    unittest.main()
