# EC Kernel response to the independent critic review

**Task:** task-16 (EC Kernel positioning and critic-response fixes).
**Responding to:** [`reviews/critic-chen-jining.md`](critic-chen-jining.md) (ec-critic, task-14),
sections §A B9, §C, §D (kernel-relevant), §F, and the R-list.
**Kernel revision:** EC Kernel **0.2.0-alpha**, schema **0.2** (0.1 payloads remain valid).
**Scope of this response:** kernel docs, schema, code, tests, template, and the critic-response
artifact. The Chen Jining case (`examples/chen-jining/**`) is owned by the case agent and is not
edited here; the case's essay/thread/packet fixes (R1–R8, R10–R12) belong to the case response.
Nothing was published or pushed.

**Disposition vocabulary:** **Fixed** = changed in 0.2.0 (with tests/docs) · **Deferred** =
accepted as a real beta gap, recorded in `STATUS.md` / `ec_kernel/gaps.py` / this file ·
**Rejected** = considered and deliberately not changed, with reason.

---

## 1. Positioning vs DO Kernel (critic B9, C.1, C.6)

| Item | Disposition | What changed / reason |
|---|---|---|
| README claimed a separation DO does not support; DO's f(0–7) `HolonState` guards, holon/contradiction-buyer/De-Yi kernels and coordination layer were under-disclosed | **Fixed** | Rewrote README "Why a second kernel", comparison table and `EC_KERNEL.md` §1.1: DO already has the f(0–7) Lean guards, four Lean kernels, and the coordination layer. EC's De-Yi/buyer/residual checks are named a **reimplementation of shared EC ground**, not new ground. |
| State the genuine EC delta plainly | **Fixed** | Named explicitly in README/EC_KERNEL/STATUS: nested asynchronous f-cycles across holons (stack/descent/tempo/event ascent/open snapshots/step dating), pin-mu, stability gradient, core–periphery, MS f² union/truncation + foreign-why translation, evidence/gap discipline applied to all of it. |
| Recommend a paired DO audit; note Chen has no DO payload | **Fixed** | README/STATUS/EC_KERNEL recommend a paired DO audit and record that the Chen Jining case currently has **no DO payload**; added gap `KERNEL-04` (no differential test against DO's De-Yi/f-mode Lean; siblings can drift) and beta criteria 6/11. |
| Disambiguate DO's `ECKernel.lean` from EC Kernel | **Fixed** | README, EC_KERNEL, AUTHORS and STATUS state: DO's verifier is `DO Kernel/kernel/ECKernel.lean`; this sibling is "EC Kernel" (`ec_kernel`). |
| "No independent critic stage" / first case now has an independent critic | **Fixed (docs) / Deferred (automation)** | STATUS and README record that an independent critic review exists for the first case; the kernel itself still has no automated critic stage (`KERNEL-02`), and the rubric/corrections log are beta criteria. |

## 2. Brand collision (critic B9, C.6.8, §D.21)

| Item | Disposition | What changed / reason |
|---|---|---|
| "EC Commentary" is the DO distribution pipeline with Kairos Vale; the first EC Kernel essay inherited the label | **Fixed** | The EC Kernel essay series is named **"The Plain Questions — EC Kernel Essays"** (working label; Lin Suwen). README, AUTHORS, STATUS, EC_KERNEL, template README and the CHANGELOG explain: **EC Commentary** = DO pipeline / Kairos Vale; **The Plain Questions** = EC Kernel / Lin Suwen; shared umbrella only. No Kairos byline on an EC Kernel essay; the Chen essay is the first **EC Kernel** essay, not the first EC Commentary piece. The case team updates the essay footer to the series label. |
| Byline / voice separation | **Fixed (docs)** | Lin Suwen remains the EC byline; AUTHORS explicitly separates Yan Yan, Kairos Vale and Lin Suwen. No fake biography; provisional name. |
| "The first EC Kernel essay" claim in case copy | **Recorded for case agent** | Kernel docs state the correct framing; the case agent should align the essay/README. |

## 3. f-step tensions (critic C.3, C.6.4)

| Item | Disposition | What changed / reason |
|---|---|---|
| Only f(3)/f(4) tension was disclosed; f(1) and f(6) differ from EC Terms | **Fixed** | `F_STEPS.md` §1.1–1.2 now discloses and argues the pins: **f(1) = detection/boundary event** (Function Space / *What the Duke Sees*) vs EC Terms 乾/**do** ("the holon acts"); **f(6) = structural revision/new axis** (Function Space "proposal") vs EC Terms 兑/**now** (checksum/self-reflection); **f(4) = selection/action/closure** vs 离/then integration and fsteps-clarified "destructive interference"; f(7) = integration vs 艮/update. README, KEYWORDS, STATUS and CHANGELOG carry the disclosure. Reason: the kernel needs detection ≠ action ≠ learning to anchor event ascent, response ordering, and f4-only vs f5–f7 closure checks; the 乾/do onset and 兑/now checksum are read as those same moments, not as separate modes. |
| Outer-cycle f(6) vs nested f(4) confusion in the case brief | **Recorded for case agent** | Docs state the pin; the case's brief/notes mapping ("24 Nov = nested f(4); 29 Oct = outer f(6); 7 Dec = re-ascent to saved f(6), open f(7)") is the case team's to record. |

## 4. Over-strong / arbitrary checks (critic C.4)

| Item | Disposition | What changed / reason |
|---|---|---|
| `CoreNotLowEntropy` hard error for a **medium**-entropy core | **Fixed** | Medium core under a normal gradient is now soft **`CoreEntropyNotLow`**; a high-entropy "stable core" remains hard `CoreNotLowEntropy` (a high-entropy core contradicts the declared gradient). Tests updated; `CoreEntropyNotLow` is the only new stability code. A quantitative/relative core–periphery entropy comparison remains deferred (`GRAD-01`). |
| `CASE-MS-CONTESTED-*` emitted for every contested claim; gap inflation; verified MS7 labelled contested | **Fixed** | Contested gaps are emitted only for claims whose status is `alleged` or `unknown` (open factual questions). A `verified`/`reported` claim in the contested region records an **interpretive** contest and produces no contested gap. `claimsComplete: false` now always produces `CASE-MS-PERSPECTIVE` even when the union matches the recorded agents, so the machine-readable register carries the completeness caveat. Gap-class comparability (`gapClass`) is **Deferred**. |
| `F4OnlyLearningLanguage` lexical (e.g. "permanent secretary", "updated") | **Rejected (no code change; soft heuristic kept)** | The check is soft and disclosed; it flags learning/update language in an f4-only closure. Narrowing the list risks missing real learning claims; a semantic claim check belongs to the critic/editorial stage (`KERNEL-02`), not alpha. Documented in KEYWORDS. |
| `CaptureAssuranceUnsupported` asks for evidence of a negative; satisfied by irrelevant sources | **Fixed** | For `capture.status = not_observed`, a non-blank `capture.basis` or `capture.note` describing **what was checked** is now required; evidence alone no longer satisfies the assurance. Schema adds optional `capture.basis`; tests cover basis-only (pass) and evidence-only (warn). |
| `IndirectOnlyEvidence` all-or-nothing; `direct` analyst-assigned | **Deferred** | Without a per-source or per-claim substance model, any "substantive weighting" would be another unverified label. Kept all-or-nothing; documented the limitation and `EVID-01`; added `reported` so professional reporting with secondary sources is not forced into an indirect-verified warning. |
| `VagueFalsifier` lexical; semantically weak tests pass | **Deferred** | Semantic falsifier quality cannot be reliably detected lexically; it needs the critic/editor. Kept as a lexical linter, documented in KEYWORDS/STATUS; `EVID-02` and `KERNEL-02` carry the gap. |
| Union distinctness beyond distinct `agentHolon`s | **Deferred** | Distinct because-fields cannot be judged structurally; `MS-01` covers unmodelled agents and the docs state the limitation. |
| Learning-closure content quality (boilerplate can pass) | **Deferred** | `LearningClosureUnsupported` checks non-blank f5/f6/f7/`revised`/evidence, not substance; documented (`NESTED-05`, `KERNEL-02`); a qualitative learning gate belongs to the critic/editorial stage. |
| Per-clause status inside a `verified` event | **Deferred** | Schema-level limitation; the case labels clauses in prose (the right workaround). Recorded in STATUS. |

## 5. Bypasses / optional fields (critic C.4, C.6)

| Item | Disposition | What changed / reason |
|---|---|---|
| `selectorScope`/external selector: null `selectorHolon` escaped the core check | **Fixed** | Added optional `selectorScope: "core" | "delegated" | "external"`. Core must equal the declared core; delegated must be a descendant; external must be neither and produces gap `CASE-PINMU-<id>-EXTERNAL` (not a warning). A null holon with no scope warns `SelectorScopeUnspecified`; inconsistent scope is hard `SelectorScopeMismatch`. README/KEYWORDS updated. |
| Buyer at/above contradiction skipped when `arisesAtHolon` omitted | **Partially fixed / Deferred** | `arisesAtHolon` remains optional (making it hard-required would break existing payloads and the "buyer absent/unknown" modelling). A named buyer without it now gets soft `BuyerWithoutOrigin`, and docs say the at/above check cannot run. A hard requirement is deferred to beta. |
| `ms_native` "named, evidenced causal model" overstates code | **Fixed (docs)** | Docs now say: named `causalModel` plus f(2) evidence; the causal model itself is not separately evidenced. Separate causal-model evidence is **Deferred**. |
| Mode-step evidence not required (108 unsourced steps in Chen) | **Fixed** | Load-bearing steps (trigger, descent, rest, wrap) without `evidence` now produce case gap `CASE-STEP-DATING`; static gap `NESTED-06` added; template evidences its load-bearing steps and discloses periodisation in `case.limits`; counts add `modeSteps`/`loadBearingSteps`/`loadBearingStepsUnsourced`. Non-load-bearing steps are not required to be sourced (they are often periodisation). |
| `claimsComplete: false` not in the gap register | **Fixed** | `claimsComplete: false` always emits `CASE-MS-PERSPECTIVE`, even with no missing reactions; `PerspectiveTruncation` remains for missing reactions. |
| `cycleStatus` open/dormant (from case feedback) | **Fixed** | Added optional `cycleStatus: "open" | "dormant" | "closed"`. Mid-cycle observer holons marked `dormant` produce no `CASE-OPEN-*` gap; live snapshots default to `open`; `closed` at rest; mismatches are hard `CycleStatusMismatch`. Counts/brief distinguish open vs dormant. |
| Time-of-day ordering (from case feedback/critic C.4) | **Fixed** | Mixed date/datetime comparison rule: instants when both carry a time; calendar dates when either is date-only (same-day date-only is not "before"). New tests cover same-day ordering, time-of-day reversal, timezone offsets; the template uses a timed E1 (08:00 +08) and H1 response (09:30 +08). |
| `reported` vs `verified`/`alleged` (critic C.6 / case feedback) | **Fixed** | Added `reported` to the status vocabulary on boundary events, core items, phenomena, theories, SISO sides, MS claims. `ReportedWithoutEvidence` is hard; `reported` cites its report, is exempt from `IndirectOnlyEvidence`, and sits between `alleged` and `verified` in SISO ranks. `verified` is reserved for a direct source. |
| Evidence on 108 mode steps | **Fixed (load-bearing only)** | See `CASE-STEP-DATING` above. The kernel does not require sourcing every periodisation step; it requires load-bearing steps and a limits disclosure. The Chen payload now has all 16 load-bearing steps evidenced (no `CASE-STEP-DATING`) and its `case.limits` disclose that the remaining step dates are heuristic. |
| `gapClass` / two-level register | **Deferred** | Still one gap register with `source` and `type`; the new `dormant`/contested rules reduce noise. A `gapClass` (`open-world`/`analyst-unknown`/`payload-defect`) is a beta design item (O2). |
| Event model bottom-up only (E01 top-down endorsement) | **Deferred** | The event model is ascent-only in 0.2; no downward/endorsement event kind; events are 物/现象 and ascend by definition. Top-down signals belong to f(4)/mode steps; documented as a convention and added static gap `NESTED-07`. |
| `CASE-MS-CONTESTED` gap count comparability | **Fixed in part** | See contested rule above; gap counts still depend on analyst status choices (the reviewer's caveat stands) and `gapClass` is deferred. |

## 6. Missing central checks (critic C.4)

| Item | Disposition | What changed / reason |
|---|---|---|
| Integrated theory status (T1 alleged/medium, PT1 completed) | **Fixed (soft)** | Added soft `IntegratedTheoryAlleged` (status alleged/unknown) and `WeakIntegratedTheory` (confidence low) plus case gaps `CASE-CP-INTEGRATED-ALLEGED-*` / `CASE-CP-INTEGRATED-WEAK-*`. Kept soft so the Chen payload remains schema-valid with 0 hard errors; the case agent can verify/report T1 or split the official account from the alleged content. Template T1 is now `reported`/high. |
| Contradiction → f(6) escalation (`CASE-CP-NOAXIS`) | **Fixed** | Open contradiction + no f(6) step or f(6) learning content anywhere → case gap `CASE-CP-NOAXIS`. |
| `claimsComplete: false` gap | **Fixed** | See above. |
| Residual ownership/distribution; owner string vs `ownerHolon` | **Partially fixed / Deferred** | Added `residualOwner.status: "distributed"` with `ownerHolons[]`; distributed residuals produce a case gap (not a warning); missing carriers → hard `ResidualOwnerWithoutCarrier`; carriers must resolve. Agreement between the free-text `owner` string and `ownerHolon` is not checked — **Deferred** (free text is not machine-comparable); docs state this. |
| Path `from` vs `via.fromPhenomena` | **Fixed (soft)** | Added soft `PathPhenomenonNotInTheory` when a path starts from a phenomenon not in the via-theory's `fromPhenomena`. |
| Named buyer without `arisesAtHolon` | **Partially fixed** | Soft `BuyerWithoutOrigin`; hard requirement deferred (see above). |
| Union distinctness | **Deferred** | See above; `MS-01`. |
| Learning-closure content quality | **Deferred** | See above. |
| Per-clause status inside a verified event | **Deferred** | See above. |
| Selector null bypass | **Fixed** | See `selectorScope`. |
| `ms_native` causal model evidence | **Fixed docs / Deferred evidence** | See above. |
| `arisesAtHolon` hard requirement | **Deferred** | See above. |
| `CASE-MS-CONTESTED` labelled limitation | **Fixed docs** | KEYWORDS/EC_KERNEL explain the alleged/unknown rule and the interpretive-contest case. |

## 7. f-step dating, open snapshots, and case narrative (critic C.3, C.5)

| Item | Disposition | What changed / reason |
|---|---|---|
| 108 unsourced mode steps; periodisation undisclosed | **Fixed in kernel; case to update** | `CASE-STEP-DATING`, static gap `NESTED-06`, template evidence and limits disclosure (see §5). The Chen case should attach evidence to load-bearing steps and add a `case.limits` periodisation note; the essay should treat the 15-holon periodisation as heuristic except where anchored. |
| Open snapshots handled correctly; narrative contradiction (timeline/notes "closing a loop") | **Kernel unchanged; case to fix** | Kernel keeps open/dormant/closed semantics; no forced closure. The case's timeline/notes/brief should be corrected by the case team (R10). |
| Open-cycle volume | **Fixed (optional dormancy)** | `cycleStatus: "dormant"` lets observer/standing holons be marked without an open gap. The Chen payload marks H40 and H35 dormant; 13 live cycles remain open (`CASE-OPEN-*`). `CASE-OPEN` remains for live snapshots. |
| Learning path never exercised on the case | **Disclosed** | The kernel docs state the case has no learning closure; `CASE-OPEN-*`/U06/F3 carry it. No change to the kernel. |

## 8. Other critic items

| Item | Disposition | What changed / reason |
|---|---|---|
| Language-lint negation window missed the colon-list false positive (case feedback §5) | **Fixed** | Window widened to 200 chars, resetting only at sentence boundaries; regression test for "does not claim: guilt, motive, ..., or that the kernel establishes truth or legitimacy". |
| `modeSteps` / `loadBearingSteps` visibility | **Fixed** | Counts, brief, ledger and `verify --format text` now show mode steps and load-bearing unsourced counts. |
| `CASE-MS-CONTESTED` gap noise | **Fixed in part** | See above; `CASE-OPEN` dormant and the `claimsComplete` gap improve the register's honesty; `gapClass` deferred. |
| Independent critic stage | **Recorded** | First independent critic review exists; kernel has no automated critic (`KERNEL-02`), beta criterion 7 updated. |
| Lean gap | **Deferred** | No Lean module is shipped in 0.2.0. The gap is honest (`KERNEL-01`); beta requires a self-contained Lean module for the mode-stack/closure invariants **and** a differential test against DO's De-Yi/f-mode Lean (`KERNEL-04`). No fake module or stub. |
| Naming collision (DO `ECKernel.lean` vs EC Kernel) | **Fixed (docs)** | Disambiguation added in README/EC_KERNEL/STATUS/AUTHORS. |
| Case-level R1–R8, R10–R12 | **Out of scope for task-16** | Owned by the case agent; the kernel changes in 0.2.0 support them (`reported`, `selectorScope`, `cycleStatus`, distributed residual, integrated-theory status, step evidence, claimsComplete gap, time-of-day). |
| `report status`/`reported` vs `verified` in the essay prose | **Kernel support fixed; case to update** | `reported` is now a first-class status; the case team should align prose labels and refresh verification artifacts. |

## 9. What the case agent (chen-jining) must know

- **Schema 0.2 is additive, but results change for the same payload.** 0.1 payloads remain
  valid; `schemaVersion` may stay `"0.1"` or be updated to `"0.2"`. The Chen payload is now
  at `"0.2"`.
- New optional fields: `holon.fCycle.cycleStatus`, `pinMu[].selectorScope`,
  `capture.basis`, `residualOwner.ownerHolons` + status `distributed`, status value `reported`
  across event/core/phenomenon/theory/SISO/MS claim objects, step `evidence` checked for
  load-bearing steps.
- The case team has already adopted the 0.2.0 additions (schema 0.2, `reported` E03/P3,
  PM7 `selectorScope: "external"` with `CASE-PINMU-PM7-EXTERNAL`, H40/H35 dormant, DY1/DY2
  distributed, T1 verified/high, all 16 load-bearing steps evidenced, `claimsComplete: false`
  with `CASE-MS-PERSPECTIVE`, MS7 verified with no contested gap). Fresh run: **clean, 0 hard
  / 0 soft, 81 gaps (27 static + 54 case)**; the saved result matches. Remaining case work is
  the essay/thread/packet revision (R1–R8, R10–R12), not the kernel.
- The kernel does not edit `examples/chen-jining/**`; the case agent owns the payload,
  `kernel-feedback.md`, `verify_result.json`, `kernel_brief.md`, `kernel_ledger.md`, hashes,
  essay, thread and README. The case's `kernel-feedback.md` is the place to record the chosen
  labels and any remaining schema friction.

## 10. Verification

- `python -m unittest discover -s tests` → **300 tests, OK** (includes registry ↔ emitted-code
  equality, fixtures, schema cross-check with `jsonschema`, time/scope/cycle/report tests).
- Template: `python -m ec_kernel verify --payload "examples\_template\payload.json"` →
  schema-valid, `clean`, 0 hard / 0 soft, **33 gaps (27 static + 6 case)**.
- Chen payload (read-only at the time of writing): schema-valid, **clean — 0 hard errors, 0
  soft warnings, 81 gaps (27 static + 54 case)**; the saved `verify_result.json` matches a
  fresh run. The case agent refreshes it after any further payload edit.
- All changes are in `EC Kernel/`; nothing was published or pushed.

## 11. Residual disagreement / caveats

- The critic's core verdict is accepted: the kernel is genuine but its **positioning** was
  stronger than the code separation. 0.2.0 corrects the positioning; it does not claim EC
  Kernel replaces or subsumes DO.
- The critic's warning that **gap counts are not comparable across cases** remains partly
  true: `dormant`/contested/`claimsComplete` rules reduce mechanical noise, but the register
  still mixes world-open items, analyst Unknowns, and structural alerts. `gapClass` is a beta
  design decision, not hidden.
- The kernel still cannot verify truth, source authenticity, causal attribution, or essay
  prose. Those limits are unchanged and stated in `STATUS.md`, `EC_KERNEL.md`, and
  `KEYWORDS.md`.

*EC Kernel 0.2.0-alpha; series "The Plain Questions — EC Kernel Essays"; byline Lin Suwen /
林素问. The kernel is a method; the essay is authored by Lin Suwen. The record wins.*
