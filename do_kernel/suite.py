"""Pilot DO Kernel suite: slicing, Lean execution, gap register, and kernel briefs.

The suite runs independent Lean kernels (``holon``, ``promise``, ``contradiction``,
``deyi``) over slices of one :class:`AuditPayload`, attaches the registry metadata from
``kernel/suite/manifest.json``, and assembles a gap register and deterministic per-kernel
briefs.  It deliberately produces no composite verdict or score: kernels are reported side
by side, and the open questions are recorded as gaps rather than averaged away.
"""

from __future__ import annotations

import copy
import json
import re
import tempfile
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional, Sequence

from .config import Settings
from .kernel import KernelError, run_lean_program
from .models import AuditPayload, CoordinationData, DeYiTest, PayloadValidationError, parse_payload
from .util import extract_json, read_json, write_json

SUITE_SCHEMA_VERSION = "0.1"
MANIFEST_SCHEMA_VERSION = "0.1"
GENERATED_BY = "do_kernel.suite"

#: The four pilot kernels declared by the manifest, in canonical order.
EXPECTED_KERNEL_IDS = ("holon", "promise", "contradiction", "deyi")

KERNEL_STATUSES = ("pilot", "active", "deprecated")
GAP_TYPES = ("empirical", "conceptual", "normative", "institutional", "reflexive")
GAP_SOURCES = ("manifest", "case")

_MANIFEST_KEYS = (
    "schemaVersion",
    "suite",
    "updated",
    "status",
    "composition",
    "commonInputs",
    "kernels",
    "suiteGaps",
)
_COMPOSITION_KEYS = ("compositeVerdict", "policy")
_KERNEL_KEYS = (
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
)
_GAP_KEYS = ("id", "type", "gap", "whatWouldFill", "blocks")
_KERNEL_ID_RE = re.compile(r"^[a-z][a-z0-9_-]*$")

#: Common output keys every suite kernel prints (see references/KERNEL_SUITE.md).
_KERNEL_OUTPUT_KEYS = (
    "kernel",
    "version",
    "topic",
    "asOf",
    "structuralStatus",
    "findings",
    "counts",
)

#: What would fill a case-specific De-Yi gap, keyed by the test kind.  The general
#: known gaps (DEYI-01..05) carry the research programme; these are case-specific asks.
_DEYI_CASE_FILL = {
    "FunctionalSubstitution": (
        "A removal counterfactual or comparison baseline that isolates this holon's "
        "contribution to the relevant outcomes, with indicator series and evidence references."
    ),
    "UpwardAccountability": (
        "Evidence that consequences reach this holon when lower-rung outcomes worsen: "
        "decision records, remedies, appeal outcomes, and outcome-linked accountability indicators."
    ),
    "Nesting": (
        "Longitudinal lower-holon capacity, autonomy, solvency, and exit indicators before and "
        "after the intervention, with evidence references."
    ),
    "Subsidiarity": (
        "Evidence on whether the function is exercised at the lowest capable level, including the "
        "review or revision mechanism, its criteria, and evidence references."
    ),
}


class SuiteError(ValueError):
    """Base error for suite selection, execution, and output problems."""


class ManifestError(SuiteError):
    """The suite manifest is missing or does not match the registry contract."""


# ---------------------------------------------------------------------------
# Manifest loading and pure-Python validation
# ---------------------------------------------------------------------------


def manifest_path(settings: Settings) -> Path:
    """Return the path of the live suite registry for these settings."""
    return settings.project_root / "kernel" / "suite" / "manifest.json"


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _check_mapping(value: Any, path: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ManifestError(f"suite manifest: {path} must be an object")
    return value


def _check_keys(obj: Mapping[str, Any], required: Sequence[str], path: str) -> None:
    missing = [key for key in required if key not in obj]
    if missing:
        raise ManifestError(f"suite manifest: {path} is missing required key(s): {', '.join(missing)}")
    unexpected = [key for key in obj if key not in required]
    if unexpected:
        raise ManifestError(f"suite manifest: {path} has unexpected key(s): {', '.join(sorted(unexpected))}")


def _check_nonempty_str(value: Any, path: str) -> None:
    if not _is_nonempty_str(value):
        raise ManifestError(f"suite manifest: {path} must be a non-empty string")


def _check_str_list(value: Any, path: str) -> None:
    if not isinstance(value, list):
        raise ManifestError(f"suite manifest: {path} must be a list of strings")
    for index, item in enumerate(value):
        if not _is_nonempty_str(item):
            raise ManifestError(f"suite manifest: {path}[{index}] must be a non-empty string")


def _check_enum(value: Any, allowed: Sequence[str], path: str) -> None:
    if not isinstance(value, str) or value not in allowed:
        raise ManifestError(f"suite manifest: {path} must be one of {', '.join(allowed)}")


def _validate_gap(gap: Any, path: str, seen: dict[str, str]) -> None:
    obj = _check_mapping(gap, path)
    _check_keys(obj, _GAP_KEYS, path)
    _check_nonempty_str(obj["id"], f"{path}.id")
    gap_id = obj["id"]
    if gap_id in seen:
        raise ManifestError(
            f"suite manifest: duplicate gap id {gap_id!r} at {path} (already declared at {seen[gap_id]})"
        )
    seen[gap_id] = path
    _check_enum(obj["type"], GAP_TYPES, f"{path}.type")
    _check_nonempty_str(obj["gap"], f"{path}.gap")
    _check_nonempty_str(obj["whatWouldFill"], f"{path}.whatWouldFill")
    _check_str_list(obj["blocks"], f"{path}.blocks")


def _validate_entrypoint(kernel_id: str, entrypoint: str, suite_dir: Path) -> None:
    relative = Path(entrypoint)
    if relative.is_absolute():
        raise ManifestError(
            f"suite manifest: kernel {kernel_id!r} entrypoint must be relative to kernel/suite: {entrypoint!r}"
        )
    candidate = (suite_dir / relative).resolve()
    root = suite_dir.resolve()
    if not candidate.is_relative_to(root):
        raise ManifestError(
            f"suite manifest: kernel {kernel_id!r} entrypoint escapes kernel/suite: {entrypoint!r}"
        )
    if not candidate.is_file():
        raise ManifestError(
            f"suite manifest: kernel {kernel_id!r} entrypoint not found: {candidate}"
        )


def _validate_manifest(raw: Any, suite_dir: Path) -> None:
    manifest = _check_mapping(raw, "manifest")
    _check_keys(manifest, _MANIFEST_KEYS, "manifest")

    if manifest["schemaVersion"] != MANIFEST_SCHEMA_VERSION:
        raise ManifestError(
            f"suite manifest: schemaVersion must be {MANIFEST_SCHEMA_VERSION!r}, "
            f"got {manifest['schemaVersion']!r}"
        )
    _check_nonempty_str(manifest["suite"], "suite")
    _check_nonempty_str(manifest["updated"], "updated")
    _check_enum(manifest["status"], KERNEL_STATUSES, "status")

    composition = _check_mapping(manifest["composition"], "composition")
    _check_keys(composition, _COMPOSITION_KEYS, "composition")
    if not isinstance(composition["compositeVerdict"], bool):
        raise ManifestError("suite manifest: composition.compositeVerdict must be a boolean")
    if composition["compositeVerdict"]:
        raise ManifestError(
            "suite manifest: composition.compositeVerdict must be false; the suite reports "
            "kernels and gaps individually and never emits a composite verdict"
        )
    _check_nonempty_str(composition["policy"], "composition.policy")

    _check_str_list(manifest["commonInputs"], "commonInputs")
    common_inputs = list(manifest["commonInputs"])

    kernels = manifest["kernels"]
    if not isinstance(kernels, list) or not kernels:
        raise ManifestError("suite manifest: kernels must be a non-empty list")

    seen_gap_ids: dict[str, str] = {}
    seen_kernel_ids: dict[str, int] = {}
    for index, kernel in enumerate(kernels):
        path = f"kernels[{index}]"
        entry = _check_mapping(kernel, path)
        _check_keys(entry, _KERNEL_KEYS, path)
        kernel_id = entry["id"]
        if not isinstance(kernel_id, str) or not _KERNEL_ID_RE.match(kernel_id):
            raise ManifestError(
                f"suite manifest: {path}.id must match ^[a-z][a-z0-9_-]*$; got {kernel_id!r}"
            )
        if kernel_id in seen_kernel_ids:
            raise ManifestError(
                f"suite manifest: duplicate kernel id {kernel_id!r} at {path} "
                f"(already declared at kernels[{seen_kernel_ids[kernel_id]}])"
            )
        seen_kernel_ids[kernel_id] = index
        for field in ("name", "version", "question"):
            _check_nonempty_str(entry[field], f"{path}.{field}")
        _check_enum(entry["status"], KERNEL_STATUSES, f"{path}.status")
        _check_nonempty_str(entry["entrypoint"], f"{path}.entrypoint")
        _validate_entrypoint(kernel_id, entry["entrypoint"], suite_dir)
        _check_str_list(entry["inputFields"], f"{path}.inputFields")
        for common in common_inputs:
            if common not in entry["inputFields"]:
                raise ManifestError(
                    f"suite manifest: kernel {kernel_id!r} inputFields must include common input {common!r}"
                )
        _check_str_list(entry["dependsOn"], f"{path}.dependsOn")
        _check_str_list(entry["normativePremises"], f"{path}.normativePremises")
        known_gaps = entry["knownGaps"]
        if not isinstance(known_gaps, list):
            raise ManifestError(f"suite manifest: {path}.knownGaps must be a list")
        for gap_index, gap in enumerate(known_gaps):
            _validate_gap(gap, f"{path}.knownGaps[{gap_index}]", seen_gap_ids)

    kernel_ids = [entry["id"] for entry in kernels]
    missing_kernels = [kid for kid in EXPECTED_KERNEL_IDS if kid not in kernel_ids]
    if missing_kernels:
        raise ManifestError(
            "suite manifest: missing pilot kernel(s): " + ", ".join(missing_kernels)
        )
    unknown_kernels = [kid for kid in kernel_ids if kid not in EXPECTED_KERNEL_IDS]
    if unknown_kernels:
        raise ManifestError(
            "suite manifest: unknown kernel id(s): "
            + ", ".join(unknown_kernels)
            + "; this pilot suite supports exactly "
            + ", ".join(EXPECTED_KERNEL_IDS)
        )
    for index, entry in enumerate(kernels):
        for dep in entry["dependsOn"]:
            if dep not in kernel_ids:
                raise ManifestError(
                    f"suite manifest: kernels[{index}].dependsOn references unknown kernel {dep!r}"
                )

    suite_gaps = manifest["suiteGaps"]
    if not isinstance(suite_gaps, list):
        raise ManifestError("suite manifest: suiteGaps must be a list")
    for gap_index, gap in enumerate(suite_gaps):
        _validate_gap(gap, f"suiteGaps[{gap_index}]", seen_gap_ids)


def load_manifest(settings: Settings) -> dict[str, Any]:
    """Load and validate the suite manifest for ``settings.project_root``.

    Validation is pure Python (no external ``jsonschema`` dependency): required keys and
    types, the four pilot kernel ids, unique kernel and gap ids, declared dependencies,
    and the existence of every kernel entrypoint under ``kernel/suite``.  Raises
    :class:`ManifestError` on any problem.
    """
    path = manifest_path(settings)
    if not path.is_file():
        raise ManifestError(f"suite manifest not found: {path}")
    try:
        raw = read_json(path)
    except (OSError, ValueError) as exc:
        raise ManifestError(f"could not read suite manifest {path}: {exc}") from exc
    _validate_manifest(raw, path.parent)
    assert isinstance(raw, dict)
    return raw


def _manifest_kernel(manifest: Mapping[str, Any], kernel_id: str) -> Mapping[str, Any]:
    for entry in manifest["kernels"]:
        if entry["id"] == kernel_id:
            return entry
    available = ", ".join(str(entry["id"]) for entry in manifest["kernels"])
    raise SuiteError(f"unknown kernel {kernel_id!r}; available kernels: {available}")


def select_kernel_ids(
    manifest: Mapping[str, Any], kernel_ids: Optional[Iterable[str]] = None
) -> list[str]:
    """Resolve requested kernel ids to manifest order and validate them.

    ``None`` selects every kernel.  Unknown ids and an explicitly empty selection raise
    :class:`SuiteError`; duplicate requests are collapsed.
    """
    available = [str(entry["id"]) for entry in manifest["kernels"]]
    if kernel_ids is None:
        return list(available)
    if isinstance(kernel_ids, str):
        kernel_ids = [kernel_ids]
    requested = [str(kernel_id).strip() for kernel_id in kernel_ids]
    if not requested:
        raise SuiteError(
            "no kernels selected; pass at least one kernel id (or omit the selection for all kernels)"
        )
    unknown = sorted({kid for kid in requested if kid not in available})
    if unknown:
        quoted = ", ".join(repr(kid) for kid in unknown)
        raise SuiteError(f"unknown kernel {quoted}; available kernels: {', '.join(available)}")
    wanted = set(requested)
    return [kid for kid in available if kid in wanted]


# ---------------------------------------------------------------------------
# Slicing
# ---------------------------------------------------------------------------


def _coerce_payload(payload: AuditPayload | Mapping[str, Any]) -> AuditPayload:
    if isinstance(payload, AuditPayload):
        return payload
    if isinstance(payload, Mapping):
        return parse_payload(dict(payload))
    raise PayloadValidationError("payload must be an AuditPayload or a JSON object")


def _require_coordination(payload: AuditPayload) -> CoordinationData:
    if payload.coordination is None:
        raise PayloadValidationError("payload has no coordination section")
    return payload.coordination


def slice_payload(payload: AuditPayload | Mapping[str, Any], kernel_id: str) -> dict[str, Any]:
    """Build the exact input slice for one kernel from a full payload.

    ``payload`` may be a parsed :class:`AuditPayload` or a raw payload mapping (which is
    validated with :func:`parse_payload`).  ``claimIds`` comes from the core claims and
    ``holonIds`` from the coordination holons, in input order.
    """
    obj = _coerce_payload(payload)
    coord = _require_coordination(obj)
    common = {"topic": obj.topic, "asOf": coord.as_of}

    if kernel_id == "holon":
        return {**common, "holons": [holon.to_lean_dict() for holon in coord.holons]}
    if kernel_id == "promise":
        return {
            **common,
            "holonIds": [holon.id for holon in coord.holons],
            "promises": [promise.to_lean_dict() for promise in coord.promises],
        }
    if kernel_id == "contradiction":
        return {
            **common,
            "claimIds": [claim.id for claim in obj.claims],
            "holonIds": [holon.id for holon in coord.holons],
            "contradictions": [item.to_lean_dict() for item in coord.contradictions],
        }
    if kernel_id == "deyi":
        return {
            **common,
            "holonIds": [holon.id for holon in coord.holons],
            "deyi": [assessment.to_lean_dict() for assessment in coord.deyi],
        }
    raise SuiteError(
        f"unknown kernel {kernel_id!r}; available kernels: {', '.join(EXPECTED_KERNEL_IDS)}"
    )


# ---------------------------------------------------------------------------
# Kernel execution and result assembly
# ---------------------------------------------------------------------------


def _copy_gap(gap: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": gap["id"],
        "type": gap["type"],
        "gap": gap["gap"],
        "whatWouldFill": gap["whatWouldFill"],
        "blocks": list(gap["blocks"]),
    }


def _parse_kernel_output(stdout: str, kernel_id: str) -> dict[str, Any]:
    if not stdout.strip():
        raise KernelError(f"Lean kernel {kernel_id!r} produced no output")
    try:
        value = extract_json(stdout)
    except ValueError as exc:
        raise KernelError(
            f"Lean kernel {kernel_id!r} output was not JSON: {stdout[:1000]!r}"
        ) from exc
    if not isinstance(value, dict):
        raise KernelError(
            f"Lean kernel {kernel_id!r} output must be one JSON object: {stdout[:1000]!r}"
        )
    missing = [key for key in _KERNEL_OUTPUT_KEYS if key not in value]
    if missing:
        raise KernelError(
            f"Lean kernel {kernel_id!r} output is missing required key(s): {', '.join(missing)}"
        )
    extra = [key for key in value if key not in _KERNEL_OUTPUT_KEYS]
    if extra:
        raise KernelError(
            f"Lean kernel {kernel_id!r} output has unexpected key(s): {', '.join(sorted(extra))}"
        )
    return value


def _validate_kernel_output(
    value: Mapping[str, Any], kernel_id: str, entry: Mapping[str, Any]
) -> None:
    for field in ("kernel", "version", "topic", "asOf"):
        if not isinstance(value[field], str):
            raise KernelError(
                f"Lean kernel {kernel_id!r} output field {field!r} must be a string"
            )
    if value["kernel"] != kernel_id:
        raise KernelError(
            f"Lean kernel output declared kernel {value['kernel']!r} but {kernel_id!r} was run"
        )
    if value["version"] != entry["version"]:
        raise KernelError(
            f"Lean kernel {kernel_id!r} reported version {value['version']!r} but the manifest "
            f"pins {entry['version']!r}"
        )

    status = value["structuralStatus"]
    if status not in ("clean", "findings"):
        raise KernelError(
            f"Lean kernel {kernel_id!r} output structuralStatus must be 'clean' or 'findings'; "
            f"got {status!r}"
        )

    findings = value["findings"]
    if not isinstance(findings, list):
        raise KernelError(f"Lean kernel {kernel_id!r} output findings must be a list")
    for index, finding in enumerate(findings):
        if not isinstance(finding, Mapping):
            raise KernelError(
                f"Lean kernel {kernel_id!r} output findings[{index}] must be an object"
            )
        keys = set(finding)
        missing = [key for key in ("kind", "subject", "detail") if key not in keys]
        if missing:
            raise KernelError(
                f"Lean kernel {kernel_id!r} output findings[{index}] is missing key(s): "
                f"{', '.join(missing)}"
            )
        extra = sorted(keys - {"kind", "subject", "detail"})
        if extra:
            raise KernelError(
                f"Lean kernel {kernel_id!r} output findings[{index}] has unexpected key(s): "
                f"{', '.join(extra)}"
            )
        if not _is_nonempty_str(finding["kind"]):
            raise KernelError(
                f"Lean kernel {kernel_id!r} output findings[{index}].kind must be a non-empty string"
            )
        for field in ("subject", "detail"):
            if not isinstance(finding[field], str):
                raise KernelError(
                    f"Lean kernel {kernel_id!r} output findings[{index}].{field} must be a string"
                )

    if findings and status != "findings":
        raise KernelError(
            f"Lean kernel {kernel_id!r} reported structuralStatus {status!r} with "
            f"{len(findings)} finding(s); expected 'findings'"
        )
    if not findings and status != "clean":
        raise KernelError(
            f"Lean kernel {kernel_id!r} reported structuralStatus {status!r} with no findings; "
            "expected 'clean'"
        )

    counts = value["counts"]
    if not isinstance(counts, Mapping):
        raise KernelError(f"Lean kernel {kernel_id!r} output counts must be an object")
    for key, count in counts.items():
        if not isinstance(key, str):
            raise KernelError(f"Lean kernel {kernel_id!r} output counts keys must be strings")
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise KernelError(
                f"Lean kernel {kernel_id!r} output counts[{key!r}] must be a nonnegative integer; "
                f"got {count!r}"
            )


def _kernel_result(entry: Mapping[str, Any], output: Mapping[str, Any]) -> dict[str, Any]:
    """Combine the Lean structural output with manifest metadata, in schema key order."""
    return {
        "kernel": entry["id"],
        "name": entry["name"],
        "version": entry["version"],
        "status": entry["status"],
        "question": entry["question"],
        "inputFields": list(entry["inputFields"]),
        "dependsOn": list(entry["dependsOn"]),
        "normativePremises": list(entry["normativePremises"]),
        "knownGaps": [_copy_gap(gap) for gap in entry["knownGaps"]],
        "topic": output["topic"],
        "asOf": output["asOf"],
        "structuralStatus": output["structuralStatus"],
        "findings": [
            {"kind": finding["kind"], "subject": finding["subject"], "detail": finding["detail"]}
            for finding in output["findings"]
        ],
        "counts": dict(output["counts"]),
    }


def run_kernel(
    settings: Settings,
    kernel_id: str,
    payload: AuditPayload | Mapping[str, Any],
    manifest: Optional[Mapping[str, Any]] = None,
) -> dict[str, Any]:
    """Run one Lean kernel over its slice and return a schema-valid kernel result.

    The returned object preserves the Lean structural output (``topic``, ``asOf``,
    ``structuralStatus``, ``findings``, ``counts`` and ``version``) and attaches the
    manifest metadata (``name``, ``status``, ``question``, ``inputFields``, ``dependsOn``,
    ``normativePremises``, ``knownGaps``).
    """
    manifest_obj = load_manifest(settings) if manifest is None else manifest
    entry = _manifest_kernel(manifest_obj, kernel_id)
    slice_data = slice_payload(payload, kernel_id)
    program = (manifest_path(settings).parent / entry["entrypoint"]).resolve()

    with tempfile.TemporaryDirectory(prefix="dokernel-suite-") as tmp:
        slice_path = Path(tmp) / f"{kernel_id}-slice.json"
        slice_path.write_text(
            json.dumps(slice_data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        stdout = run_lean_program(settings, program, [str(slice_path)])

    output = _parse_kernel_output(stdout, kernel_id)
    _validate_kernel_output(output, kernel_id, entry)
    return _kernel_result(entry, output)


def run_suite(
    settings: Settings,
    payload: AuditPayload | Mapping[str, Any],
    kernel_ids: Optional[Iterable[str]] = None,
    case_label: str = "",
    *,
    manifest: Optional[Mapping[str, Any]] = None,
) -> dict[str, Any]:
    """Run the selected kernels independently and return the suite-result object.

    ``kernel_ids=None`` selects every kernel in manifest order.  Results are always
    returned in manifest order.  No composite verdict or score is computed.
    """
    payload_obj = _coerce_payload(payload)
    coord = _require_coordination(payload_obj)
    manifest_obj = load_manifest(settings) if manifest is None else manifest
    selected = select_kernel_ids(manifest_obj, kernel_ids)

    results = [run_kernel(settings, kernel_id, payload_obj, manifest=manifest_obj) for kernel_id in selected]
    as_of = coord.as_of or (results[0]["asOf"] if results else "")
    return {
        "schemaVersion": SUITE_SCHEMA_VERSION,
        "topic": payload_obj.topic,
        "asOf": as_of,
        "case": "" if case_label is None else str(case_label),
        "manifest": {
            "suite": manifest_obj["suite"],
            "updated": manifest_obj["updated"],
            "status": manifest_obj["status"],
        },
        "composition": {
            "compositeVerdict": False,
            "policy": manifest_obj["composition"]["policy"],
        },
        "kernels": results,
    }


# ---------------------------------------------------------------------------
# Gap register
# ---------------------------------------------------------------------------


def _coerce_kernel_results(kernel_results: Any) -> list[Mapping[str, Any]]:
    if isinstance(kernel_results, Mapping):
        # Accept a single kernel result, or a mapping of kernel id -> result.
        if "kernel" in kernel_results and "kernels" not in kernel_results:
            raw_values = [kernel_results]
        else:
            raw_values = list(kernel_results.values())
    elif isinstance(kernel_results, Sequence) and not isinstance(kernel_results, (str, bytes)):
        raw_values = list(kernel_results)
    else:
        raise SuiteError("kernel_results must be a list of kernel result objects")
    results: list[Mapping[str, Any]] = []
    for index, result in enumerate(raw_values):
        if not isinstance(result, Mapping) or not _is_nonempty_str(result.get("kernel")):
            raise SuiteError(f"kernel_results[{index}] must be a kernel result with a 'kernel' id")
        results.append(result)
    return results


def _register_gap(gap: Mapping[str, Any], *, kernel: str, source: str) -> dict[str, Any]:
    return {
        "id": gap["id"],
        "kernel": kernel,
        "type": gap["type"],
        "status": "open",
        "gap": gap["gap"],
        "whatWouldFill": gap["whatWouldFill"],
        "blocks": list(gap["blocks"]),
        "source": source,
    }


def _case_gap_text(holon_id: str, test: DeYiTest) -> str:
    parts = [f"{test.kind} outcome for {holon_id} is Unknown in this case."]
    basis = test.basis.strip()
    if basis:
        parts.append(f"Recorded basis: {basis}")
    missing: list[str] = []
    if not any(ref.strip() for ref in test.evidence_refs):
        missing.append("evidence references")
    if not any(indicator.strip() for indicator in test.indicators):
        missing.append("indicators")
    if test.kind == "FunctionalSubstitution" and not test.counterfactual.strip():
        missing.append("a counterfactual")
    if missing:
        parts.append("Missing: " + ", ".join(missing) + ".")
    return " ".join(parts)


def _deyi_case_gaps(payload: AuditPayload, used_ids: set[str]) -> list[dict[str, Any]]:
    """One case gap per De-Yi test whose outcome is ``Unknown``, in assessment/test order."""
    coord = _require_coordination(payload)
    used = set(used_ids)
    gaps: list[dict[str, Any]] = []
    for assessment_index, assessment in enumerate(coord.deyi):
        holon_id = assessment.holon_id.strip() or f"deyi[{assessment_index}]"
        for test in assessment.tests:
            if test.outcome != "Unknown":
                continue
            base_id = f"CASE-DEYI-{holon_id}-{test.kind.upper()}"
            gap_id = base_id
            suffix = 2
            while gap_id in used:
                gap_id = f"{base_id}-{suffix}"
                suffix += 1
            used.add(gap_id)
            gaps.append(
                {
                    "id": gap_id,
                    "kernel": "deyi",
                    "type": "empirical",
                    "status": "open",
                    "gap": _case_gap_text(holon_id, test),
                    "whatWouldFill": _DEYI_CASE_FILL.get(
                        test.kind,
                        f"Evidence sufficient to decide the {test.kind} test for {holon_id}, "
                        "including a recorded basis, indicators, and evidence references.",
                    ),
                    "blocks": [f"deyi:{holon_id}:{test.kind.lower()}"],
                    "source": "case",
                }
            )
    return gaps


def build_gap_register(
    payload: AuditPayload | Mapping[str, Any],
    kernel_results: Any,
    manifest: Mapping[str, Any],
    *,
    case_label: str,
    as_of: Optional[str],
) -> dict[str, Any]:
    """Assemble the case-level gap register from manifest gaps and De-Yi Unknown outcomes.

    Entries, in order: the selected kernels' static ``knownGaps`` (source ``manifest``),
    all manifest ``suiteGaps`` (kernel ``suite``, source ``manifest``), then case-specific
    gaps (source ``case``) for De-Yi tests with outcome ``Unknown`` -- only when the
    ``deyi`` kernel is among the selected kernels.  Every gap starts with status ``open``.
    """
    payload_obj = _coerce_payload(payload)
    coord = _require_coordination(payload_obj)
    results = _coerce_kernel_results(kernel_results)
    manifest_kernels = {str(entry["id"]): entry for entry in manifest["kernels"]}
    selected = {str(result["kernel"]) for result in results}
    unknown = sorted(kernel_id for kernel_id in selected if kernel_id not in manifest_kernels)
    if unknown:
        raise SuiteError(
            "kernel_results contain unknown kernel(s): " + ", ".join(unknown)
        )

    resolved_case = (case_label or "").strip() or payload_obj.topic or "case"
    resolved_as_of = (
        str(as_of) if as_of is not None else (coord.as_of or payload_obj.topic or "")
    )

    gaps: list[dict[str, Any]] = []
    for entry in manifest["kernels"]:
        kernel_id = entry["id"]
        if kernel_id not in selected:
            continue
        for gap in entry["knownGaps"]:
            gaps.append(_register_gap(gap, kernel=kernel_id, source="manifest"))
    for gap in manifest["suiteGaps"]:
        gaps.append(_register_gap(gap, kernel="suite", source="manifest"))
    if "deyi" in selected:
        gaps.extend(_deyi_case_gaps(payload_obj, {gap["id"] for gap in gaps}))

    return {
        "schemaVersion": SUITE_SCHEMA_VERSION,
        "case": resolved_case,
        "asOf": resolved_as_of,
        "generatedBy": GENERATED_BY,
        "gaps": gaps,
    }


# ---------------------------------------------------------------------------
# Per-kernel briefs (deterministic, no LLM)
# ---------------------------------------------------------------------------


def _brief_gaps(
    result: Mapping[str, Any], gaps_for_kernel: Optional[Iterable[Mapping[str, Any]]]
) -> tuple[list[Mapping[str, Any]], list[Mapping[str, Any]]]:
    kernel_id = result.get("kernel")
    filtered: list[Mapping[str, Any]] = []
    for gap in gaps_for_kernel or []:
        if not isinstance(gap, Mapping):
            continue
        gap_kernel = gap.get("kernel")
        if gap_kernel is not None and gap_kernel != kernel_id:
            continue
        filtered.append(gap)
    static = [gap for gap in filtered if gap.get("source", "manifest") == "manifest"]
    if not static:
        static = [gap for gap in (result.get("knownGaps") or []) if isinstance(gap, Mapping)]
    case = [gap for gap in filtered if gap.get("source") == "case"]
    return static, case


def _brief_gap_block(gap: Mapping[str, Any], *, show_status: bool) -> list[str]:
    gap_id = gap.get("id", "?")
    gap_type = gap.get("type", "?")
    label = f"`{gap_type}`, `{gap.get('status', 'open')}`" if show_status else f"`{gap_type}`"
    lines = [f"- **`{gap_id}`** ({label}) — {gap.get('gap', '')}"]
    lines.append(f"  - What would fill it: {gap.get('whatWouldFill', '')}")
    blocks = [str(block) for block in gap.get("blocks", [])]
    if blocks:
        lines.append("  - Blocks: " + ", ".join(f"`{block}`" for block in blocks))
    else:
        lines.append("  - Blocks: (not stated)")
    return lines


def build_kernel_brief(
    result: Mapping[str, Any],
    gaps_for_kernel: Optional[Iterable[Mapping[str, Any]]] = None,
    *,
    case_label: str = "",
    as_of: Optional[str] = None,
) -> str:
    """Render a deterministic research memo for one kernel result.

    The brief states the kernel's question, scope, normative premises, structural result,
    findings, counts, known gaps, and case-specific gaps, and repeats that it is a single
    structural pass rather than a composite verdict.  It uses no LLM and no clock.
    """
    kernel_id = str(result.get("kernel", "") or "kernel")
    name = str(result.get("name") or kernel_id)
    version = str(result.get("version", "") or "?")
    status = str(result.get("status", "") or "?")
    topic = str(result.get("topic", "") or "").strip()
    question = str(result.get("question", "") or "").strip()
    structural = str(result.get("structuralStatus", "") or "").strip()
    findings = [finding for finding in (result.get("findings") or []) if isinstance(finding, Mapping)]
    counts = result.get("counts") or {}
    if not isinstance(counts, Mapping):
        counts = {}
    input_fields = [str(field) for field in (result.get("inputFields") or [])]
    depends_on = [str(dep) for dep in (result.get("dependsOn") or [])]
    premises = [str(premise) for premise in (result.get("normativePremises") or [])]

    resolved_case = (case_label or "").strip() or topic or "(case label not supplied)"
    resolved_as_of = str(as_of if as_of is not None else result.get("asOf", "")).strip()
    if not structural:
        structural = "findings" if findings else "clean"

    static_gaps, case_gaps = _brief_gaps(result, gaps_for_kernel)

    lines: list[str] = []
    lines.append(f"# {name} — kernel brief")
    lines.append("")
    lines.append(f"- Kernel: `{kernel_id}` (version {version}, status {status})")
    lines.append(f"- Case: {resolved_case}")
    if topic:
        lines.append(f"- Topic: {topic}")
    lines.append(f"- As of: {resolved_as_of or '(not stated)'}")
    lines.append("")
    lines.append(
        "**One pass only.** This brief reports a single kernel's structural pass. It is not a "
        "composite verdict, score, or legitimacy finding; the suite reports kernels side by "
        "side and does not average them, and the gap register carries what this kernel cannot "
        "conclude."
    )
    lines.append("")

    lines.append("## Question")
    lines.append("")
    lines.append(question or "(not stated)")
    lines.append("")

    lines.append("## Scope and inputs")
    lines.append("")
    lines.append("- Input fields: " + (", ".join(f"`{field}`" for field in input_fields) or "(none)"))
    lines.append(
        "- Depends on: " + (", ".join(f"`{dep}`" for dep in depends_on) if depends_on else "none (standalone)")
    )
    if premises:
        lines.append("- Normative premises:")
        for premise in premises:
            lines.append(f"  - {premise}")
    else:
        lines.append("- Normative premises: none declared")
    lines.append("")

    lines.append("## Structural status")
    lines.append("")
    lines.append(f"- Structural status: `{structural}`")
    lines.append(f"- Findings: {len(findings)}")
    if structural == "clean":
        lines.append(
            "- A clean structural status means the kernel's declared formal checks raised no "
            "findings; it is not an ethical verdict or a finding of legitimacy."
        )
    lines.append("")

    lines.append("## Findings")
    lines.append("")
    if not findings:
        lines.append("None. The kernel reported no structural findings.")
    else:
        for finding in findings:
            kind = str(finding.get("kind", "?"))
            subject = str(finding.get("subject", ""))
            detail = str(finding.get("detail", ""))
            if subject:
                lines.append(f"- `{kind}` — subject `{subject}`: {detail}")
            else:
                lines.append(f"- `{kind}`: {detail}")
    lines.append("")

    lines.append("## Counts")
    lines.append("")
    if counts:
        for key, value in counts.items():
            lines.append(f"- `{key}`: {value}")
    else:
        lines.append("No counts reported.")
    lines.append("")

    lines.append("## Known gaps")
    lines.append("")
    if not static_gaps:
        lines.append("None declared for this kernel.")
    else:
        for gap in static_gaps:
            lines.extend(_brief_gap_block(gap, show_status=False))
    lines.append("")

    lines.append("## Case-specific gaps")
    lines.append("")
    if not case_gaps:
        lines.append("None for this kernel in this case.")
    else:
        lines.append(
            "These are items the kernel could not decide in this case (for De-Yi, test outcomes "
            "recorded as `Unknown`). They are open, not failures."
        )
        lines.append("")
        for gap in case_gaps:
            lines.extend(_brief_gap_block(gap, show_status=True))
    lines.append("")

    lines.append("## What this kernel cannot conclude")
    lines.append("")
    lines.append(
        "The kernel checks only its declared structural question over its input slice. The "
        "known gaps and case-specific gaps above mark what remains open; a clean structural "
        "status does not settle the underlying ethical question. This is one kernel's pass, "
        "not a composite verdict."
    )
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Output writing
# ---------------------------------------------------------------------------


def write_suite_outputs(
    settings: Settings,
    payload: AuditPayload | Mapping[str, Any],
    suite_result: Mapping[str, Any],
    manifest: Mapping[str, Any],
    out_dir: str | Path,
    *,
    case_label: Optional[str] = None,
    as_of: Optional[str] = None,
    write_briefs: bool = True,
) -> dict[str, Any]:
    """Write the suite output tree and return the written paths.

    Writes ``kernel_manifest.json``, one ``<kernel>.json`` per selected kernel,
    ``suite_result.json``, ``gap_register.json``, and (unless ``write_briefs`` is false)
    ``briefs/<kernel>.md``.  ``case_label`` defaults to the suite result's ``case``; if
    that is empty too, the payload topic is used so the gap register always names a case.
    Returns a mapping with ``out_dir``, ``kernel_manifest``, ``suite_result``,
    ``gap_register``, ``kernel_results`` (by kernel id), and ``briefs`` (by kernel id).
    """
    if not isinstance(suite_result, Mapping) or not isinstance(suite_result.get("kernels"), list):
        raise SuiteError("suite result must be an object with a 'kernels' list")
    raw_results = suite_result["kernels"]
    if not all(isinstance(item, Mapping) for item in raw_results):
        raise SuiteError("suite result 'kernels' entries must be objects")
    results: list[Mapping[str, Any]] = list(raw_results)

    payload_obj = _coerce_payload(payload)
    coord = _require_coordination(payload_obj)

    requested_case = case_label if case_label else suite_result.get("case", "")
    effective_case = str(requested_case or "").strip() or payload_obj.topic or "case"
    effective_as_of = str(
        as_of if as_of is not None else (suite_result.get("asOf") or coord.as_of or "")
    )

    gap_register = build_gap_register(
        payload_obj,
        results,
        manifest,
        case_label=effective_case,
        as_of=effective_as_of,
    )

    # Keep the written suite result and the gap register/briefs on the same case label.
    written_suite_result = copy.deepcopy(dict(suite_result))
    written_suite_result["case"] = effective_case

    directory = Path(out_dir)
    directory.mkdir(parents=True, exist_ok=True)

    manifest_file = directory / "kernel_manifest.json"
    write_json(manifest_file, dict(manifest))

    kernel_files: dict[str, str] = {}
    for result in results:
        kernel_id = str(result["kernel"])
        path = directory / f"{kernel_id}.json"
        write_json(path, dict(result))
        kernel_files[kernel_id] = str(path)

    suite_file = directory / "suite_result.json"
    write_json(suite_file, written_suite_result)

    gap_file = directory / "gap_register.json"
    write_json(gap_file, gap_register)

    brief_files: dict[str, str] = {}
    if write_briefs:
        briefs_dir = directory / "briefs"
        briefs_dir.mkdir(parents=True, exist_ok=True)
        for result in results:
            kernel_id = str(result["kernel"])
            gaps_for_kernel = [
                gap for gap in gap_register["gaps"] if gap["kernel"] == kernel_id
            ]
            brief = build_kernel_brief(
                result,
                gaps_for_kernel,
                case_label=effective_case,
                as_of=effective_as_of,
            )
            brief_path = briefs_dir / f"{kernel_id}.md"
            brief_path.write_text(brief, encoding="utf-8")
            brief_files[kernel_id] = str(brief_path)

    return {
        "out_dir": str(directory),
        "kernel_manifest": str(manifest_file),
        "kernel_results": kernel_files,
        "suite_result": str(suite_file),
        "gap_register": str(gap_file),
        "briefs": brief_files,
    }


__all__ = [
    "EXPECTED_KERNEL_IDS",
    "GENERATED_BY",
    "ManifestError",
    "SuiteError",
    "build_gap_register",
    "build_kernel_brief",
    "load_manifest",
    "manifest_path",
    "run_kernel",
    "run_suite",
    "select_kernel_ids",
    "slice_payload",
    "write_suite_outputs",
]
