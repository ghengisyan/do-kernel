"""Regression tests for the EC Commentary (distribution) lane.

These guard the 17 Dec 2026 corrections to the Nvidia/Lutnick pilot:
- an attention brief is seed material, not a fact-check;
- checkable facts must be resolved against primary records before "Unknown";
- attention-derived queue items start as draft with verification pending;
- publish --live refuses a pending/unverified item until `queue verify` records the ledger.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "ec" / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import ec_attention  # noqa: E402
import ec_lenses  # noqa: E402
import ec_pipeline  # noqa: E402
import ec_queue_from_attention  # noqa: E402


MINI_BRIEF = """# Attention brief — test

## 5. X thread (2 posts)

1. First post about a dated public fact.
2. Second post that cites a claim.

## 6. Threads post

A short native Threads post.

## 8. What must be labeled Unknown

- **Unknown:** a checkable claim that should have been resolved.

## 9. The one receipt to anchor it

**Verified document:** a public notice.

**Title:** A Test Title
**Deck:** A test deck.
"""


class AttentionPromptTests(unittest.TestCase):
    def test_prompt_requires_fact_resolution_before_unknown(self) -> None:
        prompt = ec_attention.build_prompt("Test topic", "lens text")
        self.assertIn("Resolve checkable facts before calling them Unknown", prompt)
        self.assertIn("Two documents written on different dates are not a contradiction", prompt)
        self.assertIn("seed material, not a publishable essay", prompt)
        self.assertIn("not proof that \"four internets\" disagree", prompt)

    def test_deepseek_prompt_is_independent_and_dated(self) -> None:
        prompt = ec_lenses.build_deepseek_prompt("Test topic")
        self.assertIn("Do not speculate about what other lenses might say", prompt)
        self.assertNotIn("Include what other lenses", prompt)
        self.assertIn("Today is 20", prompt)
        self.assertIn("check the most recent primary record", prompt)


class AttentionQueueTests(unittest.TestCase):
    def test_attention_queue_item_starts_draft_and_unverified(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            brief = Path(td) / "attention-brief.md"
            brief.write_text(MINI_BRIEF, encoding="utf-8")
            out = Path(td) / "queue-item.json"
            rc = ec_queue_from_attention.main([
                "--brief", str(brief),
                "--slug", "test-topic",
                "--id", "test-item",
                "--out", str(out),
            ])
            self.assertEqual(rc, 0)
            item = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(item["status"], "draft")
            self.assertTrue(item["verification"]["required"])
            self.assertEqual(item["verification"]["status"], "pending")
            self.assertFalse(ec_pipeline._verification_ok(item))


class PublicationGateTests(unittest.TestCase):
    def test_verification_gate(self) -> None:
        self.assertTrue(ec_pipeline._verification_ok({"id": "legacy"}))
        self.assertFalse(ec_pipeline._verification_ok(
            {"verification": {"required": True, "status": "pending"}}
        ))
        self.assertTrue(ec_pipeline._verification_ok(
            {"verification": {"required": True, "status": "verified"}}
        ))
        self.assertTrue(ec_pipeline._verification_ok(
            {"verification": {"required": False, "status": "pending"}}
        ))

    def test_queue_verify_records_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "ec").mkdir()
            queue_path = root / "ec" / "queue.json"
            queue_path.write_text(json.dumps({
                "version": 1,
                "items": [{"id": "item-1", "status": "draft", "approval": "human"}],
            }), encoding="utf-8")
            config = {"_root": str(root), "paths": {"queue": "ec/queue.json"}}
            args = argparse.Namespace(
                action="verify", id="item-1", sources="sources.json",
                note="checked against primary releases", file=None,
            )
            rc = ec_pipeline.cmd_queue(args, config)
            self.assertEqual(rc, 0)
            saved = json.loads(queue_path.read_text(encoding="utf-8"))
            verification = saved["items"][0]["verification"]
            self.assertEqual(verification["status"], "verified")
            self.assertTrue(verification["required"])
            self.assertEqual(verification["sources"], "sources.json")
            self.assertTrue(ec_pipeline._verification_ok(saved["items"][0]))

    def test_parser_accepts_queue_verify(self) -> None:
        parser = ec_pipeline.build_parser()
        args = parser.parse_args([
            "queue", "verify", "--id", "item-1", "--sources", "sources.json",
            "--note", "checked",
        ])
        self.assertEqual(args.action, "verify")
        self.assertEqual(args.sources, "sources.json")

    def test_queue_approve_persists(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "ec").mkdir()
            queue_path = root / "ec" / "queue.json"
            queue_path.write_text(json.dumps({
                "version": 1,
                "items": [{"id": "item-1", "status": "draft", "approval": "human"}],
            }), encoding="utf-8")
            config = {"_root": str(root), "paths": {"queue": "ec/queue.json"}}
            args = argparse.Namespace(
                action="approve", id="item-1", sources=None, note=None, file=None,
            )
            rc = ec_pipeline.cmd_queue(args, config)
            self.assertEqual(rc, 0)
            saved = json.loads(queue_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["items"][0]["approval"], "human")
            self.assertIn("approved_at", saved["items"][0])


if __name__ == "__main__":
    unittest.main()
