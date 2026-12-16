from __future__ import annotations

import json
import unittest

from support import PROJECT_ROOT

from do_kernel.evaluation import compare_payloads
from do_kernel.models import parse_payload

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"


class EvaluationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))
        self.payload = parse_payload(self.data)

    def test_identical_scores_one(self) -> None:
        detail = compare_payloads(self.payload, self.payload)
        self.assertEqual(detail["score"], 1.0)
        self.assertEqual(detail["metrics"]["claim_f1"], 1.0)
        self.assertEqual(detail["metrics"]["label_accuracy"], 1.0)

    def test_changed_labels_reduce_score(self) -> None:
        changed = json.loads(json.dumps(self.data))
        changed["claims"][0]["posture"] = "Pattern"
        changed["claims"][0]["units"] = []
        changed["positions"][0]["hasFundedUnderwriter"] = True
        detail = compare_payloads(parse_payload(changed), self.payload)
        self.assertLess(detail["score"], 1.0)
        self.assertLess(detail["metrics"]["label_accuracy"], 1.0)
        self.assertLess(detail["metrics"]["unit_similarity"], 1.0)
        self.assertLess(detail["metrics"]["funded_accuracy"], 1.0)

    def test_missing_claim_reduces_f1(self) -> None:
        changed = json.loads(json.dumps(self.data))
        changed["claims"] = changed["claims"][:1]
        detail = compare_payloads(parse_payload(changed), self.payload)
        self.assertLess(detail["metrics"]["claim_f1"], 1.0)
        self.assertEqual(detail["unmatched_gold_claim_ids"], ["C2"])


if __name__ == "__main__":
    unittest.main()
