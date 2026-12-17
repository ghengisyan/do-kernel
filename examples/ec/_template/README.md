# EC Kernel template payload

`payload.json` is a **synthetic** case that demonstrates every required section of the EC
Kernel schema (0.2) and every check module. It is not a real-world claim; its sources are
`example.org` placeholders. Copy it, replace the case, holons, events, sources, and claims,
and run `verify`.

```powershell
cd "D:\2027Vault\DO Kernel"

# copy the template to a new case directory (refuses to overwrite without --force)
python -m ec_kernel template --out "examples\my-case\payload.json"

# verify (clean: 0 hard errors, 0 soft warnings, 27 static + 6 case gaps)
python -m ec_kernel verify --payload "examples\my-case\payload.json"

# internal brief and claim ledger
python -m ec_kernel brief  --payload "examples\my-case\payload.json" --out "examples\my-case\brief.md"
python -m ec_kernel ledger --payload "examples\my-case\payload.json" --out "examples\my-case\ledger.md"
```

Schema: [`../../schema/ec_payload.schema.json`](../../../schema/ec_payload.schema.json) ·
Spec: [`../../references/ec/EC_KERNEL.md`](../../../references/ec/EC_KERNEL.md) ·
f-steps: [`../../references/ec/F_STEPS.md`](../../../references/ec/F_STEPS.md) ·
Keywords: [`../../references/ec/KEYWORDS.md`](../../../references/ec/KEYWORDS.md)

The kernel is a method. The essay is authored by Lin Suwen (林素问); see
[`../../AUTHORS.md`](../../../docs/ec/AUTHORS.md). The EC Kernel essay series is **"The Plain
Questions — EC Kernel Essays"**; EC Commentary is the separate DO pipeline with Kairos Vale.

---

## What the template demonstrates

| Section | Template content | Why it matters |
|---|---|---|
| Holons | H0 frontline (12 h), H1 regional (168 h), H2 macrosystem/root (8760 h) | root is the highest level; child level < parent; parent slower than child |
| Boundary events | E1 H0→H1 (phenomenon, timed 08:00 +08), E2 H1→H2 (contradiction), E3 H1→H2 (phenomenon, reported) | events are f(1) detection, ascend to strict ancestors, are not actions; reported vs verified |
| f-cycles | H0 f4-only; H1 and H2 learning; H2 descends f(7)→f(3)→return→f(7); `cycleStatus: "closed"` | f4-only vs f5–f7 learning; nested descent; no forward skip; open/dormant/closed |
| Timing | E1 timed 08:00 +08; H1 responds 09:30 +08 same day; H1 f(1) date-only on the same day | time-of-day ordering via ISO datetimes; date-only = calendar day (same-day not "before") |
| Step evidence | load-bearing steps (trigger, descent, rest, wrap) carry `evidence` | `CASE-STEP-DATING` when load-bearing steps are unsourced |
| Closures | CL1 f4_only (`rest`); CL2, CL3 learning (`wrap`) | every closure is linked; dates match; modes actually visited |
| Pin mu | H2 selects T1; rejects T2; T3 pending; criterion stated; `selectorScope: "core"`; capture not observed with note | selector ≠ selectee; criterion; outcome lists; scope; capture basis |
| Stability gradient | H2 low-entropy core; H0/H1 high-entropy periphery; integration arbitration; no suppression | 央化 as integration, not mere suppression |
| Core–periphery | C1 core; P1/P2 phenomena; T1 reported/high and integrated, T2 rejected, T3 candidate; PT1 completed, PT2 open; X1 contradiction open; consensus contested | 现实/现象/理论/论理; path to core; integrated theory should not be alleged/low; honest contradiction; no premature consensus |
| De-Yi | DY1 at H2: De, Yi, participation, diagnostics (partial/partial/pass), all four failure modes false, buyer H2, residual owner named | diagnostics and failure modes coherent; buyer above contradiction; residual owned |
| MS consensus | MS1 core, MS2 contested, MS3 periphery; SISO verified→verified; f2 union of H0/H1/H2 + 2 systemic reactions; one translated why import | no single agent f2 as MS f2; SISO; foreign why translated |
| Evidence | S1 official record, S2 dataset, S3 interview; direct; E3 and T1 use `reported`; Unknowns U1–U3; falsifiers F1–F3 | sources resolve; verified/reported/high claims evidenced; concrete falsifiers |

The clean result is not a solved case: the gap register carries **27 static gaps and 6 case
gaps** (open path PT2, open contradiction X1, contested alleged MS2, and Unknowns U1–U3).

---

## Key conventions (read before editing)

### Levels and the holon tree

- **One root**, the macrosystem (`macrosystemicConsensus.msHolon`), with `parent: null`.
- **`level` 0 is the lowest analyzed holon; the root is the highest number.** A child's level
  must be lower than its parent's; normally exactly one lower (`root 2 → child 1 → grandchild
  0`). `LevelOrderViolation` is hard; `LevelGap` is soft.
- `level` is analysis-local. The EC Terms' Self/Dyad/…/State numbering is not imposed.
- Every holon has `function`: what it does that its constituents cannot.
- `tempo.periodHours` is a positive number (order-of-magnitude proxy). Parent ≥ child.

### Mode history and closures

Step kinds:

| Kind | Must | Effect |
|---|---|---|
| `start` | be first | opens the recorded history at any mode (usually 0) |
| `ascend` | `mode = current + 1`, current ≤ 6 | moves up one mode; re-ascending to the saved mode pops a descent |
| `descend` | `mode < current`; cite `triggerEvent` or `reason` | nested re-entry to an earlier mode; pushes current |
| `return` | `mode = saved enclosing mode` | pops the descent |
| `rest` | current f(4); `mode: 0`; `closureId`; empty stack | closes an **f4_only** cycle |
| `wrap` | current f(7); `mode: 0`; `closureId`; empty stack | closes a **learning** cycle |

- `currentMode` must equal the last step's `mode`; `cycleCount` must equal the number of
  `wrap` steps (omit it if unsure).
- `cycleStatus` (optional): `open` (default for a mid-cycle snapshot; produces
  `CASE-OPEN-*`), `dormant` (observer/standing holon with no expected closure; **no** open
  gap), `closed` (at rest; a mid-cycle snapshot declared closed is `CycleStatusMismatch`).
- **Evidence on steps:** load-bearing steps (a `triggerEvent`, or `descend`/`rest`/`wrap`)
  should carry `evidence`. Unsourced load-bearing steps produce `CASE-STEP-DATING`: mode-step
  dates are analyst periodisation except where sourced. The template evidences its load-bearing
  steps and discloses periodisation in `case.limits`.
- Every closure is linked from exactly one rest/wrap; every rest/wrap links a closure of the
  same holon. Dates must match (same calendar day).
- `f4_only`: `modesRun` includes 4 and ends at 4, excludes 5–7, `residual` ≠ `"present"`, no
  `learning` object.
- `learning`: linked from a `wrap`; `modesRun` includes 4,5,6,7 and ends at 7; `learning` has
  non-blank `f5`, `f6`, `f7`, `revised`, and non-empty `evidence`.
- **Open snapshot:** end `modeHistory` at the last evidenced mode, set `currentMode`, and do
  **not** add a closure/wrap. The kernel emits `CASE-OPEN-<holon>` and no error. Do not invent
  a closure to close an incomplete cycle. An observer holon that is not expected to close at
  this horizon may be marked `cycleStatus: "dormant"` (no open gap). A live snapshot is
  `open` (or omit `cycleStatus`).
- A descent still open at the cutoff is also a legitimate snapshot.

### Time-of-day ordering

- Date-only strings denote the calendar day; offset-aware datetimes are compared as UTC
  instants. When either side is date-only, ordering is by calendar date, so a date-only
  response on the same day as a timed event is **same-day, not before**.
- The template times E1 at `2026-10-03T08:00:00+08:00` and H1's f(2) response at
  `2026-10-03T09:30:00+08:00`; H1's earlier f(1) is date-only on 3 October. Use ISO datetimes
  when the record gives a time of day (e.g. 09:30 vs 19:30).

### f-step pinning (f(1) vs f(4) vs f(6)/f(7))

The kernel pins Function Space operationally: **f0 labeling → f1 detection/boundary event →
f2 because-field → f3 evaluation/search → f4 selection/action/closure → f5 residual → f6 new
axis/structural revision → f7 integration**. `fsteps clarified.md` calls f(4) "destructive
interference" and EC Terms calls f(4) 离/then; the kernel reads that as the action/resolution
at f(4), which is why f(4) is the closure point. For a public announcement that is both an
action and a new axis, model the action/closure at f(4) and record the new axis in the
learning closure's `f6`/`revised` when the cycle wraps (or leave it open). The boundary
events (现象) are f(1), never f(4). EC Terms' 乾/do at f(1) and 兑/now (checksum) at f(6) are
disclosed as tensions and read as the cycle's onset and the structural-revision moment; see
`references/ec/F_STEPS.md` §1.1–1.2.

### Evidence

- Every `evidence` / `criterionEvidence` element is a source ID (`S1`, `S2`, …). Do **not**
  write `"Unknown"` as a token; use `status: "unknown"` with `evidence: []`.
- Status vocabulary: `verified` (checked against a direct source), `reported` (professional
  reporting or a reproduced document; not a retrieved primary record), `alleged` (a party's
  assertion), `unknown`. `verified`, `reported`, and `confidence: "high"` require evidence.
  `alleged` may have evidence (and should); an alleged claim with no evidence gets a soft
  `AllegedWithoutEvidence`. A `reported` claim with no source is hard
  `ReportedWithoutEvidence`.
- Sources have `direct: true|false`. **Verified** claims (and high-confidence non-`reported`
  claims) resting only on `direct: false` sources get a soft `IndirectOnlyEvidence`;
  `reported` is exempt because its evidence is reporting. The check is all-or-nothing.
- `unknowns` must be non-empty; each becomes a case gap. `falsifiers` must be non-empty and
  concrete (short or "more research" tests get `VagueFalsifier`).
- Keep the **analysis cutoff `asOf`** at or after all events, steps, and closures.

### De-Yi

- All three diagnostics are required: `functionalSubstitution`, `upwardAccountability`,
  `nesting`. Each has `finding` (`pass|partial|fail|unknown`) and `evidence`. Non-unknown
  findings also need `basis` plus the specific statement: `removalCounterfactual`,
  `dependence`, `lowerDe`.
- All four failure modes must be assessed exactly once: `functional_drift`,
  `accountability_decoupling`, `nesting_inversion`, `calcification`, each with `present`
  (`true|false|"unknown"`). `present: true` needs evidence and cannot map to a `pass`
  diagnostic (functional_drift → functionalSubstitution; accountability_decoupling →
  upwardAccountability; nesting_inversion → nesting; calcification → nesting is a soft warning
  because calcification is a dynamic failure).
- A diagnostic `fail` with its mapped failure mode `false` gets a soft
  `FailedDiagnosticWithoutFailureMode`. `partial` with failure modes false is fine.
- `buyerOfLastResort.status`: `named` (needs `holon` and evidence; buyer must be the
  contradiction's holon or an ancestor), `absent` (soft + gap), or `unknown` (gap). Give
  `arisesAtHolon` when known; a named buyer without it gets soft `BuyerWithoutOrigin` and the
  at/above check cannot run.
- `residualOwner.status`: `named` (owner or ownerHolon, evidence), `distributed`
  (`owner`/`ownerHolons` list the carriers; gap, not warning), `unowned` (soft + gap; give
  evidence for the finding), or `unknown` (gap). `residual` must describe what remains.

### Core–periphery and MS consensus

- `consensusStatus: "settled"` while any contradiction is `open` is **hard**
  `PrematureConsensus`. Use `"contested"` when a tension is open. `"premature"` records the
  finding (soft + gap).
- `sensorStatus: "active"` requires at least one phenomenon. `"calcified"` records the finding
  (soft + gap; module evidence required).
- An `integrated` theory needs a completed `pathToCore` with `via` that theory. A completed
  path's `via` theory must be `integrated`; a path's `from` should be in the theory's
  `fromPhenomena`. An integrated theory should be `verified` or `reported` and not
  low-confidence: `alleged`/`unknown` gives soft `IntegratedTheoryAlleged` + gap; `low`
  confidence gives `WeakIntegratedTheory` + gap.
- An open contradiction with no f(6) step or f(6) learning content anywhere gives gap
  `CASE-CP-NOAXIS` (EC Terms read a contradiction as a signal to ascend to f(6)).
- MS `claims` are partitioned by `regions` (core/contested/periphery); `claim.region` must
  agree. Core claims must be evidence-backed, not `unknown`; weak/alleged core claims warn.
  Contested claims that are `alleged`/`unknown` get `CASE-MS-CONTESTED-<id>`; a
  `verified`/`reported` claim in the contested region records an interpretive contest without
  a gap.
- MS `f2`: use `basis: "union"` with **at least two distinct agent holons**; `msF2Union` must
  contain every agent reaction plus every `systemicReactions` item. If you cannot claim
  completeness, set `claimsComplete: false`: it always produces gap `CASE-MS-PERSPECTIVE`
  (and a soft `PerspectiveTruncation` if reactions are missing), instead of hard
  `IncompleteMsF2`. For an MS-native f(2), set `basis: "ms_native"`, provide a `causalModel`,
  and f(2) evidence.
- SISO: `input` and `output` each have `description`, `status`, `evidence`. Output status may
  not exceed input status (`SisoOverclaim`); unknown sides become a gap.
- `whyImports` may be empty. Any import must be `translated: true` with a non-blank
  `translation` and evidence. Unregistered imports are invisible to the kernel (`MS-02`).

### Forbidden content

Do not add fields or language for: legitimacy/De score, verdict, guilt, motive, criminal/
corrupt intent, bad faith, auto-publish, distribution. The schema rejects unknown keys, and
the evidence module's language lint flags non-negated phrases such as "the kernel proves",
"guilt", "motive", "legitimacy score". State conduct and records, not states of mind; if a
source alleges something, mark it `alleged` and attribute it.

---

## Adapting the template: a checklist

1. **Copy and rename.** Set `case.id`, `title`, `topic`, `asOf`, `analyst`, `scale`,
   `claimScope`, `coordinationQuestion`, `limits`. Replace the synthetic sources with the
   real source packet; keep `direct` honest.
2. **Map the holons.** Decide the levels actually analyzed; root = highest. Names may be
   institutions or coordination positions. Set `function` and proxy tempos; keep parent ≥
   child. Do not create a second root.
3. **Record the f-cycles from the record.** For each holon, list the evidenced mode steps with
   dates and trigger events. Do not invent closures; end at the cutoff if the cycle is open.
   Cite a boundary event only from a step dated on/after it. Use `descend`/`return` where a
   higher holon re-enters an earlier mode; do not skip forward. Attach `evidence` to
   load-bearing steps (trigger, descent, rest, wrap). Use `cycleStatus: "dormant"` for
   observers that are not expected to close; `closed` only at rest; `open`/omit for live
   snapshots.
4. **Boundary events.** List the 现象/contradictions that reached higher levels. From-lower →
   to-ancestor; external events use `fromHolon: null`. Mark status honestly
   (`verified`/`reported`/`alleged`/`unknown`); verified/reported need evidence. Use ISO
   datetimes when the record gives a time of day.
5. **Pin mu.** Name the real selector (a holon or a named core, e.g. 现实) and selectee(s);
   state the criterion and its evidence; set `selectorScope` (`core`/`delegated`/`external`);
   record selected/rejected/pending; check capture and direction honestly, including a
   `basis`/`note` for "not observed". If the record shows inversion/capture, record it with
   evidence (it is a soft finding, not an error).
6. **Stability gradient.** Identify the low-entropy core and mutating periphery; state the
   arbitration mechanism and criteria; list what was actually integrated with evidence; record
   suppression status. If the core only suppresses, record it (soft + gap) rather than
   pretending integration.
7. **Core–periphery.** State the current 现实 propositions with confidence and evidence; list
   现象; list 理论 with grounding phenomena, confidence, status, state; record paths to core
   (completed/open/blocked); record contradictions and how they are held; set
   `consensusStatus`, `confidenceGradient`, `sensorStatus`, `absorption` honestly.
8. **De-Yi.** For each coordinating level: De, Yi, participation; three diagnostics with
   basis/evidence and the specific statements; all four failure modes; buyer and residual.
   Where the record does not support a test, use `finding: "unknown"` with
   `whatWouldResolve`; do not turn Unknown into Pass or Fail. A named buyer must be at/above
   the contradiction and should give `arisesAtHolon`; `absent`/`unowned`/`distributed` are
   legitimate findings/gaps.
9. **MS consensus.** State core/contested/periphery claims and regions; SISO; f(2) union (or
   ms-native) with ≥2 agents; foreign why imports translated. Keep the central f(2) plural
   and the central f(7) incomplete only if the record is incomplete; a `claimsComplete: false`
   is recorded as a gap. Use `reported` for what professional reporting supports; do not
   file a verified/reported claim as a contested factual Unknown.
10. **Unknowns and falsifiers.** List what the record cannot establish, each with why and what
    would resolve it; write concrete falsifiers (a record or observation that would show the
    claim is false). Re-run verify; read every hard error and soft warning; run `brief`.

### Common hard errors and fixes

| Code | Typical fix |
|---|---|
| `SchemaViolation` | read the JSON path; check enums, required keys, `additionalProperties`; do not add custom fields |
| `LevelOrderViolation` / `LevelGap` | root is highest; child < parent; normally one rung apart |
| `InvalidAscend` | no forward skip; f(4)→f(7) needs f(5), f(6) or an open snapshot at f(4) |
| `InvalidRest` / `InvalidWrap` | rest from f(4) and land at f(0); wrap from f(7) and land at f(0) |
| `RestClosureMismatch` / `WrapClosureMismatch` | rest ↔ f4_only, wrap ↔ learning; matching dates |
| `UnlinkedClosure` / `RestRequiresClosure` / `WrapRequiresClosure` | every closure linked exactly once |
| `ClosureModeNotVisited` | only claim modes actually visited since the previous rest/wrap |
| `F4OnlyClosureWithResidual` | a present residual requires an f(5)–f(7) learning closure; do not close at f(4) |
| `CycleStatusMismatch` | `closed` only at rest; `open`/`dormant` only for a mid-cycle snapshot |
| `ResponsePrecedesEvent` | date the step on/after the cited event (use ISO datetimes for time-of-day order; date-only = calendar day) |
| `EventDoesNotAscend` | `toHolon` must be a strict ancestor of `fromHolon` (or `fromHolon: null`) |
| `TempoInversion` | parent tempo ≥ child tempo |
| `SelectorScopeMismatch` | `selectorScope` must agree with `selectorHolon` relative to the declared core; external may have null holon |
| `PrematureConsensus` | use `consensusStatus: "contested"` while a contradiction is open, or resolve it |
| `SinglePerspectiveAsMsF2` | list ≥2 distinct agent holons in `f2.agentF2s` with their reactions |
| `IncompleteMsF2` | add the missing reactions to `msF2Union`, or set `claimsComplete: false` (which adds a gap) |
| `UntranslatedForeignWhy` | set `translated: true`, write the translation, cite evidence, or drop the import |
| `FailureModeContradictsDiagnostic` | do not mark a failure mode present when its diagnostic is pass; reconcile |
| `SelectionWithoutCriterion` | state the criterion (and `criterionEvidence`) |
| `DanglingEvidenceRef` | use source IDs declared in `sources`; never `"Unknown"` as a token |
| `ReportedWithoutEvidence` | a `reported` claim must cite the report/reproduced document |
| `KernelProvesPhrase` / `MotiveGuiltAsVerified` | state what the record shows; mark allegations alleged; keep the kernel's role structural |

### Common soft warnings worth reading

`SelectorInversion`, `SelectorCapture`, `SelectorScopeUnspecified`, `CoreEntropyNotLow`,
`CoreMerelySuppresses`, `GradientInversion`, `CalcifiedSensor`, `OverAbsorption`,
`PrematureConsensusRecorded`, `IntegratedTheoryAlleged`, `WeakIntegratedTheory`,
`UnownedResidual`, `NoBuyerOfLastResort`, `BuyerWithoutOrigin`, `PerspectiveTruncation`,
`IndirectOnlyEvidence`, `MotiveOrGuiltLanguage`, `VagueFalsifier`, `TriggerEventNotUpstream`,
`UnresolvedResidual`, `PathPhenomenonNotInTheory`, `NoMsCoreClaims`.
Warnings are case findings or review prompts, not verdicts; carry them into the analysis or
fix the payload. `SelectorCapture`/`SelectorInversion` are legitimate diagnoses when
evidenced.

---

## For the Chen Jining analyst

The kernel is at **0.2.0 / schema 0.2**; all changes are additive and a 0.1 payload remains
valid. For the Chen case (the payload is the case agent's scope):

**Current state (fresh run on 0.2.0):** the Chen payload is at schema 0.2 and verifies
**clean — 0 hard errors, 0 soft warnings, 81 gaps (27 static + 54 case)**. It already uses
`reported` statuses, PM7 `selectorScope: "external"`, H40/H35 `dormant`, DY1/DY2
`distributed`, T1 verified/high, all 16 load-bearing steps evidenced, and
`claimsComplete: false` (with `CASE-MS-PERSPECTIVE`). The guidance below remains the
checklist for further edits.

- Keep the Nov 24 announcement as an f(4)/f(6) public event in the central loop; put the
  f(1) boundary events (Nvidia / Megaspeed / civil-case 现象 reaching the centre) in
  `boundaryEvents` with `fromHolon: null` if external or a lower holon if internal.
- `f2.agentF2s` should be plural (≥2 distinct agent holons); the central f(2) must not be one
  agent's perspective presented as the MS f(2).
- As of 17 December, the central f(7) is incomplete: end `modeHistory` at the last evidenced
   mode (7 or 6), `currentMode` accordingly, no `wrap`, no closure; leave `cycleCount`
   absent/0. Do not invent a learning closure. The kernel records `CASE-OPEN-<holon>`; mark
   observer/standing holons `cycleStatus: "dormant"` if no closure is expected at this horizon.
- Use `status: "reported"` for professional reporting (e.g. the Bloomberg rack/collateral
   report, the Reuters CSRC/IPO report, the Songjiang hearing listing reproduced by outlets);
   reserve `verified` for what a direct source supports. `reported` cites its report and does
   not trigger `IndirectOnlyEvidence`.
- Give PM7 `selectorScope: "external"` (with `selectorHolon: null` or a declared non-core
   holon); an external selector produces gap `CASE-PINMU-PM7-EXTERNAL`, not a warning. A null
   `selectorHolon` with no scope now warns `SelectorScopeUnspecified`.
- Attach `evidence` to load-bearing mode steps and disclose periodisation in `case.limits`;
   unsourced load-bearing steps produce `CASE-STEP-DATING`.
- `claimsComplete: false` now always produces `CASE-MS-PERSPECTIVE`; contested
   `verified`/`reported` claims (e.g. MS7) no longer produce a contested gap.
- T1/PT1: an integrated theory that is `alleged` gets soft `IntegratedTheoryAlleged` + gap;
   verify/report it or split the verified official account from the alleged content.
- Use `residualOwner.status: "distributed"` with `ownerHolons` if the essay says "no single
   formal owner"; named residuals should give `arisesAtHolon` (else soft
   `BuyerWithoutOrigin`).
- Record the source packet in `sources` with honest `direct` labels; evidence arrays are
   source IDs only. Use `status: "unknown"` for what the record cannot establish.
- Re-run `verify`; refresh `verify_result.json`, `kernel_brief.md`, `kernel_ledger.md`, and
   hashes.
- Report schema friction in `reports/ec-cases/chen-jining/kernel-feedback.md`; do not edit
  `ec_kernel/` or `schema/`. If the schema must change, the architect records it in
  `CHANGELOG.md` and updates this template.

*The kernel is a method; the essay is authored by Lin Suwen. The record wins.*
