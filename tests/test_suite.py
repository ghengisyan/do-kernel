from __future__ import annotations

import copy
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from support import PROJECT_ROOT, make_settings

from do_kernel.cli import main as cli_main
from do_kernel.config import Settings
from do_kernel.kernel import KernelError, run_lean_program
from do_kernel.models import (
    AuditPayload,
    CoordinationData,
    DeYiAssessment,
    DeYiTest,
    PayloadValidationError,
    parse_payload,
)
from do_kernel.suite import (
    EXPECTED_KERNEL_IDS,
    ManifestError,
    SuiteError,
    build_gap_register,
    build_kernel_brief,
    load_manifest,
    run_kernel,
    run_suite,
    select_kernel_ids,
    slice_payload,
    write_suite_outputs,
)

SUITE_DIR = PROJECT_ROOT / "kernel" / "suite"
FIXTURES = PROJECT_ROOT / "tests" / "fixtures"
SAMPLES = PROJECT_ROOT / "kernel" / "samples"
KERNEL_TESTS = PROJECT_ROOT / "kernel" / "tests"

FIXTURE_PAYLOAD = FIXTURES / "coordination_payload.json"
NO_COORD_PAYLOAD = FIXTURES / "payload.json"
CLEAN_SAMPLE = SAMPLES / "coordination_clean.json"
FINDINGS_SAMPLE = SAMPLES / "coordination_findings.json"
BAD_COORD_SAMPLE = KERNEL_TESTS / "coord_bad_schema.json"

REAL_MANIFEST_TEXT = (SUITE_DIR / "manifest.json").read_text(encoding="utf-8")
MANIFEST = json.loads(REAL_MANIFEST_TEXT)
ENTRY_BY_ID = {entry["id"]: entry for entry in MANIFEST["kernels"]}

KERNEL_KEYS = [
    "kernel",
    "name",
    "version",
    "status",
    "question",
    "inputFields",
    "dependsOn",
    "normativePremises",
    "knownGaps",
    "topic",
    "asOf",
    "structuralStatus",
    "findings",
    "counts",
]
SUITE_KEYS = ["schemaVersion", "topic", "asOf", "case", "manifest", "composition", "kernels"]
GAP_REGISTER_KEYS = ["schemaVersion", "case", "asOf", "generatedBy", "gaps"]
GAP_KEYS = ["id", "kernel", "type", "status", "gap", "whatWouldFill", "blocks", "source"]
MANIFEST_GAP_KEYS = ["id", "type", "gap", "whatWouldFill", "blocks"]
GAP_TYPES = ("empirical", "conceptual", "normative", "institutional", "reflexive")
GAP_STATUSES = ("open", "contested", "partially_filled", "closed")

EXPECTED_INPUT_FIELDS = {
    "holon": ["topic", "asOf", "holons"],
    "promise": ["topic", "asOf", "holonIds", "promises"],
    "contradiction": ["topic", "asOf", "claimIds", "holonIds", "contradictions"],
    "deyi": ["topic", "asOf", "holonIds", "deyi"],
}

FIXTURE_TOPIC = "Data-center grid cost shift"
FIXTURE_AS_OF = "2026-12-16"

#: Expected clean fixture results, confirmed against the Lean kernels.
FIXTURE_EXPECTED = {
    "holon": {"holons": 3, "constituentEdges": 2},
    "promise": {
        "promises": 3,
        "redeemed": 1,
        "partial": 1,
        "defaulted": 0,
        "issued": 1,
        "unknown": 0,
        "unassignedDefaultLosses": 0,
    },
    "contradiction": {
        "contradictions": 1,
        "resolved": 1,
        "unresolved": 0,
        "deferred": 0,
        "unknown": 0,
        "unassignedBuyers": 0,
    },
    "deyi": {
        "assessments": 2,
        "tests": 7,
        "pass": 0,
        "partial": 2,
        "fail": 1,
        "unknown": 4,
        "failureModes": 1,
    },
}

#: Expected findings sample results (25 findings partitioned from the legacy coord audit).
FINDINGS_EXPECTED = {
    "holon": {
        "counts": {"holons": 8, "constituentEdges": 6},
        "kinds": [
            "BlankHolonField",
            "UnknownHolonReference",
            "HolonCycle",
            "HolonCycle",
            "DuplicateHolonId",
        ],
        "subjects": ["H3", "H3", "H4", "H6", "H1"],
    },
    "promise": {
        "counts": {
            "promises": 4,
            "redeemed": 0,
            "partial": 2,
            "defaulted": 1,
            "issued": 1,
            "unknown": 0,
            "unassignedDefaultLosses": 1,
        },
        "kinds": [
            "BlankPromiseField",
            "UnknownHolonReference",
            "UnsupportedPromiseStatus",
            "UnassignedDefaultLoss",
            "UnsupportedPromiseStatus",
        ],
        "subjects": ["P1", "P1", "P1", "P1", "P3"],
    },
    "contradiction": {
        "counts": {
            "contradictions": 3,
            "resolved": 2,
            "unresolved": 1,
            "deferred": 0,
            "unknown": 0,
            "unassignedBuyers": 1,
        },
        "kinds": [
            "BlankContradictionField",
            "InsufficientContradictionClaims",
            "UnassignedBuyerOfLastResort",
            "UnsupportedBuyerPerformance",
            "UnknownClaimReference",
            "UnknownHolonReference",
            "UnknownHolonReference",
        ],
        "subjects": ["X1", "X1", "X1", "X1", "X2", "X2", "X2"],
    },
    "deyi": {
        "counts": {
            "assessments": 3,
            "tests": 7,
            "pass": 5,
            "partial": 1,
            "fail": 0,
            "unknown": 1,
            "failureModes": 3,
        },
        "kinds": [
            "IncompleteDeYiAssessment",
            "UnsupportedDeYiVerdict",
            "InconsistentFailureMode",
            "InconsistentFailureMode",
            "IncompleteDeYiAssessment",
            "UnsupportedDeYiVerdict",
            "InconsistentFailureMode",
            "UnknownHolonReference",
        ],
        "subjects": [
            "H2",
            "H2:UpwardAccountability",
            "H2",
            "H2",
            "H1",
            "H1:FunctionalSubstitution",
            "H1",
            "H9",
        ],
    },
}

STATIC_GAP_IDS = [
    "HOLON-01",
    "HOLON-02",
    "HOLON-03",
    "HOLON-04",
    "PROMISE-01",
    "PROMISE-02",
    "PROMISE-03",
    "PROMISE-04",
    "BOLR-01",
    "BOLR-02",
    "BOLR-03",
    "BOLR-04",
    "DEYI-01",
    "DEYI-02",
    "DEYI-03",
    "DEYI-04",
    "DEYI-05",
]
SUITE_GAP_IDS = ["SUITE-01", "SUITE-02", "SUITE-03", "SUITE-04", "SUITE-05"]
FIXTURE_CASE_GAP_IDS = [
    "CASE-DEYI-H1-FUNCTIONALSUBSTITUTION",
    "CASE-DEYI-H1-SUBSIDIARITY",
    "CASE-DEYI-H2-FUNCTIONALSUBSTITUTION",
    "CASE-DEYI-H2-NESTING",
]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _run_cli(argv: list[str]) -> tuple[int, str, str]:
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cli_main(list(argv))
    return code, out.getvalue(), err.getvalue()


def _suite_kernels_present() -> bool:
    return all((SUITE_DIR / f"{kernel_id}.lean").is_file() for kernel_id in EXPECTED_KERNEL_IDS)


def _lean_available() -> bool:
    settings = Settings.load(PROJECT_ROOT)
    return settings.lean_bin is not None and Path(settings.lean_bin).is_file()


def _clean_output(
    kernel_id: str,
    *,
    topic: str = FIXTURE_TOPIC,
    as_of: str = FIXTURE_AS_OF,
    counts: dict | None = None,
) -> dict:
    return {
        "kernel": kernel_id,
        "version": "0.1",
        "topic": topic,
        "asOf": as_of,
        "structuralStatus": "clean",
        "findings": [],
        "counts": dict(counts or {}),
    }


FIXTURE_OUTPUTS = {
    kernel_id: _clean_output(kernel_id, counts=FIXTURE_EXPECTED[kernel_id])
    for kernel_id in EXPECTED_KERNEL_IDS
}


def _mocked_runner(outputs: dict | None = None, calls: list | None = None):
    """A fake ``run_lean_program`` returning canned per-kernel JSON outputs."""

    def fake(settings, program_path, args=()):
        kernel_id = Path(program_path).stem
        if calls is not None:
            calls.append((kernel_id, [str(arg) for arg in args]))
        output = (outputs or {}).get(kernel_id)
        if output is None:
            output = _clean_output(kernel_id)
        return json.dumps(output, ensure_ascii=False)

    return fake


def _temp_project_settings(tmp: Path, mutate=None) -> Settings:
    """Create a throwaway project root with stubbed kernel entrypoints and a manifest copy."""
    root = tmp / "project"
    suite_dir = root / "kernel" / "suite"
    suite_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(REAL_MANIFEST_TEXT)
    for entry in manifest["kernels"]:
        (suite_dir / entry["entrypoint"]).write_text("-- stub\n", encoding="utf-8")
    if mutate is not None:
        mutate(manifest)
    (suite_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return make_settings(tmp).with_overrides(project_root=root)


def _result_from_manifest(
    kernel_id: str,
    *,
    findings: list[dict] | None = None,
    counts: dict | None = None,
    topic: str = FIXTURE_TOPIC,
    as_of: str = FIXTURE_AS_OF,
) -> dict:
    entry = ENTRY_BY_ID[kernel_id]
    finding_list = [dict(finding) for finding in (findings or [])]
    return {
        "kernel": entry["id"],
        "name": entry["name"],
        "version": entry["version"],
        "status": entry["status"],
        "question": entry["question"],
        "inputFields": list(entry["inputFields"]),
        "dependsOn": list(entry["dependsOn"]),
        "normativePremises": list(entry["normativePremises"]),
        "knownGaps": copy.deepcopy(entry["knownGaps"]),
        "topic": topic,
        "asOf": as_of,
        "structuralStatus": "findings" if finding_list else "clean",
        "findings": finding_list,
        "counts": dict(counts or {}),
    }


# ---------------------------------------------------------------------------
# Schema-shaped assertions mirroring kernel/suite/schemas/*.json
# ---------------------------------------------------------------------------


def _assert_kernel_result(test: unittest.TestCase, result: dict, entry: dict | None = None) -> None:
    test.assertIsInstance(result, dict)
    test.assertEqual(list(result), KERNEL_KEYS)
    for field in ("kernel", "name", "version", "question"):
        test.assertIsInstance(result[field], str)
        test.assertTrue(result[field])
    test.assertIn(result["status"], ("pilot", "active", "deprecated"))
    for field in ("inputFields", "dependsOn", "normativePremises"):
        test.assertIsInstance(result[field], list)
        test.assertTrue(all(isinstance(item, str) and item for item in result[field]))
    test.assertIsInstance(result["knownGaps"], list)
    for gap in result["knownGaps"]:
        test.assertEqual(list(gap), MANIFEST_GAP_KEYS)
        test.assertTrue(gap["id"])
        test.assertIn(gap["type"], GAP_TYPES)
        test.assertTrue(gap["gap"])
        test.assertTrue(gap["whatWouldFill"])
        test.assertIsInstance(gap["blocks"], list)
        test.assertTrue(all(isinstance(block, str) and block for block in gap["blocks"]))
    test.assertIsInstance(result["topic"], str)
    test.assertIsInstance(result["asOf"], str)
    test.assertIn(result["structuralStatus"], ("clean", "findings"))
    test.assertIsInstance(result["findings"], list)
    for finding in result["findings"]:
        test.assertEqual(list(finding), ["kind", "subject", "detail"])
        test.assertTrue(finding["kind"])
        test.assertIsInstance(finding["subject"], str)
        test.assertIsInstance(finding["detail"], str)
    test.assertEqual(result["structuralStatus"], "findings" if result["findings"] else "clean")
    test.assertIsInstance(result["counts"], dict)
    for value in result["counts"].values():
        test.assertIsInstance(value, int)
        test.assertNotIsInstance(value, bool)
        test.assertGreaterEqual(value, 0)
    if entry is not None:
        test.assertEqual(result["kernel"], entry["id"])
        test.assertEqual(result["name"], entry["name"])
        test.assertEqual(result["version"], entry["version"])
        test.assertEqual(result["status"], entry["status"])
        test.assertEqual(result["question"], entry["question"])
        test.assertEqual(result["inputFields"], entry["inputFields"])
        test.assertEqual(result["dependsOn"], entry["dependsOn"])
        test.assertEqual(result["normativePremises"], entry["normativePremises"])
        test.assertEqual(result["knownGaps"], entry["knownGaps"])


def _assert_suite_result(test: unittest.TestCase, suite: dict) -> None:
    test.assertEqual(list(suite), SUITE_KEYS)
    test.assertEqual(suite["schemaVersion"], "0.1")
    test.assertIsInstance(suite["topic"], str)
    test.assertIsInstance(suite["asOf"], str)
    test.assertIsInstance(suite["case"], str)
    test.assertEqual(list(suite["manifest"]), ["suite", "updated", "status"])
    test.assertEqual(suite["manifest"]["suite"], MANIFEST["suite"])
    test.assertEqual(suite["manifest"]["updated"], MANIFEST["updated"])
    test.assertEqual(suite["manifest"]["status"], MANIFEST["status"])
    test.assertEqual(list(suite["composition"]), ["compositeVerdict", "policy"])
    test.assertIs(suite["composition"]["compositeVerdict"], False)
    test.assertEqual(suite["composition"]["policy"], MANIFEST["composition"]["policy"])
    test.assertIsInstance(suite["kernels"], list)
    for result in suite["kernels"]:
        _assert_kernel_result(test, result, ENTRY_BY_ID.get(result["kernel"]))
    ids = [result["kernel"] for result in suite["kernels"]]
    expected_order = [entry["id"] for entry in MANIFEST["kernels"] if entry["id"] in ids]
    test.assertEqual(ids, expected_order)


def _assert_gap_register(
    test: unittest.TestCase, register: dict, *, case_label: str | None = None
) -> None:
    test.assertEqual(list(register), GAP_REGISTER_KEYS)
    test.assertEqual(register["schemaVersion"], "0.1")
    test.assertIsInstance(register["case"], str)
    test.assertTrue(register["case"])
    test.assertIsInstance(register["asOf"], str)
    test.assertEqual(register["generatedBy"], "do_kernel.suite")
    test.assertIsInstance(register["gaps"], list)
    seen: set[str] = set()
    for gap in register["gaps"]:
        test.assertEqual(list(gap), GAP_KEYS)
        for field in ("id", "kernel", "gap", "whatWouldFill"):
            test.assertIsInstance(gap[field], str)
            test.assertTrue(gap[field])
        test.assertIn(gap["type"], GAP_TYPES)
        test.assertIn(gap["status"], GAP_STATUSES)
        test.assertIn(gap["source"], ("manifest", "case"))
        test.assertIsInstance(gap["blocks"], list)
        test.assertTrue(all(isinstance(block, str) and block for block in gap["blocks"]))
        test.assertNotIn(gap["id"], seen)
        seen.add(gap["id"])
        if gap["source"] == "case":
            test.assertEqual(gap["kernel"], "deyi")
            test.assertEqual(gap["type"], "empirical")
            test.assertEqual(gap["status"], "open")
    if case_label is not None:
        test.assertEqual(register["case"], case_label)


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------


class SuiteManifestTests(unittest.TestCase):
    def test_manifest_validation_accepts_an_untouched_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = _temp_project_settings(Path(tmp))
            manifest = load_manifest(settings)
        self.assertEqual(manifest, MANIFEST)

    @unittest.skipUnless(_suite_kernels_present(), "suite Lean kernels are not present")
    def test_manifest_structure_entrypoints_and_gaps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest = load_manifest(make_settings(Path(tmp)))

        self.assertEqual(
            list(manifest),
            [
                "schemaVersion",
                "suite",
                "updated",
                "status",
                "composition",
                "commonInputs",
                "kernels",
                "suiteGaps",
            ],
        )
        self.assertEqual(manifest["schemaVersion"], "0.1")
        self.assertEqual(manifest["suite"], "do-kernel-suite")
        self.assertEqual(manifest["updated"], "2026-12-16")
        self.assertEqual(manifest["status"], "pilot")
        self.assertIs(manifest["composition"]["compositeVerdict"], False)
        self.assertTrue(manifest["composition"]["policy"])
        self.assertEqual(manifest["commonInputs"], ["topic", "asOf"])

        kernel_ids = [entry["id"] for entry in manifest["kernels"]]
        self.assertEqual(kernel_ids, list(EXPECTED_KERNEL_IDS))
        for entry in manifest["kernels"]:
            self.assertEqual(
                list(entry),
                [
                    "id",
                    "name",
                    "version",
                    "status",
                    "question",
                    "entrypoint",
                    "inputFields",
                    "dependsOn",
                    "normativePremises",
                    "knownGaps",
                ],
            )
            self.assertEqual(entry["status"], "pilot")
            self.assertEqual(entry["version"], "0.1")
            self.assertEqual(entry["inputFields"], EXPECTED_INPUT_FIELDS[entry["id"]])
            self.assertTrue(entry["question"])
            self.assertTrue(entry["name"])
            self.assertTrue((SUITE_DIR / entry["entrypoint"]).is_file(), entry["entrypoint"])
            self.assertTrue(entry["entrypoint"].endswith(".lean"))
            for dep in entry["dependsOn"]:
                self.assertIn(dep, kernel_ids)
        self.assertEqual(ENTRY_BY_ID["holon"]["dependsOn"], [])
        self.assertEqual(
            set(ENTRY_BY_ID["deyi"]["dependsOn"]), {"holon", "promise", "contradiction"}
        )

        all_gaps = [gap for entry in manifest["kernels"] for gap in entry["knownGaps"]]
        all_gaps += manifest["suiteGaps"]
        ids = [gap["id"] for gap in all_gaps]
        self.assertEqual(len(ids), len(set(ids)), "gap ids must be unique across the manifest")
        self.assertEqual(len(all_gaps), 22)
        self.assertEqual(ids, STATIC_GAP_IDS + SUITE_GAP_IDS)
        for gap in all_gaps:
            self.assertEqual(list(gap), MANIFEST_GAP_KEYS)
            self.assertIn(gap["type"], GAP_TYPES)
            self.assertTrue(gap["gap"])
            self.assertTrue(gap["whatWouldFill"])
            self.assertTrue(gap["blocks"], f"{gap['id']} must say what it blocks")
        self.assertEqual([gap["id"] for gap in manifest["suiteGaps"]], SUITE_GAP_IDS)
        self.assertEqual(manifest["suiteGaps"][0]["type"], "reflexive")

    def _expect_manifest_error(self, mutate, needle: str) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = _temp_project_settings(Path(tmp), mutate)
            with self.assertRaises(ManifestError) as ctx:
                load_manifest(settings)
        self.assertIn(needle, str(ctx.exception))

    def test_manifest_validation_errors(self) -> None:
        self._expect_manifest_error(
            lambda m: m.pop("updated"), "missing required key(s): updated"
        )
        self._expect_manifest_error(
            lambda m: m.__setitem__("kernels", {}), "kernels must be a non-empty list"
        )
        self._expect_manifest_error(
            lambda m: m["composition"].__setitem__("compositeVerdict", True),
            "compositeVerdict must be false",
        )
        self._expect_manifest_error(
            lambda m: m["composition"].__setitem__("compositeVerdict", "no"),
            "compositeVerdict must be a boolean",
        )
        self._expect_manifest_error(
            lambda m: m.__setitem__("schemaVersion", "9.9"),
            "schemaVersion must be '0.1'",
        )
        self._expect_manifest_error(
            lambda m: m["kernels"].pop(3),
            "missing pilot kernel(s): deyi",
        )
        self._expect_manifest_error(
            lambda m: m["kernels"].append(
                {
                    "id": "extra",
                    "name": "Extra kernel",
                    "version": "0.1",
                    "status": "pilot",
                    "question": "Extra?",
                    "entrypoint": "holon.lean",
                    "inputFields": ["topic", "asOf"],
                    "dependsOn": [],
                    "normativePremises": ["None."],
                    "knownGaps": [],
                }
            ),
            "unknown kernel id(s): extra",
        )
        self._expect_manifest_error(
            lambda m: m["kernels"][1].__setitem__("id", "holon"),
            "duplicate kernel id 'holon'",
        )
        self._expect_manifest_error(
            lambda m: m["kernels"][1]["knownGaps"][0].__setitem__("id", "HOLON-01"),
            "duplicate gap id 'HOLON-01'",
        )
        self._expect_manifest_error(
            lambda m: m["suiteGaps"][0].__setitem__("id", "HOLON-01"),
            "duplicate gap id 'HOLON-01'",
        )
        self._expect_manifest_error(
            lambda m: m["suiteGaps"][0].__setitem__("type", "vibes"),
            "suiteGaps[0].type must be one of",
        )
        self._expect_manifest_error(
            lambda m: m["kernels"][0].__setitem__("entrypoint", "missing.lean"),
            "entrypoint not found",
        )
        self._expect_manifest_error(
            lambda m: m["kernels"][0].__setitem__("entrypoint", "../escape.lean"),
            "escapes kernel/suite",
        )
        with tempfile.TemporaryDirectory() as tmp:
            absolute = str((Path(tmp) / "abs.lean").resolve())
            self._expect_manifest_error(
                lambda m: m["kernels"][0].__setitem__("entrypoint", absolute),
                "must be relative to kernel/suite",
            )
        self._expect_manifest_error(
            lambda m: m["kernels"][0].__setitem__("inputFields", ["holons"]),
            "must include common input 'topic'",
        )
        self._expect_manifest_error(
            lambda m: m["kernels"][3]["dependsOn"].append("ghost"),
            "dependsOn references unknown kernel 'ghost'",
        )

    def test_missing_and_malformed_manifest_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(Path(tmp)).with_overrides(project_root=Path(tmp) / "empty")
            with self.assertRaises(ManifestError) as ctx:
                load_manifest(settings)
            self.assertIn("suite manifest not found", str(ctx.exception))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            suite_dir = root / "kernel" / "suite"
            suite_dir.mkdir(parents=True)
            (suite_dir / "manifest.json").write_text("{not json", encoding="utf-8")
            settings = make_settings(Path(tmp)).with_overrides(project_root=root)
            with self.assertRaises(ManifestError) as ctx:
                load_manifest(settings)
            self.assertIn("could not read suite manifest", str(ctx.exception))


# ---------------------------------------------------------------------------
# Slicing
# ---------------------------------------------------------------------------


class SuiteSlicingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.raw = _load(FIXTURE_PAYLOAD)
        self.payload = parse_payload(self.raw)
        self.coord = self.payload.coordination

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_holon_slice_has_exact_fields(self) -> None:
        slice_data = slice_payload(self.payload, "holon")
        self.assertEqual(list(slice_data), ["topic", "asOf", "holons"])
        self.assertEqual(slice_data["topic"], FIXTURE_TOPIC)
        self.assertEqual(slice_data["asOf"], FIXTURE_AS_OF)
        holons = slice_data["holons"]
        self.assertEqual([holon["id"] for holon in holons], ["H0", "H1", "H2"])
        self.assertEqual(sum(len(holon["constituents"]) for holon in holons), 2)
        self.assertEqual(
            list(holons[1]),
            ["id", "name", "kind", "coordinationFunction", "constituents", "basis", "evidenceRefs"],
        )
        self.assertEqual(holons[1]["constituents"], ["H0", "H2"])
        self.assertEqual(holons[1]["evidenceRefs"], ["D", "T1"])
        self.assertEqual(holons[0]["constituents"], [])

    def test_promise_slice_has_exact_fields(self) -> None:
        slice_data = slice_payload(self.payload, "promise")
        self.assertEqual(list(slice_data), ["topic", "asOf", "holonIds", "promises"])
        self.assertEqual(slice_data["holonIds"], ["H0", "H1", "H2"])
        self.assertEqual([item["id"] for item in slice_data["promises"]], ["P0", "P1", "P2"])
        self.assertEqual(
            list(slice_data["promises"][0]),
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

    def test_contradiction_slice_has_exact_fields(self) -> None:
        slice_data = slice_payload(self.payload, "contradiction")
        self.assertEqual(
            list(slice_data), ["topic", "asOf", "claimIds", "holonIds", "contradictions"]
        )
        self.assertEqual(slice_data["claimIds"], ["C1", "C2", "C3", "C4", "C5", "C6"])
        self.assertEqual(slice_data["holonIds"], ["H0", "H1", "H2"])
        self.assertEqual([item["id"] for item in slice_data["contradictions"]], ["X0"])
        self.assertEqual(
            list(slice_data["contradictions"][0]),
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
        self.assertEqual(slice_data["contradictions"][0]["claimIds"], ["C2", "C5"])

    def test_deyi_slice_has_exact_fields(self) -> None:
        slice_data = slice_payload(self.payload, "deyi")
        self.assertEqual(list(slice_data), ["topic", "asOf", "holonIds", "deyi"])
        self.assertEqual(slice_data["holonIds"], ["H0", "H1", "H2"])
        self.assertEqual([item["holonId"] for item in slice_data["deyi"]], ["H1", "H2"])
        self.assertEqual([len(item["tests"]) for item in slice_data["deyi"]], [4, 3])
        self.assertEqual(list(slice_data["deyi"][0]), ["holonId", "tests", "failureModes", "notes"])
        self.assertEqual(
            list(slice_data["deyi"][0]["tests"][0]),
            ["kind", "outcome", "basis", "counterfactual", "indicators", "evidenceRefs"],
        )
        self.assertEqual(slice_data["deyi"][0]["failureModes"], ["AccountabilityDecoupling"])

    def test_slice_keys_match_manifest_input_fields(self) -> None:
        for entry in MANIFEST["kernels"]:
            with self.subTest(kernel=entry["id"]):
                self.assertEqual(
                    list(slice_payload(self.payload, entry["id"])), entry["inputFields"]
                )

    def test_dict_and_audit_payload_produce_identical_slices(self) -> None:
        for kernel_id in EXPECTED_KERNEL_IDS:
            with self.subTest(kernel=kernel_id):
                self.assertEqual(
                    slice_payload(self.raw, kernel_id),
                    slice_payload(self.payload, kernel_id),
                )

    def test_slicing_rejects_payload_without_coordination(self) -> None:
        raw = _load(NO_COORD_PAYLOAD)
        for candidate in (raw, parse_payload(raw)):
            with self.subTest(kind=type(candidate).__name__):
                with self.assertRaises(PayloadValidationError) as ctx:
                    slice_payload(candidate, "holon")
                self.assertIn("no coordination section", str(ctx.exception))

    def test_slicing_rejects_unknown_kernel(self) -> None:
        with self.assertRaises(SuiteError) as ctx:
            slice_payload(self.payload, "bogus")
        self.assertIn("unknown kernel 'bogus'", str(ctx.exception))
        self.assertIn("holon, promise, contradiction, deyi", str(ctx.exception))


# ---------------------------------------------------------------------------
# Gap register (pure Python)
# ---------------------------------------------------------------------------


class SuiteGapRegisterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.fixture = parse_payload(_load(FIXTURE_PAYLOAD))
        self.findings = parse_payload(_load(FINDINGS_SAMPLE))
        self.clean = parse_payload(_load(CLEAN_SAMPLE))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    @staticmethod
    def _results(*kernel_ids: str) -> list[dict]:
        return [{"kernel": kernel_id} for kernel_id in kernel_ids]

    def test_static_suite_and_deyi_case_gaps_on_fixture(self) -> None:
        register = build_gap_register(
            self.fixture,
            self._results(*EXPECTED_KERNEL_IDS),
            MANIFEST,
            case_label="tests/fixtures/coordination_payload.json",
            as_of=FIXTURE_AS_OF,
        )
        _assert_gap_register(
            self, register, case_label="tests/fixtures/coordination_payload.json"
        )
        self.assertEqual(register["asOf"], FIXTURE_AS_OF)
        self.assertEqual(
            [gap["id"] for gap in register["gaps"]],
            STATIC_GAP_IDS + SUITE_GAP_IDS + FIXTURE_CASE_GAP_IDS,
        )

        by_id = {gap["id"]: gap for gap in register["gaps"]}
        expected_kernel = {
            "HOLON": "holon",
            "PROMISE": "promise",
            "BOLR": "contradiction",
            "DEYI": "deyi",
            "SUITE": "suite",
        }
        for gap_id in STATIC_GAP_IDS + SUITE_GAP_IDS:
            gap = by_id[gap_id]
            self.assertEqual(gap["source"], "manifest")
            self.assertEqual(gap["status"], "open")
            self.assertEqual(gap["kernel"], expected_kernel[gap_id.split("-")[0]])

        # Static gaps carry the manifest text and blocks unchanged.
        for entry in MANIFEST["kernels"]:
            if entry["id"] == "suite":
                continue
            for manifest_gap in entry["knownGaps"]:
                gap = by_id[manifest_gap["id"]]
                self.assertEqual(gap["kernel"], entry["id"])
                for field in ("type", "gap", "whatWouldFill"):
                    self.assertEqual(gap[field], manifest_gap[field])
                self.assertEqual(gap["blocks"], manifest_gap["blocks"])
        for manifest_gap in MANIFEST["suiteGaps"]:
            gap = by_id[manifest_gap["id"]]
            self.assertEqual(gap["kernel"], "suite")
            self.assertEqual(gap["type"], manifest_gap["type"])
            self.assertEqual(gap["gap"], manifest_gap["gap"])
            self.assertEqual(gap["blocks"], manifest_gap["blocks"])

        self.assertEqual(by_id["CASE-DEYI-H1-FUNCTIONALSUBSTITUTION"]["gap"], (
            "FunctionalSubstitution outcome for H1 is Unknown in this case. "
            "Recorded basis: The packet contains no removal counterfactual for the Commission's "
            "rate-setting function; it does not show what would happen to substation capacity or "
            "household bills without it. Missing: evidence references, a counterfactual."
        ))
        self.assertEqual(
            by_id["CASE-DEYI-H1-SUBSIDIARITY"]["blocks"], ["deyi:H1:subsidiarity"]
        )
        self.assertIn("Missing: evidence references.", by_id["CASE-DEYI-H1-SUBSIDIARITY"]["gap"])
        self.assertEqual(
            by_id["CASE-DEYI-H2-FUNCTIONALSUBSTITUTION"]["blocks"],
            ["deyi:H2:functionalsubstitution"],
        )
        self.assertIn(
            "Recorded basis: The packet contains no removal counterfactual for the operator's role",
            by_id["CASE-DEYI-H2-FUNCTIONALSUBSTITUTION"]["gap"],
        )
        self.assertEqual(by_id["CASE-DEYI-H2-NESTING"]["blocks"], ["deyi:H2:nesting"])
        self.assertIn(
            "Missing: evidence references, indicators.", by_id["CASE-DEYI-H2-NESTING"]["gap"]
        )
        self.assertIn(
            "Longitudinal lower-holon capacity",
            by_id["CASE-DEYI-H2-NESTING"]["whatWouldFill"],
        )
        for gap_id in FIXTURE_CASE_GAP_IDS:
            gap = by_id[gap_id]
            self.assertIn("Unknown in this case", gap["gap"])
            self.assertIn("whatWouldFill", gap)
            self.assertTrue(gap["whatWouldFill"])

    def test_case_gaps_only_when_deyi_is_selected(self) -> None:
        no_deyi = build_gap_register(
            self.fixture,
            self._results("holon", "promise", "contradiction"),
            MANIFEST,
            case_label="no-deyi",
            as_of=FIXTURE_AS_OF,
        )
        _assert_gap_register(self, no_deyi)
        self.assertEqual(
            [gap["id"] for gap in no_deyi["gaps"]],
            STATIC_GAP_IDS[:12] + SUITE_GAP_IDS,
        )
        self.assertFalse(any(gap["source"] == "case" for gap in no_deyi["gaps"]))
        self.assertFalse(any(gap["kernel"] == "deyi" for gap in no_deyi["gaps"]))

        holon_only = build_gap_register(
            self.fixture,
            self._results("holon"),
            MANIFEST,
            case_label="holon-only",
            as_of=FIXTURE_AS_OF,
        )
        self.assertEqual(
            [gap["id"] for gap in holon_only["gaps"]],
            STATIC_GAP_IDS[:4] + SUITE_GAP_IDS,
        )

        deyi_only = build_gap_register(
            self.fixture,
            {"kernel": "deyi"},  # a single result object is accepted too
            MANIFEST,
            case_label="deyi-only",
            as_of=FIXTURE_AS_OF,
        )
        self.assertEqual(
            [gap["id"] for gap in deyi_only["gaps"]],
            STATIC_GAP_IDS[12:17] + SUITE_GAP_IDS + FIXTURE_CASE_GAP_IDS,
        )
        self.assertEqual(
            [gap["kernel"] for gap in deyi_only["gaps"]],
            ["deyi"] * 5 + ["suite"] * 5 + ["deyi"] * 4,
        )

        # Results are normalised to manifest order even when supplied in another order.
        mixed = build_gap_register(
            self.fixture,
            self._results("deyi", "holon"),
            MANIFEST,
            case_label="mixed",
            as_of=FIXTURE_AS_OF,
        )
        self.assertEqual(
            [gap["id"] for gap in mixed["gaps"]],
            STATIC_GAP_IDS[:4] + STATIC_GAP_IDS[12:17] + SUITE_GAP_IDS + FIXTURE_CASE_GAP_IDS,
        )

    def test_clean_and_findings_samples_generate_case_gaps_from_unknown_tests(self) -> None:
        clean_register = build_gap_register(
            self.clean,
            self._results(*EXPECTED_KERNEL_IDS),
            MANIFEST,
            case_label="coordination_clean.json",
            as_of=FIXTURE_AS_OF,
        )
        _assert_gap_register(self, clean_register)
        self.assertEqual(
            [gap["id"] for gap in clean_register["gaps"]],
            STATIC_GAP_IDS + SUITE_GAP_IDS + ["CASE-DEYI-H2-FUNCTIONALSUBSTITUTION"],
        )
        self.assertIn(
            "No removal counterfactual is available",
            clean_register["gaps"][-1]["gap"],
        )

        findings_register = build_gap_register(
            self.findings,
            self._results(*EXPECTED_KERNEL_IDS),
            MANIFEST,
            case_label="coordination_findings.json",
            as_of=FIXTURE_AS_OF,
        )
        _assert_gap_register(self, findings_register)
        case_gaps = [gap for gap in findings_register["gaps"] if gap["source"] == "case"]
        self.assertEqual(
            [gap["id"] for gap in case_gaps], ["CASE-DEYI-H2-FUNCTIONALSUBSTITUTION"]
        )
        self.assertEqual(
            case_gaps[0]["gap"],
            "FunctionalSubstitution outcome for H2 is Unknown in this case. "
            "Recorded basis: No removal counterfactual appears in the record. "
            "Missing: evidence references, a counterfactual.",
        )
        self.assertEqual(case_gaps[0]["blocks"], ["deyi:H2:functionalsubstitution"])

    def test_duplicate_unknown_tests_get_suffix_index(self) -> None:
        coord = CoordinationData(
            as_of=FIXTURE_AS_OF,
            deyi=[
                DeYiAssessment(
                    holon_id="H0",
                    tests=[
                        DeYiTest(kind="Nesting", outcome="Unknown"),
                        DeYiTest(kind="Nesting", outcome="Unknown"),
                    ],
                ),
                DeYiAssessment(
                    holon_id="H0",
                    tests=[DeYiTest(kind="Nesting", outcome="Unknown")],
                ),
            ],
        )
        payload = AuditPayload(
            topic="Duplicate Unknown case", claims=[], steps=[], positions=[], coordination=coord
        )
        register = build_gap_register(
            payload,
            self._results("deyi"),
            MANIFEST,
            case_label="dup",
            as_of=FIXTURE_AS_OF,
        )
        _assert_gap_register(self, register, case_label="dup")
        self.assertEqual(
            [gap["id"] for gap in register["gaps"] if gap["source"] == "case"],
            [
                "CASE-DEYI-H0-NESTING",
                "CASE-DEYI-H0-NESTING-2",
                "CASE-DEYI-H0-NESTING-3",
            ],
        )
        for gap in register["gaps"]:
            if gap["source"] == "case":
                self.assertEqual(gap["blocks"], ["deyi:H0:nesting"])

    def test_gap_text_falls_back_to_topic_and_coordination_as_of(self) -> None:
        payload = AuditPayload(
            topic="Fallback topic",
            claims=[],
            steps=[],
            positions=[],
            coordination=CoordinationData(as_of="2026-12-31", deyi=[]),
        )
        register = build_gap_register(
            payload, self._results("holon"), MANIFEST, case_label="", as_of=None
        )
        self.assertEqual(register["case"], "Fallback topic")
        self.assertEqual(register["asOf"], "2026-12-31")

    def test_static_gap_copies_do_not_alias_the_manifest(self) -> None:
        register = build_gap_register(
            self.fixture,
            self._results(*EXPECTED_KERNEL_IDS),
            MANIFEST,
            case_label="copy-check",
            as_of=FIXTURE_AS_OF,
        )
        register["gaps"][0]["blocks"].append("mutated")
        self.assertNotIn("mutated", ENTRY_BY_ID["holon"]["knownGaps"][0]["blocks"])

    def test_gap_register_rejects_unknown_or_malformed_results(self) -> None:
        with self.assertRaises(SuiteError) as ctx:
            build_gap_register(
                self.fixture,
                self._results("bogus"),
                MANIFEST,
                case_label="bad",
                as_of=FIXTURE_AS_OF,
            )
        self.assertIn("unknown kernel", str(ctx.exception))
        with self.assertRaises(SuiteError):
            build_gap_register(
                self.fixture, [{"name": "no kernel id"}], MANIFEST, case_label="bad", as_of=""
            )
        with self.assertRaises(PayloadValidationError):
            build_gap_register(
                parse_payload(_load(NO_COORD_PAYLOAD)),
                self._results("deyi"),
                MANIFEST,
                case_label="bad",
                as_of="",
            )


# ---------------------------------------------------------------------------
# Briefs (pure Python)
# ---------------------------------------------------------------------------


class SuiteBriefTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.fixture = parse_payload(_load(FIXTURE_PAYLOAD))
        self.manifest = MANIFEST

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _register(self, *kernel_ids: str) -> dict:
        return build_gap_register(
            self.fixture,
            [{"kernel": kernel_id} for kernel_id in kernel_ids],
            self.manifest,
            case_label="brief-case",
            as_of=FIXTURE_AS_OF,
        )

    @staticmethod
    def _gaps_for(register: dict, kernel_id: str) -> list[dict]:
        return [gap for gap in register["gaps"] if gap["kernel"] == kernel_id]

    def test_holon_brief_contains_required_sections_and_fields(self) -> None:
        register = self._register(*EXPECTED_KERNEL_IDS)
        result = _result_from_manifest(
            "holon",
            findings=[
                {
                    "kind": "HolonCycle",
                    "subject": "H4",
                    "detail": "cycle: H4 -> H5 -> H4",
                }
            ],
            counts={"holons": 4, "constituentEdges": 2},
        )
        brief = build_kernel_brief(
            result,
            self._gaps_for(register, "holon"),
            case_label="tests/fixtures/coordination_payload.json",
            as_of=FIXTURE_AS_OF,
        )
        self.assertTrue(brief.startswith("# Holon / level kernel — kernel brief\n"))
        self.assertIn("`holon` (version 0.1, status pilot)", brief)
        self.assertIn("Case: tests/fixtures/coordination_payload.json", brief)
        self.assertIn("Topic: Data-center grid cost shift", brief)
        self.assertIn("As of: 2026-12-16", brief)
        self.assertIn("One pass only", brief)
        self.assertIn("not a composite verdict", brief)
        self.assertIn(ENTRY_BY_ID["holon"]["question"], brief)
        self.assertIn("Input fields: `topic`, `asOf`, `holons`", brief)
        self.assertIn("Depends on: none (standalone)", brief)
        self.assertIn(ENTRY_BY_ID["holon"]["normativePremises"][0], brief)
        self.assertIn("Structural status: `findings`", brief)
        self.assertIn("Findings: 1", brief)
        self.assertIn("`HolonCycle`", brief)
        self.assertIn("subject `H4`", brief)
        self.assertIn("cycle: H4 -> H5 -> H4", brief)
        self.assertIn("`holons`: 4", brief)
        self.assertIn("`constituentEdges`: 2", brief)
        self.assertIn("## Known gaps", brief)
        for gap in ENTRY_BY_ID["holon"]["knownGaps"]:
            self.assertIn(f"`{gap['id']}`", brief)
            self.assertIn(gap["gap"], brief)
            self.assertIn(gap["whatWouldFill"], brief)
            for block in gap["blocks"]:
                self.assertIn(f"`{block}`", brief)
        self.assertIn("## Case-specific gaps", brief)
        self.assertIn("None for this kernel in this case.", brief)
        self.assertIn("## What this kernel cannot conclude", brief)
        self.assertNotIn("`PROMISE-01`", brief)
        self.assertNotIn("`SUITE-01`", brief)
        self.assertNotIn("`CASE-DEYI-", brief)
        self.assertNotIn("routedMode", brief)
        self.assertNotIn("riskScore", brief)

    def test_deyi_brief_lists_known_and_case_specific_gaps(self) -> None:
        register = self._register(*EXPECTED_KERNEL_IDS)
        result = _result_from_manifest("deyi", counts=FIXTURE_EXPECTED["deyi"])
        brief = build_kernel_brief(
            result,
            self._gaps_for(register, "deyi"),
            case_label="tests/fixtures/coordination_payload.json",
            as_of=FIXTURE_AS_OF,
        )
        for gap in ENTRY_BY_ID["deyi"]["knownGaps"]:
            self.assertIn(f"`{gap['id']}`", brief)
            self.assertIn(gap["type"], brief)
        self.assertIn("## Case-specific gaps", brief)
        for gap_id in FIXTURE_CASE_GAP_IDS:
            self.assertIn(f"`{gap_id}`", brief)
        self.assertIn("`empirical`, `open`", brief)
        self.assertIn("`deyi:H1:functionalsubstitution`", brief)
        self.assertIn("`deyi:H1:subsidiarity`", brief)
        self.assertIn("`deyi:H2:functionalsubstitution`", brief)
        self.assertIn("`deyi:H2:nesting`", brief)
        self.assertIn("Unknown in this case", brief)
        self.assertIn("What would fill it:", brief)
        self.assertIn("`assessments`: 2", brief)
        self.assertIn("`unknown`: 4", brief)
        self.assertIn("`holon`", brief)  # dependency is named in scope
        self.assertNotIn("`HOLON-01`", brief)
        self.assertNotIn("`SUITE-01`", brief)
        known_index = brief.index("## Known gaps")
        case_index = brief.index("## Case-specific gaps")
        self.assertLess(known_index, case_index)

    def test_brief_falls_back_to_result_gaps_and_handles_clean_results(self) -> None:
        result = _result_from_manifest("holon", counts={"holons": 3, "constituentEdges": 2})
        brief = build_kernel_brief(result, [])
        self.assertIn("`HOLON-01`", brief)
        self.assertIn("`HOLON-04`", brief)
        self.assertIn("Structural status: `clean`", brief)
        self.assertIn("None. The kernel reported no structural findings.", brief)
        self.assertIn("None for this kernel in this case.", brief)
        self.assertIn("Case: Data-center grid cost shift", brief)
        self.assertIn("As of: 2026-12-16", brief)

        raw_manifest_gaps = ENTRY_BY_ID["holon"]["knownGaps"]
        brief_from_manifest_gaps = build_kernel_brief(result, raw_manifest_gaps)
        self.assertIn("`HOLON-01`", brief_from_manifest_gaps)
        self.assertIn("Boundary choice", brief_from_manifest_gaps)

    def test_brief_ignores_gaps_belonging_to_other_kernels(self) -> None:
        register = self._register(*EXPECTED_KERNEL_IDS)
        result = _result_from_manifest("holon", counts={"holons": 3, "constituentEdges": 2})
        brief = build_kernel_brief(result, register["gaps"])
        self.assertIn("`HOLON-01`", brief)
        self.assertNotIn("`PROMISE-01`", brief)
        self.assertNotIn("`BOLR-01`", brief)
        self.assertNotIn("`DEYI-01`", brief)
        self.assertNotIn("`SUITE-01`", brief)
        self.assertNotIn("`CASE-DEYI-", brief)

    def test_brief_is_deterministic_and_case_label_sensitive(self) -> None:
        register = self._register(*EXPECTED_KERNEL_IDS)
        result = _result_from_manifest("promise", counts=FIXTURE_EXPECTED["promise"])
        args = (result, self._gaps_for(register, "promise"))
        first = build_kernel_brief(*args, case_label="case-a", as_of=FIXTURE_AS_OF)
        second = build_kernel_brief(*args, case_label="case-a", as_of=FIXTURE_AS_OF)
        self.assertEqual(first, second)
        other = build_kernel_brief(*args, case_label="case-b", as_of=FIXTURE_AS_OF)
        self.assertNotEqual(first, other)
        self.assertIn("Case: case-a", first)
        self.assertIn("Case: case-b", other)


# ---------------------------------------------------------------------------
# Runner and CLI unit tests (Lean mocked out)
# ---------------------------------------------------------------------------


class SuiteRunnerUnitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.settings = make_settings(Path(self.tmp.name))
        self.payload = parse_payload(_load(FIXTURE_PAYLOAD))
        self.manifest = MANIFEST

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_run_kernel_attaches_metadata_and_passes_exact_slice(self) -> None:
        captured: dict = {}
        expected_slice = slice_payload(self.payload, "holon")

        def fake(settings, program_path, args=()):
            captured["program"] = Path(program_path)
            captured["args"] = [str(arg) for arg in args]
            captured["slice"] = json.loads(Path(args[0]).read_text(encoding="utf-8"))
            return json.dumps(FIXTURE_OUTPUTS["holon"])

        with patch("do_kernel.suite.run_lean_program", side_effect=fake):
            result = run_kernel(
                self.settings, "holon", self.payload, manifest=self.manifest
            )

        _assert_kernel_result(self, result, ENTRY_BY_ID["holon"])
        self.assertEqual(result["topic"], FIXTURE_TOPIC)
        self.assertEqual(result["asOf"], FIXTURE_AS_OF)
        self.assertEqual(result["structuralStatus"], "clean")
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["counts"], FIXTURE_EXPECTED["holon"])
        self.assertEqual(captured["program"], (SUITE_DIR / "holon.lean").resolve())
        self.assertEqual(len(captured["args"]), 1)
        self.assertEqual(captured["slice"], expected_slice)
        self.assertEqual(list(result), KERNEL_KEYS)

    def test_run_kernel_accepts_raw_payload_dict(self) -> None:
        raw = _load(FIXTURE_PAYLOAD)
        expected_slice = slice_payload(raw, "promise")
        captured: dict = {}

        def fake(settings, program_path, args=()):
            captured["slice"] = json.loads(Path(args[0]).read_text(encoding="utf-8"))
            return json.dumps(FIXTURE_OUTPUTS["promise"])

        with patch("do_kernel.suite.run_lean_program", side_effect=fake):
            result = run_kernel(
                self.settings, "promise", raw, manifest=self.manifest
            )

        _assert_kernel_result(self, result, ENTRY_BY_ID["promise"])
        self.assertEqual(captured["slice"], expected_slice)
        self.assertEqual(result["counts"], FIXTURE_EXPECTED["promise"])

    def test_run_kernel_validates_lean_output_shape(self) -> None:
        base = _clean_output(
            "holon", counts={"holons": 3, "constituentEdges": 2}
        )
        finding = {"kind": "HolonCycle", "subject": "H4", "detail": "cycle"}
        cases: list[tuple[str, object, str]] = [
            ("empty", "", "produced no output"),
            ("not-json", "not json at all", "not JSON"),
            ("array", "[1, 2]", "must be one JSON object"),
            ("missing-key", {k: v for k, v in base.items() if k != "counts"}, "missing required key"),
            ("extra-routed-mode", {**base, "routedMode": "f4_Then"}, "unexpected key"),
            ("wrong-kernel", {**base, "kernel": "promise"}, "declared kernel"),
            ("wrong-version", {**base, "version": "9.9"}, "reported version"),
            ("bad-status", {**base, "structuralStatus": "ok"}, "structuralStatus"),
            (
                "clean-with-findings",
                {**base, "findings": [finding]},
                "expected 'findings'",
            ),
            (
                "findings-without-findings",
                {**base, "structuralStatus": "findings"},
                "expected 'clean'",
            ),
            ("bad-finding-shape", {**base, "structuralStatus": "findings", "findings": [{"kind": "X"}]}, "missing key"),
            (
                "extra-finding-key",
                {
                    **base,
                    "structuralStatus": "findings",
                    "findings": [{**finding, "extra": 1}],
                },
                "unexpected key",
            ),
            (
                "blank-finding-kind",
                {
                    **base,
                    "structuralStatus": "findings",
                    "findings": [{**finding, "kind": "  "}],
                },
                "non-empty string",
            ),
            ("non-string-topic", {**base, "topic": 5}, "must be a string"),
            ("string-count", {**base, "counts": {"holons": "3"}}, "nonnegative integer"),
            ("bool-count", {**base, "counts": {"holons": True}}, "nonnegative integer"),
            ("negative-count", {**base, "counts": {"holons": -1}}, "nonnegative integer"),
        ]
        for name, output, needle in cases:
            with self.subTest(case=name):
                def fake(settings, program_path, args=(), _output=output):
                    return _output if isinstance(_output, str) else json.dumps(_output)

                with patch("do_kernel.suite.run_lean_program", side_effect=fake):
                    with self.assertRaises(KernelError) as ctx:
                        run_kernel(
                            self.settings, "holon", self.payload, manifest=self.manifest
                        )
                self.assertIn(needle, str(ctx.exception))

    def test_run_kernel_unknown_kernel_missing_coordination_and_lean_error(self) -> None:
        calls: list = []
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(calls=calls),
        ):
            with self.assertRaises(SuiteError) as ctx:
                run_kernel(self.settings, "bogus", self.payload, manifest=self.manifest)
            self.assertIn("unknown kernel 'bogus'", str(ctx.exception))
            self.assertEqual(calls, [])

            no_coord = parse_payload(_load(NO_COORD_PAYLOAD))
            with self.assertRaises(PayloadValidationError) as ctx:
                run_kernel(self.settings, "holon", no_coord, manifest=self.manifest)
            self.assertIn("no coordination section", str(ctx.exception))
            self.assertEqual(calls, [])

            with patch(
                "do_kernel.suite.run_lean_program",
                side_effect=KernelError("Lean program failed (exit 1):\nboom"),
            ):
                with self.assertRaises(KernelError) as ctx:
                    run_kernel(
                        self.settings, "holon", self.payload, manifest=self.manifest
                    )
            self.assertIn("Lean program failed", str(ctx.exception))

    def test_run_suite_orders_kernels_and_builds_suite_result(self) -> None:
        calls: list = []
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(FIXTURE_OUTPUTS, calls),
        ):
            suite = run_suite(
                self.settings,
                self.payload,
                kernel_ids=["deyi", "holon"],
                case_label="case-x",
                manifest=self.manifest,
            )
        _assert_suite_result(self, suite)
        self.assertEqual([result["kernel"] for result in suite["kernels"]], ["holon", "deyi"])
        self.assertEqual([kernel_id for kernel_id, _ in calls], ["holon", "deyi"])
        self.assertEqual(suite["case"], "case-x")
        self.assertEqual(suite["topic"], FIXTURE_TOPIC)
        self.assertEqual(suite["asOf"], FIXTURE_AS_OF)
        self.assertEqual(
            suite["composition"],
            {
                "compositeVerdict": False,
                "policy": MANIFEST["composition"]["policy"],
            },
        )
        self.assertEqual(
            suite["manifest"],
            {
                "suite": MANIFEST["suite"],
                "updated": MANIFEST["updated"],
                "status": MANIFEST["status"],
            },
        )
        for result in suite["kernels"]:
            self.assertEqual(result["counts"], FIXTURE_EXPECTED[result["kernel"]])

        calls.clear()
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(FIXTURE_OUTPUTS, calls),
        ):
            full = run_suite(self.settings, self.payload, manifest=self.manifest)
        _assert_suite_result(self, full)
        self.assertEqual(
            [result["kernel"] for result in full["kernels"]], list(EXPECTED_KERNEL_IDS)
        )
        self.assertEqual([kernel_id for kernel_id, _ in calls], list(EXPECTED_KERNEL_IDS))
        self.assertEqual(full["case"], "")

    def test_run_suite_selection_and_input_errors(self) -> None:
        calls: list = []
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(calls=calls),
        ):
            with self.assertRaises(SuiteError) as ctx:
                run_suite(
                    self.settings,
                    self.payload,
                    kernel_ids=["nope"],
                    manifest=self.manifest,
                )
            self.assertIn("unknown kernel 'nope'", str(ctx.exception))

            with self.assertRaises(SuiteError) as ctx:
                run_suite(
                    self.settings, self.payload, kernel_ids=[], manifest=self.manifest
                )
            self.assertIn("no kernels selected", str(ctx.exception))

            no_coord = parse_payload(_load(NO_COORD_PAYLOAD))
            with self.assertRaises(PayloadValidationError) as ctx:
                run_suite(self.settings, no_coord, manifest=self.manifest)
            self.assertIn("no coordination section", str(ctx.exception))
        self.assertEqual(calls, [])

        self.assertEqual(
            select_kernel_ids(self.manifest, ["deyi", "holon"]), ["holon", "deyi"]
        )
        self.assertEqual(select_kernel_ids(self.manifest, None), list(EXPECTED_KERNEL_IDS))
        self.assertEqual(select_kernel_ids(self.manifest, ["holon", "holon"]), ["holon"])
        self.assertEqual(select_kernel_ids(self.manifest, "holon"), ["holon"])

    def test_run_lean_program_checks_program_and_lean_executable(self) -> None:
        missing = Path(self.tmp.name) / "missing.lean"
        with self.assertRaises(KernelError) as ctx:
            run_lean_program(self.settings, missing, [])
        self.assertIn("Lean program not found", str(ctx.exception))

        stub = Path(self.tmp.name) / "stub.lean"
        stub.write_text("def main : IO Unit := pure ()\n", encoding="utf-8")
        no_lean = self.settings.with_overrides(lean_bin=None)
        with self.assertRaises(KernelError) as ctx:
            run_lean_program(no_lean, stub, [])
        self.assertIn("Lean executable not found", str(ctx.exception))

    def test_write_suite_outputs_writes_tree_and_falls_back_to_topic_as_case(self) -> None:
        out_dir = Path(self.tmp.name) / "written"
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(FIXTURE_OUTPUTS),
        ):
            suite = run_suite(
                self.settings, self.payload, kernel_ids=["deyi"], manifest=self.manifest
            )
        self.assertEqual(suite["case"], "")
        written = write_suite_outputs(
            self.settings, self.payload, suite, self.manifest, out_dir
        )
        self.assertEqual(written["out_dir"], str(out_dir))
        self.assertEqual(
            set(written["kernel_results"]), {"deyi"}
        )
        self.assertEqual(set(written["briefs"]), {"deyi"})
        self.assertTrue((out_dir / "kernel_manifest.json").is_file())
        self.assertTrue((out_dir / "deyi.json").is_file())
        self.assertTrue((out_dir / "suite_result.json").is_file())
        self.assertTrue((out_dir / "gap_register.json").is_file())
        self.assertTrue((out_dir / "briefs" / "deyi.md").is_file())
        self.assertFalse((out_dir / "briefs" / "holon.md").exists())
        self.assertEqual(_load(out_dir / "kernel_manifest.json"), MANIFEST)
        self.assertEqual(_load(out_dir / "deyi.json"), suite["kernels"][0])

        # The empty case label falls back to the payload topic in every written artifact.
        written_suite = _load(out_dir / "suite_result.json")
        self.assertEqual(written_suite["case"], FIXTURE_TOPIC)
        register = _load(out_dir / "gap_register.json")
        _assert_gap_register(self, register, case_label=FIXTURE_TOPIC)
        self.assertEqual(
            [gap["id"] for gap in register["gaps"]],
            STATIC_GAP_IDS[12:17] + SUITE_GAP_IDS + FIXTURE_CASE_GAP_IDS,
        )
        brief = (out_dir / "briefs" / "deyi.md").read_text(encoding="utf-8")
        self.assertIn(f"Case: {FIXTURE_TOPIC}", brief)


@unittest.skipUnless(_suite_kernels_present(), "suite Lean kernels are not present")
class SuiteCliUnitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.out_dir = self.tmp_path / "suite"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_list_prints_the_manifest_json(self) -> None:
        code, out, err = _run_cli(["suite", "--list"])
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")
        self.assertEqual(json.loads(out), MANIFEST)

    def test_single_kernel_prints_the_kernel_result(self) -> None:
        calls: list = []
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(FIXTURE_OUTPUTS, calls),
        ):
            code, out, err = _run_cli(
                [
                    "suite",
                    "--payload",
                    str(FIXTURE_PAYLOAD),
                    "--kernel",
                    "holon",
                ]
            )
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")
        result = json.loads(out)
        _assert_kernel_result(self, result, ENTRY_BY_ID["holon"])
        self.assertEqual(result["counts"], FIXTURE_EXPECTED["holon"])
        self.assertNotIn("kernels", result)
        self.assertEqual([kernel_id for kernel_id, _ in calls], ["holon"])

    def test_default_selection_and_repeatable_kernel_print_suite_result(self) -> None:
        calls: list = []
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(FIXTURE_OUTPUTS, calls),
        ):
            code, out, err = _run_cli(["suite", "--payload", str(FIXTURE_PAYLOAD)])
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")
        suite = json.loads(out)
        _assert_suite_result(self, suite)
        self.assertEqual(
            [result["kernel"] for result in suite["kernels"]], list(EXPECTED_KERNEL_IDS)
        )
        self.assertEqual(suite["case"], str(FIXTURE_PAYLOAD))
        self.assertEqual([kernel_id for kernel_id, _ in calls], list(EXPECTED_KERNEL_IDS))

        calls.clear()
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(FIXTURE_OUTPUTS, calls),
        ):
            code, out, err = _run_cli(
                [
                    "suite",
                    "--payload",
                    str(FIXTURE_PAYLOAD),
                    "--kernel",
                    "deyi",
                    "--kernel",
                    "holon",
                ]
            )
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")
        suite = json.loads(out)
        _assert_suite_result(self, suite)
        self.assertEqual([result["kernel"] for result in suite["kernels"]], ["holon", "deyi"])
        self.assertEqual([kernel_id for kernel_id, _ in calls], ["holon", "deyi"])

    def test_all_out_dir_quiet_writes_complete_output_tree(self) -> None:
        calls: list = []
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(FIXTURE_OUTPUTS, calls),
        ):
            code, out, err = _run_cli(
                [
                    "suite",
                    "--payload",
                    str(FIXTURE_PAYLOAD),
                    "--all",
                    "--out-dir",
                    str(self.out_dir),
                    "--quiet",
                ]
            )
        self.assertEqual(code, 0, err)
        self.assertEqual(out, "")
        self.assertEqual(err, "")
        self.assertEqual(len(calls), 4)

        written = {
            path.relative_to(self.out_dir).as_posix()
            for path in self.out_dir.rglob("*")
            if path.is_file()
        }
        expected = {
            "kernel_manifest.json",
            "suite_result.json",
            "gap_register.json",
            "briefs/holon.md",
            "briefs/promise.md",
            "briefs/contradiction.md",
            "briefs/deyi.md",
        } | {f"{kernel_id}.json" for kernel_id in EXPECTED_KERNEL_IDS}
        self.assertEqual(written, expected)

        manifest_snapshot = _load(self.out_dir / "kernel_manifest.json")
        self.assertEqual(manifest_snapshot, MANIFEST)

        suite = _load(self.out_dir / "suite_result.json")
        _assert_suite_result(self, suite)
        self.assertEqual(
            [result["kernel"] for result in suite["kernels"]], list(EXPECTED_KERNEL_IDS)
        )
        self.assertEqual(suite["case"], str(FIXTURE_PAYLOAD))
        for result in suite["kernels"]:
            per_kernel = _load(self.out_dir / f"{result['kernel']}.json")
            self.assertEqual(per_kernel, result)
            _assert_kernel_result(self, per_kernel, ENTRY_BY_ID[result["kernel"]])
            self.assertEqual(per_kernel["counts"], FIXTURE_EXPECTED[result["kernel"]])

        register = _load(self.out_dir / "gap_register.json")
        _assert_gap_register(self, register, case_label=str(FIXTURE_PAYLOAD))
        self.assertEqual(register["asOf"], FIXTURE_AS_OF)
        self.assertEqual(
            [gap["id"] for gap in register["gaps"]],
            STATIC_GAP_IDS + SUITE_GAP_IDS + FIXTURE_CASE_GAP_IDS,
        )

        holon_brief = (self.out_dir / "briefs" / "holon.md").read_text(encoding="utf-8")
        self.assertIn("# Holon / level kernel — kernel brief", holon_brief)
        self.assertIn("not a composite verdict", holon_brief)
        self.assertIn("`HOLON-01`", holon_brief)
        self.assertIn("`holons`: 3", holon_brief)
        self.assertNotIn("`PROMISE-01`", holon_brief)
        self.assertNotIn("`CASE-DEYI-", holon_brief)

        deyi_brief = (self.out_dir / "briefs" / "deyi.md").read_text(encoding="utf-8")
        self.assertIn("## Known gaps", deyi_brief)
        self.assertIn("`DEYI-01`", deyi_brief)
        for gap_id in FIXTURE_CASE_GAP_IDS:
            self.assertIn(f"`{gap_id}`", deyi_brief)
        self.assertIn("`deyi:H2:nesting`", deyi_brief)

        # No composite verdict, routing, or score leaks into any JSON artifact.
        for path in self.out_dir.glob("*.json"):
            text = path.read_text(encoding="utf-8")
            for forbidden in (
                '"compositeVerdict": true',
                '"routedMode"',
                '"riskScore"',
                '"f4_Then"',
                '"f6_Now"',
            ):
                self.assertNotIn(forbidden, text, f"{forbidden} leaked into {path.name}")

    def test_out_dir_single_kernel_and_no_briefs(self) -> None:
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(FIXTURE_OUTPUTS),
        ):
            code, out, err = _run_cli(
                [
                    "suite",
                    "--payload",
                    str(FIXTURE_PAYLOAD),
                    "--kernel",
                    "holon",
                    "--out-dir",
                    str(self.out_dir),
                    "--no-briefs",
                    "--quiet",
                ]
            )
        self.assertEqual(code, 0, err)
        self.assertEqual(out, "")
        self.assertEqual(err, "")
        self.assertFalse((self.out_dir / "briefs").exists())
        self.assertTrue((self.out_dir / "holon.json").is_file())
        self.assertTrue((self.out_dir / "suite_result.json").is_file())
        self.assertTrue((self.out_dir / "gap_register.json").is_file())
        self.assertTrue((self.out_dir / "kernel_manifest.json").is_file())
        self.assertFalse((self.out_dir / "promise.json").exists())

        suite = _load(self.out_dir / "suite_result.json")
        _assert_suite_result(self, suite)
        self.assertEqual([result["kernel"] for result in suite["kernels"]], ["holon"])
        self.assertEqual(suite["case"], str(FIXTURE_PAYLOAD))
        register = _load(self.out_dir / "gap_register.json")
        _assert_gap_register(self, register, case_label=str(FIXTURE_PAYLOAD))
        self.assertEqual(
            [gap["id"] for gap in register["gaps"]],
            STATIC_GAP_IDS[:4] + SUITE_GAP_IDS,
        )

    def test_out_dir_non_quiet_still_prints_the_result_json(self) -> None:
        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=_mocked_runner(FIXTURE_OUTPUTS),
        ):
            code, out, err = _run_cli(
                [
                    "suite",
                    "--payload",
                    str(FIXTURE_PAYLOAD),
                    "--kernel",
                    "holon",
                    "--out-dir",
                    str(self.out_dir),
                ]
            )
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")
        printed = json.loads(out)
        _assert_kernel_result(self, printed, ENTRY_BY_ID["holon"])
        self.assertEqual(printed, _load(self.out_dir / "holon.json"))
        self.assertTrue((self.out_dir / "briefs" / "holon.md").is_file())

    def test_cli_error_paths(self) -> None:
        code, out, err = _run_cli(
            ["suite", "--payload", str(FIXTURE_PAYLOAD), "--kernel", "holon", "--all"]
        )
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("mutually exclusive", err)

        code, out, err = _run_cli(
            ["suite", "--payload", str(FIXTURE_PAYLOAD), "--kernel", "bogus"]
        )
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("unknown kernel 'bogus'", err)
        self.assertIn("available kernels:", err)

        code, out, err = _run_cli(["suite"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("provide --payload", err)

        code, out, err = _run_cli(["suite", "--list", "--payload", str(FIXTURE_PAYLOAD)])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("--list cannot be combined", err)

        missing = self.tmp_path / "missing.json"
        code, out, err = _run_cli(["suite", "--payload", str(missing), "--all"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("could not read payload", err)

        bad_json = self.tmp_path / "bad.json"
        bad_json.write_text("{not json", encoding="utf-8")
        code, out, err = _run_cli(["suite", "--payload", str(bad_json), "--all"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("could not read payload", err)

        code, out, err = _run_cli(["suite", "--payload", str(NO_COORD_PAYLOAD), "--all"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("no coordination section", err)

        code, out, err = _run_cli(["suite", "--payload", str(BAD_COORD_SAMPLE), "--all"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("coordination.contradictions[0].resolution", err)

        with patch(
            "do_kernel.suite.run_lean_program",
            side_effect=KernelError("Lean program failed (exit 1):\nboom"),
        ):
            code, out, err = _run_cli(
                ["suite", "--payload", str(FIXTURE_PAYLOAD), "--kernel", "holon"]
            )
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Lean program failed", err)

    def test_cli_reports_invalid_manifest(self) -> None:
        bad_manifest = self.tmp_path / "bad_manifest.json"
        bad_manifest.write_text("{not json", encoding="utf-8")
        with patch("do_kernel.suite.manifest_path", return_value=bad_manifest):
            code, out, err = _run_cli(["suite", "--list"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("could not read suite manifest", err)


# ---------------------------------------------------------------------------
# Integration tests against the real Lean kernels
# ---------------------------------------------------------------------------


class SuiteIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not _suite_kernels_present():
            raise unittest.SkipTest("suite Lean kernels are not present")
        if not _lean_available():
            raise unittest.SkipTest("Lean executable is not available")
        cls._tmp = tempfile.TemporaryDirectory()
        cls.tmp_path = Path(cls._tmp.name)
        cls.settings = make_settings(cls.tmp_path)
        cls.fixture_payload = parse_payload(_load(FIXTURE_PAYLOAD))
        cls.out_dir = cls.tmp_path / "suite_fixture"
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            cls.cli_code = cli_main(
                [
                    "suite",
                    "--payload",
                    str(FIXTURE_PAYLOAD),
                    "--all",
                    "--out-dir",
                    str(cls.out_dir),
                    "--quiet",
                ]
            )
        cls.cli_stdout = out.getvalue()
        cls.cli_stderr = err.getvalue()

    @classmethod
    def tearDownClass(cls) -> None:
        if hasattr(cls, "_tmp"):
            cls._tmp.cleanup()

    def test_cli_all_out_dir_on_fixture_runs_every_kernel(self) -> None:
        self.assertEqual(self.cli_code, 0, self.cli_stderr)
        self.assertEqual(self.cli_stdout, "")
        self.assertEqual(self.cli_stderr, "")

        suite = _load(self.out_dir / "suite_result.json")
        _assert_suite_result(self, suite)
        self.assertEqual(
            [result["kernel"] for result in suite["kernels"]], list(EXPECTED_KERNEL_IDS)
        )
        self.assertEqual(suite["case"], str(FIXTURE_PAYLOAD))
        self.assertEqual(suite["topic"], FIXTURE_TOPIC)
        self.assertEqual(suite["asOf"], FIXTURE_AS_OF)
        self.assertIs(suite["composition"]["compositeVerdict"], False)

        for result in suite["kernels"]:
            kernel_id = result["kernel"]
            with self.subTest(kernel=kernel_id):
                _assert_kernel_result(self, result, ENTRY_BY_ID[kernel_id])
                self.assertEqual(result["structuralStatus"], "clean")
                self.assertEqual(result["findings"], [])
                self.assertEqual(result["counts"], FIXTURE_EXPECTED[kernel_id])
                self.assertEqual(_load(self.out_dir / f"{kernel_id}.json"), result)
                brief = (self.out_dir / "briefs" / f"{kernel_id}.md").read_text(
                    encoding="utf-8"
                )
                self.assertIn(ENTRY_BY_ID[kernel_id]["question"], brief)
                self.assertIn("not a composite verdict", brief)
                self.assertIn("Structural status: `clean`", brief)

        register = _load(self.out_dir / "gap_register.json")
        _assert_gap_register(self, register, case_label=str(FIXTURE_PAYLOAD))
        self.assertEqual(register["asOf"], FIXTURE_AS_OF)
        self.assertEqual(
            [gap["id"] for gap in register["gaps"]],
            STATIC_GAP_IDS + SUITE_GAP_IDS + FIXTURE_CASE_GAP_IDS,
        )
        self.assertEqual(_load(self.out_dir / "kernel_manifest.json"), MANIFEST)

    def test_run_kernel_direct_matches_the_cli_result(self) -> None:
        direct = run_kernel(self.settings, "deyi", self.fixture_payload)
        _assert_kernel_result(self, direct, ENTRY_BY_ID["deyi"])
        self.assertEqual(direct, _load(self.out_dir / "deyi.json"))
        self.assertEqual(direct["counts"], FIXTURE_EXPECTED["deyi"])

    def test_findings_sample_flows_through_the_suite(self) -> None:
        payload = parse_payload(_load(FINDINGS_SAMPLE))
        suite = run_suite(
            self.settings, payload, case_label=str(FINDINGS_SAMPLE)
        )
        _assert_suite_result(self, suite)
        self.assertEqual(
            [result["kernel"] for result in suite["kernels"]], list(EXPECTED_KERNEL_IDS)
        )
        self.assertEqual(suite["case"], str(FINDINGS_SAMPLE))
        self.assertEqual(suite["topic"], _load(FINDINGS_SAMPLE)["topic"])
        self.assertEqual(suite["asOf"], FIXTURE_AS_OF)

        results = {result["kernel"]: result for result in suite["kernels"]}
        total_findings = 0
        for kernel_id in EXPECTED_KERNEL_IDS:
            result = results[kernel_id]
            expected = FINDINGS_EXPECTED[kernel_id]
            total_findings += len(result["findings"])
            with self.subTest(kernel=kernel_id):
                _assert_kernel_result(self, result, ENTRY_BY_ID[kernel_id])
                self.assertEqual(result["structuralStatus"], "findings")
                self.assertEqual(result["counts"], expected["counts"])
                self.assertEqual(
                    [finding["kind"] for finding in result["findings"]],
                    expected["kinds"],
                )
                self.assertEqual(
                    [finding["subject"] for finding in result["findings"]],
                    expected["subjects"],
                )
        self.assertEqual(total_findings, 25)

        # The named findings exercise all four kernels.
        holon_kinds = [finding["kind"] for finding in results["holon"]["findings"]]
        promise_kinds = [finding["kind"] for finding in results["promise"]["findings"]]
        contradiction_kinds = [
            finding["kind"] for finding in results["contradiction"]["findings"]
        ]
        deyi_kinds = [finding["kind"] for finding in results["deyi"]["findings"]]
        self.assertIn("HolonCycle", holon_kinds)
        self.assertIn("UnassignedDefaultLoss", promise_kinds)
        self.assertIn("UnassignedBuyerOfLastResort", contradiction_kinds)
        self.assertIn("IncompleteDeYiAssessment", deyi_kinds)
        self.assertIn("UnsupportedDeYiVerdict", deyi_kinds)
        self.assertIn("InconsistentFailureMode", deyi_kinds)

        register = build_gap_register(
            payload,
            suite["kernels"],
            MANIFEST,
            case_label=str(FINDINGS_SAMPLE),
            as_of=suite["asOf"],
        )
        _assert_gap_register(self, register, case_label=str(FINDINGS_SAMPLE))
        case_gaps = [gap for gap in register["gaps"] if gap["source"] == "case"]
        self.assertEqual(
            [gap["id"] for gap in case_gaps], ["CASE-DEYI-H2-FUNCTIONALSUBSTITUTION"]
        )
        self.assertIn("recorded", case_gaps[0]["gap"].lower())
        self.assertIn("No removal counterfactual appears in the record.", case_gaps[0]["gap"])

        deyi_gaps = [gap for gap in register["gaps"] if gap["kernel"] == "deyi"]
        deyi_brief = build_kernel_brief(
            results["deyi"],
            deyi_gaps,
            case_label=str(FINDINGS_SAMPLE),
            as_of=suite["asOf"],
        )
        self.assertIn("Structural status: `findings`", deyi_brief)
        self.assertIn("`IncompleteDeYiAssessment`", deyi_brief)
        self.assertIn("`CASE-DEYI-H2-FUNCTIONALSUBSTITUTION`", deyi_brief)
        self.assertIn("not a composite verdict", deyi_brief)

    def test_run_lean_program_runs_arbitrary_programs_and_reports_failures(self) -> None:
        hello = self.tmp_path / "hello.lean"
        hello.write_text(
            'def main : IO Unit := IO.println "{\\"ok\\": true}"\n', encoding="utf-8"
        )
        stdout = run_lean_program(self.settings, hello, [])
        self.assertEqual(json.loads(stdout), {"ok": True})

        broken = self.tmp_path / "broken.lean"
        broken.write_text("def main : IO Unit := doesNotExist\n", encoding="utf-8")
        with self.assertRaises(KernelError) as ctx:
            run_lean_program(self.settings, broken, [])
        self.assertIn("Lean program failed", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
