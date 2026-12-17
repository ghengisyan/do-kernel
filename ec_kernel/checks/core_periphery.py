"""Core-periphery checks (现实 / 现象 / 理论 / 论理).

The consensus core (现实) is high-confidence; peripheral phenomena (现象) are low-confidence
and often contradictory; theories (理论) are propositions grounded in phenomena; 论理 is the
dialogical consolidation by which a theory travels into the core. The kernel checks the
structure: confidence and evidence, reference integrity, the path from periphery to core,
contradiction handling, premature consensus, a calcified sensor, and over-absorption.
"""

from __future__ import annotations

from typing import Any

from ..models import Context, safe_dict, safe_list
from ..results import ModuleReport
from .common import duplicate_ids, gap_slug

MODULE = "core_periphery"


def _string_list(value: Any) -> list[str]:
    return [str(v) for v in safe_list(value) if isinstance(v, str) and v.strip()]


def check_core_periphery(ctx: Context, report: ModuleReport) -> None:
    cp = safe_dict(ctx.payload.get("corePeriphery"))
    path = "$.corePeriphery"
    core = [c for c in safe_list(cp.get("consensusCore")) if isinstance(c, dict)]
    phenomena = [p for p in safe_list(cp.get("peripheralPhenomena")) if isinstance(p, dict)]
    theories = [t for t in safe_list(cp.get("theories")) if isinstance(t, dict)]
    paths = [p for p in safe_list(cp.get("pathToCore")) if isinstance(p, dict)]
    contradictions = [c for c in safe_list(cp.get("contradictions")) if isinstance(c, dict)]
    top_evidence = _string_list(cp.get("evidence"))

    core_ids = {str(c.get("id")) for c in core if c.get("id") is not None}
    phen_ids = {str(p.get("id")) for p in phenomena if p.get("id") is not None}
    theory_ids = {str(t.get("id")) for t in theories if t.get("id") is not None}
    all_claim_ids = core_ids | phen_ids | theory_ids

    # ---- ids unique across the core-periphery namespace -------------------------------------
    seen_ids: dict[str, tuple[str, int]] = {}
    for group, items in (
        ("consensusCore", core),
        ("peripheralPhenomena", phenomena),
        ("theories", theories),
        ("pathToCore", paths),
        ("contradictions", contradictions),
    ):
        for index, item in enumerate(items):
            item_id = item.get("id")
            if item_id is None:
                continue
            key = str(item_id)
            if key in seen_ids:
                first_group, first_index = seen_ids[key]
                report.error(
                    "DuplicateId",
                    key,
                    f"{path}.{group}[{index}].id",
                    (
                        f"id {key!r} is used in both {first_group}[{first_index}] and {group}[{index}]; "
                        "core, phenomena, theories, paths, and contradictions share one id space."
                    ),
                )
            else:
                seen_ids[key] = (group, index)

    # ---- consensus core (现实) --------------------------------------------------------------
    if not core:
        report.warning(
            "NoConsensusCore",
            "corePeriphery",
            f"{path}.consensusCore",
            "no consensus-core proposition is recorded; the case does not say what 现实 currently holds.",
        )
        report.add_gap(
            "CASE-CP-CORE",
            gap="No consensus-core (现实) proposition is recorded; the case does not establish what the core currently holds.",
            what_would_fill="At least one core proposition with a confidence label and evidence, or an explicit statement that no consensus core exists.",
            blocks=("core-periphery structure",),
            gap_type="empirical",
        )

    for index, item in enumerate(core):
        cid = str(item.get("id")) if item.get("id") is not None else f"consensusCore[{index}]"
        item_path = f"{path}.consensusCore[{index}]"
        confidence = item.get("confidence")
        status = item.get("status")
        evidence = _string_list(item.get("evidence"))
        if status == "unknown":
            report.error(
                "UnknownCoreClaim",
                cid,
                f"{item_path}.status",
                f"core proposition {cid} is recorded as status='unknown'; a consensus-core claim cannot be Unknown and core at once.",
            )
        elif status == "alleged":
            report.warning(
                "AllegedCoreClaim",
                cid,
                f"{item_path}.status",
                f"core proposition {cid} is only alleged; a high-confidence core should rest on verified or evidenced claims.",
            )
        if confidence != "high":
            report.warning(
                "WeakConsensusCore",
                cid,
                f"{item_path}.confidence",
                (
                    f"core proposition {cid} has confidence {confidence!r}; 现实 is the high-confidence "
                    "core of the consensus. A low/medium core claim is a warning sign of premature or weak consensus."
                ),
            )
        if not evidence and not (confidence == "high" or status in {"verified", "reported"}):
            report.error(
                "CoreClaimWithoutEvidence",
                cid,
                f"{item_path}.evidence",
                f"core proposition {cid} cites no source.",
            )

    # ---- peripheral phenomena (现象) -------------------------------------------------------
    if not phenomena:
        report.warning(
            "NoPeripheralPhenomena",
            "corePeriphery",
            f"{path}.peripheralPhenomena",
            "no peripheral phenomenon is recorded; the sensor side of the core-periphery structure is empty.",
        )
        report.add_gap(
            "CASE-CP-PHENOMENA",
            gap="No peripheral phenomena (现象) are recorded; the case has no sensor data feeding the core.",
            what_would_fill="Emerging observations from one or more peripheral sources, with status and evidence, or an explicit statement that the sensor is silent.",
            blocks=("core-periphery sensor",),
            gap_type="empirical",
        )

    for index, item in enumerate(phenomena):
        p_id = str(item.get("id")) if item.get("id") is not None else f"peripheralPhenomena[{index}]"
        item_path = f"{path}.peripheralPhenomena[{index}]"
        if item.get("status") == "unknown":
            report.add_gap(
                f"CASE-CP-PHENOMENON-{gap_slug(p_id)}",
                gap=f"Peripheral phenomenon {p_id} has status='unknown': whether the phenomenon occurred or what it shows is not established.",
                what_would_fill="A direct record or corroborating source for the phenomenon.",
                blocks=(f"phenomenon {p_id}",),
                gap_type="empirical",
            )

    # ---- theories (理论) --------------------------------------------------------------------
    if not theories:
        report.warning(
            "NoTheories",
            "corePeriphery",
            f"{path}.theories",
            "no theory is recorded; phenomena are not yet consolidated into any proposition.",
        )
        report.add_gap(
            "CASE-CP-THEORIES",
            gap="No theories (理论) are recorded; the path from phenomena to the core is not populated.",
            what_would_fill="Candidate theories grounded in the peripheral phenomena, with confidence, state, and evidence.",
            blocks=("periphery-to-core path",),
            gap_type="empirical",
        )

    completed_via: set[str] = set()
    for index, item in enumerate(theories):
        tid = str(item.get("id")) if item.get("id") is not None else f"theories[{index}]"
        item_path = f"{path}.theories[{index}]"
        from_phenomena = _string_list(item.get("fromPhenomena"))
        if not from_phenomena:
            report.error(
                "TheoryWithoutPhenomenon",
                tid,
                f"{item_path}.fromPhenomena",
                f"theory {tid} names no grounding phenomenon.",
            )
        for ref in from_phenomena:
            if ref not in phen_ids:
                report.error(
                    "DanglingPhenomenonRef",
                    tid,
                    f"{item_path}.fromPhenomena",
                    f"theory {tid} cites phenomenon {ref!r}, which is not declared in peripheralPhenomena.",
                )
        if item.get("state") == "unknown":
            report.add_gap(
                f"CASE-CP-THEORY-{gap_slug(tid)}",
                gap=f"State of theory {tid} is unknown: whether it is a candidate, contested, integrated, or rejected is not established.",
                what_would_fill="The selection record or the path-to-core status for this theory.",
                blocks=(f"theory {tid}",),
                gap_type="empirical",
            )

    # ---- paths to the core (论理) -----------------------------------------------------------
    for index, item in enumerate(paths):
        path_id = str(item.get("id")) if item.get("id") is not None else f"pathToCore[{index}]"
        item_path = f"{path}.pathToCore[{index}]"
        from_ref = item.get("from")
        to_ref = item.get("to")
        via_ref = item.get("via")
        status = item.get("status")
        evidence = _string_list(item.get("evidence"))

        if from_ref is not None and str(from_ref) not in phen_ids:
            report.error(
                "DanglingPhenomenonRef",
                path_id,
                f"{item_path}.from",
                f"path {path_id} starts from {from_ref!r}, which is not a declared phenomenon.",
            )
        if to_ref is not None and str(to_ref) not in core_ids:
            report.error(
                "DanglingCoreRef",
                path_id,
                f"{item_path}.to",
                f"path {path_id} ends at {to_ref!r}, which is not a declared consensus-core item.",
            )
        if via_ref is not None and str(via_ref) not in theory_ids:
            report.error(
                "DanglingTheoryRef",
                path_id,
                f"{item_path}.via",
                f"path {path_id} consolidates through {via_ref!r}, which is not a declared theory.",
            )
        elif (
            via_ref is not None
            and from_ref is not None
            and str(via_ref) in ctx.theory_by_id
            and str(from_ref) in phen_ids
        ):
            via_theory = ctx.theory_by_id[str(via_ref)]
            if str(from_ref) not in _string_list(via_theory.get("fromPhenomena")):
                report.warning(
                    "PathPhenomenonNotInTheory",
                    path_id,
                    f"{item_path}.from",
                    (
                        f"path {path_id} starts from phenomenon {from_ref} through theory {via_ref}, "
                        f"but {via_ref}.fromPhenomena does not include {from_ref}; a path should "
                        "consolidate a phenomenon the theory is grounded in."
                    ),
                )
        if not evidence:
            report.error(
                "PathWithoutEvidence",
                path_id,
                f"{item_path}.evidence",
                f"path {path_id} cites no source for the consolidation.",
            )
        if status == "completed":
            if via_ref is None:
                report.warning(
                    "CompletedPathWithoutTheory",
                    path_id,
                    f"{item_path}.via",
                    (
                        f"path {path_id} is completed without naming a theory; 论理 consolidates a "
                        "theory into the core, so record the theory (via) or explain the shortcut."
                    ),
                )
            else:
                via_id = str(via_ref)
                if via_id in ctx.theory_by_id:
                    completed_via.add(via_id)
                    state = ctx.theory_by_id[via_id].get("state")
                    if state != "integrated":
                        report.error(
                            "CompletedPathTheoryNotIntegrated",
                            path_id,
                            f"{item_path}.via",
                            (
                                f"path {path_id} is completed through theory {via_id}, but that theory's "
                                f"state is {state!r}; a completed path requires the theory to be integrated."
                            ),
                        )
        elif status in {"open", "blocked", "unknown"}:
            report.add_gap(
                f"CASE-CP-PATH-{gap_slug(path_id)}",
                gap=(
                    f"Path {path_id} from {from_ref} to {to_ref} is {status}: the periphery-to-core "
                    "consolidation is not complete."
                ),
                what_would_fill=(
                    "Evidence that the theory was tested and consolidated into the core, or a statement "
                    "that the path is blocked and why."
                ),
                blocks=(f"path {path_id}",),
                gap_type="empirical",
            )

    if theory_ids and not paths:
        report.warning(
            "NoPathToCore",
            "corePeriphery",
            f"{path}.pathToCore",
            "theories exist but no path from periphery to core is recorded; consolidation (论理) is unverified.",
        )
        report.add_gap(
            "CASE-CP-PATH",
            gap="No path from peripheral phenomena/theories to the consensus core is recorded.",
            what_would_fill="At least one path (phenomenon -> theory -> core) with mechanism, status, and evidence.",
            blocks=("periphery-to-core path",),
            gap_type="empirical",
        )

    for index, item in enumerate(theories):
        tid = str(item.get("id")) if item.get("id") is not None else f"theories[{index}]"
        if item.get("state") != "integrated":
            continue
        if tid not in completed_via:
            report.warning(
                "IntegratedTheoryWithoutPath",
                tid,
                f"{path}.theories[{index}].state",
                f"theory {tid} is marked integrated but no completed pathToCore consolidates it into the core.",
            )
            report.add_gap(
                f"CASE-CP-INTEGRATED-{gap_slug(tid)}",
                gap=f"Theory {tid} is marked integrated but no completed path to the core is recorded.",
                what_would_fill="A completed path (phenomenon -> theory -> core) with mechanism and evidence, or a correction of the theory state.",
                blocks=(f"theory {tid} integration",),
                gap_type="empirical",
            )
        theory_status = item.get("status")
        theory_confidence = item.get("confidence")
        if theory_status in {"alleged", "unknown"}:
            report.warning(
                "IntegratedTheoryAlleged",
                tid,
                f"{path}.theories[{index}].status",
                (
                    f"theory {tid} is marked integrated into the core while its status is "
                    f"{theory_status!r}; an integrated theory should be verified or reported, or it "
                    "should remain a candidate/contested theory and the core claim should be the "
                    "verified official account."
                ),
            )
            report.add_gap(
                f"CASE-CP-INTEGRATED-ALLEGED-{gap_slug(tid)}",
                gap=(
                    f"Theory {tid} is integrated into the core while status={theory_status!r}: the "
                    "integration rests on an unverified theory."
                ),
                what_would_fill=(
                    "Verification of the theory, or a split between the verified official account and "
                    "the alleged content, with the theory returned to candidate/contested."
                ),
                blocks=(f"theory {tid} integration",),
                gap_type="empirical",
            )
        elif theory_confidence == "low":
            report.warning(
                "WeakIntegratedTheory",
                tid,
                f"{path}.theories[{index}].confidence",
                (
                    f"theory {tid} is marked integrated while its confidence is 'low'; a low-confidence "
                    "theory should not be consolidated into the consensus core."
                ),
            )
            report.add_gap(
                f"CASE-CP-INTEGRATED-WEAK-{gap_slug(tid)}",
                gap=f"Theory {tid} is integrated into the core while confidence is 'low'.",
                what_would_fill="Higher-confidence evidence for the theory, or return it to candidate/contested.",
                blocks=(f"theory {tid} integration",),
                gap_type="empirical",
            )

    # ---- contradictions ---------------------------------------------------------------------
    has_open_contradiction = False
    has_contested_evidence = False
    for index, item in enumerate(contradictions):
        xid = str(item.get("id")) if item.get("id") is not None else f"contradictions[{index}]"
        item_path = f"{path}.contradictions[{index}]"
        claims = _string_list(item.get("claims"))
        if len(set(claims)) < 2:
            report.error(
                "DegenerateContradiction",
                xid,
                f"{item_path}.claims",
                f"contradiction {xid} must name at least two distinct claims in tension; got {claims}.",
            )
        for claim_ref in claims:
            if claim_ref not in all_claim_ids:
                report.error(
                    "DanglingContradictionClaimRef",
                    xid,
                    f"{item_path}.claims",
                    f"contradiction {xid} cites {claim_ref!r}, which is not a declared core item, phenomenon, or theory.",
                )
        if not _string_list(item.get("evidence")):
            report.error(
                "ContradictionWithoutEvidence",
                xid,
                f"{item_path}.evidence",
                f"contradiction {xid} cites no source.",
            )
        status = item.get("status")
        if status in {"open", "deferred", "unknown"}:
            has_open_contradiction = has_open_contradiction or status == "open"
            has_contested_evidence = True
            report.add_gap(
                f"CASE-CP-CONTRADICTION-{gap_slug(xid)}",
                gap=f"Contradiction {xid} is {status} at the cutoff; the tension between {claims} is not resolved.",
                what_would_fill="A resolution record, a qualification that holds both claims, or a later statement of how the contradiction was carried.",
                blocks=(f"contradiction {xid}",),
                gap_type="empirical",
            )
        elif status == "resolved":
            has_contested_evidence = has_contested_evidence or bool(claims)

    # EC Terms Axiom 5: a contradiction is a signal to ascend to f(6) and generate a new axis.
    # An open contradiction with no f(6) anywhere in the record is a case gap, not an error.
    if has_open_contradiction:
        axis_recorded = False
        for holon in ctx.holons:
            fcycle = safe_dict(holon.get("fCycle"))
            for mode_step in safe_list(fcycle.get("modeHistory")):
                if (
                    isinstance(mode_step, dict)
                    and mode_step.get("mode") == 6
                    and mode_step.get("kind") in {"start", "ascend", "descend", "return"}
                ):
                    axis_recorded = True
            for closure in safe_list(fcycle.get("closures")):
                if isinstance(closure, dict) and closure.get("kind") == "learning":
                    learning = safe_dict(closure.get("learning"))
                    if isinstance(learning.get("f6"), str) and learning.get("f6").strip():
                        axis_recorded = True
        if not axis_recorded:
            report.add_gap(
                "CASE-CP-NOAXIS",
                gap=(
                    "A contradiction is open, but no f(6) new-axis/structural-revision step is recorded "
                    "anywhere in the case; EC Terms treat a contradiction as a signal to ascend to f(6)."
                ),
                what_would_fill=(
                    "A record of an f(6) new-axis or structural-revision step responding to the "
                    "contradiction, or an explicit statement that the contradiction has not yet reached f(6)."
                ),
                blocks=("contradiction handling", "f(6) axis generation"),
                gap_type="empirical",
            )

    for index, item in enumerate(theories):
        if item.get("state") in {"candidate", "contested"}:
            has_contested_evidence = True

    # ---- consensus status -------------------------------------------------------------------
    consensus_status = cp.get("consensusStatus")
    state_findings: list[str] = []

    if consensus_status == "settled":
        if has_open_contradiction:
            report.error(
                "PrematureConsensus",
                "corePeriphery",
                f"{path}.consensusStatus",
                (
                    "consensusStatus is 'settled' while at least one listed contradiction is 'open'; "
                    "settled consensus cannot be asserted over an open contradiction."
                ),
            )
    elif consensus_status == "premature":
        state_findings.append("premature")
        report.warning(
            "PrematureConsensusRecorded",
            "corePeriphery",
            f"{path}.consensusStatus",
            (
                "premature consensus is recorded: the core is treated as settled while the contest is "
                "still open. This is a case finding to carry into the analysis."
            ),
        )
        report.add_gap(
            "CASE-CP-PREMATURE",
            gap="Premature consensus is recorded: the consensus core is settled while the contest remains open.",
            what_would_fill="Evidence that the open contradiction was held, qualified, or resolved before the core was treated as settled.",
            blocks=("consensus status",),
            gap_type="empirical",
        )
    elif consensus_status == "contested":
        if not has_contested_evidence:
            report.warning(
                "ContestedStatusWithoutContest",
                "corePeriphery",
                f"{path}.consensusStatus",
                "consensusStatus is 'contested' but no open contradiction and no candidate/contested theory is recorded.",
            )
    elif consensus_status == "unknown":
        report.add_gap(
            "CASE-CP-CONSENSUS",
            gap="Consensus status is unknown: whether the core is settled, contested, or premature is not established.",
            what_would_fill="A statement of what the core currently holds and which claims remain contested.",
            blocks=("consensus status",),
            gap_type="empirical",
        )

    # ---- confidence gradient ----------------------------------------------------------------
    gradient = cp.get("confidenceGradient")
    if gradient == "core_high_periphery_low":
        if theories and all(t.get("confidence") == "high" for t in theories):
            report.warning(
                "NoConfidenceGradientObserved",
                "corePeriphery",
                f"{path}.confidenceGradient",
                "the gradient is declared core_high_periphery_low but every theory is also high-confidence; no gradient is observed.",
            )
    elif gradient == "inverted":
        state_findings.append("confidence inversion")
        report.warning(
            "ConfidenceInversion",
            "corePeriphery",
            f"{path}.confidenceGradient",
            "the confidence gradient is recorded as inverted: peripheral claims carry more confidence than the core. Carry this into the analysis.",
        )
    elif gradient == "flat":
        state_findings.append("flat confidence")
        report.warning(
            "FlatConfidenceGradient",
            "corePeriphery",
            f"{path}.confidenceGradient",
            "the confidence gradient is recorded as flat: no confidence separation between core and periphery.",
        )
    elif gradient == "unknown":
        report.add_gap(
            "CASE-CP-CONFIDENCE",
            gap="Confidence gradient is unknown: the confidence ordering between core and periphery is not established.",
            what_would_fill="Confidence labels for core items and theories with a basis for the ordering.",
            blocks=("confidence gradient",),
            gap_type="empirical",
        )

    # ---- sensor ------------------------------------------------------------------------------
    sensor = cp.get("sensorStatus")
    if sensor == "active":
        if not phenomena:
            report.error(
                "ActiveSensorWithoutPhenomena",
                "corePeriphery",
                f"{path}.sensorStatus",
                "sensorStatus is 'active' but no peripheral phenomenon is recorded; an active sensor must be feeding phenomena.",
            )
    elif sensor == "calcified":
        state_findings.append("calcified sensor")
        report.warning(
            "CalcifiedSensor",
            "corePeriphery",
            f"{path}.sensorStatus",
            (
                "the sensor is recorded as calcified: peripheral phenomena are no longer reaching the "
                "core. This is a case finding to carry into the analysis."
            ),
        )
        report.add_gap(
            "CASE-CP-CALCIFIED",
            gap="The core-periphery sensor is recorded as calcified: peripheral phenomena are not reaching the core.",
            what_would_fill="Evidence of how peripheral data is collected, filtered, and escalated, and what has been lost or delayed.",
            blocks=("sensor health",),
            gap_type="empirical",
        )
    elif sensor == "unknown":
        report.add_gap(
            "CASE-CP-SENSOR",
            gap="Sensor status is unknown: whether peripheral phenomena are reaching the core is not established.",
            what_would_fill="Evidence of the collection and escalation path from the periphery to the core.",
            blocks=("sensor health",),
            gap_type="empirical",
        )

    # ---- absorption ---------------------------------------------------------------------------
    absorption = safe_dict(cp.get("absorption"))
    absorption_status = absorption.get("status")
    if absorption_status == "selective":
        theories_or_contradictions = bool(theories) or bool(contradictions)
        all_integrated = bool(theories) and all(t.get("state") == "integrated" for t in theories)
        no_contest = not any(c.get("status") in {"open", "deferred"} for c in contradictions)
        if theories_or_contradictions and all_integrated and no_contest:
            report.warning(
                "SelectivityUnsupported",
                "corePeriphery",
                f"{path}.absorption.status",
                (
                    "absorption is recorded as selective, but every theory is integrated and no "
                    "rejection, candidate, or open contradiction is recorded; selectivity is not shown."
                ),
            )
    elif absorption_status == "over_absorbing":
        state_findings.append("over-absorption")
        report.warning(
            "OverAbsorption",
            "corePeriphery",
            f"{path}.absorption.status",
            (
                "over-absorption is recorded: the core is absorbing peripheral variation without "
                "selective consolidation. This is a case finding to carry into the analysis."
            ),
        )
        report.add_gap(
            "CASE-CP-OVERABSORPTION",
            gap="Over-absorption is recorded: the core is absorbing peripheral variation without selective consolidation.",
            what_would_fill="Evidence of what the core absorbed, what it rejected, and how the absorbed material is qualified or tested.",
            blocks=("absorption",),
            gap_type="empirical",
        )
    elif absorption_status == "unknown":
        report.add_gap(
            "CASE-CP-ABSORPTION",
            gap="Absorption status is unknown: whether the core is selectively integrating or over-absorbing is not established.",
            what_would_fill="An inventory of absorbed, rejected, and pending theories with the criteria applied.",
            blocks=("absorption",),
            gap_type="empirical",
        )

    # top-level evidence for state findings
    if state_findings and not top_evidence:
        report.error(
            "UnsupportedCorePeripheryFinding",
            "corePeriphery",
            f"{path}.evidence",
            (
                "state findings ("
                + ", ".join(state_findings)
                + ") are recorded without any source id in corePeriphery.evidence."
            ),
        )
