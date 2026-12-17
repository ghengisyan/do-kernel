# Kernel feedback — from the Chen Jining case (alpha 0.1.0 → 0.2.0)

**Author:** Lin Suwen / EC case team (task-13; r2 task-15). **Kernel version:** started on 0.1.0; revised and re-verified on **0.2.0** (schema 0.2). **Date:** 17 December 2026.
**Scope:** I did not edit `ec_kernel/`, `schema/`, `references/` or `README.md`. This file records what using the kernel taught us, one bug found and fixed during the case, and the changes that would have made the payload more honest with less work.

> **r2 note (task-15, after the independent critic):** the case was revised and re-verified on **kernel 0.2.0 / schema 0.2**; artifacts were refreshed again after ec-kernel's 0.2.0 cosmetic fix (task-16). Current result: schema valid, **0 hard errors, 0 soft warnings, clean; 81 gaps (27 static + 54 case)**; 13 open + 2 dormant cycles. Kernel 0.2.0 added `reported`, `selectorScope`, `cycleStatus`, distributed residual, the `claimsComplete: false` gap and load-bearing step evidence — the r1 warning conditions are now represented honestly rather than warned about. See **§11** for each point, **§12** for the exact 0.1→0.2 choices, and the closing note on R9 (now resolved by ec-kernel 0.2.0).

## 1. Run summary

```powershell
cd "D:\2027Vault\EC Kernel"
python examples\chen-jining\build_payload.py
python -m ec_kernel verify --payload "examples\chen-jining\payload.json" --out "examples\chen-jining\verify_result.json"
python -m ec_kernel brief    --payload "examples\chen-jining\payload.json" --out "examples\chen-jining\kernel_brief.md"
python -m ec_kernel ledger   --payload "examples\chen-jining\payload.json" --out "examples\chen-jining\kernel_ledger.md"
```

**Result (r1, kernel 0.1.0, schema 0.1):** schema valid; **0 hard errors; 2 soft warnings; 76 gaps (24 static + 52 case)**; 15 holons, 11 boundary events, 1 closure (f4-only), 1 descent, 15 open cycles, 7 pin-mu selections, 4 De-Yi levels, 9 MS claims, 13 unknowns, 9 falsifiers. Exit code 0. `verify_result.json` is the saved output. **See §11 for the r2 result on 0.2.0: 0 hard, 0 soft, clean, 81 gaps.**

The kernel was a genuine collaborator, not a rubber stamp. It caught (a) a level-ordering bug in itself, (b) an analyst opinion I had mistakenly put in the consensus core, (c) a learning-language leak in an f4-only closure, and (d) an over-strong "kernel establishes" phrase in a negative disclaimer. Three of those changed the analysis, not just the wording.

## 2. Bug found and fixed during the case: level ordering

**Symptom.** `schema/ec_payload.schema.json` described `holon.level` as "0 = lowest level in this analysis; the root is the highest. Child level must be greater than parent level." The template had root `H2` at level 2, child `H1` at 1, grandchild `H0` at 0 (root highest, children descending). But `ec_kernel/checks/nested_loop.py` then enforced `child_level > parent_level`, so the template would have raised `LevelOrderViolation`. I flagged the contradiction before building the payload.

**Resolution.** ec-kernel confirmed the canonical convention is **root = highest numeric level, children descend by one**; fixed the check, fixed the schema text, recorded it in `CHANGELOG.md`. My payload uses root 4 → 3 → 2 → 1 → 0 and passes. No migration needed for future payloads; a note in the schema that "level is analysis-local and does not import the EC Terms Self/Dyad/… table" would prevent the next reader from repeating the confusion.

**Suggestion.** Add one template sentence: "The root (MS) has the highest level; every edge decrements by one; equal or increasing child levels are errors and gaps are warnings." It is already in the README; put it next to the field description too.

## 3. f3/f4 terminology: the kernel's pin is right, but the payload has no place to say so

The case forced a decision between three accounts:

- `Function Space.md`: f0 labelling → f1 detection → f2 because-field → f3 evaluation → f4 selection → f5 residual → f6 structural revision → f7 integration.
- `fsteps clarified.md`: f3 distributed search; f4 destructive interference.
- `EC Terms`: f3 震/if; f4 离/then; f5 坎/what; f6 兑/now; f7 艮/update.

ec-kernel pinned Function Space as the operational mapping and documented the compatibility in `references/F_STEPS.md`: **f4 is the closure/action step**; a cycle may close at f4 (`rest`, f4-only) or continue to f5–f7 (`wrap`, learning); f3 is upstream evaluation/directed search. I modelled 24 November as an f(4) action inside the central loop, applying an f(6) axis proposed at the Fifth Plenum, with a descent f(6)→f(1) and re-ascent to f(7). That works cleanly.

**Suggestion.** Add a `case.fStepMapping` string or reference in the payload (e.g. `"basis": "Function Space.md"`) so the payload can carry the convention it used. The essay deliberately avoids f-numbers except one gloss, because a public reader should not need the internal mapping. Also consider a short "one page" mapping table in the schema description; the current README page is good but a payload reader may never open the README.

## 4. The two soft warnings: `IndirectOnlyEvidence` on the Songjiang docket

E03 (`boundaryEvents[2]`, status `verified`) and P3 (`peripheralPhenomena[3]`, confidence `high` at the time) cited only media reproductions of a Shanghai court hearing listing: the 163.com article (S20) and a Sohu/Sina reproduction (S54). No direct court URL was retrieved. The kernel flagged both as `IndirectOnlyEvidence`.

**Decision (option 3 from ec-kernel's message, with a partial option 2):**
1. Relabelled S20 from `kind: "court_record"` to `kind: "news"` — the locator is a media report, and calling it a court record overstates what was retrieved. (S54 was already `news`.)
2. Kept E03/P3 at `verified` only for the proposition the reports support: *two media reproductions of the court listing agree that a hearing was listed for 09:30 on 24 November in Songjiang*. The original court notice was not retrieved; the hearing's actual occurrence and the case's substance remain reported/Unknown. P3 confidence was lowered from high to medium; the essay now says "listed for hearing", not "was heard".
3. Kept the two warnings and carried them in the essay, notes and critic review. The payload remains warnings-only (0 hard errors), and the warning is a true statement about evidence directness.

**Why the warnings are correct.** The distinction the kernel was protecting — "the docket's existence", "the hearing's occurrence", "the docket's content", and "the wider Nvidia link" are four different claims — is exactly the distinction this case needed. The kernel's warning made me state the evidence basis more honestly in the essay.

**Suggestions:**
- Add a `reported` value to `boundaryEvent.status`, `coreItem.status`, `phenomenonItem.status` and `msClaim.status` (or a `claimBasis: "direct" | "reported" | "alleged"`). The current trichotomy (`verified`/`alleged`/`unknown`) forces a choice between "verified" (which sounds primary) and "alleged" (which sounds unproven) for professional reporting with documents. E07 (Bloomberg's rack/collateral report) and E08 (Reuters' CSRC/IPO report) were recorded as `alleged`; E03/P3 as `verified` with an indirect-source warning. A `reported` status would describe all four accurately and remove the false choice.
- Consider a `kind: "reported_court_listing"` or a `source.directBasis` field; at present the only way to keep a court-listing provenance without claiming directness is to label it `news`, which loses the provenance.
- Keep the `IndirectOnlyEvidence` warning as is; it is doing its job.

## 5. Language lint: a false positive on a negative list

`KernelProvesPhrase` fired on my `case.claimScope`: "...It does not claim: guilt, motive, the actual trigger, the outcome, or that the kernel establishes truth or legitimacy." The negation "does not claim" sits before a colon list and more than 64 characters before the match, so `_is_negated` missed it. I rephrased to "the structural check establishes" (avoiding the word "kernel" in the list), which is accurate anyway.

**Suggestion.** For `_is_negated`, treat a colon-introduced list after a negation trigger ("does not claim:", "no finding of:", "limits:") as negated scope up to the next sentence boundary; or widen the window to ~120 characters. This is a minor false positive but it penalises exactly the most careful kind of disclaimer sentence.

`MotiveOrGuiltLanguage` and `ScoreLanguage` behaved well: our "no finding of guilt" / "does not establish truth, motive, guilt or legitimacy" phrasing passed. I kept "guilt" and "legitimacy" out of verified/high-confidence fields anyway, which is good discipline.

## 6. Core–periphery: the kernel improved the analysis (not just the payload)

I had put "Analysts widely saw Chen as a strong contender for the PSC and the Shanghai post as a springboard" in `consensusCore` as a medium/alleged item. The kernel emitted `AllegedCoreClaim` and `WeakConsensusCore`. It was right: an analyst expectation is not 现实. I moved the claim into peripheral phenomenon P8 (analyst commentary) where it belongs, and left the core to official facts and the public decision. This is a case where a soft warning changed the epistemic layout, not just the prose.

**Suggestion.** Add a short note in the README: "If a claim is only alleged/medium, it belongs in `peripheralPhenomena` or `theories`, not `consensusCore`; the warnings are a design signal." The warnings already say it, but the constructive alternative is not stated.

## 7. Boundary events, external actors, and time

- **External events.** The schema allows `fromHolon: null` and tells you nothing about where `toHolon` should point. I used external shocks (BIS Entity List, USTR decision) as `null → H10` (party centre), and the Songjiang docket as `H35 → H32`. It would help to document the intended convention: "for an external/environmental event, `toHolon` is the holon that first registers the phenomenon in this analysis; use the root if it enters the macrosystem as a whole." Our model treats the external AI/export-control complex as a macrosystem constituent (a sibling of the party centre), not as a child of the party; that was an analytic choice, and the payload carries it in the holon notes.
- **Time-of-day.** I used date-only strings in the payload to avoid `ResponsePrecedesEvent` ambiguities. The case has an important same-day ordering: the Songjiang hearing at 09:30 and the Xinhua announcement at 19:30 on 24 November. The payload cannot express that order; the timeline and essay do. The schema allows ISO datetimes; I did not test mixed date/datetime comparisons. **Suggestion:** document the timezone convention (e.g. offset-aware ISO datetimes are compared as instants) and add one template example of a same-day event and response. At present the honest workaround is date-only plus notes, which loses real information.
- **Descent.** The f(6)→f(1) descent on 24 November, re-ascending 1→2→3→4→5→6, auto-popped the saved f(6) and continued to f(7). It worked exactly as documented. This is a good feature; the README "one page" explanation was enough to get it right.
- **Open cycles.** All 15 holons are mid-cycle at the cutoff, producing 15 `CASE-OPEN-*` gaps. That is correct for this case, but it means the gap register is dominated by "still open". A `cycleStatus: "open" | "dormant"` or `closureExpected: boolean` on `fCycle` would let a case distinguish "this cycle is live and will close" from "this holon is an observer with no expected closure at this horizon" (e.g. the Songjiang court's narrow civil cycle). The current output is honest but noisy; the 91 KB brief is dominated by the tables and the 76-gap register. The `ledger` (63 KB) is a better dossier for the 52 case gaps; mention it in the example README.

## 8. Pin mu, De-Yi, and MS — things that worked well

- **Pin mu.** The rule that the focal `selectee` string must appear in `selected`/`rejected`/`pending` (or any list for `mixed`) is strict but good: it forced the focal entities to be literally classified. `PM7` (external US selector) uses `selectorHolon: null`; the check did not warn, because it only compares when a selector holon is given. If external selectors are meant to be first-class, consider a `selectorScope: "core" | "delegated" | "external"` field and a note that `null` means external. `PM5` (the springboard post) uses `mixed`; it required two non-empty lists and the focal selectee to be in one of them. That fits "the post selects and is selected" well.
- **De-Yi.** The four failure-mode fields and the diagnostic mapping are good. I used `unknown` for modes where the record cannot show the counterfactual (accountability decoupling; nesting inversion; upward accountability at the AI-firm level; calcification at the AI-firm level), and the kernel turned each into a `CASE-DEYI-*` gap. The essay matches: it says "the substitution test can only be partial", "the record cannot say", "not established". The `CASE-DEYI-*` gaps are the most useful part of the register for a reader who wants to know what would settle the analysis.
- **MS f2.** The union check forced a real design: nine agent because-fields (party centre, CCDI, Shanghai party committee, AI firms, banks/government, funds, Nvidia, US regulators, foreign analysts) and eight systemic reactions. `claimsComplete: false` accurately records that the CCDI's internal because-field and the actual trigger are not public. However, when `msF2Union` contains exactly the union of the recorded agents and `claimsComplete: false`, the kernel emits no gap or warning for the unclaimed completeness; the note field carries it. **Suggestion:** emit a gap whenever `claimsComplete` is false even if the union matches — "the payload does not claim MS f(2) completeness; unrecorded reactions may exist" — so the limitation appears in the machine-readable register, not only in prose. The case-gap register currently records the contested claims but not the completeness caveat.
- **SISO.** Requiring `input.status >= output.status` (or not overclaiming) is a good simple check; our input and output are both `verified`, with the constraint spelled out in prose.
- **Foreign "why" imports.** Requiring translation made the Western frames explicit: "purge/faction", "Xi's frustration", "Nvidia spy scandal", "Tsinghua system decline", and the official "serious violations" wording are all imported as one-agent because-fields and translated into selection terms. This is one of the best parts of the payload. The template only has one example; two or three would teach the pattern faster.

## 9. What the kernel could not check (and what would help)

1. **Whether `verified` means "primary" or "well reported".** Covered above; a `reported` status or `claimBasis` would help.
2. **Whether a boundary event's `status: unknown` is actually the trigger in the record or only in the analyst's hypothesis.** E04 is `unknown` and is cited by H10's descent; the kernel records `CASE-EVENT-E04` but cannot check whether the analyst's response step is smuggling the unknown event in as a cause. The essay and notes carry it as a hypothesis; a check like "a descent triggered by an `unknown` event must have a note explaining the inference" would be useful (we have the note, but it is not required).
3. **Whether "partial" diagnostics are consistent with the failure modes.** We set `accountability_decoupling: "unknown"` and `nesting_inversion: "unknown"` while the diagnostics are `partial`; that is allowed. If the kernel wanted to be stricter, it could require a `whatWouldResolve` on every `unknown` failure mode (we only gave a `note`; the resulting gap automatically says what would fill it, which is adequate).
4. **Whether a claim about a person's removal overstates the official act.** Our first draft said "a Politburo member removed in a week"; the record supports "under investigation and replaced in under two weeks", not formal removal from the Politburo. The kernel has no check for this, and the essay review caught it. It is a reminder that legal precision in prose is outside the kernel's scope.
5. **Whether the source packet's conflicts are carried into the payload.** We recorded 13 conflicts in `sources.json` (USD conversions, fund identities, bank name, last appearance, headcount, cause, docket link, Huang status, WSJ, fund denial). The payload carries most of them in notes and statuses but has no `conflicts` field; a `case.openConflicts` array (id, issue, resolution) would let the kernel cross-check that a conflict mentioned in prose is reflected in statuses/Unknowns. Right now `sources.json` and `verify_result.json` are separate worlds; the human reviewer has to connect them. (Our `notes.md` §1 and `critic-review.md` do that.)

## 10. Bottom line

The kernel's six modules map well onto the case, and it is at its best when it is sceptical: the level bug, the weak-core warning, the f4-only language, and the indirect-evidence warnings all improved the work. For alpha 0.1.0 the biggest honesty gap was the **verified / reported / alleged** trichotomy and the **direct** flag; 0.2.0 closed it with `status: "reported"`. The next biggest was **time-of-day** and **external-event** documentation; external selectors now have `selectorScope`. r1's payload validated with 0 hard errors and 2 warnings; r2's is clean (§11).

**One meta-note for the next analyst.** The Chen case is unusually open (no official explanation, many parallel because-fields). The kernel's warnings were most useful when they pushed back on over-claiming, not when they asked for more data. If the beta adds one thing, make it easier to record *reported* evidence with its provenance; that is what a case like this actually has.

---

## 11. r2 addendum — after the independent critic (task-15), on kernel 0.2.0

**The kernel moved while r2 was in progress.** ec-kernel released **EC Kernel 0.2.0 / schema 0.2** with exactly the fields this case had asked for: `status: "reported"`, `selectorScope`, `cycleStatus` (`open`/`dormant`/`closed`), `residualOwner.status: "distributed"` + `ownerHolons`, a `CASE-MS-PERSPECTIVE` gap for `claimsComplete: false`, load-bearing mode-step evidence checks (`CASE-STEP-DATING`), and new static gaps. The r2 payload was rebuilt on **schema 0.2** and uses them.

**Result after revision (kernel 0.2.0, schema 0.2):** schema valid; **0 hard errors; 0 soft warnings; `structuralStatus: clean`; 81 gaps (27 static + 54 case)**; 15 holons, 11 boundary events, 1 closure, 1 descent, 108 mode steps (16 load-bearing, **0 unsourced**), **13 open + 2 dormant cycles**, 7 pin-mu, 4 De-Yi levels, 9 MS claims, 7 theories, 14 unknowns, 9 falsifiers, 62 sources. `verify_result.json`, `kernel_brief.md` and `kernel_ledger.md` regenerated.

**How each R8/evidence point landed:**

1. **PM7 selector (R8).** `selectorHolon: "H22"` + `selectorScope: "external"`. Kernel: **`CASE-PINMU-PM7-EXTERNAL`** (a case gap, not a warning). The r1 workaround (null selector) is gone. Good.
2. **E03/P3 (R5 + evidence).** `status: "reported"` (hearing listing reproduced by two outlets; original notice not retrieved; occurrence/substance/link Unknown). The two `IndirectOnlyEvidence` warnings are gone because the claim is now labelled at the right strength, not because a direct source appeared.
3. **T1/PT1 (R8).** T1 = official discipline-and-law account (`verified`, `high`, `integrated`); T7 = truth-of-violations (`unknown`, `low`, candidate, no completed path); PT1 says "consolidates the account, not the truth". **Remaining ask:** an `IntegratedTheoryAlleged`/`WeakIntegratedTheory` check; the kernel cannot yet see this distinction.
4. **MS7 / claimsComplete (R8).** MS7 → `core` (high/verified); contested MS4–MS6; `claimsComplete: false` now yields **`CASE-MS-PERSPECTIVE`**; U14 retained. **Ask:** a `gapClass` so `CASE-MS-CONTESTED-*` is not read as a payload defect.
5. **Distributed residual (R8).** DY1 `status: "distributed"`, `ownerHolons: [H33,H32,H34,H31,H11]`; DY2 distributed `[H33,H32,H31]`; kernel yields `CASE-DEYI-DY1-RESIDUAL` / `DY2-RESIDUAL`. Good.
6. **E01 convention (R8).** Still an ascending signal with a note and a `case.limits` entry; no `endorsement/action` event kind yet. **Ask:** add one.
7. **Mode-step evidence and periodisation (R8/C.5).** Load-bearing steps carry evidence (Fifth Plenum, 13 Nov, 24 Nov, BIS, Bloomberg, Reuters, 7 Dec, rest closure); 16 load-bearing steps, 0 unsourced; remaining dates declared analyst periodisation in `case.limits`. The kernel's new load-bearing check worked as intended: the first r2 build flagged exactly one unsourced load-bearing step (H12 rest) and adding evidence for the closure cleared it.
8. **Cycles (C.3).** H35 (court) and H40 (foreign analysts) are `cycleStatus: "dormant"`; 13 open + 2 dormant; `CASE-OPEN-H35/H40` no longer appear. Good.
9. **H10 descent (B6).** Reason says "on the hypothesis that the peripheral phenomenon (E04, status unknown) reached the centre; test that hypothesis"; E04 note says it is cited only as a hypothesis.
10. **DY1 buyer (R8).** Buyer cites the official acts; CSRC review stays in residual evidence (S25/S26); note says it is not a verified buyer act.
11. **R1/R2/R3/R4/R5/R7.** 13 Nov (reported 14 Nov; eleven days); $6.7bn at Nov 2026 rates (Fed H.10; S61); Chen under investigation/replaced, not expelled/Politburo-removed (C7); Huang as former executive/controlling shareholder (S60), MHA adverse finding (S58), Megaspeed denial (S59), canonical Anadolu URLs (S43/S44), neutralised titles (S56/S60); hearing listing (E03/P3); Zhang "high-quality implementation", Zhu "high-quality development" and support "with Zhang's work" (S11); UK dates 1988–1998 (S62); S20 date; S04/S05/S11 official locators.
12. **Falsifiers (O7).** F1 now tests a documented decision/referral timeline predating the BIS/Songjiang/Bloomberg/CSRC events; F2 splits docket, rack/loan, CSRC and CCDI-Nvidia tests.
13. **Brand (B9, both sides).** Case side: essay/author/README say **The Plain Questions — EC Kernel Essays**; DO uses DO / EC uses EC; Kairos Vale is DO byline; Lin Suwen is EC byline; not DO/EC Commentary/Kairos. Kernel side (R9): **ec-kernel 0.2.0 / task-16** updated README, EC_KERNEL, AUTHORS and STATUS with the DO-overlap acknowledgement, f(1)/f(6) corpus tensions, selector-null documentation, EC-vs-DO ECKernel.lean distinction, and the EC Commentary/"first EC Kernel essay" positioning. This case did not edit kernel docs.

**Remaining kernel asks (summary):** `endorsement/action` event (documented as `NESTED-07`); `gapClass` (deferred); a regression fixture/CI check that `verify_result.json` matches `payload.json`; maybe a `selectorScope`-aware summary in the brief. R9 kernel-doc positioning is now done in 0.2.0. None blocks r2: **0 hard, 0 soft, 81 gaps (27 static + 54 case), clean.**

---

## 12. What we chose under 0.2.0 — closing the 0.1→0.2 delta

This is the record ec-kernel asked for: the exact schema-0.2 choices in the final payload and why.

| Choice | Values in `payload.json` | Why |
|---|---|---|
| `schemaVersion` | `"0.2"` | Kernel 0.2.0 / schema 0.2; 0.1 payloads remain valid, but the case uses the new fields. |
| `status: "reported"` | E03, E07, E08, E11; P1, P3, P4, P5, P7 | Supported by professional reporting or a reproduced document, not a retrieved primary record. E03/P3 = two media reproductions of the Songjiang hearing listing; E07 = Bloomberg's rack/loan report; E08 = Reuters' CSRC/IPO report; E11 = USTR/trade report; P1 = NYT/MHA/reporting; P4 = rack/loan/corporate records/denials; P5 = Reuters/CSRC; P7 = risk-aversion reports. |
| `status: "verified"` | C1, C2, C4, C5, C6, C7; MS1, MS2, MS3, MS7; T1; P0, P2, P9; E01, E02, E05, E06, E09, E10 | Direct official/legal/official-media record (or the official account itself). T1 is verified as the **official account**, not as truth; T7 carries the truth-of-violations claim as `unknown`. |
| `status: "alleged"` | T2–T6; P6, P8; MS4–MS6, MS9 | Contested/hypothesis/commentary. MS4–MS6 remain `alleged` and therefore generate the three `CASE-MS-CONTESTED` gaps; P6 (WSJ via secondary summaries) stays alleged; P8 is analyst commentary. |
| `status: "unknown"` | E04; T7 | E04 = the peripheral phenomenon as trigger; T7 = truth of the violations. |
| `selectorScope` | PM7 = `"external"` with `selectorHolon: "H22"` | US export-control apparatus is outside the Chinese core/delegation. Kernel: `CASE-PINMU-PM7-EXTERNAL` (case gap), not `SelectorOutsideDeclaredCore`. |
| `cycleStatus` | H35 and H40 = `"dormant"`; all others open | Observer/standing holons with no expected closure at this horizon. Result: 13 open + 2 dormant; no `CASE-OPEN-H35/H40`. |
| `residualOwner.status` | DY1, DY2 = `"distributed"` with `ownerHolons`; DY3, DY4 = `"named"` | Residual at the centre/local level is carried by several carriers; kernel: `CASE-DEYI-DY1-RESIDUAL`, `DY2-RESIDUAL`. |
| `T1/PT1/T7` | T1 verified/high/integrated; T7 unknown/low/candidate; PT1 completed, "consolidates the account, not the truth" | Separates the official account from the truth of the conduct. The new integrated-theory check is satisfied by T1 being an evidence-backed account; T7 has no completed path. |
| `MS7` | core, high, verified | The Entity List event and the absence of an official link are verified; moving it to core removes the spurious `CASE-MS-CONTESTED-MS7`. Contested: MS4–MS6 (alleged). |
| `claimsComplete` | `false`; U14 retained | Kernel now emits `CASE-MS-PERSPECTIVE`; U14 names the unrecorded reactions (CCDI internal because-field, actual trigger, 2027 selector criteria). |
| Mode-step evidence | 16 load-bearing steps sourced; 92 non-load-bearing steps are declared analyst periodisation in `case.limits` | The kernel's `CASE-STEP-DATING` check flagged the one unsourced load-bearing step (H12 rest); S14 evidence cleared it. 0 unsourced. |
| E01 convention | ascending signal H33→H10 + note + `case.limits` | No downward/endorsement event kind (documented as `NESTED-07`); the note is the agreed workaround. |
| H10 descent | cites E04 (`unknown`) with "on the hypothesis" reason | The descent is the EC hypothesis, not an established trigger; E04 gap retained. |
| DY1 buyer | official acts only; reported CSRC review kept in residual evidence (S25/S26) | Avoids counting a reported review as a verified buyer act. |

**Refreshed artifacts (task-16 ask):** `verify_result.json`, `kernel_brief.md` and `kernel_ledger.md` were regenerated on the current 0.2.0 after the cosmetic `CASE-DEYI-DY1-RESIDUAL` punctuation fix and the brief/ledger series footers ("The Plain Questions — EC Kernel Essays", Lin Suwen). The saved `verify_result.json` now matches a fresh run (payload path separator `examples\...`; same counts, 0 hard, 0 soft, 81 gaps). No kernel code was edited by this case.
