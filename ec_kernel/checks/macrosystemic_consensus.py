"""Macrosystemic consensus (宏观系体 / 文明律) checks.

The macrosystem (MS) is the highest holon. Its consensus claims are classified core, contested,
or periphery; SISO holds that output sovereignty cannot exceed input sovereignty; its f(2)
because-field is the union of agent f(2)s plus systemic reactions (or an evidenced MS-native
causal model) — one agent's f(2) may not be presented as the MS f(2); and a foreign "why" is
not imported without translation.
"""

from __future__ import annotations

from typing import Any

from ..models import STATUS_RANK, Context, is_blank, safe_dict, safe_list
from ..results import ModuleReport
from .common import duplicate_ids, gap_slug, require_holon

MODULE = "macrosystemic_consensus"


def _string_list(value: Any) -> list[str]:
    return [str(v) for v in safe_list(value) if isinstance(v, str) and v.strip()]


def _unique(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def check_macrosystemic_consensus(ctx: Context, report: ModuleReport) -> None:
    ms = safe_dict(ctx.payload.get("macrosystemicConsensus"))
    path = "$.macrosystemicConsensus"
    claims = [c for c in safe_list(ms.get("claims")) if isinstance(c, dict)]
    regions = safe_dict(ms.get("regions"))

    for cid, indices in duplicate_ids(claims).items():
        report.error(
            "DuplicateId",
            cid,
            f"{path}.claims[{indices[0]}].id",
            f"MS claim id {cid!r} appears {len(indices)} times.",
        )

    claim_by_id = {str(c.get("id")): c for c in claims if c.get("id") is not None}

    # ---- region partition -------------------------------------------------------------------
    region_membership: dict[str, list[str]] = {}
    for region in ("core", "contested", "periphery"):
        for index, ref in enumerate(_string_list(regions.get(region))):
            if ref not in claim_by_id:
                report.error(
                    "DanglingMsClaimRef",
                    "regions",
                    f"{path}.regions.{region}[{index}]",
                    f"region list {region!r} cites {ref!r}, which is not a declared MS claim.",
                )
                continue
            region_membership.setdefault(ref, []).append(region)
            declared_region = claim_by_id[ref].get("region")
            if declared_region != region:
                report.error(
                    "MsRegionMismatch",
                    ref,
                    f"{path}.regions.{region}[{index}]",
                    (
                        f"claim {ref} declares region={declared_region!r} but is listed under "
                        f"regions.{region}; the region field and the region lists must agree."
                    ),
                )

    for cid, names in region_membership.items():
        if len(names) > 1:
            report.error(
                "MsClaimInMultipleRegions",
                cid,
                f"{path}.regions",
                f"claim {cid} appears in more than one region list: {names}.",
            )

    for index, claim in enumerate(claims):
        cid = str(claim.get("id")) if claim.get("id") is not None else f"claims[{index}]"
        cpath = f"{path}.claims[{index}]"
        if cid not in region_membership:
            report.error(
                "UnclassifiedMsClaim",
                cid,
                f"{cpath}.region",
                f"claim {cid} is not listed in regions.core, regions.contested, or regions.periphery.",
            )

        region = claim.get("region")
        confidence = claim.get("confidence")
        status = claim.get("status")
        evidence = _string_list(claim.get("evidence"))

        if region == "core":
            if status == "unknown":
                report.error(
                    "MsUnknownCoreClaim",
                    cid,
                    f"{cpath}.status",
                    f"MS claim {cid} is in the core while status='unknown'; a core consensus claim cannot be Unknown and core at once.",
                )
            elif status == "alleged":
                report.warning(
                    "MsAllegedCoreClaim",
                    cid,
                    f"{cpath}.status",
                    f"MS claim {cid} is in the core but only alleged; verify it or move it out of the core.",
                )
            if confidence != "high":
                report.warning(
                    "MsWeakCoreClaim",
                    cid,
                    f"{cpath}.confidence",
                    f"MS claim {cid} is in the core with confidence {confidence!r}; the consensus core is the high-confidence region.",
                )
            if not evidence and not (status in {"verified", "reported"} or confidence == "high"):
                report.error(
                    "MsCoreClaimWithoutEvidence",
                    cid,
                    f"{cpath}.evidence",
                    f"MS core claim {cid} cites no source.",
                )
        if confidence == "high" and status == "alleged":
            report.warning(
                "MsHighConfidenceAlleged",
                cid,
                f"{cpath}",
                f"MS claim {cid} is high-confidence but only alleged; lower the confidence or verify the claim.",
            )

        # A contested claim that is alleged/unknown is an open factual question and becomes a
        # case gap. A verified/reported claim in the contested region records an interpretive
        # contest, not a factual Unknown, and does not inflate the gap register.
        if region == "contested" and status in {"alleged", "unknown"}:
            report.add_gap(
                f"CASE-MS-CONTESTED-{gap_slug(cid)}",
                gap=f"MS claim {cid} is contested: {claim.get('statement')}",
                what_would_fill="Evidence or a qualification that resolves the contest between the core and this claim.",
                blocks=(f"MS claim {cid}",),
                gap_type="empirical",
            )

    if not _string_list(regions.get("core")):
        report.warning(
            "NoMsCoreClaims",
            "macrosystemicConsensus",
            f"{path}.regions.core",
            "no MS claim is classified as core; the macrosystemic consensus has no core claim.",
        )
        report.add_gap(
            "CASE-MS-CORE",
            gap="No MS claim is classified as core; the macrosystemic consensus has no core claim.",
            what_would_fill="At least one verified, high-confidence core claim with evidence, or a statement that the MS has no core consensus.",
            blocks=("MS consensus core",),
            gap_type="empirical",
        )
    if not _string_list(regions.get("periphery")):
        report.add_gap(
            "CASE-MS-PERIPHERY",
            gap="No MS claim is classified as periphery; the MS sensor side of the consensus is empty.",
            what_would_fill="Low-confidence peripheral claims from the MS sensor, with sources, or a statement that the periphery is silent.",
            blocks=("MS consensus periphery",),
            gap_type="empirical",
        )

    # ---- SISO --------------------------------------------------------------------------------
    siso = safe_dict(ms.get("siso"))
    input_side = safe_dict(siso.get("input"))
    output_side = safe_dict(siso.get("output"))
    input_status = input_side.get("status")
    output_status = output_side.get("status")
    input_evidence = _string_list(input_side.get("evidence"))
    output_evidence = _string_list(output_side.get("evidence"))

    if input_status != "unknown" and not input_evidence:
        report.error(
            "SisoWithoutEvidence",
            "macrosystemicConsensus",
            f"{path}.siso.input.evidence",
            "the SISO input is not unknown but cites no source.",
        )
    if output_status != "unknown" and not output_evidence:
        report.error(
            "SisoWithoutEvidence",
            "macrosystemicConsensus",
            f"{path}.siso.output.evidence",
            "the SISO output is not unknown but cites no source.",
        )
    input_rank = STATUS_RANK.get(str(input_status), 0)
    output_rank = STATUS_RANK.get(str(output_status), 0)
    if output_rank > input_rank:
        report.error(
            "SisoOverclaim",
            "macrosystemicConsensus",
            f"{path}.siso",
            (
                f"SISO overclaim: input status is {input_status!r} but output status is "
                f"{output_status!r}; output sovereignty cannot exceed input sovereignty."
            ),
        )
    if input_status == "unknown" or output_status == "unknown":
        report.add_gap(
            "CASE-MS-SISO",
            gap=(
                "SISO is not verified: input status is "
                f"{input_status!r} and output status is {output_status!r}."
            ),
            what_would_fill="Evidence for the input record and for what the output can stand behind, with the SISO ordering stated.",
            blocks=("SISO",),
            gap_type="empirical",
        )

    # ---- MS f(2) -----------------------------------------------------------------------------
    f2 = safe_dict(ms.get("f2"))
    basis = f2.get("basis")
    agent_f2s = [a for a in safe_list(f2.get("agentF2s")) if isinstance(a, dict)]
    systemic = _string_list(f2.get("systemicReactions"))
    union = _string_list(f2.get("msF2Union"))
    claims_complete = f2.get("claimsComplete")
    f2_evidence = _string_list(f2.get("evidence"))

    if not f2_evidence:
        report.error(
            "MsF2WithoutEvidence",
            "macrosystemicConsensus",
            f"{path}.f2.evidence",
            "the MS f(2) construction cites no source.",
        )

    agent_holons: list[str] = []
    expected_reactions: list[str] = []
    for aindex, agent in enumerate(agent_f2s):
        agent_holon_raw = agent.get("agentHolon")
        agent_holon = require_holon(
            ctx,
            report,
            agent_holon_raw,
            subject="macrosystemicConsensus",
            path=f"{path}.f2.agentF2s[{aindex}].agentHolon",
            role="agentHolon",
        )
        if agent_holon is not None:
            agent_holons.append(agent_holon)
        reactions = _string_list(agent.get("reactions"))
        expected_reactions.extend(reactions)
        if not _string_list(agent.get("evidence")):
            report.error(
                "AgentF2WithoutEvidence",
                agent_holon or f"agentF2s[{aindex}]",
                f"{path}.f2.agentF2s[{aindex}].evidence",
                f"agent f(2) #{aindex} cites no source for its reactions.",
            )

    for hid, count in {h: agent_holons.count(h) for h in set(agent_holons)}.items():
        if count > 1:
            report.warning(
                "DuplicateAgentF2",
                hid,
                f"{path}.f2.agentF2s",
                f"agent holon {hid} appears {count} times in agentF2s; merge its reactions into one perspective.",
            )

    distinct_agents = set(agent_holons)
    if basis == "union" and len(distinct_agents) < 2:
        report.error(
            "SinglePerspectiveAsMsF2",
            "macrosystemicConsensus",
            f"{path}.f2",
            (
                "MS f(2) is declared as a union but lists fewer than two distinct agent perspectives "
                f"({sorted(distinct_agents)}); one agent's f(2) may not be presented as the MS f(2)."
            ),
        )

    if basis == "ms_native":
        if is_blank(f2.get("causalModel")):
            report.error(
                "MsNativeF2Unsupported",
                "macrosystemicConsensus",
                f"{path}.f2.causalModel",
                "MS f(2) is declared ms_native without a named causal model; an MS-native because-field requires a model of the system's causal structure.",
            )

    expected_reactions = _unique(expected_reactions + systemic)
    union_set = set(union)
    expected_set = set(expected_reactions)
    missing = [r for r in expected_reactions if r not in union_set]
    extra = [r for r in union if r not in expected_set]

    if missing:
        if claims_complete is True:
            report.error(
                "IncompleteMsF2",
                "macrosystemicConsensus",
                f"{path}.f2.msF2Union",
                (
                    "claimsComplete is true but msF2Union omits reactions from agent f(2)s or "
                    f"systemicReactions: {missing}."
                ),
            )
        else:
            report.warning(
                "PerspectiveTruncation",
                "macrosystemicConsensus",
                f"{path}.f2.msF2Union",
                (
                    "msF2Union omits reactions present in agent f(2)s or systemicReactions "
                    f"({missing}); this is a perspective truncation, recorded as a case gap."
                ),
            )
            report.add_gap(
                "CASE-MS-PERSPECTIVE",
                gap=(
                    "MS f(2) is truncated: msF2Union omits reactions from the recorded agent f(2)s or "
                    f"systemic reactions ({missing})."
                ),
                what_would_fill="The missing reactions, or a statement of why they are excluded from the MS because-field.",
                blocks=("MS f(2) completeness",),
                gap_type="empirical",
            )
    elif claims_complete is not True:
        report.add_gap(
            "CASE-MS-PERSPECTIVE",
            gap=(
                "claimsComplete is false: the payload does not claim that msF2Union is complete; "
                "unrecorded agent perspectives or systemic reactions may exist."
            ),
            what_would_fill=(
                "A complete inventory of agent perspectives and systemic reactions (or a statement of "
                "what is excluded and why), with claimsComplete set to true only when the union is "
                "claimed complete."
            ),
            blocks=("MS f(2) completeness",),
            gap_type="empirical",
        )
    if extra:
        report.warning(
            "UnlabeledMsF2Reaction",
            "macrosystemicConsensus",
            f"{path}.f2.msF2Union",
            (
                "msF2Union contains reactions not attributed to any agent f(2) or to "
                f"systemicReactions: {extra}; attribute them or add them to systemicReactions."
            ),
        )
    if not systemic:
        report.warning(
            "NoSystemicReactions",
            "macrosystemicConsensus",
            f"{path}.f2.systemicReactions",
            (
                "no systemic reactions are recorded; the MS because-field should include effects no "
                "single agent intends, not only the union of agent intentions."
            ),
        )

    # ---- foreign "why" imports ----------------------------------------------------------------
    imports = [w for w in safe_list(ms.get("whyImports")) if isinstance(w, dict)]
    for wid, indices in duplicate_ids(imports).items():
        report.error(
            "DuplicateId",
            wid,
            f"{path}.whyImports[{indices[0]}].id",
            f"why-import id {wid!r} appears {len(indices)} times.",
        )
    for windex, item in enumerate(imports):
        wid = str(item.get("id")) if item.get("id") is not None else f"whyImports[{windex}]"
        wpath = f"{path}.whyImports[{windex}]"
        if item.get("translated") is not True:
            report.error(
                "UntranslatedForeignWhy",
                wid,
                f"{wpath}.translated",
                (
                    f"foreign why {wid} is imported without translation; state how the imported "
                    "explanation is rendered in this case's coordination terms (or drop it)."
                ),
            )
        elif is_blank(item.get("translation")):
            report.error(
                "EmptyWhyTranslation",
                wid,
                f"{wpath}.translation",
                f"foreign why {wid} is marked translated but gives no translation.",
            )
        if not _string_list(item.get("evidence")):
            report.error(
                "WhyImportWithoutEvidence",
                wid,
                f"{wpath}.evidence",
                f"foreign why {wid} cites no source for the imported explanation.",
            )
