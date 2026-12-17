# EC Kernel

**EC byline:** [Lin Suwen / 林素问](AUTHORS.md) (provisional working name; not Kairos Vale, not Yan Yan)
**Series:** **The Plain Questions — EC Kernel Essays** (working label; separate from EC Commentary — see [AUTHORS.md](AUTHORS.md))
**Status:** **ALPHA (0.2.0, research prototype; schema 0.2; Lean core in `kernel/ec/`)** — see [STATUS.md](STATUS.md)
**Method:** Evolutionary Cybernetics (EC); sibling to the DO Kernel, not a replacement

> **What this is.** EC Kernel checks the **coordination structure** of a submitted case
> payload: nested asynchronous f(0)–f(7) cycles across holons, pin-mu (牝牡) selection,
> the stability gradient (央化), core–periphery consolidation, the De-Yi loop (德一), and
> macrosystemic consensus. It returns hard errors, soft warnings, and a gap register.
>
> **What this is not.** It does not prove the claims true, the sources authentic, the
> institution legitimate, or a person guilty. It does not score legitimacy or De. It does
> not write the essay, and it does not publish anything. The kernel is a method; the essay
> is authored by Lin Suwen.

**Where this sits.** The DO Kernel is the **1P contract compiler**: it forces declared rhetoric
and execution traces into a welfare/risk ledger (stripped units, unmarked quadrant shifts,
unfunded liabilities, the funded underwriter, the sunset trigger). The EC Kernel is the
**coordination-cycle compiler**: it forces a case to show its nested asynchronous f-cycles,
its selector and criterion, its stability gradient (integration versus mere suppression), its
core–periphery map, its buyer of last resort and residual bearers, and whether its
macrosystemic because-field is a union or a perspective truncation. Both are translations of
the original Laozi worldview into contemporary institutions. See
[CORPUS.md](../../CORPUS.md), [FRAMEWORK.md](FRAMEWORK.md), and the DO design notes in the
repository root. The EC counterpart is
[`What to use EC Kernel for.md`](<../../What to use EC Kernel for.md>). The EC kernel is
not a neutral scorecard; it makes its normative stance explicit and keeps the human in the
f(7) loop. (The Lean core currently checks `nested_loop` and `pin_mu`; the Python oracle
covers the remaining modules and the gap register.)

---

## Why a second kernel: what DO already covers, and what EC adds

The DO Kernel is not a discourse-only tool. It already has a coordination layer: a Lean
f(0–7) `HolonState` transition guard (`DO Kernel/kernel/ECKernel.lean`), holon /
contradiction-buyer / De-Yi kernels (`DO Kernel/kernel/suite/`), and a coordination pass with
holons, contradictions and the buyer of last resort, a promise/redemption ledger, and De-Yi
tests. **EC Kernel does not claim that territory as its own.** Its De-Yi, buyer-of-last-resort
and residual checks are a **reimplementation of shared EC ground**; the two siblings can
drift because there is no differential test yet (`KERNEL-04`).

EC Kernel is a sibling for a **different object and a narrower, genuinely new delta**:

| | DO Kernel (existing) | EC Kernel (this alpha) |
|---|---|---|
| Primary object | discourse contract: claims, promises, risk transfer, funding, buyer, discourse quadrants | nested asynchronous f-cycles across holons, selection, gradient, core–periphery, MS consensus |
| f(0–7) | single-holon `HolonState` transition guards in Lean (`kernel/ECKernel.lean`) | **nested async stack across holons**: ascent/descent/return, local tempos, boundary-event ascent, closure discipline, open/dormant snapshots, step-dating checks |
| Holons, contradictions, buyer, De-Yi | coordination layer + four Lean kernels (`holon`, `promise`, `contradiction`, `deyi`) | same EC vocabulary and checks; nested loop + pin-mu are formalized in Lean with a Python differential, while De-Yi/buyer/residual remain Python-only; no differential test against DO (`KERNEL-04`) |
| Genuine EC additions | — | **pin-mu (牝牡) selection**, **stability gradient (央化)**, **core–periphery (现实/现象/理论/论理)**, **MS f² union/truncation and foreign-why translation**, **evidence/gap discipline applied to all of it** |
| Outputs | audit violations, coordination audit, promise ledger, brief, public report, distribution (EC Commentary) | hard errors, soft warnings, gap register, internal brief, claim ledger (no report writer, no distribution) |
| Does not decide | truth, legitimacy, guilt | truth, legitimacy, motive, guilt |
| Byline / series | Yan Yan (framework), Kairos Vale (reports / EC Commentary) | **Lin Suwen / 林素问** (The Plain Questions — EC Kernel Essays) |

Read the DO Kernel for the promise/risk accounting and its Lean coordination checks; read EC
Kernel for the nested coordination geometry and the selection/consensus discipline. A
coordination finding here is not a DO violation, and a DO violation is not an EC finding.

**Recommended pairing.** Run a **paired DO audit of the same case** — DO coordination
layer/Lean plus EC Kernel — so the two kernels can agree, disagree, or cover different ground
without averaging. **The Chen Jining case currently has no DO payload.** A paired DO audit is
the natural test of the sibling claim (see `STATUS.md`, `KERNEL-04`).

**Name disambiguation.** DO's verifier is `kernel/ECKernel.lean` (the DO verifier). This
sibling is "EC Kernel" (`ec_kernel/` plus the Lean core `kernel/ec/ECChecker.lean`). They are
different programs; do not cite one as the other.

### What this is not

- Not a replacement for DO Kernel or a claim that DO lacks coordination checks.
- Not a truth, guilt, motive, or legitimacy engine; not a De score; not an auto-publisher.
- Not a promise/risk-transfer ledger (that is DO's job).

---

## Series and bylines

Two series live under the same project umbrella and must not be merged:

| | **EC Commentary** | **The Plain Questions — EC Kernel Essays** |
|---|---|---|
| What | DO Kernel distribution/publishing pipeline | EC Kernel essay series |
| Method | DO Kernel (discourse-contract audit, DO coordination layer/Lean) | EC Kernel 0.2.0+ |
| Byline | **Kairos Vale** (male; "cold ledger, warm blood") | **Lin Suwen / 林素问** (female; institutional diagnostician) |

The umbrella is shared; the series, method, and bylines are not. The Chen Jining case is the
**first EC Kernel essay** and the first case in *The Plain Questions* — not the first EC
Commentary piece. "EC Commentary" must not be used as the series label for Lin Suwen's
essays, and no EC Kernel essay carries a Kairos Vale byline. See [AUTHORS.md](AUTHORS.md) for
the voice note (provisional name, no fake biography; the kernel is a method, the essay is
authored by Lin Suwen).

---

## The six keyword modules

Each keyword is a **named, implemented check module** in `ec_kernel/checks/`, not only an
essay section. The full definitions, checks, codes, and failure patterns are in
[references/ec/KEYWORDS.md](../../references/ec/KEYWORDS.md); the formal spec is
[references/ec/EC_KERNEL.md](../../references/ec/EC_KERNEL.md); the f-step semantics are in
[references/ec/F_STEPS.md](../../references/ec/F_STEPS.md).

| # | Module | Chinese terms | Core question | Key structural checks |
|---|---|---|---|---|
| 1 | **Nested async loop** | 德步, 物, 现象 | Does each holon run an f(0)–f(7) cycle at its own tempo, with boundary events ascending and higher holons able to descend? | f-state validity; sequential nesting (no forward skip); descent/return stack; strict event ascent; response not before the event it cites (time-of-day aware); tempo inversion; no central clock; f4-only vs f5–f7 learning; open/dormant snapshots; load-bearing step dating |
| 2 | **Pin mu** | 牝牡 | Does a stable selector choose among variations by a stated criterion, with selection, rejection, pending, direction, scope, and capture? | selector present; selector ≠ selectee; stated criterion; selected/rejected/pending partition; direction; capture (basis/note for "not observed"); selector inversion; selector scope (core/delegated/external) vs declared core |
| 3 | **Stability gradient** | 央化 | Does a low-entropy core arbitrage and integrate peripheral variation, rather than merely suppress it? | low-entropy core (medium = soft `CoreEntropyNotLow`; high = hard `CoreNotLowEntropy`); mutating periphery; arbitration and criteria; evidenced integration; suppression; inversion/flat; integration claims without integration |
| 4 | **Core–periphery** | 现实, 现象, 理论, 论理 | Do phenomena become theories and consolidate into the consensus core, with contradictions held honestly, a live sensor, and selective absorption? | core confidence/evidence; theory grounding; path to core; contradiction handling; premature consensus; calcified sensor; over-absorption; integrated theory that is alleged/low-confidence; open contradiction with no f(6) axis |
| 5 | **De-Yi loop** | 德, 一, 德一, 勿, 买方之终极 | Does this level's De enable lower-level De through participation, pass the three diagnostics, assess all four failure modes, and name the buyer and residual owner? | participation; functional substitution (removal counterfactual); upward accountability (dependence); nesting (lower De); four failure modes coherent with diagnostics; buyer at/above the contradiction (named buyer needs origin); named/distributed/unowned/unknown residual |
| 6 | **Macrosystemic consensus** | 宏观系体, 文明律, SISO | Is the MS claim a consensus claim with proper evidence and region, and is its f(2) a union rather than one agent's perspective? | MS claims/evidence; core/contested/periphery partition (contested gaps only for alleged/unknown); SISO status ordering (unknown &lt; alleged &lt; reported &lt; verified); MS f(2) union of ≥2 agent f(2)s + systemic effects (or a named MS-native causal model); `claimsComplete: false` gap; translated foreign why |

Cross-cutting **evidence discipline** runs in every module: source IDs resolve, verified /
reported / high-confidence claims cite evidence, directness is labeled, Unknown is
first-class, no legitimacy score, no auto-publish, no "the kernel proves", no motive/guilt
assertion. `reported` (professional reporting / reproduced document) is distinct from
`verified` (direct source) and `alleged` (a party's assertion).

---

## The nested-asynchronous model in one page

The kernel pins the **Function Space** mapping as its operational semantics:

```
f0 labeling          state of affairs -> tracked variables / initial condition
f1 detection         boundary event (物): a delta crosses a threshold at a holon boundary
f2 generation        because-field: the set of reactions; agent f2 vs MS f2 union
f3 evaluation        conditional search over the because-field (scored alternatives)
f4 selection         action plan / closure / destructive interference
f5 comparison        residual scan: what did the action actually produce?
f6 proposal          structural revision / new axis (now)
f7 integration       new state space S' (update); the cycle spirals to f(0) enriched
```

**Terminology disclosure.** The corpus uses different words for the middle of the cycle, and
they are not limited to f(3)/f(4):

- `Function Space.md` gives f(3) = evaluation, f(4) = selection, f(6) = structural revision,
  f(7) = integration. The kernel pins this mapping.
- `fsteps clarified.md` calls f(3) distributed search and f(4) destructive interference.
- EC Terms (Axiom 5) calls f(1) 乾/**do** ("the holon acts; coordination begins with a shared
  do"), f(4) 离/**then** (integration, resolved state), f(6) 兑/**now** (self-reflection,
  checksum), f(7) 艮/**update** (full integration).

The kernel reads fsteps-clarified's "destructive interference" as the f(4) action/resolution
(which is why f(4) is the closure point), and reads EC Terms' f(4) integration as the closure
point, f(6) checksum as the new-axis/structural-revision moment, and f(7) update as
integration. **Two pins should be stated plainly:** (1) **f(1) is detection / boundary event**,
not 乾/do action — "detection is invariant" is the Duke working note's claim, not EC Terms'
乾; (2) **f(6) is structural revision / new axis**, with EC Terms' "checksum/self-reflection"
read as the same moment. These choices let the kernel distinguish f(1) event, f(4) action,
and f(5)–f(7) learning. The full discussion is in
[references/ec/F_STEPS.md](../../references/ec/F_STEPS.md) §1.

**Nesting.** f(k) contains earlier modes as sub-modes. A holon in f(7) can descend to f(3),
evaluate a conditional, and return to f(7) without losing its place. The kernel models this
as a stack: `descend` pushes the enclosing mode; `return` (or re-ascending to the saved mode)
pops it. `ascend` always goes to `mode + 1`; no forward skipping. A `wrap` (f(7)→f(0)) with a
non-empty stack is an unclosed descent, not a shortcut.

**Closures and snapshots.**

- `rest` closes an **f4-only** cycle at f(4) and returns to f(0). It is legitimate for a
  routine fix. It may not claim learning, may not include modes 5–7, and may not record
  `residual: "present"`.
- `wrap` closes a **learning** cycle at f(7) and returns to f(0). It must link a learning
  closure with f(5) residual, f(6) new axis, f(7) integration, a concrete `revised` item, and
  evidence. Modes 4–7 must have actually been visited in the linked cycle.
- **An open f-cycle is a legitimate snapshot.** A holon sitting at f(5), f(6), or f(7) at the
  analysis cutoff, with no closure yet, is **not** an error. The kernel records an open-cycle
  case gap ("learning not yet completed; later records would close it") and nothing harder.
  `cycleStatus: "open"` is the default for such a snapshot; `cycleStatus: "dormant"` marks an
  observer/standing holon whose cycle is not expected to close at this horizon (no open gap);
  `cycleStatus: "closed"` is for a holon at rest. A mid-cycle snapshot declared closed is
  `CycleStatusMismatch`. The Chen Jining case's incomplete central f(7) as of 17 December is
  an open snapshot.
- A descent in progress at the cutoff is also a legitimate snapshot.

**Asynchrony.** Each holon declares its own `tempo.periodHours`; a parent must not be faster
than its child (hard error), and identical tempos on a parent–child edge are a soft warning.
`case.clockPolicy` must be `local-tempos`; a central-clock declaration is a hard error. No
global round or synchronized timestamp is required or inferred.

**Time and dating.** Date-only strings denote the calendar day; offset-aware datetimes are
compared as UTC instants. When either side is date-only, ordering is by calendar date (a
date-only response on the same day as a timed event is same-day, not "before"). A case that
knows 09:30 vs 19:30 can use ISO datetimes. Mode-step dates are analyst periodisation except
where a step carries `evidence`; load-bearing steps (a `triggerEvent`, or
`descend`/`rest`/`wrap`) should carry evidence, and unsourced ones produce case gap
`CASE-STEP-DATING` (static gap `NESTED-06`).

**Boundary events.** 物 / 现象 are detected at a lower holon (or enter from outside,
`fromHolon: null`) and ascend to a strict ancestor (`toHolon`). Events are not actions and not
learning. A step that cites a `triggerEvent` may not occur before that event
(`ResponsePrecedesEvent`). A holon responding to an event not addressed to it or to one of its
ancestors gets a soft warning (`TriggerEventNotUpstream`). The event model is **ascent-only**:
there is no downward endorsement kind; top-down signals are modelled as f(4)/mode steps, or a
case documents its convention (static gap `NESTED-07`).

**Perspective truncation.** The MS f2 must be a union of at least two distinct agent f2s plus
systemic reactions, or an MS-native construction with a named causal model (the model is not
separately evidenced; f2 evidence is required). One agent's f2 presented as the macrosystem's
f2 is a hard error. Missing reactions are a hard error when `claimsComplete: true`. When
`claimsComplete: false`, the kernel **always** records case gap `CASE-MS-PERSPECTIVE` (and a
soft `PerspectiveTruncation` if reactions are missing), so the completeness caveat is
machine-readable even when the union matches the recorded agents. The full lattice notation
(`MS.f2 = ⋃ agent.f2 ∪ systemic`) is in [references/ec/F_STEPS.md](../../references/ec/F_STEPS.md).

---

## Quick start

Requirements: **Python 3.10+** for `ec_kernel` (standard library only), and **Lean 4.37.0**
for the authoritative structural core in `kernel/ec/`. No network calls and no API keys. The
Python kernel remains the schema/evidence/gap/brief/ledger implementation and the differential
oracle for the Lean core.

Run from this folder (no install needed):

```powershell
cd "D:\2027Vault\DO Kernel"

# verify the template (clean: 0 hard errors, 0 soft warnings, 33 gaps)
python -m ec_kernel verify --payload "examples\ec\_template\payload.json"

# human-readable summary instead of JSON
python -m ec_kernel verify --payload "examples\ec\_template\payload.json" --format text

# write the result JSON and an internal brief
python -m ec_kernel verify --payload "examples\ec\_template\payload.json" --out "out\template.result.json"
python -m ec_kernel brief   --payload "examples\ec\_template\payload.json" --out "out\template.brief.md"

# list keyword modules and their checks (JSON available)
python -m ec_kernel keywords
python -m ec_kernel keywords --json

# print or copy the schema and the template
python -m ec_kernel schema --print
python -m ec_kernel template --out "my-case\payload.json"
```

Verify a real case (the Chen payload is at schema 0.2; 0.1 remains accepted):

```powershell
python -m ec_kernel verify --payload "reports\ec-cases\chen-jining\payload.json" --out "reports\ec-cases\chen-jining\verify_result.json"

# run the Lean structural core (nested async f-cycle + pin-mu) and hash its result
python scripts\ec_verify.py --payload "reports\ec-cases\chen-jining\payload.json" --out "reports\ec-cases\chen-jining\lean_result.json"
```

Exit codes: for `verify`, `0` = schema valid and no hard errors (soft warnings allowed unless
`--strict`), `1` = schema invalid or at least one hard error (or any warning with `--strict`);
for `brief`/`ledger`, `0` = rendered from a schema-valid payload (findings are included in the
document), `1` = schema invalid (nothing rendered); any command returns `2` on a usage, file,
or JSON error. `verify` prints JSON by default; `brief` and `ledger` print Markdown (or write
to `--out`). Nothing is published, uploaded, or sent anywhere; `--out` only writes the file
you name.

### What a verification result contains

```json
{
  "schemaVersion": "0.2",
  "kernel": {"name": "EC Kernel", "version": "0.2.0", "status": "alpha"},
  "case": {"id": "...", "title": "...", "asOf": "..."},
  "schemaValid": true,
  "structuralStatus": "clean",
  "checksRun": ["nested_loop", "pin_mu", "stability_gradient", "core_periphery", "de_yi", "macrosystemic_consensus", "evidence"],
  "hardErrors": [],
  "softWarnings": [],
  "gapRegister": [
    {
      "id": "NESTED-01",
      "module": "nested_loop",
      "type": "conceptual",
      "status": "open",
      "gap": "...",
      "whatWouldFill": "...",
      "blocks": ["..."],
      "source": "static"
    }
  ],
  "counts": {"holons": 3, "boundaryEvents": 3, "closures": 3, "descents": 1, "modeSteps": 26, "loadBearingSteps": 6, "loadBearingStepsUnsourced": 0, "openCycles": 0, "dormantCycles": 0, "pinMu": 1, "deYiLevels": 1, "msClaims": 3, "unknowns": 3, "falsifiers": 3, "hardErrors": 0, "softWarnings": 0, "gaps": 33, "staticGaps": 27, "caseGaps": 6},
  "disclaimer": "Structural check only. EC Kernel checks coordination structure and evidence discipline in the submitted payload. It does not establish truth, motive, guilt, or legitimacy, and it does not publish anything."
}
```

- **`structuralStatus`** is a structural result only:
  `clean` (0 hard errors, 0 soft warnings) · `warnings` (0 hard errors, ≥1 soft warning) ·
  `findings` (≥1 hard error) · `invalid` (schema invalid; semantic checks skipped).
  It is **never** a verdict on truth or legitimacy.
- **Hard errors** are structural contradictions, dangling references, missing required
  reasoning (no selector, no criterion, no removal counterfactual for a non-Unknown finding),
  temporal violations (response before event, cycleStatus mismatch), evidence-discipline
  violations (e.g. `ReportedWithoutEvidence`), and forbidden content (legitimacy score,
  auto-publish, "the kernel proves").
- **Soft warnings** are coordination-order alerts and case findings the analyst must carry
  into the analysis: selector inversion, external/unclear scope, suppression without
  integration, weak gradient, premature consensus recorded, calcified sensor, over-absorption,
  unowned residual, absent buyer, integrated-but-alleged theory, perspective truncation
  recorded, indirect-only evidence, heuristic language flags.
- **Gap register** = static kernel gaps (what the kernel cannot do, even on a clean payload)
  + case gaps generated from `unknowns`, Unknown diagnostics, unowned/distributed residuals,
  absent buyers, open cycles/paths/contradictions, unsourced step dates, contested
  alleged/unknown MS claims, and missing evidence for state findings. A gap is a research
  object, not a defect ticket.
- `Unknown` is first-class and never converted into `Fail` or a hard error. When a
  substantive field is Unknown, the kernel records a gap and says so.

The result has **no legitimacy score, no De score, no composite verdict, no publish action,
and no routed f-mode**. The kernel does not route the case; it describes the cycle the
analyst recorded.

---

## The payload at a glance

Full schema: [`schema/ec_payload.schema.json`](../../schema/ec_payload.schema.json) (JSON Schema
draft 2020-12, `additionalProperties: false`, schemaVersion 0.2; 0.1 accepted). Minimal valid
example: [`examples/ec/_template/payload.json`](../../examples/ec/_template/payload.json); guide:
[`examples/ec/_template/README.md`](../../examples/ec/_template/README.md).

Top-level keys (all required):

| Key | What it carries |
|---|---|
| `schemaVersion` | `"0.2"` (or legacy `"0.1"`) |
| `case` | id, title, topic, asOf, analyst, scale, coordinationQuestion, claimScope, clockPolicy, limits, evidenceStandard |
| `sources` | direct/secondary sources with locators; evidence arrays reference these IDs |
| `holons` | holon tree; each with level, parent, function, local tempo, and nested `fCycle` (incl. optional `cycleStatus`) |
| `boundaryEvents` | 物/现象 ascending from lower to higher holons; status `verified`/`reported`/`alleged`/`unknown` |
| `pinMu` | selector/selectee, `selectorScope`, direction, criterion, selected/rejected/pending, capture (basis/note) |
| `stabilityGradient` | core selector, periphery, arbitration, integrated variations, suppression, direction |
| `corePeriphery` | 现实 / 现象 / 理论 / 论理, contradictions, consensus status, confidence gradient, sensor, absorption |
| `deYi` | levels with De, Yi, participation, three diagnostics, four failure modes, buyer of last resort, residual owner (named/distributed/unowned/unknown) |
| `macrosystemicConsensus` | MS claims + regions, SISO, MS f2 union/ms-native, foreign-why imports |
| `unknowns` | case-specific Unknowns; each becomes a gap-register entry |
| `falsifiers` | concrete observations that would falsify the analysis's claims |

The template is synthetic and illustrative; replace its sources and events with a real
source packet. The `sources` block is the only evidence vocabulary: every `evidence` array
holds source IDs (e.g. `["S1", "S2"]`). Do not write `"Unknown"` as an evidence token — use
`status: "unknown"` and an empty evidence list. Use `status: "reported"` for a claim supported
by professional reporting or a reproduced document that you did not retrieve as a primary
record; use `status: "verified"` only when a direct source was checked. High confidence on a
reported claim is allowed, but `IndirectOnlyEvidence` still applies to verified/high claims
resting only on `direct: false` sources (all-or-nothing; `direct` is analyst-assigned — gap
`EVID-01`).

### For the Chen Jining analyst

The kernel is at **0.2.0 / schema 0.2**. All changes are additive; a 0.1 payload remains
valid. For the Chen payload as revised:

1. Keep `status: "reported"` for professional reporting (e.g. the Bloomberg rack/collateral
   report, the Reuters CSRC/IPO report, the Songjiang hearing listing reproduced by two
   outlets) instead of forcing `verified` or `alleged`; `reported` cites its report and does
   not trigger `IndirectOnlyEvidence`. Use `verified` only for what a direct source supports.
   The current payload already uses `reported` for E03/P3 and other reporting-based claims.
2. Give every pin-mu selector an explicit `selectorScope`: `core` / `delegated` / `external`.
   PM7's external selector is now `selectorScope: "external"` (with declared non-core holon
   H22); an external scope produces `CASE-PINMU-PM7-EXTERNAL` (a gap, not a warning). A null
   `selectorHolon` with no scope would warn `SelectorScopeUnspecified`.
3. Use `cycleStatus: "dormant"` on observer/standing holons whose cycles are not expected to
   close at this horizon; their snapshot then produces no `CASE-OPEN-*` gap. Live cycles keep
   `open` (default). The current payload marks H40 and H35 as dormant; 13 live cycles remain
   open at 17 Dec.
4. Attach `evidence` to load-bearing mode steps (trigger, descent, rest, wrap) and note
   periodisation in `case.limits`. The kernel emits `CASE-STEP-DATING` when load-bearing steps
   are unsourced. The current payload has 16 load-bearing steps, all evidenced, and its
   `case.limits` disclose that the other step dates are heuristic.
5. `claimsComplete: false` now always produces `CASE-MS-PERSPECTIVE`, even with a complete
   union; `contested` claims that are `verified`/`reported` no longer generate a contested gap
   (the verified MS7 no longer gets `CASE-MS-CONTESTED`); alleged/unknown contested claims
   still do. The current payload keeps `claimsComplete: false` and carries the MS-perspective
   gap.
6. T1/PT1: an integrated theory that is `alleged` now warns `IntegratedTheoryAlleged` and gets
   a gap. The current payload now has T1 `verified`/high (no warning); keep the integrated
   theory verified/reported and not low-confidence.
7. Residual: `residualOwner.status: "distributed"` with `ownerHolons` is available if the
   essay says "no single formal owner"; it produces a case gap (not a warning). The current
   payload uses `distributed` for DY1/DY2 and `named` for DY3/DY4. Named residuals need
   `arisesAtHolon` (or they get soft `BuyerWithoutOrigin`).
8. Re-run `verify` and refresh `verify_result.json`, `kernel_brief.md`, `kernel_ledger.md`,
   and hashes; record the chosen labels in `kernel-feedback.md`. Do not edit `ec_kernel/` or
   `schema/`; report friction in `reports/ec-cases/chen-jining/kernel-feedback.md`.

**Current Chen result (fresh run on 0.2.0, schema 0.2):** schema-valid, **clean — 0 hard
errors, 0 soft warnings, 81 gaps (27 static + 54 case)**, 15 holons, 11 events, 1 closure,
13 open + 2 dormant cycles, 108 mode steps (16 load-bearing, 0 unsourced). The saved
`verify_result.json` matches the fresh run.

---

## Relation to DO Kernel

- **Sibling, not fork, not replacement.** EC Kernel shares DO Kernel's discipline: a
  deterministic checker over an analyst-authored payload; hard/soft findings; a gap register;
  a deterministic internal brief; "the record wins"; no legitimacy score; no auto-publish; no
  LLM in the verification path. It does **not** re-do DO's claim/promise/risk-transfer contract
  and does **not** import DO's claim/step/position schema.
- **Shared EC ground.** Holons, contradictions, the buyer of last resort, De-Yi, and f(0–7)
  appear in both. DO has them in its coordination layer and Lean suite; EC has its own
  Python checks (De-Yi/buyer/residual are a reimplementation). The delta and the overlap are
  named in "Why a second kernel" above and in
  [references/ec/EC_KERNEL.md](../../references/ec/EC_KERNEL.md) §1.
- **Paired auditing.** Recommend a paired DO audit of the same case; keep the two kernels'
  results side by side. Do not average a DO verdict with an EC finding, and do not let one
  kernel's output modify the other's. The Chen Jining case currently has no DO payload.
- **Disambiguation.** DO's Lean verifier is `kernel/ECKernel.lean`; this sibling is
  "EC Kernel" (`ec_kernel` plus the Lean core `kernel/ec/ECChecker.lean`). They are different
  checks of different objects.
- **Implementation style.** The EC structural core is Lean 4
  (`kernel/ec/ECChecker.lean`, covering the nested asynchronous f-cycle and pin-mu), with a
  differential test against the Python oracle. The remaining modules are Python alpha
  (stdlib only). A differential test against DO's De-Yi/f-mode Lean remains a beta gap
  (`KERNEL-01`, `KERNEL-04`), not a faked artifact.
- **Ties to the corpus.** EC terms are taken from `Laozi Inspired Philosophy`; the f-step
  lattice, the three De-Yi tests, the four failure modes, the pin-mu/stability-gradient
  definitions, and the MS f2 union are quoted and operationalized in
  [references/ec/F_STEPS.md](../../references/ec/F_STEPS.md) and
  [references/ec/KEYWORDS.md](../../references/ec/KEYWORDS.md).
  The conceptual order is **the Laozi book → the ontology/philosophy module → the kernels**;
  start with the companion corpus's `Author's Preface ReadFirst.md` and `laozi.md`. See
  [CORPUS.md](../../CORPUS.md) for the local paths. The kernel is a tool made from that seed,
  not the source of the philosophy, and the public essay does not cite the corpus as authority.

---

## Review and critic response

- [`reviews/ec/critic-chen-jining.md`](../../reviews/ec/critic-chen-jining.md) — independent critic review
  (task-14; neither kernel nor case author) of EC Kernel 0.1.0 and the first EC Kernel case.
- [`reviews/ec/kernel-response.md`](../../reviews/ec/kernel-response.md) — item-by-item response:
  **fixed / deferred / rejected**, with reasons and where the change lives.
- [`reviews/ec/critic-chen-jining-lean-r3.md`](../../reviews/ec/critic-chen-jining-lean-r3.md) —
  the superseded review of the v1 Lean-first attempt (82 KB brief, summary-like essay).
  Historical only; not clearance for the current case.
- [`reviews/ec/critic-chen-jining-lean-r4.md`](../../reviews/ec/critic-chen-jining-lean-r4.md) —
  the current independent critic and fact-check for the v2 rebuild: `PASS`, no blocking items,
  confirmed by post-copyedit, post-style and post-publication-frame addenda. Its legal/editorial
  flags are sensitive-claims risk annotations from an AI critic, not a human legal opinion;
  this is an AI-run operation with no separate human legal/editorial reviewer. The review does
  not itself publish.

The critic found the kernel genuine (not DO in new clothes) while finding the *positioning*
overstated the separation from DO and the *brand* collided with EC Commentary (Kairos Vale's
DO pipeline). This revision (0.2.0) corrects both and addresses the kernel findings; the
remaining items are listed as deferred in `STATUS.md` and `kernel-response.md`. The kernel
still has no automated critic stage; the critic review is a separate artifact, and the
kernel does not certify the essay.

---

## Layout

```
DO Kernel/ (repository root)
├── README.md, STATUS.md, SKILL.md, MERGE-NOTE.md
├── do_kernel/                 DO Python package
├── ec_kernel/                 EC Python package (schema, evidence, gaps, brief, ledger, oracle)
├── kernel/
│   ├── ECKernel.lean          DO Lean verifier (not the EC Kernel)
│   ├── suite/                 DO pilot kernel suite
│   └── ec/ECChecker.lean      EC Lean structural core (nested async f-cycle + pin-mu)
├── schema/ec_payload.schema.json
├── references/ec/             EC_KERNEL.md, F_STEPS.md, KEYWORDS.md
├── writers/                   staff.json, voice guides, prompts/, sanity-checks.md
├── skills/                    ec-research, ec-kernel, staff-writer, ec-publish
├── scripts/                   writing_checks.py, ec_verify.py, prepare_writer.py
├── examples/ec/_template/     synthetic minimal payload + guide
├── reports/ec-cases/          EC cases; Chen Jining v2 rebuilt (AI critic PASS)
├── reviews/ec/                EC critic reviews (pre-Lean reviews historical)
├── ec_tests/                  EC unittest suite + fixtures
└── docs/ec/                   EC README, STATUS, AUTHORS, CHANGELOG, REBUILD, history bundle
```

The pre-Lean Chen Jining essay, thread, brief, author note and public-report copy are under
`reports/ec-cases/chen-jining/draft-pre-lean/` and must not be published.

## Alpha limits (short form)

- The kernel checks **the submitted structure**, not the world. A clean payload can be
  wrong; a well-formed claim can be false. Source authenticity, quote fidelity, and causal
  identification are not verified.
- **Boundary choice is asserted.** The holon tree, the tempo periods, and the choice of what
  counts as a boundary event are the analyst's frame. The kernel checks their internal
  consistency, not their correctness. Step dates are periodisation unless sourced (`NESTED-06`).
- **Confidence, entropy, and findings are analyst-assigned.** They are qualitative labels
  with evidence references, not measurements.
- **The language lint and `VagueFalsifier` are heuristic/lexical.** They catch "the kernel
  proves", motive/guilt and score language with a wide negation window, and vaguely worded
  falsifier tests; they can miss paraphrase and can flag a quoted phrase. `IndirectOnlyEvidence`
  is all-or-nothing and `direct` is analyst-assigned. Treat warnings as review prompts.
- **The event model is ascent-only** (`NESTED-07`); top-down signals are modelled as mode
  steps or documented conventions.
- **Lean core scope is partial.** `kernel/ec/ECChecker.lean` formalizes the nested asynchronous
  f-cycle core (mode stack, closures, boundary-event order, tempo/as-of checks) and pin-mu
  selection. The stability-gradient, core–periphery, De-Yi, macrosystemic-consensus and
  evidence modules remain Python-only. There is still no differential test against DO's
  De-Yi/f-mode Lean (`KERNEL-04`), and no "Lean complete" claim is made (`KERNEL-01`).
- **No automatic extraction.** The payload is analyst-authored. The kernel is the gate, not
  the researcher.
- **No automated critic stage.** `brief` is an internal deterministic brief, not a public
  essay and not an editorial review. The independent critic review is a separate artifact
  (`reviews/ec/critic-chen-jining.md`).

See [STATUS.md](STATUS.md) for the full gap list and beta exit criteria.

---

*EC Kernel 0.2.0-alpha (schema 0.2). The kernel is a method; the essay is authored by Lin
Suwen. "The Plain Questions — EC Kernel Essays" is the EC Kernel series; EC Commentary is the
separate DO pipeline. The record wins.*
