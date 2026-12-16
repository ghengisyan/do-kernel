from __future__ import annotations

import json
import unittest
from pathlib import Path

from support import PROJECT_ROOT

from do_kernel.models import PayloadValidationError, parse_payload

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


class ModelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload_data = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))

    def test_parse_fixture(self) -> None:
        payload = parse_payload(self.payload_data)
        self.assertEqual(payload.topic, "Data-center cost shift")
        self.assertEqual(len(payload.claims), 2)
        self.assertEqual(payload.claims[0].world, "OneWorld")
        self.assertEqual(payload.claims[1].units, [])
        self.assertEqual(payload.claims[0].source_id, "D")
        self.assertIn("therefore", self.payload_data["steps"][0]["connective"])

    def test_alias_normalization(self) -> None:
        data = {
            "topic": "Alias",
            "claims": [
                {
                    "id": "A",
                    "actor": "X",
                    "text": "Y",
                    "world": "two worlds",
                    "posture": "pattern",
                    "confidence": "87",
                    "units": "apples",
                }
            ],
            "steps": [],
            "positions": [
                {
                    "positionName": "P",
                    "declaredPromise": "D",
                    "actual1PMechanism": "M",
                    "upsideCapturer": "U",
                    "lossAbsorber": "L",
                    "hasFundedUnderwriter": "true",
                }
            ],
        }
        payload = parse_payload(data)
        self.assertEqual(payload.claims[0].world, "TwoWorlds")
        self.assertEqual(payload.claims[0].posture, "Pattern")
        self.assertEqual(payload.claims[0].confidence, 87)
        self.assertEqual(payload.claims[0].units, ["apples"])
        self.assertTrue(payload.positions[0].has_funded_underwriter)

    def test_duplicate_ids_rejected(self) -> None:
        data = json.loads(json.dumps(self.payload_data))
        data["claims"][1]["id"] = "C1"
        with self.assertRaises(PayloadValidationError):
            parse_payload(data)

    def test_empty_positions_rejected(self) -> None:
        data = json.loads(json.dumps(self.payload_data))
        data["positions"] = []
        with self.assertRaises(PayloadValidationError):
            parse_payload(data)

    def test_broken_reference_is_left_for_the_kernel(self) -> None:
        data = json.loads(json.dumps(self.payload_data))
        data["steps"][0]["conclusionId"] = "C999"
        payload = parse_payload(data)
        self.assertEqual(payload.steps[0].conclusion_id, "C999")


if __name__ == "__main__":
    unittest.main()
