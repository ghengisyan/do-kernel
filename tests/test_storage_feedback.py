from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from support import PROJECT_ROOT, make_settings

from do_kernel.feedback import FeedbackError, record_feedback
from do_kernel.learning import build_learning_block, consolidate_feedback
from do_kernel.llm import ScriptedLLM
from do_kernel.models import parse_payload
from do_kernel.storage import (
    add_feedback,
    connect,
    export_ranked_csv,
    get_active_lesson_version,
    get_run,
    list_feedback,
    list_lesson_versions,
    save_run,
)

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


def sample_report() -> dict:
    return {
        "topic": "Data-center cost shift",
        "routedMode": "f6_Now",
        "violations": [
            {"kind": "StrippedUnits", "claimId": "C2", "actor": "Utility Commission", "detail": "x"},
            {"kind": "UnmarkedBoxShift", "fromId": "C1", "toId": "C2", "fromBox": "1L", "toBox": "1P", "connective": "therefore"},
            {"kind": "UnfundedLiability", "position": "Household ratepayer", "upsideCapturer": "Private data-center operator", "lossAbsorber": "Household ratepayer"},
        ],
        "validClaims": 1,
        "totalClaims": 2,
        "unfundedCount": 1,
        "boxShiftCount": 1,
        "strippedCount": 1,
        "lawInflatedCount": 0,
        "brokenReferenceCount": 0,
        "riskScore": 6,
    }


class StorageFeedbackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.settings = make_settings(self.root)
        self.conn = connect(self.settings.db_path)
        self.payload_data = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))
        self.payload = parse_payload(self.payload_data)
        save_run(
            self.conn,
            run_id="run-test-1",
            created_at="2026-12-16T00:00:00Z",
            topic=self.payload.topic,
            report=sample_report(),
            payload=self.payload_data,
            ledger_md="# Ledger\n",
            sources=[
                {
                    "source_id": "D",
                    "role": "declared",
                    "uri": "declared.txt",
                    "final_uri": "declared.txt",
                    "title": "Declared",
                    "fetched_at": "now",
                    "content_type": "text/plain",
                    "sha256": "abc",
                    "channel": "file",
                    "metadata": {},
                    "content": "declared text",
                }
            ],
            model="test-model",
            provider="test",
            prompt_version="p",
        )

    def tearDown(self) -> None:
        self.conn.close()
        self.tmp.cleanup()

    def test_run_roundtrip_and_feedback_injection(self) -> None:
        run = get_run(self.conn, "run-test-1")
        self.assertIsNotNone(run)
        self.assertEqual(run["payload"]["claims"][0]["id"], "C1")
        feedback = record_feedback(
            self.conn,
            run_id="run-test-1",
            target="claim:C1",
            verdict="false_positive",
            note="This is a reported claim, not the extractor's own claim.",
        )
        self.assertGreater(feedback["feedback_id"], 0)
        block, meta = build_learning_block(self.conn, "data center")
        self.assertIn("Recent human feedback", block)
        self.assertIn("reported claim", block)
        self.assertEqual(meta["learning_version"], 0)

    def test_bad_target_and_corrected_payload(self) -> None:
        with self.assertRaises(FeedbackError):
            record_feedback(self.conn, run_id="run-test-1", target="claim:C999", verdict="note")
        corrected = json.loads(json.dumps(self.payload_data))
        corrected["claims"][1]["units"] = ["residential_kwh"]
        feedback = record_feedback(
            self.conn,
            run_id="run-test-1",
            target="violation:0",
            verdict="correction",
            note="Fixed units",
            corrected_payload=corrected,
        )
        self.assertIsNotNone(feedback["gold_id"])
        rows = list_feedback(self.conn, run_id="run-test-1")
        self.assertEqual(rows[-1]["corrected_payload"]["claims"][1]["units"], ["residential_kwh"])

    def test_consolidation_and_rollback(self) -> None:
        record_feedback(
            self.conn,
            run_id="run-test-1",
            target="claim:C1",
            verdict="mislabel",
            note="Do not read a quoted opponent claim as the speaker's own 1L law.",
        )
        result = consolidate_feedback(self.conn, use_llm=False)
        self.assertEqual(result["version"], 1)
        active = get_active_lesson_version(self.conn)
        self.assertIsNotNone(active)
        self.assertEqual(active["version"], 1)
        block, meta = build_learning_block(self.conn, "data center")
        self.assertIn("Consolidated lessons", block)
        self.assertNotIn("Recent human feedback", block)
        self.assertEqual(meta["learning_version"], 1)
        # Add one more feedback and a second version; rolling back should restore v1.
        add_feedback(
            self.conn,
            run_id="run-test-1",
            target="run",
            verdict="false_negative",
            note="Missed the missing underwriter.",
        )
        result2 = consolidate_feedback(self.conn, use_llm=False)
        self.assertEqual(result2["version"], 2)
        versions = list_lesson_versions(self.conn)
        self.assertEqual(versions[0]["status"], "active")
        from do_kernel.storage import rollback_learning

        restored = rollback_learning(self.conn)
        self.assertEqual(restored, 1)

    def test_llm_lesson_synthesis_path(self) -> None:
        record_feedback(
            self.conn,
            run_id="run-test-1",
            target="claim:C1",
            verdict="mislabel",
            note="Quoted opponent claim was mistaken for the speaker's own law.",
        )
        fake = ScriptedLLM(
            [
                json.dumps(
                    {
                        "lessons": [
                            {
                                "kind": "classification",
                                "text": "Do not attribute a quoted opponent's claim to the speaker.",
                                "feedback_ids": [1],
                            }
                        ]
                    }
                )
            ]
        )
        result = consolidate_feedback(self.conn, llm=fake, use_llm=True, model_name="fake")
        self.assertTrue(result["llm_used"])
        self.assertEqual(result["version"], 1)
        self.assertIn("Current active lessons", fake.calls[0]["user"])
        active = get_active_lesson_version(self.conn)
        self.assertEqual(active["lessons"][0]["kind"], "classification")

    def test_export_csv(self) -> None:
        path = export_ranked_csv(self.conn, self.root / "ranked.csv")
        text = path.read_text(encoding="utf-8-sig")
        self.assertIn("run-test-1", text)
        self.assertIn("risk_score", text)


if __name__ == "__main__":
    unittest.main()
