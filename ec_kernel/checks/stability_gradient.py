"""Stability gradient (央化) checks.

The stability gradient says a stable, low-entropy core selector (牝) arbitrages the difference
between itself and unstable, mutating peripheral selectees (牡), integrating variations that
help it adapt. The kernel checks that the core is the low-entropy side, that arbitration is
stated, that integration is evidenced, and that a "core" which only suppresses variation is
surfaced. It does not decide whether an integration was adaptive.
"""

from __future__ import annotations

from typing import Any

from ..models import Context, safe_dict, safe_list
from ..results import ModuleReport
from .common import duplicate_ids, gap_slug, require_holon

MODULE = "stability_gradient"


def _string_list(value: Any) -> list[str]:
    return [str(v) for v in safe_list(value) if isinstance(v, str) and v.strip()]


def check_stability_gradient(ctx: Context, report: ModuleReport) -> None:
    gradient = safe_dict(ctx.payload.get("stabilityGradient"))
    path = "$.stabilityGradient"
    direction = gradient.get("gradientDirection")
    core_entropy = gradient.get("coreEntropy")
    evidence = _string_list(gradient.get("evidence"))

    # top-level evidence supports the gradient claim
    if not evidence:
        report.error(
            "GradientWithoutEvidence",
            "stabilityGradient",
            f"{path}.evidence",
            "the stability-gradient claim cites no source; record the evidence that the core is low-entropy and arbitrages variation.",
        )

    core_selector = gradient.get("coreSelectorHolon")
    core_id = require_holon(
        ctx, report, core_selector, subject="stabilityGradient", path=f"{path}.coreSelectorHolon", role="coreSelectorHolon"
    )

    # ---- core entropy ---------------------------------------------------------------------
    if direction == "core_to_periphery":
        if core_entropy == "high":
            report.error(
                "CoreNotLowEntropy",
                "stabilityGradient",
                f"{path}.coreEntropy",
                "gradientDirection is core_to_periphery but the core is declared high-entropy; the stable core must be the low-entropy selector.",
            )
        elif core_entropy == "medium":
            report.warning(
                "CoreEntropyNotLow",
                "stabilityGradient",
                f"{path}.coreEntropy",
                (
                    "gradientDirection is core_to_periphery and the core is declared medium-entropy; "
                    "the gradient is weak/relative rather than a clear low-entropy core vs mutating "
                    "periphery. Record the basis or strengthen the evidence (soft finding, not a hard error)."
                ),
            )
        elif core_entropy == "unknown":
            report.add_gap(
                "CASE-GRAD-CORE",
                gap="Core entropy is unknown: the low-entropy core side of the stability gradient is not established.",
                what_would_fill="Evidence of the core's variation rate or a stated basis for calling it low-entropy.",
                blocks=("stability gradient",),
                gap_type="empirical",
            )
    elif core_entropy == "unknown":
        report.add_gap(
            "CASE-GRAD-CORE",
            gap="Core entropy is unknown: the low-entropy core side of the stability gradient is not established.",
            what_would_fill="Evidence of the core's variation rate or a stated basis for calling it low-entropy.",
            blocks=("stability gradient",),
            gap_type="empirical",
        )

    # ---- periphery ------------------------------------------------------------------------
    periphery = [p for p in safe_list(gradient.get("periphery")) if isinstance(p, dict)]
    if not periphery:
        report.error(
            "NoPeriphery",
            "stabilityGradient",
            f"{path}.periphery",
            "no peripheral variation source is recorded; a stability gradient needs both a core and a mutating periphery.",
        )
    for pid, indices in duplicate_ids(periphery).items():
        report.error(
            "DuplicateId",
            pid,
            f"{path}.periphery[{indices[0]}].id",
            f"periphery id {pid!r} appears {len(indices)} times.",
        )
    for pindex, item in enumerate(periphery):
        p_id = str(item.get("id")) if item.get("id") is not None else f"periphery[{pindex}]"
        p_path = f"{path}.periphery[{pindex}]"
        if item.get("holon") is not None:
            require_holon(
                ctx, report, item.get("holon"), subject=p_id, path=f"{p_path}.holon", role="periphery holon"
            )
        item_evidence = _string_list(item.get("evidence"))
        if not item_evidence:
            report.error(
                "PeripheryWithoutEvidence",
                p_id,
                f"{p_path}.evidence",
                f"periphery variation {p_id} cites no source.",
            )
        entropy = item.get("entropy")
        if entropy == "low" and direction == "core_to_periphery":
            report.warning(
                "PeripheryNotMutating",
                p_id,
                f"{p_path}.entropy",
                (
                    f"periphery variation {p_id} is declared low-entropy while the gradient is "
                    "declared core_to_periphery; the periphery side is not mutating."
                ),
            )
        elif entropy == "unknown":
            report.add_gap(
                f"CASE-GRAD-PERIPHERY-{gap_slug(p_id)}",
                gap=f"Entropy of periphery variation {p_id} is unknown.",
                what_would_fill="Evidence of the variation rate or turnover of this peripheral source.",
                blocks=(f"stability gradient periphery {p_id}",),
                gap_type="empirical",
            )

    # ---- arbitration ----------------------------------------------------------------------
    arbitration = safe_dict(gradient.get("arbitration"))
    mode = arbitration.get("mode")
    arbitration_evidence = _string_list(arbitration.get("evidence"))
    if mode != "unknown" and not arbitration_evidence:
        report.error(
            "ArbitrationWithoutEvidence",
            "stabilityGradient",
            f"{path}.arbitration.evidence",
            "the arbitration mechanism is claimed but cites no source.",
        )
    if mode == "unknown":
        report.add_gap(
            "CASE-GRAD-ARBITRATION",
            gap="Arbitration mode is unknown: whether the core integrates, suppresses, or mixes peripheral variation is not established.",
            what_would_fill="Evidence of how variation is tested and what happens to rejected variations.",
            blocks=("stability gradient arbitration",),
            gap_type="empirical",
        )

    integrated = [i for i in safe_list(gradient.get("integrated")) if isinstance(i, dict)]
    if mode in {"integration", "mixed"} and not integrated:
        report.error(
            "IntegrationClaimWithoutIntegration",
            "stabilityGradient",
            f"{path}.integrated",
            (
                f"arbitration mode is {mode!r} but no integrated variation is recorded; integration "
                "must name what was actually integrated, not only that integration occurred."
            ),
        )
    for iindex, item in enumerate(integrated):
        i_label = str(item.get("variation")) if item.get("variation") is not None else f"integrated[{iindex}]"
        if not _string_list(item.get("evidence")):
            report.error(
                "IntegratedWithoutEvidence",
                i_label,
                f"{path}.integrated[{iindex}].evidence",
                f"integrated variation {i_label!r} cites no source.",
            )

    # ---- suppression ----------------------------------------------------------------------
    suppression = safe_dict(gradient.get("suppression"))
    suppression_status = suppression.get("status")
    suppression_evidence = _string_list(suppression.get("evidence"))
    if suppression_status != "unknown" and not suppression_evidence:
        report.error(
            "SuppressionWithoutEvidence",
            "stabilityGradient",
            f"{path}.suppression.evidence",
            "a suppression status is recorded without evidence.",
        )
    if suppression_status == "unknown":
        report.add_gap(
            "CASE-GRAD-SUPPRESSION-STATUS",
            gap="Suppression status is unknown: whether peripheral variation is suppressed is not established.",
            what_would_fill="Evidence on what happens to rejected variations and whether they are recorded or silenced.",
            blocks=("stability gradient suppression",),
            gap_type="empirical",
        )
    if suppression_status in {"some", "pervasive"} and mode == "integration":
        report.warning(
            "SuppressionContradictsIntegrationMode",
            "stabilityGradient",
            f"{path}.suppression",
            (
                f"suppression is recorded as {suppression_status!r} but the arbitration mode is "
                "'integration'; record a mixed mode or explain how both are present."
            ),
        )
    merely_suppresses = (mode == "suppression" or suppression_status == "pervasive") and not integrated
    if merely_suppresses:
        report.warning(
            "CoreMerelySuppresses",
            "stabilityGradient",
            f"{path}",
            (
                "the core is recorded as suppressing peripheral variation with no integrated "
                "variation; 央化 requires arbitrage/integration, not mere suppression. Carry this "
                "into the analysis as a case finding."
            ),
        )
        report.add_gap(
            "CASE-GRAD-SUPPRESSION",
            gap=(
                "Peripheral variation is recorded as suppressed with no integration; whether the core "
                "arbitrages variation at all is unresolved."
            ),
            what_would_fill=(
                "A record of at least one variation that was tested, qualified, and integrated, or "
                "confirmation that the core only suppresses."
            ),
            blocks=("stability gradient integration",),
            gap_type="empirical",
        )
    elif suppression_status == "pervasive":
        report.warning(
            "PervasiveSuppression",
            "stabilityGradient",
            f"{path}.suppression",
            "pervasive suppression is recorded alongside integration; carry the suppression into the analysis as a finding.",
        )
    if mode == "suppression" and integrated:
        report.warning(
            "SuppressionWithIntegration",
            "stabilityGradient",
            f"{path}.arbitration",
            "arbitration mode is 'suppression' but integrated variations are also recorded; use mode 'mixed' or separate the mechanisms.",
        )

    # ---- direction ------------------------------------------------------------------------
    if direction == "inverted":
        report.warning(
            "GradientInversion",
            "stabilityGradient",
            f"{path}.gradientDirection",
            (
                "the stability gradient is recorded as inverted: the periphery selects or dominates "
                "the core. This is a case finding, not a kernel error."
            ),
        )
    elif direction == "flat":
        report.warning(
            "FlatGradient",
            "stabilityGradient",
            f"{path}.gradientDirection",
            "the stability gradient is recorded as flat: no low-entropy core vs mutating periphery distinction is established.",
        )
    elif direction == "unknown":
        report.add_gap(
            "CASE-GRAD-DIRECTION",
            gap="Stability-gradient direction is unknown: whether the core selects the periphery, the gradient is inverted, or it is flat is not established.",
            what_would_fill="Evidence on which side sets the criterion and which side varies.",
            blocks=("stability gradient direction",),
            gap_type="empirical",
        )
