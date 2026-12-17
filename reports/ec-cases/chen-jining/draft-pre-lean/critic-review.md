# Critic review — Chen Jining EC case (independent-style self-review)

**Reviewer:** EC case team, taking the critic's stance. **Independence disclosure:** this was written as a self-review before an independent critic was assigned. It is now **superseded/extended** by the independent review at `EC Kernel/reviews/critic-chen-jining.md` (ec-critic, task-14), which signed off **REVISE** on r1 and should be read first. The r1 self-review missed the 13/14 Nov date error (B1), the $6.3bn conversion (B2), the "removed… Chen was the fourth" compression (B3) and the Zhang/Zhu attribution error (B7); it also miscounted `CASE-DEYI-*` gaps (21; actual 10) and said “no separate critic agent”. The r1 sections below are retained as the historical self-review; **see the r2 addendum at the end** for the fixes, current counts, hashes and remaining gaps. A human reviewer is still recommended before publication.
**Reviewed:** `essay.md`, `thread.md`, `payload.json`, `verify_result.json`, `sources.json`, `notes.md`, `timeline.md`, `brief.md`, `author.md`, `kernel-feedback.md`, `README.md`, `build_payload.py`, `kernel_brief.md`, `kernel_ledger.md`, and `EC Kernel/reports/chen-jining.md`. **Cutoff:** 17 December 2026.
**r1 decision (historical):** revise lightly and publish. **r2 status:** R1–R12 applied on kernel 0.2.0 / schema 0.2; verify is **clean (0 hard, 0 soft, 81 gaps: 27 static + 54 case)**. Publish only after the R12 release checklist, the independent critic's re-check, and a human legal/copy review of the Huang and Shuoyao passages.

---

## 1. Hash and count record (final pass; recompute after any edit)

| File | Bytes | SHA-256 |
|---|---|---|
| `essay.md` | 21,358 | `2746A2726843355F60FD46E909C462359D4B872369F921D29A80341E0949B6DB` |
| `payload.json` | 156,015 | `976155248988ADBEA9E62AA37FA67B6011EA8CF38860915EEB6C0A44C6A5EF42` |
| `verify_result.json` | 42,814 | `4CA977D5ED3033399D81D85BAD156CA0707E302D8146E4505ECDF05643FDACA6` |
| `thread.md` | 4,811 | `6F9B686377A39A970EE2B654F7358E1FADC19C04904122199B9B6EE1550881D7` |
| `sources.json` | 83,792 | `CEAA4FD5E35AF5918A9536D5AB915B81EBC32B7F0784DA3095C2C7292CFAE53C` |
| `notes.md` | 61,033 | `B3D35590EEE3DDD425E88FE155B587E801239F462330CEB5B23994EFDAC48C94` |
| `timeline.md` | 13,114 | `E3DBF55BE652FED2CD5C6737800FD0B3C4A0617C1302102334ED42B47BF4C657` |
| `brief.md` | 9,197 | `1580DA7C405A8B822B297693E107C4D852FD814A8CC852EBE9D4AC0FFC6C18FC` |
| `author.md` | 3,305 | `944E8BB5013B2C98DE78AB0B82E1994AA36D6C11CDC43ED4029C72F955CE2EB6` |
| `kernel-feedback.md` | 26,942 | `E992B20BC7B39DB163605CC6A7E528F791A7A25005DAB76B0986AC5713537FB4` |
| `README.md` | 12,342 | `E322DE141E1B7C1533C889DDAD783BCC5B21BB5DEEB847128CD035FACACA1BE0` |
| `EC Kernel/reports/chen-jining.md` | 21,358 | `2746A2726843355F60FD46E909C462359D4B872369F921D29A80341E0949B6DB` |

- **Essay:** 2,596 body words (title, byline, deck and headings excluded; 2,934 raw incl. methods footer), 25 inline links (24 unique URLs), all resolving to entries in `sources.json`; one title; 6 section headings; 1 deck; 1 disclosure + methods footer.
- **Thread:** 10 posts; raw character counts 276, 270, 233, 268, 277, 279, 272, 266, 268, 280 — all ≤ 280. `[ESSAY]` placeholder counts as 7 and must be replaced before posting.
- **Payload:** schema 0.2; 15 holons; 11 boundary events; 1 closure; 1 descent; 108 mode steps (16 load-bearing, 0 unsourced); 13 open + 2 dormant cycles; 7 pin-mu entries; 4 De-Yi levels; 9 MS claims; 7 theories; 14 unknowns; 9 falsifiers; 62 sources.
- **Kernel (0.2.0):** schema valid (0.2); `structuralStatus: clean`; 0 hard errors; 0 soft warnings; **81 gaps (27 static + 54 case)**; exit 0.

## 2. Kernel check result

```
python -m ec_kernel verify --payload "examples\chen-jining\payload.json" --out "examples\chen-jining\verify_result.json"
EC Kernel 0.2.0 (alpha) — structural check only
Schema valid: True (schema 0.2)
Structural status: clean
Hard errors: 0 | Soft warnings: 0 | Gaps: 81 (27 static + 54 case)
Holons: 15 | Events: 11 | Closures: 1 | Descents: 1 | Open cycles: 13 | Dormant: 2 | Mode steps: 108 (load-bearing unsourced: 0)
```

**r2 result: clean — 0 hard errors, 0 soft warnings, 81 gaps (27 static + 54 case).** The r1 self-review ran on kernel 0.1.0 and had two `IndirectOnlyEvidence` warnings on E03/P3. Kernel **0.2.0** landed during r2 with the fields the case had asked for:

1. **E03/P3 now use `status: "reported"`** — two media reproductions of the Songjiang hearing listing (S20, S54); original notice not retrieved; occurrence, substance and wider link Unknown. The claim is labelled at the right strength rather than "verified + indirect warning". Essay: "A hearing listing reproduced by two outlets shows…" and "the hearing's occurrence and the case's substance are Unknown."
2. **PM7 uses `selectorScope: "external"`** (H22) — kernel records `CASE-PINMU-PM7-EXTERNAL`, not `SelectorOutsideDeclaredCore`. This is the correct treatment of an external selector.
3. **H35 (court) and H40 (foreign analysts) are `cycleStatus: "dormant"`** — 13 open + 2 dormant; the observer holons no longer generate `CASE-OPEN` gaps.
4. **DY1/DY2 residuals are `status: "distributed"` with `ownerHolons`** — kernel records `CASE-DEYI-DY1-RESIDUAL` and `DY2-RESIDUAL`; DY3/DY4 named.
5. **`claimsComplete: false` now produces `CASE-MS-PERSPECTIVE`**; U14 is retained.
6. **Load-bearing mode steps carry evidence** — 16 load-bearing, 0 unsourced; the new `CASE-STEP-DATING` check flagged one unsourced rest step on the first r2 build, and adding the closure evidence (S14) cleared it.

**Disposition:** the r1 warnings are resolved by better representation, not by weakening the checks. The case has **no r2 warning to carry**; the remaining humanness is in the gap register (54 case gaps, including E04 unknown, 13 open cycles, 10 De-Yi unknowns + 2 distributed residuals, 3 contested MS claims, 14 unknowns) and in the R12 release checklist.

**Other kernel signals checked and accepted:**
- `E04` (`unknown`): the claim that the Nvidia/Megaspeed/Shuoyao phenomenon reached the centre as the trigger. It is correctly `unknown`, cited by H10's descent only as a hypothesis, and the essay says the link is Unknown. `CASE-EVENT-E04` gap.
- 13 `CASE-OPEN-*` gaps: legitimate open snapshots (the central f(7) is open by design; the 2027 Congress has not met). H35/H40 are dormant observers. No `wrap`/closure invented.
- `CASE-RESIDUAL-H12-CL-H12-1`: the one closure is f(4)-only (He Weidong, Oct 2025); residual effects are unknown. Correctly recorded as a gap, not a learning closure.
- 10 `CASE-DEYI-*` gaps from Unknown diagnostics/failure modes (r1 mis-stated this as 21), plus 2 distributed-residual gaps. The essay matches: "the substitution test can only be partial", "the record cannot say", "not established", "Unknown". No prose implies a finding that the payload marks unknown.
- `CASE-PINMU-PM7-EXTERNAL`, `CASE-MS-PERSPECTIVE`, `CASE-DEYI-DY1/DY2-RESIDUAL`, `CASE-STEP-DATING` (cleared), `CASE-EVENT-E04`, `CASE-OPEN-*` (13), `CASE-CP-PATH-*` (5), `CASE-CP-CONTRADICTION-*` (3), `CASE-MS-CONTESTED-*` (3), `CASE-UNK-*` (14).
- `C3` (analyst view of Chen as PSC contender) was removed from the consensus core after `AllegedCoreClaim`/`WeakConsensusCore`; it now sits in P8. The core contains only official facts and the public decision. Good catch by the kernel; it changed the epistemic layout.
- **`"the kernel proves"` in `kernel_brief.md`.** The brief's Evidence-standard row quotes the payload's own `case.evidenceStandard` sentence ("…no 'the kernel proves' language"). That is the payload's prohibition being quoted, not kernel boilerplate; the kernel's generated text never asserts it. No payload change; noted for any grep-based critic.
- **Gap composition (0.2.0):** 13 `CASE-OPEN-*` (H40/H35 absent as dormant), 3 `CASE-MS-CONTESTED-*` (MS4–MS6; no MS7), `CASE-MS-PERSPECTIVE`, `CASE-PINMU-PM7-EXTERNAL`, `CASE-DEYI-DY1/DY2-RESIDUAL`; no `CASE-STEP-DATING`, no `CASE-CP-INTEGRATED-ALLEGED`, no `CASE-CP-NOAXIS`, no `CASE-MS-CONTESTED-MS7`. Confirmed against ec-kernel's read-only run.

## 3. Gate review

| Gate | Verdict | Evidence / reason |
|---|---|---|
| G1 Holonic relations | Pass | Payload: H00/H10/H11/H12/H13/H20/H21/H22/H30/H31/H32/H33/H34/H35/H40. Essay names the party centre, CCDI/NSC, Organization Department, Shanghai party committee, city government/state-backed banks, AI firms, Nvidia/Megaspeed, US regulators, 2027 Congress. "The system ran on four clocks" and the "selector" section show the nesting. |
| G2 Contradictions | Pass | Growth vs discipline; local De vs upward accountability; technocracy vs reliability; economic core vs political periphery; official vs market map; self-audit paradox. Payload contradicts X1–X3; essay holds both claims in each ("The record cannot say which was decisive"; "The event is settled; the explanation is contested"). |
| G3 Nested async f-steps | Pass | 15 holons, 4 local tempos, 11 boundary events, central descent f(6)→f(1) then 1→7, 1 f4-only closure, 13 open + 2 dormant cycles, 16 load-bearing steps all sourced. Essay glosses f0–f7 once; mapping: 29 Oct outer f(6), 24 Nov nested f(4), 7 Dec re-ascent/open f(7); Dec 17 f7 open. |
| G4 Pin mu / stability gradient | Pass | 7 selections (Chen selected PM1/rejected PM2; Shanghai AI model PM3; Zhang PM4; springboard PM5; discipline criterion PM6; Megaspeed PM7). Capture `not_observed` with evidence. Essay: "a core selecting and rejecting, not a captured selector"; explicitly rejects Xi's whim and factional capture. |
| G5 Core–periphery | Pass | r1: 5 core claims, 10 phenomena, 6 theories, 6 paths, 3 open contradictions. r2: 6 core claims (C7 added), 7 theories (T1 official account verified; T7 truth-of-violations unknown), 6 paths, 3 open contradictions; consensusStatus contested; active sensor; selective absorption. Essay: "There is a hollow at the core: the official map is silent exactly where the periphery is loudest." |
| G6 De-Yi | Pass | 4 levels; diagnostics partial/unknown; 4 failure modes each; buyer = party centre (H10) at all levels; residual owners at the periphery. Essay: local De real; upward accountability clear; buyer capacity real; residual "carried at the edge"; no single owner. |
| G7 MS consensus / SISO / truncation | Pass | 9 MS claims partitioned core/contested/periphery; SISO input/output verified with the constraint; MS f2 = 9 agent f2s + 8 systemic reactions; claimsComplete false; 5 foreign "why" imports translated. Essay: f1 invariant / f2 divergent / MS union; three reasons Westerners find it opaque; "Output cannot exceed input"; "hollow at the core". |
| G8 *What the Duke Sees* demonstrated | Pass | The essay names the working note once and then *shows* the distinction: the same threshold-crossing read from CCDI, Shanghai, firms, banks, US regulators, analysts; the union; "perspective truncation is because-field incompleteness"; the f0/shared-variable caveat ("only for observers who share a list of variables"). Not name-dropping. |
| G9 Evidence discipline | Pass (r2 clean) | Verified/reported/alleged/Unknown labels; 25 links (24 unique); 16 conflicts recorded; Unknown carried; Huang not charged, MHA adverse finding and Megaspeed denial included, Shuoyao statement included; no guilt or motive as fact. r1's two `IndirectOnlyEvidence` warnings are resolved by using `status: "reported"`. |
| G10 Voice / register | Pass | Lin Suwen distinct from Kairos Vale (male ledger revolutionary) and Yan Yan (declarative architect): concrete opening (16/19/24 Nov), clinical pulse-taking, "A body whose sensor is faster than its voice", no ledger/receipt language, no fake biography, pen-name disclosure. |
| G11 Length / format | Pass | 2,596 body words (within 1,800–2,600); one title; 6 headings; continuous prose; 25 inline links (24 unique); deck; disclosure + methods footer. |
| G12 Thread | Pass | 10 posts; all ≤280; factually aligned with essay; labels; no guilt; `[ESSAY]` placeholder flagged; char counts in-table. |
| G13 Payload | Pass | r1: 0 hard, 2 soft, 76 gaps. **r2 (0.2.0): 0 hard, 0 soft, clean; 81 gaps (27 static + 54 case)**; 13 open + 2 dormant; load-bearing steps 0 unsourced; `verify_result.json` saved; reproducible via `build_payload.py`; no kernel edits. |

## 4. Fact-check of load-bearing claims

| Claim in essay | Source(s) | Label in essay | Verdict |
|---|---|---|---|
| 13 Nov standing-committee meeting (reported 14 Nov); eleven days before 24 Nov | S05, S57 | "On 13 November (reported 14 November)" | **Corrected in r2.** Jiefang (14 Nov) says "yesterday afternoon"; The Paper (13 Nov) says "today (13 November) afternoon". 13 Nov → 24 Nov = eleven days. |
| 16 Nov anti-corruption meeting; "drive the nail"; 19 Nov COSCO AI dashboard; 24 Nov announcement | S04, S31, S01 | verified/reported | Correct. Meeting date from S04 ("yesterday afternoon", published 17 Nov); COSCO detail from Ta Kung Pao quoting Jiefang Daily. |
| Chen, 62; Jilin; studied/worked in Britain; Tsinghua; environmental minister; Beijing mayor; Shanghai Oct 2022 | S06, S07, S15, S29, S62 | Verified | Correct. Used May 2017 (not BBC's June). "Beijing mayor" compresses acting (May 2017) and mayor (Jan 2018). UK dates corrected to 1988–1998 (PhD 1992; postdoc/research to 1998) in the timeline (S62). |
| 7 Dec Zhang appointment; Shi Taifeng announced; Zhang/Zhu statements | S09, S10, S11, S36 | Verified | **Corrected in r2.** Zhang named the "five centres" and called for "high-quality implementation"; Zhu named "high-quality development" and pledged "full support and full cooperation" **with Zhang's work**. "No restricted zones..." is Zhang's characterisation of the inquiry, quoted as his words. |
| Fifth Plenum 26–29 Oct; Decision; 21st Congress H2 2027 | S12 | Verified | Correct. |
| Carnegie: 40% of newly promoted full members from 1970s; 5 of 7 CMC seats to fill; "campaign season" | S27 (full text retrieved) | Attributed to Carnegie | Correct; exact phrases verified. "Five of seven seats ... remain to be filled". |
| Since 2025: He (Oct 2025), Zhang (Sept 2026), Ma (July; indicted Nov); 24-member Politburo; Chen fourth inquiry | S14 | Reported | **Corrected in r2.** Chen is under investigation and was replaced as Shanghai party secretary; he has not been expelled or formally removed from the Politburo (C7). The r1 "removed… Chen was the fourth" was compressed too far. |
| BIS Entity List: 7 entities; Singapore/Malaysia/Thailand; effective 23 Nov; Megaspeed/Apex; "significant risk" | S23 | Verified (legal primary) | Correct. |
| Songjiang hearing listing: Gao v. Shuoyao; pre-contractual liability; 09:30 on 24 Nov; listing silent on Nvidia/Chen; occurrence/substance/link Unknown | S20, S54 | "Reproduced by two outlets", reported | **Corrected in r2.** Media reproductions, not the docket itself; original notice not retrieved; occurrence/substance/link Unknown; payload `status: "reported"`; no warning. Case number (2026)沪0117民初29895号 from a commercial database, flagged in sources. |
| YRD project: RMB45bn promised; nearly 16 ha; ABC called it the centrepiece | S17, S61 | Reported | **Corrected in r2:** RMB45bn ≈ **$6.7bn** at Nov 2026 rates (~6.67 CNY/USD, Fed H.10; G.5 6.6669). r1's "$6.3bn at 2026 rates" was wrong (it used ~7.1). ABC's "$10 billion" is wrong. Flagged in C2. |
| GB300 NVL72 rack; RMB96m (~$14m) collateral loan; Shanghai Innovation Bank | S18, S19, S21, S56 | Reported | Correct. ABC's "$21.9m" is wrong; flagged C1. Bank name resolved to Shanghai Innovation Bank / 上海科创银行 (S55). |
| Shuoyao public statement: Megaspeed service provider; ordinary commercial cooperation | S53 | Reported | Correct as the company's statement; not an adjudicated finding. |
| StepFun/Infinigence suspended HK IPOs; CSRC review; Future Industries Fund disputes parts | S25, S26 | Reported | Correct per Reuters/TechOrange. Fund denial recorded. |
| Future Industries Fund RMB15bn/$2.2bn; AI mother fund RMB22.5bn/$3.3bn | S32, S33, S25 | Reported/official | Correct; resolves ABC conflation (C3). |
| WSJ: Xi's frustration helped bring Chen down; no official link | S24, S25 | "in reporting summarised elsewhere"; Unknown link | Correctly hedged; not read at WSJ directly. |
| Huang: former executive/controlling shareholder; reported US foreign-agent investigation, not charged; Singapore insufficient evidence on declarations **but** knowingly inaccurate information, stern warning, re-entry bar (not espionage); Megaspeed denies supply-chain claims | S42, S43, S44, S45, S58, S59, S60 | "Alleged, not proven"; MHA and Megaspeed attributed | **Corrected in r2.** Not "founder" (C4ADS: 7Road incorporated 2015; Huang controlling shareholder from March 2023); MHA adverse finding included; Singapore says not an espionage inquiry; Megaspeed denial included; canonical aa.com.tr URLs; private-life titles neutralised. |
| USTR refused to loosen chip controls; truce expires 10 Jan 2027 | S47 | "was reported to have refused" | Correctly softened; trade-outlet report, primary USTR text not retrieved. |
| Nvidia CEO: no evidence Megaspeed diverted chips | S49, S50 | Reported | Correct; BBC: "Based on our investigation, we found no evidence that the claims were true." |
| LVMH pavilion "widely seen" as foreign-investor confidence | S15 | Reported | Corrected from "described as" to "reported was widely seen as". |
| "Eight of the last ten" Shanghai bosses reached PSC; Kerry Brown "golden rule" | S16 | Reported/analysis | Correct; Brown's quote paraphrased closely. |
| "Only two failed in nearly 40 years" (implicit in "eight of last ten") | S16 | — | Not stated explicitly in essay; fine. |
| "Zhang's speech retained five centres" (glossed) and "defence-industry and state-asset background" | S11, S35, S36 | Verified/reported | Correct; attribution fixed (Zhang "high-quality implementation"; Zhu "high-quality development", support with Zhang's work). |
| "No official has linked the inquiry to AI" | S01, S24 | Verified absence | Correct as of 17 Dec; a later official statement would falsify (F9). |

## 5. Ethics and defamation

- **No guilt or motive as fact.** The essay never says Chen committed a violation; it says "under investigation for suspected serious violations". The deck says "removal of Chen Jining as Shanghai party secretary", not guilt; the body says he was "replaced", and explicitly that he has not been expelled or formally removed from the Politburo. The cause is repeatedly **Unknown**. "The record cannot say which was decisive; it does not show a fixed criterion" is structural, not a motive claim.
- **No official link asserted.** The Nvidia/Megaspeed/Songjiang material is placed under "The periphery as a possible sensor" and immediately followed by "None of this is officially linked to Chen"; ABC's framing is explicitly called inference; the hearing listing is called a coincidence of timestamps until a document appears; occurrence/substance/link are Unknown.
- **Alice Huang.** Described as Megaspeed's former executive and controlling shareholder (not "founder"); the US foreign-agent investigation is labelled "Alleged, not proven" and she has not been charged; Singapore's MHA insufficient-evidence finding is carried **with** its adverse finding (knowingly inaccurate information, stern warning, re-entry bar) and its statement that its inquiry was not about espionage; Megaspeed's denial is included. Private-life allegations are excluded entirely; S56/S60 titles neutralised. The essay does not imply she is guilty or that her alleged conduct caused Chen's replacement.
- **Shuoyao.** The company's own statement is included; the essay does not assert the company's guilt or that the rack was unlawfully acquired. "Collateral" and "service provider" are reported, not adjudicated.
- **Private persons.** No private individuals are named beyond public officials and the businesswoman at the centre of the public reporting; no minors; no addresses; no family members. Chen's age/career are public-record.
- **No "purge" as description.** "Purge" appears only in quotes as a Western frame the essay is examining; the essay says the record is "thinner than 'purge'".
- **No official euphemism as explanation.** "Serious violations of discipline and law" is quoted and immediately called "a category, not an explanation".
- **Thread.** All posts are factual/alleged-labelled; post 10 lists Unknowns; no post asserts a link or guilt; the final post discloses the pen name.

## 6. Voice and register

- **Starts from a concrete detail:** the 16 Nov meeting, the 19 Nov dashboard, the 24 Nov notice; the "hearing listing reproduced by two outlets"; the rack/loan.
- **Clinical rather than revolutionary:** "A body whose sensor is faster than its voice"; "The event is settled; the explanation is contested"; "No independent court, free press or opposition at the centre." No receipts/ledger/class-war language (Kairos Vale), no "f1 is a tensor operation" declarative formalism (Yan Yan).
- **Chinese terms sparingly glossed:** *pin mu* (牝牡), *stability gradient* (央化), *De* / *De-Yi*, *because-field*, f-cycle; *钉钉子*; "five centres" glossed; "21st National Congress" glossed; "Mo Su Space, an AI start-up incubator"; "no restricted zones". Not over-glossed; no pinyin dump.
- **No fake intimacy or biography:** no "I have spent years in..." or invented meetings. The disclosure says "Lin Suwen is a pen name".
- **Risks noted:** r1's "The West saw..." and "Western readers find..." were generalisations; r2 uses "Much Western coverage" / "Many Western readers". "The risk the record leaves open is a selector over-responsive to external shock, or over-centralised" is still the author's judgment, not a sourced finding; it is framed as a risk, but a strict critic may ask for it to be cut. No change required for publication; flag for a second reviewer.

## 7. Fixes applied during the review

| # | Issue | Fix |
|---|---|---|
| R1 | Byline was Kairos (male, existing DO persona); lead corrected to a new female diagnostician | Renamed author to 林素问 / Lin Suwen across essay, author.md, brief, notes, thread, payload analyst, `EC Kernel/reports/chen-jining.md`; author.md explains the contrast with Kairos Vale and Yan Yan. |
| R2 | Lead asked whether "what general saw" exists | Confirmed no such file; used `What the Duke Sees`; recorded in notes §0.1. |
| R3 | "$3.3bn future-industries fund" conflation | Essay and sources resolve: Future Industries Fund RMB15bn (~$2.2bn); $3.3bn belongs to separate RMB22.5bn AI mother fund. |
| R4 | ABC USD conversions ($10bn project; $21.9m loan) | r2: RMB45bn ≈ **$6.7bn** at Nov 2026 rates (r1's ~$6.3bn was dated/wrong); RMB96m ≈ $14m; conflicts C1/C2 recorded. |
| R5 | Bank name variants (Shanghai Kechuang / 上海创新银行) | Resolved to Shanghai Innovation Bank / 上海科创银行 via bank's own report (S55); C13 updated. |
| R6 | Shuoyao statement missing — risk of one-sided corporate allegation | Added S53 and the statement to essay, notes, timeline, payload P4. |
| R7 | Docket known only via secondary reproductions; essay said "was heard" | Changed to "listed for hearing"; S20 reclassified news; P3 confidence medium; E03/P3 status kept verified only for the reported listing; two warnings carried. |
| R8 | Level convention bug discovered before payload build | Reported to ec-kernel; fixed in kernel; payload uses root-highest (4→0). |
| R9 | f3/f4 ambiguity | Pinned Function Space mapping; payload/essay consistent; documented in kernel-feedback. |
| R10 | `KernelProvesPhrase` hard error on a negative list | Reworded claimScope ("the structural check establishes"); no kernel edit. |
| R11 | Analyst PSC-contender claim in consensus core | Moved to P8; `AllegedCoreClaim`/`WeakConsensusCore` warnings resolved; core now official facts only. |
| R12 | Overstated "removed in a week" / "market under sanctions" / "weak AI market" / "USTR confirmed" / "fall" | Replaced with "under investigation and replaced within two weeks"; "resale market clouded by export controls"; removed "weak AI market"; "was reported to have refused"; deck says "removal". |
| R13 | Word count 3,181 → target; links absent in first draft | Cut to 2,599 body words; 24 inline links added and checked against sources.json. |
| R14 | Thread posts 5 and 10 over 280; char table wrong | Rewrote posts; verified all 10 ≤280; table updated. |
| R15 | "five of seven CMC seats remain unfilled" | Changed to Carnegie's exact "remain to be filled"; Carnegie full text verified (S27 note updated). |

## 8. Remaining gaps and risks

**High (disclosed; do not hide):**
1. **Cause Unknown.** No CCDI case report; the essay's central causal question is unanswered. This is the case's subject, not a defect, but any headline that asserts "because of Nvidia" or "because of succession" would overclaim.
2. **Songjiang direct record.** Two reproductions agree; no direct court notice. r2 labels the claim `reported`; the kernel is clean, but a direct court URL or judgment would upgrade it. Occurrence, substance and link remain Unknown.
3. **WSJ report read second-hand.** The "Xi frustration" account is from TechTimes/TechOrange summaries. Before publication, if possible, read the WSJ original or drop the "helped bring Chen down" sentence (the essay already says "in reporting summarised elsewhere" and "if accurate"). A critic could reasonably ask for the WSJ link instead of a secondary summary; the link is not in the source packet.
4. **Huang legal status may change.** "Not charged" is as of reporting; the DOJ investigation is reported second-hand. Re-check before publication.

**Medium:**
5. **Narrative priming.** Even with "None of this is officially linked", placing the Nvidia/Megaspeed material before the selector may prime a causal reading. r2's mitigations: heading "The periphery as a possible sensor", "On the EC reading — a hypothesis the record does not establish", and the repeated Unknown. A second reader should test whether the priming survives.
6. **Some figures via summaries.** Carnegie is now verified in full; SCMP's "third-ranked vice-premier"/"retains posts" and the "23 per cent" Tianjin detail are via search snippets/Lingkee summary, not read at SCMP. The essay uses only "defence-industry and state-asset background" and "dual role", both corroborated by Xinhua/Sohu/Zaobao; the 23 per cent is only in notes/sources.
7. **Generalisation.** "Much Western coverage" / "Many Western readers" replaced the r1 "The West" / "Western readers"; residual stylistic generalisation remains.
8. **"The risk the record leaves open…"** is authorial judgment, flagged, not sourced. It is now presented as a risk rather than a "more plausible" finding; a strict editor may cut it.
9. **Independent critic re-check.** The independent review (`reviews/critic-chen-jining.md`) is on r1; r2 applies R1–R12 but has not yet been re-checked by ec-critic. The human legal/copy review remains.

**Low / process:**
10. **Payload 13 open + 2 dormant cycles / 54 case gaps / 81 total.** Honest; `kernel_brief.md` is ~100 KB; `kernel_ledger.md` is the better dossier for the case gaps.
11. **Thread** has no source links inside posts; the essay carries them. If the platform allows, add a source link in a reply; keep within 280.
12. **`[ESSAY]` placeholder** must be replaced; no post before the URL resolves.
13. **Private-life allegations** about Huang/Jensen Huang are excluded; ensure the thread/essay never drift into them in replies.
14. **Source `status` vs claim status.** The packet carries source status and conflicts; the payload carries claim statuses (`verified`/`reported`/`alleged`/`unknown`) and notes. Schema 0.2's `reported` closes most of the r1 gap; the packet's source-level statuses still need cross-reading.

## 9. Sign-off

**Recommendation (r2): independent re-check, then publish after the release checklist.** The essay is within length, source-linked, and disciplined about the Unknown; the payload is schema-valid on 0.2.0 and **clean (0 hard, 0 soft, 81 gaps: 27 static + 54 case)**; the voice is distinct and the byline is correct; no guilt or motive is asserted. Required before posting: (1) ec-critic re-check of r2; (2) replace `[ESSAY]`; (3) re-run the hash/count check; (4) insert the Substack URL and confirm the deck; (5) human legal/copy review of the Huang and Shuoyao passages; (6) if possible, read the WSJ original or keep the hedge; (7) recompute `verify_result.json` if the payload changes. None requires rethinking the argument.

**What would make me fail the piece:** an unlabelled assertion that the inquiry is "really" about Nvidia or the succession; naming Huang as a spy or repeating private-life allegations; using "purge" as the essay's own description; claiming the kernel proves anything; or publishing before the Songjiang/WSJ/Huang checks. None is present in the current draft.

---

## 10. r2 addendum — response to the independent critic (task-15)

**Independent review:** `EC Kernel/reviews/critic-chen-jining.md` (ec-critic, task-14) signs off **REVISE** on r1 and lists B1–B10 / R1–R12. It supersedes the self-review above; this addendum records how r2 answers it. The r1 self-review sections are retained as history.

### R-status

| Item | Status | What changed |
|---|---|---|
| R1 (13 Nov / eleven days) | **Done** | Essay "On 13 November (reported 14 November)… eleven days"; timeline row; notes item 7; payload P9, H11/H31 f(1); S05/S57; brief; self-review. |
| R2 ($6.7bn) | **Done** | Essay "RMB45bn (about $6.7bn)"; footer note (~6.67 CNY/USD, Fed H.10); S61; C2; brief/notes. |
| R3 (Chen under investigation, not expelled/Politburo-removed) | **Done** | Essay: "Since 2025 it has expelled He… Zhang… Ma…; Chen's was the fourth such inquiry. He has not been expelled or formally removed from the Politburo; he was replaced as Shanghai party secretary." Payload C7; deck "removal of Chen Jining as Shanghai party secretary"; thread "replaced the head". |
| R4 (Huang) | **Done** | "former executive and controlling shareholder" (S60); MHA adverse finding + "not about espionage" (S58); Megaspeed denial (S59); canonical aa.com.tr URLs (S43/S44); S56/S60 titles neutralised; S45 note; MS9/P1/P4/essay/notes updated. |
| R5 (Songjiang) | **Done** | "A hearing listing reproduced by two outlets…"; "the listing, as reproduced, does not mention…"; original notice not retrieved; occurrence/substance/link Unknown; payload E03/P3 `status: "reported"`; thread "hearing listed (reported)". |
| R6 (causal/framing qualifiers) | **Done** | "On the EC reading — a hypothesis the record does not establish"; heading "The periphery as a possible sensor"; "Why might"; "whether that revision becomes durable learning is open"; "cannot yet publish"; "a securities review … is reported to have opened"; "face a suspended or delayed IPO window"; "remove one rung"; "has not said publicly why"; "stated mission"; "record does not show a fixed criterion". |
| R7 (attribution) | **Done** | Zhang "high-quality implementation"; Zhu "high-quality development" and "full support and full cooperation with Zhang's work"; "Much Western coverage"; "Many Western readers". |
| R8 (payload fidelity) | **Done on 0.2** | T1 official account / T7 truth-of-violations; PT1 says "consolidates the account, not the truth"; PM7 `selectorScope: "external"`; DY1/DY2 residual `distributed`; E01 convention; load-bearing step evidence (0 unsourced); MS7 → core; U14 + `CASE-MS-PERSPECTIVE`; H10 descent hypothesis; DY1 buyer/review separated; 13 open + 2 dormant. |
| R9/R10 (narrative consistency) | **Done (case); R9 done by ec-kernel 0.2.0** | Timeline: 13 days elapsed (14 inclusive); "visible arc, not a closed f-cycle"; notes heading "visibly in motion"; counts corrected; S20 2026-10-21; S04/S05/S11 official locators; 1988–1998 UK dates. Kernel README/EC_KERNEL/AUTHORS/STATUS positioning items were completed by ec-kernel in 0.2.0 (task-16); this case did not edit kernel docs. |
| R11 (thread) | **Done** | Labels on post 4; "In EC terms" posts 3/6/8; "a securities review is reported"; post 10 "CSRC review's outcome"; method note in publishing notes; all 10 ≤280; table verified. |
| R12 (human/legal) | **Done as release gate** | R12 checklist in README and essay footer; human legal/copy review still required before publication. |
| Brand | **Done** | Series = **The Plain Questions — EC Kernel Essays**; DO uses DO / EC uses EC; Kairos Vale = DO, Lin Suwen = EC; not DO/EC Commentary/Kairos (essay footer, author.md, README). |
| Glosses | **Done** | 21st Congress; five centres; Mo Su Space. |
| O9 (methods footer) | **Done** | Footer: EC Kernel 0.2.0 alpha, schema 0.2, payload + verify, 62 sources, corpus, "What the Duke Sees" as unpublished working note, note on figures, note on sources. |

### r2 verification and hashes

**Verify (kernel 0.2.0 / schema 0.2):** `Schema valid: True`; `Structural status: clean`; **0 hard errors; 0 soft warnings; 81 gaps (27 static + 54 case)**; 15 holons, 11 events, 1 closure, 1 descent, 108 mode steps (16 load-bearing, 0 unsourced), 13 open + 2 dormant cycles, 7 pin-mu, 4 De-Yi levels, 9 MS claims, 7 theories, 14 unknowns, 9 falsifiers, 62 sources. The r1 warnings are gone because schema 0.2 lets the claims be labelled honestly (`reported`, `selectorScope: external`, `distributed`, `dormant`), not because the checks were weakened.

**Final hashes** (recompute after any further edit):

| File | Bytes | SHA-256 |
|---|---|---|
| `essay.md` | 21,358 | `2746A2726843355F60FD46E909C462359D4B872369F921D29A80341E0949B6DB` |
| `payload.json` | 156,015 | `976155248988ADBEA9E62AA37FA67B6011EA8CF38860915EEB6C0A44C6A5EF42` |
| `verify_result.json` | 42,814 | `4CA977D5ED3033399D81D85BAD156CA0707E302D8146E4505ECDF05643FDACA6` |
| `thread.md` | 4,811 | `6F9B686377A39A970EE2B654F7358E1FADC19C04904122199B9B6EE1550881D7` |
| `sources.json` | 83,792 | `CEAA4FD5E35AF5918A9536D5AB915B81EBC32B7F0784DA3095C2C7292CFAE53C` |
| `notes.md` | 61,033 | `B3D35590EEE3DDD425E88FE155B587E801239F462330CEB5B23994EFDAC48C94` |
| `timeline.md` | 13,114 | `E3DBF55BE652FED2CD5C6737800FD0B3C4A0617C1302102334ED42B47BF4C657` |
| `brief.md` | 9,197 | `1580DA7C405A8B822B297693E107C4D852FD814A8CC852EBE9D4AC0FFC6C18FC` |
| `author.md` | 3,305 | `944E8BB5013B2C98DE78AB0B82E1994AA36D6C11CDC43ED4029C72F955CE2EB6` |
| `README.md` | 12,342 | `E322DE141E1B7C1533C889DDAD783BCC5B21BB5DEEB847128CD035FACACA1BE0` |
| `kernel-feedback.md` | 26,942 | `E992B20BC7B39DB163605CC6A7E528F791A7A25005DAB76B0986AC5713537FB4` |
| `EC Kernel/reports/chen-jining.md` | 21,358 | `2746A2726843355F60FD46E909C462359D4B872369F921D29A80341E0949B6DB` |

### Remaining open issues after r2

1. ec-critic re-check of r2 (the independent review is on r1).
2. WSJ original not read; the essay keeps "in reporting summarised elsewhere".
3. Songjiang original court notice not retrieved; the claim is `reported`, not `verified`.
4. Huang's US legal status may change; MHA/DOJ lines are as of 17 Dec.
5. R9 kernel-doc/positioning items — **resolved by ec-kernel 0.2.0 (task-16)**; no action left for the case.
6. Human legal/editorial review and `[ESSAY]` URL remain before publication.
7. Saved artifacts refreshed on 0.2.0 after ec-kernel's cosmetic `CASE-DEYI-DY1-RESIDUAL` punctuation fix; the saved verify matches a fresh run (0 hard, 0 soft, 81 gaps). Re-run the pipeline if the payload changes.
