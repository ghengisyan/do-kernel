from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

WORLDS = {"OneWorld", "TwoWorlds"}
POSTURES = {"Law", "Pattern"}

# Coordination-layer enums.  These names are the exact JSON values the Lean kernel
# accepts (see references/COORDINATION_SCHEMA.md); the parser does not alias them.
RESOLUTIONS = ("Resolved", "Unresolved", "Deferred", "Unknown")
PROMISE_STATUSES = ("Redeemed", "Partial", "Defaulted", "Issued", "Unknown")
DEYI_TEST_KINDS = (
    "FunctionalSubstitution",
    "UpwardAccountability",
    "Nesting",
    "Subsidiarity",
)
TEST_OUTCOMES = ("Pass", "Partial", "Fail", "Unknown")
FAILURE_MODES = (
    "FunctionalDrift",
    "AccountabilityDecoupling",
    "NestingInversion",
    "Calcification",
)
CORE_DEYI_TEST_KINDS = (
    "FunctionalSubstitution",
    "UpwardAccountability",
    "Nesting",
)


class PayloadValidationError(ValueError):
    pass


def _as_str(value: Any, *, default: str = "") -> str:
    if value is None:
        return default
    if isinstance(value, (dict, list)):
        raise PayloadValidationError("expected a string, got a JSON container")
    return str(value).strip()


def _as_int(value: Any, *, name: str) -> int:
    if isinstance(value, bool):
        raise PayloadValidationError(f"{name}: expected an integer, got a boolean")
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError as exc:
            raise PayloadValidationError(f"{name}: expected an integer") from exc
    raise PayloadValidationError(f"{name}: expected an integer")


def _as_bool(value: Any, *, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"true", "yes", "1"}:
            return True
        if lowered in {"false", "no", "0", ""}:
            return False
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    raise PayloadValidationError(f"expected a boolean, got {type(value).__name__}")


def _as_units(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value.strip()]
    if not isinstance(value, list):
        raise PayloadValidationError("units must be a list of strings")
    result: list[str] = []
    for item in value:
        if isinstance(item, dict):
            # Allow {"unit": "..."} style model output.
            item = item.get("unit", item.get("name", item.get("boundaryName", "")))
        if item is None:
            result.append("")
        elif isinstance(item, (dict, list)):
            raise PayloadValidationError("each unit must be a string")
        else:
            result.append(str(item).strip())
    return result


def _normalize_world(value: Any) -> str:
    text = _as_str(value).lower().replace("_", "").replace("-", "").replace(" ", "")
    if text in {"oneworld", "one", "1", "immanentonworld"}:
        return "OneWorld"
    if text in {"twoworlds", "twoworld", "two", "2", "transcendent"}:
        return "TwoWorlds"
    raise PayloadValidationError(f"world must be OneWorld or TwoWorlds, got {value!r}")


def _normalize_posture(value: Any) -> str:
    text = _as_str(value).lower()
    if text in {"law", "l", "absolute", "necessity"}:
        return "Law"
    if text in {"pattern", "p", "probabilistic", "revisable"}:
        return "Pattern"
    raise PayloadValidationError(f"posture must be Law or Pattern, got {value!r}")


@dataclass
class Claim:
    id: str
    actor: str
    text: str
    world: str
    posture: str
    confidence: int
    units: list[str] = field(default_factory=list)
    source_id: Optional[str] = None
    quote: Optional[str] = None
    quote_translation: Optional[str] = None

    def to_dict(self, *, evidence: bool = True) -> dict[str, Any]:
        data: dict[str, Any] = {
            "id": self.id,
            "actor": self.actor,
            "text": self.text,
            "world": self.world,
            "posture": self.posture,
            "confidence": self.confidence,
            "units": list(self.units),
        }
        if evidence:
            if self.source_id is not None:
                data["sourceId"] = self.source_id
            if self.quote is not None:
                data["quote"] = self.quote
            if self.quote_translation is not None:
                data["quoteTranslation"] = self.quote_translation
        return data

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict(evidence=False)


@dataclass
class InferenceStep:
    premise_id: str
    conclusion_id: str
    connective: str
    is_explicit_weave: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "premiseId": self.premise_id,
            "conclusionId": self.conclusion_id,
            "connective": self.connective,
            "isExplicitWeave": self.is_explicit_weave,
        }


@dataclass
class WelfarePosition:
    position_name: str
    declared_promise: str
    actual_mechanism: str
    upside_capturer: str
    loss_absorber: str
    has_funded_underwriter: bool
    source_id: Optional[str] = None
    quote: Optional[str] = None
    quote_translation: Optional[str] = None

    def to_dict(self, *, evidence: bool = True) -> dict[str, Any]:
        data: dict[str, Any] = {
            "positionName": self.position_name,
            "declaredPromise": self.declared_promise,
            "actual1PMechanism": self.actual_mechanism,
            "upsideCapturer": self.upside_capturer,
            "lossAbsorber": self.loss_absorber,
            "hasFundedUnderwriter": self.has_funded_underwriter,
        }
        if evidence:
            if self.source_id is not None:
                data["sourceId"] = self.source_id
            if self.quote is not None:
                data["quote"] = self.quote
            if self.quote_translation is not None:
                data["quoteTranslation"] = self.quote_translation
        return data

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict(evidence=False)


@dataclass
class Holon:
    """One holon in the coordination layer's (asserted, non-fixed) holarchy."""

    id: str
    name: str
    kind: str
    coordination_function: str
    basis: str
    constituents: list[str] = field(default_factory=list)
    evidence_refs: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "kind": self.kind,
            "coordinationFunction": self.coordination_function,
            "constituents": list(self.constituents),
            "basis": self.basis,
            "evidenceRefs": list(self.evidence_refs),
        }

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict()


@dataclass
class Contradiction:
    """A contradiction between claims and the buyer of last resort that closes it."""

    id: str
    description: str
    claim_ids: list[str]
    level_holon_id: str
    resolution: str
    buyer_of_last_resort_holon_id: str = ""
    resolution_basis: str = ""
    buyer_performance: str = "Unknown"
    self_audit_mechanism: str = ""
    evidence_refs: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "description": self.description,
            "claimIds": list(self.claim_ids),
            "levelHolonId": self.level_holon_id,
            "buyerOfLastResortHolonId": self.buyer_of_last_resort_holon_id,
            "resolution": self.resolution,
            "resolutionBasis": self.resolution_basis,
            "buyerPerformance": self.buyer_performance,
            "selfAuditMechanism": self.self_audit_mechanism,
            "evidenceRefs": list(self.evidence_refs),
        }

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict()


@dataclass
class CoordinationPromise:
    """One entry in the coordination promise/redemption ledger."""

    id: str
    issuer_holon_id: str
    beneficiary_holon_id: str
    promise: str
    unit: str
    horizon: str
    redemption_condition: str
    basis: str
    status: str
    shortfall: str = ""
    outcome_basis: str = ""
    residual_bearer_holon_id: str = ""
    buyer_of_last_resort_holon_id: str = ""
    evidence_refs: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "issuerHolonId": self.issuer_holon_id,
            "beneficiaryHolonId": self.beneficiary_holon_id,
            "promise": self.promise,
            "unit": self.unit,
            "horizon": self.horizon,
            "redemptionCondition": self.redemption_condition,
            "basis": self.basis,
            "status": self.status,
            "shortfall": self.shortfall,
            "outcomeBasis": self.outcome_basis,
            "residualBearerHolonId": self.residual_bearer_holon_id,
            "buyerOfLastResortHolonId": self.buyer_of_last_resort_holon_id,
            "evidenceRefs": list(self.evidence_refs),
        }

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict()


@dataclass
class DeYiTest:
    """One De-Yi test outcome for a holon."""

    kind: str
    outcome: str
    basis: str = ""
    counterfactual: str = ""
    indicators: list[str] = field(default_factory=list)
    evidence_refs: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "outcome": self.outcome,
            "basis": self.basis,
            "counterfactual": self.counterfactual,
            "indicators": list(self.indicators),
            "evidenceRefs": list(self.evidence_refs),
        }

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict()


@dataclass
class DeYiAssessment:
    """The De-Yi assessment for one holon: tests, failure modes, and notes."""

    holon_id: str
    tests: list[DeYiTest] = field(default_factory=list)
    failure_modes: list[str] = field(default_factory=list)
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "holonId": self.holon_id,
            "tests": [test.to_dict() for test in self.tests],
            "failureModes": list(self.failure_modes),
            "notes": self.notes,
        }

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict()


@dataclass
class CoordinationData:
    """The optional coordination layer of an AuditPayload."""

    as_of: str = ""
    holons: list[Holon] = field(default_factory=list)
    contradictions: list[Contradiction] = field(default_factory=list)
    promises: list[CoordinationPromise] = field(default_factory=list)
    deyi: list[DeYiAssessment] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "asOf": self.as_of,
            "holons": [holon.to_dict() for holon in self.holons],
            "contradictions": [item.to_dict() for item in self.contradictions],
            "promises": [item.to_dict() for item in self.promises],
            "deyi": [item.to_dict() for item in self.deyi],
        }

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict()


@dataclass
class AuditPayload:
    topic: str
    claims: list[Claim]
    steps: list[InferenceStep]
    positions: list[WelfarePosition]
    coordination: Optional[CoordinationData] = None

    def to_dict(self, *, evidence: bool = True) -> dict[str, Any]:
        data: dict[str, Any] = {
            "topic": self.topic,
            "claims": [c.to_dict(evidence=evidence) for c in self.claims],
            "steps": [s.to_dict() for s in self.steps],
            "positions": [p.to_dict(evidence=evidence) for p in self.positions],
        }
        if self.coordination is not None:
            data["coordination"] = self.coordination.to_dict()
        return data

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict(evidence=False)


def _coord_object(value: Any, *, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise PayloadValidationError(f"{path} must be an object")
    return value


def _coord_key(obj: dict[str, Any], key: str, *, path: str) -> Any:
    if key not in obj:
        raise PayloadValidationError(f"{path}.{key} is required")
    return obj[key]


def _coord_str(obj: dict[str, Any], key: str, *, path: str) -> str:
    value = _coord_key(obj, key, path=path)
    if not isinstance(value, str):
        raise PayloadValidationError(f"{path}.{key} must be a string")
    return value.strip()


def _coord_enum(
    obj: dict[str, Any], key: str, *, path: str, allowed: tuple[str, ...]
) -> str:
    value = _coord_str(obj, key, path=path)
    if value not in allowed:
        raise PayloadValidationError(
            f"{path}.{key} must be one of {', '.join(allowed)}; got {value!r}"
        )
    return value


def _coord_str_list(obj: dict[str, Any], key: str, *, path: str) -> list[str]:
    value = _coord_key(obj, key, path=path)
    if not isinstance(value, list):
        raise PayloadValidationError(f"{path}.{key} must be a list of strings")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str):
            raise PayloadValidationError(f"{path}.{key}[{index}] must be a string")
        result.append(item.strip())
    return result


def parse_coordination(data: Any, *, path: str = "coordination") -> CoordinationData:
    """Validate and normalize the optional coordination layer.

    Only the schema shape is enforced here: every field documented in
    ``references/COORDINATION_SCHEMA.md`` must be present with the right JSON type and
    enum values.  Blank fields, duplicate ids, dangling references, unsupported
    statuses/verdicts, missing core tests, and inconsistent failure modes are formal
    findings for the Lean ``coord`` audit, not schema errors.
    """
    obj = _coord_object(data, path=path)
    as_of = _coord_str(obj, "asOf", path=path)

    holons: list[Holon] = []
    raw_holons = _coord_key(obj, "holons", path=path)
    if not isinstance(raw_holons, list):
        raise PayloadValidationError(f"{path}.holons must be a list")
    for index, item in enumerate(raw_holons):
        item_path = f"{path}.holons[{index}]"
        h = _coord_object(item, path=item_path)
        holons.append(
            Holon(
                id=_coord_str(h, "id", path=item_path),
                name=_coord_str(h, "name", path=item_path),
                kind=_coord_str(h, "kind", path=item_path),
                coordination_function=_coord_str(h, "coordinationFunction", path=item_path),
                basis=_coord_str(h, "basis", path=item_path),
                constituents=_coord_str_list(h, "constituents", path=item_path),
                evidence_refs=_coord_str_list(h, "evidenceRefs", path=item_path),
            )
        )

    contradictions: list[Contradiction] = []
    raw_contradictions = _coord_key(obj, "contradictions", path=path)
    if not isinstance(raw_contradictions, list):
        raise PayloadValidationError(f"{path}.contradictions must be a list")
    for index, item in enumerate(raw_contradictions):
        item_path = f"{path}.contradictions[{index}]"
        c = _coord_object(item, path=item_path)
        contradictions.append(
            Contradiction(
                id=_coord_str(c, "id", path=item_path),
                description=_coord_str(c, "description", path=item_path),
                claim_ids=_coord_str_list(c, "claimIds", path=item_path),
                level_holon_id=_coord_str(c, "levelHolonId", path=item_path),
                buyer_of_last_resort_holon_id=_coord_str(
                    c, "buyerOfLastResortHolonId", path=item_path
                ),
                resolution=_coord_enum(
                    c, "resolution", path=item_path, allowed=RESOLUTIONS
                ),
                resolution_basis=_coord_str(c, "resolutionBasis", path=item_path),
                buyer_performance=_coord_enum(
                    c, "buyerPerformance", path=item_path, allowed=TEST_OUTCOMES
                ),
                self_audit_mechanism=_coord_str(c, "selfAuditMechanism", path=item_path),
                evidence_refs=_coord_str_list(c, "evidenceRefs", path=item_path),
            )
        )

    promises: list[CoordinationPromise] = []
    raw_promises = _coord_key(obj, "promises", path=path)
    if not isinstance(raw_promises, list):
        raise PayloadValidationError(f"{path}.promises must be a list")
    for index, item in enumerate(raw_promises):
        item_path = f"{path}.promises[{index}]"
        p = _coord_object(item, path=item_path)
        promises.append(
            CoordinationPromise(
                id=_coord_str(p, "id", path=item_path),
                issuer_holon_id=_coord_str(p, "issuerHolonId", path=item_path),
                beneficiary_holon_id=_coord_str(p, "beneficiaryHolonId", path=item_path),
                promise=_coord_str(p, "promise", path=item_path),
                unit=_coord_str(p, "unit", path=item_path),
                horizon=_coord_str(p, "horizon", path=item_path),
                redemption_condition=_coord_str(
                    p, "redemptionCondition", path=item_path
                ),
                basis=_coord_str(p, "basis", path=item_path),
                status=_coord_enum(
                    p, "status", path=item_path, allowed=PROMISE_STATUSES
                ),
                shortfall=_coord_str(p, "shortfall", path=item_path),
                outcome_basis=_coord_str(p, "outcomeBasis", path=item_path),
                residual_bearer_holon_id=_coord_str(
                    p, "residualBearerHolonId", path=item_path
                ),
                buyer_of_last_resort_holon_id=_coord_str(
                    p, "buyerOfLastResortHolonId", path=item_path
                ),
                evidence_refs=_coord_str_list(p, "evidenceRefs", path=item_path),
            )
        )

    deyi: list[DeYiAssessment] = []
    raw_deyi = _coord_key(obj, "deyi", path=path)
    if not isinstance(raw_deyi, list):
        raise PayloadValidationError(f"{path}.deyi must be a list")
    for index, item in enumerate(raw_deyi):
        item_path = f"{path}.deyi[{index}]"
        a = _coord_object(item, path=item_path)
        tests: list[DeYiTest] = []
        raw_tests = _coord_key(a, "tests", path=item_path)
        if not isinstance(raw_tests, list):
            raise PayloadValidationError(f"{item_path}.tests must be a list")
        for test_index, test_item in enumerate(raw_tests):
            test_path = f"{item_path}.tests[{test_index}]"
            t = _coord_object(test_item, path=test_path)
            tests.append(
                DeYiTest(
                    kind=_coord_enum(
                        t, "kind", path=test_path, allowed=DEYI_TEST_KINDS
                    ),
                    outcome=_coord_enum(
                        t, "outcome", path=test_path, allowed=TEST_OUTCOMES
                    ),
                    basis=_coord_str(t, "basis", path=test_path),
                    counterfactual=_coord_str(t, "counterfactual", path=test_path),
                    indicators=_coord_str_list(t, "indicators", path=test_path),
                    evidence_refs=_coord_str_list(t, "evidenceRefs", path=test_path),
                )
            )
        failure_modes: list[str] = []
        raw_modes = _coord_key(a, "failureModes", path=item_path)
        if not isinstance(raw_modes, list):
            raise PayloadValidationError(f"{item_path}.failureModes must be a list")
        for mode_index, mode in enumerate(raw_modes):
            if not isinstance(mode, str):
                raise PayloadValidationError(
                    f"{item_path}.failureModes[{mode_index}] must be a string"
                )
            stripped = mode.strip()
            if stripped not in FAILURE_MODES:
                raise PayloadValidationError(
                    f"{item_path}.failureModes[{mode_index}] must be one of "
                    f"{', '.join(FAILURE_MODES)}; got {stripped!r}"
                )
            failure_modes.append(stripped)
        deyi.append(
            DeYiAssessment(
                holon_id=_coord_str(a, "holonId", path=item_path),
                tests=tests,
                failure_modes=failure_modes,
                notes=_coord_str(a, "notes", path=item_path),
            )
        )

    return CoordinationData(
        as_of=as_of,
        holons=holons,
        contradictions=contradictions,
        promises=promises,
        deyi=deyi,
    )


def parse_payload(data: Any) -> AuditPayload:
    """Validate and normalize the JSON returned by an extraction model.

    Empty units and missing step references are intentionally left intact: those
    are formal findings for the Lean kernel, not schema errors.  The optional
    ``coordination`` object is validated for schema shape (required keys, JSON
    types, and enum values); blank fields, duplicate ids, dangling references,
    unsupported statuses/verdicts, missing core tests, and inconsistent failure
    modes are left for the Lean ``coord`` audit.
    """
    if not isinstance(data, dict):
        raise PayloadValidationError("payload must be a JSON object")

    topic = _as_str(data.get("topic"), default="").strip()
    if not topic:
        raise PayloadValidationError("topic must be a non-empty string")

    raw_claims = data.get("claims")
    if not isinstance(raw_claims, list) or not raw_claims:
        raise PayloadValidationError("claims must be a non-empty list")
    raw_steps = data.get("steps", [])
    if raw_steps is None:
        raw_steps = []
    if not isinstance(raw_steps, list):
        raise PayloadValidationError("steps must be a list")
    raw_positions = data.get("positions")
    if not isinstance(raw_positions, list) or not raw_positions:
        raise PayloadValidationError("positions must be a non-empty list")

    claims: list[Claim] = []
    seen_ids: set[str] = set()
    for index, item in enumerate(raw_claims):
        if not isinstance(item, dict):
            raise PayloadValidationError(f"claims[{index}] must be an object")
        claim_id = _as_str(item.get("id"))
        if not claim_id:
            raise PayloadValidationError(f"claims[{index}].id must be non-empty")
        if claim_id in seen_ids:
            raise PayloadValidationError(f"duplicate claim id {claim_id!r}")
        seen_ids.add(claim_id)
        actor = _as_str(item.get("actor"))
        text = _as_str(item.get("text"))
        if not actor:
            raise PayloadValidationError(f"claims[{index}].actor must be non-empty")
        if not text:
            raise PayloadValidationError(f"claims[{index}].text must be non-empty")
        confidence = _as_int(item.get("confidence", 0), name=f"claims[{index}].confidence")
        if confidence < 0 or confidence > 100:
            raise PayloadValidationError(f"claims[{index}].confidence must be 0..100")
        source_id = item.get("sourceId", item.get("source_id"))
        quote = item.get("quote", item.get("evidence_quote"))
        quote_translation = item.get("quoteTranslation", item.get("quote_translation"))
        claims.append(
            Claim(
                id=claim_id,
                actor=actor,
                text=text,
                world=_normalize_world(item.get("world")),
                posture=_normalize_posture(item.get("posture")),
                confidence=confidence,
                units=_as_units(item.get("units")),
                source_id=_as_str(source_id).strip() or None,
                quote=_as_str(quote).strip() or None,
                quote_translation=_as_str(quote_translation).strip() or None,
            )
        )

    steps: list[InferenceStep] = []
    for index, item in enumerate(raw_steps):
        if not isinstance(item, dict):
            raise PayloadValidationError(f"steps[{index}] must be an object")
        steps.append(
            InferenceStep(
                premise_id=_as_str(item.get("premiseId", item.get("premise_id"))),
                conclusion_id=_as_str(item.get("conclusionId", item.get("conclusion_id"))),
                connective=_as_str(item.get("connective")),
                is_explicit_weave=_as_bool(item.get("isExplicitWeave", item.get("is_explicit_weave"))),
            )
        )

    positions: list[WelfarePosition] = []
    for index, item in enumerate(raw_positions):
        if not isinstance(item, dict):
            raise PayloadValidationError(f"positions[{index}] must be an object")
        position_name = _as_str(item.get("positionName", item.get("position_name")))
        if not position_name:
            raise PayloadValidationError(f"positions[{index}].positionName must be non-empty")
        source_id = item.get("sourceId", item.get("source_id"))
        quote = item.get("quote", item.get("evidence_quote"))
        quote_translation = item.get("quoteTranslation", item.get("quote_translation"))
        positions.append(
            WelfarePosition(
                position_name=position_name,
                declared_promise=_as_str(item.get("declaredPromise", item.get("declared_promise"))),
                actual_mechanism=_as_str(
                    item.get("actual1PMechanism", item.get("actual1pmechanism", item.get("actual_mechanism")))
                ),
                upside_capturer=_as_str(item.get("upsideCapturer", item.get("upside_capturer"))),
                loss_absorber=_as_str(item.get("lossAbsorber", item.get("loss_absorber"))),
                has_funded_underwriter=_as_bool(
                    item.get("hasFundedUnderwriter", item.get("has_funded_underwriter"))
                ),
                source_id=_as_str(source_id).strip() or None,
                quote=_as_str(quote).strip() or None,
                quote_translation=_as_str(quote_translation).strip() or None,
            )
        )

    coordination: Optional[CoordinationData] = None
    raw_coordination = data.get("coordination")
    if raw_coordination is not None:
        coordination = parse_coordination(raw_coordination)

    return AuditPayload(
        topic=topic,
        claims=claims,
        steps=steps,
        positions=positions,
        coordination=coordination,
    )


def violation_kind(violation: dict[str, Any]) -> str:
    return str(violation.get("kind", ""))


def violation_label(violation: dict[str, Any]) -> str:
    kind = violation_kind(violation)
    if kind == "StrippedUnits":
        return f"StrippedUnits({violation.get('claimId', '?')})"
    if kind == "LawInflatedAs1P":
        return f"LawInflatedAs1P({violation.get('claimId', '?')})"
    if kind == "UnmarkedBoxShift":
        source = violation.get("premiseId", violation.get("fromId", "?"))
        target = violation.get("conclusionId", violation.get("toId", "?"))
        return f"UnmarkedBoxShift({source}→{target})"
    if kind == "UnfundedLiability":
        return f"UnfundedLiability({violation.get('positionName', violation.get('position', '?'))})"
    if kind == "BrokenReference":
        return f"BrokenReference(step {violation.get('stepIndex', '?')})"
    return kind or "UnknownViolation"


def violation_context(violation: dict[str, Any]) -> dict[str, Any]:
    return dict(violation)
