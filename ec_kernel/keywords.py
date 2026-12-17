"""Machine-readable registry of the EC Kernel keyword modules.

The reference prose lives in ``references/KEYWORDS.md``. This registry is what the ``keywords``
CLI command prints and what the test suite uses to keep the six keyword modules plus evidence
discipline honest (each module id must have a check module and a keyword entry; the union of
registry codes must equal the union of emitted codes).
"""

from __future__ import annotations

from typing import Any

KEYWORDS: tuple[dict[str, Any], ...] = (
    {
        "id": "nested_loop",
        "name": "Nested asynchronous loop",
        "chinese": "德步 · 物 · 现象",
        "question": (
            "Does each holon run an f(0)-f(7) cycle at its own tempo, with boundary events ascending, "
            "higher holons able to descend, no central clock, and closures that distinguish f(4)-only "
            "from f(5)-f(7) learning?"
        ),
        "definition": (
            "Every holon coordinates across its boundary through eight nested modes f(0)-f(7). f(k) "
            "contains earlier modes; a holon can descend to an earlier mode and return. Higher holons "
            "run slower tempos; 物/现象 ascend from lower to higher holons. A cycle that stops at f(4) "
            "is an f4-only closure; learning requires f(5) residual, f(6) new axis, f(7) integration. "
            "An open f-cycle at the cutoff is a legitimate snapshot, not an error; cycleStatus='dormant' "
            "marks an observer/standing holon whose cycle is not expected to close at this horizon. "
            "Load-bearing steps (trigger, descent, rest, wrap) should carry evidence; unsourced ones "
            "raise CASE-STEP-DATING. Time-of-day ordering is available through ISO datetimes; date-only "
            "and datetime values compare by calendar date when either side is date-only."
        ),
        "hard_codes": [
            "CentralClockDeclared",
            "ClosureAfterCutoff",
            "ClosureModeNotVisited",
            "ClosureTimeMismatch",
            "CurrentModeMismatch",
            "CycleCountMismatch",
            "CycleStatusMismatch",
            "DanglingClosureRef",
            "DanglingEventRef",
            "DanglingHolonRef",
            "DescentWithoutTrigger",
            "DuplicateId",
            "EmptyModeHistory",
            "EventAfterCutoff",
            "EventDoesNotAscend",
            "F4OnlyClosureIncludesLearning",
            "F4OnlyClosureWithResidual",
            "HistoryAfterCutoff",
            "HolonCycle",
            "InvalidAscend",
            "InvalidCycleStatus",
            "InvalidDescend",
            "InvalidRest",
            "InvalidReturn",
            "InvalidStartStep",
            "InvalidStep",
            "InvalidStepKind",
            "InvalidTimestamp",
            "InvalidWrap",
            "LearningClosureMissingModes",
            "LearningClosureUnsupported",
            "LevelOrderViolation",
            "MsHolonNotRoot",
            "MultipleRoots",
            "NoRoot",
            "NonMonotonicHistory",
            "ResponsePrecedesEvent",
            "RestClosureMismatch",
            "RestRequiresClosure",
            "TempoInversion",
            "UnclosedDescent",
            "UnlinkedClosure",
            "WrapClosureMismatch",
            "WrapRequiresClosure",
        ],
        "soft_codes": [
            "ClosureWithoutEvidence",
            "F4OnlyLearningLanguage",
            "LevelGap",
            "NoAsyncTempo",
            "TempoCollapse",
            "TriggerEventNotUpstream",
            "UnresolvedResidual",
        ],
        "failure_patterns": [
            "Forward skip: f(4) -> f(7) without f(5) and f(6).",
            "cycleStatus='closed' on a mid-cycle snapshot, or 'open'/'dormant' on a holon at rest.",
            "f(7) wrap without a learning closure, or with modes 5-7 unvisited in the linked cycle.",
            "f4_only closure while residual='present', or with learning language in its claim.",
            "Closure claimed but not linked from rest/wrap, or linked closure dated differently.",
            "Parent holon responding before the boundary event it cites (same-day date-only is not 'before'; use ISO datetimes for time-of-day order).",
            "Boundary event that stays at the same holon or moves laterally/downward.",
            "Parent faster than child (tempo inversion) or all tempos identical (no async).",
            "Central clock declared; history/event/closure after the analysis cutoff.",
            "Load-bearing step dates (trigger, descent, rest, wrap) unsourced: CASE-STEP-DATING.",
            "Open f-cycle treated as a problem (it is a legitimate snapshot; open vs dormant vs closed via cycleStatus).",
        ],
        "gap_ids": ["NESTED-01", "NESTED-02", "NESTED-03", "NESTED-04", "NESTED-05", "NESTED-06", "NESTED-07"],
    },
    {
        "id": "pin_mu",
        "name": "Pin mu (牝牡) selection",
        "chinese": "牝牡 · 选 · 择",
        "question": (
            "Does a stable selector choose among variations by a stated criterion, with honest "
            "selection/rejection/pending outcomes, an explicit scope, and a check for capture or inversion?"
        ),
        "definition": (
            "In sexual reproduction the stable X chromosome / female is the 牝 selector; the fast-"
            "mutating Y / male is the 牡 selectee. The core selects future-ready variation. Applied to "
            "coordination: a stable core selector chooses which peripheral variation is integrated. "
            "The kernel checks selector/selectee separation, criterion, outcome lists, direction, "
            "scope relative to the declared core (selectorScope: core / delegated / external), and "
            "capture. Capture assurance for 'not observed' needs a stated basis/note, not only "
            "evidence. It does not decide whether the criterion is right."
        ),
        "hard_codes": [
            "DanglingHolonRef",
            "DuplicateId",
            "NoSelector",
            "OutcomeListMismatch",
            "OverlappingSelectionOutcome",
            "SelectionWithoutCriterion",
            "SelectionWithoutEvidence",
            "SelectorIsSelectee",
            "SelectorScopeMismatch",
            "SelectorStateContradiction",
            "UnclassifiedSelectee",
            "UnsupportedSelectionFinding",
        ],
        "soft_codes": [
            "CaptureAssuranceUnsupported",
            "CriterionWithoutEvidence",
            "SelectorCapture",
            "SelectorInversion",
            "SelectorOutsideDeclaredCore",
            "SelectorScopeUnspecified",
        ],
        "failure_patterns": [
            "No selector (牝) named: the case describes a selection with no stable core.",
            "A selection without a criterion (or criterion with no basis).",
            "The focal selectee is not classified in selected/rejected/pending, or appears in two lists.",
            "Selector and selectee are the same entity.",
            "Selector inversion: variation_selects_core recorded (soft finding) or capture observed (soft).",
            "Selector scope: core/delegated/external declared inconsistently with selectorHolon, or no selectorHolon and no selectorScope (soft SelectorScopeUnspecified).",
            "External selector (selectorScope='external'): case gap CASE-PINMU-<id>-EXTERNAL, not a warning.",
            "Capture 'not observed' with no basis or note describing the check (evidence alone is not an assurance of absence).",
            "Theory state contradicts the pin-mu outcome (e.g. rejected outcome, integrated theory).",
        ],
        "gap_ids": ["PINMU-01", "PINMU-02", "PINMU-03"],
    },
    {
        "id": "stability_gradient",
        "name": "Stability gradient (央化)",
        "chinese": "央化 · 阴 · 阳",
        "question": (
            "Does a low-entropy core arbitrage and integrate peripheral variation, rather than merely "
            "suppressing it?"
        ),
        "definition": (
            "Stability gradient (央化): with a stable low-entropy core selector (阴) and unstable "
            "mutating peripheral selectees (阳), the core arbitrages the difference to integrate "
            "variations that help it adapt. The kernel checks the low-entropy core, mutating periphery, "
            "stated arbitration criteria, evidenced integration, suppression status, and gradient "
            "direction. A medium-entropy core under a normal gradient is a soft warning "
            "(CoreEntropyNotLow); a high-entropy 'stable core' remains a hard CoreNotLowEntropy. "
            "It does not judge whether an integration was adaptive."
        ),
        "hard_codes": [
            "ArbitrationWithoutEvidence",
            "CoreNotLowEntropy",
            "DanglingHolonRef",
            "DuplicateId",
            "GradientWithoutEvidence",
            "IntegrationClaimWithoutIntegration",
            "IntegratedWithoutEvidence",
            "NoPeriphery",
            "PeripheryWithoutEvidence",
            "SuppressionWithoutEvidence",
        ],
        "soft_codes": [
            "CoreEntropyNotLow",
            "CoreMerelySuppresses",
            "FlatGradient",
            "GradientInversion",
            "PeripheryNotMutating",
            "PervasiveSuppression",
            "SuppressionContradictsIntegrationMode",
            "SuppressionWithIntegration",
        ],
        "failure_patterns": [
            "Core declared high entropy while the gradient is core_to_periphery (hard); medium entropy is a soft CoreEntropyNotLow.",
            "Integration claimed with no integrated variation recorded, or integrated variation with no evidence.",
            "Core described as suppressing variation with no integration (央化 collapses to suppression).",
            "Periphery declared low-entropy (not mutating).",
            "Gradient inverted or flat; suppression recorded as pervasive alongside an integration claim.",
            "Core selector outside/above the declared core, or no evident arbitration mechanism.",
        ],
        "gap_ids": ["GRAD-01", "GRAD-02"],
    },
    {
        "id": "core_periphery",
        "name": "Core and periphery",
        "chinese": "现实 · 现象 · 理论 · 论理",
        "question": (
            "Do phenomena become theories and consolidate into the consensus core, with contradictions "
            "held honestly, a live sensor, and selective rather than over-absorbing consolidation?"
        ),
        "definition": (
            "文 (Latent Social Prior) contains a gradient of truth. 现实 is the high-confidence "
            "consensus core. 现象 are emerging, low-confidence data, often contradictory and vague. "
            "理论 are propositions grounded in 现象. 论理 is the dialogical consolidation that "
            "qualifies contradictory theories and moves a theory into the core. A healthy core-periphery "
            "structure has: a high-confidence core with evidence; a live sensor (现象); theories and a "
            "path to the core; honest contradiction handling; selective rather than over-absorbing "
            "integration. An integrated theory should be verified or reported and not low-confidence "
            "(soft IntegratedTheoryAlleged / WeakIntegratedTheory); an open contradiction with no f(6) "
            "axis anywhere raises CASE-CP-NOAXIS. The kernel flags premature consensus, a calcified "
            "sensor, and over-absorption. It does not decide what the core should believe."
        ),
        "hard_codes": [
            "ActiveSensorWithoutPhenomena",
            "CompletedPathTheoryNotIntegrated",
            "ContradictionWithoutEvidence",
            "CoreClaimWithoutEvidence",
            "DanglingContradictionClaimRef",
            "DanglingCoreRef",
            "DanglingPhenomenonRef",
            "DanglingTheoryRef",
            "DegenerateContradiction",
            "DuplicateId",
            "PathWithoutEvidence",
            "PrematureConsensus",
            "TheoryWithoutPhenomenon",
            "UnknownCoreClaim",
            "UnsupportedCorePeripheryFinding",
        ],
        "soft_codes": [
            "AllegedCoreClaim",
            "CalcifiedSensor",
            "CompletedPathWithoutTheory",
            "ConfidenceInversion",
            "ContestedStatusWithoutContest",
            "FlatConfidenceGradient",
            "IntegratedTheoryAlleged",
            "IntegratedTheoryWithoutPath",
            "NoConfidenceGradientObserved",
            "NoConsensusCore",
            "NoPathToCore",
            "NoPeripheralPhenomena",
            "NoTheories",
            "OverAbsorption",
            "PathPhenomenonNotInTheory",
            "PrematureConsensusRecorded",
            "SelectivityUnsupported",
            "WeakConsensusCore",
            "WeakIntegratedTheory",
        ],
        "failure_patterns": [
            "consensusStatus='settled' while a contradiction is open (premature consensus, hard).",
            "Core claim with low/medium confidence or only alleged status (weak/premature core).",
            "Sensor marked active with no phenomena, or calcified sensor (gap + soft finding).",
            "All theories integrated with no rejection/candidate/open contradiction while absorption claims 'selective'.",
            "Completed path through a theory whose state is not integrated; integrated theory with no completed path.",
            "Integrated theory that is alleged/unknown (soft IntegratedTheoryAlleged + gap) or low-confidence (WeakIntegratedTheory + gap).",
            "Path starts from a phenomenon not in the via-theory's fromPhenomena (soft PathPhenomenonNotInTheory).",
            "Open contradiction with no f(6) new-axis step anywhere (CASE-CP-NOAXIS gap).",
            "Contradiction citing one claim twice or dangling claims; contradiction with no evidence.",
            "Over-absorption recorded (soft + gap).",
        ],
        "gap_ids": ["CORE-01", "CORE-02", "CORE-03"],
    },
    {
        "id": "de_yi",
        "name": "De-Yi loop",
        "chinese": "德 · 一 · 德一 · 勿 · 买方之终极",
        "question": (
            "Does this level's De enable lower-level De through participation, pass the three "
            "diagnostics, assess all four failure modes, name the buyer of last resort and the "
            "residual owner — or record Unknown honestly?"
        ),
        "definition": (
            "Legitimate coordinating authority (德) emerges from need, not contract; it attracts "
            "participation and produces a coordinated whole (一). Three diagnostic tests: functional "
            "substitution (removal counterfactual), upward accountability (structural dependence), "
            "nesting (enable lower-level De). Four failure modes: functional drift, accountability "
            "decoupling, nesting inversion, calcification. Buyer of last resort absorbs contradictions "
            "lower levels cannot resolve; residual owner carries what remains. The kernel checks "
            "structure and coherence, not legitimacy. A named buyer without arisesAtHolon gets a soft "
            "BuyerWithoutOrigin (the at/above check cannot run); a residual may be named, distributed "
            "(ownerHolons), unowned, or unknown — distributed produces a case gap, not a warning."
        ),
        "hard_codes": [
            "BuyerBelowContradiction",
            "BuyerWithoutEvidence",
            "BuyerWithoutHolon",
            "DanglingHolonRef",
            "DeYiDiagnosticUnsupported",
            "DuplicateId",
            "FailureModeContradictsDiagnostic",
            "FailureModeWithoutEvidence",
            "IncompleteFailureModeAssessment",
            "MissingAccountabilityDependence",
            "MissingNestingLowerDe",
            "MissingRemovalCounterfactual",
            "NoParticipation",
            "ParticipationWithoutEvidence",
            "ResidualOwnerNamedWithoutOwner",
            "ResidualOwnerWithoutCarrier",
            "ResidualOwnerWithoutEvidence",
            "UnknownFailureMode",
        ],
        "soft_codes": [
            "BuyerWithoutOrigin",
            "CalcificationContradictsNesting",
            "DuplicateDeYiHolon",
            "FailedDiagnosticWithoutFailureMode",
            "NoBuyerOfLastResort",
            "UnownedResidual",
        ],
        "failure_patterns": [
            "Non-unknown diagnostic with no basis, no evidence, or no removal counterfactual / dependence / lower-De statement.",
            "Failure mode present=true mapped to a passing diagnostic.",
            "Incomplete four-mode assessment (fewer than four, duplicates, or unknown mode label).",
            "Named buyer with no holon or no evidence, or buyer below the level where the contradiction arises.",
            "Named buyer with no arisesAtHolon (soft BuyerWithoutOrigin: the at/above check cannot run).",
            "Buyer absent (soft + gap) or Unknown (gap).",
            "Residual unowned (soft + gap), distributed without carriers/evidence (hard + gap), named without owner/evidence, or Unknown (gap).",
            "Unknown diagnostic/failure mode becomes a case gap, never a Fail.",
        ],
        "gap_ids": ["DEYI-01", "DEYI-02", "DEYI-03"],
    },
    {
        "id": "macrosystemic_consensus",
        "name": "Macrosystemic consensus",
        "chinese": "宏观系体 · 文明律 · SISO",
        "question": (
            "Is the macrosystem's consensus claim a properly evidenced core/contested/periphery "
            "claim, is SISO respected, is the MS f(2) a union (not one agent's perspective), and is any "
            "foreign 'why' translated before import?"
        ),
        "definition": (
            "The macrosystem (宏观系体) is the highest holon. MS claims are classified core, contested, "
            "or periphery. SISO: the output's sovereignty cannot exceed the sovereignty of the input "
            "record (status ranks unknown < alleged < reported < verified). MS f(2) is the union of all "
            "agent f(2)s plus systemic reactions that no agent intends (or an MS-native causal model "
            "named in causalModel with f(2) evidence). A foreign 'why' explanation must be translated "
            "into the case's coordination terms before import. Contested claims that are alleged/unknown "
            "become CASE-MS-CONTESTED gaps; verified/reported contested claims record an interpretive "
            "contest without a gap. claimsComplete=false always produces CASE-MS-PERSPECTIVE, even "
            "when the union matches the recorded agents."
        ),
        "hard_codes": [
            "AgentF2WithoutEvidence",
            "DanglingHolonRef",
            "DanglingMsClaimRef",
            "DuplicateId",
            "EmptyWhyTranslation",
            "IncompleteMsF2",
            "MsClaimInMultipleRegions",
            "MsCoreClaimWithoutEvidence",
            "MsF2WithoutEvidence",
            "MsNativeF2Unsupported",
            "MsRegionMismatch",
            "MsUnknownCoreClaim",
            "SisoOverclaim",
            "SisoWithoutEvidence",
            "SinglePerspectiveAsMsF2",
            "UnclassifiedMsClaim",
            "UntranslatedForeignWhy",
            "WhyImportWithoutEvidence",
        ],
        "soft_codes": [
            "DuplicateAgentF2",
            "MsAllegedCoreClaim",
            "MsHighConfidenceAlleged",
            "MsWeakCoreClaim",
            "NoMsCoreClaims",
            "NoSystemicReactions",
            "PerspectiveTruncation",
            "UnlabeledMsF2Reaction",
        ],
        "failure_patterns": [
            "One agent f(2) presented as MS f(2): basis='union' with fewer than two distinct agents.",
            "msF2Union omits reactions present in agent f(2)s or systemic reactions (hard if claimsComplete, soft truncation otherwise).",
            "ms_native with no named causal model (the causal model itself is not separately evidenced; f(2) evidence is required).",
            "MS claim not in any region, in two regions, or region field disagrees with list.",
            "Core claim only alleged, weak, unknown, or unevidenced; high confidence alleged.",
            "claimsComplete=false with a complete-looking union: gap CASE-MS-PERSPECTIVE records that completeness is not claimed.",
            "A verified/reported claim in the contested region: interpretive contest, no contested gap; alleged/unknown contested claims produce CASE-MS-CONTESTED-<id>.",
            "SISO overclaim (output status rank exceeds input) or unverified side (gap).",
            "Foreign why untranslated, empty translation, or unevidenced import.",
            "No systemic reactions recorded (soft).",
        ],
        "gap_ids": ["MS-01", "MS-02", "MS-03"],
    },
    {
        "id": "evidence",
        "name": "Evidence discipline",
        "chinese": "证据 · 信度 · 未知",
        "question": (
            "Do evidence references resolve, do verified/high-confidence/reported claims cite sources, "
            "is Unknown first-class, are falsifiers concrete, and is prohibited score/motive/guilt/"
            "kernel-proves language absent?"
        ),
        "definition": (
            "Cross-cutting discipline applied to the whole payload. Every evidence token is a declared "
            "source id. Verified and high-confidence assertions cite evidence; direct vs secondary is "
            "labeled. Status vocabulary: verified (direct source), reported (professional reporting or a "
            "reproduced document; not a retrieved primary record), alleged (asserted by a party), unknown. "
            "Reported claims cite their report and do not trigger IndirectOnlyEvidence; verified claims "
            "resting only on direct:false sources do (all-or-nothing). Unknown is first-class and never "
            "converted to Fail. Each analyst-declared Unknown becomes a gap. Falsifiers name concrete "
            "observations; VagueFalsifier is lexical only. Prohibited content: legitimacy/De score fields "
            "or language, auto-publish fields, \"the kernel proves\" language, and motive/guilt assertions. "
            "The language lint is heuristic: a 200-char negation window that resets at sentence boundaries "
            "and can miss paraphrase or flag quoted language (gap EVID-02)."
        ),
        "hard_codes": [
            "DanglingEvidenceRef",
            "DuplicateId",
            "ForbiddenField",
            "HighConfidenceWithoutEvidence",
            "InvalidTimestamp",
            "KernelProvesPhrase",
            "MotiveGuiltAsVerified",
            "ReportedWithoutEvidence",
            "UnknownEvidenceToken",
            "VerifiedWithoutEvidence",
        ],
        "soft_codes": [
            "AllegedWithoutEvidence",
            "IndirectOnlyEvidence",
            "MotiveOrGuiltLanguage",
            "NoDirectSource",
            "ScoreLanguage",
            "VagueFalsifier",
        ],
        "failure_patterns": [
            "Evidence token not matching a source id, or 'Unknown' used as an evidence token.",
            "Verified/high-confidence assertion with empty evidence; only secondary sources for a verified claim.",
            "Status 'reported' with no report/source cited (hard ReportedWithoutEvidence); 'reported' with secondary sources is expected and does not trigger IndirectOnlyEvidence.",
            "Forbidden fields: legitimacyScore, deScore, score, verdict, guilt, motive, publish, autoPublish, distribution.",
            "Text says the kernel proves/demonstrates; score language; motive/guilt language (hard if verified/high confidence).",
            "Unknowns/falsifiers missing, duplicated, or falsifier test vague ('further research').",
            "Note the limits: IndirectOnlyEvidence is all-or-nothing and 'direct' is analyst-assigned; VagueFalsifier is lexical (both deferred beta gaps).",
            "Timestamps unparseable or event/history after the analysis cutoff (nested loop); same-day ordering needs ISO datetimes.",
        ],
        "gap_ids": ["EVID-01", "EVID-02"],
    },
)

KEYWORDS_BY_ID: dict[str, dict[str, Any]] = {entry["id"]: entry for entry in KEYWORDS}


def keyword_ids() -> list[str]:
    return [entry["id"] for entry in KEYWORDS]


def all_codes(kind: str) -> set[str]:
    """Return all hard/soft codes listed in the registry (``kind`` is 'hard' or 'soft')."""
    key = "hard_codes" if kind == "hard" else "soft_codes"
    codes: set[str] = set()
    for entry in KEYWORDS:
        codes.update(entry[key])
    return codes
