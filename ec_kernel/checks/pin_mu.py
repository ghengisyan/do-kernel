"""Pin-mu (牝牡) selection checks.

A pin-mu entry records a selector (牝: the stable core), a selectee (牡: a variation), the
criterion, the outcome (selected / rejected / pending), the direction of selection, and
whether capture is observed. The kernel checks structure and evidence discipline; it does
not decide whether a criterion is the right one or whether a selector is truly independent.
"""

from __future__ import annotations

from typing import Any

from ..models import Context, is_blank, safe_dict, safe_list
from ..results import ModuleReport
from .common import duplicate_ids, gap_slug, require_holon

MODULE = "pin_mu"


def _string_list(value: Any) -> list[str]:
    return [str(v) for v in safe_list(value) if isinstance(v, str) and v.strip()]


def check_pin_mu(ctx: Context, report: ModuleReport) -> None:
    entries = [p for p in safe_list(ctx.payload.get("pinMu")) if isinstance(p, dict)]
    for pid, indices in duplicate_ids(entries).items():
        report.error(
            "DuplicateId",
            pid,
            f"$.pinMu[{indices[0]}].id",
            f"pin-mu id {pid!r} appears {len(indices)} times (indices {indices}).",
        )

    gradient = safe_dict(ctx.payload.get("stabilityGradient"))
    core_selector = gradient.get("coreSelectorHolon")
    core_selector_id = str(core_selector) if core_selector is not None else None

    for index, entry in enumerate(entries):
        pid_raw = entry.get("id")
        pid = str(pid_raw) if pid_raw is not None else f"pinMu[{index}]"
        slug = gap_slug(pid)
        path = f"$.pinMu[{index}]"

        selector = entry.get("selector")
        selector_holon_raw = entry.get("selectorHolon")
        selectee = entry.get("selectee")
        selectee_holon_raw = entry.get("selecteeHolon")
        outcome = entry.get("outcome")
        direction = entry.get("direction")
        selector_scope = entry.get("selectorScope")
        criterion = entry.get("criterion")
        evidence = _string_list(entry.get("evidence"))
        criterion_evidence = _string_list(entry.get("criterionEvidence"))

        # ---- selector / selectee identity -------------------------------------------------
        if is_blank(selector):
            report.error(
                "NoSelector",
                pid,
                f"{path}.selector",
                (
                    "no selector (牝) is named; a pin-mu selection requires a stable core or named "
                    "selector that chooses the variation."
                ),
            )

        selector_holon: str | None = None
        if selector_holon_raw is not None:
            selector_holon = require_holon(
                ctx,
                report,
                selector_holon_raw,
                subject=pid,
                path=f"{path}.selectorHolon",
                role="selectorHolon",
            )
        elif isinstance(selector, str) and selector in ctx.holon_by_id:
            selector_holon = selector

        selectee_holon: str | None = None
        if selectee_holon_raw is not None:
            selectee_holon = require_holon(
                ctx,
                report,
                selectee_holon_raw,
                subject=pid,
                path=f"{path}.selecteeHolon",
                role="selecteeHolon",
            )

        if (
            isinstance(selector, str)
            and isinstance(selectee, str)
            and selector.strip()
            and selector.strip() == selectee.strip()
        ) or (
            selector_holon is not None
            and selectee_holon is not None
            and selector_holon == selectee_holon
        ):
            report.error(
                "SelectorIsSelectee",
                pid,
                path,
                "the selector and the selectee are the same entity; a variation cannot select itself as the stable core.",
            )

        # ---- criterion --------------------------------------------------------------------
        if is_blank(criterion):
            if outcome != "unknown":
                report.error(
                    "SelectionWithoutCriterion",
                    pid,
                    f"{path}.criterion",
                    (
                        "a selection outcome is recorded without a stated criterion; the selector "
                        "must say by what standard the variation was judged."
                    ),
                )
        elif not criterion_evidence:
            report.warning(
                "CriterionWithoutEvidence",
                pid,
                f"{path}.criterionEvidence",
                (
                    "the selection criterion is stated but cites no source; record the basis for the "
                    "criterion (normative criteria may be marked as such in the criterion text)."
                ),
            )

        # ---- outcome / selected / rejected / pending --------------------------------------
        selected = _string_list(entry.get("selected"))
        rejected = _string_list(entry.get("rejected"))
        pending = _string_list(entry.get("pending"))
        outcome_lists = {"selected": selected, "rejected": rejected, "pending": pending}

        membership: dict[str, list[str]] = {}
        for list_name, items in outcome_lists.items():
            for item in items:
                membership.setdefault(item, []).append(list_name)
        for item, names in membership.items():
            if len(names) > 1:
                report.error(
                    "OverlappingSelectionOutcome",
                    pid,
                    path,
                    f"selectee {item!r} appears in more than one outcome list: {sorted(set(names))}.",
                )

        selectee_text = str(selectee) if selectee is not None else ""
        if outcome == "selected" and selectee_text not in selected:
            report.error(
                "UnclassifiedSelectee",
                pid,
                f"{path}.selected",
                f"outcome is 'selected' but the focal selectee {selectee_text!r} is not in the selected list.",
            )
        elif outcome == "rejected" and selectee_text not in rejected:
            report.error(
                "UnclassifiedSelectee",
                pid,
                f"{path}.rejected",
                f"outcome is 'rejected' but the focal selectee {selectee_text!r} is not in the rejected list.",
            )
        elif outcome == "pending" and selectee_text not in pending:
            report.error(
                "UnclassifiedSelectee",
                pid,
                f"{path}.pending",
                f"outcome is 'pending' but the focal selectee {selectee_text!r} is not in the pending list.",
            )
        elif outcome == "mixed":
            nonempty = [name for name, items in outcome_lists.items() if items]
            if len(nonempty) < 2:
                report.error(
                    "OutcomeListMismatch",
                    pid,
                    path,
                    (
                        "outcome is 'mixed' but fewer than two outcome lists are non-empty; a mixed "
                        "outcome needs at least one selection and one rejection/pending."
                    ),
                )
            if selectee_text not in membership:
                report.error(
                    "UnclassifiedSelectee",
                    pid,
                    path,
                    f"outcome is 'mixed' but the focal selectee {selectee_text!r} is not classified in any outcome list.",
                )

        if outcome != "unknown" and not evidence:
            report.error(
                "SelectionWithoutEvidence",
                pid,
                f"{path}.evidence",
                (
                    "a selection outcome is recorded without any source id in evidence; cite the "
                    "record that shows the criterion was applied."
                ),
            )

        # cross-check a theory selectee against the core-periphery theory state
        if selectee_text in ctx.theory_by_id:
            state = ctx.theory_by_id[selectee_text].get("state")
            contradiction: str | None = None
            if outcome == "selected" and state == "rejected":
                contradiction = "outcome 'selected' but the theory state is 'rejected'"
            elif outcome == "rejected" and state == "integrated":
                contradiction = "outcome 'rejected' but the theory state is 'integrated'"
            elif outcome == "pending" and state == "integrated":
                contradiction = "outcome 'pending' but the theory state is 'integrated'"
            if contradiction:
                report.error(
                    "SelectorStateContradiction",
                    pid,
                    path,
                    f"selectee {selectee_text!r} contradicts corePeriphery.theories: {contradiction}.",
                )

        # ---- direction --------------------------------------------------------------------
        if direction == "variation_selects_core":
            if not evidence:
                report.error(
                    "UnsupportedSelectionFinding",
                    pid,
                    f"{path}.direction",
                    "a selector inversion is recorded without evidence.",
                )
            else:
                report.warning(
                    "SelectorInversion",
                    pid,
                    f"{path}.direction",
                    (
                        "the direction of selection is recorded as variation_selects_core: the "
                        "selectee selects or captures the core. This is a case finding to carry into "
                        "the analysis, not a kernel error."
                    ),
                )
        elif direction == "unknown":
            report.add_gap(
                f"CASE-PINMU-{slug}-DIRECTION",
                gap=f"Selection direction for {pid} is unknown: whether the core selects the variation or the variation captures the core is not established.",
                what_would_fill="Evidence about who sets the criterion and who can sanction the selector.",
                blocks=(f"pin-mu direction for {pid}",),
                gap_type="empirical",
            )

        # ---- capture ----------------------------------------------------------------------
        capture = safe_dict(entry.get("capture"))
        capture_status = capture.get("status")
        capture_evidence = _string_list(capture.get("evidence"))
        if capture_status == "observed":
            if not capture_evidence:
                report.error(
                    "UnsupportedSelectionFinding",
                    pid,
                    f"{path}.capture.evidence",
                    "selector capture is recorded as observed without evidence.",
                )
            else:
                report.warning(
                    "SelectorCapture",
                    pid,
                    f"{path}.capture",
                    (
                        "selector capture is recorded as observed: the selectee or another party "
                        "controls the selector's criterion or decision. Carry this into the analysis."
                    ),
                )
        elif capture_status == "not_observed":
            capture_basis = capture.get("basis") if isinstance(capture.get("basis"), str) else ""
            capture_note = capture.get("note") if isinstance(capture.get("note"), str) else ""
            if is_blank(capture_basis) and is_blank(capture_note):
                report.warning(
                    "CaptureAssuranceUnsupported",
                    pid,
                    f"{path}.capture",
                    (
                        "capture is recorded as not observed but neither capture.basis nor capture.note "
                        "says what was checked; citing sources alone is not treated as assurance of an "
                        "absence. State the check (channels, appointments, funding, information flows)."
                    ),
                )
        elif capture_status == "unknown":
            report.add_gap(
                f"CASE-PINMU-{slug}-CAPTURE",
                gap=f"Selector capture for {pid} is unknown.",
                what_would_fill="A check of the selector's decision channels, appointments, funding, or information sources.",
                blocks=(f"pin-mu capture for {pid}",),
                gap_type="empirical",
            )

        if outcome == "unknown":
            report.add_gap(
                f"CASE-PINMU-{slug}-OUTCOME",
                gap=f"Selection outcome for {pid} is unknown: whether the variation was selected, rejected, or is still pending is not established.",
                what_would_fill="The selection record or a later statement of the outcome.",
                blocks=(f"pin-mu outcome for {pid}",),
                gap_type="empirical",
            )

        # ---- selector scope / relation to the declared core --------------------------------
        core_ok = core_selector_id is not None and core_selector_id in ctx.holon_by_id
        selector_holon_ok = selector_holon is not None and selector_holon in ctx.holon_by_id
        is_core = bool(core_ok and selector_holon_ok and selector_holon == core_selector_id)
        is_descendant = bool(
            core_ok
            and selector_holon_ok
            and selector_holon != core_selector_id
            and ctx.is_ancestor(core_selector_id, selector_holon)
        )

        if selector_scope == "core":
            if core_ok and selector_holon_ok and not is_core:
                report.error(
                    "SelectorScopeMismatch",
                    pid,
                    f"{path}.selectorScope",
                    (
                        f"selectorScope is 'core' but selectorHolon is {selector_holon}, not the "
                        f"declared stability-gradient core {core_selector_id}."
                    ),
                )
        elif selector_scope == "delegated":
            if not selector_holon_ok:
                report.warning(
                    "SelectorScopeUnspecified",
                    pid,
                    f"{path}.selectorScope",
                    (
                        "selectorScope is 'delegated' but no selectorHolon is given; the delegation from "
                        "the declared core cannot be checked."
                    ),
                )
            elif core_ok and not is_descendant:
                report.error(
                    "SelectorScopeMismatch",
                    pid,
                    f"{path}.selectorScope",
                    (
                        f"selectorScope is 'delegated' but selectorHolon {selector_holon} is not a "
                        f"descendant of the declared core {core_selector_id}."
                    ),
                )
        elif selector_scope == "external":
            if core_ok and selector_holon_ok and (is_core or is_descendant):
                report.error(
                    "SelectorScopeMismatch",
                    pid,
                    f"{path}.selectorScope",
                    (
                        f"selectorScope is 'external' but selectorHolon {selector_holon} is the declared "
                        f"core {core_selector_id} or a descendant of it."
                    ),
                )
            report.add_gap(
                f"CASE-PINMU-{slug}-EXTERNAL",
                gap=(
                    f"Selection {pid} has an external selector ({entry.get('selector')}): the selector "
                    "is outside the declared core and its delegation. The core's own selection criterion "
                    "is not what is being checked for this relation."
                ),
                what_would_fill=(
                    "An account of how the external selector's criterion relates to the core's "
                    "criterion (e.g. the external actor selecting the variation that the core then "
                    "rejects), and evidence for the external decision."
                ),
                blocks=(f"pin-mu external selection {pid}",),
                gap_type="empirical",
            )
        elif selector_holon_ok and core_ok:
            if not is_core and not is_descendant:
                report.warning(
                    "SelectorOutsideDeclaredCore",
                    pid,
                    f"{path}.selectorHolon",
                    (
                        f"selector {selector_holon} is neither the declared stability-gradient core "
                        f"{core_selector_id} nor a descendant of it; verify that this is a delegated "
                        "nested selection rather than a competing selector."
                    ),
                )
        elif selector_holon is None:
            report.warning(
                "SelectorScopeUnspecified",
                pid,
                f"{path}.selectorScope",
                (
                    "no selectorHolon and no selectorScope is given; state selectorScope "
                    "('core', 'delegated', or 'external') so the selector's relation to the declared "
                    "core can be checked. An external selector may leave selectorHolon null and set "
                    "selectorScope='external'."
                ),
            )
