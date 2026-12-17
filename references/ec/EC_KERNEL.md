# EC Kernel — formal specification (alpha 0.2.0)

**Kernel:** EC Kernel 0.2.0 (alpha)
**Schema:** `schema/ec_payload.schema.json`, `schemaVersion: "0.2"` (0.1 payloads remain valid)
**Status:** research prototype. Interfaces, codes, and schema may change; see [CHANGELOG.md](../../docs/ec/CHANGELOG.md).
**Byline:** [Lin Suwen / 林素问](../../docs/ec/AUTHORS.md) (provisional; the kernel is a method, the essay is
authored by Lin Suwen).
**Series:** "The Plain Questions — EC Kernel Essays" (working label). EC Commentary is the
separate DO distribution pipeline with Kairos Vale; see [AUTHORS.md](../../docs/ec/AUTHORS.md).

This document specifies what the kernel checks, how the payload is interpreted, what the
result contains, and — equally important — what the kernel does not and cannot establish.
The keyword-by-keyword catalogue (definitions, checks, failure patterns) is
[KEYWORDS.md](KEYWORDS.md); the f-step semantics are [F_STEPS.md](F_STEPS.md).

---

## 1. Purpose and scope

EC Kernel is a **deterministic structural checker** for an analyst-authored case payload in
the Evolutionary Cybernetics (EC) framework. It checks six keyword modules plus cross-cutting
evidence discipline:

1. **Nested asynchronous loop** — f(0)–f(7) cycles across holons, at local tempos, with
   boundary-event ascent, descent/re-entry, and honest closures/snapshots.
2. **Pin mu (牝牡)** — selector/selectee, criterion, selected/rejected/pending, direction,
   capture/inversion.
3. **Stability gradient (央化)** — low-entropy core arbitraging peripheral variation into
   integration (not mere suppression).
4. **Core and periphery** — 现实 / 现象 / 理论 / 论理, confidence, contradictions, path to
   core, sensor health, absorption.
5. **De-Yi loop (德一)** — De, Yi, participation, three diagnostics, four failure modes,
   buyer of last resort, residual owner.
6. **Macrosystemic consensus** — MS claims (core/contested/periphery), SISO, MS f(2) union,
   foreign-why translation.
7. **Evidence discipline** — source references, directness, status discipline, Unknown as
   first-class, falsifiers, and prohibited score/verdict/publish/motive/guilt/proof language.

### 1.1 Positioning vs DO Kernel

EC Kernel is a **sibling, not a replacement**, and it is not the first kernel to cover
coordination. The **DO Kernel** already contains:

- a Lean f(0–7) `HolonState` transition guard (`DO Kernel/kernel/ECKernel.lean`);
- a coordination layer: holons, contradictions and the buyer of last resort, a
  promise/redemption ledger, and De-Yi tests;
- four independently runnable Lean kernels (`holon`, `promise`, `contradiction`, `deyi`) in
  `DO Kernel/kernel/suite/`.

EC Kernel's De-Yi, buyer-of-last-resort, residual and contradiction checks are therefore a
**reimplementation of shared EC ground**, not new ground; the siblings have no differential
test yet (`KERNEL-04`). EC Kernel's genuine delta is:

1. **nested asynchronous f-cycles across holons** — mode stack with descent/return, local
   tempos, boundary-event ascent, closure discipline, open/dormant snapshots, step dating
   (DO's f(0–7) state machine is a single-holon transition guard; DO does not model
   descent/async holons);
2. **pin-mu (牝牡) selection** — selector/selectee, criterion, outcome, scope, capture;
3. **stability gradient (央化)** — low-entropy core, mutating periphery, arbitration,
   integration vs mere suppression;
4. **core–periphery (现实/现象/理论/论理)** — confidence, contradictions, path to core,
   sensor, absorption, integrated-theory status;
5. **macrosystemic consensus** — MS claims/regions, SISO, MS f² union/truncation,
   foreign-why translation;
6. **evidence/gap discipline applied to all of it** — direct/reported/alleged/Unknown,
   reference integrity, heuristic language lint, gap register.

**Recommendation:** run a **paired DO audit of the same case** (DO coordination/Lean + EC
Kernel) and keep the results side by side; do not average a DO verdict with an EC finding.
The Chen Jining case currently has **no DO payload**. Disambiguation: DO's verifier is
`DO Kernel/kernel/ECKernel.lean`; this sibling is "EC Kernel" (`ec_kernel`).

### Non-goals (what the kernel does not do)

- It does **not** establish that a claim, source, or event is true or authentic.
- It does **not** assess any person's motive or guilt, and does **not** assert culpability.
- It does **not** assign a legitimacy score, De score, macro-organism health score, or
  composite verdict, and it does **not** route the case to an f-mode.
- It does **not** decide whether a holon boundary, level mapping, tempo, confidence label, or
  entropy label is correct.
- It does **not** publish, post, upload, or distribute anything. There is no network code,
  no API key, no scheduler, and no auto-publish path in the package. `--out` writes only the
  local file named on the command line.
- It does **not** extract claims from sources. The payload is analyst-authored; the kernel is
  the gate, not the researcher.
- Its Lean 4 core (`kernel/ec/ECChecker.lean`) formalizes the nested asynchronous f-cycle
  and pin-mu selection and is differentially tested against the Python oracle for those
  modules; the other modules remain Python-only (`KERNEL-01`).

A clean result (`structuralStatus: "clean"`) means: schema-valid, no hard errors, no soft
warnings. It is **not** a statement that the analysis is true, balanced, or legitimate.

---

## 2. Payload conventions

The payload is JSON validated by `schema/ec_payload.schema.json` (JSON Schema draft 2020-12,
`additionalProperties: false` at every object level). All top-level keys are required.

### 2.1 Identity and references

- `sources[].id` is the only evidence vocabulary. Every `evidence` / `criterionEvidence`
  array contains source IDs (`["S1", "S2"]`). `"Unknown"` is **not** an evidence token: use
  `status: "unknown"` with an empty evidence array.
- IDs are unique within their collection: holons; boundary events; closures per holon;
  pin-mu entries; core/periphery items (one shared namespace across core items, phenomena,
  theories, paths, contradictions); De-Yi levels; MS claims; why-imports; sources; unknowns;
  falsifiers. `DuplicateId` is hard.
- `sources[].direct` labels primary (`true`) vs secondary (`false`) material; it is
  analyst-assigned and unverified (`EVID-01`). A **verified** assertion — or a high-confidence
  non-`reported` assertion — supported only by secondary sources gets a soft
  `IndirectOnlyEvidence`. The check is all-or-nothing (one direct source suppresses it), and
  `reported` status is exempt because its evidence is expected to be reporting.

### 2.2 Levels and the holon tree

- Exactly **one root** holon (`parent: null`); it must be `macrosystemicConsensus.msHolon`.
  The root is the macrosystem (the highest holon).
- `level` is analysis-local: **0 is the lowest analyzed holon; the root has the highest
  level**. A child's level must be strictly lower than its parent's (`LevelOrderViolation`
  otherwise); levels normally decrease by 1 per rung (`LevelGap` warning otherwise). The
  Self/Dyad/…/State numbering in the EC Terms appendix is not imposed.
- Parent references must resolve and the tree must be acyclic (`DanglingHolonRef`,
  `HolonCycle`).
- `holons[].function` states what the holon does that its constituents cannot do.

### 2.3 Timestamps

- `case.asOf`, `boundaryEvents[].at`, `modeHistory[].at`, `closures[].at`, and
  `sources[].accessed` are ISO dates (`YYYY-MM-DD`) or datetimes (`YYYY-MM-DDTHH:MM:SS`,
  optional `Z`/offset). Offsets are normalised to UTC for comparison.
- **Mixed date/datetime rule:** when both sides carry a time, compare UTC instants; when
  either side is date-only, compare calendar dates (a date-only response on the same day as
  a timed event is same-day, not "before"). This permits time-of-day ordering (e.g. 09:30 vs
  19:30 on the same day) via ISO datetimes without forcing time precision where only dates
  are known. Closures are compared with their linked rest/wrap by calendar date.
- `case.asOf` is the analysis cutoff: recorded events, steps, and closures may not be dated
  after it (`EventAfterCutoff`, `HistoryAfterCutoff`, `ClosureAfterCutoff`).
- Equal timestamps are allowed. A step citing a `triggerEvent` may not precede it
  (`ResponsePrecedesEvent`); history must be non-decreasing (`NonMonotonicHistory`).

### 2.4 Evidence and status vocabulary

Statuses: `verified` (checked against a direct source), `reported` (supported by professional
reporting or a reproduced document; not a retrieved primary record), `alleged` (asserted by
a party), `unknown`. Confidence: `high`, `medium`, `low`. Entropy:
`low`, `medium`, `high`, `unknown`. The kernel never converts `unknown` into `fail` or a hard
error; where a substantive finding is Unknown, it records a **gap**.

- `verified` or `high` confidence with empty evidence → hard (`VerifiedWithoutEvidence`,
  `HighConfidenceWithoutEvidence`).
- `reported` with empty evidence → hard (`ReportedWithoutEvidence`). `reported` with
  secondary sources is expected and does not trigger `IndirectOnlyEvidence`.
- `alleged` with empty evidence → soft (`AllegedWithoutEvidence`).
- Core consensus claims (both the core-periphery core and the MS core region) must not be
  `unknown`; `alleged`/weak core claims are soft warnings; unevidenced core claims are hard.
- SISO uses status ranks `unknown < alleged < reported < verified`. Output rank may not exceed input
  rank (`SisoOverclaim`).
- Each `unknowns[]` item becomes a case gap `CASE-UNK-<id>`; each De-Yi Unknown diagnostic,
  Unknown failure mode, absent/unknown buyer, unowned/distributed/unknown residual, open
  cycle, open path, open contradiction, contested **alleged/unknown** MS claim, unsourced
  load-bearing step, `claimsComplete: false`, etc. becomes a case gap as specified in
  [KEYWORDS.md](KEYWORDS.md).

---

## 3. Formal semantics

### 3.1 Mode stack and transitions

A holon's `fCycle.modeHistory` is an ordered sequence of steps
`(mode, at, kind, triggerEvent?, reason?, closureId?)`. Let `stack` be a stack of enclosing
modes, initially empty, and `m` the current mode.

| `kind` | Precondition | Effect |
|---|---|---|
| `start` | first step only | `m := mode`; `cycle_modes := {m}` |
| `ascend` | `m ≤ 6` and `mode = m + 1` | `m := mode`; if `stack` non-empty and `mode = top(stack)`, pop (re-ascent returns to the enclosing mode) |
| `descend` | `mode < m`; must cite `triggerEvent` or `reason` | push `m`; `m := mode` |
| `return` | `stack` non-empty and `mode = top(stack)` | pop; `m := mode` |
| `rest` | `m = 4`; `stack` empty; `mode = 0`; links closure `c` | validate `c` as f4_only; `m := 0`; `stack := []`; `cycle_modes := {0}` |
| `wrap` | `m = 7`; `stack` empty; `mode = 0`; links closure `c`; increments wraps | validate `c` as learning; `m := 0`; `stack := []`; `cycle_modes := {0}` |

Rules enforced:

- The first step must be `start`; `start` may not appear later.
- No forward skip: an ascend is exactly `m + 1`. A jump such as f(4) → f(7) is
  `InvalidAscend`. To reach f(5)–f(7) one ascends through them (or starts mid-cycle).
- A descent must enter an earlier mode; a return must match the saved enclosing mode; rest
  and wrap require an empty stack. A non-empty stack at the cutoff is an **open snapshot**,
  not an error.
- `currentMode` must equal the last recorded mode; `cycleCount`, if present, must equal the
  number of `wrap` steps.
- `cycleStatus` (optional) is `open`, `dormant`, or `closed`. It describes the current
  f-cycle at the cutoff: `closed` requires rest (mode 0, empty stack); `open`/`dormant`
  require a mid-cycle snapshot (`CycleStatusMismatch` otherwise). `dormant` marks an
  observer/standing holon whose cycle is not expected to close at this horizon; it produces
  no open-cycle gap. If omitted, status is inferred: `open` for a snapshot, `closed` at rest.
- Every `rest` links an `f4_only` closure; every `wrap` links a `learning` closure; every
  closure is linked exactly once. Unlinked closures are `UnlinkedClosure`; missing links are
  `RestRequiresClosure` / `WrapRequiresClosure`; wrong kinds are `RestClosureMismatch` /
  `WrapClosureMismatch`; date mismatches are `ClosureTimeMismatch`.
- Closure `modesRun` must be a subset of the modes visited in the linked cycle (since the
  previous rest/wrap), and:
  - `f4_only`: includes f(4), ends at f(4), excludes f(5)–f(7), no learning object,
    `residual ≠ "present"`. An f(4)-only close may be legitimate; it may not claim learning.
  - `learning`: includes f(4), f(5), f(6), f(7), ends at f(7), and has a `learning` object
    with non-blank `f5`, `f6`, `f7`, `revised`, and non-empty `evidence`.
- A residual recorded as `present` without any learning closure on that holon produces a
  soft `UnresolvedResidual` and case gap `CASE-RESIDUAL-<holon>`.
- An open cycle (current mode ≠ 0 at the cutoff, or an open descent) with effective status
  `open` produces case gap `CASE-OPEN-<holon>` and **no error**. It is a legitimate snapshot;
  `dormant` suppresses that gap.
- **Step dating.** Mode-step `at` values are analyst periodisation except where a step
  carries `evidence`. Load-bearing steps (a `triggerEvent`, or `descend`/`rest`/`wrap`) that
  are unsourced produce case gap `CASE-STEP-DATING` (static gap `NESTED-06`). The kernel
  checks sourced-ness and order, not whether the periodisation is the right one.

### 3.2 Boundary events (物 / 现象)

- `fromHolon: null` means an external/environmental perturbation; `toHolon` must still be a
  holon.
- If `fromHolon` is non-null, `toHolon` must be a **strict ancestor** of `fromHolon`
  (`EventDoesNotAscend` otherwise). Events do not stay at the same holon and do not move
  laterally or downward.
- A step that cites a `triggerEvent` may not precede the event (`ResponsePrecedesEvent`).
  This is the "a parent's response cannot precede the boundary event it cites" rule. The
  comparison uses the mixed date/datetime rule in §2.3: a date-only response on the same day
  as a timed event is same-day, not before; use ISO datetimes for time-of-day order.
- A step that cites an event addressed to a holon that is neither the responder nor an
  ancestor of the responder gets a soft `TriggerEventNotUpstream`.
- Events are not actions and not learning: the event is the f(1)-level detection or
  perturbation that travels; the action is recorded in f(4) steps/closures; f(5)–f(7) are
  recorded in learning closures.
- **The event model is ascent-only.** There is no downward endorsement/action event kind; a
  top-down signal is modelled as an f(4)/mode step, or the case documents its convention
  (static gap `NESTED-07`).

### 3.3 Tempo and no central clock

- Each holon declares its own `tempo.periodHours > 0`. A parent may not be faster than its
  child (`TempoInversion`, hard); identical parent/child periods are a soft `TempoCollapse`;
  if all holons share one period, a soft `NoAsyncTempo`.
- `case.clockPolicy` must be `"local-tempos"`; any other value is a hard
  `CentralClockDeclared`.
- The kernel never assumes a global round or synchronised timestamp. The only cross-level
  temporal checks are event/response ordering and the analysis cutoff.

### 3.4 MS f(2), perspective, and SISO

- `f2.basis = "union"` requires at least two distinct `agentHolon`s; otherwise
  `SinglePerspectiveAsMsF2`. Expected reactions = all agent reactions ∪ `systemicReactions`.
  Missing reactions are hard (`IncompleteMsF2`) if `claimsComplete: true`, otherwise a soft
  `PerspectiveTruncation`. **`claimsComplete: false` always produces gap
  `CASE-MS-PERSPECTIVE`**, even when no reactions are missing, so the completeness caveat is
  machine-readable. Reactions not attributable to any agent or systemic list get
  `UnlabeledMsF2Reaction`. Empty `systemicReactions` is a soft `NoSystemicReactions`.
  Distinctness is counted by distinct `agentHolon`s; two holons carrying the same
  perspective are not detected (`MS-01`).
- `f2.basis = "ms_native"` requires a non-blank `causalModel` (`MsNativeF2Unsupported`
  otherwise) and f2 evidence; the causal model itself is not separately evidenced.
- SISO: `input`/`output` statuses with evidence; `SisoOverclaim` if output rank > input rank;
  `SisoWithoutEvidence` for non-unknown sides with no evidence; either side unknown → gap
  `CASE-MS-SISO`.
- A foreign "why" in `whyImports[]` must be `translated: true` with a non-blank
  `translation` and evidence (`UntranslatedForeignWhy`, `EmptyWhyTranslation`,
  `WhyImportWithoutEvidence`). Unregistered imports cannot be detected (gap `MS-02`).
- **Contested claims.** A claim in `regions.contested` whose status is `alleged` or `unknown`
  generates `CASE-MS-CONTESTED-<id>` (an open factual question). A `verified` or `reported`
  claim in the contested region records an **interpretive** contest and generates no
  contested gap. The region/status rule is documented in §3.4 and `KEYWORDS.md`.

### 3.5 Pin mu, stability gradient, core-periphery, De-Yi

The detailed rules and codes are in [KEYWORDS.md](KEYWORDS.md). The key semantic constraints:

- **Pin mu**: selector named and distinct from selectee; criterion stated for any known
  outcome; focal selectee classified consistently with `outcome`; outcome lists disjoint;
  evidence for known outcomes; inversion/capture are soft findings if evidenced. `selectorScope`
  is `core` / `delegated` / `external`: it must agree with `selectorHolon` relative to the
  declared gradient core (`SelectorScopeMismatch`); an external selector produces gap
  `CASE-PINMU-<id>-EXTERNAL`; no holon and no scope warns `SelectorScopeUnspecified`. Capture
  `not_observed` needs a `basis` or `note` describing what was checked; evidence alone is not
  assurance of an absence (`CaptureAssuranceUnsupported`).
- **Stability gradient**: normal direction requires a low-entropy core and a stated,
  evidenced arbitration; integration/mixed mode requires at least one evidenced integrated
  variation; suppression without integration is a soft `CoreMerelySuppresses` + gap;
  inverted/flat gradients are soft findings; unknown fields become gaps. A **medium**-entropy
  core under a normal gradient is a soft `CoreEntropyNotLow`; a **high**-entropy "stable core"
  is hard `CoreNotLowEntropy`. Entropy is qualitative; no relative core/periphery comparison
  is computed (`GRAD-01`).
- **Core-periphery**: a verified/high-confidence, evidenced core; phenomena, theories, and
  paths with reference integrity; contradictions name ≥2 distinct claims; `settled` over an
  open contradiction is hard `PrematureConsensus`; premature/calcified/over-absorbing
  findings need module evidence; everything-integrated with claimed selectivity is soft
  `SelectivityUnsupported`. An **integrated theory** should be `verified` or `reported` and
  not low-confidence: `alleged`/`unknown` → soft `IntegratedTheoryAlleged` + gap; `low`
  confidence → soft `WeakIntegratedTheory` + gap. A path's `from` should be in the via-theory's
  `fromPhenomena` (`PathPhenomenonNotInTheory`). An **open contradiction with no f(6) step
  anywhere** in the record → gap `CASE-CP-NOAXIS` (EC Terms read a contradiction as a signal to
  ascend to f(6)).
- **De-Yi**: participation evidenced; all three diagnostics present; non-unknown diagnostics
  need basis, evidence, and the test-specific statement (`removalCounterfactual`,
  `dependence`, `lowerDe`); all four failure modes assessed exactly once; present failure
  modes need evidence and may not map to a passing diagnostic (calcification → nesting is a
  soft warning because calcification is a dynamic/subsidiarity failure); a named buyer must
  be at/above the level where the contradiction arises and evidenced. `arisesAtHolon` is
  optional; a named buyer without it gets soft `BuyerWithoutOrigin` and the at/above check
  cannot run. Absent/unknown buyer and unowned/unknown residual are findings/gaps, not hard
  errors; a **distributed** residual (`ownerHolons`) is recorded as a gap, not a warning.

### 3.6 Evidence discipline and language lint

- All evidence references resolve (`DanglingEvidenceRef`); `"Unknown"` tokens are rejected
  (`UnknownEvidenceToken`).
- Verified/reported assertions and high-confidence assertions require evidence; directness
  is checked (`reported` is exempt from `IndirectOnlyEvidence`).
- Forbidden field keys: `legitimacyScore`, `legitimateScore`, `deScore`, `deyiScore`, `score`,
  `scores`, `verdict`, `masterVerdict`, `guilt`, `guilty`, `motive`, `motives`, `intent`,
  `intentions`, `criminalIntent`, `corruptIntent`, `badFaith`, `autoPublish`, `publish`,
  `publishNow`, `schedulePublish`, `postTo`, `upload`, `distribution` (keys normalised by
  lowercasing and stripping non-alphanumerics). Schema `additionalProperties: false` usually
  rejects such keys first; the check is belt-and-braces and also runs in isolation.
- Language lint (heuristic): searches all string values for non-negated occurrences of:
  - "the kernel proves/demonstrates/establishes/certifies" → hard `KernelProvesPhrase`;
  - legitimacy/De score language → soft `ScoreLanguage`;
  - motive/guilt language (`guilty`, `guilt`, `motive(s)`, `bad faith`, `criminal/corrupt
    intent`) → hard `MotiveGuiltAsVerified` if the enclosing object is verified/high
    confidence, else soft `MotiveOrGuiltLanguage`.
  - A match is exempted when a negation token (`not`, `no`, `never`, `without`, `cannot`,
    `neither`, `nor`, `avoid`, `reject`, `forbidden`, `prohibited`, `refuse`, `absence`,
    `free of`, `instead of`, `rather than`, `no claim`, ...) appears within the preceding 200
    characters after the last sentence boundary. The window covers colon-introduced negative
    lists ("does not claim: ..., or that the kernel establishes ..."); this is heuristic; see
    gap `EVID-02`.
- Falsifiers: tests shorter than 25 characters or containing vague phrases ("further
  research", "more data", "future work", "TBD", ...) get a soft `VagueFalsifier`. The check
  is lexical; semantically weak tests pass (deferred beta; see `kernel-response.md`).

---

## 4. Check execution

`ec_kernel.verify.verify_payload(payload)`:

1. Validate the payload against `schema/ec_payload.schema.json` with the self-contained
   validator in `ec_kernel/schema.py` (JSON Schema 2020-12 subset: local `$ref`, `type`,
   `properties`, `required`, `additionalProperties`, `items`, `enum`, `const`, `minLength`,
   `minItems`, `maxItems`, `minimum`, `maximum`, `exclusiveMinimum`, `exclusiveMaximum`,
   `pattern`, `allOf`, `anyOf`, `oneOf`). If `jsonschema` is installed, the test suite
   cross-checks this validator against draft 2020-12; the runtime does not require it.
2. If schema validation fails: report every issue as a hard `SchemaViolation` (module
   `schema`), skip semantic checks (`checksRun: []`), set `schemaValid: false`,
   `structuralStatus: "invalid"`, and attach the static gaps only.
3. Otherwise run the seven modules in this order: `nested_loop`, `pin_mu`,
   `stability_gradient`, `core_periphery`, `de_yi`, `macrosystemic_consensus`, `evidence`.
   Each module receives a read-only `Context` and appends findings/gaps to its
   `ModuleReport`.
4. Assemble static gaps (27) followed by case gaps (deduplicated by id, deterministic order),
   compute counts, and build the result with `structuralStatus`:
   - `invalid` — schema invalid;
   - `findings` — at least one hard error;
   - `warnings` — no hard errors, at least one soft warning;
   - `clean` — no hard errors and no soft warnings.

The kernel is deterministic: no clock, no randomness, no network, no LLM. Running `verify`
twice on the same payload and label produces byte-identical JSON.

---

## 5. Result shape

```json
{
  "schemaVersion": "0.2",
  "kernel": {"name": "EC Kernel", "version": "0.2.0", "status": "alpha"},
  "case": {"id": "...", "title": "...", "asOf": "..."},
  "schemaValid": true,
  "structuralStatus": "clean | warnings | findings | invalid",
  "checksRun": ["nested_loop", "pin_mu", "stability_gradient", "core_periphery", "de_yi", "macrosystemic_consensus", "evidence"],
  "hardErrors": [{"code": "...", "module": "...", "severity": "error", "subject": "...", "path": "$...", "detail": "..."}],
  "softWarnings": [{"code": "...", "module": "...", "severity": "warning", "subject": "...", "path": "$...", "detail": "..."}],
  "gapRegister": [{"id": "...", "module": "...", "type": "empirical|conceptual|normative|institutional|reflexive", "status": "open", "gap": "...", "whatWouldFill": "...", "blocks": ["..."], "source": "static|case"}],
  "counts": {"schemaVersion": "0.2", "kernelVersion": "0.2.0", "sources": 0, "holons": 0, "boundaryEvents": 0, "closures": 0, "descents": 0, "modeSteps": 0, "loadBearingSteps": 0, "loadBearingStepsUnsourced": 0, "openCycles": 0, "dormantCycles": 0, "pinMu": 0, "deYiLevels": 0, "msClaims": 0, "unknowns": 0, "falsifiers": 0, "hardErrors": 0, "softWarnings": 0, "gaps": 0, "staticGaps": 27, "caseGaps": 0},
  "disclaimer": "Structural check only. EC Kernel checks coordination structure and evidence discipline in the submitted payload. It does not establish truth, motive, guilt, or legitimacy, and it does not publish anything."
}
```

`payload` is added by the CLI when `--payload` is supplied. Finding `path` values are JSON
paths (`$.holons[0].fCycle.modeHistory[4]`). `subject` is the relevant id when one exists,
otherwise the path. There is no score field, no verdict field, no routed mode, and no publish
instruction.

`counts.openCycles` counts mid-cycle snapshots whose effective status is `open` (default);
`counts.dormantCycles` counts those marked `dormant`. `counts.descents` counts `descend`
steps. `counts.modeSteps` counts mode steps; `counts.loadBearingSteps` counts triggered /
descend / rest / wrap steps, and `counts.loadBearingStepsUnsourced` counts those without
evidence. `counts.caseGaps = gaps - staticGaps`.

---

## 6. Gap register

- **Static gaps** (27, ids `NESTED-01`…`KERNEL-04`) are carried by every result. They state
  what the kernel cannot do even on a clean payload: boundary/tempo proxies, unmeasured
  entropy/confidence, unrecorded contradictions, removal/causal identification, unmodelled
  agents/imports, source authenticity, heuristic/lexical lint and falsifier checks,
  unmeasured f-step dating, the ascent-only event model, a partial Lean core (the other
  modules are Python-only), no differential test against DO's De-Yi/f-mode Lean, no automated
  critic, downstream-overclaim risk. They are
  defined in `ec_kernel/gaps.py` and printed by
  `python -m ec_kernel keywords`.
- **Case gaps** (`source: "case"`) are generated from the payload: declared Unknowns, open
  cycles/descents (not dormant), present residuals without learning closures, unsourced
  load-bearing step dates, open/blocked/unknown paths, open/deferred/unknown contradictions,
  contested **alleged/unknown** MS claims, `claimsComplete: false`, absent/unknown buyers,
  unowned/distributed/unknown residuals, unknown diagnostics/failure modes,
  premature/calcified/over-absorbing/truncated states, integrated theories that are
  alleged/low-confidence, external selectors, open contradictions without an f(6) axis, and
  missing evidence for state findings. Each has a
  deterministic id (`CASE-…`), a type, what would fill it, and what it blocks.
- A gap is a research object, not a defect ticket. Do not silently delete a gap; close it by
  supplying the filling evidence or recording that it was resolved, and state what changed.
- Gap `status` is `open` in alpha. `type` is one of `empirical`, `conceptual`, `normative`,
  `institutional`, `reflexive`. `module` is one of the seven module ids or `kernel` for
  suite-level gaps.

---

## 7. CLI contract

```
python -m ec_kernel verify   --payload PATH [--out FILE] [--format json|text] [--strict]
python -m ec_kernel brief    --payload PATH [--out FILE]
python -m ec_kernel ledger   --payload PATH [--out FILE]
python -m ec_kernel keywords [--module ID] [--json]
python -m ec_kernel schema   [--print]
python -m ec_kernel template [--out FILE] [--force]
python -m ec_kernel version
```

Exit codes:

| Code | Meaning |
|---|---|
| 0 | `verify`: schema valid and no hard errors (soft warnings allowed unless `--strict`). `brief`/`ledger`: rendered from a schema-valid payload (hard/soft findings are included in the rendered document and do not prevent rendering). `keywords`/`schema`/`template`/`version`: succeeded |
| 1 | `verify`: schema invalid or at least one hard error (or any soft warning with `--strict`). `brief`/`ledger`: schema invalid (nothing rendered) |
| 2 | usage error, unreadable payload, invalid JSON, unknown keyword module, existing `--out` without `--force`, or write failure |

- `verify` prints JSON by default; `--format text` prints a readable summary. `--out` writes
  the result JSON (creating parent directories) and still prints the selected format.
- `brief` and `ledger` are **internal working documents**; they never publish and are not the
  public essay. `brief` is a deterministic assembly of the payload and result; `ledger` is an
  assertion-and-evidence working ledger.
- `template --out` refuses to overwrite an existing file unless `--force` is passed.
- stdout/stderr are reconfigured to UTF-8 so English/Chinese terms and em dashes are stable
  across Windows code pages.
- No command contacts the network, reads credentials, schedules itself, or writes outside an
  explicitly named `--out` path.

---

## 8. Rendering and the essay boundary

The kernel stops at the internal brief and claim ledger. It does not generate the public
essay. For an EC essay, the author (Lin Suwen for the Chen Jining case) writes from the
verified payload, the result findings, the gap register, and the source record; the essay is
not a kernel output, and the kernel does not certify it. The kernel never says "the kernel
proves"; if a payload or an essay does, the language lint or the editorial gate should catch
it.

**Series and review.** EC Kernel essays belong to **"The Plain Questions — EC Kernel
Essays"** (Lin Suwen's series); **EC Commentary** is the separate DO distribution pipeline
with Kairos Vale. The independent critic review of 0.1.0 and the first case is
[`reviews/ec/critic-chen-jining.md`](../../reviews/ec/critic-chen-jining.md); the kernel's item-by-item
response is [`reviews/ec/kernel-response.md`](../../reviews/ec/kernel-response.md). The critic review
is a separate artifact; the kernel itself still has no automated critic stage (`KERNEL-02`).

---

## 9. Extending the kernel

To add a check:

1. Decide which module owns it; a new module gets a new entry in `ec_kernel/checks/__init__.py`,
   a registry entry in `ec_kernel/keywords.py`, and a section in `KEYWORDS.md`.
2. Emit findings via `ModuleReport.error` / `.warning` with a new PascalCase code; add case
   gaps via `.add_gap` with a deterministic `CASE-…` id.
3. Add fixtures under `ec_tests/fixtures/` (or targeted mutations in tests) for a clean and a
   failing case; keep `ec_tests/test_registry.py` green (codes in source = codes in registry;
   codes in registry ⊆ `KEYWORDS.md`).
4. Update `CHANGELOG.md`; bump `KERNEL_VERSION` for behaviour changes and `SCHEMA_VERSION`
   for payload-shape changes, with a migration note.

Breaking schema changes bump `schemaVersion`; the template and fixtures are regenerated, and
`CHANGELOG.md` records what moved. Schema 0.2 additions are backward compatible: `0.1` and
`0.2` are both accepted in `schemaVersion`; any other value is a schema error. A new case
should use `"0.2"`.

---

## 10. Known limits (summary)

See [STATUS.md](../../docs/ec/STATUS.md) and the static gap register. The main limits: the kernel checks
the submitted structure, not the world; boundary/tempo/confidence/entropy labels are analyst
frames and proxies; step dates are periodisation unless sourced; the event model is
ascent-only; source authenticity and causal identification are not verified; an unrecorded
contradiction, agent, import, or rejected variation is invisible; `IndirectOnlyEvidence` is
all-or-nothing and `direct` is analyst-assigned; the language lint and `VagueFalsifier` are
heuristic/lexical; the Lean 4 core covers the nested-loop and pin-mu modules only, and the
differential test against DO's De-Yi/f-mode Lean is a beta gap; there is no automatic
extraction and no automated critic stage.

*EC Kernel 0.2.0-alpha (schema 0.2). The kernel is a method; the essay is authored by Lin
Suwen. The record wins.*
