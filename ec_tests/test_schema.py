"""Tests for the EC payload schema and the self-contained validator."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402
from ec_kernel.schema import (  # noqa: E402
    SchemaIssue,
    load_schema,
    validate_instance,
    validate_payload,
)

try:  # optional cross-check; the runtime does not require it
    import jsonschema as _jsonschema
except Exception:  # pragma: no cover - environment dependent
    _jsonschema = None


class SchemaTests(unittest.TestCase):
    def test_schema_file_is_valid_json_schema(self) -> None:
        schema = load_schema()
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for key in (
            "schemaVersion",
            "case",
            "sources",
            "holons",
            "boundaryEvents",
            "pinMu",
            "stabilityGradient",
            "corePeriphery",
            "deYi",
            "macrosystemicConsensus",
            "unknowns",
            "falsifiers",
        ):
            self.assertIn(key, schema["required"])
            self.assertIn(key, schema["properties"])
        if _jsonschema is not None:
            _jsonschema.Draft202012Validator.check_schema(schema)

    def test_template_validates_with_subset_validator(self) -> None:
        issues = validate_payload(support.template())
        self.assertEqual([], issues)

    @unittest.skipIf(_jsonschema is None, "jsonschema is not installed")
    def test_template_validates_with_jsonschema(self) -> None:
        validator = _jsonschema.Draft202012Validator(load_schema())
        errors = list(validator.iter_errors(support.template()))
        self.assertEqual([], [f"{list(e.path)}: {e.message}" for e in errors])

    @unittest.skipIf(_jsonschema is None, "jsonschema is not installed")
    def test_validator_agrees_with_jsonschema_on_fixtures(self) -> None:
        schema = load_schema()
        validator = _jsonschema.Draft202012Validator(schema)
        paths = [support.TEMPLATE_PATH] + sorted(support.FIXTURES_DIR.glob("*.json"))
        checked = 0
        for path in paths:
            if path.name == "expected.json":
                continue
            payload = json.loads(path.read_text(encoding="utf-8"))
            ours = bool(validate_payload(payload))
            theirs = bool(list(validator.iter_errors(payload)))
            self.assertEqual(ours, theirs, f"validator disagreement on {path.name}")
            checked += 1
        self.assertGreaterEqual(checked, 10)

    def test_missing_required_top_level_key(self) -> None:
        payload = support.fresh()
        del payload["falsifiers"]
        issues = validate_payload(payload)
        self.assertTrue(any(i.path == "$.falsifiers" for i in issues), [str(i) for i in issues])

    def test_additional_property_is_rejected(self) -> None:
        payload = support.fresh()
        payload["case"]["legitimacyScore"] = 0.9
        issues = validate_payload(payload)
        self.assertTrue(any("legitimacyScore" in i.path for i in issues), [str(i) for i in issues])

    def test_wrong_type(self) -> None:
        payload = support.fresh()
        payload["holons"][0]["level"] = "zero"
        issues = validate_payload(payload)
        self.assertTrue(any("level" in i.path for i in issues), [str(i) for i in issues])

    def test_enum_value(self) -> None:
        payload = support.fresh()
        payload["pinMu"][0]["direction"] = "sideways"
        issues = validate_payload(payload)
        self.assertTrue(any("direction" in i.path for i in issues), [str(i) for i in issues])

    def test_const_schema_version(self) -> None:
        payload = support.fresh()
        payload["schemaVersion"] = "0.2"
        self.assertEqual([], validate_payload(payload))
        payload["schemaVersion"] = "0.1"
        self.assertEqual([], validate_payload(payload), "0.1 payloads remain valid")
        payload["schemaVersion"] = "0.9"
        issues = validate_payload(payload)
        self.assertTrue(any(i.path == "$.schemaVersion" for i in issues), [str(i) for i in issues])

    def test_optional_alpha_02_fields_validate(self) -> None:
        payload = support.fresh()
        self.assertEqual("closed", support.holon(payload, "H2")["fCycle"]["cycleStatus"])
        self.assertEqual("core", support.pinmu(payload)["selectorScope"])
        support.pinmu(payload)["capture"]["basis"] = "Checked appointment, funding, and information channels."
        payload["deYi"]["levels"][0]["residualOwner"] = {
            "status": "distributed",
            "owner": "H1 and H0",
            "ownerHolons": ["H1", "H0"],
            "residual": "Shared monitoring cost.",
            "evidence": ["S2"],
        }
        self.assertEqual([], validate_payload(payload))

    def test_reported_status_is_accepted(self) -> None:
        payload = support.fresh()
        support.event(payload, "E2")["status"] = "reported"
        self.assertEqual([], validate_payload(payload))

    def test_invalid_cycle_status_and_selector_scope(self) -> None:
        payload = support.fresh()
        support.holon(payload, "H2")["fCycle"]["cycleStatus"] = "pending"
        support.pinmu(payload)["selectorScope"] = "global"
        issues = validate_payload(payload)
        paths = " ".join(i.path for i in issues)
        self.assertIn("cycleStatus", paths)
        self.assertIn("selectorScope", paths)

    def test_oneof_learning_object_or_null(self) -> None:
        payload = support.fresh()
        support.closure(payload, "H1", "CL2")["learning"] = "nope"
        issues = validate_payload(payload)
        self.assertTrue(any("learning" in i.path for i in issues), [str(i) for i in issues])

    def test_boolean_is_not_integer(self) -> None:
        issues = validate_instance(True, {"type": "integer"})
        self.assertEqual(1, len(issues))
        issues = validate_instance(1, {"enum": [True, False, "unknown"]})
        self.assertEqual(1, len(issues), "1 must not match JSON boolean true")

    def test_exclusive_minimum_on_tempo(self) -> None:
        payload = support.fresh()
        payload["holons"][0]["tempo"]["periodHours"] = 0
        issues = validate_payload(payload)
        self.assertTrue(any("periodHours" in i.path for i in issues), [str(i) for i in issues])

    def test_null_parent_allowed(self) -> None:
        payload = support.fresh()
        self.assertIsNone(support.holon(payload, "H2")["parent"])
        self.assertEqual([], validate_payload(payload))

    def test_schema_issue_renders_path(self) -> None:
        issue = SchemaIssue("$.case.id", "required property is missing")
        self.assertEqual("$.case.id: required property is missing", str(issue))

    def test_deepcopy_template_independent(self) -> None:
        first = support.fresh()
        second = support.fresh()
        first["case"]["title"] = "changed"
        self.assertNotEqual(first["case"]["title"], second["case"]["title"])


if __name__ == "__main__":
    unittest.main()
