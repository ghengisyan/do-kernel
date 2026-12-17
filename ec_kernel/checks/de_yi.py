"""De-Yi loop (德一) checks.

Each assessed level records De (the functional quality that makes coordination coalesce), Yi
(the coordinated whole), participation, three diagnostic tests (functional substitution,
upward accountability, nesting), four failure modes, the buyer of last resort, and the
residual owner.

The kernel checks that the diagnostics and failure modes are coherent and evidenced, that an
Unknown finding becomes a gap rather than a Fail, that buyer/residual statuses are honest,
and that a named buyer is not below the level where the contradiction arises. It does not
assign a De score or decide legitimacy.
"""

from __future__ import annotations

from typing import Any

from ..models import (
    DIAGNOSTICS,
    FAILURE_MODES,
    FAILURE_MODE_TO_DIAGNOSTIC,
    Context,
    is_blank,
    safe_dict,
    safe_list,
)
from ..results import ModuleReport
from .common import duplicate_ids, gap_slug, require_holon

MODULE = "de_yi"

_DIAG_WHAT_WOULD_FILL = {
    "functionalSubstitution": "A removal counterfactual, comparison case, or causal baseline isolating this level's function.",
    "upwardAccountability": "Evidence of structural dependence on lower-rung welfare, compliance, or information, and whether it binds.",
    "nesting": "Evidence on whether lower-level De capacity grows or atrophies in the presence of this level.",
}


def _string_list(value: Any) -> list[str]:
    return [str(v) for v in safe_list(value) if isinstance(v, str) and v.strip()]


def check_de_yi(ctx: Context, report: ModuleReport) -> None:
    container = safe_dict(ctx.payload.get("deYi"))
    levels = [lv for lv in safe_list(container.get("levels")) if isinstance(lv, dict)]
    path = "$.deYi.levels"

    for lid, indices in duplicate_ids(levels).items():
        report.error(
            "DuplicateId",
            lid,
            f"{path}[{indices[0]}].id",
            f"De-Yi level id {lid!r} appears {len(indices)} times.",
        )

    seen_holons: dict[str, int] = {}
    for index, level in enumerate(levels):
        lid_raw = level.get("id")
        lid = str(lid_raw) if lid_raw is not None else f"level[{index}]"
        slug = gap_slug(lid)
        lpath = f"{path}[{index}]"

        holon_id = require_holon(
            ctx, report, level.get("holon"), subject=lid, path=f"{lpath}.holon", role="De-Yi level holon"
        )
        if holon_id is not None:
            if holon_id in seen_holons:
                report.warning(
                    "DuplicateDeYiHolon",
                    lid,
                    f"{lpath}.holon",
                    f"holon {holon_id} already has a De-Yi assessment at level index {seen_holons[holon_id]}.",
                )
            else:
                seen_holons[holon_id] = index

        # ---- participation ---------------------------------------------------------------
        participation = [p for p in safe_list(level.get("participation")) if isinstance(p, dict)]
        if not participation:
            report.error(
                "NoParticipation",
                lid,
                f"{lpath}.participation",
                "the De-Yi loop records no participation; De is checked against how lower holons participate.",
            )
        for pindex, item in enumerate(participation):
            if not _string_list(item.get("evidence")):
                report.error(
                    "ParticipationWithoutEvidence",
                    lid,
                    f"{lpath}.participation[{pindex}].evidence",
                    f"participation record {pindex} of {lid} cites no source.",
                )

        # ---- diagnostics -----------------------------------------------------------------
        diagnostics = safe_dict(level.get("diagnostics"))
        findings: dict[str, Any] = {}
        for diag in DIAGNOSTICS:
            d = safe_dict(diagnostics.get(diag))
            finding = d.get("finding")
            findings[diag] = finding
            evidence = _string_list(d.get("evidence"))
            dpath = f"{lpath}.diagnostics.{diag}"

            if finding == "unknown":
                what = d.get("whatWouldResolve")
                what_fill = (
                    what.strip()
                    if isinstance(what, str) and what.strip()
                    else _DIAG_WHAT_WOULD_FILL[diag]
                )
                report.add_gap(
                    f"CASE-DEYI-{slug}-{diag}",
                    gap=f"Diagnostic {diag} for {lid} ({holon_id or 'unknown holon'}) is Unknown.",
                    what_would_fill=what_fill,
                    blocks=(f"deYi:{holon_id or lid}:{diag}",),
                    gap_type="empirical",
                )
                continue

            if not evidence:
                report.error(
                    "DeYiDiagnosticUnsupported",
                    lid,
                    f"{dpath}.evidence",
                    f"diagnostic {diag} for {lid} is {finding!r} but cites no source.",
                )
            if is_blank(d.get("basis")):
                report.error(
                    "DeYiDiagnosticUnsupported",
                    lid,
                    f"{dpath}.basis",
                    f"diagnostic {diag} for {lid} is {finding!r} but gives no basis.",
                )
            if diag == "functionalSubstitution" and is_blank(d.get("removalCounterfactual")):
                report.error(
                    "MissingRemovalCounterfactual",
                    lid,
                    f"{dpath}.removalCounterfactual",
                    "functional substitution is assessed but no removal counterfactual is stated.",
                )
            if diag == "upwardAccountability" and is_blank(d.get("dependence")):
                report.error(
                    "MissingAccountabilityDependence",
                    lid,
                    f"{dpath}.dependence",
                    "upward accountability is assessed but no dependence on the lower rungs is stated.",
                )
            if diag == "nesting" and is_blank(d.get("lowerDe")):
                report.error(
                    "MissingNestingLowerDe",
                    lid,
                    f"{dpath}.lowerDe",
                    "nesting is assessed but no statement about lower-level De is given.",
                )

        # ---- failure modes ---------------------------------------------------------------
        failure_modes = [f for f in safe_list(level.get("failureModes")) if isinstance(f, dict)]
        mode_items: dict[str, dict[str, Any]] = {}
        for findex, item in enumerate(failure_modes):
            mode = item.get("mode")
            if mode not in FAILURE_MODES:
                report.error(
                    "UnknownFailureMode",
                    lid,
                    f"{lpath}.failureModes[{findex}].mode",
                    f"unknown failure mode {mode!r}; expected one of {list(FAILURE_MODES)}.",
                )
                continue
            if mode in mode_items:
                report.error(
                    "IncompleteFailureModeAssessment",
                    lid,
                    f"{lpath}.failureModes[{findex}]",
                    f"failure mode {mode!r} is assessed more than once.",
                )
                continue
            mode_items[mode] = item

        missing_modes = [m for m in FAILURE_MODES if m not in mode_items]
        if missing_modes:
            report.error(
                "IncompleteFailureModeAssessment",
                lid,
                f"{lpath}.failureModes",
                (
                    "all four failure modes must be assessed (present true, false, or 'unknown'); "
                    f"missing: {missing_modes}."
                ),
            )

        for mode in FAILURE_MODES:
            item = mode_items.get(mode)
            if item is None:
                continue
            present = item.get("present")
            evidence = _string_list(item.get("evidence"))
            mapped = FAILURE_MODE_TO_DIAGNOSTIC[mode]
            diag_finding = findings.get(mapped)
            findex = failure_modes.index(item)

            if present is True:
                if not evidence:
                    report.error(
                        "FailureModeWithoutEvidence",
                        lid,
                        f"{lpath}.failureModes[{findex}].evidence",
                        f"failure mode {mode} is recorded as present but cites no source.",
                    )
                if diag_finding == "pass":
                    if mode == "calcification":
                        report.warning(
                            "CalcificationContradictsNesting",
                            lid,
                            f"{lpath}.failureModes[{findex}]",
                            (
                                "calcification is recorded as present while the nesting test is 'pass'; "
                                "calcification is a dynamic (subsidiarity) failure that is not fully "
                                "captured by the static nesting test. Verify the finding."
                            ),
                        )
                    else:
                        report.error(
                            "FailureModeContradictsDiagnostic",
                            lid,
                            f"{lpath}.failureModes[{findex}]",
                            (
                                f"failure mode {mode} is recorded as present but the mapped diagnostic "
                                f"{mapped} is 'pass'."
                            ),
                        )
            elif present == "unknown":
                report.add_gap(
                    f"CASE-DEYI-{slug}-{mode}",
                    gap=f"Failure mode {mode} for {lid} is Unknown.",
                    what_would_fill=(
                        "Evidence for or against this failure mode at this level, or a statement of "
                        "why it cannot be assessed."
                    ),
                    blocks=(f"deYi:{holon_id or lid}:{mode}",),
                    gap_type="empirical",
                )
            elif present is False:
                if diag_finding == "fail" and mode in {
                    "functional_drift",
                    "accountability_decoupling",
                    "nesting_inversion",
                }:
                    report.warning(
                        "FailedDiagnosticWithoutFailureMode",
                        lid,
                        f"{lpath}.failureModes[{findex}]",
                        (
                            f"diagnostic {mapped} is 'fail' but the mapped failure mode {mode} is "
                            "recorded as not present; reconcile the diagnostic and the failure mode."
                        ),
                    )

        # ---- buyer of last resort --------------------------------------------------------
        buyer = safe_dict(level.get("buyerOfLastResort"))
        buyer_status = buyer.get("status")
        buyer_holon_raw = buyer.get("holon")
        arises_raw = buyer.get("arisesAtHolon")
        buyer_evidence = _string_list(buyer.get("evidence"))
        buyer_holon: str | None = None
        if buyer_status == "named":
            if is_blank(buyer_holon_raw):
                report.error(
                    "BuyerWithoutHolon",
                    lid,
                    f"{lpath}.buyerOfLastResort.holon",
                    "the buyer of last resort is named but no buyer holon is given.",
                )
            else:
                buyer_holon = require_holon(
                    ctx,
                    report,
                    buyer_holon_raw,
                    subject=lid,
                    path=f"{lpath}.buyerOfLastResort.holon",
                    role="buyer holon",
                )
            if not buyer_evidence:
                report.error(
                    "BuyerWithoutEvidence",
                    lid,
                    f"{lpath}.buyerOfLastResort.evidence",
                    "a named buyer of last resort cites no source that it absorbed the contradiction.",
                )
            if arises_raw is not None:
                arises_holon = require_holon(
                    ctx,
                    report,
                    arises_raw,
                    subject=lid,
                    path=f"{lpath}.buyerOfLastResort.arisesAtHolon",
                    role="arisesAtHolon",
                )
                if (
                    buyer_holon is not None
                    and arises_holon is not None
                    and not ctx.is_ancestor_or_self(buyer_holon, arises_holon)
                ):
                    report.error(
                        "BuyerBelowContradiction",
                        lid,
                        f"{lpath}.buyerOfLastResort.holon",
                        (
                            f"buyer {buyer_holon} is not {arises_holon} or an ancestor of it; the buyer "
                            "of last resort must sit at or above the level where the contradiction arises."
                        ),
                    )
            else:
                report.warning(
                    "BuyerWithoutOrigin",
                    lid,
                    f"{lpath}.buyerOfLastResort.arisesAtHolon",
                    (
                        "a buyer of last resort is named but no arisesAtHolon ties it to the level where "
                        "the contradiction arises; the at/above check cannot run. Record the contradiction's "
                        "level, or state why it cannot be located."
                    ),
                )
        elif buyer_status == "absent":
            report.warning(
                "NoBuyerOfLastResort",
                lid,
                f"{lpath}.buyerOfLastResort",
                (
                    "no buyer of last resort is identified for the contradiction at this level. This "
                    "is a case finding to carry into the analysis, not a kernel error."
                ),
            )
            report.add_gap(
                f"CASE-DEYI-{slug}-BUYER",
                gap=(
                    f"No buyer of last resort is identified for the contradiction recorded at {lid}"
                    + (f" ({buyer.get('description')})" if buyer.get("description") else "")
                    + "."
                ),
                what_would_fill=(
                    "A record of which holon absorbed the contradiction, or confirmation that no "
                    "higher level performed the function."
                ),
                blocks=(f"deYi:{holon_id or lid}:buyer",),
                gap_type="institutional",
            )
        elif buyer_status == "unknown":
            report.add_gap(
                f"CASE-DEYI-{slug}-BUYER",
                gap=f"Whether a buyer of last resort exists for the contradiction recorded at {lid} is unknown.",
                what_would_fill="A record of how the contradiction was resolved or escalated, and by which holon.",
                blocks=(f"deYi:{holon_id or lid}:buyer",),
                gap_type="institutional",
            )

        # ---- residual owner ----------------------------------------------------------------
        residual = safe_dict(level.get("residualOwner"))
        residual_status = residual.get("status")
        owner = residual.get("owner")
        owner_holon_raw = residual.get("ownerHolon")
        residual_evidence = _string_list(residual.get("evidence"))
        if residual_status == "named":
            if is_blank(owner) and owner_holon_raw is None:
                report.error(
                    "ResidualOwnerNamedWithoutOwner",
                    lid,
                    f"{lpath}.residualOwner",
                    "residualOwner status is 'named' but neither owner nor ownerHolon is given.",
                )
            if owner_holon_raw is not None:
                require_holon(
                    ctx,
                    report,
                    owner_holon_raw,
                    subject=lid,
                    path=f"{lpath}.residualOwner.ownerHolon",
                    role="residual ownerHolon",
                )
            if not residual_evidence:
                report.error(
                    "ResidualOwnerWithoutEvidence",
                    lid,
                    f"{lpath}.residualOwner.evidence",
                    "a named residual owner cites no source for who carries the residual.",
                )
        elif residual_status == "distributed":
            owner_holons_raw = _string_list(residual.get("ownerHolons"))
            if is_blank(owner) and not owner_holons_raw:
                report.error(
                    "ResidualOwnerWithoutCarrier",
                    lid,
                    f"{lpath}.residualOwner",
                    (
                        "residualOwner status is 'distributed' but neither owner nor ownerHolons names "
                        "a carrier."
                    ),
                )
            for oindex, carrier in enumerate(owner_holons_raw):
                require_holon(
                    ctx,
                    report,
                    carrier,
                    subject=lid,
                    path=f"{lpath}.residualOwner.ownerHolons[{oindex}]",
                    role="residual ownerHolons entry",
                )
            if owner_holon_raw is not None:
                require_holon(
                    ctx,
                    report,
                    owner_holon_raw,
                    subject=lid,
                    path=f"{lpath}.residualOwner.ownerHolon",
                    role="residual ownerHolon",
                )
            if not residual_evidence:
                report.error(
                    "ResidualOwnerWithoutEvidence",
                    lid,
                    f"{lpath}.residualOwner.evidence",
                    "a distributed residual cites no source for how the residual is carried.",
                )
            carriers = ", ".join(owner_holons_raw) if owner_holons_raw else "unspecified carriers"
            residual_text = str(residual.get("residual") or "").strip().rstrip(".")
            report.add_gap(
                f"CASE-DEYI-{slug}-RESIDUAL",
                gap=(
                    f"The residual recorded at {lid} is distributed across multiple carriers ({carriers}) "
                    "with no single owner"
                    + (f": {residual_text}" if residual_text else "")
                    + "."
                ),
                what_would_fill=(
                    "An allocation of the residual among the carriers (or a named ultimate bearer), with "
                    "the mechanism by which each carries it."
                ),
                blocks=(f"deYi:{holon_id or lid}:residual",),
                gap_type="institutional",
            )
        elif residual_status == "unowned":
            if not residual_evidence:
                report.error(
                    "ResidualOwnerWithoutEvidence",
                    lid,
                    f"{lpath}.residualOwner.evidence",
                    "an unowned residual is recorded without evidence for how the residual is carried.",
                )
            report.warning(
                "UnownedResidual",
                lid,
                f"{lpath}.residualOwner",
                (
                    "the residual is recorded as unowned: no one carries the remaining cost or risk. "
                    "This is a case finding to carry into the analysis."
                ),
            )
            report.add_gap(
                f"CASE-DEYI-{slug}-RESIDUAL",
                gap=(
                    f"The residual recorded at {lid} is unowned"
                    + (
                        f": {str(residual.get('residual')).strip().rstrip('.')}"
                        if residual.get("residual")
                        else ""
                    )
                    + "."
                ),
                what_would_fill=(
                    "A named residual owner and the mechanism by which the cost is carried, or a "
                    "decision that it is genuinely unowned and why."
                ),
                blocks=(f"deYi:{holon_id or lid}:residual",),
                gap_type="institutional",
            )
        elif residual_status == "unknown":
            report.add_gap(
                f"CASE-DEYI-{slug}-RESIDUAL",
                gap=f"Who carries the residual recorded at {lid} is unknown.",
                what_would_fill="A named owner or a documented statement that the residual is unowned.",
                blocks=(f"deYi:{holon_id or lid}:residual",),
                gap_type="institutional",
            )
