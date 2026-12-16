from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from support import PROJECT_ROOT

from do_kernel.models import PayloadValidationError, parse_coordination, parse_payload

FIXTURES = PROJECT_ROOT / "tests" / "fixtures"
KERNEL_SAMPLES = PROJECT_ROOT / "kernel" / "samples"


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


class CoordinationModelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.raw = json.loads(
            (KERNEL_SAMPLES / "coordination_clean.json").read_text(encoding="utf-8")
        )

    def test_old_payload_without_coordination_is_unchanged(self) -> None:
        data = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))
        payload = parse_payload(data)
        self.assertIsNone(payload.coordination)
        self.assertNotIn("coordination", payload.to_dict())
        self.assertNotIn("coordination", payload.to_lean_dict())

    def test_null_coordination_is_treated_as_absent(self) -> None:
        data = json.loads((FIXTURES / "payload.json").read_text(encoding="utf-8"))
        data["coordination"] = None
        payload = parse_payload(data)
        self.assertIsNone(payload.coordination)
        self.assertNotIn("coordination", payload.to_lean_dict())

    def test_coordination_parses_and_round_trips(self) -> None:
        payload = parse_payload(self.raw)
        coord = payload.coordination
        self.assertIsNotNone(coord)
        assert coord is not None
        self.assertEqual(coord.as_of, "2026-12-16")
        self.assertEqual([h.id for h in coord.holons], ["H0", "H1", "H2", "H3"])
        self.assertEqual([c.id for c in coord.contradictions], ["X0", "X1"])
        self.assertEqual([p.id for p in coord.promises], ["P0", "P1", "P2", "P3"])
        self.assertEqual([a.holon_id for a in coord.deyi], ["H2", "H3"])
        self.assertEqual(
            [t.kind for t in coord.deyi[0].tests],
            ["FunctionalSubstitution", "UpwardAccountability", "Nesting"],
        )
        self.assertEqual(coord.deyi[0].failure_modes, ["AccountabilityDecoupling"])
        self.assertEqual(coord.deyi[0].tests[0].outcome, "Unknown")
        self.assertEqual(coord.promises[1].status, "Issued")

        lean = payload.to_lean_dict()
        self.assertEqual(lean["coordination"], self.raw["coordination"])
        self.assertEqual(payload.to_dict()["coordination"], self.raw["coordination"])
        self.assertEqual(parse_payload(lean), payload)
        self.assertEqual(
            parse_coordination(self.raw["coordination"]),
            payload.coordination,
        )

    def test_coordination_serialization_preserves_keys_and_order(self) -> None:
        coordination = parse_payload(self.raw).to_lean_dict()["coordination"]
        self.assertEqual(
            list(coordination),
            ["asOf", "holons", "contradictions", "promises", "deyi"],
        )
        self.assertEqual(
            list(coordination["holons"][0]),
            [
                "id",
                "name",
                "kind",
                "coordinationFunction",
                "constituents",
                "basis",
                "evidenceRefs",
            ],
        )
        self.assertEqual(
            list(coordination["contradictions"][0]),
            [
                "id",
                "description",
                "claimIds",
                "levelHolonId",
                "buyerOfLastResortHolonId",
                "resolution",
                "resolutionBasis",
                "buyerPerformance",
                "selfAuditMechanism",
                "evidenceRefs",
            ],
        )
        self.assertEqual(
            list(coordination["promises"][0]),
            [
                "id",
                "issuerHolonId",
                "beneficiaryHolonId",
                "promise",
                "unit",
                "horizon",
                "redemptionCondition",
                "basis",
                "status",
                "shortfall",
                "outcomeBasis",
                "residualBearerHolonId",
                "buyerOfLastResortHolonId",
                "evidenceRefs",
            ],
        )
        self.assertEqual(
            list(coordination["deyi"][0]),
            ["holonId", "tests", "failureModes", "notes"],
        )
        self.assertEqual(
            list(coordination["deyi"][0]["tests"][0]),
            ["kind", "outcome", "basis", "counterfactual", "indicators", "evidenceRefs"],
        )

    def test_structural_findings_are_left_for_the_kernel(self) -> None:
        data = copy.deepcopy(self.raw)
        coord = data["coordination"]
        coord["asOf"] = ""
        coord["holons"][0]["name"] = ""
        coord["holons"][0]["constituents"] = ["H404"]
        coord["holons"].append(copy.deepcopy(coord["holons"][0]))
        coord["contradictions"][0]["claimIds"] = ["C1"]
        coord["contradictions"][0]["resolution"] = "Resolved"
        coord["contradictions"][0]["buyerOfLastResortHolonId"] = ""
        coord["promises"][0]["shortfall"] = ""
        coord["deyi"][0]["tests"] = []
        coord["deyi"][0]["failureModes"] = ["FunctionalDrift"]
        payload = parse_payload(data)
        self.assertIsNotNone(payload.coordination)
        assert payload.coordination is not None
        self.assertEqual(payload.coordination.as_of, "")
        self.assertEqual(len(payload.coordination.holons), 5)
        self.assertEqual(payload.coordination.holons[0].name, "")
        self.assertEqual(payload.coordination.deyi[0].tests, [])

    def test_malformed_coordination_raises_clear_errors(self) -> None:
        base = copy.deepcopy(self.raw)
        cases = [
            (
                "coordination not an object",
                lambda d: d.__setitem__("coordination", []),
                "coordination must be an object",
            ),
            (
                "missing asOf",
                lambda d: d["coordination"].pop("asOf"),
                "coordination.asOf is required",
            ),
            (
                "asOf wrong type",
                lambda d: d["coordination"].__setitem__("asOf", 20261216),
                "coordination.asOf must be a string",
            ),
            (
                "holons not a list",
                lambda d: d["coordination"].__setitem__("holons", {}),
                "coordination.holons must be a list",
            ),
            (
                "holon missing constituents",
                lambda d: d["coordination"]["holons"][0].pop("constituents"),
                "coordination.holons[0].constituents is required",
            ),
            (
                "holon constituent wrong type",
                lambda d: d["coordination"]["holons"][0].__setitem__("constituents", [1]),
                "coordination.holons[0].constituents[0] must be a string",
            ),
            (
                "contradiction missing claimIds",
                lambda d: d["coordination"]["contradictions"][0].pop("claimIds"),
                "coordination.contradictions[0].claimIds is required",
            ),
            (
                "bad resolution enum",
                lambda d: d["coordination"]["contradictions"][0].__setitem__(
                    "resolution", "Pending"
                ),
                "coordination.contradictions[0].resolution must be one of "
                "Resolved, Unresolved, Deferred, Unknown; got 'Pending'",
            ),
            (
                "bad buyerPerformance enum",
                lambda d: d["coordination"]["contradictions"][0].__setitem__(
                    "buyerPerformance", "Maybe"
                ),
                "coordination.contradictions[0].buyerPerformance must be one of",
            ),
            (
                "promise missing shortfall",
                lambda d: d["coordination"]["promises"][0].pop("shortfall"),
                "coordination.promises[0].shortfall is required",
            ),
            (
                "bad promise status enum",
                lambda d: d["coordination"]["promises"][0].__setitem__("status", "Unpaid"),
                "coordination.promises[0].status must be one of "
                "Redeemed, Partial, Defaulted, Issued, Unknown; got 'Unpaid'",
            ),
            (
                "bad De-Yi test kind enum",
                lambda d: d["coordination"]["deyi"][0]["tests"][0].__setitem__(
                    "kind", "Vibes"
                ),
                "coordination.deyi[0].tests[0].kind must be one of",
            ),
            (
                "bad De-Yi outcome enum",
                lambda d: d["coordination"]["deyi"][0]["tests"][0].__setitem__(
                    "outcome", "Maybe"
                ),
                "coordination.deyi[0].tests[0].outcome must be one of",
            ),
            (
                "missing De-Yi notes",
                lambda d: d["coordination"]["deyi"][0].pop("notes"),
                "coordination.deyi[0].notes is required",
            ),
            (
                "failureModes not a list",
                lambda d: d["coordination"]["deyi"][0].__setitem__(
                    "failureModes", "FunctionalDrift"
                ),
                "coordination.deyi[0].failureModes must be a list",
            ),
            (
                "bad failure mode enum",
                lambda d: d["coordination"]["deyi"][0].__setitem__(
                    "failureModes", ["Drift"]
                ),
                "coordination.deyi[0].failureModes[0] must be one of",
            ),
            (
                "test indicators not a list",
                lambda d: d["coordination"]["deyi"][0]["tests"][0].__setitem__(
                    "indicators", "household_bill_usd"
                ),
                "coordination.deyi[0].tests[0].indicators must be a list of strings",
            ),
        ]
        for label, mutate, expected in cases:
            with self.subTest(case=label):
                data = copy.deepcopy(base)
                mutate(data)
                with self.assertRaises(PayloadValidationError) as ctx:
                    parse_payload(data)
                self.assertIn(expected, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
