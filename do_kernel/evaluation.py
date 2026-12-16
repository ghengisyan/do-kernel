from __future__ import annotations

from typing import Any

from .models import AuditPayload
from .util import normalize_ws, text_similarity


def _claim_text(claim: dict[str, Any]) -> str:
    return f"{claim.get('actor', '')} {claim.get('text', '')}"


def _match_lists(
    pred_items: list[dict[str, Any]],
    gold_items: list[dict[str, Any]],
    *,
    text_of,
    threshold: float = 0.45,
) -> tuple[list[tuple[int, int, float]], list[int], list[int]]:
    pairs: list[tuple[float, int, int]] = []
    for pi, pred in enumerate(pred_items):
        for gi, gold in enumerate(gold_items):
            score = text_similarity(text_of(pred), text_of(gold))
            if score >= threshold:
                pairs.append((score, pi, gi))
    pairs.sort(reverse=True)
    used_p: set[int] = set()
    used_g: set[int] = set()
    matches: list[tuple[int, int, float]] = []
    for score, pi, gi in pairs:
        if pi in used_p or gi in used_g:
            continue
        used_p.add(pi)
        used_g.add(gi)
        matches.append((pi, gi, score))
    unmatched_p = [i for i in range(len(pred_items)) if i not in used_p]
    unmatched_g = [i for i in range(len(gold_items)) if i not in used_g]
    return matches, unmatched_p, unmatched_g


def _f1(tp: int, fp: int, fn: int) -> float:
    if tp == 0 and fp == 0 and fn == 0:
        return 1.0
    if tp == 0:
        return 0.0
    return 2 * tp / (2 * tp + fp + fn)


def _norm_field(value: Any) -> str:
    return normalize_ws(str(value or "")).casefold()


def compare_payloads(pred: AuditPayload, gold: AuditPayload) -> dict[str, Any]:
    pred_dict = pred.to_dict(evidence=False)
    gold_dict = gold.to_dict(evidence=False)
    p_claims = pred_dict["claims"]
    g_claims = gold_dict["claims"]
    claim_matches, unmatched_p, unmatched_g = _match_lists(p_claims, g_claims, text_of=_claim_text)
    n_match = len(claim_matches)
    claim_precision = n_match / len(p_claims) if p_claims else 1.0
    claim_recall = n_match / len(g_claims) if g_claims else 1.0
    claim_f1 = _f1(n_match, len(p_claims) - n_match, len(g_claims) - n_match)

    label_hits = 0
    confidence_abs_error = 0.0
    unit_scores: list[float] = []
    pred_id_to_gold: dict[str, str] = {}
    for pi, gi, _score in claim_matches:
        p = p_claims[pi]
        g = g_claims[gi]
        if p.get("world") == g.get("world") and p.get("posture") == g.get("posture"):
            label_hits += 1
        try:
            confidence_abs_error += abs(int(p.get("confidence", 0)) - int(g.get("confidence", 0)))
        except (TypeError, ValueError):
            pass
        punits = {_norm_field(u) for u in p.get("units", []) if _norm_field(u)}
        gunits = {_norm_field(u) for u in g.get("units", []) if _norm_field(u)}
        unit_scores.append(1.0 if punits == gunits else (len(punits & gunits) / len(punits | gunits) if (punits or gunits) else 1.0))
        pred_id_to_gold[str(p.get("id"))] = str(g.get("id"))
    label_accuracy = label_hits / n_match if n_match else 0.0
    units_score = sum(unit_scores) / len(unit_scores) if unit_scores else (1.0 if not p_claims else 0.0)

    # Steps: compare the claim-level link (after mapping matched claim IDs), then attributes.
    def step_key_from_gold(step: dict[str, Any]) -> tuple[str, str]:
        return (str(step.get("premiseId")), str(step.get("conclusionId")))

    def step_key_from_pred(step: dict[str, Any]) -> tuple[str, str]:
        return (
            pred_id_to_gold.get(str(step.get("premiseId")), "?" + str(step.get("premiseId"))),
            pred_id_to_gold.get(str(step.get("conclusionId")), "?" + str(step.get("conclusionId"))),
        )

    p_steps = pred_dict["steps"]
    g_steps = gold_dict["steps"]
    gold_step_map = {step_key_from_gold(s): s for s in g_steps}
    matched_steps = 0
    step_attr_hits = 0
    for pstep in p_steps:
        key = step_key_from_pred(pstep)
        gstep = gold_step_map.get(key)
        if gstep is None:
            continue
        matched_steps += 1
        if (
            _norm_field(pstep.get("connective")) == _norm_field(gstep.get("connective"))
            and bool(pstep.get("isExplicitWeave")) == bool(gstep.get("isExplicitWeave"))
        ):
            step_attr_hits += 1
    step_f1 = _f1(matched_steps, len(p_steps) - matched_steps, len(g_steps) - matched_steps)
    step_attr_accuracy = step_attr_hits / matched_steps if matched_steps else 1.0

    # Positions: match on the position name plus declared promise.
    def position_text(item: dict[str, Any]) -> str:
        return f"{item.get('positionName', '')} {item.get('declaredPromise', '')}"

    p_positions = pred_dict["positions"]
    g_positions = gold_dict["positions"]
    pos_matches, pos_unmatched_p, pos_unmatched_g = _match_lists(
        p_positions, g_positions, text_of=position_text
    )
    funded_hits = 0
    underwriter_hits = 0
    for pi, gi, _score in pos_matches:
        p = p_positions[pi]
        g = g_positions[gi]
        if bool(p.get("hasFundedUnderwriter")) == bool(g.get("hasFundedUnderwriter")):
            funded_hits += 1
        if (
            _norm_field(p.get("upsideCapturer")) == _norm_field(g.get("upsideCapturer"))
            and _norm_field(p.get("lossAbsorber")) == _norm_field(g.get("lossAbsorber"))
        ):
            underwriter_hits += 1
    position_f1 = _f1(
        len(pos_matches), len(p_positions) - len(pos_matches), len(g_positions) - len(pos_matches)
    )
    funded_accuracy = funded_hits / len(pos_matches) if pos_matches else 0.0
    underwriter_accuracy = underwriter_hits / len(pos_matches) if pos_matches else 0.0

    components = {
        "claim_f1": claim_f1,
        "label_accuracy": label_accuracy,
        "unit_similarity": units_score,
        "position_f1": position_f1,
        "funded_accuracy": funded_accuracy,
        "underwriter_accuracy": underwriter_accuracy,
    }
    if p_steps or g_steps:
        components["step_f1"] = step_f1
        components["step_attribute_accuracy"] = step_attr_accuracy
    score = sum(components.values()) / len(components) if components else 0.0
    return {
        "score": round(score, 4),
        "metrics": {key: round(value, 4) for key, value in components.items()},
        "counts": {
            "pred_claims": len(p_claims),
            "gold_claims": len(g_claims),
            "matched_claims": n_match,
            "pred_steps": len(p_steps),
            "gold_steps": len(g_steps),
            "matched_steps": matched_steps,
            "pred_positions": len(p_positions),
            "gold_positions": len(g_positions),
            "matched_positions": len(pos_matches),
        },
        "confidence_mae": round(confidence_abs_error / n_match, 2) if n_match else None,
        "unmatched_pred_claim_ids": [p_claims[i].get("id") for i in unmatched_p],
        "unmatched_gold_claim_ids": [g_claims[i].get("id") for i in unmatched_g],
    }
