# Independent critic review — Chen Jining v2 (r4)

**Reviewer:** independent critic and fact-checker (not the writer, researcher or payload analyst).  
**Cutoff applied:** 17 December 2026, Asia/Shanghai.  
**Verdict: PASS.**  
**Blocking count: 0** — 0 factual, 0 writing/process.

This PASS is a writing-gate and factual-discipline verdict. It is not the human legal/editorial review, which is still required for the passages listed in §9, and it is not publication approval. The thread's `[ESSAY]` placeholder is a gate review flag, not a failure.

---

## 1. Files and SHA-256 hashes reviewed

| File | SHA-256 | Note |
|---|---|---|
| `reports/ec-cases/chen-jining/brief.md` | `cdf33b293e13ebabca09d26525144d3bdc81bf37b2da38f915f8d3373d6b4ab2` | approved v2 brief, 195 lines |
| `reports/ec-cases/chen-jining/sources.json` | `ceaa4fd5e35af5918a9536d5ab915b81ebc32b7f0784da3095c2c7292cfae53c` | 62 sources |
| `reports/ec-cases/chen-jining/payload.json` | `976155248988adbea9e62aa37fa67b6011ea8cf38860915eeb6c0a44c6a5ef42` | schema 0.2 |
| `reports/ec-cases/chen-jining/verify_result.json` | `de12fde203bb6088f75415675af3f0d54807383ea8ead9377709156857941528` | Python oracle |
| `reports/ec-cases/chen-jining/lean_result.json` | `ca130cfdb0a51e347d9518745ea76b76298613270835baeecb32914df2030e73` | wrapper; `leanResultSha256` below |
| `reports/ec-cases/chen-jining/writer-run/writer-note.md` | `d433d0da6671c767b410fa32d959c5fe347fd7f339c4c631b73d0864b093a1c4` | all eight required sections |
| `reports/ec-cases/chen-jining/writer-run/essay.md` | `e72130462a1d2e11c1f63fceb200deb541414fdf26b16044dcc516a28a1b6289` | 2,240 words |
| `reports/ec-cases/chen-jining/writer-run/thread.md` | `6e6f4044a2f278cf1e16ad4b791135edf1b5dba8d7dd73eb4810f3564ee5dcd7` | 10 posts |
| `reports/ec-cases/chen-jining/writer-run/writing_checks.json` | `21dac825dfc74caabba860527a8b5ec65bc9a412a81ec9eb945bd8e85bed1fbf` | stored gate report |
| `scripts/writing_checks.py` | `4d39793ccc619b15255dfa245229ae701bdd0dc919bfe5e204faef2a3661dc20` | read only; gate re-run without `--out` |
| `reports/ec-cases/chen-jining/notes.md` | `b3d35590eee3ddd425e88fe155b587e801239f462330ceb5b23994efdac48c94` | checked against claims |
| `reports/ec-cases/chen-jining/timeline.md` | `e3dbf55be652fed2cd5c6737800fd0b3c4a0617c1302102334ed42b47bf4c657` | checked against dates |

`lean_result.json` embeds `leanResultSha256 = f254474b06390356e16537b57461adfaefd6ac94fd631e3c6403df4d8846c3f9`, which is exactly the hash the brief's header, appendix and approval line carry. The brief's appendix hashes for payload, source packet, verify result and Lean wrapper all match the files above. I did not open the pre-Lean drafts, the rejected v1, the superseded r3 review, or any other case.

---

## 2. Brief assessment

**No blocking issue in the brief.**

- **One thesis, not a menu.** The same one-sentence thesis appears at `brief.md` L11 and L137: the party centre is re-selecting Shanghai's growth model, rejecting the Chen variation against a discipline criterion, keeping the stated growth mission, and leaving the bill with firms, banks and the 2027 political field; the record shows the pattern without explaining it. There is no "Option 1", no candidate-thesis list, no second reading. Repeating the identical sentence in §9 is emphasis, not a menu.
- **Framework reading, not a fact catalogue.** The brief is organised by the EC reading: selector and criterion (§3), the 13-day episode nested in a longer cycle (§4, §7.2), the plural because-field (§5, §7.7), buyer of last resort and distributed residual (§6, §7.6), the self-audit paradox (§6), and emergent questions (§8). It explicitly holds the official formula apart from the truth of the violations (T1/T7, U01/U05) and the EC criterion reading apart from the official record. It also states the Lean limit plainly: only `nested_loop` + `pin_mu` are Lean-checked, and a clean structural result is not a finding of truth, motive, guilt or legitimacy.
- **Lean-verified structure is carried accurately.** My independent read of the payload agrees with the brief's counts: schema 0.2; 62 sources; 15 holons; 11 boundary events; 108 mode steps, 16 load-bearing, 0 unsourced; 1 descent; exactly one closure, `CL-H12-1` (H12, He Weidong, 17 Oct 2025, `f4_only`, residual unknown, learning null); 13 open + 2 dormant cycles (H35 Songjiang, H40 foreign analytical complex); 7 pin-mu; 4 De-Yi levels; 9 MS claims; 14 unknowns; 9 falsifiers; 81 open gaps (27 static + 54 case); Python clean, 0 hard / 0 soft; Lean structuralStatus clean, 0 hard / 0 soft, scope `nested_loop` + `pin_mu` only.
- **Buyer and residual.** `buyerOfLastResort.status = named`, holon H10, at all four De-Yi levels. DY1 `residualOwner.status = distributed` to H33, H32, H34, H31, H11; DY2 distributed to H33, H32, H31; DY3 named H33; DY4 named H34. The brief's §6 and table §7.6 state this correctly.
- **Residual density (non-blocking).** §7 still reads in places like a payload registry (mode-step counts, stability-gradient codes, a seven-row pin-mu table, De-Yi diagnostic codes). It is an annex to a thesis, not the brief's organising centre, and the writer correctly kept it out of the public body. It is no longer the 82 KB dossier or the three-reading menu. If the brief is revised again, the diagnostic shorthand could be trimmed.

**Precision note on the thesis phrase "against a discipline criterion".** This is the official stated criterion, not a proven decisive cause. The brief itself makes the distinction (U05; PM2's note: "The record does not say which criterion was decisive"; §3: the tilt is an EC reading). The essay keeps that distinction by writing "The official test is stated in a formula" and "None has been established as the trigger". The thesis is therefore defensible as approved. It would be wrong for any downstream editor to harden it into "the real reason was discipline".

---

## 3. Blocking items

**None.**

There are no unsupported load-bearing claims, no forbidden label upgrades, no false legal status, no structural overclaim, no banned framework jargon, no context leak, no AI-tick hard pattern, and no format failure. The non-blocking corrections in §4 should be made if the editor is touching the copy anyway; none changes the thesis, the evidence base or the verdict.

---

## 4. Non-blocking notes and recommended copy-edits

These are corrections of precision, not reasons to send the argument back.

1. **Thread post 4 — "The charge remains a formula."** Chen is under disciplinary review and supervisory investigation; he has not been charged with a crime, and the official notice uses "suspected serious violations of discipline and law". "Charge" is loose enough to be read as a formal charge. Post 2 quotes the official wording correctly and the essay says "the official test is stated in a formula", so this does not amount to a status upgrade, but change to "The stated ground remains a formula" or "The official wording remains a formula". The same loose usage appears in the brief at L130 ("PM2 records the formal charge") and should not be carried into public copy.
2. **Thread post 5 — "A Songjiang civil listing, reproduced by media, fell on 24 November."** "Fell on" can be read as saying the hearing took place. Post 6 explicitly carries occurrence as Unknown, so the thread as a whole is not in breach, but change to "was listed for 24 November" or "had a 24 November listing date".
3. **Essay L19 — first Reuters link for the "eight of ten" sentence.** "Reuters reported that Chen had been a strong contender for the Politburo Standing Committee, and that eight of Shanghai's ten most recent party secretaries had reached it" carries one link, to S15. S15 supports the contender clause and "eight former Shanghai party chiefs" over nearly four decades; the "eight of the ten most recent" formulation is S16's, which is linked later at L29. Point the first link at S16 or cite both S15 and S16 there. The claim itself is supported and correctly attributed to Reuters.
4. **Essay L31 — orphan falsifier.** "A case record showing wholly personal violations, unrelated to Shanghai's AI build-out and predating 2024–25, would weaken the claim that a peripheral development prompted the review." The essay never advances "a peripheral development prompted the review": it says the trigger is Unknown, E04 is unknown, and none of the six accounts is established. Reword to "would count against the reading that the timing reflects a peripheral trigger" and, if it is kept, make clear that this is a hypothesis under test, not a claim already made. It is a logical loose end, not an overclaim.
5. **Essay L33 — "in the same meeting that announces a discipline inquiry".** The 7 December meeting announced Zhang's appointment and its readout invoked the inquiry already announced on 24 November. It did not announce the inquiry. Change to "the same meeting whose readout pairs the mission with the inquiry" or "the same meeting that restates the discipline case". This is the only place where the compression could momentarily misdate the announcement.
6. **Essay L15 — "Shanghai Shuoyao was named as the borrower".** The packet's wording is that Shuoyao "offered"/"used" the GB300 rack as collateral for the RMB96m loan (S18, S19; S56 calls it "Shuoyao's ... loan"). "Borrower" is a fair inference but is one step beyond the recorded wording. "Shanghai Shuoyao pledged the rack as collateral" is safer.
7. **Essay L11 — grammar and timeframe.** "The fund said parts of the reporting "does not match the actual situation"" has a number mismatch (parts ... do not match), and the quotation is an English translation. Say "do not match" or paraphrase as the fund's objection that parts of the reporting did not match the facts. "By the end of April" should be "by the end of April 2026". At L13, "named the date by which it would choose a new leadership" is better as "named the timeframe": the plenum fixed the second half of 2027, not a date.
8. **Thread post 7 — completeness on Singapore.** The post carries MHA's insufficiency finding, the adverse "knowingly inaccurate" finding, the stern warning, the re-entry bar, "No espionage inquiry" and the unproven US probe. It omits the primary release's statement that investigations into Megaspeed and six others continue (S58; the essay carries it at L17). If characters permit, add that; post 7 is already at 278/280, so this would require trimming.
9. **Style — attribution density.** "Reported" (in various forms) occurs 38 times in 2,240 words. Much of that is required labelling, but three consecutive evidence paragraphs (L15 chip file, L17 Huang, L19 other accounts) run 555 words in recital mode. The argument frames them well and each ends in an analytical claim, so this does not make the essay a dossier summary. Still, the reader feels the sourcing more than the voice in those pages. Trimming some legal-detail recital and replacing it with plain assertion plus one label would sharpen the piece.
10. **Style — editorial asides.** "Alice Huang is part of this file, and her legal position must be stated precisely" (L17) is the writer thinking aloud about an obligation. Replace it with a direct factual sentence, e.g. "Her legal position is narrower than the labels." "Known here through secondary summaries" (L19) is defensible transparency, not gate-level process talk, but it is still slightly meta. "Six accounts, then:" and the "One treats... Another reads... A third... The fourth..." run (L19–L21) is a survey cadence; it is acceptable because each account is attributed and then evaluated against the trigger question.
11. **Packet label consistency (no action needed in the essay).** `sources.json` gives S43 `status: "reported"` but its `notes` say "treat as reported_unverified". The essay and thread use "reported-unverified" for that account. That is a more cautious label, not an upgrade. The packet's status field and note should be reconciled the next time sources are edited.
12. **Character headroom.** Re-check the thread after any edit: post 1 is 277 chars, post 5 276, post 6 278, post 7 278. The opening has no link. Only post 10 carries `[ESSAY]`, estimated at 256 chars with the placeholder counted as a t.co link.

---

## 5. Argument test

**The essay's thesis in one sentence:** The party centre is choosing Shanghai's growth model again — rejecting Chen Jining, the leader it had selected for that model, against a discipline criterion while keeping the growth mission and leaving the bill with the AI firms, the banks and the 2027 political field — and the record shows that pattern without explaining it.

**Three middle-paragraph moves that advance the thesis:**

1. **The same selector, two tests (L9–L11).** The career and the 29 April 2025 Mo Su Space visit establish Chen as the scientist-administrator chosen to run the AI-growth variation; the official "suspected serious violations" formula and the reported listing suspensions, CSRC review and fund dispute then show the same centre applying a discipline test to the man while the growth side is itself under scrutiny. This is the evidentiary spine of "re-selecting, not losing control": the centre made both choices. The essay explicitly marks the earlier criterion as inferred and the review as reported.
2. **The plural field and the empty official answer (L15–L21).** The chip file is laid out as the most concrete rival account, including its unproven edges (Songjiang occurrence and link Unknown, Huang not charged, MHA's two findings, Megaspeed and the fund disputing parts of the reporting); four more accounts are then given and labelled. The conclusion is not "officials did X and the record is unclear"; it is that the official formula fixes the event and leaves the explanation empty, and that the record does not license any single-cause reading. This advances the second half of the thesis — the pattern is visible, the reason is not — and disposes of the opponents named in the brief.
3. **Buyer, self-audit, bill (L23–L29).** The essay explains why the conflict could not be settled at firm, bank or city level, names the centre as the buyer of last resort in plain words, shows that the same self-auditing party centre produces both the capacity to investigate a Politburo member and the opacity about grounds, and then traces the unmeasured bill to listed firms, bank collateral, the AI funds and the 2027 pipeline. This turns "leaving the bill with..." from a slogan into the who-pays section and keeps closure of the personnel question separate from closure of the account.

The chronology (L7, L13) is subordinate to those moves, not a substitute for them. The essay never claims that the H10 cycle closed, that the centre learned, that discipline-first has been proven to govern the 2027 line-up, that Zhang's dual role is permanent, or that the inquiry caused any loss. It closes with the personnel post filled and the reason for the inquiry open.

---

## 6. Fact-check table

Labels are those in `sources.json` (official includes official/state media; legal_primary is the US Federal Register document; analysis is attributed interpretation; reported_unverified is WSJ-via-secondary). "ok" means supported at the stated label with the stated attribution; where a small wording risk exists it is noted in the verdict cell and in §4.

| # | Claim / quote | Source(s) | Label | Verdict |
|---|---|---|---|---|
| 1 | 7 Dec 2026 citywide leading-cadres meeting; Shi Taifeng announced the Central Committee decision; Zhang Guoqing, Vice-Premier and Politburo member, concurrently Shanghai party secretary, keeping national posts; Zhu Zhongming mayor | S09, S10, S11, S36 | official / analysis for "keeps posts" | ok |
| 2 | Zhang: "five centres" as the mission entrusted by the Central Committee; "high-quality implementation"; cited the Fifth Plenum self-governance Decision; inquiry shows "no restricted zones, full coverage, zero tolerance"; Zhu: "full support and full cooperation", "high-quality development" | S11 | official | ok — all quotations and the Zhang/Zhu attribution match S11 |
| 3 | 24 Nov, 19:30 Xinhua; Chen Politburo member and Shanghai party secretary; CCDI disciplinary review and NSC supervisory investigation for "suspected serious violations of discipline and law"; no details | S01 | official | ok |
| 4 | Same evening Shanghai party standing committee met in expanded session and unanimously pledged support | S03 | official | ok |
| 5 | 13 Nov Chen chaired standing committee meeting deploying election of delegates to the 21st Party Congress, reported 14 Nov; Congress due second half of 2027 | S05, S57, S12 | official (meeting date/report date) | ok |
| 6 | 16 Nov Chen spoke at citywide anti-corruption rectification meeting held "around the people" | S04 | official | ok |
| 7 | 19 Nov inspection of COSCO Shipping's AI applications was his last publicly reported official outing | S31 | reported | ok |
| 8 | 13 days after the announcement he was replaced as party secretary; no expulsion from the party or formal removal from the Politburo was announced | S01, S09, S11; C7 | official | ok |
| 9 | Chen born Feb 1964; Tsinghua president from Jan 2012; led environmental protection ministry from 2015; Beijing acting mayor May 2017, mayor Jan 2018; Shanghai party secretary Oct 2022 | S06 | official | ok |
| 10 | 29 Apr 2025 Xi visited Mo Su Space, a large-model innovation community in Xuhui, with Chen; more than 100 companies there | S08 | official | ok |
| 11 | Criteria behind the earlier choice inferred as competence, delivery, reliability | PM1 / payload; no official source | inference (stated as inference) | ok — essay says "have to be inferred" |
| 12 | 4 Dec Reuters: StepFun and Infinigence halted Hong Kong listing plans shortly after 24 Nov | S26 (Dealroom summary of Reuters) | reported | ok |
| 13 | TechOrange, summarising Reuters and WSJ: CSRC reviewing Chen-linked tech investments including Future Industries Fund, RMB15bn state vehicle; approved RMB5.3bn (~$790m) by end-April; fund says parts of reporting "does not match the actual situation" | S25, S32, S26 | reported | ok — see §4.7 for grammar/timeframe |
| 14 | Fifth Plenum met 26–29 Oct 2026; adopted resolution on full and rigorous self-governance; 21st National Congress fixed for second half of 2027 | S12 | official | ok |
| 15 | 23 Nov BIS placed seven entities in Malaysia, Singapore, Thailand on the Entity List, including Megaspeed International and Apex Enterprise Solutions, over diversion risk; effective that day | S23 | legal_primary | ok |
| 16 | Bloomberg, 27 Nov: filings show a GB300 NVL72 rack at the Yangtze River Delta Project pledged as collateral for a RMB96m (~$14m) loan from Shanghai Innovation Bank; Shuoyao linked as borrower | S18, S19, S56 | reported | ok — "borrower" is slightly stronger than packet wording; see §4.6 |
| 17 | Hearing listing reproduced by two outlets: Gao v Shanghai Shuoyao Technology, pre-contractual liability, listed for 24 Nov, Songjiang District People's Court | S20, S54 | reported | ok |
| 18 | Original notice not retrieved; listing mentions neither Nvidia, Megaspeed nor Chen; hearing occurrence, case substance and any wider link Unknown; ABC's wider link is inference, not a court finding | S20, S17; U03 | reported / Unknown | Unknown-ok |
| 19 | Shuoyao says it is a Megaspeed service provider on ordinary commercial terms; Megaspeed rejects the reported supply-chain claims | S53, S59 | reported (company statements) | ok |
| 20 | Corporate records reported by RCI/CBC: Huang is Megaspeed's former executive and controlling shareholder; not "founder" | S60, S42 | reported | ok |
| 21 | A reported-unverified account based on unnamed sources says Huang has not been charged with any crime and US authorities are examining possible foreign-agent links; allegations unproven | S43 | reported in status field; notes say treat as reported_unverified | ok — essay's label is more cautious; not an upgrade |
| 22 | Singapore MHA: insufficient evidence to establish offences relating to possible inaccurate declarations; assessed she knowingly provided inaccurate information to police to downplay her role; stern warning and re-entry bar; not investigated for espionage; investigation into Megaspeed and six others continues | S58 | official | ok |
| 23 | Megaspeed says she left on 30 August 2025 | S59 | reported (company statement) | ok |
| 24 | Growth-model account; ABC reported Chen promised "green channels" and a future-industries fund | S17 | reported | ok — essay deliberately does not repeat ABC's inconsistent dollar figures or its "founder" label |
| 25 | Reuters: Chen was a strong contender for the Politburo Standing Committee; eight of Shanghai's ten most recent party secretaries had reached it | S15 (contender), S16 (8 of 10) | reported | ok — claim supported; first inline link is imprecise, see §4.3 |
| 26 | NCCU roundtable canvassed succession fear, factional competition and chip procurement among the hypotheses without settling them | S28 | analysis | ok |
| 27 | BBC Chinese framed the "Tsinghua system"; the same roundtable noted counter-evidence that more Peking University alumni were promoted under Chen Xi | S29, S28 | reported / analysis | ok |
| 28 | WSJ via secondary summaries only: Xi Jinping's frustration with Shanghai's AI development helped bring Chen down; AI executives summoned; reported-unverified, unconfirmed by officials | S24, S25 | reported_unverified / reported | ok — caveats carried |
| 29 | Six accounts: official discipline, chips/Megaspeed, growth-model risk, succession/faction, Tsinghua network, reported top-leader frustration; none established as trigger; no official document links inquiry to Nvidia, Megaspeed, Shuoyao loan, AI funds or succession | S01, S24; T1–T6; U02, U05 | official / reported / alleged / Unknown | Unknown-ok |
| 30 | "The discipline formula is verified as the official formulation and empty as an answer"; chip account has documents and no official tie; the rest range from analysis to allegation to unnamed-source reporting | S01, S17, S24, S25, S28 | official / reported / alleged / analysis | ok |
| 31 | Buyer of last resort: centre closed the personnel question, kept the mission, did not settle explanation; disagreement moved to balance sheets | payload `deYi` DY1–DY4, `fCycle` H10; brief §6 | EC reading / analysis | ok — H10 named buyer at all four levels; no claim of H10 cycle closure |
| 32 | Auditor sits inside the institution it audits; CCDI/NSC are arms of the same centre; capacity to investigate and "no restricted zones" alongside opacity; silence neither a cover-up nor an account | brief §6; payload structure H12 child of H10 | EC reading / analysis | ok — explicitly framed "On this reading" |
| 33 | Bill: StepFun/Infinigence halted listing plans putting investors' timetables at risk; Zaobao scholar warning of risk aversion in government-backed AI and "deep freeze" in private AI; Future Industries Fund approved RMB5.3bn by end-April, review reported, fund disputes parts; separate RMB22.5bn AI mother fund launched July 2024; bank loan against a single GB300 rack; no public data on write-downs/losses/costs; figures Unknown; no funded absorption scheme shown | S26, S37, S25, S33, S18; U08, U09, U12 | reported / analysis / Unknown | ok |
| 34 | Reuters: eight of Shanghai's ten most recent party secretaries joined the Politburo Standing Committee; post was a springboard; after 24 Nov the route carries new risk; 2027 field faces related uncertainty; Carnegie's Damien Ma argued politics of discipline would define the 2027 campaign season; candidates cannot know the standard | S16, S27; U06 | reported / analysis | ok |
| 35 | Falsifiers: 1960s-born technocrat lineup with no discipline vetting/age limit; StepFun/Infinigence listings by mid-2027 with approval, no Chen-linked review, fund deployment at trend; Shanghai settling alone; permanent secretary within weeks or Zhang moved before Congress; official briefing tying violations to AI/chips/funds/Nvidia; case record showing wholly personal predating violations | brief F1–F9, payload falsifiers | analysis / test conditions | ok — the last clause targets a hypothesis the essay does not assert; see §4.4 |
| 36 | Closing: "the same meeting that announces a discipline inquiry"; mission stays, leader rejected, reason unpublished; bill unmeasured; case report, regulator statement, exchange filings, bank figures or 2027 line-up could change the account | S11, S01; U01, U04, U06, U08, U10 | official / Unknown | ok — "announces" is compressed; see §4.5 |

**Thread fact-check.** The 10 posts reproduce the essay's labels and carry the key Unknowns (post 6: Songjiang occurrence/substance/wider link; post 9: whether the 2027 discipline axis governs the PSC line-up). No unsupported numbers or quotes were found. The wording points in §4.1–§4.2 and §4.8 are the only thread corrections I would make. Post 4's "Xi Jinping's reported frustration" is labelled as a reported reading among others, consistent with S24's reported-unverified status and the following sentence "Reported, alleged or unverified"; it must stay that way.

**Labels — no upgrade found.** The essay calls the CSRC review reported and carries the fund's objection; the IPO halt is reported; the WSJ account is reported-unverified via secondary summaries; the chip links are reported with no official tie; Songjiang occurrence/substance/wider link are Unknown; Huang's US foreign-agent material is reported-unverified/unproven and she is not charged; MHA's two findings are both carried; the Entity List action is legal record and is not tied to Chen; the inquiry is not treated as a finding of guilt; "purge" is not used as a neutral description. The one place a label could look inconsistent is S43's status field versus its note (§4.11); the essay chose the stricter label.

---

## 7. AI-tick audit

**Mechanical gate:** 0 failures, 1 review flag only (`FORMAT_THREAD_PLACEHOLDER`). No `FORMAT_AI_CADENCE`, `FORMAT_ANTITHETICAL` or `FORMAT_SCAFFOLD` flags.

**Manual read:** the prose no longer has the v1 tics.

- **Antithetical templates:** none of "not X but Y", "This is not a verdict; it is a summary", "It is not A. It is B.", "the question is not X; the question is Y", "was never the problem. The problem was". The negations that remain are doing work: "it does not explain it" (thesis), "not a court finding" (legal), "has not been charged" (legal status), "neither establishes a cover-up nor supplies an account". They are not cadence.
- **Stock scaffolding:** none of "the dramatic rival", "the quieter rival/temptation", "contains the episode in miniature", "the overlap of dates is why", "the record can answer a narrower set of questions", "a boundary to be named", "not a riddle to be solved". "The most concrete rival reading runs through chips" (L15) is the one "rival" construction; it is a functional transition to the strongest alternative, not repeated scaffolding. "Six accounts, then:" is an enumerative signpost.
- **Stock AI vocabulary:** zero hits for delve, tapestry, landscape, pivotal, moreover, furthermore, at its core, ultimately, crucially, significantly, navigate, unpack, underscores, testament, seamless, transformative, not just, more than just, in conclusion, it is worth noting. No em dashes; no stacked rhetorical questions; no fake intimacy; no purple prose.
- **Over-hedging:** the essay labels reports and Unknowns persistently (38 "reported" forms in 2,240 words), but it does not repeat "this is not a finding of guilt" or "not proof of" in every paragraph. The labels are attached to discrete claims rather than used as a blanket disclaimer, and the argumentative paragraphs (L23, L25, L29, L33) assert directly. The attribution density is a style drag in L15–L19, not an AI tick.
- **Reads like a model summarizing a dossier?** No. It reads like a reported analytical essay. The difference from the rejected v1 is the sustained argumentative thread: the opening official readout is returned to at the end; each evidence block is tied to re-selection, the empty official answer, or the bill; the buyer/self-audit paragraph is an argued interpretation, not a summary. The recital stretches in L15–L19 are real and are the first thing I would cut in a later polish, but they do not make the piece a summary.
- **Residual style nits (non-blocking):** "Alice Huang is part of this file, and her legal position must be stated precisely" is an editorial aside; "Two claims were legitimate and in tension" makes the reader infer which two (growth and discipline) for one sentence. Neither is an AI-tick failure.

**AI-tick verdict: pass.**

---

## 8. Reader test

A reader who has never heard of the framework can retell it: a Politburo member and Shanghai party secretary who had been promoted as a scientist-administrator and stood beside Xi at the AI hub is put under investigation for unspecified "serious violations"; thirteen days later a vice-premier takes the Shanghai post but keeps the mission of AI growth; the centre is therefore changing who carries the growth model and on what terms, not losing control; the official formula states no facts, six competing explanations circulate (discipline, chips, growth-model risk, succession/faction, Tsinghua network, reported leader frustration), and no official document links the inquiry to any of them; the same centre is the only body that can settle the contradiction and is also the auditor of its own decision, which explains both its capacity to act and its silence; the cost lands on AI firms and investors, banks exposed through server-rack collateral, state funds, Shanghai's political pipeline and the 2027 field; the bill is real, unmeasured; the reason remains Unknown. That matches the thesis.

The reader can name the Unknowns: the conduct alleged, the actual trigger, any official link to Nvidia/Megaspeed/Shuoyao/AI funds/succession, the Songjiang hearing's occurrence and substance, the CSRC review and listing outcomes, the size of the losses, Zhang's durability, and whether discipline-first actually governs the 2027 line-up. The only jargon risk is "buyer of last resort", used once and glossed immediately as "the actor able to close a contradiction and let others carry the cost". "Selector" appears twice, in ordinary language, and the institution is named. No framework term, Laozi name-drop, internal ID, prior case, internal file or process talk appears. The reader can also follow the thread on its own: its deck states the re-selection, its middle keeps the labels, and its closing carries the falsifiers and the Unknown.

One small comprehension note: L25 ("The auditor sits inside the institution it audits") is the most abstract paragraph. It is parseable and correctly bounded by "On this reading", but a reader may need a second pass to connect "self-audit" to the earlier fact that the CCDI/NSC sits under the same party centre. That is an editorial polish point, not a failing of the reader test.

---

## 9. Legal/editorial flags for the human gate

A critic's PASS is not the legal review. The following sentences should be read by a human legal/editorial reviewer against the sources and the cutoff before publication. Sentence numbers below are my reading of `writer-run/essay.md` line by line (the file has one long paragraph per line); quoted openings identify the exact sentence.

**Essay**

- **L7:** the 19:30 announcement sentence ("Chen Jining, Politburo member and Shanghai party secretary, was under disciplinary review ..."); "It gave no details."; the same-evening standing committee pledge sentence; the 19 November "last publicly reported official outing" sentence (reported); the "Thirteen days after the announcement ... no expulsion from the party or formal removal from the Politburo was announced" sentence.
- **L11:** "The growth side was also coming under scrutiny."; the 4 December Reuters listing-halt sentence; the TechOrange CSRC-review / Future Industries Fund sentence; the RMB5.3bn approval sentence; the fund's "does not match the actual situation" sentence; "The review is reported."; "The fund's objection stands on the record."
- **L15:** the BIS Entity List sentence ("On 23 November ... seven entities ... Megaspeed International and Apex ..."); the Bloomberg GB300 rack / RMB96m loan / Shuoyao borrower sentence; the Songjiang hearing-listing sentence; the "original notice was not retrieved" sentence; the "Whether the hearing occurred ... Unknown" sentence; the ABC inference sentence; the Shuoyao statement / Megaspeed denial sentence.
- **L17:** all six sentences, from "Alice Huang is part of this file..." through "Megaspeed says she left on 30 August 2025..." — the RCI/CBC former executive and controlling shareholder point; the reported-unverified unnamed-source "not charged" / US foreign-agent sentence; both MHA findings; the continuing investigation into Megaspeed and six others; the 30 August 2025 departure.
- **L19:** the "four more accounts" introductory sentence; the ABC green channels / future-industries fund sentence; "Another reads it as succession politics or faction."; the Reuters PSC-contender / eight-of-ten sentence; the NCCU roundtable sentence; the "Tsinghua system" / BBC / Peking University counter-evidence sentence; the WSJ frustration and AI-executive-summoning sentence; the "reported-unverified, unconfirmed by officials ... secondary summaries" sentence.
- **L21:** the six-accounts summary sentence; "Each is a live explanation."; "None has been established as the trigger."; "The inquiry notice says what the inquiry is for..."; the "No official document links..." sentence; "The official record is confident about the event and silent where the edge of the system is loudest."; "That asymmetry produces the mystery."; the "verified as the official formulation and empty as an answer" sentence; "A reader can hold all of them as live explanations without choosing one as fact."
- **L25:** the "double result" sentence (capacity to investigate a Politburo member and "no restricted zones", alongside opacity); "On this reading, official silence takes the form self-audit gives it."; "It neither establishes a cover-up nor supplies an account."
- **L27:** the "bill is reported, structural and unmeasured" sentence; the StepFun/Infinigence listing-halt sentence; the Zaobao scholar / risk-aversion / "deep freeze" sentence; the Future Industries Fund review and dispute sentence; the RMB22.5bn AI mother fund sentence; the Shanghai Innovation Bank collateral sentence; "No public data yet show write-downs, delayed-loan losses or the cost of the IPO suspensions."; "Those figures are Unknown."; "Nor does the record show a funded scheme for absorbing them."
- **L29:** the Reuters eight-of-ten / springboard sentence; "After 24 November that route carries new risk..."; "The 2027 field faces a related uncertainty."; the Carnegie / Damien Ma "politics of discipline" sentence; "Candidates cannot know with certainty what standard they will be measured against."; "That uncertainty is a cost carried by people who must build careers under it."
- **L31:** each falsifier sentence, especially the StepFun/Infinigence listing test, the "official briefing tying the alleged violations to AI, chips, the funds or Nvidia" test, and the "case record showing wholly personal violations" test. These are hypotheticals, not assertions, but they name firms and alleged conduct and should be checked as such.
- **L33:** the "same meeting that announces a discipline inquiry" sentence (correct the compression); "The record shows the centre rejecting a leader it had chosen, keeping the mission he served and publishing no reason for the rejection."; the "bill no official figure has measured" sentence; the "case report, regulator's statement, exchange filings, bank figures or 2027 line-up" sentence; the closing "the reason for the inquiry remains open" sentence.
- **Also editorial:** L3 official quotations/translations ("five centres", "high-quality implementation", "no restricted zones, full coverage, zero tolerance", "full support and full cooperation", "high-quality development") should be checked for exact wording against S11; L5, L23 and the final paragraph are the thesis paragraphs requiring normal editorial sign-off, not additional legal flags.

**Thread**

- **Post 1:** "In one official readout he backed the 'five centres' growth mission and said the inquiry into Chen Jining showed 'zero tolerance'."; "The centre is choosing its Shanghai model again."
- **Post 2:** "On 24 November 2026 it announced he was under investigation for 'suspected serious violations of discipline and law'."; "It gave no details."
- **Post 3:** "On 7 December the Central Committee replaced Chen with Zhang, who keeps his national posts."; "The centre closed the personnel question in 13 days."; "It left the explanation open."
- **Post 4:** all sentences — "The charge remains a formula." (correct to "stated ground"); the list of six live readings including "Xi Jinping's reported frustration"; "Reported, alleged or unverified; none is established as the trigger."
- **Post 5:** all sentences — Entity List; "Bloomberg reported a GB300 rack pledged for a RMB96m loan..."; "A Songjiang civil listing ... fell on 24 November" (correct to "was listed for"); "No official tie to Chen."
- **Post 6:** all sentences — Songjiang occurrence/substance/wider link Unknown; listing names no Nvidia/Megaspeed/Chen; ABC inference; Huang "not charged"; Megaspeed denial.
- **Post 7:** all sentences — MHA insufficiency finding and the knowingly inaccurate information finding; stern warning and re-entry bar; "No espionage inquiry."; "A reported-unverified US foreign-agent probe is unproven."
- **Post 8:** all sentences — listing halts, reported risk aversion, reported securities-regulator review and fund dispute; "The growth mission stayed."
- **Post 9:** all sentences — no official account links the inquiry to AI/chips/funds/succession; the discipline-for-2027 reading to test; whether it governs the Standing Committee line-up is Unknown.
- **Post 10:** all sentences — the closing readout claim; the case-report/regulator-denial/prompt-listing falsifier; `[ESSAY]` placeholder (replace only after publication).

Special attention: Huang, Shuoyao/Songjiang and Megaspeed (L15–L17 and posts 5–7); the WSJ "Xi frustration" material (L19 and post 4); the CSRC review/IPO suspensions/Future Industries Fund dispute (L11, L27 and post 8); the BIS action (L15 and post 5); and the "not expelled / not formally removed" status of Chen (L7 and post 3). No office, charge, conviction or guilt is asserted, and no official link between the inquiry and AI/Nvidia/CSRC/IPOs/succession is asserted.

---

## 10. Gate result

**Re-run:** read-only, from `D:\2027Vault\DO Kernel`, with the stored `writing_checks.json` left untouched (no `--out`).

```
python scripts\writing_checks.py ^
  --writer-note reports\ec-cases\chen-jining\writer-run\writer-note.md ^
  --essay reports\ec-cases\chen-jining\writer-run\essay.md ^
  --thread reports\ec-cases\chen-jining\writer-run\thread.md ^
  --brief reports\ec-cases\chen-jining\brief.md ^
  --sources reports\ec-cases\chen-jining\sources.json ^
  --writer writers\lin-suwen.md
```

**Exit code: 0. `passed: true`. Failures: 0. Review flags: 1.**

- `FORMAT_THREAD_PLACEHOLDER`: `[ESSAY]` is present. It appears only in post 10. It is replaced only after publication; before then it is a review flag, not a pass item.
- `essay_words`: 2,240 (within 1,800–2,400); one H1 title; continuous prose; no headings, lists, tables or footnotes in the body.
- `essay_urls`: 34 unique URLs; all are in `sources.json` or the brief allowlist; no `EVIDENCE_URL_NOT_IN_PACKET`.
- `essay_banned_terms`: none; `essay_cjk_terms`: none; no context, process or internal-ID failures; no `FORMAT_AI_CADENCE`, `FORMAT_ANTITHETICAL` or `FORMAT_SCAFFOLD` flags; `essay_long_sentences`: 0.
- Thread: 10 posts; estimated character counts including a 23-character t.co allowance: 277, 260, 244, 246, 276, 278, 278, 272, 228, 256; all ≤ 280. No opening link. `[ESSAY]` only in post 10. No banned terms in any post.
- Writer note: all eight required sections present; thesis is one sentence, not a question, and restates the brief thesis (the gate records a large substantive overlap with the brief's thesis words).
- The stored `writing_checks.json` reports the same result (passed true, failureCount 0, reviewFlagCount 1, essay_words 2240, essay_urls 34, thread_posts 10) and has the hash shown in §1. The brief carries the exact `Brief status: READY FOR WRITER` line and the Lean result reference.

**Final:** PASS; blocking count 0. The essay is an argument, not a chronology; the brief is a thesis-driven framework reading with the Lean-verified structure; the remaining items are precision copy-edits and the required human legal/editorial review.

---

## Post-copyedit addendum (17 December 2026)

Re-read after the writer applied the non-blocking precision/copy edits to the essay and thread. **Verdict remains PASS. Blocking count remains 0** (0 factual, 0 writing/process). No new blocking issue was found.

**New SHA-256 hashes (these supersede §1 for the three changed files):**

| File | SHA-256 |
|---|---|
| `reports/ec-cases/chen-jining/writer-run/essay.md` | `a40bf1709dd6d5c2d52ec1d42ba2b81333b50ea9ca372d048a3fe11954f48e2c` |
| `reports/ec-cases/chen-jining/writer-run/thread.md` | `52e8ec736d36350202b28c159cd32a9ac726b44b8ae488eee39de51fc0479d01` |
| `reports/ec-cases/chen-jining/writer-run/writing_checks.json` | `eafaf55a15d48a937c3a2adab1d3bf17ab86087f755f23f5e7c5419ee4351329` |

Unchanged since §1: brief `cdf33b293e13ebabca09d26525144d3bdc81bf37b2da38f915f8d3373d6b4ab2`; sources `ceaa4fd5e35af5918a9536d5ab915b81ebc32b7f0784da3095c2c7292cfae53c`; payload `976155248988adbea9e62aa37fa67b6011ea8cf38860915eeb6c0a44c6a5ef42`; Lean wrapper `ca130cfdb0a51e347d9518745ea76b76298613270835baeecb32914df2030e73`; verify result `de12fde203bb6088f75415675af3f0d54807383ea8ead9377709156857941528`; writer-note `d433d0da6671c767b410fa32d959c5fe347fd7f339c4c631b73d0864b093a1c4`. (The pre-addendum review file hashed `f0b9a8eedd32299ac0207223cc1ddf04ec4ba33a3db2052094e07c865ea97a13`; appending this addendum changes the review file's own hash.)

**Edits verified against the packet**

- **Essay L11:** "The same reporting put the fund's approved investments at RMB5.3bn (about $790m) as of the end of April." Still reported (S25); no label change. The number agreement in "parts of the reporting 'does not match...'" remains, as does "named the date" at L13; both were non-blocking and remain so.
- **Essay L15:** "Shanghai Shuoyao offered the rack as collateral for a RMB96m (about $14m) loan from Shanghai Innovation Bank." This now tracks S18's wording; the unsupported-added "borrower" is gone. No new assertion.
- **Essay L19:** The Reuters sentence is now two sentences, each with its own link: S15 for "strong contender for the Politburo Standing Committee", S16 for "eight of Shanghai's ten most recent party secretaries had reached it". The S16 figure is correctly sourced at first use and again at L29. Fixed.
- **Essay L31:** The orphaned "peripheral development prompted the review" test is gone. The new first test — a central decision restoring Chen's network or a 2027 line-up including him — matches payload falsifier 7, the sources register and the writer-note. The new second test — "a record showing the centre acted only on Shanghai's own request would weaken the claim that the party centre is the buyer of last resort" — is **not** payload F5's test, which is that "the Shanghai party committee or municipal government resolved the contradiction locally without central intervention." A local request followed by a central decision would not by itself unseat the centre as the buyer; if the sentence is touched again, restore the payload's local-resolution wording. This is a non-blocking weakness in one of several falsifiers, not a contradiction of the thesis and not a new blocking item.
- **Essay L33:** "the same meeting that sets it beside discipline language from an inquiry announced on 24 November" is now accurate: the 7 December meeting invoked the inquiry already announced on 24 November. Fixed.
- **Thread post 4:** "The stated ground remains a formula." Fixed; Chen remains described as under investigation, not charged.
- **Thread post 5:** "A Songjiang civil listing, reproduced by media, was listed for 24 November." The occurrence ambiguity is gone, consistent with post 6's Unknown. The doubled "listing ... was listed" is redundant copy, not a defect of fact; if space allows, "a Songjiang civil hearing, reproduced by media, was listed for 24 November" would read better. "The chip file is real." replaced "concrete" to stay within the limit; in context it is immediately followed by "Bloomberg reported" and "No official tie to Chen", so I read it as saying the documented file exists, not that a Chen link is established. No label upgrade.
- **Unchanged and still non-blocking:** thread post 7 remains at 278 characters and still omits the continuing Singapore investigation into Megaspeed and six others; the style observations in §4.9–§4.10 remain available to the human editor. The legal/editorial flags in §9 apply to the revised sentences; the edits refine wording and do not remove any sensitive passage.

**Re-check:** No thesis, title or structure change. Essay 2,269 words; 16 body paragraphs; one H1 title; 34 in-packet URLs. Thread 10 posts; estimated lengths 277, 260, 244, 253, 279, 278, 278, 272, 228, 256; all ≤ 280; no opening link; `[ESSAY]` only in post 10. I re-ran `scripts/writing_checks.py` read-only: **exit 0, passed true, 0 failures, 1 review flag (`FORMAT_THREAD_PLACEHOLDER`)**; no banned terms, no CJK terms, no long sentences, no AI-cadence/antithetical/scaffold flags. The stored gate report matches (hash above; essay_words 2,269; essay_urls 34; thread_posts 10). The AI-tick audit in §7 still holds. Human legal/editorial review is still required.

**Addendum verdict: PASS; blocking count 0.**

---

## Post-style addendum (17 December 2026) — Sacred Ledger quotation rule

Re-read the revised essay against the updated `writers/sanity-checks.md` §"De and money: quote the metaphor" (SHA-256 `badbf92d9a09a99792975ec6e93b648d5f26d1952bedf768790d5c81f2b49d4e`), `writers/lin-suwen.md` (`de047c10d4c458bc68a04e4a45a39692d2d4836107824e706cac32fdc46c252b`), `writers/prompts/ec-critic.md` (`e7b4582eb13eb826349c650c328741d4d1db4f7148f566ec9e0251458d8210ca`) and the updated `scripts/writing_checks.py` (`a9651fd8f2889e1ea71ab44515cdcbeb395fbc28232e1d4e7e48fbe987b18824`). **Verdict remains PASS; blocking count 0.** No new issue.

**Hashes after the style edit**

- `reports/ec-cases/chen-jining/writer-run/essay.md`: `2f4a5002691d5c798323cd3ced03b11d6b37bc5a8b9d6b15a2aa5893581f402c` (supersedes the post-copyedit `a40bf1709dd6d5c2d52ec1d42ba2b81333b50ea9ca372d048a3fe11954f48e2c`).
- `thread.md`: `52e8ec736d36350202b28c159cd32a9ac726b44b8ae488eee39de51fc0479d01` (unchanged).
- `writing_checks.json`: `eafaf55a15d48a937c3a2adab1d3bf17ab86087f755f23f5e7c5419ee4351329` (unchanged).
- `writer-note.md`: `d433d0da6671c767b410fa32d959c5fe347fd7f339c4c631b73d0864b093a1c4` (unchanged).
- The brief, sources, payload, Lean wrapper and verify result are unchanged from §1.
- The review file before this addendum hashed `4e74de867093c007d8a0c76c01567495c0a41e59cf5c8e4609ca676a7b4f0be0`; the updated review hash after appending this addendum is reported to the lead on delivery.

**What changed.** Only four quotation pairs were added, around the four figurative uses of "bill" at L5, L27, L29 and L33. Removing those four pairs reproduces the previous essay SHA-256 `a40bf1709dd6d5c2d52ec1d42ba2b81333b50ea9ca372d048a3fe11954f48e2c` exactly, so no other character, fact, label or link changed. The title and thread are unchanged.

**Style audit**

- **"bill":** four raw occurrences in the essay, all four now double-quoted (`leaving the "bill" with...`; `The "bill" is reported...`; `The political "bill" runs longer.`; `carry a "bill" no official figure has measured.`). There is no unquoted "bill" in the essay or thread.
- **"underwrite" / "underwriter":** zero occurrences in essay, title or thread. ("buys" appears only inside a cited URL slug. "buyer of last resort" appears twice in the essay; it is the explicitly permitted term, glossed at L23 as "the actor able to close a contradiction and let others carry the cost". It is a named role in a contradiction, not a claim that de is money or that money is de.)
- **De-as-currency conflation:** no stand-alone "de" in the essay; no "de is money/currency", "money/currency of de", "de account/balance/debt/credit", "priced/paid in de" or similar. The gate's `DE_MONEY_PATTERNS` produce zero hits.
- **Literal finance stays unquoted:** "RMB96m ... loan", "collateral", "listing plans", "bank collateral", "Future Industries Fund", "RMB5.3bn", "AI mother fund", "bank figures" and similar remain unquoted, which is correct. "balance sheets" (L23) is the actual balance sheets of firms and banks; "money" (L23) is the actual money around the AI complex; "account(s)" elsewhere means explanation or report; "cost" means cost or burden. None turns money into de or de into money.
- **Nearby metaphors:** no unquoted analogical "pay", "payment", "debt", "credit", "currency", "ledger", "price", "buy", "sell", "account", "balance", "capital", "surplus" or "reserve" is used for de/coordination. The only word from that family left unquoted is the approved, glossed "buyer of last resort". "cost" (L23, L27, L29) has an actual cost/burden referent; it is not used as a definition of de.

**Gate.** Re-ran the updated `scripts/writing_checks.py` read-only. **Exit 0; passed true; 0 failures; 1 review flag, `FORMAT_THREAD_PLACEHOLDER` only.** No `STYLE_DE_MONEY_CONFLATION` and no `STYLE_METAPHOR_UNQUOTED`; the stored report is byte-for-byte the same hash and its content equals the fresh run. Essay 2,269 words, 34 in-packet URLs; 10 thread posts; no heading, list, table or long-sentence failure; no AI-tick, banned-term or context failures. No thesis, structure, label or attribution change. The earlier non-blocking notes (L11 agreement, L13 "date", L31 second falsifier wording, post 5 redundancy, post 7 continuing-investigation omission, style density) remain non-blocking and unchanged. Human legal/editorial review is still outstanding.

**Post-style verdict: PASS; blocking count 0.**

---

## Post-style addendum 2 (17 December 2026) — "buyer of last resort" quoted

Re-read the revised essay against the updated `writers/sanity-checks.md` (`06fe3abc8102e4c327dc8804117467d8a421d0f2cd6c576ddbbdefbbe4fd4726`), `writers/lin-suwen.md` (`30dfbc7469df0c1ea6daa55c1bed48ca2e1fc9bbb7c90d56095c972ba424860b`), `writers/prompts/ec-critic.md` (`9ceeda011d4739e3ee715b4f7554a768cfc29c102019fb385cdf7055dd151a22`) and `scripts/writing_checks.py` (`75ceffcf5eabfb9686e91338264d03c34c52b764a8a269ec21c95f09d6c2c0f6`). The user has extended the Sacred Ledger quotation rule to "buyer of last resort". **Verdict remains PASS; blocking count 0.** No new issue.

**Hashes after this edit**

- `reports/ec-cases/chen-jining/writer-run/essay.md`: `a959caf86b9a21b1798eef6b673a66bb0ac6dbfdd00e06fe5f3c3e60b405ef51` (supersedes the post-style `2f4a5002691d5c798323cd3ced03b11d6b37bc5a8b9d6b15a2aa5893581f402c`).
- `thread.md`: `52e8ec736d36350202b28c159cd32a9ac726b44b8ae488eee39de51fc0479d01` (unchanged).
- `writer-note.md`: `d433d0da6671c767b410fa32d959c5fe347fd7f339c4c631b73d0864b093a1c4` (unchanged).
- `writing_checks.json`: `eafaf55a15d48a937c3a2adab1d3bf17ab86087f755f23f5e7c5419ee4351329` (unchanged).
- The brief, sources, payload, Lean wrapper and verify result are unchanged from §1.
- The review file before this addendum hashed `4d1e5ff8aa716b41cf053a61e985c60fc2c4aeaa77f32c4ad388bea72a8aa045`; the updated review hash after appending this addendum is reported to the lead on delivery.

**What changed.** Only two quotation pairs were added, around "buyer of last resort" at L23 and L31. Removing those two pairs reproduces the previous essay SHA-256 `2f4a5002691d5c798323cd3ced03b11d6b37bc5a8b9d6b15a2aa5893581f402c` exactly, so no other character, fact, label or link changed. The title and thread are unchanged.

**Style audit**

- **"buyer of last resort":** two raw occurrences in the essay, both now double-quoted: L23, `It acted as the "buyer of last resort", the actor able to close a contradiction and let others carry the cost.`; L31, `...would weaken the claim that the party centre is the "buyer of last resort".` No unquoted occurrence remains in the essay, title or thread (the thread has no occurrence).
- The plain-English gloss at L23 is intact, so a framework-naive reader still sees which actor closes the contradiction and who carries the cost. This supersedes the prior addendum's note that the term could remain unquoted; the earlier statement reflected the rule then in force.
- **"bill":** the four occurrences at L5, L27, L29 and L33 remain quoted. **"underwrite"/"underwriter":** zero occurrences. **De-as-currency:** no stand-alone "de" and no `DE_MONEY_PATTERNS` hits. **Literal finance** (loan, collateral, RMB96m, RMB5.3bn, funds, listing plans, balance sheets) remains unquoted. The gate's extended `UNQUOTED_METAPHOR_RE` now includes `buyers? of last resort`; it produces no essay or thread flag.

**Gate.** Re-ran the updated `scripts/writing_checks.py` read-only. **Exit 0; passed true; 0 failures; 1 review flag, `FORMAT_THREAD_PLACEHOLDER` only.** No `STYLE_METAPHOR_UNQUOTED` and no `STYLE_DE_MONEY_CONFLATION`; the stored report's content equals the fresh run and its hash is unchanged. Essay 2,269 words, 34 in-packet URLs; 10 thread posts. No thesis, structure, label or attribution change. The earlier non-blocking notes remain non-blocking and unchanged. Human legal/editorial review is still outstanding.

**Post-style addendum 2 verdict: PASS; blocking count 0.**

---

## Post-publication-frame addendum (17 December 2026)

Re-read both writer files and the updated gate against `writers/sanity-checks.md` (`0d23f90c64f546b9ef580701d1c5d69faf5851b9208b3b4bd26078b06897a1ea`), `writers/lin-suwen.md` (`cfd110ee8e8f1707f814d97b5c9689feb658fa040e42ac6a646f14ae155c9038`), `writers/prompts/ec-critic.md` (`3230d6be47b138809221975cc1a3d95083d90d9e8ce41c72bf90d8946454fb96`) and `scripts/writing_checks.py` (`6a09336a0da7ba4b7a5f3ff77c38a376013a1d8b9dbf957eef0614f741ff8507`). **Verdict remains PASS; blocking count 0.** No new issue.

**Hashes after the frame edit**

- `reports/ec-cases/chen-jining/writer-run/essay.md`: `b08de9176a128d4762d6d86310000c30d7cb7e20e0ae28ca3264eae97677dc1f` (supersedes the post-style `a959caf86b9a21b1798eef6b673a66bb0ac6dbfdd00e06fe5f3c3e60b405ef51`).
- `reports/ec-cases/chen-jining/writer-run/thread.md`: `14d8210b9d87a6fc7ced0197aa7a626146f054e242723a22d4310dd2b583d9df` (supersedes the post-style `52e8ec736d36350202b28c159cd32a9ac726b44b8ae488eee39de51fc0479d01`).
- `writer-note.md`: `d433d0da6671c767b410fa32d959c5fe347fd7f339c4c631b73d0864b093a1c4` (unchanged).
- `writing_checks.json`: `eafaf55a15d48a937c3a2adab1d3bf17ab86087f755f23f5e7c5419ee4351329` (unchanged).
- Brief, sources, payload, Lean wrapper and verify result are unchanged from §1.
- The review file before this addendum hashed `66441685921e96196b66e3850232bf3fe3a0f0fc0408bed673e72e0b39d720db`; the updated review hash after appending this addendum is reported to the lead on delivery.

**Frame verified in both files**

- **Essay:** line 1 is the existing H1 title; line 2 is exactly `By Lin Suwen (林素问)`; the body runs from line 4 to line 34; a blank line and a single `---` on its own line (line 36) precede a blank line and the one-paragraph italic footer (line 38).
- **Thread:** line 1 is the existing `# Thread — ...` title; line 2 is the same byline; the ten numbered posts remain lines 4–13; a blank line and `---` (line 15) precede the identical italic footer (line 17).
- In both files the footer matches the required italic paragraph **character for character** (336 characters), including: `Lin Suwen (林素问) is a fictional pen name`; `the piece was written by an AI system, not a human`; `AI can make mistakes — verify claims against the linked sources`; the open-source statement with `[ghengisyan/do-kernel](https://github.com/ghengisyan/do-kernel)`; and `anyone can generate this kind of analysis.` It is not shortened or paraphrased.
- **Body unchanged:** removing the inserted byline line and the `---` + footer block from each file reproduces the previous hashes exactly — essay `a959caf8...` and thread `52e8ec73...`. No body, title, thesis, labels, quotations, post text or attribution changed. The four quoted `"bill"` uses and both quoted `"buyer of last resort"` uses are intact.

**Gate.** Re-ran the updated `scripts/writing_checks.py` read-only. **Exit 0; passed true; 0 failures; 1 review flag, `FORMAT_THREAD_PLACEHOLDER` only.** No `FORMAT_BYLINE_MISSING`, no `FORMAT_DISCLOSURE_MISSING`, no style, jargon, evidence or context failures. `split_publication_frame` now puts the byline and footer outside the body: word count remains 2,269; thread posts remain 10; `essay_urls` remains 34 (body only). The required GitHub link lives only in the footer, which is publication furniture and is correctly excluded from the body URL allowlist and post limits. Earlier statements that no framework/process language or out-of-packet URL appears apply to the essay body and posts; the new user-required frame itself carries the disclosure and repo link and is excluded by the updated guide and gate. The stored gate report's content equals the fresh run and its hash is unchanged. The earlier non-blocking notes remain unchanged. Human legal/editorial review is still outstanding; the `[ESSAY]` placeholder remains to be replaced only after publication.

**Post-publication-frame verdict: PASS; blocking count 0.**

---

## Process note (lead, 17 December 2026)

References in this review to "human legal/editorial review" are legacy risk-gate wording. This is an AI-run operation: the section 9 flags remain as sensitive-claims/legal-risk annotations from an independent AI critic, not a lawyer's opinion or a mandatory human gate. There is no separate human legal/editorial reviewer. This note changes no factual finding or verdict above.
