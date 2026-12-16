"""Deterministic assembly of the internal report brief.

The public report is written from a brief, not from the raw audit ledger alone. The
brief brings together four things the writer needs in one place:

* the core audit (claims, positions, violations) and the source map;
* the optional coordination layer (holons, contradictions / buyer of last resort,
  promises, De-Yi tests) and its audit findings;
* a derived role map so the buyer of last resort, loss absorber, residual bearer, and
  funded underwriter are not conflated;
* an explicit list of Unknowns, gaps, and limits.

This module is pure Python and deterministic: it never calls an LLM, never reads the
clock, and never invents a field. Missing evidence is rendered as ``Unknown`` / "none
named" and listed in the Unknowns section. Headings, tables, and internal IDs are fine
here because the brief is an internal working document; the public writer renders it as
prose and the report validator rejects audit-structure leakage.

Public entry point::

    build_report_brief(*, payload, core_report, coord_report, sources) -> str

``payload`` may be a plain dict (including an optional top-level ``coordination`` key) or
an ``AuditPayload``-like object. ``core_report`` is the JSON report returned by the core
Lean audit; ``coord_report`` is the JSON report returned by the coordination audit; either
may be ``None``. ``sources`` may be ``FetchedSource`` objects or source records/dicts with
``source_id``, ``role``, ``title``, and a URL (``final_uri``/``uri``/``url``).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field, is_dataclass
from typing import Any, Mapping, Optional, Sequence

CORE_TEST_KINDS = ("FunctionalSubstitution", "UpwardAccountability", "Nesting")
OPTIONAL_TEST_KINDS = ("Subsidiarity",)
TEST_KINDS = CORE_TEST_KINDS + OPTIONAL_TEST_KINDS

FAILURE_MODE_TESTS = {
    "FunctionalDrift": "FunctionalSubstitution",
    "AccountabilityDecoupling": "UpwardAccountability",
    "NestingInversion": "Nesting",
    "Calcification": "Subsidiarity",
}

PROMISE_STATUSES = ("Redeemed", "Partial", "Defaulted", "Issued", "Unknown")

GENERIC_LIMITS = (
    "The kernel checks structure, not truth. This brief assembles the audit's findings; "
    "it does not independently verify the sources, quote fidelity, or the extraction's "
    "interpretation.",
    "No De score, legitimacy score, or macro-organism health score is computed. Do not "
    "present a verdict on whether an institution is legitimate.",
    "A price, valuation, margin, or fee is a claim or forecast about future coordination, "
    "not delivered coordination or coordination surplus.",
    "A buyer of last resort is not automatically a loss absorber, residual bearer, or "
    "funded underwriter; an announced backstop or an intention is not an enforceable "
    "mechanism.",
    "Coverage is limited to the source map; no claim is made about events absent from the "
    "sources.",
)

WRITER_CAUTIONS = (
    "Do not turn Unknown into failure, and do not infer default from silence: absence of "
    "evidence of redemption is not evidence of default.",
    "Do not claim a bond, liability rule, review, self-audit, or mechanism exists unless "
    "the brief says the record shows it. \"None stated in the record\" does not mean "
    "\"none exists.\"",
    "Do not assign a buyer of last resort, residual bearer, or loss absorber that the "
    "brief leaves unnamed. Do not treat the roles as synonyms.",
    "Do not assert unsupported universal negatives (\"no one\", \"neither side\", \"every "
    "institution\", \"the public\"); scope the claim to what the record shows.",
    "Do not use internal IDs (C4, T7, H0, X0, P0), the brief's headings, or the audit's "
    "process vocabulary in the public report. Proper framework names may be used sparingly "
    "where they clarify, never as a glossary or checklist.",
)


@dataclass
class _BriefContext:
    topic: str
    as_of: str
    payload: dict[str, Any]
    core_report: dict[str, Any]
    coord_report: dict[str, Any]
    coordination: dict[str, Any]
    coordination_present: bool
    coordination_valid: bool
    holons: list[dict[str, Any]]
    contradictions: list[dict[str, Any]]
    promises: list[dict[str, Any]]
    deyi: list[dict[str, Any]]
    claims: list[dict[str, Any]]
    positions: list[dict[str, Any]]
    sources: list[dict[str, Any]]
    holons_by_id: dict[str, dict[str, Any]] = field(default_factory=dict)
    claim_ids: set[str] = field(default_factory=set)
    source_ids: set[str] = field(default_factory=set)
    unknowns: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Normalization helpers
# ---------------------------------------------------------------------------


def _as_mapping(value: Any) -> dict[str, Any]:
    if isinstance(value, Mapping):
        return dict(value)
    if value is None:
        return {}
    to_dict = getattr(value, "to_dict", None)
    if callable(to_dict):
        try:
            data = to_dict(evidence=True)
        except TypeError:
            data = to_dict()
        if isinstance(data, Mapping):
            return dict(data)
    if is_dataclass(value) and not isinstance(value, type):
        data = asdict(value)
        if isinstance(data, Mapping):
            return dict(data)
    return {}


def _as_list(value: Any) -> list[Any]:
    if isinstance(value, (list, tuple)):
        return list(value)
    return []


def _text(entry: Mapping[str, Any], key: str, default: str = "") -> str:
    value = entry.get(key, default)
    if value is None:
        return default
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (list, tuple)):
        return "; ".join(str(item).strip() for item in value if str(item).strip())
    if isinstance(value, Mapping):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value).strip()


def _str_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        text = value.strip()
        return [text] if text else []
    if isinstance(value, (list, tuple)):
        result: list[str] = []
        for item in value:
            if isinstance(item, Mapping):
                item = item.get("ref", item.get("id", item.get("sourceId", "")))
            if item is None:
                continue
            text = str(item).strip()
            if text:
                result.append(text)
        return result
    text = str(value).strip()
    return [text] if text else []


def _pick(item: Any, *names: str) -> str:
    if isinstance(item, Mapping):
        for name in names:
            value = item.get(name)
            if value is not None and str(value).strip():
                return str(value).strip()
        return ""
    for name in names:
        value = getattr(item, name, None)
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""


def _md_cell(value: Any) -> str:
    text = "" if value is None else str(value)
    text = " ".join(text.split())
    return text.replace("|", "\\|") or "—"


def _bool_field(entry: Mapping[str, Any], key: str) -> Optional[bool]:
    if key not in entry or entry.get(key) is None:
        return None
    value = entry.get(key)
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
    return None


def _holon_label(holon_id: str, holons_by_id: Mapping[str, Mapping[str, Any]]) -> str:
    if not holon_id:
        return "none named"
    holon = holons_by_id.get(holon_id)
    if holon is None:
        return f"{holon_id} (not in holon map)"
    name = _text(holon, "name") or "(unnamed)"
    return f"{holon_id} — {name}"


def _refs_text(refs: Sequence[str], empty: str = "none supplied") -> str:
    return ", ".join(refs) if refs else empty


def _source_rows(sources: Sequence[Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for index, item in enumerate(sources or []):
        source_id = _pick(item, "source_id", "sourceId", "id")
        label = _pick(item, "label")
        title = _pick(item, "title")
        url = _pick(item, "final_uri", "uri", "url", "link")
        role = _pick(item, "role") or "source"
        if not source_id:
            source_id = label or f"link-{index + 1}"
        content_present = False
        content_empty = False
        chars: Optional[int] = None
        if isinstance(item, Mapping):
            if "chars" in item and item.get("chars") is not None:
                try:
                    chars = int(item["chars"])
                except (TypeError, ValueError):
                    chars = None
            if "content" in item:
                content_present = True
                content = item.get("content")
                if chars is None:
                    chars = len(str(content or ""))
                content_empty = not str(content or "").strip()
        else:
            if hasattr(item, "content"):
                content_present = True
                content = getattr(item, "content", "")
                if chars is None:
                    chars = len(str(content or ""))
                content_empty = not str(content or "").strip()
            raw_chars = getattr(item, "chars", None)
            if chars is None and raw_chars is not None:
                try:
                    chars = int(raw_chars)
                except (TypeError, ValueError):
                    chars = None
        rows.append(
            {
                "id": source_id,
                "role": role,
                "title": title or label or "(untitled)",
                "url": url,
                "chars": chars,
                "content_present": content_present,
                "content_empty": content_empty,
            }
        )
    return rows


def _coordination_from_payload(payload: Any) -> tuple[dict[str, Any], bool, bool]:
    """Return (coordination mapping, present?, valid?).

    ``AuditPayload`` objects may carry ``coordination`` as an attribute even when their
    ``to_dict`` does not include it, so check both.
    """
    raw: Any = None
    if isinstance(payload, Mapping):
        raw = payload.get("coordination")
    else:
        raw = getattr(payload, "coordination", None)
        if raw is None and hasattr(payload, "to_dict"):
            try:
                data = payload.to_dict(evidence=True)
            except TypeError:
                data = payload.to_dict()
            if isinstance(data, Mapping):
                raw = data.get("coordination")
    if raw is None:
        return {}, False, False
    mapping = _as_mapping(raw)
    if not mapping:
        return {}, True, False
    return mapping, True, True


def _parse(
    *,
    payload: Any,
    core_report: Any,
    coord_report: Any,
    sources: Sequence[Any] | None,
    title_hint: str,
) -> _BriefContext:
    payload_mapping = _as_mapping(payload)
    coordination, coordination_present, coordination_valid = _coordination_from_payload(payload)
    core = _as_mapping(core_report)
    coord_audit = _as_mapping(coord_report)

    def entries(key: str) -> list[dict[str, Any]]:
        if not coordination_valid:
            return []
        result: list[dict[str, Any]] = []
        for item in _as_list(coordination.get(key)):
            mapping = _as_mapping(item)
            if mapping:
                result.append(mapping)
        return result

    holons = entries("holons")
    contradictions = entries("contradictions")
    promises = entries("promises")
    deyi = entries("deyi")
    claims = [_as_mapping(item) for item in _as_list(payload_mapping.get("claims"))]
    claims = [item for item in claims if item]
    positions = [_as_mapping(item) for item in _as_list(payload_mapping.get("positions"))]
    positions = [item for item in positions if item]
    source_rows = _source_rows(sources or [])

    topic = (
        _text(payload_mapping, "topic")
        or _text(coord_audit, "topic")
        or _text(core, "topic")
        or title_hint.strip()
        or "Untitled case"
    )
    as_of = (
        _text(coordination, "asOf")
        or _text(payload_mapping, "asOf")
        or _text(coord_audit, "asOf")
        or "not stated"
    )
    ctx = _BriefContext(
        topic=topic,
        as_of=as_of,
        payload=payload_mapping,
        core_report=core,
        coord_report=coord_audit,
        coordination=coordination,
        coordination_present=coordination_present,
        coordination_valid=coordination_valid,
        holons=holons,
        contradictions=contradictions,
        promises=promises,
        deyi=deyi,
        claims=claims,
        positions=positions,
        sources=source_rows,
    )
    ctx.holons_by_id = {
        _text(holon, "id"): holon for holon in holons if _text(holon, "id")
    }
    ctx.claim_ids = {_text(claim, "id") for claim in claims if _text(claim, "id")}
    ctx.source_ids = {row["id"] for row in source_rows if row["id"]}
    ctx.unknowns = _collect_unknowns(ctx)
    return ctx


# ---------------------------------------------------------------------------
# Unknowns collection
# ---------------------------------------------------------------------------


def _collect_unknowns(ctx: _BriefContext) -> list[str]:
    out: list[str] = []
    unresolved_refs: set[str] = set()

    def note_ref(ref: str, where: str) -> None:
        if not ctx.source_ids:
            return
        if ref and ref not in ctx.source_ids and ref not in unresolved_refs:
            unresolved_refs.add(ref)
            out.append(
                f"Evidence reference {ref} ({where}) is not in the source map; treat it as "
                "unresolved."
            )

    def note_holon(holon_id: str, where: str) -> None:
        if holon_id and holon_id not in ctx.holons_by_id:
            out.append(
                f"{where} refers to {holon_id}, which is not in the holon map; the level is "
                "unresolved."
            )

    # --- Source coverage -------------------------------------------------
    if not ctx.sources:
        out.append(
            "No source documents were supplied; direct inline links cannot be verified and "
            "outcome claims are unverified."
        )
    else:
        roles = {row["role"] for row in ctx.sources}
        if "trace" not in roles:
            out.append(
                "No execution trace source appears in the source map; outcome claims rest on "
                "the declared text alone."
            )
        empty_sources = [row["id"] for row in ctx.sources if row.get("content_empty")]
        if empty_sources:
            out.append(
                "Source(s) " + ", ".join(empty_sources) + " have no text content attached; "
                "claims resting on them cannot be checked."
            )
    if ctx.as_of == "not stated":
        out.append(
            "No observation date (asOf) was supplied; the report should not imply a precise "
            "cut-off."
        )
    if not ctx.core_report:
        out.append(
            "No core audit report was supplied; core violation findings are not included."
        )

    # --- Coordination presence ------------------------------------------
    if not ctx.coordination_present:
        out.append(
            "No coordination layer was supplied. The holon map, contradictions and buyer of "
            "last resort, promise ledger, and De-Yi tests are Unknown; do not invent them."
        )
    elif not ctx.coordination_valid:
        out.append(
            "The coordination value is empty or not an object and could not be read; the "
            "coordination layer is Unknown."
        )
    else:
        if not ctx.holons:
            out.append("No holons were supplied; the level analysis is Unknown.")
        if not ctx.contradictions:
            out.append(
                "No contradictions were supplied; the coordination problem is Unknown."
            )
        if not ctx.promises:
            out.append("No promises were supplied; the promise/redemption ledger is Unknown.")
        if not ctx.deyi:
            out.append(
                "No De-Yi assessments were supplied; functional substitution, upward "
                "accountability, and nesting are Unknown."
            )
        if not ctx.coord_report:
            out.append(
                "No coordination audit report was supplied; structural checks on the "
                "coordination layer were not run."
            )

    # --- Holons ----------------------------------------------------------
    for index, holon in enumerate(ctx.holons):
        hid = _text(holon, "id") or f"holon[{index}]"
        if not _text(holon, "id"):
            out.append(f"Holon entry {index} has no id; references to it cannot resolve.")
        if not _text(holon, "coordinationFunction"):
            out.append(
                f"{hid}: no coordination function is stated; the level's contribution is "
                "Unknown."
            )
        if not _text(holon, "basis"):
            out.append(
                f"{hid}: no basis/perspective is stated for the level boundary; the map may "
                "look objective when it is interpretive."
            )
        for ref in _str_list(holon.get("evidenceRefs")):
            note_ref(ref, f"holon {hid}")

    # --- Contradictions --------------------------------------------------
    for index, contradiction in enumerate(ctx.contradictions):
        xid = _text(contradiction, "id") or f"contradiction[{index}]"
        claim_ids = _str_list(contradiction.get("claimIds"))
        level = _text(contradiction, "levelHolonId")
        buyer = _text(contradiction, "buyerOfLastResortHolonId")
        resolution = _text(contradiction, "resolution")
        resolution_basis = _text(contradiction, "resolutionBasis")
        performance = _text(contradiction, "buyerPerformance")
        audit = _text(contradiction, "selfAuditMechanism")
        refs = _str_list(contradiction.get("evidenceRefs"))

        if len(claim_ids) < 2:
            out.append(
                f"{xid}: fewer than two claims are named in tension; the contradiction is "
                "not evidenced."
            )
        for claim_id in claim_ids:
            if claim_id not in ctx.claim_ids:
                out.append(
                    f"{xid}: claim {claim_id} is not among the core claims; the tension is "
                    "unresolved."
                )
        note_holon(level, f"{xid} (level)")
        if buyer:
            note_holon(buyer, f"{xid} (buyer of last resort)")
        else:
            out.append(
                f"{xid}: no buyer of last resort is named; do not assign one."
            )
        if not resolution:
            out.append(
                f"{xid}: resolution is not supplied; treat it as Unknown, not resolved."
            )
        elif resolution == "Unknown":
            out.append(
                f"{xid}: resolution is Unknown; do not report it as resolved or as a failure."
            )
        else:
            if not resolution_basis:
                out.append(
                    f"{xid}: resolution is {resolution} but no resolution basis is supplied; "
                    "do not state what the buyer did."
                )
            if not refs:
                out.append(
                    f"{xid}: resolution is {resolution} but no evidence reference is "
                    "supplied."
                )
        if not performance or performance == "Unknown":
            out.append(
                f"{xid}: buyer performance is Unknown; do not score it as a pass or a fail."
            )
        elif not refs:
            out.append(
                f"{xid}: buyer performance is {performance} but no evidence reference is "
                "supplied."
            )
        if not audit:
            out.append(
                f"{xid}: no self-audit mechanism is stated in the record; do not claim one "
                "exists."
            )
        for ref in refs:
            note_ref(ref, f"contradiction {xid}")

    # --- Promises --------------------------------------------------------
    for index, promise in enumerate(ctx.promises):
        pid = _text(promise, "id") or f"promise[{index}]"
        issuer = _text(promise, "issuerHolonId")
        beneficiary = _text(promise, "beneficiaryHolonId")
        status = _text(promise, "status")
        shortfall = _text(promise, "shortfall")
        outcome = _text(promise, "outcomeBasis")
        residual = _text(promise, "residualBearerHolonId")
        buyer = _text(promise, "buyerOfLastResortHolonId")
        refs = _str_list(promise.get("evidenceRefs"))

        for field_name, value in (
            ("issuer", issuer),
            ("beneficiary", beneficiary),
            ("promise", _text(promise, "promise")),
            ("unit", _text(promise, "unit")),
            ("horizon", _text(promise, "horizon")),
            ("redemption condition", _text(promise, "redemptionCondition")),
            ("basis", _text(promise, "basis")),
        ):
            if not value:
                out.append(f"{pid}: no {field_name} is supplied; that term is Unknown.")
        if issuer:
            note_holon(issuer, f"{pid} (issuer)")
        if beneficiary:
            note_holon(beneficiary, f"{pid} (beneficiary)")
        if residual:
            note_holon(residual, f"{pid} (residual bearer)")
        if buyer:
            note_holon(buyer, f"{pid} (buyer of last resort)")

        if status in {"", "Unknown"}:
            out.append(
                f"{pid}: status is {status or 'Unknown'}; do not call it Defaulted or "
                "Redeemed."
            )
        elif status in {"Issued"}:
            out.append(
                f"{pid}: status is Issued; no redemption evidence is claimed. Absence of "
                "evidence is not default; do not call it Defaulted."
            )
        elif status in {"Partial", "Defaulted"}:
            if not shortfall:
                out.append(
                    f"{pid}: status is {status} but no shortfall is supplied; the size and "
                    "content of the gap are Unknown."
                )
            if not outcome:
                out.append(
                    f"{pid}: status is {status} but no outcome basis is supplied; the "
                    "finding is unevidenced as written."
                )
            if not residual and not buyer:
                out.append(
                    f"{pid}: status is {status} but neither a residual bearer nor a buyer of "
                    "last resort is named; do not assign the loss."
                )
            if not refs:
                out.append(
                    f"{pid}: status is {status} but no evidence reference is supplied."
                )
        elif status in {"Redeemed"}:
            if not outcome:
                out.append(
                    f"{pid}: status is Redeemed but no outcome basis is supplied; do not "
                    "report delivered coordination without evidence."
                )
            if not refs:
                out.append(
                    f"{pid}: status is Redeemed but no evidence reference is supplied."
                )
        else:
            out.append(
                f"{pid}: status {status!r} is not one of the expected statuses; treat it as "
                "Unknown."
            )
        for ref in refs:
            note_ref(ref, f"promise {pid}")

    # --- De-Yi assessments ----------------------------------------------
    assessed_holons = {_text(item, "holonId") for item in ctx.deyi if _text(item, "holonId")}
    for index, assessment in enumerate(ctx.deyi):
        hid = _text(assessment, "holonId")
        label = hid or f"deyi[{index}]"
        if not hid:
            out.append(
                f"De-Yi assessment {index} has no holonId; its tests cannot be attached to a "
                "level."
            )
        elif hid not in ctx.holons_by_id:
            out.append(
                f"De-Yi assessment {label} refers to a holon that is not in the holon map."
            )
        tests = [_as_mapping(item) for item in _as_list(assessment.get("tests"))]
        tests_by_kind: dict[str, list[dict[str, Any]]] = {}
        for test in tests:
            if not test:
                continue
            kind = _text(test, "kind")
            tests_by_kind.setdefault(kind, []).append(test)
        for kind in CORE_TEST_KINDS:
            if kind not in tests_by_kind:
                out.append(
                    f"{label} / {kind}: test not supplied; the outcome is Unknown. Do not "
                    "infer a verdict."
                )
        for kind, entries_for_kind in tests_by_kind.items():
            for test in entries_for_kind:
                outcome = _text(test, "outcome")
                basis = _text(test, "basis")
                counterfactual = _text(test, "counterfactual")
                refs = _str_list(test.get("evidenceRefs"))
                if outcome in {"", "Unknown"}:
                    reason = basis or "no basis supplied"
                    out.append(
                        f"{label} / {kind}: outcome is Unknown ({reason}); do not turn "
                        "Unknown into failure."
                    )
                    continue
                if outcome not in {"Pass", "Partial", "Fail"}:
                    out.append(
                        f"{label} / {kind}: outcome {outcome!r} is not one of Pass, Partial, "
                        "Fail, or Unknown; treat it as Unknown."
                    )
                if not basis:
                    out.append(
                        f"{label} / {kind}: outcome is {outcome} but no case-specific basis "
                        "is supplied."
                    )
                if kind == "FunctionalSubstitution" and not counterfactual:
                    out.append(
                        f"{label} / FunctionalSubstitution: outcome is {outcome} but no "
                        "removal counterfactual is supplied; a bad outcome while the "
                        "function remains is not a counterfactual."
                    )
                if not refs:
                    out.append(
                        f"{label} / {kind}: outcome is {outcome} but no evidence reference is "
                        "supplied."
                    )
                for ref in refs:
                    note_ref(ref, f"De-Yi {label} / {kind}")
        for failure_mode in _str_list(assessment.get("failureModes")):
            required_test = FAILURE_MODE_TESTS.get(failure_mode)
            if required_test is None:
                out.append(
                    f"{label}: failure mode {failure_mode!r} is not one of the expected "
                    "modes; treat it as unsupported."
                )
                continue
            entries_for_kind = tests_by_kind.get(required_test, [])
            outcomes = {_text(test, "outcome") for test in entries_for_kind}
            if required_test == "Subsidiarity":
                if not entries_for_kind:
                    notes = _text(assessment, "notes").lower()
                    if "revis" not in notes and "absence" not in notes:
                        out.append(
                            f"{label}: failure mode Calcification is asserted without a "
                            "Subsidiarity outcome or a stated absence of revision."
                        )
                elif outcomes and outcomes <= {"Pass", "Unknown", ""}:
                    out.append(
                        f"{label}: failure mode Calcification is asserted but the "
                        "Subsidiarity outcome is " + ", ".join(sorted(outcomes)) + "."
                    )
            elif not entries_for_kind:
                out.append(
                    f"{label}: failure mode {failure_mode} is asserted but the "
                    f"{required_test} test is not supplied."
                )
            elif outcomes and outcomes <= {"Pass", "Unknown", ""}:
                out.append(
                    f"{label}: failure mode {failure_mode} is asserted but the "
                    f"{required_test} outcome is " + ", ".join(sorted(outcomes)) + "."
                )
        if not _text(assessment, "notes"):
            out.append(f"{label}: no De-Yi notes/coverage gaps are recorded.")

    # Symmetry: the buyer and the issuers should be tested too.
    buyers = {_text(item, "buyerOfLastResortHolonId") for item in ctx.contradictions}
    issuers = {_text(item, "issuerHolonId") for item in ctx.promises}
    for holon_id in sorted(buyers - assessed_holons - {""}):
        out.append(
            f"No De-Yi assessment was supplied for buyer of last resort {holon_id}; its "
            "performance cannot be tested on its own terms."
        )
    for holon_id in sorted(issuers - assessed_holons - buyers - {""}):
        out.append(
            f"No De-Yi assessment was supplied for promise issuer {holon_id}; its "
            "coordinating function is untested."
        )

    # --- Core claims and positions --------------------------------------
    for index, claim in enumerate(ctx.claims):
        cid = _text(claim, "id") or f"claim[{index}]"
        if not _str_list(claim.get("units")):
            out.append(
                f"{cid}: the claim names no concrete units; do not supply units or treat the "
                "claim as bounded."
            )
        source_id = _text(claim, "sourceId")
        if source_id:
            note_ref(source_id, f"claim {cid}")
    for index, position in enumerate(ctx.positions):
        pname = _text(position, "positionName") or f"position[{index}]"
        for field_name, key in (
            ("declared promise", "declaredPromise"),
            ("actual mechanism", "actual1PMechanism"),
            ("upside capturer", "upsideCapturer"),
            ("loss absorber", "lossAbsorber"),
        ):
            if not _text(position, key):
                out.append(f"Position {pname}: no {field_name} is supplied; that role is Unknown.")
        funded = _bool_field(position, "hasFundedUnderwriter")
        if funded is None:
            out.append(
                f"Position {pname}: funded-underwriter status is not supplied; treat it as "
                "Unknown."
            )
        source_id = _text(position, "sourceId")
        if source_id:
            note_ref(source_id, f"position {pname}")

    if not ctx.claims:
        out.append("No core claims were supplied; the report has no textual record to render.")
    if not ctx.positions:
        out.append("No core positions were supplied; the welfare ledger is Unknown.")

    return out


# ---------------------------------------------------------------------------
# Section renderers
# ---------------------------------------------------------------------------


def _render_header(ctx: _BriefContext, *, run_id: str, title_hint: str) -> list[str]:
    lines = [f"# Report Brief — {ctx.topic}", ""]
    lines.append(f"- **Topic:** {ctx.topic}")
    lines.append(f"- **As of:** {ctx.as_of}")
    if run_id:
        lines.append(f"- **Run:** `{run_id}`")
    if title_hint.strip():
        lines.append(f"- **Title hint:** {title_hint.strip()}")
    lines.append(
        "- **Provenance:** deterministic assembly from the core audit, the coordination "
        "audit, the payload, and the source map; no LLM was called. The kernel checks "
        "structure, not truth; this brief is analysis for the writer and the critic, not a "
        "verdict."
    )
    lines.append("")
    lines.append(
        "> Internal document. It may contain headings, tables, IDs, and analyst shorthand. "
        "Render its analysis as one essay; do not reproduce its structure, IDs, or headings."
    )
    lines.append("")
    return lines


def _render_at_a_glance(ctx: _BriefContext) -> list[str]:
    lines = ["## Brief at a glance", ""]
    if ctx.contradictions:
        problems = []
        for index, contradiction in enumerate(ctx.contradictions):
            xid = _text(contradiction, "id") or f"contradiction[{index}]"
            description = _text(contradiction, "description") or "(description not supplied)"
            level = _holon_label(_text(contradiction, "levelHolonId"), ctx.holons_by_id)
            buyer = _holon_label(
                _text(contradiction, "buyerOfLastResortHolonId"), ctx.holons_by_id
            )
            resolution = _text(contradiction, "resolution") or "Unknown"
            performance = _text(contradiction, "buyerPerformance") or "Unknown"
            problems.append(
                f"{xid} — {description} (level: {level}; buyer: {buyer}; resolution: "
                f"{resolution}; buyer performance: {performance})"
            )
        lines.append("- **Coordination problem:** " + " | ".join(problems))
    else:
        lines.append("- **Coordination problem:** none supplied.")
    buyer_ids: list[str] = []
    for contradiction in ctx.contradictions:
        buyer = _text(contradiction, "buyerOfLastResortHolonId")
        if buyer and buyer not in buyer_ids:
            buyer_ids.append(buyer)
    for promise in ctx.promises:
        buyer = _text(promise, "buyerOfLastResortHolonId")
        if buyer and buyer not in buyer_ids:
            buyer_ids.append(buyer)
    lines.append(
        "- **Buyers of last resort named:** "
        + (", ".join(_holon_label(b, ctx.holons_by_id) for b in buyer_ids) if buyer_ids else "none named")
    )
    if ctx.promises:
        counts = {
            status: sum(1 for promise in ctx.promises if _text(promise, "status") == status)
            for status in PROMISE_STATUSES
        }
        summary = ", ".join(f"{count} {status}" for status, count in counts.items() if count)
        lines.append(f"- **Promise ledger:** {len(ctx.promises)} promise(s): {summary or 'statuses not supplied'}")
    else:
        lines.append("- **Promise ledger:** none supplied.")
    if ctx.deyi:
        parts = []
        for assessment in ctx.deyi:
            hid = _text(assessment, "holonId") or "(no holon id)"
            label = _holon_label(hid, ctx.holons_by_id) if hid else "(no holon id)"
            test_parts = []
            for test in _as_list(assessment.get("tests")):
                test_map = _as_mapping(test)
                if not test_map:
                    continue
                test_parts.append(
                    f"{_text(test_map, 'kind') or '?'} {_text(test_map, 'outcome') or 'Unknown'}"
                )
            parts.append(f"{label}: " + (", ".join(test_parts) if test_parts else "no tests supplied"))
        lines.append("- **De-Yi assessments:** " + " | ".join(parts))
    else:
        lines.append("- **De-Yi assessments:** none supplied.")
    if ctx.core_report:
        counts = []
        for key, label in (
            ("unfundedCount", "unfunded"),
            ("boxShiftCount", "box shifts"),
            ("strippedCount", "stripped units"),
            ("lawInflatedCount", "law-inflated"),
            ("brokenReferenceCount", "broken refs"),
        ):
            if key in ctx.core_report:
                counts.append(f"{label} {ctx.core_report.get(key)}")
        route = _text(ctx.core_report, "routedMode") or "unknown"
        risk = ctx.core_report.get("riskScore", "?")
        extra = f" ({', '.join(counts)})" if counts else ""
        lines.append(f"- **Core audit:** route {route}; risk score {risk}{extra}")
    else:
        lines.append("- **Core audit:** not supplied.")
    if ctx.coord_report:
        route = _text(ctx.coord_report, "routedMode") or "unknown"
        violations = _as_list(ctx.coord_report.get("violations"))
        lines.append(
            f"- **Coordination audit:** route {route}; {len(violations)} finding(s)"
        )
    else:
        lines.append("- **Coordination audit:** not supplied.")
    lines.append(f"- **Unknowns flagged:** {len(ctx.unknowns)} item(s); see below.")
    lines.append("")
    return lines


def _render_source_map(ctx: _BriefContext) -> list[str]:
    lines = ["## Source map", ""]
    if not ctx.sources:
        lines.append("_No source documents were supplied._")
        lines.append("")
        return lines
    lines.append("| ID | Role | Title | URL | Content |")
    lines.append("|---|---|---|---|---|")
    for row in ctx.sources:
        if row["chars"] is None:
            content = "not attached"
        else:
            content = f"{row['chars']} chars" + (" (empty)" if row.get("content_empty") else "")
        lines.append(
            f"| {_md_cell(row['id'])} | {_md_cell(row['role'])} | {_md_cell(row['title'])} | "
            f"{_md_cell(row['url'])} | {_md_cell(content)} |"
        )
    lines.append("")
    return lines


def _render_holon_map(ctx: _BriefContext) -> list[str]:
    lines = ["## Holon map", ""]
    if not ctx.holons:
        lines.append("_No holons were supplied._")
        lines.append("")
        return lines
    lines.append("| ID | Holon | Kind | What this level provides | Constituents | Basis / perspective | Evidence |")
    lines.append("|---|---|---|---|---|---|---|")
    for holon in ctx.holons:
        hid = _text(holon, "id") or "?"
        constituents = _str_list(holon.get("constituents"))
        if constituents:
            constituent_text = "; ".join(
                _holon_label(item, ctx.holons_by_id) for item in constituents
            )
        else:
            constituent_text = "none (atomic)"
        lines.append(
            f"| {_md_cell(hid)} | {_md_cell(_text(holon, 'name') or '(unnamed)')} | "
            f"{_md_cell(_text(holon, 'kind') or 'Unspecified')} | "
            f"{_md_cell(_text(holon, 'coordinationFunction') or 'not supplied')} | "
            f"{_md_cell(constituent_text)} | {_md_cell(_text(holon, 'basis') or 'not supplied')} | "
            f"{_md_cell(_refs_text(_str_list(holon.get('evidenceRefs'))))} |"
        )
    lines.append("")
    return lines


def _render_contradictions(ctx: _BriefContext) -> list[str]:
    lines = ["## Contradictions and buyer of last resort", ""]
    if not ctx.contradictions:
        lines.append("_No contradictions were supplied._")
        lines.append("")
        return lines
    for index, contradiction in enumerate(ctx.contradictions):
        xid = _text(contradiction, "id") or f"contradiction[{index}]"
        resolution = _text(contradiction, "resolution") or "Unknown"
        basis = _text(contradiction, "resolutionBasis")
        if not basis:
            basis = (
                "not applicable (resolution Unknown)"
                if resolution == "Unknown"
                else "not supplied (gap)"
            )
        performance = _text(contradiction, "buyerPerformance") or "Unknown (not supplied)"
        audit = _text(contradiction, "selfAuditMechanism") or (
            "none stated in the record (do not assert one exists)"
        )
        buyer = _text(contradiction, "buyerOfLastResortHolonId")
        lines.extend(
            [
                f"### {xid}",
                f"- **Contradiction:** {_text(contradiction, 'description') or 'not supplied'}",
                f"- **Claims in tension:** {_refs_text(_str_list(contradiction.get('claimIds')))}",
                f"- **Level where it arises:** {_holon_label(_text(contradiction, 'levelHolonId'), ctx.holons_by_id)}",
                f"- **Buyer of last resort:** {_holon_label(buyer, ctx.holons_by_id)}",
                f"- **Resolution:** {resolution}",
                f"- **What the buyer did (resolution basis):** {basis}",
                f"- **Buyer performance:** {performance}",
                f"- **Self-audit mechanism:** {audit}",
                f"- **Evidence:** {_refs_text(_str_list(contradiction.get('evidenceRefs')))}",
                "",
            ]
        )
    return lines


def _render_roles(ctx: _BriefContext) -> list[str]:
    lines = ["## Roles named in the record", ""]
    buyer_context: dict[str, list[str]] = {}
    for index, contradiction in enumerate(ctx.contradictions):
        buyer = _text(contradiction, "buyerOfLastResortHolonId")
        if buyer:
            xid = _text(contradiction, "id") or f"contradiction[{index}]"
            buyer_context.setdefault(buyer, []).append(xid)
    for index, promise in enumerate(ctx.promises):
        buyer = _text(promise, "buyerOfLastResortHolonId")
        if buyer:
            pid = _text(promise, "id") or f"promise[{index}]"
            buyer_context.setdefault(buyer, []).append(pid)
    residual_context: dict[str, list[str]] = {}
    for index, promise in enumerate(ctx.promises):
        residual = _text(promise, "residualBearerHolonId")
        if residual:
            pid = _text(promise, "id") or f"promise[{index}]"
            residual_context.setdefault(residual, []).append(pid)

    def grouped(mapping: dict[str, list[str]]) -> str:
        if not mapping:
            return "none named"
        return "; ".join(
            f"{_holon_label(holon_id, ctx.holons_by_id)} ({', '.join(contexts)})"
            for holon_id, contexts in mapping.items()
        )

    lines.append(f"- **Buyer of last resort:** {grouped(buyer_context)}")
    lines.append(f"- **Residual bearer:** {grouped(residual_context)}")
    loss_absorbers: list[str] = []
    upside_capturers: list[str] = []
    funded_yes: list[str] = []
    funded_no = 0
    funded_unknown = 0
    for index, position in enumerate(ctx.positions):
        pname = _text(position, "positionName") or f"position[{index}]"
        loss = _text(position, "lossAbsorber")
        if loss and loss not in loss_absorbers:
            loss_absorbers.append(loss)
        upside = _text(position, "upsideCapturer")
        if upside and upside not in upside_capturers:
            upside_capturers.append(upside)
        funded = _bool_field(position, "hasFundedUnderwriter")
        if funded is True:
            funded_yes.append(pname)
        elif funded is False:
            funded_no += 1
        else:
            funded_unknown += 1
    lines.append(
        "- **Loss absorber (core positions):** "
        + ("; ".join(loss_absorbers) if loss_absorbers else "none named")
    )
    lines.append(
        "- **Upside capturer (core positions):** "
        + ("; ".join(upside_capturers) if upside_capturers else "none named")
    )
    if funded_yes:
        funded_text = (
            "reported as funded for " + "; ".join(funded_yes)
            + " (the brief does not name a separate underwriter)"
        )
    elif funded_no:
        funded_text = (
            f"none identified ({funded_no} core position(s) report no funded underwriter"
            + (f"; {funded_unknown} unknown" if funded_unknown else "")
            + ")"
        )
    elif funded_unknown:
        funded_text = "Unknown (funded-underwriter status not supplied)"
    else:
        funded_text = "not assessed (no core positions)"
    lines.append(f"- **Funded underwriter:** {funded_text}")
    lines.append("")
    lines.append(
        "_These roles are distinct: a buyer closes a contradiction; a loss absorber pays; a "
        "residual bearer carries a shortfall; a funded underwriter is bound by an "
        "enforceable mechanism. They can coincide in one entity; do not treat them as "
        "synonyms._"
    )
    lines.append("")
    return lines


def _render_promises(ctx: _BriefContext) -> list[str]:
    lines = ["## Promise ledger (issuer, beneficiary, basis, horizon, status, shortfall, residual, buyer)", ""]
    if not ctx.promises:
        lines.append("_No promises were supplied._")
        lines.append("")
        return lines
    for index, promise in enumerate(ctx.promises):
        pid = _text(promise, "id") or f"promise[{index}]"
        status = _text(promise, "status") or "Unknown"
        shortfall = _text(promise, "shortfall")
        if not shortfall:
            if status in {"Partial", "Defaulted"}:
                shortfall = "not supplied (gap: required for this status)"
            elif status in {"Issued", "Unknown"}:
                shortfall = f"not assessed (status {status} — not a default)"
            else:
                shortfall = "—"
        outcome = _text(promise, "outcomeBasis")
        if not outcome:
            if status in {"Issued", "Unknown"}:
                outcome = "not supplied (no redemption evidence claimed)"
            else:
                outcome = "not supplied (gap)"
        residual = _text(promise, "residualBearerHolonId")
        residual_text = (
            _holon_label(residual, ctx.holons_by_id)
            if residual
            else "none named (unresolved)"
        )
        buyer = _text(promise, "buyerOfLastResortHolonId")
        buyer_text = _holon_label(buyer, ctx.holons_by_id) if buyer else "none named"
        lines.extend(
            [
                f"### {pid}",
                f"- **Issuer:** {_holon_label(_text(promise, 'issuerHolonId'), ctx.holons_by_id)}",
                f"- **Beneficiary:** {_holon_label(_text(promise, 'beneficiaryHolonId'), ctx.holons_by_id)}",
                f"- **Promise:** {_text(promise, 'promise') or 'not supplied'}",
                f"- **Unit:** {_text(promise, 'unit') or 'not supplied'}",
                f"- **Horizon:** {_text(promise, 'horizon') or 'not supplied'}",
                f"- **Basis:** {_text(promise, 'basis') or 'not supplied'}",
                f"- **Redemption condition:** {_text(promise, 'redemptionCondition') or 'not supplied'}",
                f"- **Status:** {status}",
                f"- **Shortfall:** {shortfall}",
                f"- **Outcome basis:** {outcome}",
                f"- **Residual bearer:** {residual_text}",
                f"- **Buyer of last resort:** {buyer_text}",
                f"- **Evidence:** {_refs_text(_str_list(promise.get('evidenceRefs')))}",
                "",
            ]
        )
    return lines


def _render_deyi(ctx: _BriefContext) -> list[str]:
    lines = ["## De-Yi assessments (tests, outcome, basis, counterfactual, indicators, evidence)", ""]
    if not ctx.deyi:
        lines.append("_No De-Yi assessments were supplied._")
        lines.append("")
        return lines
    for index, assessment in enumerate(ctx.deyi):
        hid = _text(assessment, "holonId")
        label = _holon_label(hid, ctx.holons_by_id) if hid else f"deyi[{index}]"
        lines.append(f"### {label}")
        modes = _str_list(assessment.get("failureModes"))
        lines.append(f"- **Overall failure modes:** {', '.join(modes) if modes else 'none assigned'}")
        notes = _text(assessment, "notes")
        lines.append(f"- **Notes:** {notes or 'none supplied'}")
        tests = [_as_mapping(item) for item in _as_list(assessment.get("tests"))]
        tests = [test for test in tests if test]
        tests_by_kind: dict[str, list[dict[str, Any]]] = {}
        for test in tests:
            kind = _text(test, "kind") or "Unknown"
            tests_by_kind.setdefault(kind, []).append(test)
        ordered_kinds: list[str] = list(TEST_KINDS)
        for kind in tests_by_kind:
            if kind not in ordered_kinds:
                ordered_kinds.append(kind)
        for kind in ordered_kinds:
            if kind not in tests_by_kind:
                if kind in CORE_TEST_KINDS:
                    lines.extend(
                        [
                            f"- **{kind} — Unknown**",
                            "  - **Basis:** not supplied by the coordination layer; no verdict can be drawn.",
                            "  - **Counterfactual:** not supplied (outcome Unknown)",
                            "  - **Indicators:** none supplied",
                            "  - **Evidence:** none supplied",
                        ]
                    )
                continue
            for test in tests_by_kind[kind]:
                outcome = _text(test, "outcome") or "Unknown"
                basis = _text(test, "basis") or "not supplied"
                counterfactual = _text(test, "counterfactual")
                if not counterfactual:
                    if outcome == "Unknown":
                        counterfactual = "not supplied (outcome Unknown)"
                    elif kind == "FunctionalSubstitution":
                        counterfactual = "not supplied (gap: required for a non-Unknown finding)"
                    else:
                        counterfactual = "not applicable"
                indicators = _str_list(test.get("indicators"))
                refs = _str_list(test.get("evidenceRefs"))
                lines.extend(
                    [
                        f"- **{kind} — {outcome}**",
                        f"  - **Basis:** {basis}",
                        f"  - **Counterfactual:** {counterfactual}",
                        f"  - **Indicators:** {_refs_text(indicators, 'none supplied')}",
                        f"  - **Evidence:** {_refs_text(refs)}",
                    ]
                )
        lines.append("")
    return lines


def _render_core_positions(ctx: _BriefContext) -> list[str]:
    lines = ["## Core risk positions (declared vs. actual)", ""]
    if not ctx.positions:
        lines.append("_No core positions were supplied._")
        lines.append("")
        return lines
    lines.append(
        "| Position | Declared promise | Actual mechanism | Upside capturer | Loss absorber | Funded underwriter? |"
    )
    lines.append("|---|---|---|---|---|---|")
    for position in ctx.positions:
        funded = _bool_field(position, "hasFundedUnderwriter")
        if funded is True:
            funded_text = "yes (reported funded; underwriter not separately named)"
        elif funded is False:
            funded_text = "NO — none identified"
        else:
            funded_text = "Unknown (not supplied)"
        lines.append(
            "| {name} | {promise} | {actual} | {upside} | {loss} | {funded} |".format(
                name=_md_cell(_text(position, "positionName") or "(unnamed)"),
                promise=_md_cell(_text(position, "declaredPromise") or "not supplied"),
                actual=_md_cell(_text(position, "actual1PMechanism") or "not supplied"),
                upside=_md_cell(_text(position, "upsideCapturer") or "not supplied"),
                loss=_md_cell(_text(position, "lossAbsorber") or "not supplied"),
                funded=_md_cell(funded_text),
            )
        )
    lines.append("")
    return lines


def _render_core_claims(ctx: _BriefContext) -> list[str]:
    lines = ["## Core claims (internal register and kernel flags)", ""]
    if not ctx.claims:
        lines.append("_No core claims were supplied._")
        lines.append("")
        return lines
    flags: dict[str, list[str]] = {}
    for violation in _as_list(ctx.core_report.get("violations")):
        violation_map = _as_mapping(violation)
        kind = _text(violation_map, "kind")
        if kind in {"StrippedUnits", "LawInflatedAs1P"}:
            claim_id = _text(violation_map, "claimId")
            if claim_id:
                flags.setdefault(claim_id, []).append(kind)
    lines.append("| ID | Actor | Claim | World / posture | Conf. | Units | Kernel flags |")
    lines.append("|---|---|---|---|---:|---|---|")
    for index, claim in enumerate(ctx.claims):
        cid = _text(claim, "id") or f"claim[{index}]"
        register = "/".join(
            part for part in (_text(claim, "world"), _text(claim, "posture")) if part
        ) or "not supplied"
        units = _str_list(claim.get("units"))
        confidence = claim.get("confidence", "?")
        lines.append(
            f"| {_md_cell(cid)} | {_md_cell(_text(claim, 'actor') or 'not supplied')} | "
            f"{_md_cell(_text(claim, 'text') or 'not supplied')} | {_md_cell(register)} | "
            f"{_md_cell(confidence)} | {_md_cell('; '.join(units) if units else '— (none)')} | "
            f"{_md_cell('; '.join(flags.get(cid, [])) or '—')} |"
        )
    lines.append("")
    return lines


def _render_core_findings(ctx: _BriefContext) -> list[str]:
    lines = ["## Core audit findings", ""]
    if not ctx.core_report:
        lines.append("_No core audit report was supplied._")
    else:
        route = _text(ctx.core_report, "routedMode") or "unknown"
        risk = ctx.core_report.get("riskScore", "?")
        valid = ctx.core_report.get("validClaims", "?")
        total = ctx.core_report.get("totalClaims", "?")
        violations = [
            _as_mapping(item)
            for item in _as_list(ctx.core_report.get("violations"))
            if _as_mapping(item)
        ]
        lines.append(
            f"- **Route:** {route}; **risk score:** {risk}; **claims:** {valid} valid / {total} total; "
            f"**violations:** {len(violations)}"
        )
        if not violations:
            lines.append("")
            lines.append("_No core violations were reported._")
        for violation in violations:
            lines.append("- " + _format_core_violation(violation))
    lines.append("")
    return lines


def _format_core_violation(violation: Mapping[str, Any]) -> str:
    kind = _text(violation, "kind") or "Unknown"
    if kind == "StrippedUnits":
        detail = _text(violation, "detail") or _text(violation, "reason") or "no units declared"
        return (
            f"**StrippedUnits** — claim {_text(violation, 'claimId') or '?'} "
            f"({_text(violation, 'actor') or 'unknown actor'}): {detail}. Do not supply units "
            "the record does not state."
        )
    if kind == "LawInflatedAs1P":
        detail = _text(violation, "detail") or (
            "a Pattern claim asserts Law-like certainty"
        )
        return (
            f"**LawInflatedAs1P** — claim {_text(violation, 'claimId') or '?'} "
            f"({_text(violation, 'actor') or 'unknown actor'}): {detail}."
        )
    if kind == "UnmarkedBoxShift":
        premise = _text(violation, "premiseId", _text(violation, "fromId")) or "?"
        conclusion = _text(violation, "conclusionId", _text(violation, "toId")) or "?"
        return (
            f"**UnmarkedBoxShift** — {premise} → {conclusion} "
            f"({_text(violation, 'fromBox') or '?'} → {_text(violation, 'toBox') or '?'}) "
            f"via '{_text(violation, 'connective') or '?'}'."
        )
    if kind == "UnfundedLiability":
        reasons = _str_list(violation.get("reasons"))
        return (
            f"**UnfundedLiability** — position '{_text(violation, 'positionName', _text(violation, 'position')) or '?'}': "
            f"upside captured by {_text(violation, 'upsideCapturer') or '?'}; loss absorbed by "
            f"{_text(violation, 'lossAbsorber') or '?'}; issue(s): "
            f"{', '.join(reasons) if reasons else 'no funded underwriter'}."
        )
    if kind == "BrokenReference":
        return (
            f"**BrokenReference** — step {violation.get('stepIndex', '?')} refers to missing "
            f"claim '{_text(violation, 'missingId', _text(violation, 'refId')) or '?'}'."
        )
    return f"**{kind}** — {json.dumps(dict(violation), ensure_ascii=False, sort_keys=True)}"


def _render_evidence_anchors(ctx: _BriefContext) -> list[str]:
    lines = ["### Evidence anchors", ""]
    anchors: list[str] = []
    for index, claim in enumerate(ctx.claims):
        quote = _text(claim, "quote")
        source_id = _text(claim, "sourceId")
        if not quote and not source_id:
            continue
        cid = _text(claim, "id") or f"claim[{index}]"
        translation = _text(claim, "quoteTranslation")
        text = (
            f"- **{cid}** [{source_id or '?'}]: "
            + (f"“{quote}”" if quote else "_(no quote attached)_")
        )
        if translation:
            text += f" — EN: “{translation}”"
        anchors.append(text)
    for index, position in enumerate(ctx.positions):
        quote = _text(position, "quote")
        source_id = _text(position, "sourceId")
        if not quote and not source_id:
            continue
        pname = _text(position, "positionName") or f"position[{index}]"
        translation = _text(position, "quoteTranslation")
        text = (
            f"- **position: {pname}** [{source_id or '?'}]: "
            + (f"“{quote}”" if quote else "_(no quote attached)_")
        )
        if translation:
            text += f" — EN: “{translation}”"
        anchors.append(text)
    if anchors:
        lines.extend(anchors)
    else:
        lines.append("_No source-linked quotes were attached._")
    lines.append("")
    return lines


def _render_coord_findings(ctx: _BriefContext) -> list[str]:
    lines = ["## Coordination audit findings", ""]
    if not ctx.coord_report:
        lines.append("_No coordination audit report was supplied; the coordination layer was not structurally checked._")
        lines.append("")
        return lines
    route = _text(ctx.coord_report, "routedMode") or "unknown"
    violations = [
        _as_mapping(item)
        for item in _as_list(ctx.coord_report.get("violations"))
        if _as_mapping(item)
    ]
    lines.append(f"- **Route:** {route}; **findings:** {len(violations)}")
    counts = ctx.coord_report.get("counts")
    if isinstance(counts, Mapping) and counts:
        count_text = ", ".join(f"{key}: {counts[key]}" for key in sorted(counts))
        lines.append(f"- **Counts:** {count_text}")
    else:
        # The coordination audit may report flat counters (holonCount,
        # unassignedBuyerCount, ...) instead of a nested ``counts`` object.
        flat_counts = {
            key: value
            for key, value in ctx.coord_report.items()
            if key.endswith("Count") and isinstance(value, int) and not isinstance(value, bool)
        }
        if flat_counts:
            count_text = ", ".join(f"{key}: {flat_counts[key]}" for key in sorted(flat_counts))
            lines.append(f"- **Counts:** {count_text}")
    if not violations:
        lines.append("")
        lines.append("_No coordination findings were reported._")
    for index, violation in enumerate(violations, start=1):
        kind = _text(violation, "kind") or "Unknown"
        subject = _text(violation, "subject")
        detail = _text(violation, "detail")
        parts = [f"**{kind}**"]
        if subject:
            parts.append(f"`{subject}`")
        if detail:
            parts.append(f"— {detail}")
        lines.append(f"{index}. " + " ".join(parts))
    lines.append("")
    return lines


def _render_unknowns(ctx: _BriefContext) -> list[str]:
    lines = ["## Explicit Unknowns and limits", ""]
    lines.append("**Case-specific Unknowns and gaps**")
    lines.append("")
    if ctx.unknowns:
        for item in ctx.unknowns:
            lines.append(f"- {item}")
    else:
        lines.append(
            "- None flagged by the brief builder; that does not mean the analysis is complete."
        )
    lines.append("")
    lines.append("**Limits of this brief**")
    lines.append("")
    for item in GENERIC_LIMITS:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("**Cautions for the writer**")
    lines.append("")
    for item in WRITER_CAUTIONS:
        lines.append(f"- {item}")
    lines.append("")
    return lines


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def build_report_brief(
    *,
    payload: Any,
    core_report: Optional[Mapping[str, Any]],
    coord_report: Optional[Mapping[str, Any]],
    sources: Optional[Sequence[Any]],
    run_id: str = "",
    title_hint: str = "",
) -> str:
    """Build the internal Markdown report brief.

    Deterministic: the same inputs produce the same brief. No LLM is called and no
    clock or environment state is read. The four named keyword arguments are the
    contract; ``run_id`` and ``title_hint`` are optional provenance metadata.
    """
    context = _parse(
        payload=payload,
        core_report=core_report,
        coord_report=coord_report,
        sources=sources,
        title_hint=title_hint or "",
    )
    lines: list[str] = []
    lines.extend(_render_header(context, run_id=run_id, title_hint=title_hint or ""))
    lines.extend(_render_at_a_glance(context))
    lines.extend(_render_source_map(context))
    lines.extend(_render_holon_map(context))
    lines.extend(_render_contradictions(context))
    lines.extend(_render_roles(context))
    lines.extend(_render_promises(context))
    lines.extend(_render_deyi(context))
    lines.extend(_render_core_positions(context))
    lines.extend(_render_core_claims(context))
    lines.extend(_render_core_findings(context))
    lines.extend(_render_evidence_anchors(context))
    lines.extend(_render_coord_findings(context))
    lines.extend(_render_unknowns(context))
    return "\n".join(lines).rstrip() + "\n"
