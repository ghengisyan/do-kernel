# Notes, provenance, and limits — Jensen / Huang–Amodei / AI export-control dossier

**Case directory:** `reports/cases/jensen/`  
**Observation date:** 2026-12-16  
**Status:** structured coordination dossier; **not** a canonical source audit.

---

## 1. What this dossier is (and is not)

- **The primary is a chat-style memo, not a canonical audit.** `Kernel Applied to Jensen Case.md` is an LLM-generated working paper. It contains a "3-stage take-generator" output, internal stage labels, confidence estimates attributed to the factions, and Google search links. It is useful as a map of the declared positions and a pointer to direct sources; it is not a verified extraction, and it must not be treated as a source of record. The v0 public report (now `reports/archive/v0/jensen-huang-ai-chip-controls.md`) was generated from that memo; it is material to improve, not a final analysis.
- **`payload_full.json` is a reconstruction, not a new source audit.** The core claims, steps, and positions were rebuilt from the memo's factual assertions and its direct links, with targeted verification fetches. `D` is the memo; `T1`–`T30` are direct sources (including verification additions not linked in the memo; T30 was added during report review for the IPO valuation). The payload's `coordination` object is an evidence-linked synthesis over the same packet. The kernel checks structure, not truth; quote fidelity, source selection, and the counterfactual discipline remain the extractor's responsibility.
- **No new canonical run was performed.** There is no stored `outputs/run-*` for the Jensen case, no multi-document declared/trace extraction, and no human-reviewed gold payload. The report process must say this is a structured dossier, not a source audit. If the essay is to be published as an audit-backed report, re-run it as a multi-declared-source audit (see §7).
- **No code, existing reports, primary working papers, or shared docs were modified.** Writes are confined to `reports/cases/jensen/`: `coordination.json`, `payload_full.json`, `brief.md`, `notes.md`, and the supporting `sources.json`.

---

## 2. What was read and checked

**Required inputs read:** `references/COORDINATION_SCHEMA.md`; `Kernel Applied to Jensen Case.md`; `reports/archive/v0/jensen-huang-ai-chip-controls.md`; `reports/archive/v0/jack-ma-ant-ipo.md`; the primary philosophy files — `32. De Yi Loop.md`, `Macro-organism.md`, `The Sacred Ledger - Money as Coordination Divination.md`, `党的领导：买方之终极.md`, `14. Holarchy Ethics.md`, `21. AI's place.md`, `Author's Preface ReadFirst.md`.

**New references read after they appeared:** `references/COORDINATION_PROTOCOL.md`, `references/PHILOSOPHY_BRIEF.md`, `references/REPORT_RUBRIC.md`, and the coordination sections of `kernel/ECKernel.lean` / `do_kernel/report_brief.py`. These supplied the functional-substitution removal-counterfactual rule, the role distinctions (buyer of last resort / loss absorber / residual bearer / underwriter), the `Unknown` discipline, the symmetry requirement, and the G1–G10 editorial gates. The dossier was built to those standards.

**Source verification:** direct URLs from the memo were fetched through the web tool; some were truncated or paywalled. Search excerpts were used to corroborate specific numbers and quotes where the page body could not be parsed. The full verification status is in `sources.json` and summarized in §4. The public-essay writer must use only the facts and links in the packet; do not introduce facts from the working paper that are not corroborated by a listed source.

**Validation:** see §6. `python -m do_kernel verify` and `python -m do_kernel coord` both ran; the deterministic brief builder was run as a check. The generated check brief was a validation artifact only and was removed; `brief.md` is the hand-written writer brief.

---

## 3. The interpretive choices in the dossier (so the writer and critic can see them)

1. **State versus export-control regime.** `H5` is the U.S. federal state (candidate buyer of last resort; fragmented rule-maker); `H6` is the export-control apparatus treated as a sub-centre. They are separated because the containment promise, the removal counterfactual, and the X1 level are specific to the regime, while the state as final authority is tested in H5. `H6` is not a separate sovereign.
2. **The "two camps" are not a binary.** `H3` is closed frontier labs (Anthropic focus); `H4` is Nvidia plus the commercial open-weights coalition; `H7` is the Chinese state–firm stack (Huawei/DeepSeek); `H5`/`H6` are the U.S. state; `H8` is middle powers; `H0`/`H1`/`H2` are lower holons; `H9` is the AI/corpus/compute substrate. This follows the record: Anthropic says it never advocated an open-weights ban and asks for testing-first; the open-weights coalition is a commercial coalition; the Chinese stack is a rival centre.
3. **The 2L label was not used for Amodei's security claim.** The memo calls it "2L civilizational moralism." The direct sources show a OneWorld strategic/moral absolute ("I absolutely believe that we have to stay ahead of China"; "I don't think we should allow dictatorships to lead"), not a claim about a hidden ground or transcendent realm. The kernel's relevant finding is the unmarked shift from a six-to-twelve-month forecast (1P) to an absolute mandate (1L) — the C1 → C2 `UnmarkedBoxShift`. The writer should render this in plain language, not with quadrant jargon.
4. **The organ/substrate framing is a lens, not a case fact.** `H9` and the reflexive position come from the philosophy's macro-organism account (language as nervous system; AI as language becoming self-aware; the organ/tumour question). The empirical anchors are the grid/bill/corpus facts; the organ/tumour status is `Unknown`. The writer should present this as an interpretive frame and keep it tied to evidence.
5. **No failure modes were asserted.** The record supports Partial/Unknown De-Yi outcomes. Asserting `AccountabilityDecoupling`, `NestingInversion`, etc., would require evidence the packet does not contain. The systemic failure is the missing buyer for X0, not a clean failure-mode verdict on any one holon. Candidate failure hypotheses (a safety moat; export-control inversion; state decoupling) are recorded where they arise but are not asserted as findings.
6. **Promise statuses are scoped to the record.** No promise is `Defaulted`. P3/P5 are `Issued`; P6 is `Unknown`; P0/P1/P2/P4 are `Partial` with evidenced shortfalls. Absence of evidence of redemption is not evidence of default.
7. **No buyer was invented for X0.** `buyerOfLastResortHolonId` is `""`; the kernel's `UnassignedBuyerOfLastResort` finding on X0 is the intended substantive finding, not a data error. For X1/X2 the state (H5) is named as the candidate buyer with `Partial` performance; the state is not treated as the loss absorber or the insurer.

---

## 4. Source verification log

**Full or substantial fetches:** T1 Wccftech (full article; key quotes and Model 7 report); T3 RITS (full article; letter and Anthropic position); T9 Caixin (main article plus timeline/digest); T23 China Daily (full article); T29 Fortune (full article); T30 Reuters via Schwab (full article; IPO valuation); T25 Warren (page; key details via search excerpt).

**Title/partial fetches:** T2 Yahoo News; T5 Tom's Hardware; T7 Tom's Hardware; T8 The Register; T11 NPR; T13 CBS (transcript body truncated); T14 The Independent; T16 Consumer Reports; T21 Consumer Reports; T22 Goldman Sachs (body truncated; figures via Goldman/publicpower excerpts); T24 CNBC; T26 Walberg (via search excerpt); T27 NPR (via search excerpt); T28 NPR Illinois (via search excerpt); T18 Yahoo Finance; T6 WSJ (paywalled, HTTP 401); T10 Bloomberg (paywalled); T19 Axios (HTTP 403; quotes via search excerpt); T15 CNBC (empty body); T4 ThinkChina (title only); T12, T17, T20 (not load-bearing; not fully fetched).

**Search-corroborated facts:** 7.1% residential electricity rise in 2025 (Consumer Reports/Benzinga/Moneywise/EIA-based excerpts); 1 in 6 households and NEADA's June "$25 billion" projection (Consumer Reports); 95 GW capacity vs 31/41/66 GW demand (Goldman/publicpower); 65.3% vs 50.0% predecessor and 6.7% V4-Pro; 3.57x kernel speedup; 2 vs 15 PFLOPS FP4 and 144GB vs 288GB HBM; Senate Banking Committee, 3 Dec 2026, hearing "Protecting America's AI Advantage"; Bipartisan American Affordability and Jobs Act of 2026 (H.R. 2347); Tax AI Data Centers Act thresholds; Anthropic IPO $83/share, ~$1.5T valuation, ~$81.3B raise, founders ~$20B each; Axios jobs quote; Goldman capacity/demand distinction. These are noted in `sources.json`.

**Still unverified / primary-only:**
- The 6.1% residential price rise through the first nine months of 2026: working-paper figure; EIA-based summaries show roughly 5.9% year-over-year as of September 2026 (a different window). Treat as working-paper-only.
- The $21.6 billion net worth figure in the memo: Fortune reports about $21 billion; the difference is a valuation-timing/tick difference, not material. The dossier uses "~$21 billion" and notes the memo's $21.6B.
- The $81.3 billion raise and ~$1.5 trillion valuation: corroborated by the Reuters article (T30) and search excerpts; Fortune (T29) confirms $83/share and Amodei's ~$21B net worth. The writer can say "reported."
- The exact wording of the 60 Minutes transcript: T1 quotes it; the CBS page was truncated. The writer should use T1's quotes or link T13 for the transcript; quotes used in the dossier are from T1.
- The "Nvidia's mandatory Fleet Intelligence location verification for non-U.S. clouds": verified via Caixin's timeline and search excerpts (Export Compliance Daily/EFE); the memo has no direct link. The dossier uses T9 and marks the fact as reported.
- The "American Affordability and Jobs Act" name in the memo: corrected to the Bipartisan American Affordability and Jobs Act of 2026 (H.R. 2347); the memo's name omits "Bipartisan" and "of 2026."
- The memo's "the December 3 American Affordability and Jobs Act and Senate proposals": the Act is law; the power tax is a proposal introduced 15 December 2026, after the Act. Do not treat the tax as enacted.
- The memo's "$1.1M in Anthropic-linked donations to the very senators grilling Huang": corrected to employee donations, "most senators" who pressed Huang; not a corporate PAC; no evidence of coordination.
- The memo's "2L" framing: see §3.3.
- Middle-power "vassalage": no middle-power statement in the packet; interpretive only.
- Chinese state direction of DeepSeek/Huawei: no Chinese government document in the packet; the state–firm stack is a level/perspective, not a proven command chain.

**Paywalls/blocked sources:** WSJ (T6) is paywalled; Bloomberg (T10) is paywalled; Axios (T19) returned 403; CNBC (T15) returned an empty body; Consumer Reports/NPR/Tom's/Independent bodies were truncated or title-only. The dossier compensates with corroborating accessible sources (T23/T7 for DeepSeek; T24/T5 for Nvidia; T11/T27/T28 for the Senate/Megaspeed; T16/T21/T14 for bills; T22 for Goldman). The public essay should prefer accessible links; if it cites a paywalled source, the linked claim must also be supported by an accessible source.

---

## 5. Corrections to the v0/primary (consolidated)

| # | v0/primary claim | Correction | Source / status |
|---|---|---|---|
| 1 | Export controls "failed their functional-substitution test" because the parallel stack appeared | That is a policy-effect claim, not a removal test. Functional substitution for the export-control regime is `Unknown`; no removal counterfactual is in the packet. The observed stack belongs to X1/nesting/accountability. | Protocol/PHILOSOPHY_BRIEF; T9, T23, T8 |
| 2 | "Two camps": Amodei/closed labs/hawks vs Huang/Nvidia/open weights | Multiple levels: closed labs (H3), Nvidia/open coalition (H4), U.S. state (H5), export-control regime (H6), Chinese state–firm stack (H7), middle powers (H8), lower holons (H0–H2), AI substrate (H9). The state is higher than the labs and fragmented. Amodei is not an anti-open-weights absolutist; the open letter is a commercial coalition; the Chinese stack is a rival centre. | T3, T9, T23, T1 |
| 3 | No buyer of last resort; missing function = funded underwriter | Two distinct absences: (a) no buyer for the tail-risk contradiction (X0), (b) no enforceable funded underwriter/insurance mechanism in the record. The state is a partial buyer for X1/X2, not an insurer; not the loss absorber. | T1, T3, T9, T11, T26, T25 |
| 4 | "The public" as audience; "AI as industry" | The public is the body; the AI buildout is a new organ/substrate (H9) with metabolic costs and incomplete feedback; the organ/tumour question is open; the analyst is inside the organ. | Philosophy (Holarchy Ethics; AI's place); T16, T21, T22 |
| 5 | "The safety pitch is real, and so is the moat it would build" | Safety claim is real; the moat is unproven; the lab's own Model 7 update shows safeguards inadequate for an internal system; no external-evaluator regime or measured risk reduction in the record. | T1, T3 |
| 6 | Valuation/margin as the upside; valuation/v0 framing implies surplus | ~$1.5T valuation, ~$21B net worth, ~$430B staff equity, Nvidia margin are prices/forecasts/wealth, not delivered coordination surplus. The record has no measured safety/access/re-employment/affordability surplus. | T29, T3, T16, T21 |
| 7 | Both camps defaulted / no one posted capital | Promise statuses: P0/P1/P2/P4 Partial; P3/P5 Issued; P6 Unknown. No `Defaulted`. Residuals H0/H2; no buyer for promise shortfalls. "The record names no enforceable mechanism" — scope, not a universal negative. | Validation; T1, T3, T9, T16, T21, T25, T26 |
| 8 | "2L civilizational moralism" | Direct sources show a OneWorld strategic/moral absolute, not a hidden-ground claim. Relevant kernel finding: 1P forecast → 1L mandate (C1 → C2). | T1; DO rubric |
| 9 | Goldman 95 GW "power draw" by late 2027 | 95 GW is **capacity**; demand is 31 GW (2025), 41 GW (2026), ~66 GW (2027) at 70% utilization. | T22; publicpower excerpt |
| 10 | Kernel score "jumping from 6.7% to 65.3%" | Immediate predecessor October 1017 = 50.0%; 6.7% = V4-Pro; V4.1-Flash-1214 = 65.3%; 3.57x is a kernel-speedup on a specific internal task, not chip-level performance. | T7, T23; search excerpt |
| 11 | "1 in 6 households ... roughly $25 billion in overdue utility debt" | 1 in 6 behind **entering 2026**; NEADA's June estimate: arrears **could reach** ~$25B by year-end. A projection, not an audited total; another source puts it near $23B. | T21; T16; search excerpts |
| 12 | "prices rose 7.1% in 2025 and another 6.1% through the first nine months of 2026" | 7.1% (2025) is verified; 6.1% is working-paper-only; EIA-based summaries show ~5.9% y/y through September 2026. Use 7.1%; if using 6.1%, attribute or omit. | T16; search excerpts |
| 13 | Data centers as the main cause of bill increases | The Independent: "data centers are only part of the problem" (inflation, aging grid); the AI share is not isolated. | T14 |
| 14 | "December 3 American Affordability and Jobs Act" | Bipartisan American Affordability and Jobs Act of 2026 (H.R. 2347), signed 3 Dec 2026; includes Ratepayer Protection Act provisions. The data-center power tax is a 15 Dec proposal, not law. | T26, T25, T18 |
| 15 | "More than $1.1M in Anthropic-linked donations flowed to the senators who questioned Huang" | Anthropic **employees** donated >$1.1M to Congress, including **most** senators who pressed Huang; not a corporate PAC; no evidence of coordination/quid pro quo. | T2 |
| 16 | Amodei warns Chinese models break encryption "within 12 months" | Quote: "Six to 12 months later, it will be discovered by Chinese models"; the headline compresses to within 12 months. | T1 |
| 17 | Amodei's net worth ~$21.6B | Fortune reports ~$21B; founders ~$20B each; $83/share IPO; ~$1.5T fully diluted; ~$81.3B raise (reported). | T29; search excerpts |
| 18 | "Nvidia halted shipments ... canceled RTX Pro 5500 server deliveries" | Verified: suspended shipments of several AI chips that met U.S. export rules; cancelled planned December RTX Pro 5500 shipments; 256-card rack would have exceeded export limits. Date 15 Dec 2026. | T5, T24 |
| 19 | "Senate Banking Committee" / "Megaspeed" | Verified: Senate Banking Committee hearing, 3 Dec 2026, "Protecting America's AI Advantage"; Megaspeed is the Singapore-based cloud company at the center of the diversion allegations and denies wrongdoing. | T11, T27, T28; Bloomberg/China Daily excerpts |
| 20 | "Neither superpower is underwriting the sovereignty of middle powers" | Working-paper interpretation; no middle-power government statement, contract, or outcome data in the packet. Mark P6 `Unknown`; say the record names no such mechanism. | T9, D |
| 21 | "China/Huawei/DeepSeek" as a unified state stack | A state–firm stack is a level/perspective; the packet has no Chinese government documents, no Chinese household/worker data. The releases and reporting show DeepSeek + Huawei Ascend; do not overclaim state command. | T9, T23, T8 |
| 22 | "The open-weight letter signed by 150 companies" | 150+ organizations by 28 July 2026; launched with 25, doubled to 50 within a day; Anthropic and xAI absent; RITS describes it as a commercial coalition. | T3 |
| 23 | "The $1.5T public company can afford external evaluators and federal lobbying; a four-person startup cannot" | Plausible, but the packet does not measure compliance costs or small-builder exclusion. The moat hypothesis is untested; no liability/indemnity terms are in the packet. | T3, T29; no filings/terms |

---

## 6. Validation results

**JSON parse:** `payload_full.json`, `coordination.json`, and `sources.json` all parse as valid JSON.

**Core audit (`python -m do_kernel verify --payload reports/cases/jensen/payload_full.json`):**
- `routedMode`: `f6_Now`
- Violations: **9**:
  - 1 `StrippedUnits`: `C25` (the unitless "security and unstoppable abundance" guarantee; intentional, the declared story is a 1L unitless guarantee).
  - 1 `UnmarkedBoxShift`: step 0, `C1 → C2`, `1P → 1L` ("therefore"; the six-to-twelve-month forecast used to authorize an absolute mandate).
  - 7 `UnfundedLiability`: all seven positions (households, workers, small builders, middle powers, closed labs, Nvidia/open coalition, AI organ/reflexive). Each reports `unfundedUnderwriter` and `capturerNotAbsorber`; the `hasFundedUnderwriter` flag is `false` because the record names no enforceable mechanism; this is a finding, not a claim that no mechanism exists anywhere.
- `validClaims / totalClaims`: 26 / 27; `riskScore`: 24; `unfundedCount` 7; `boxShiftCount` 1; `strippedCount` 1; `lawInflatedCount` 0; `brokenReferenceCount` 0.
- No broken references; no schema errors.

**Coordination audit (`python -m do_kernel coord --payload reports/cases/jensen/payload_full.json`):**
- `routedMode`: `f6_Now`
- Findings: **1**: `UnassignedBuyerOfLastResort` on `X0` — "resolution is Unresolved but buyerOfLastResortHolonId is blank." This is the intended substantive finding: no buyer is named for the AI tail-risk contradiction. The coordinator's `unassignedBuyerCount` is 1; `unassignedDefaultCount` is 0.
- Counts: `holonCount` 10; `contradictionCount` 3; `promiseCount` 7; `deyiCount` 4; `unknownDeYiTestCount` 7.
- No other structural findings: no blank mandatory fields, no duplicate IDs, no unresolved holon/claim references, no unsupported buyer performance, no unsupported promise statuses, no unassigned default losses, no incomplete De-Yi assessments, no unsupported De-Yi verdicts, no inconsistent failure modes.

**Deterministic report brief builder (validation check):** `report_brief.build_report_brief` ran against the payload, core report, coordination report, and source map. It produced an about 80,600-character internal brief with **14 explicit Unknowns** (X0 no buyer; X0 buyer performance Unknown; X0 no self-audit; P3 Issued; P5 Issued; P6 Unknown; H3 FS/Subs; H4 FS/Subs; H6 FS/Subs; H5 Subs; C25 no units). It reported **no** unresolved source references, **no** missing symmetry assessments (buyer H5 and all promise issuers H3/H4/H5/H6 are assessed), **no** promise-status gaps beyond the expected `Issued` notices, and **no** unsupported De-Yi verdicts. That generated brief was a validation artifact; `brief.md` is the writer-facing brief. The hand-written brief carries the same Unknowns and adds the source corrections, paragraph plan, and rubric crosswalk.

**Note on the one intended coordination finding:** The kernel's `UnassignedBuyerOfLastResort` is a structural finding, not a schema error. It is the point: the record names no buyer for X0. Do not "fix" it by inventing a buyer. The essay should carry the absence as a finding and say what would change it.

---

## 7. Should the Jensen case be re-run as a multi-declared-source audit?

**Yes, for any publication that presents the analysis as an audit-backed report.** The current dossier is appropriate as a writer's brief and as a structured synthesis, but it is not a canonical run: it has one memo-like primary, no independent extraction of multiple declared documents, no trace pairing at the document level, and no outcome data. A canonical run would make the essay more defensible and would let the report say "the run found" without overclaiming.

**Recommended minimal source packet for a future run** (declared vs trace; URLs where known):

*Declared texts (D):*
1. Dario Amodei, 60 Minutes transcript (CBS, 13 Dec 2026) — full transcript; T13.
2. Anthropic, "Our position on open-weights models" (27 July 2026; linked from T3; original at anthropic.com/news/position-open-weights-models) + Anthropic's Model 7 alignment-risk update (primary document; currently only via T1 reporting).
3. NVIDIA, "Open Weights and American AI Leadership" (24 July 2026; PDF at images.nvidia.com; signatory list at microsoft.com/corporate-responsibility/topics/open-weight/) — from T3's source list.
4. Jensen Huang, Senate Banking Committee opening statement/written testimony (3 Dec 2026; hearing "Protecting America's AI Advantage") + hearing transcript; NPR T11/T27 are secondary.
5. Bipartisan American Affordability and Jobs Act of 2026 (H.R. 2347) text + Ratepayer Protection Act provisions; T26 secondary.
6. Tax AI Data Centers Act text (15 Dec 2026); T25 secondary.
7. BIS interim rule (16 Nov 2026) on advanced AI chips/servers to data centers serving Chinese-headquartered companies; Commerce/BIS primary text; T9 secondary.
8. DeepSeek V4.1-Flash-1214 release notes/model card; DeepInfer repository/license; DeepSeek V4.1 technical report; T23/T9 secondary.
9. Anthropic IPO prospectus/F-1 and SEC filings; Nvidia 10-Q/10-K; Anthropic RSP/safety reports; Nvidia/DeepSeek/cloud terms and indemnity/liability clauses.
10. Goldman Sachs data-center power report (full); EIA Electric Power Monthly; state PUC rate orders/tariffs; utility IRPs; data-center contracts; NEADA arrears survey; Consumer Reports methodology.

*Trace sources (T):*
1. Nvidia shipment halt/RTX Pro 5500 cancellation (Nvidia statement; CNBC/Reuters T24; Tom's T5).
2. DeepSeek/Huawei joint training and benchmark release (DeepSeek official; China Daily T23; Tom's T7; independent benchmark replication).
3. Rate-case orders, tariff sheets, data-center contracts (to isolate the AI share of household bills).
4. Employment/wage/re-employment data (BLS; displacement studies; company disclosures).
5. Middle-power government statements, regulations, contracts (EU, India, Gulf, Japan, etc.).
6. FEC individual contributions and lobbying disclosures (Anthropic, Nvidia, OpenAI, etc.) — employee vs corporate PAC.
7. Chinese government/company documents (Huawei Ascend roadmap; industrial policy) and Chinese household/worker outcomes.
8. Incident/risk data: Anthropic Model 7 update; cyber/bio incident reports; cryptography migration; independent evaluations.
9. Senate hearing record, witness filings, and any Commerce/BIS enforcement records; Megaspeed allegations/denials and any court/agency findings.

**Why a multi-declared-source run:** the central claims are relational and outcome-dependent: safety gates vs measured risk; containment vs no-control baseline; compliance costs vs small-builder entry; household bills vs AI share; re-employment vs displacement; state performance vs its own promises. A single memo cannot carry those; a declared/trace pair per claim can. The current dossier can serve as the report brief for that run. If the user does not want a full re-run before publication, the essay must state the limits in plain language (the brief's §10 supplies them) and should not claim an audit has settled the case.

---

## 8. What would change the verdict (falsifiers)

1. **A binding tail-risk rule/mechanism** — mandatory pre-release evaluation with independent verification, enforceable liability/insurance for catastrophic model failures, or a rule defining who bears the loss — would change X0 from "no buyer named" to a buyer with a performance record; it would also change the funded-underwriter finding if it binds capital.
2. **A no-control baseline** for Chinese frontier capability, or evidence that the DeepSeek–Huawei stack was caused by the controls rather than an independent roadmap, would change H6's functional-substitution/nesting findings and P0.
3. **Liability rules, insurance, escrow bonds, or automatic rebates** binding labs, Nvidia, or the open coalition to tail-risk losers would change the accountability tests and the funded-underwriter finding.
4. **Rate-case/tariff data isolating the AI data-center share** of household bills, or evidence that the Bipartisan American Affordability and Jobs Act offsets grid costs, would change P4/P5 and X2.
5. **Re-employment, wage, and job-creation outcomes** for displaced white-collar workers would change P3.
6. **Middle-power government statements, contracts, or outcomes** would change P6 and X2; the "vassalage" claim would become testable.
7. **Evidence that external evaluators and frontier gates reduce catastrophic risk**, or that compliance costs exclude small builders while large labs absorb them, would change H3's functional-substitution/nesting findings and the moat hypothesis.
8. **Evidence of corporate (not merely employee) coordination** between Anthropic and the senators who questioned Huang would change the political-channel inference; employee donations alone do not establish it.
9. **Evidence of feedback** (real-time resource accounting, binding ratepayer protections, measured ecological limits) would change the organ/tumour reading from "feedback incomplete" to a different finding.
10. **A Chinese government document** directing Huawei/DeepSeek or a Chinese household/worker outcome dataset would change the H7 boundary and the "state–firm stack" framing.

---

## 9. Limits of this dossier and of the essay (for the writer and critic)

- **Not a source audit.** The core payload is reconstructed from a chat-style memo; there is no independent multi-document extraction. The kernel checks structure, not truth.
- **Not a complete record.** No contracts, SEC filings, full testimony transcripts, rate-case orders, data-center tariffs, model incident data, independent benchmark replications, middle-power statements, Chinese government documents, or longitudinal outcome data.
- **Not a quantified verdict.** No De score, legitimacy score, or macro-organism health score is computed. The findings are case-specific test outcomes with evidence and Unknowns.
- **No universal negatives.** "The record names no buyer/underwriter/middle-power voice" is scoped to the packet; it is not a claim about the world. The essay must preserve that scope.
- **No policy recommendation beyond the record.** The essay can say what would settle the questions; it should not prescribe a bond, a tax, or a governance architecture as if the record proved it. The brief's falsifiers are evidence, not a policy program.
- **The dossier is inside the system it describes.** It was produced with AI assistance; the working paper is an LLM memo; the eventual essay will be produced by an AI system using the same class of sources and compute. That is a limit and a theme; the essay should say so plainly and not claim an Archimedean point.
- **Source-access limits.** WSJ/Bloomberg paywalls, Axios 403, CNBC empty, truncated bodies. Facts were corroborated where possible; where not, they are marked in `sources.json` and §4. The writer should prefer accessible corroborated sources.
- **Interpretive choices are visible.** State/regime split; 1L rather than 2L for the security claim; no failure modes; the organ/substrate lens; the Chinese state–firm stack as a level. A critic may disagree with these choices; they are recorded in §3 so the disagreement can be located and tested rather than hidden.

---

## 10. Provenance and file inventory

| File | Purpose |
|---|---|
| `coordination.json` | Coordination object only: `asOf`, `holons` (H0–H9), `contradictions` (X0–X2), `promises` (P0–P6), `deyi` (H3, H4, H6, H5). Exactly the schema keys; no extras. |
| `payload_full.json` | Full AuditPayload: `topic`, 27 claims (C1–C27), 5 steps, 7 positions, and the `coordination` object. Reconstructed dossier, not a canonical source audit. |
| `brief.md` | Internal writer brief: corrections, source map, holon map, contradictions/BoLR, promise ledger, De-Yi tests, price-vs-surplus, macro-organism/reflexivity, core findings, Unknowns/falsifiers, title/thesis, 9-paragraph plan, writer rules, rubric crosswalk, one-paragraph summary. |
| `notes.md` | This file: provenance, interpretive choices, source verification log, corrections, validation, re-run recommendation and minimal source packet, falsifiers, limits. |
| `sources.json` | Full source map with direct URLs, verification status, and what each source supports (supporting file; not a schema key in the payload). |

*Prepared 2026-12-16. The working paper is an LLM chat-style memo; treat its claims critically. The public essay must be written from `brief.md`, not from the working paper or the v0 report.*

---

## 11. Editorial review record

- **Report:** `reports/jensen-huang-ai-chip-controls.md`. **Approved brief:** `reports/cases/jensen/brief.md`.
- **Deterministic check:** `check-report` passed; the text is under the brief's 1,900-word ceiling.
- **Independent critic, round 1:** G1, G2, G4, G6–G9 passed; G3, G5, G10 and provenance needed work. Must-fix items: Amodei forecast→mandate, middle-power promise and sovereignty reconciliation, named loss absorbers/residuals, honest provenance, evidence/link fixes (including a direct source for the ~$1.5T valuation, T30), and length. The text and source map were revised.
- **Independent critic, round 2:** all ten editorial gates (G1–G10) pass; no new blockers; **publish**. Non-blocking notes: the final text is within the 1,900 ceiling but about 88 words over the 1,800 target; it carries 17 inline links, one over the brief's 12–16 guidance (the duplicate Wccftech link is optional to remove).
- The report discloses its limits and its status as a reconstruction from public reporting and excerpts, not from testimony, filings, or rate orders. A multi-declared-source audit remains the next step if the case is to be treated as source-verified.

---

## 12. Kernel suite pilot (2026-12-16)

The optional coordination layer was also run as four independent kernels through the new
kernel suite (`python -m do_kernel suite ...`). Outputs are in `suite/`:

- `holon`: clean; 10 holons, 5 constituent edges.
- `promise`: clean; 7 promises (4 partial, 2 issued, 1 unknown).
- `contradiction`: 1 finding, `UnassignedBuyerOfLastResort` on `X0`; 3 unresolved
  contradictions.
- `deyi`: structurally clean; 4 assessments, 16 tests, 9 partial, 7 unknown, 0 failure
  modes.
- `gap_register.json`: 29 gaps — 22 static manifest gaps (17 kernel gaps plus 5 suite gaps)
  and 7 case-specific Unknown De-Yi tests.
- `briefs/{holon,promise,contradiction,deyi}.md`: one internal brief per kernel; no
  composite verdict or score is produced.

These are pilot research passes, not a revised public report. The current
`reports/jensen-huang-ai-chip-controls.md` remains the two-kernel (core + coordination)
baseline; a multi-brief synthesis for the suite is the next reporting step.
