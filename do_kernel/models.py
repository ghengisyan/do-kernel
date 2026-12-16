from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

WORLDS = {"OneWorld", "TwoWorlds"}
POSTURES = {"Law", "Pattern"}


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
class AuditPayload:
    topic: str
    claims: list[Claim]
    steps: list[InferenceStep]
    positions: list[WelfarePosition]

    def to_dict(self, *, evidence: bool = True) -> dict[str, Any]:
        return {
            "topic": self.topic,
            "claims": [c.to_dict(evidence=evidence) for c in self.claims],
            "steps": [s.to_dict() for s in self.steps],
            "positions": [p.to_dict(evidence=evidence) for p in self.positions],
        }

    def to_lean_dict(self) -> dict[str, Any]:
        return self.to_dict(evidence=False)


def parse_payload(data: Any) -> AuditPayload:
    """Validate and normalize the JSON returned by an extraction model.

    Empty units and missing step references are intentionally left intact: those
    are formal findings for the Lean kernel, not schema errors.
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

    return AuditPayload(topic=topic, claims=claims, steps=steps, positions=positions)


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
