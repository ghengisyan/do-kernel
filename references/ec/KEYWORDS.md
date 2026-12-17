# EC Kernel keyword modules

Six keyword modules plus one cross-cutting evidence-discipline module. Each is implemented
as a check module in `ec_kernel/checks/`; the registry is `ec_kernel/keywords.py`, and the
`python -m ec_kernel keywords` command prints this registry. The formal spec is
[EC_KERNEL.md](EC_KERNEL.md); the f-step semantics are in [F_STEPS.md](F_STEPS.md).
**Version:** EC Kernel 0.2.0-alpha, payload schema 0.2 (0.1 payloads remain valid).
**EC Kernel essay series:** "The Plain Questions — EC Kernel Essays" (Lin Suwen / 林素问).

**Reading note.** "Hard" findings are structural contradictions or missing required
reasoning/evidence; "soft" findings are coordination-order alerts and case findings that the
analyst must carry into the essay; gaps are open research items. None of these is a verdict
on truth, motive, guilt, legitimacy, or De. A clean payload means the submitted structure is
internally consistent and evidence-disciplined — it does not mean the claims are true.

**What is new in 0.2.0.** Status vocabulary adds `reported` (professional reporting or a
reproduced document; not a retrieved primary record) between `alleged` and `verified`.
`cycleStatus` distinguishes open / dormant / closed cycles. `selectorScope` makes the
selector's relation to the core explicit. Load-bearing mode steps are checked for evidence
(`CASE-STEP-DATING`). Time-of-day ordering is available through ISO datetimes, with a
documented mixed date/datetime rule. `CoreEntropyNotLow` (medium core) is soft;
`CoreNotLowEntropy` (high core) remains hard. Contested MS claims that are verified/reported
no longer generate contested gaps; `claimsComplete: false` always generates
`CASE-MS-PERSPECTIVE`. Integrated theories that are alleged/low-confidence are flagged.
`CASE-CP-NOAXIS`, `BuyerWithoutOrigin`, `distributed` residual ownership, and a wider
language-lint negation window are added. See [CHANGELOG.md](../../docs/ec/CHANGELOG.md) and
[kernel-response.md](../../reviews/ec/kernel-response.md).

Chinese terms follow the EC corpus (`Laozi Inspired Philosophy`), especially
`Ontology Module/Evolutionary Cybernetics/Evolutionary Cybernetics Terms.md`,
`Function Space.md`, `What the Duke Sees.md`, and `党的领导：买方之终极.md`.

---

## 1. Nested asynchronous loop

**Module id:** `nested_loop` · **Chinese:** 德步 · 物 · 现象

### Definition

Every holon, at every level of the holarchy, coordinates across its boundary through eight
nested modes f(0)–f(7) (Axiom 5, 德步律):

| Mode | Name | Kernel meaning |
|---|---|---|
| f(0) | 坤 halt | rest / pure potential; the cycle starts and ends here |
| f(1) | 乾 do | detection of a delta / boundary event (Function Space pin; EC Terms' 乾/do is disclosed as a tension in F_STEPS §1) |
| f(2) | 巽 why | because-field: the set of possible reactions; subroutines open |
| f(3) | 震 if | conditional variation: search and evaluation of alternatives |
| f(4) | 离 then | selection / action / integration; **closure point** |
| f(5) | 坎 what | residual comparison: what new problems did the action create? |
| f(6) | 兑 now | self-reflection: structural revision, new axis (EC Terms' checksum is read as the same moment; see F_STEPS §1) |
| f(7) | 艮 update | integration into a new state space S′; the cycle spirals to f(0) |

`f(k)` contains all earlier modes as sub-modes. **Nesting** is implemented as a stack:
`descend` pushes the enclosing mode; `return` (or re-ascending to the saved mode) pops it.
**Asynchrony**: each holon has its own `tempo.periodHours`; higher holons operate at slower
tempos; there is no central clock. **Boundary events** (物/现象) are detected at a lower holon
(or enter from outside) and ascend to a strictly higher holon. **Learning** requires f(5), f(6),
f(7); an f(4)-only closure is a routine close, not learning. **An open f-cycle** (current mode
1–7 at the cutoff, no closure) is a legitimate snapshot. `fCycle.cycleStatus` distinguishes
`open` (default for a mid-cycle snapshot; generates `CASE-OPEN-*`), `dormant` (an
observer/standing holon with no expected closure at this horizon; no open-cycle gap) and
`closed` (at rest; a mid-cycle snapshot declared closed is `CycleStatusMismatch`).

**Time.** Date-only strings denote the calendar day; offset-aware datetimes are compared as
UTC instants. When either side is date-only, ordering is by calendar date (a date-only
response on the same day as a timed event is same-day, not "before"). This lets a case express
time-of-day order (e.g. 09:30 vs 19:30) with ISO datetimes without forcing it where only dates
are known.

**Dating evidence.** Mode-step dates are analyst periodisation except where a step carries
`evidence`. Load-bearing steps (a `triggerEvent`, or `descend`/`rest`/`wrap`) should carry
evidence; unsourced load-bearing steps produce case gap `CASE-STEP-DATING`. The kernel checks
ordering and sourced-ness, not whether a periodisation is the right one (`NESTED-06`).

### Payload fields

`holons[].{id, name, level, parent, function, tempo{label, periodHours}, fCycle{currentMode,
cycleCount?, cycleStatus?, modeHistory[], closures[]}}`; `boundaryEvents[]`; `case.clockPolicy`;
`case.asOf`. Mode step shape: `{mode, at, kind, triggerEvent?, reason?, closureId?, note?,
evidence?}`; closure shape: `{id, at, kind:"f4_only"|"learning", modesRun[], residual, claim,
evidence[], learning?{f5,f6,f7,revised,evidence}}`.

### Hard checks

| Code | Meaning |
|---|---|
| `CentralClockDeclared` | `case.clockPolicy` is not `local-tempos` |
| `ClosureAfterCutoff` | closure dated after `case.asOf` |
| `ClosureModeNotVisited` | closure claims modes not visited in its linked cycle |
| `ClosureTimeMismatch` | closure and its linked rest/wrap are dated differently |
| `CurrentModeMismatch` | `currentMode` ≠ last mode in `modeHistory` |
| `CycleCountMismatch` | `cycleCount` ≠ number of `wrap` transitions |
| `CycleStatusMismatch` | declared `cycleStatus` contradicts the snapshot (closed on a mid-cycle snapshot, or open/dormant at rest) |
| `DanglingClosureRef` | rest/wrap `closureId` is not a closure of this holon |
| `DanglingEventRef` | `triggerEvent` is not a declared boundary event |
| `DanglingHolonRef` | parent, event endpoint, `msHolon`, or other holon reference is undeclared |
| `DescentWithoutTrigger` | `descend` cites neither a `triggerEvent` nor a `reason` |
| `DuplicateId` | duplicate holon, event, or closure id |
| `EmptyModeHistory` | holon has no mode history |
| `EventAfterCutoff` | boundary event dated after the analysis cutoff |
| `EventDoesNotAscend` | event stays at the same holon or moves sideways/downward (not to a strict ancestor) |
| `F4OnlyClosureIncludesLearning` | f4_only closure includes modes 5–7 or a learning object |
| `F4OnlyClosureWithResidual` | f4_only closure records `residual: "present"` |
| `HistoryAfterCutoff` | a mode step is dated after the analysis cutoff |
| `HolonCycle` | parent chain loops |
| `InvalidAscend` | ascend is not `mode + 1` (includes forward skips and ascending from f(7)) |
| `InvalidCycleStatus` | `cycleStatus` is not one of open, dormant, closed (direct-call guard; schema catches it first) |
| `InvalidDescend` | descend does not enter an earlier mode |
| `InvalidRest` | rest does not start from f(4) and land at f(0) |
| `InvalidReturn` | return without a matching open descent, or to the wrong enclosing mode |
| `InvalidStartStep` | first step is not `start`, or `start` appears later |
| `InvalidStep` | mode is not an integer 0..7 |
| `InvalidStepKind` | unknown step kind |
| `InvalidTimestamp` | unparseable `at` timestamp |
| `InvalidWrap` | wrap does not start from f(7) and land at f(0) |
| `LevelOrderViolation` | child level is not lower than parent level (root is highest; 0 is lowest) |
| `LearningClosureMissingModes` | learning closure does not include 4,5,6,7 and end at f(7) |
| `LearningClosureUnsupported` | learning closure lacks `f5/f6/f7/revised/evidence` |
| `MsHolonNotRoot` | `msHolon` is not the unique root (the macrosystem is the highest holon) |
| `MultipleRoots` | more than one root holon |
| `NoRoot` | no root holon |
| `NonMonotonicHistory` | mode history timestamps go backwards |
| `ResponsePrecedesEvent` | a step cites a boundary event dated after the step |
| `RestClosureMismatch` | rest links a closure that is not f4_only / does not end at f(4) |
| `RestRequiresClosure` | rest has no `closureId` |
| `TempoInversion` | parent tempo is faster than child tempo |
| `UnclosedDescent` | rest/wrap while a descent stack is open |
| `UnlinkedClosure` | closure is not linked from any rest/wrap |
| `WrapClosureMismatch` | wrap links a closure that is not learning |
| `WrapRequiresClosure` | wrap has no `closureId` |

### Soft checks

| Code | Meaning |
|---|---|
| `ClosureWithoutEvidence` | closure states a claim without any evidence |
| `F4OnlyLearningLanguage` | f4_only closure claim uses learning/update language |
| `LevelGap` | child level is not exactly one rung below parent |
| `NoAsyncTempo` | all holons share the same tempo period |
| `TempoCollapse` | parent and child have identical tempo periods |
| `TriggerEventNotUpstream` | step cites an event addressed to a holon that is neither the responder nor its ancestor |
| `UnresolvedResidual` | residual present but the holon has no learning closure |

### Case gaps

- `CASE-OPEN-<holon>` — an open f-cycle or open descent snapshot (legitimate, not an error).
- `CASE-STEP-DATING` — load-bearing mode steps (triggered, descent, rest, wrap) carry no
  evidence, or every mode step is unsourced. Mode-step dates are analyst periodisation except
  where sourced.
- `CASE-NODESCENT` — no descent to an earlier f-mode is recorded anywhere.
- `CASE-RESIDUAL-<holon>` / `CASE-RESIDUAL-<holon>-<closure>` — present residual with no
  learning closure, or `residual: "unknown"` on an f4_only closure.
- `CASE-EVENT-<event>` — boundary event recorded with `status: "unknown"`.
- `CASE-GRAD-SUPPRESSION` etc. are owned by the stability-gradient module.

### Failure patterns

Forward skip f(4)→f(7); wrap with unvisited modes or missing learning fields; f4_only closure
with a present residual or with learning language; closure not linked to rest/wrap or dated
differently; parent response before the event it cites (same-day date-only is not "before";
use ISO datetimes for time-of-day order); event that does not ascend; parent faster than child;
identical tempos; central clock declared; history/event after cutoff; `cycleStatus` contradicting
the snapshot; load-bearing steps unsourced; an open f-cycle mislabeled as an error (it is not —
it is a gap, or `dormant` for an observer holon).

### What the kernel does not decide

Whether the holon boundary is the right boundary; whether the tempo numbers are realistic;
whether a descent was justified; whether an f(4) closure was adequate. Those are in gaps
`NESTED-01`–`NESTED-07` (including step dating and the ascent-only event model).

---

## 2. Pin mu (牝牡) selection

**Module id:** `pin_mu` · **Chinese:** 牝牡 · 选 · 择

### Definition

In the stability gradient, the stable core is the sexual selector (牝) and the fast-mutating
periphery is the selectee (牡). "牝，欲兼畜。牡，欲入事。" The core selects, among variations,
those that demonstrate future-readiness for integration; rejected variations are recorded;
pending variations are not yet resolved. The kernel checks that a selector exists, is distinct
from the selectee, states a criterion, classifies outcomes, records the direction and possible
capture, and records the selector's **scope** relative to the declared core
(`selectorScope`: `core` / `delegated` / `external`). Capture assurance for `not_observed`
requires a stated `basis` or `note`; sources alone are not treated as assurance of an absence.
It does not decide whether the criterion is the right one.

### Payload fields

`pinMu[]`: `{id, selector, selectorHolon?, selectorScope?, selectee, selecteeHolon?, direction, criterion,
criterionEvidence[], outcome, selected[], rejected[], pending[], capture{status, evidence,
basis?, note?}, evidence[], note?}`.

### Hard checks

| Code | Meaning |
|---|---|
| `DanglingHolonRef` | `selectorHolon` or `selecteeHolon` does not resolve |
| `DuplicateId` | duplicate pin-mu id |
| `NoSelector` | no selector (牝) named |
| `OutcomeListMismatch` | `outcome: "mixed"` with fewer than two non-empty outcome lists |
| `OverlappingSelectionOutcome` | an item appears in more than one of selected/rejected/pending |
| `SelectionWithoutCriterion` | an outcome is recorded with no stated criterion |
| `SelectionWithoutEvidence` | an outcome is recorded with no evidence |
| `SelectorIsSelectee` | selector and selectee are the same entity |
| `SelectorScopeMismatch` | `selectorScope` contradicts `selectorHolon` (core/delegated/external vs the declared gradient core) |
| `SelectorStateContradiction` | theory state contradicts pin-mu outcome (e.g. rejected outcome, integrated theory) |
| `UnclassifiedSelectee` | the focal selectee is not in the list matching the outcome |
| `UnsupportedSelectionFinding` | inversion or observed capture recorded without evidence |

### Soft checks

| Code | Meaning |
|---|---|
| `CaptureAssuranceUnsupported` | capture recorded as not observed with neither `capture.basis` nor `capture.note` describing what was checked (evidence alone does not assure an absence) |
| `CriterionWithoutEvidence` | criterion stated with no `criterionEvidence` |
| `SelectorCapture` | capture recorded as observed (case finding) |
| `SelectorInversion` | direction `variation_selects_core` (case finding) |
| `SelectorOutsideDeclaredCore` | selector is not the stability-gradient core or a descendant of it |
| `SelectorScopeUnspecified` | no `selectorHolon` and no `selectorScope` (or `delegated` without a holon); the selector's relation to the core cannot be checked |

### Case gaps

`CASE-PINMU-<id>-DIRECTION`, `CASE-PINMU-<id>-CAPTURE`, `CASE-PINMU-<id>-OUTCOME` for
Unknown direction, capture, or outcome; `CASE-PINMU-<id>-EXTERNAL` when the selector is
explicitly external (`selectorScope: "external"`) — the core's criterion is not what is being
checked for that relation.

### Failure patterns

No selector; selection with no criterion; selectee not classified or in two lists; selector =
selectee; inversion or capture without evidence; theory state and outcome contradict; selector
outside the declared core; scope mismatch or unspecified scope; evidence-only "not observed"
capture. Static gaps `PINMU-01`–`PINMU-03` cover criterion quality, rejected-variation bias, and
selector independence.

---

## 3. Stability gradient (央化)

**Module id:** `stability_gradient` · **Chinese:** 央化 · 阴 · 阳

### Definition

When there is a stable, low-entropy core selector (阴) and a group of unstable, mutating
peripheral selectees (阳), the core **arbitrages** (央化) the difference to integrate
variations that help it adapt. The gradient is not mere suppression: a core that only
suppresses peripheral variation has not completed 央化. The kernel checks the low-entropy core
side, the mutating periphery, a stated arbitration mechanism and criteria, evidenced
integration, suppression status, and gradient direction. It does not decide whether an
integration was adaptive. A medium-entropy core under a normal gradient is a soft warning
(`CoreEntropyNotLow`); a high-entropy "stable core" remains a hard `CoreNotLowEntropy`. The
entropy labels are qualitative (gap `GRAD-01`); the kernel does not compute a relative
core/periphery entropy comparison.

### Payload fields

`stabilityGradient`: `{coreSelectorHolon, coreSelectorName, coreEntropy, periphery[{id, name,
holon?, entropy, variation, evidence[]}], arbitration{mechanism, criteria[], mode, evidence[]},
integrated[{variation, into, how, evidence[]}], suppression{status, evidence[], note?},
gradientDirection, evidence[], note?}`.

### Hard checks

| Code | Meaning |
|---|---|
| `ArbitrationWithoutEvidence` | arbitration mode is not unknown but cites no source |
| `CoreNotLowEntropy` | normal gradient but core entropy is **high** (a high-entropy "stable core" contradicts the gradient) |
| `DanglingHolonRef` | core selector or periphery holon does not resolve |
| `DuplicateId` | duplicate periphery id |
| `GradientWithoutEvidence` | the gradient claim cites no source |
| `IntegrationClaimWithoutIntegration` | integration/mixed mode with no integrated variation |
| `IntegratedWithoutEvidence` | integrated variation cites no source |
| `NoPeriphery` | no peripheral variation source |
| `PeripheryWithoutEvidence` | periphery item cites no source |
| `SuppressionWithoutEvidence` | suppression status recorded without evidence |

### Soft checks

| Code | Meaning |
|---|---|
| `CoreEntropyNotLow` | medium-entropy core under a normal gradient (weak/relative gradient; soft finding) |
| `CoreMerelySuppresses` | suppression mode or pervasive suppression with no integration (央化 collapses to suppression) |
| `FlatGradient` | gradient recorded as flat |
| `GradientInversion` | gradient recorded as inverted (periphery selects/dominates core) |
| `PervasiveSuppression` | pervasive suppression recorded alongside integration |
| `PeripheryNotMutating` | periphery entropy is low under a normal gradient |
| `SuppressionContradictsIntegrationMode` | suppression some/pervasive but mode is integration |
| `SuppressionWithIntegration` | mode is suppression but integrated variations are recorded |

### Case gaps

`CASE-GRAD-CORE`, `CASE-GRAD-DIRECTION`, `CASE-GRAD-ARBITRATION`,
`CASE-GRAD-SUPPRESSION-STATUS`, `CASE-GRAD-PERIPHERY-<id>`, `CASE-GRAD-SUPPRESSION` (when the
core merely suppresses).

### Failure patterns

Core declared high entropy under a normal gradient (hard); medium entropy is a soft
`CoreEntropyNotLow`; integration claimed with nothing integrated; integrated variation without
evidence; core suppresses with no integration; periphery not mutating; inverted/flat gradient;
suppression pervasive alongside integration.
Static gaps `GRAD-01`–`GRAD-02` cover measured entropy and the normativity of integration.

---

## 4. Core and periphery

**Module id:** `core_periphery` · **Chinese:** 现实 · 现象 · 理论 · 论理

### Definition

文 (Latent Social Prior) contains a gradient of truth. **现实** is the high-confidence
consensus core. **现象** are emerging, low-confidence data, often contradictory and vague.
**理论** are propositions grounded in 现象. **论理** is the dialogical consolidation that
qualifies contradictory theories and moves a theory into the core. A healthy core-periphery
structure has: a high-confidence core with evidence; a live sensor (现象); theories and a path
to the core; honest contradiction handling; selective rather than over-absorbing integration.
An integrated theory should be verified or reported and not low-confidence (soft
`IntegratedTheoryAlleged` / `WeakIntegratedTheory`); an open contradiction with no f(6)
new-axis step anywhere raises `CASE-CP-NOAXIS`; and a path should start from a phenomenon
in the via-theory's `fromPhenomena`. The kernel checks these structures and flags premature
consensus, a calcified sensor, and over-absorption. It does not decide what the core should
believe.

### Payload fields

`corePeriphery`: `{consensusCore[{id, proposition, confidence, status, evidence[]}],
peripheralPhenomena[{id, description, confidence?, status, evidence[]}],
theories[{id, proposition, fromPhenomena[], confidence, status, evidence[], state}],
pathToCore[{id, from, via?, to, mechanism, status, evidence[]}],
contradictions[{id, claims[], status, handling, evidence[]}], consensusStatus,
confidenceGradient, sensorStatus, absorption{status, evidence[], note?}, evidence[], note?}`.

### Hard checks

| Code | Meaning |
|---|---|
| `ActiveSensorWithoutPhenomena` | sensor active but no phenomena recorded |
| `CompletedPathTheoryNotIntegrated` | completed path runs through a theory that is not integrated |
| `ContradictionWithoutEvidence` | contradiction cites no source |
| `CoreClaimWithoutEvidence` | core claim cites no source (in addition to the generic checks for high confidence/verified) |
| `DanglingContradictionClaimRef` | contradiction cites an undeclared claim |
| `DanglingCoreRef` | path endpoint is not a declared core item |
| `DanglingPhenomenonRef` | theory or path cites an undeclared phenomenon |
| `DanglingTheoryRef` | path `via` is not a declared theory |
| `DegenerateContradiction` | contradiction names fewer than two distinct claims |
| `DuplicateId` | duplicate id in the core-periphery id space |
| `PathWithoutEvidence` | path cites no source |
| `PrematureConsensus` | `consensusStatus: "settled"` while a contradiction is open |
| `TheoryWithoutPhenomenon` | theory names no grounding phenomenon |
| `UnknownCoreClaim` | core claim has `status: "unknown"` |
| `UnsupportedCorePeripheryFinding` | premature/calcified/over-absorbing/inverted/flat finding with no module evidence |

### Soft checks

| Code | Meaning |
|---|---|
| `AllegedCoreClaim` | core claim is only alleged |
| `CalcifiedSensor` | sensor recorded as calcified (case finding + gap) |
| `CompletedPathWithoutTheory` | completed path without a `via` theory |
| `ConfidenceInversion` | confidence gradient inverted |
| `ContestedStatusWithoutContest` | status contested but no open contradiction or candidate/contested theory |
| `FlatConfidenceGradient` | confidence gradient flat |
| `IntegratedTheoryAlleged` | theory marked integrated while status is alleged/unknown (soft finding + gap) |
| `IntegratedTheoryWithoutPath` | theory marked integrated but no completed path |
| `NoConfidenceGradientObserved` | normal gradient declared but all theories are high-confidence |
| `NoConsensusCore` | no consensus-core item |
| `NoPathToCore` | theories exist but no path to the core |
| `NoPeripheralPhenomena` | no peripheral phenomenon |
| `NoTheories` | no theory |
| `OverAbsorption` | absorption recorded as over-absorbing (case finding + gap) |
| `PathPhenomenonNotInTheory` | path starts from a phenomenon not in its via-theory's `fromPhenomena` |
| `PrematureConsensusRecorded` | `consensusStatus: "premature"` (case finding + gap) |
| `SelectivityUnsupported` | absorption selective but every theory is integrated and no contest is recorded |
| `WeakIntegratedTheory` | theory marked integrated while confidence is low (soft finding + gap) |
| `WeakConsensusCore` | core claim confidence is not high |

### Case gaps

`CASE-CP-CORE`, `CASE-CP-PHENOMENA`, `CASE-CP-THEORIES`, `CASE-CP-PATH`,
`CASE-CP-PATH-<path>`, `CASE-CP-CONTRADICTION-<id>`, `CASE-CP-PREMATURE`,
`CASE-CP-CALCIFIED`, `CASE-CP-SENSOR`, `CASE-CP-OVERABSORPTION`, `CASE-CP-ABSORPTION`,
`CASE-CP-CONFIDENCE`, `CASE-CP-CONSENSUS`, `CASE-CP-THEORY-<id>`,
`CASE-CP-PHENOMENON-<id>`, `CASE-CP-INTEGRATED-<theory>`,
`CASE-CP-INTEGRATED-ALLEGED-<theory>`, `CASE-CP-INTEGRATED-WEAK-<theory>`, `CASE-CP-NOAXIS`.

### Failure patterns

Settled consensus over an open contradiction; weak or alleged core; active sensor with no
phenomena; calcified sensor; all theories integrated with no rejection while claiming
selectivity; completed path through a non-integrated theory; integrated theory with no path;
integrated theory that is alleged/unknown or low-confidence; path whose phenomenon is not in
the theory's grounding; open contradiction with no f(6) axis anywhere; contradiction naming one
claim twice or citing undeclared claims; over-absorption. Static gaps `CORE-01`–`CORE-03`
cover confidence calibration, unrecorded contradictions, and unrecorded sensor loss.

---

## 5. De-Yi loop (德一)

**Module id:** `de_yi` · **Chinese:** 德 · 一 · 德一 · 勿 · 买方之终极

### Definition

Legitimate coordinating authority (德) emerges from need, not contract: the mother-child dyad
is the primordial instance. De attracts participation and produces a coordinated whole (一).
Three diagnostic tests distinguish functional De from power:

1. **Functional substitution** — if this level is removed, do lower holons suffer measurable,
   attributable harm? (Requires a removal counterfactual.)
2. **Upward accountability** — does the coordinating body depend on the lower rungs for its
   own persistence, and is that dependence structurally enforced?
3. **Nesting** — does this level enable, rather than suppress, lower-level De?

Four failure modes: **functional drift**, **accountability decoupling**, **nesting inversion**,
**calcification**. At every level there is a **buyer of last resort** that absorbs
contradictions (勿) lower levels cannot resolve; a **residual owner** carries what remains.
The kernel checks that the diagnostics and failure modes are coherent and evidenced, that
Unknowns become gaps, and that buyer/residual statuses are honest. It does not assign a De
score or decide legitimacy.

### Payload fields

`deYi.levels[]`: `{id, holon, coordinationFunction, de, yi, participation[{who, how,
evidence[]}], diagnostics{functionalSubstitution, upwardAccountability, nesting}, failureModes[
{mode, present, evidence[], note?}], buyerOfLastResort{status, holon?, description,
arisesAtHolon?, contradictionsAbsorbed?, evidence[]}, residualOwner{status, owner?, ownerHolon?,
residual, evidence[]}, note?}`.

### Hard checks

| Code | Meaning |
|---|---|
| `BuyerBelowContradiction` | named buyer is not the level where the contradiction arises or an ancestor of it |
| `BuyerWithoutEvidence` | named buyer cites no source |
| `BuyerWithoutHolon` | buyer status named but no holon |
| `DanglingHolonRef` | De-Yi level, buyer, arisesAt, or residual owner holon does not resolve |
| `DeYiDiagnosticUnsupported` | non-unknown diagnostic lacks basis or evidence |
| `DuplicateId` | duplicate De-Yi level id |
| `FailureModeContradictsDiagnostic` | failure mode present=true mapped to a passing diagnostic |
| `FailureModeWithoutEvidence` | failure mode present=true cites no source |
| `IncompleteFailureModeAssessment` | not all four failure modes assessed, or a duplicate mode |
| `MissingAccountabilityDependence` | upward accountability assessed without a dependence statement |
| `MissingNestingLowerDe` | nesting assessed without a lower-De statement |
| `MissingRemovalCounterfactual` | functional substitution assessed without a removal counterfactual |
| `NoParticipation` | the De-Yi loop records no participation |
| `ParticipationWithoutEvidence` | participation record cites no source |
| `ResidualOwnerNamedWithoutOwner` | residual status named but neither owner nor ownerHolon |
| `ResidualOwnerWithoutCarrier` | residual status distributed but neither owner nor ownerHolons names a carrier |
| `ResidualOwnerWithoutEvidence` | named, distributed, or unowned residual cites no source |
| `UnknownFailureMode` | failure mode label is not one of the four |

### Soft checks

| Code | Meaning |
|---|---|
| `BuyerWithoutOrigin` | named buyer has no `arisesAtHolon`; the at/above check cannot run |
| `CalcificationContradictsNesting` | calcification present while nesting test is pass (calcification is dynamic; verify) |
| `DuplicateDeYiHolon` | same holon assessed at two levels |
| `FailedDiagnosticWithoutFailureMode` | mapped diagnostic is fail but the corresponding failure mode is recorded as not present |
| `NoBuyerOfLastResort` | no buyer of last resort identified (case finding + gap) |
| `UnownedResidual` | residual recorded as unowned (case finding + gap) |

### Case gaps

`CASE-DEYI-<level>-<diagnostic>` (Unknown diagnostic), `CASE-DEYI-<level>-<failure_mode>`
(Unknown failure mode), `CASE-DEYI-<level>-BUYER` (absent or unknown buyer),
`CASE-DEYI-<level>-RESIDUAL` (unowned, distributed, or unknown residual). Unknown is never
converted to Fail.

### Failure patterns

Non-unknown diagnostic with no counterfactual/dependence/lower-De statement; failure mode
present against a passing diagnostic; incomplete four-mode assessment; buyer with no evidence,
no holon, or below the contradiction; named buyer with no `arisesAtHolon` (soft); buyer
absent/unknown; residual unowned (soft + gap), distributed (gap), named without owner/evidence,
or unknown; Unknown diagnostic or failure mode. `arisesAtHolon` is optional for a named buyer,
but omitting it disables the at/above check and raises `BuyerWithoutOrigin`. Static gaps
`DEYI-01`–`DEYI-03` cover removal identification,
accountability measurement, and legitimacy (which the kernel does not decide).

---

## 6. Macrosystemic consensus

**Module id:** `macrosystemic_consensus` · **Chinese:** 宏观系体 · 文明律 · SISO

### Definition

The Macrosystem (宏观系体) is the highest, most encompassing holon. Its consensus claims are
classified **core**, **contested**, or **periphery**, with confidence and evidence. **SISO**
(sovereign in, sovereign out) holds that the output's capacity for sovereignty cannot exceed
the sovereignty of the input record. The MS f(2) because-field is the **union** of all agent
f(2)s plus systemic reactions that no agent intends, or an MS-native construction from a named,
evidenced causal model. One agent's f(2) may not be presented as the MS f(2). A foreign "why"
may not be imported without translation into the case's coordination terms.
The status vocabulary is `verified`, `reported`, `alleged`, `unknown`; SISO ranks are
`unknown < alleged < reported < verified`. A contested claim that is `alleged`/`unknown` is an
open factual question and generates `CASE-MS-CONTESTED-<id>`; a `verified`/`reported` claim in
the contested region records an interpretive contest and does **not** generate a contested gap.
`claimsComplete: false` always generates `CASE-MS-PERSPECTIVE`, even when the union matches the
recorded agents. `basis: "ms_native"` requires a named `causalModel`; the model is not separately
evidenced (the f(2) evidence is required). The union check counts distinct `agentHolon`s; it
cannot tell whether two different holons carry the same perspective (`MS-01`).

### Payload fields

`macrosystemicConsensus`: `{msHolon, siso{input{description, status, evidence[]},
output{description, status, evidence[]}, constraint?}, claims[{id, statement, region,
confidence, status, evidence[]}], regions{core[], contested[], periphery[]}, f2{basis,
agentF2s[{agentHolon, reactions[], evidence[]}], systemicReactions[], msF2Union[],
claimsComplete, causalModel?, evidence[]}, whyImports[{id, why, origin, translated,
translation?, evidence[]}], evidence[]}`.

### Hard checks

| Code | Meaning |
|---|---|
| `AgentF2WithoutEvidence` | an agent f(2) cites no source |
| `DanglingHolonRef` | an agent holon does not resolve |
| `DanglingMsClaimRef` | a region list cites an undeclared claim |
| `DuplicateId` | duplicate claim or why-import id |
| `EmptyWhyTranslation` | `translated: true` but translation is blank |
| `IncompleteMsF2` | `claimsComplete: true` but union omits reactions |
| `MsClaimInMultipleRegions` | claim listed in more than one region |
| `MsCoreClaimWithoutEvidence` | core claim cites no source (beyond generic checks) |
| `MsF2WithoutEvidence` | MS f(2) cites no source |
| `MsNativeF2Unsupported` | `basis: "ms_native"` without a named causal model |
| `MsRegionMismatch` | claim's `region` field disagrees with the region list |
| `MsUnknownCoreClaim` | core claim has `status: "unknown"` |
| `SisoOverclaim` | output status rank exceeds input status rank |
| `SisoWithoutEvidence` | non-unknown SISO side cites no source |
| `SinglePerspectiveAsMsF2` | `basis: "union"` with fewer than two distinct agent perspectives |
| `UnclassifiedMsClaim` | claim is in no region list |
| `UntranslatedForeignWhy` | `translated` is not true |
| `WhyImportWithoutEvidence` | why import cites no source |

### Soft checks

| Code | Meaning |
|---|---|
| `DuplicateAgentF2` | same agent holon appears more than once in `agentF2s` |
| `MsAllegedCoreClaim` | core claim is only alleged |
| `MsHighConfidenceAlleged` | claim is high-confidence but only alleged |
| `MsWeakCoreClaim` | core claim confidence is not high |
| `NoMsCoreClaims` | no MS core claim (case finding + gap) |
| `NoSystemicReactions` | no systemic reactions recorded in the MS because-field |
| `PerspectiveTruncation` | union omits reactions and `claimsComplete` is not true (case gap) |
| `UnlabeledMsF2Reaction` | union contains reactions not attributed to any agent or systemic list |

### Case gaps

`CASE-MS-CONTESTED-<claim>` (each contested claim whose status is alleged/unknown),
`CASE-MS-CORE` (no core claim),
`CASE-MS-PERIPHERY` (no periphery claim), `CASE-MS-SISO` (SISO unverified),
`CASE-MS-PERSPECTIVE` (recorded truncation **or** `claimsComplete: false`, even with no missing
reactions).

### Failure patterns

Single agent f(2) declared as the MS f(2) (union with <2 distinct agents); union omitting
agent/systemic reactions (hard when `claimsComplete: true`, soft truncation otherwise);
`ms_native` without a causal model; unclassified/misclassified claims; weak/alleged/unknown
core claim; contested alleged/unknown claims (gap) vs verified/reported contested claims
(interpretive contest, no gap); `claimsComplete: false` (gap); SISO overclaim (including
alleged→reported or reported→verified); unverified SISO; untranslated or unevidenced foreign
why; no systemic reactions. Static gaps `MS-01`–`MS-03` cover unmodelled agents, unregistered
imports, and SISO measurement.

---

## 7. Evidence discipline

**Module id:** `evidence` · **Chinese:** 证据 · 信度 · 未知

### Definition

Cross-cutting discipline applied to the whole payload. Every evidence token is a declared
source id. Verified, reported, and high-confidence assertions cite evidence; direct vs
secondary is labeled. Status vocabulary: **verified** (checked against a direct source),
**reported** (professional reporting or a reproduced document; not a retrieved primary
record), **alleged** (asserted by a party), **unknown**. Reported claims cite their report and
do not trigger `IndirectOnlyEvidence`; verified claims resting only on `direct: false` sources
do (all-or-nothing; `direct` is analyst-assigned — gap `EVID-01`). Unknown is first-class and
never converted to Fail. Each analyst-declared Unknown becomes a gap. Falsifiers name concrete
observations; `VagueFalsifier` is lexical only (`EVID-02`). Prohibited content: legitimacy/De
score fields or language, auto-publish fields, "the kernel proves" language, and motive/guilt
assertions. The language lint is heuristic: a 200-character negation window that resets at
sentence boundaries can miss paraphrase or flag quoted language (gap `EVID-02`).

### Hard checks

| Code | Meaning |
|---|---|
| `DanglingEvidenceRef` | evidence token is not a declared source id |
| `DuplicateId` | duplicate source, unknown, or falsifier id |
| `ForbiddenField` | forbidden field key (legitimacyScore, deScore, score, verdict, guilt, motive, publish, autoPublish, distribution, ...) |
| `HighConfidenceWithoutEvidence` | high-confidence assertion cites no source |
| `InvalidTimestamp` | unparseable `case.asOf` or `sources[].accessed` |
| `KernelProvesPhrase` | text says the kernel proves/demonstrates/establishes/certifies (non-negated) |
| `MotiveGuiltAsVerified` | verified/high-confidence assertion uses motive/guilt language |
| `ReportedWithoutEvidence` | status `reported` cites no report/source |
| `UnknownEvidenceToken` | evidence token is `Unknown`/`N/A`/`none` instead of a source id |
| `VerifiedWithoutEvidence` | verified assertion cites no source |

### Soft checks

| Code | Meaning |
|---|---|
| `AllegedWithoutEvidence` | alleged assertion cites no source |
| `IndirectOnlyEvidence` | verified/high-confidence assertion rests only on `direct: false` sources (all-or-nothing; reported status is exempt) |
| `MotiveOrGuiltLanguage` | non-negated motive/guilt language in non-verified text |
| `NoDirectSource` | no source is marked direct |
| `ScoreLanguage` | non-negated legitimacy/De score language |
| `VagueFalsifier` | falsifier test is lexically vague ("more research") or shorter than 25 characters; semantic weakness is not detected |

### Case gaps

`CASE-UNK-<unknown>` for each analyst-declared Unknown (module from the unknown's `module`,
type from its `type`, default `empirical`).

### Failure patterns

Dangling evidence references; `"Unknown"` used as a token; verified/high-confidence claims
with no evidence; reported claims with no source; only secondary sources under a verified
claim; forbidden score/verdict/publish fields; "the kernel proves"; motive/guilt language;
vague falsifiers; missing Unknowns. Static gaps `EVID-01`–`EVID-02` cover source
authenticity/quote fidelity, the analyst-assigned `direct` flag and all-or-nothing indirect
check, and the heuristic/lexical nature of the lint and falsifier check.

---

## Schema-level error

`SchemaViolation` — the payload does not satisfy `schema/ec_payload.schema.json`. Schema
errors are hard errors from the `schema` module; semantic checks are skipped, and the gap
register carries only the static gaps. Each schema issue is reported with a JSON path.

---

## Static gap register (27)

The static gaps are carried by every result (`source: "static"`); case gaps are generated
from the payload. See [STATUS.md](../../docs/ec/STATUS.md) and [EC_KERNEL.md](EC_KERNEL.md) §6.

| Id | Module | One-line gap |
|---|---|---|
| `NESTED-01` | nested_loop | holon boundary and level mapping are analyst frames |
| `NESTED-02` | nested_loop | tempo periods are proxies, not measured clocks |
| `NESTED-03` | nested_loop | no-central-clock is checked structurally, not observed |
| `NESTED-04` | nested_loop | descent/return is inferred; counterfactual not identified |
| `NESTED-05` | nested_loop | an open snapshot's future completion is unknown |
| `NESTED-06` | nested_loop | f-step dating is asserted, not measured |
| `NESTED-07` | nested_loop | event model is ascent-only; no downward endorsement kind |
| `PINMU-01` | pin_mu | selection criteria are not measurable ex ante |
| `PINMU-02` | pin_mu | rejected variations are subject to recording bias |
| `PINMU-03` | pin_mu | selector independence/capture is not measured |
| `GRAD-01` | stability_gradient | core/periphery entropy is qualitative, not measured |
| `GRAD-02` | stability_gradient | integration quality/adaptation is not judged |
| `CORE-01` | core_periphery | confidence labels are uncalibrated |
| `CORE-02` | core_periphery | unrecorded contradictions are invisible |
| `CORE-03` | core_periphery | unrecorded sensor loss/absorption is invisible |
| `DEYI-01` | de_yi | removal counterfactual/causal identification is not verified |
| `DEYI-02` | de_yi | upward accountability is structural, not measured |
| `DEYI-03` | de_yi | legitimacy is not decided |
| `MS-01` | macrosystemic_consensus | unmodelled agents/systemic reactions cannot be detected |
| `MS-02` | macrosystemic_consensus | unregistered foreign imports are invisible |
| `MS-03` | macrosystemic_consensus | SISO is a status ordering, not a causal measurement |
| `EVID-01` | evidence | source authenticity/quote fidelity not verified; `direct` is analyst-assigned |
| `EVID-02` | evidence | language lint and VagueFalsifier are heuristic/lexical |
| `KERNEL-01` | kernel | Lean core covers only nested loop + pin-mu; other modules are Python-only |
| `KERNEL-02` | kernel | no automatic extraction or independent critic stage in the kernel |
| `KERNEL-03` | kernel | no downstream-overclaim gate; no legitimacy/De score by design |
| `KERNEL-04` | kernel | no differential test against DO's De-Yi/f-mode semantics; siblings can drift (EC Lean↔Python differential covers nested loop + pin-mu only) |

*EC Kernel 0.2.0-alpha. "The Plain Questions — EC Kernel Essays" is Lin Suwen's EC Kernel
series; EC Commentary is the separate DO distribution pipeline. The kernel is a method; the
essay is authored by Lin Suwen. The record wins.*
