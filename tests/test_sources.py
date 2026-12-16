from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from support import PROJECT_ROOT, make_settings

from do_kernel.models import parse_payload
from do_kernel.sources import (
    FetchedSource,
    build_source_blocks,
    check_evidence,
    load_source,
)

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


class SourceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.settings = make_settings(self.root)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_load_html_file(self) -> None:
        path = self.root / "page.html"
        path.write_text(
            "<html><head><title>Test Policy</title><style>.x{}</style></head>"
            "<body><script>hidden()</script><h1>Policy</h1><p>Ratepayers pay.</p></body></html>",
            encoding="utf-8",
        )
        source = load_source(str(path), source_id="D", role="declared", settings=self.settings)
        self.assertEqual(source.title, "Test Policy")
        self.assertIn("Ratepayers pay", source.content)
        self.assertNotIn("hidden()", source.content)
        self.assertEqual(source.content_type, "text/html")

    def test_load_plain_text(self) -> None:
        path = self.root / "doc.txt"
        path.write_text("A concrete policy statement.", encoding="utf-8")
        source = load_source(str(path), source_id="T1", role="trace", settings=self.settings)
        self.assertEqual(source.title, "doc.txt")
        self.assertIn("concrete policy", source.content)

    def test_source_blocks_truncate(self) -> None:
        source = FetchedSource(
            source_id="D",
            role="declared",
            uri="x",
            final_uri="x",
            title="X",
            content="a" * 10_000,
            content_type="text/plain",
            fetched_at="now",
            sha256="0",
        )
        block = build_source_blocks([source], max_source_chars=100, max_total_chars=1000)
        self.assertIn("TRUNCATED", block)
        self.assertIn("SOURCE [D]", block)

    def test_evidence_check(self) -> None:
        payload_data = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))
        payload = parse_payload(payload_data)
        declared = FetchedSource("D", "declared", "x", "x", "x", "An inevitable law of nature; grid expansion therefore must be financed by every residential customer.", "text/plain", "now", "0")
        trace = FetchedSource("T1", "trace", "x", "x", "x", "The tariff sheet places the full cost of new substations on household ratepayers.", "text/plain", "now", "0")
        result = check_evidence(payload, [declared, trace])
        self.assertEqual(result["claims_with_evidence"], 2)
        self.assertEqual(result["warnings"], [])
        payload.claims[0].quote = "a phrase that is not in the source"
        result = check_evidence(payload, [declared, trace])
        self.assertEqual(result["warnings"][0]["kind"], "quote_not_found")
        payload.claims[0].source_id = "T9"
        result = check_evidence(payload, [declared, trace])
        self.assertTrue(any(w["kind"] == "unknown_source" for w in result["warnings"]))


if __name__ == "__main__":
    unittest.main()
