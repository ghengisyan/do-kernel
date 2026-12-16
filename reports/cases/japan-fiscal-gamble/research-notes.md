# Japan Fiscal Gamble — Research Notes

**Case date:** 16 December 2026 (Asia/Shanghai). **Notes prepared:** 16 December 2026.
**Scope:** Japan's December 2026 fiscal cluster — the two-year food tax cut (enacted 14 Dec), the FX-reserve surplus transfer plan (announced 7 Dec, reported 8 Dec), the FY2026 budget, the Bank of Japan's 17–18 Dec meeting and JGB taper, the bond-market and yen moves, inflation/wages/households, the reported security-spending path, and the political arithmetic.
**Deliverables:** this file and the research source map. No payload, brief, or report is written here.

> **Status note (final reconciliation).** While this file was being drafted, the Lead created the canonical 25-entry `sources.json` used by the payload/brief builder (D1–D4, T1–T23) and archived the fuller 61-entry research map as `sources.research.json`. The body of these notes cites the **research-map IDs** (D1–D7, D1-JP, T1–T53); the brief cites the **canonical IDs**. §0.1 gives the full crosswalk. The notes were subsequently updated with the Lead's canonical-only sources (Asahi, JRI, Yomiuri 15 Dec, Kyodo 7 Dec, Bloomberg) and with additional primary-source verification (MOF Q2/Q3 intervention data, IMF Article IV, Kyodo defense-funding detail, Zawya 14 Dec, reserves) — items marked **[post-brief]** were verified after the Lead generated the brief and are not yet in it.

---

## 0. How to read this packet

- **Source IDs.** `D*` = declared texts (the actor's own official statements and budget documents); `T*` = traces (market data, official statistics, wire/reporting, third-party analysis). The Lead's two anchor declared texts are **D1** (PM Takaichi's 5 Oct 2026 policy speech, English) and **D2** (PM Takaichi's 26 Dec 2025 FY2026 budget press conference). **D1-JP** is the official Japanese excerpt of D1; **D3–D7** are additional official government texts (MOF fiscal policy speech, PM 21 Nov 2025 press conference, MOF FY2026 budget framework, MOD FY2026 budget overview, Basic Policy 2026 draft). The canonical map differs: there D2 is the Infomax account of the PM's X clarification, D4 is the MOF budget framework, and the MOF fiscal speech is T3 (see §0.1).
- **Status in `sources.research.json`.** `verified` = fetched and read in this session (subject to translation caveats); `excerpt` = only the opening text or a search-result extract was accessible; `paywalled` = figure/title read from a search-result extract, full text not read; `title-only` = not used in this packet.
- **ASCII text was fetched directly.** Japanese/Korean/Chinese sources were read in the original; translations in these notes are mine and are marked where they matter. `AI-translated` is flagged on the Yonhap Infomax English items and the Seoul Economic Daily item.
- **Case-date discipline.** The BOJ's 17–18 December decision, the final three security documents, and the FY2027 budget had **not** occurred or been finalised in the record on 16 December. Items described as "expected" or "planned" are not outcomes.
- **No invented facts.** Where a figure appears in the Lead's brief or the symmetry memo but could not be verified in this session, it is listed in §14 as memo-cited/pending rather than asserted. Items verified after the brief was generated are marked **[post-brief]**.
- **Source-map schema.** Both `sources.json` and `sources.research.json` use the canonical keys `source_id`, `role`, `title`, `url`, `status`, `used_for`, plus optional `publisher`, `date`, `notes`.

### 0.1 ID reconciliation — canonical brief-builder map vs research map

The Lead's 25-entry `sources.json` is the ID set used in `payload_full.json` / `brief.generated.md`. The fuller research map is `sources.research.json` (61 entries). Crosswalk:

| Canonical `sources.json` | Canonical source (short) | Research-map ID |
|---|---|---|
| D1 | PM Takaichi 5 Oct 2026 policy speech (English) | D1 |
| D2 | Yonhap Infomax, "Japan PM Takaichi Rules Out Deficit Bonds..." (20 Oct 2026) | T1 |
| D3 | PM Takaichi 26 Dec 2025 FY2026 budget press conference | D2 |
| D4 | MOF, Highlights of the FY2026 Draft Budget | D5 |
| T1 | The Edge (Bloomberg), FX-reserve surplus plan (8 Dec) | T4 |
| T2 | Xinhua, food tax cut passage (14 Dec) | T20 |
| T3 | MOF, Katayama fiscal policy speech (20 Feb) | D3 (declared in research map) |
| T4 | Asahi Shimbun, food tax cut enactment (14 Dec) | **canonical only** |
| T5 | Reuters via Zawya, BOJ pressure (3 Dec) | T16 |
| T6 | Business Times, yen defence (3 Dec) | T13 |
| T7 | CCTV+, Tokyo core CPI (27 Nov) | T34 |
| T8 | Xinhua, real wages / household spending (8 Dec) | T35 |
| T9 | MOF, 30-year auction result (8 Dec) | T8 |
| T10 | Seoul Economic Daily, JGB rally (8 Dec) | T9 |
| T11 | Bernama-Kyodo, defence 66.3T / 90T (12 Dec) | T48 |
| T12 | IMF, 2026 Article IV (3 Apr) | T46 |
| T13 | JRI, tax/benefit analysis (8 Dec) | **canonical only** (was pending in §14) |
| T14 | Yomiuri, tax-cut/benefit funding (15 Dec) | **canonical only** |
| T15 | Kyodo, benefit design ¥100k + ¥40k/child (7 Dec) | **canonical only** |
| T16 | Bloomberg, 30-year demand (8 Dec) | **canonical only** (corroborates T8/T9) |
| T18 | BOJ Review 2026-E-10 | T31 |
| T20 | Yomiuri, security spending 3% (10 Dec) | T40 |
| T21 | MOF, October balance of payments (8 Dec) | T6 |
| T22 | Kyodo, food tax enactment (14 Dec) | T21 |
| T23 | Xinhua Finance, yen 162 (15 Dec) | T15 |

Canonical IDs T17 and T19 do not exist (numbering gaps). Research-map entries not in the canonical map (D1-JP, D4, D6, D7, T2, T3, T5, T7, T10–T12, T14, T17–T19, T22–T33, T36–T39, T41–T45, T47, T49–T53) remain available as supporting material; where a fact in this file relies on them it is cited by research ID. Role differences: the canonical map treats the Infomax account of the PM's X clarification as **declared** (D2) and the MOF fiscal speech as a **trace** (T3); the research map treated the Infomax report as a trace (T1, because the primary X post was not archived) and the MOF fiscal speech as **declared** (D3). Both are defensible; the canonical roles are the ones the generated brief uses.

---

## 1. Key verified numbers at a glance

| Item | Verified figure | Period / date | Source(s) |
|---|---|---|---|
| FY2026 general-account budget | ¥122,309.2bn (≈¥122.31T); +¥7,111.4bn on FY2025 initial ¥115,197.8bn | FY2026 draft, Dec 2025 | D5, D3, D2 |
| New JGB issuance (FY2026 initial) | ¥29,584.0bn (≈¥29.58T); construction bonds ¥6,716.0bn; **special deficit-financing bonds ¥22,868.0bn** | FY2026 | D5, D3, D2 |
| Bond dependency ratio | 24.2% (FY2025 initial: 24.9%) | FY2026 | D2, D3, D5 |
| National debt service | ¥31,275.8bn (≈¥31.28T); interest ¥13,037.1bn (+¥2,514.2bn); redemption ¥17,889.8bn | FY2026 | D5, D3 |
| General-account primary balance | **+¥1,342.9bn** (FY2025 initial: −¥781.6bn); first surplus in 28 years (since FY1998) | FY2026 initial | D5, D2, D3 |
| Fiscal balance deficit | ¥11.7T | FY2026 | D5 |
| JGB outstanding / GDP | 165.5% (FY2026 est.) vs 168.6% (FY2025); JGB outstanding ¥1,145.4T | FY2026 | D5 |
| National + local public debt / GDP | 187.6% (FY2026 est.) vs 188.4% (FY2025), 202.8% (FY2022) | FY2026 est. | T19 |
| IMF general government gross debt | **199.4% of GDP (2026)** (WEO Oct 2026); 204.4% (WEO Apr 2026); net debt 134.3% | 2026 | T17, T18, T19 |
| FX Fund assets / annual surplus | ≈¥198T assets (Mar 2026); ≈¥5.1T surplus income for the fiscal year; 30% retention rule | FY2025/26 | T4, T5 |
| Food tax cut | 8% → 1% on food and non-alcoholic beverages for 2 years from April 2027; dining-in remains 10%; ≈¥10T tax-revenue loss over two years | enacted 14 Dec 2026 | T20–T23 |
| Cash benefits | ≈34M people (≈60% of working population), incomes ¥560k–¥4.8M; up to ¥25,000 each in FY2027–28, ¥100,000 from FY2029, child top-ups | FY2027 onward | T21, T23, T22 |
| BOJ policy rate | 1.25% (decided 18 Sep, effective 24 Sep 2026); **expected** 1.5% at 17–18 Dec meeting | as of 16 Dec | T26, T27, T16, T33 |
| Q3 2026 real GDP | −0.1% annualised; −0.02% q/q (first preliminary) | Jul–Sep 2026 | T36 |
| Tokyo core CPI | +2.9% y/y in Nov (16-month high), from +2.6% in Oct | Nov 2026 | T34 |
| Real wages / household spending | +0.9% y/y Oct (10th month); household spending −1.4% real (11th month) | Oct 2026 | T35 |
| 30-year JGB auction | Lowest accepted yield 3.944%, average 3.931%; bid-to-cover 4.43x (12m avg 3.62x); lowest-price allotment 19.1099% | 8 Dec 2026 | T8, T9 |
| JGB yields | 40y 4.07%, 30y 3.9030% (8 Dec); 10y 2.560% intraday (11 Dec), ≈2.58% (14 Dec) | Dec 2026 | T9, T12, T11 |
| Yen | 160.87/US$ (1 Dec); past 160 (3–8 Dec); ≈161.9, then 162 range (15 Dec); late-July joint intervention at 163.99 → 153 | Dec 2026 / Jul 2026 | T13, T15, T14 |
| 2026 FX intervention **[post-brief]** | **¥27,134.2bn (≈¥27.13T)** = Q2 ¥11,734.9bn (30 Apr/4 May/6 May) + Q3 ¥15,399.3bn (30 Jul/31 Jul/3 Aug); above 2024's ≈¥15T | Apr–Aug 2026 | T50, T51, T52, T47 |
| FX reserves **[post-brief]** | Total reserves US$1.287T end-June (from $1.306T May; FX reserves $1.091T); FX reserves US$1.09T end-July; US$985.2bn end-Oct; official reserve assets US$1.179T end-Oct | Jun–Oct 2026 | T53, T13 |
| Current account (Oct) | +¥1,903.4bn (−¥771.2bn y/y); trade −¥542.1bn; imports +22.8%; crude import value +60.5% | Oct 2026 | T6 |
| Security spending | FY2026 security-related ≈¥10.6T (≈¥8.8T defense + ≈¥1.8T other); 3% of GDP by FY2031; ¥66.3T defense + ¥23T related over FY2027–31 (≈¥90T) — **announced, not final**; funding: revenue-raising measures incl. possible corporate tax hike to be considered by end-2027; FY2031 target ≈¥3.7T from reform/other revenue + ≈¥0.9T from tax measures; FY2031 DBP ≈¥13.5T; related spending includes ≈¥2–3T industrial base and ≈¥20T infrastructure/energy **[post-brief]** | FY2026 / 2027–31 | T37–T44, D6, T48, T49 |
| Lower-house election | LDP–JIP coalition 352 of 465 seats; LDP alone 316 | 8 Feb 2026 | T45 |

---

## 2. Timeline (selected, with sources)

| Date | Event | Source |
|---|---|---|
| 21 Nov 2025 | Takaichi's first comprehensive economic package announced: ~¥17.7T general account, ~¥21.3T national expenditure, ~¥25.5T incl. FILP; "Without growth, fiscal sustainability cannot be maintained." | D4 |
| 26 Dec 2025 | Cabinet approves FY2026 draft budget (¥122.3T; new JGB ¥29.6T; bond dependency 24.2%; PB positive first in 28 years). | D2, D5 |
| 8 Feb 2026 | General election: LDP–JIP wins 352 lower-house seats; LDP 316. | T45 |
| 20 Feb 2026 | Finance Minister Katayama's fiscal policy speech at the 221st Diet: exact FY2026 figures; special deficit-bond bill to be submitted. | D3 |
| 3 Apr 2026 | IMF publishes 2026 Article IV: gross debt 202.9% (2026) → 193.1% (2031); primary balance −1.5% (2026) → −2.3% (2029); food-tax suspension should be targeted, temporary and budget neutral. | T46 |
| 30 Apr / 4 May / 6 May 2026 | Japan's first 2026 yen-buying interventions (solo): ¥6,278.7bn, ¥780.2bn, ¥4,675.9bn; Q2 total ¥11,734.9bn. | T50 |
| 16 Jun 2026 | BOJ raises policy rate 0.75% → 1.0% (7–1); JGB taper plan maintained. | T25, T29 |
| 21 Jul 2026 | Basic Policy 2026 draft: stable decline of debt/GDP as the core fiscal target; PB managed over multiple years; FY2027–2040 plan. | D7 |
| 30–31 Jul / 3 Aug 2026 | Record yen-buying operations (incl. the joint US–Japan action at end-July): ¥7,975.6bn, ¥5,552.3bn, ¥1,871.4bn; Q3 total ¥15,399.3bn; yen touched 163.99, fell from 163 to 153, later weakened again. | T51, T13, T14 |
| 7 Aug 2026 | MOF publishes April–June intervention data (¥11,734.9bn). | T50 |
| 12 Aug 2026 | BOJ's *Market Operations in Fiscal 2025*: 2025 taper schedule; long-term rates 2.35–2.40% in late March 2026. | T30 |
| 28 Aug 2026 | MOF discloses July–August intervention of ¥15.40T; cumulative 2026 intervention ¥27.13T, above 2024's ≈¥15T; yen ~159. | T52 |
| 18 Sep 2026 | BOJ raises policy rate 1.0% → 1.25% (7–2); "underlying CPI inflation has been approaching 2 percent." | T26 |
| 5 Oct 2026 | Takaichi policy speech to the 222nd Diet: "Without growth..." trio; no deficit bonds for tax-cut funding; debt-to-GDP target; multi-year PB; self-correction clause. | D1, D1-JP |
| 19 Oct 2026 | Takaichi at House of Councillors Budget Committee says she is "not denying government bond issuance"; posts an X clarification that evening. | T1, T2 |
| 30 Oct 2026 | BOJ holds at 1.25% (8–1; Takata proposes 1.5%); Outlook says underlying inflation "generally consistent with" 2%. | T27, T28, T32 |
| 9 Nov 2026 | MOF publishes July–September intervention data (¥15,399.3bn). | T51 |
| 16 Nov 2026 | Q3 2026 GDP first preliminary: −0.1% annualised, −0.02% q/q. | T36 |
| 27 Nov 2026 | Tokyo core CPI +2.9% y/y in November, 16-month high. | T34 |
| 30 Nov / 1 Dec / 2 Dec 2026 | Ueda's hawkish speech (Mon); USD/JPY 160.87 (Tue); Katayama's "decisive action" warning (Wed). | T16 |
| 3 Dec 2026 | Katayama–Bessent call; yen past 160; JPMorgan says intervention capacity diminished. | T13, T15 |
| 4 Dec 2026 | Cabinet approves FY2027 budget basic policy ("Strong and Prosperous Japan" Investment Framework). | T7 |
| 7 Dec 2026 (Mon) | Takaichi announces the FX-reserve surplus transfer plan; disclosed/reported 8 Dec. Kyodo reports benefit design: up to ¥100,000/year per worker + ¥40,000 per child; dual-income two-child family up to ¥280,000. | T4, T5; canonical T15 |
| 8 Dec 2026 | 30-year JGB auction; long-end yields fall; October current account released (§1.903T); October wages/household spending released; MOF 30y auction data; Takaichi's FX plan reported; JRI analysis of the benefit's permanent funding need. | T8, T9, T6, T35; canonical T13 |
| 10 Dec 2026 | Yomiuri reports 3%-of-GDP security target by FY2031; ¥10.6T FY2026 security-related spending. | T37, T40 |
| 11 Dec 2026 | Takaichi announces ¥66.3T defense over FY2027–31 + ¥23T related (≈¥90T); 3% by FY2031; Kyodo reports funding: revenue measures incl. possible corporate tax hike to be considered by end-2027, ~¥3.7T + ~¥0.9T in FY2031; 10-year JGB yield falls to 2.560% intraday (7-month low). | T37–T39, T42, T12, T49 |
| 12 Dec 2026 | Bernama-Kyodo: revenue-raising measures by end-2027, corporate tax hikes not ruled out; plan falls short of US 3.5% target. | T48 |
| 14 Dec 2026 | Senate passes food tax cut bill 126–117; Takaichi at G20 in Miami; 10-year JGB yield ≈2.58%; Asahi reports ~¥4.3T/year tax loss and ~¥5T/year needed incl. support; MOF considers cutting 2-year JGB issuance to ease intervention-driven short-term debt squeeze. | T20–T23, T11, T47; canonical T4 |
| 15 Dec 2026 | USD/JPY hits 162 range; Takaichi meets Trump in Miami (~35 min) and briefs him on the three security documents; Yomiuri: tax cut temporary, benefit permanent, funding the benefit is the harder challenge. | T15, T44; canonical T14 |
| 16 Dec 2026 | LDP–JIP working teams still negotiating the three security documents (non-nuclear principles; nuclear submarines); no conclusion; cabinet approval targeted within the week. | T43 |
| 17–18 Dec 2026 | BOJ MPM (after case date): market expects a 25bp hike to 1.5%. | T16, T33 |

---

## 3. Theme 1 — The declared fiscal doctrine

### 3.1 The "Without growth" trio (D1)

The 5 October 2026 policy speech states, in three consecutive lines:

> "Without growth, wage increases will come to an end.
> Without growth, rising tax revenues will also cease.
> Without growth, enhancements to social security will also stop."

The speech frames this as *not* a licence for indiscriminate spending: "This does not mean that the Government will simply begin to increase its spending. It instead means we will embark on new economic and fiscal management that will achieve a strong economy together with fiscal sustainability without putting off necessary policies or reforms." The doctrine is "responsible and proactive public finances"; "The sustainability of public finances is a natural prerequisite for moving forward with responsible and proactive public finances."

The lineage is explicit: D4 (21 Nov 2025) already said "Without growth, fiscal sustainability cannot be maintained." and insisted the approach "is not in any way about pursuing size simply for the sake of expansion." Basic Policy 2026 (draft) calls the Takaichi cabinet's approach "「責任ある積極財政」元年" and says the government must correct "財政単年度主義の弊害" (the ills of single-year fiscalism) (D7).

### 3.2 No deficit-financing bonds for the food tax cut (D1, T1, T2)

D1, in the consumption-tax section, states:

> "To earn the confidence of the market, we will secure the necessary funds without relying on the issuance of deficit-financing bonds, so there is no need for concern about securing financial resources."

Two points of precision:

1. **Scope.** The sentence sits in the food-tax/consumption-tax section, immediately after noting the opposition's long-standing advocacy of a consumption-tax cut. It is a pledge about financing *the tax cut*, not about eliminating special deficit bonds from the budget as a whole (see §4.5). This is confirmed by Takaichi's own clarification (T1/T2): "I was merely clarifying that we do not reject bond issuance itself from the perspective of overall budget compilation."
2. **"Deficit-financing bonds"** in Japanese budget usage means *特例公債* (special deficit-financing bonds), not all JGBs. The FY2026 budget's ¥29.584T of new JGBs includes ¥22.868T of special deficit-financing bonds and ¥6.716T of construction bonds (D5). The FY2026 PB surplus is therefore consistent with continued special deficit-bond issuance under the existing five-year law. D3 said a required bill would be submitted separately to the Diet; D5 (Dec 2025) noted that the then-current law was due to expire at the end of FY2025 and that the government was considering a bill to establish a basis for another five years. The passage of that extension bill is not documented in this packet.

### 3.3 The debt-to-GDP "target" and multi-year primary balance management (D1, D1-JP, D7)

D1:

> "we have positioned the steady reduction of the national and local debt-to-GDP ratio as a core priority and will manage Japan's primary balance over the multiple fiscal years, rather than individual fiscal years."

D1-JP gives the original:

> 「骨太方針2026」で掲げたとおり、国・地方の債務残高対GDP比を安定的に引き下げるとの目標を中核に位置付け、プライマリーバランスは単年度ではなく複数年度で管理し…

D7 (draft) elaborates the target:

> "債務残高対ＧＤＰ比の安定的低下を中核と位置付ける"
> 「ＰＢについては、債務残高対ＧＤＰ比の低下に向けて確認する指標とし、その安定的低下と整合するよう複数年で管理する。単年度の黒字化時期を機械的に追うのではなく、経済・金利環境、歳入歳出の動向を踏まえ、景気変動や危機管理投資・成長投資の必要性に応じて一時的な悪化も許容し得るものとしつつ…」

**Finding:** the "debt-to-GDP ratio target" is a **qualitative target of "stable decline"**, not a numeric ceiling in the reviewed texts. Nor is there a numeric PB target: PB is demoted from a single-year deadline to a multi-year indicator to be managed consistently with the debt-ratio path, with temporary deterioration explicitly allowed. Any statement that the government "targets" a specific debt ratio or a specific PB balance would need a source not in this packet. The government's own numerical projection that corresponds to the target is 187.6% in FY2026 (T19; see §9).

### 3.4 Annual bond-issuance control and the self-correction clause (D1, D1-JP)

D1:

> "we will appropriately control the total amount of government bonds issued throughout the year while comprehensively monitoring the economy, prices, tax revenue, interest rates, the cost of servicing debt, market conditions, and other factors."

D1:

> "If the economy or the markets indicate movements different from expectations, we will competently analyze the impact and take necessary responses in a flexible way."

D1-JP:

> 「経済や市場が想定と異なる動きを示した場合には、その影響を十分に分析し、必要な対応を機動的に講じます。」

**What is left open:** the clause names no trigger, threshold, instrument, or decision procedure. It is a declared disposition to respond flexibly, not a rule that can be tested against a numeric trigger. The "comprehensively monitoring … interest rates, the cost of servicing debt, market conditions" language is the closest the speech comes to acknowledging market feedback; it does not say what would count as a "movement different from expectations" or what response would follow.

### 3.5 Continuity into the FY2027 budget (T7)

On 4 December 2026 the Cabinet approved the FY2027 budget basic policy: a new multi-year "Strong and Prosperous Japan" Investment Framework; the initial annual budget as the main spending tool rather than supplementary budgets; and a reaffirmation of the April food tax cut before full-scale income-based support payments (T7). This is consistent with D1's pledge to "break away from dependency on supplementary budgets, funding permanent programs through the initial budget."

---

## 4. Theme 2 — FY2026 budget: what the declared texts claim

### 4.1 Headline figures (D5, D2, D3)

| Item | FY2025 initial | FY2026 | Change |
|---|---:|---:|---:|
| General expenditure | ¥68,107.1bn | ¥70,155.7bn | +¥2,048.5bn |
| — Social security | ¥38,293.8bn | ¥39,055.9bn | +¥762.1bn |
| — of which Defense Buildup Program | ¥8,474.8bn | ¥8,809.3bn | +¥334.5bn |
| Local allocation tax grants, etc. | ¥18,872.8bn | ¥20,877.8bn | +¥2,005.0bn |
| National debt service | ¥28,217.9bn | ¥31,275.8bn | +¥3,057.9bn |
| — of which interest payments | ¥10,523.0bn | ¥13,037.1bn | +¥2,514.2bn |
| — of which redemption (excl. subsidy bonds) | ¥17,342.5bn | ¥17,889.8bn | +¥547.2bn |
| **Total** | **¥115,197.8bn** | **¥122,309.2bn** | **+¥7,111.4bn** |
| Tax revenue | ¥77,819.0bn | ¥83,735.0bn | +¥5,916.0bn |
| Other revenue | ¥8,731.8bn | ¥8,990.2bn | +¥258.5bn |
| — of which Revenue for Defense Build-up | ¥2,665.9bn | ¥2,132.6bn | −¥533.4bn |
| Government bond issuance | ¥28,647.1bn | ¥29,584.0bn | +¥936.9bn |
| — construction bonds | ¥6,791.0bn | ¥6,716.0bn | −¥75.0bn |
| — special deficit-financing bonds | ¥21,856.1bn | ¥22,868.0bn | +¥1,011.9bn |
| Primary balance (general account) | −¥781.6bn | **+¥1,342.9bn** | +¥2,124.5bn |

Sources: D5 (table), D2 and D3 (narrative confirmation; D2 rounds to ¥122.3T / ¥29.6T).

### 4.2 The "below ¥30T for a second straight year" and "first time in 27/28 years" claims

- D3: "Government bond issuance will be approximately 29.58 trillion yen, remaining below 30 trillion yen for the second straight year after dropping below that level in the initial budget for the previous fiscal year for the first time in 17 years."
- D3: "the bond dependency ratio will decline further, to 24.2% from 24.9% in the initial budget for the previous fiscal year, decreasing below 30% for the first time in 27 years."
- D5: "Newly issued government bond less than 30 tn yen (29.6 tn yen) — Continuing for two consecutive years from the FY2025 initial budget (first time in 17 years)"; "PB surplus in the general account initial budget (＋1.3 tn yen) — First time in 28 years since FY1998 initial."
- D2 gives the same three claims in the PM's own words.

**What the claims do and do not mean.** They are true for *new JGB issuance under the initial budget* and for the *general-account initial-budget primary balance*. They do not mean the deficit is closed: D5 itself reports a "Fiscal Balance Deficit" of ¥11.7T for FY2026 (interest payments minus primary balance), and the budget still requires ¥22.868T of special deficit-financing bonds. The ¥1,342.9bn PB surplus is before interest payments and is a general-account, initial-budget measure; D5's note says that for the central-and-local PB on an SNA basis, carried-over expenditures after the FY2025 supplementary budget etc. are taken into account. D7 explicitly allows PB deterioration in some years.

### 4.3 Debt service and the interest-rate exposure

Interest payments rise by ¥2,514.2bn (+23.9%) to ¥13,037.1bn in FY2026 (D5), even though the budget was drafted when long-term rates were lower than their December 2026 levels. National debt service (¥31,275.8bn) is 25.6% of the general account (D5). This is the direct fiscal channel through which the JGB-yield story (§8) connects to the budget. Illustrative arithmetic only (not a source projection): a 1 percentage-point rise in average funding costs on the ¥1,145T JGB stock would be roughly ¥11.5T of annual interest if applied to the whole stock; actual pass-through depends on maturity, refinancing and the BOJ's holdings and is not modelled in any source here. The FY2026 budget's ¥13.04T interest line is a baseline, not a stress estimate.

### 4.4 JGB stock and the ratio

D5: JGB outstanding estimated at ¥1,145.4T at end-FY2026 (¥1,128.5T end-FY2025), with nominal GDP of ¥691.9T; JGB/GDP 165.5% (168.6% in FY2025), a −3.1pt fall. Planned JGB issuance for the general account is ¥29.6T of a total ¥167.7T (including the Debt Consolidation Fund special account). This is the central-government-only ratio; T19 covers the broader national+local ratio.

### 4.5 The special deficit-bond bill: not a contradiction, but a scope limit

- D2 (26 Dec 2025): the PM asks for passage of "the budget and related bills, including the tax reform bills and the bill on special provisions concerning issuance of government bonds."
- D3 (20 Feb 2026): "Regarding the issuance of special deficit-financing bonds, we will submit a required bill separately to the Diet for deliberation."
- D5 (Note 2): "The current Special Deficit-Financing Bond Law, which will expire at the end of FY2025, stipulates a five-year basis for issuing special deficit-financing bonds. Therefore, the government is considering submitting a bill to establish a basis for issuing special deficit-financing bonds for another five years."
- T1/T2 (19–20 Oct 2026): Takaichi explicitly says she does not reject bond issuance "itself from the perspective of overall budget compilation," while maintaining no special deficit bonds for the food tax cut.

**Assessment.** The record supports a narrow reading of the "no deficit-financing bonds" pledge (tax-cut funding), not a budget-wide "no deficit bonds" claim. The two statements are compatible once the object is specified. What the record does *not* show is how the FY2027 budget will treat the expiring law, or whether the food-tax-cut funding will in fact avoid special deficit bonds in the FY2027 budget. The pledge is about the financing source; the FY2026 base budget still runs a ¥22.9T special deficit-bond issuance.

### 4.6 Symmetry: why the FY2026 budget can be read as disciplined

The strongest disciplined reading (for the symmetry memo) is: (i) new JGB issuance fell below ¥30T for a second year, from ¥28.647T in FY2025 to ¥29.584T in FY2026 (a rise in yen, but below the threshold); (ii) bond dependency fell to 24.2%, the lowest in 27 years; (iii) the general-account PB turned positive (+¥1.34T), first time since FY1998; (iv) the government is extending the special deficit-bond law only with Diet deliberation; (v) the debt/GDP ratio is projected to fall (D5, T19); (vi) the tax cut is temporary (two years) and paired with targeted cash benefits; (vii) the 30-year auction on 8 Dec drew strong demand (T8, T9); (viii) real wages have been positive for ten months (T35). These are genuine and should not be dismissed.

The counter-reading is equally in the record: the PB surplus is pre-interest; the fiscal balance is still in deficit by ¥11.7T; the debt stock is rising (T19: ¥1,199.9T in FY2022 to ¥1,293.0T in FY2026); the ratio improvement depends on nominal GDP growth; interest costs are already up ¥2.51T; and the FY2027 budget faces the food-tax-cut cost, the security-spending path, and higher rates. The "declared" doctrine explicitly allows temporary PB deterioration and relies on growth to validate the debt path (D1, D7).

---

## 5. Theme 3 — The two-year food tax cut

### 5.1 Enactment and legislative arithmetic

- Cabinet approved the bill on **9 Oct 2026** (T22).
- House of Representatives passed it on **6 Nov 2026**, with **all opposition parties voting against** (T20, T21).
- The upper-house special committee **rejected** it on **11 Dec 2026** (T22).
- The full Senate passed it on **14 Dec 2026** by **126–117** (T20, T21, T23). It is the **first time since 1979** that a government-sponsored bill rejected by an upper-house committee went on to pass the full chamber (T21, T22, T23).
- The winning coalition was LDP + Japan Innovation Party + **four independents** + the **Conservative Party of Japan** (T21). The ruling bloc "falls just short of a majority" in the upper house (T21); Xinhua says the ruling coalition "lacks a majority" there (T20).
- Takaichi was in **Miami for the G20 summit** on 14 Dec; she posted on X that the tax cut would be "appreciated by future generations" and pledged sufficient funding for social security during the two years (T21, T23).

**Political context:** the LDP–JIP coalition won 352 of 465 lower-house seats in the 8 Feb 2026 election (LDP alone 316), giving it more than a two-thirds lower-house majority (T45). That is why the lower house passed the bill with all opposition against, while the upper house required cross-party support. Takaichi had first proposed a two-year consumption-tax suspension in January 2026 while announcing a lower-house dissolution and snap election the following month (T21, T23). The February election was the first February lower-house election since 1990 (T45).

### 5.2 What the law does

- **Rate:** consumption tax on food and non-alcoholic beverages (excluding dining out) falls from **8% to 1%** for **two years from April 2027** (T20, T21, T23).
- **Dining in** at restaurants remains at the standard **10%** (T20, T21, T23).
- **First cut since 1989** (when the tax was introduced) (T20, T21, T23). The reduced 8% rate for food was introduced in 2019; the standard rate is 10% (T21).
- **Cash benefits:** a new income-linked "working individual burden relief support benefit" (就業者負担軽減支援金) (T22, T24). Eligibility is about **34 million people**, roughly **60% of the working population**, with annual incomes of **¥560,000–¥4.8 million** (T20, T21, T23). The lower bound is tied to the employment-insurance eligibility threshold (¥560k); the upper bound is ¥4.8M (T22). Eligible individuals receive **up to ¥25,000 each in FY2027 and FY2028**, rising to **¥100,000 from FY2029**, with **additional payments based on dependent children** (T21, T23). Kyodo (7 Dec; canonical T15) reports **up to ¥100,000 a year per eligible worker plus ¥40,000 per child** from FY2029, and a dual-income family with two children could receive up to **¥280,000** annually. The Yomiuri (15 Dec; canonical T14) frames the split as: the tax cut is **temporary**, while the benefit system is a **permanent** policy.
- The government says the cut plus benefits will **"effectively eliminate eligible households' entire tax on food and nonalcoholic drinks"** (T23) or make the burden **"effectively zero"** (T22).
- The government says it will **monitor whether the tax cut is passed through** to lower prices and will support small-scale farmers and restaurants concerned about the impact (T20, T21, T23).

### 5.3 Cost and funding — the central open question

- **Tax-revenue loss:** about **¥10 trillion over two years** (≈US$62bn), attributed to Kyodo (T20, T21; T4/T5 call it the "roughly ¥10 trillion cost of cutting the consumption tax on food for two years"). Kyodo also describes it as "the estimated 10 trillion yen ($62 billion) in lost revenue over two years" (T21).
- **Alternative annual costing:** Asahi (14 Dec; canonical T4) reports the cut reduces revenue by **≈¥4.3 trillion a year** (≈US$26.6bn), equivalent to about **¥36,000 per person** on a simple calculation, and that **≈¥5 trillion a year** is needed for the cut and the support payments together. JRI (8 Dec; canonical T13) expects the full-scale benefit from FY2029 to cost **in the high ¥2 trillion range annually** and to require a **permanent funding source**; it estimates the 2027 tax cut plus advance benefits at **≈¥4.2T**. These are think-tank/media estimates, not an official consolidated cost.
- **Benefit outlay:** Nikkei reports the total benefit outlay is assumed to be **"in the upper ¥2 trillion range per year"** (年2兆円台後半) (T24, paywalled), consistent with JRI (canonical T13). If correct, the **gross** cost of the tax cut plus benefits over two years would exceed ¥10T. This is an estimate, not an official consolidated cost figure; the government sources reviewed do not give a combined total.
- **Funding:** the government "has yet to identify how to offset" the lost revenue and "plans to detail its funding strategy in its fiscal 2027 budget by the end of this year" (T21; T20 says "has yet to specify"; T22 says the ¥10T funding remains unclear and will be clarified when the FY2027 budget is compiled at year-end). The FX-reserve plan was announced on 7 Dec as a potential source (T4, T5), but Katayama said the government would "carefully consider which funding sources to link to which policies" (T5), and no allocation to the tax cut was specified as of 14 Dec.
- **Katayama's public line:** "there is no need to worry about funding the tax cut," while pledging to keep bond issuance within levels that maintain market confidence and to "steadily and visibly reduce" the debt-to-GDP ratio (T21). This echoes D1's "no need for concern."
- **Pass-through and restoration risk:** Xinhua reports analysts questioning whether the cut will be fully passed on and warning that restoring the rate after two years could face resistance (T20). A restaurant operator told Kyodo restaurants would "be the only ones getting the short end of the stick" (T21). The government will monitor prices (T21, T23).
- **Permanence and distribution:** JRI argues the broad tax cut benefits higher-income households more in absolute yen (canonical T13); the Yomiuri says the benefit is permanent and that securing its funding is the harder challenge, warning that unsecured funding could push interest rates higher (canonical T14). The FX surplus transfer is a two-to-three-year device, not a permanent revenue source (T4, T5; canonical T13).
- **Opposition critique:** the CDP called for across-the-board or permanent cuts and questioned benefit design/eligibility; CDP leader Mizuoka urged help for the restaurant industry and measures for when the tax rises again, and called the plenary reversal "unbecoming of the Senate" (T21).

**Bottom line:** the record shows a law enacted with a two-year sunset, a large tax loss (~¥10T over two years; ~¥4.3T a year per Asahi), an additional benefit programme (amounts specified; aggregate outlay estimated at ~¥2T+/yr by Nikkei/JRI, with ~¥5T/yr needed for cut plus support per Asahi), and **no specified funding mix** as of the case date. The FX-reserve plan is a *possible* source, not an enacted financing law or an allocated amount. From FY2029 the benefit becomes permanent while the tax cut expires — the asymmetry at the heart of the funding problem (canonical T13, T14).

---

## 6. Theme 4 — The FX-reserve surplus plan

### 6.1 What was announced, when, and by whom

- Takaichi announced on **Monday 7 December 2026** that Japan would transfer the **entire annual surplus** from the Foreign Exchange Fund (外為特会) to the general account "in the coming years" (T4, T5). It was reported on **8 December** by Bloomberg (T4, T5) and other outlets; the Lead's "8 Dec plan" is the reporting date. Finance Minister Katayama spoke on Tuesday 8 Dec (T4, T5).
- The transfer would occur **over the next two to three years** and would require **relaxing the current rule requiring at least 30% of the surplus to be retained in the fund** (T4, T5).
- The government previously bypassed that requirement in **2023** to help fund expanded defense spending, then **reinstated it a year later**; the government secured about **¥3.1 trillion** from the account in **FY2023** to help fund a five-year military build-up, bringing forward part of the transfer (T4, T5).
- The fundraising needs cited: **defense spending**, a **temporary sales tax cut**, the **14-year growth strategy**, and **rising debt-servicing costs** (T4, T5). Bloomberg frames the move as helping Takaichi "honor a pledge not to issue deficit-financing bonds to cover the roughly ¥10 trillion cost of cutting the consumption tax on food for two years" (T4); it does not report an allocated amount for the tax cut.

### 6.2 The fund's size and surplus

- Assets: about **¥198 trillion (≈US$1.2 trillion)** as of **March 2026**, per the Finance Ministry (T4; T5 says "about 198 trillion yen in assets as at March").
- Surplus income: about **¥5.1 trillion for the fiscal year**, "largely from foreign asset holdings and intervention profits" (T4, T5).
- Yen effect: "The yen's prolonged weakness has helped bolster Foreign Exchange Fund earnings in yen terms, with the currency depreciating from around 120 per dollar in the spring of 2022 to around 160" (T4; T5 similar). This is a valuation/translation channel, not necessarily realised cash income.
- Rule scope: "The rule only applies to surplus money in the account and will have limited impact on Japan's firepower for intervention" (T4, T5). This is a crucial distinction from the separate question of reserve depletion through intervention (see §6.4).

### 6.3 The Dec 8 plan vs the Dec 14 "yet to specify" — a conflict at the level of funding allocation, not necessarily of fact

The Lead's brief asks about a conflict between the 8 Dec plan and the 14 Dec report that the government "has yet to specify how it will make up the shortfall." The record supports **both** statements at different levels:

- The 7/8 Dec plan identifies a **funding source** (the FX Fund surplus) and a **policy intention** to transfer the entire annual surplus over 2–3 years. It does not specify the legal instrument, the annual amounts, or how much goes to the tax cut vs defense vs other spending. Katayama's 8 Dec line — "We will now carefully consider which funding sources to link to which policies and come up with a logical and reasonable explanation that the public can accept" (T4, T5) — is an explicit statement that the linkage had not been decided.
- As of 14 Dec, the government "has yet to identify how to offset" the lost revenue and plans to detail its funding strategy **in the FY2027 budget by the end of the year** (T21; T22). The reports of the enacted law describe the rate cut and the benefit programme but no specified funding mix (T20–T23).
- Therefore the "conflict" is best stated as: **a candidate funding source was announced on 7/8 Dec, but an allocated, legislated, and budgeted financing plan for the tax cut did not exist as of 14 Dec; the government said it would be settled in the FY2027 budget by year-end.** A report that calls the shortfall "unfunded" without noting the FX plan, or that calls it "funded" because of the FX plan, would each be incomplete.

### 6.4 Intervention firepower vs surplus transfer — two different things

- The FX Fund surplus rule "only applies to surplus money in the account and will have limited impact on Japan's firepower for intervention" (T4, T5). On its face, transferring surplus accounting balances to the general account is not the same as selling foreign-currency reserves in the market.
- **The 2026 intervention record is much larger than the late-July joint action alone.** MOF quarterly data show **Q2 (April–June) ¥11,734.9bn** in yen-buying operations — 30 Apr ¥6,278.7bn, 4 May ¥780.2bn, 6 May ¥4,675.9bn, all solo (T50) — and **Q3 (July–September) ¥15,399.3bn** — 30 Jul ¥7,975.6bn, 31 Jul ¥5,552.3bn, 3 Aug ¥1,871.4bn (T51). The total is **¥27,134.2bn (≈¥27.13T)**, confirmed by Reuters ("27 trillion yen") and Xinhua Finance (T47, T52), and above 2024's full-year ≈¥15T (T52). The "late-July" joint US–Japan action is located within the 30–31 July operations (T51, T14); the yen touched 163.99 before it (T13), fell from 163 to 153 (T14), rose to the 155 range, then weakened again to around 159 by late August (T52). **[post-brief]**
- **Reserves path.** Total reserves were **US$1.287T at end-June 2026** (from $1.306T in May), of which foreign-currency reserves were **$1.091T** (securities $928.58bn; deposits $161.93bn) (T53). The Business Times reports **foreign-currency reserves of $1.09T at end-July** (T13) — the component labels differ across reports, and the month-on-month comparison is affected by settlement timing and valuation, so do not treat $1.287T → $1.09T as a clean cash drawdown. At end-October, foreign-currency reserves were **$985.2B** (T13), and total official reserve assets were **$1.179T** (T53, which also reports FX reserves up slightly from $976.9B in September). **[post-brief]**
- **Channel into the bond market.** Reuters reports that the interventions drew on FX reserves accumulated through past dollar-buying and sharply reduced the outstanding balance of financing bills (FBs) issued through the FX special account, tightening the short-term debt market; MOF was considering cutting 2-year JGB issuance and shifting the equivalent amount to short-term debt (T47, 14 Dec). This is a direct link from intervention and the FX account to JGB issuance and the FY2027 budget — absent from the PM's speeches. **[post-brief]**
- **Market assessment of capacity.** JPMorgan sees little likelihood of intervention in the low 160s given "diminished" capacity following the reserve decline, and even near 164 expects a unilateral, relatively modest operation of a few trillion yen (T13). Infomax reports that market participants assess the capacity of both governments to shrink the market as "significantly diminished" (T14). Mizuho's Masafumi Yamamoto argues the root cause of yen weakness is the Takaichi government's proactive fiscal policy and the BOJ's cautious approach to hikes, so intervention effects are temporary (T52). The yen nonetheless reached the 162 range on 15 Dec (T15), and Katayama repeated that Japan would act decisively if necessary (T15).
- **Caveats.** The ¥27.13T total matches Q2 + Q3; Reuters' 14 Dec "27 trillion so far this year" implies no further intervention between September and 14 December (T47). No official breakdown of gains/losses on the interventions or of the FX Fund surplus into realised vs valuation components is in the record. The late-July action was reportedly the first joint US–Japan intervention in about 30 years (T14), but the US share is not in MOF's data.

### 6.5 Valuation vs realised surplus — the key accounting gap

The record says the ~¥5.1T surplus is "largely from foreign asset holdings and intervention profits" and that yen weakness has "helped bolster Foreign Exchange Fund earnings in yen terms" (T4, T5). It does **not** give:
- a split between realised income (interest, dividends, realised intervention profits) and unrealised valuation/translation gains;
- a multi-year schedule of transfers or the legal instrument for relaxing the 30% rule;
- an official statement of how much of the ¥5.1T would be available for the tax cut;
- whether the transfer would require Diet legislation and, if so, the bill's status.

This is one of the most important gaps for the case. A "surplus" boosted by yen weakness is not the same as a recurring, realised fiscal resource. The FX plan's own logic ties the funding source to the very weak yen that is squeezing households and raising import costs (T6, T15) — a distributional and sustainability tension the record makes visible but does not resolve.

### 6.6 The January 2026 remark (political/interpretive trace)

Yonhap reports (citing Nikkei) that in a January 2026 lower-house speech Takaichi said of yen weakness that it "helps the foreign exchange special account" and is "quite profitable now" (T3; my translation). This is not a ministerial statement and was not checked against the Diet record; it is useful only as evidence that the yen–FX-account nexus was politically salient before the December plan.

---

## 7. Theme 5 — BOJ, rates, inflation, wages and the taper

### 7.1 Policy-rate path

| Date | Action | Vote | Source |
|---|---|---|---|
| Until Dec 2025 MPM | 0.5% guideline | — | T30 |
| Dec 2025 MPM | Raised to 0.75% | — | T30 |
| 16 Jun 2026 | Raised to 1.0% | 7–1 | T25 |
| 18 Sep 2026 | Raised to 1.25% | 7–2 (Asada, Sato dissent) | T26 |
| 30 Oct 2026 | Held at 1.25% | 8–1 (Takata proposed 1.5%) | T27, T32 |
| 17–18 Dec 2026 | **Expected** 1.5% | not decided at case date | T16, T33, T10, T34, T9 |

- Reuters (3 Dec): the BOJ is "all but certain" to raise at the meeting "that concludes on December 18"; a hike would take the policy rate to **1.5%** (T16). Daiwa (8 Dec) expects **1.50% in December 2026 and 1.75% in March 2027** (T33). TradingEconomics (15 Dec) calls it the third 2026 hike, the most in a calendar year in nearly four decades; Sedaily (8 Dec) reports the market expects +25bp; CCTV+ (27 Nov) reports the BOJ has signalled a hike from 1.25% at the 17–18 Dec meeting (T34).
- Takata's Oct 30 dissent proposed **1.5% immediately** (T27), which is evidence that the 1.5% December step is not only a market expectation but was already a Board minority position. The two September dissenters (Asada and Sato) were on the dovish side (T26). Reuters says the Board is split on how far the policy rate is from neutral, and that one or two further hikes in 2027 could take the policy rate to terminal levels of 1.75%–2.0% (T16).
- The Tankan published 14 Dec showed large manufacturers' sentiment at its strongest since 1991, supporting the hike case (T11). The "+27" reading appears in a Chinese market flash, not in the verified T11 text; do not cite the number without a primary Tankan source.

### 7.2 Growth: Q3 contraction vs the BOJ's "moderate recovery" language

- Cabinet Office first preliminary estimate (16 Nov): Q3 2026 real GDP **−0.1% annualised**, **−0.02% q/q** (T36).
- Reuters: the economy "contracted in the third quarter due to soft consumption" (T16).
- BOJ's 18 Sep statement (before the Q3 release): "Japan's economy has recovered moderately, although some weakness has been seen in part, partly due to the impact of the situation in the Middle East" (T26). The 30 Oct Outlook continues to expect "moderate" growth, underpinned by AI-related demand and government measures, while being pushed down by higher energy and raw-material prices (T28).
- **Flag:** the "contracted due to soft consumption" framing is Reuters', not the Cabinet Office release (which Xinhua summarises without attribution). Both are compatible with a shallow contraction in a still-moderate underlying economy, but the case should not treat the BOJ as having declared a recession; its own language was "recovered moderately, although some weakness."

### 7.3 Inflation: what the BOJ actually says

**Data:** Tokyo core CPI (excluding fresh food) **+2.9% y/y in November**, a 16-month high, up from **+2.6% in October**; 9 of 10 major categories rose; electricity **+9.5%**, city gas **+13.7%**, kerosene **+15.5%**; driven by higher energy costs (Middle East tensions), a weak yen, and pass-through; above the 2% target for the third straight month (T34). Nationwide November CPI is due **18 Dec** (T34).

**BOJ language (important nuance):**
- 18 Sep statement: "underlying CPI inflation has been **approaching 2 percent**"; risk that it deviates upward above 2% (T26).
- 30 Oct Outlook: "Underlying CPI inflation is at a level that is **generally consistent with the price stability target of 2 percent**"; CPI is likely to be "**clearly above 2 percent**" near term (crude oil, semiconductor/AI demand, yen depreciation) and then move toward around 2% through FY2028; risk that underlying inflation deviates upward above 2% (T28).
- 30 Oct median forecasts: core CPI (ex fresh food) **2.5% FY2026, 2.6% FY2027 (up from 2.4%), 2.0% FY2028**; core-core (ex fresh food and energy) **2.4%, 2.7%, 2.3%**; real GDP **0.7%, 0.7%, 0.8%** (T32).
- Reuters (3 Dec): the BOJ "now sees underlying inflation as having reached its 2% target and expects it to **climb toward 3%** in the coming months" (T16).
- Daiwa (8 Dec): core CPI **+2.5% FY2026, +2.3% FY2027**; energy prices continue to drive inflation; pass-through likely to continue (T33).

**Assessment:** the BOJ's own documents support "underlying inflation around 2%" and "headline/core CPI clearly above 2% in the near term," not "underlying inflation rising toward 3%." The Reuters "toward 3%" is a characterisation of the near-term inflation path (and is consistent with Tokyo core at 2.9% in November), not the BOJ's medium-term forecast. The Lead's brief should attribute "toward 3%" to Reuters or to near-term CPI, not to the BOJ's Outlook. The 2% target has been "reached" only in the October assessment language ("generally consistent"); in September it was "approaching."

### 7.4 Wages and household spending

- October 2026: real wages **+0.9% y/y**, the **10th consecutive month** of growth; nominal wages **+3.6%** to **¥310,699**; household spending **−1.4% in real terms**, the **11th consecutive monthly decline**; two-or-more-person households spent **¥310,784**; utilities **−11.4%**, clothing/footwear **−9.9%**, food and beverages **−0.3%** (T35).
- D1 (5 Oct) claimed: "Japan's rate of price increases at the lowest level of all G7 countries" and "Our rate of increase in real wages has remained positive for eight consecutive months and stands at the highest level in the G7." By December the real-wage run had reached ten months (T35), but the November Tokyo core CPI at 2.9% (16-month high) complicates the "lowest in G7" claim as a current description (T34; the claim in D1 was made in early October).
- **The divergence** — positive real wages for ten months alongside falling real household spending for eleven months — is one of the most important analytical facts in the packet. Possible readings: measured real wages may not capture the cost-of-living experience (especially utilities and food), household spending may be restrained by uncertainty or by prior price-level increases, and the wage gains may be unevenly distributed. The packet does not contain a distributional decomposition; do not assert one.

### 7.5 The JGB taper and the BOJ's balance sheet

- **June 2025 plan** (confirmed in T30): reduce monthly JGB purchases by about **¥400bn per calendar quarter until January–March 2026**, then by about **¥200bn per quarter from April–June 2026**, so monthly purchases would be about **¥2T in January–March 2027**.
- **June 2026 plan** (T29): maintains that reduction path until January–March 2027 (about ¥200bn per quarter); **from April 2027** monthly purchases about **¥2T**; flexibility to increase purchases if long-term rates rise rapidly; market functioning and predictability are the stated aims.
- **Pre-reduction level:** nearly ¥6T/month; the March 2027 level (~¥2T) is about one-third of that (T31). T31's chart shows approximate monthly purchases: ¥5.7T (Jul–Sep 2024), ¥4.9T (Jan–Mar 2025), ¥4.1T (Jul–Sep 2025), ¥3.3T (Jan–Mar 2026), ¥2.9T (Apr–Jun 2026), ¥2.7T (Jul–Sep 2026), ¥2.5T (Oct–Dec 2026), ¥2.3T (Jan–Mar 2027), ¥2.1T (Apr–Jun 2027) — quarter labels are approximate; use the plan text for the rule and the chart only for the trajectory.
- **BOJ holdings:** end-March 2026, BOJ held **¥528T of ¥1,150T** JGBs outstanding (~**45.9%**), down ¥49T from June 2024; market participants held ¥623T (+¥95T); issuance rose ¥46T; depository corporations ¥163T (+¥36T); insurance and pension ¥312T (insurance ¥190T, pension ¥122T; +¥15T); others ¥148T; households ¥20T (+¥6T); overseas ¥94T (+¥27T) (T31). BOJ review notes banks' capacity may be constrained by IRRBB rules (T31). See §14 for the memo's alternative shares.
- **Market functioning:** T31 says JGB market functioning has been improving and long-term rates are being formed more freely; it notes the rise in long-term rates is driven to a certain extent by rising underlying inflation. T30 notes long-term rates reached **2.35–2.40% in late March 2026**, the highest since February 1999.

---

## 8. Theme 6 — JGB auction and yields

### 8.1 The 8 December 30-year auction (T8, T9)

| Item | Value |
|---|---|
| Issue | 30-year JGB #92, coupon 4.2%, maturity 20 Sep 2056 |
| Auction / issue date | 8 Dec 2026 / 9 Dec 2026 |
| Competitive bids / accepted | ¥2,051.3bn / ¥462.8bn |
| Lowest accepted price / yield | 103.50 / **3.944%** |
| Weighted average price / yield | 103.68 / **3.931%** |
| Allotment at lowest accepted price | **19.1099%** |
| Non-price-competitive accepted | ¥136.3bn |
| Bid-to-cover (T9) | **4.43x** vs 12-month average 3.62x |
| "Tail" (price gap, avg − lowest) (T9) | **0.18**, vs 0.35 at prior auction |

- **Precision correction to the Lead's brief:** the "tail 19.1%" is the **lowest-price allotment ratio** (19.1099%, T8), not the auction tail. The yield tail (lowest accepted minus average) is **1.3bp** (3.944% − 3.931%); the price gap Sedaily calls the "tail" is 0.18 (average 103.68 − lowest 103.50), narrowing from 0.35 (T9). Both readings indicate firm demand; use the MOF terms for precision.
- On the same day, the **40-year yield fell 10bp to 4.07%** and the **30-year yield fell 8bp to 3.9030%** (T9, citing Bloomberg). These are secondary-market yields after the rally; the auction's clearing yields (3.944% lowest, 3.931% average) are at the auction itself. The rally was attributed to relief that the FX-reserve funding announcement reduced near-term fiscal uncertainty, plus strong auction demand and risk-off sentiment (T9, T10, T5).
- Other demand indicators: annual super-long JGB issuance was cut by **nearly one-fifth** from the previous year's plan; primary dealers told MOF in November that supply-demand conditions had improved (T9); issuance of JGBs for individual investors reached **¥2.03T in November**, the highest monthly level since 2006 (T9).

### 8.2 Yield levels — and a second precision correction

- **8 Dec:** 40y **4.07%**; 30y **3.9030%** (T9).
- **11 Dec:** 10y **2.560%** intraday, the lowest since 12 May (seven months) on risk-off bond buying amid equity weakness (T12; T10 says below 2.55%, lowest since May; T10 also reports the 30y auction and easing fiscal concerns).
- **14 Dec:** 10y **≈2.58%**, recovering from the seven-month low ahead of the BOJ meeting (T11; T32's news stream and a Chinese market flash also put 2.575–2.585% on 14 Dec).
- **Precision correction to the Lead's brief:** "10-year 2.58% on 11 Dec (7-month low)" conflates two days. On **11 Dec** the 10y fell to **2.560%** intraday (lowest since May 12); on **14 Dec** it rose to **≈2.58%**. The 7-month low belongs to 11 Dec; the 2.58% level belongs to 14 Dec (T10, T11, T12).
- Earlier in 2026, long-term rates reached **2.35–2.40% in late March 2026**, the highest since February 1999 (T30). The December 10y level (~2.56–2.58%) is thus below the March high, while the super-long yields (30y ~3.9%, 40y ~4.07%) remain elevated in absolute terms.
- The 10y's decline on 11 Dec is explained by global risk-off/safe-haven demand (equities selling off, concerns about AI-related borrowing costs, and a Fed hike with more tightening signalled) (T10), not by a softening of the BOJ's expected hike. The 30y auction's strength and the FX plan's fiscal relief added to the long-end rally on 8 Dec (T9, T10).

### 8.3 What the auction and yields do and do not prove

- **Do:** the 8 Dec 30-year auction was well subscribed (4.43x, tail 0.18), and yields fell after the FX plan; this is real evidence against a simple "bond vigilantes are rejecting Japan" narrative for that week.
- **Do not:** infer that Japan's funding costs are low or falling durably. The 30y cleared at 3.944% (lowest accepted) and the 40y was 4.07%; the 10y's rally was driven by global risk-off; the BOJ is still tapering purchases and expected to hike; the FY2026 budget's interest bill is rising (D5); and the auction's strength is one data point. The record does not identify who bought at the auction (the bid-to-cover ratio is not an investor breakdown). Retail demand at ¥2.03T in November is a useful signal of household demand for yield, but it is small relative to the stock.

---

## 9. Theme 7 — Debt, current account, energy and the sustainability metrics

### 9.1 Four "debt-to-GDP" numbers, all real, not interchangeable

| Measure | 2026 / FY2026 value | Basis / source |
|---|---:|---|
| IMF general government gross debt (WEO Oct 2026) | **199.4%** | General government, gross; T17, T18 |
| IMF general government gross debt (WEO Apr 2026) | **204.4%** | General government, gross; T19; net debt 134.3% |
| National + local public debt / GDP (Cabinet Office, 30 Jul 2026) | **187.6%** (FY2026 est.; 188.4% FY2025; 202.8% FY2022) | Government target metric; T19 |
| Central-government JGB outstanding / GDP | **165.5%** (FY2026 est.; 168.6% FY2025) | MOF; D5 |

- The **199.4%** figure is the latest (October 2026 WEO) IMF general-government gross-debt projection for calendar 2026. The **204.4%** figure appears in MOF's August 2026 investor materials, which cite the IMF April 2026 WEO for 2026 (T19), and was also cited by Yonhap on 19 Oct (T2; Yonhap's phrasing refers to "last year", so its year label is not reliable). The move from 204.4% to 199.4% is a WEO-vintage update, not evidence of a change in the underlying debt stock. Use the WEO vintage with the label.
- The government's own **target metric** is the national-and-local public-debt/GDP ratio, estimated by the Cabinet Office at **187.6% in FY2026** (down from 188.4% in FY2025 and 202.8% in FY2022) (T19; the target language is in D7/D1). This is the ratio that "stable decline" refers to.
- The **debt stock is rising even as the ratio falls**: the national+local debt balance rises from **¥1,199.9T (FY2022)** to **¥1,293.0T (FY2026)**, while nominal GDP rises from **¥591.7T to ¥689.3T** (T19). The ratio decline is therefore heavily dependent on nominal growth; it is not evidence of principal reduction. This is a key symmetry/contradiction point: "debt-to-GDP is falling" and "debt is increasing" are both true.
- D5's JGB/GDP path (168.6% → 165.5%) uses the government's economic outlook (nominal GDP ¥691.9T for FY2026) and a narrower debt scope; T19's 187.6% uses the Cabinet Office's July 2026 estimates (¥689.3T) and a broader scope that excludes reconstruction/GX/AI-semiconductor measures. Both are official, but they answer different questions.
- **Net external assets** were **¥562T** at end-2025 (T19). This is an economy-wide external position (government + corporates + households), not a pool available to repay government debt; it should not be netted against gross debt without saying so.

### 9.2 Fiscal balance, interest and the stock

- D5: FY2026 "Fiscal Balance Deficit" of **¥11.7T** (interest payments minus primary balance).
- Interest payments: **¥13,037.1bn** (+¥2,514.2bn); redemption: **¥17,889.8bn** (D5).
- The government's declared response to higher rates is the self-correction/flexibility clause and "appropriate control" of annual issuance (D1); it does not announce a consolidation package in response to the December yield moves. The FY2027 budget is the next decision point (T7).

### 9.3 Current account and the energy import bill (T6)

October 2026 (released 8 Dec):

- Current account surplus **¥1,903.4bn**, down **¥771.2bn** y/y; the surplus narrowed "because the trade balance turned into deficit" (MOF summary; my translation).
- Trade balance **−¥542.1bn** (from a surplus a year earlier); exports **¥11,348.2bn (+17.0%)**; imports **¥11,890.3bn (+22.8%)**.
- Services balance **−¥327.0bn**; primary income **¥3,214.9bn** (down ¥174.1bn); secondary income **−¥442.5bn**.
- Customs-basis imports **¥12,246.2bn (+21.6% in value; volume −0.2%, price +21.9%)**; **crude oil imports +¥480.6bn (+60.5%), volume −0.7%**; crude oil price **US$113.93/bbl (+53.2% y/y)**, **¥113,095/kl (+61.7%)**.
- Implication: the trade deficit is a price/energy phenomenon more than a volume phenomenon (import volume flat/slightly down; prices up sharply; crude price +53.2% in dollars). The weak yen raises the yen cost of dollar-priced energy (T6), while real wages and household spending (T35) are squeezed by utilities and food. This is the distributional backdrop to the food tax cut and the yen intervention debate.

### 9.4 The "cheap yen" fiscal dividend vs household cost

The record shows both sides:
- Yen weakness raises yen-term earnings of the FX Fund (T4, T5); Takaichi's January 2026 remark called it "quite profitable" for the FX special account (as reported, T3).
- Yen weakness raises import prices and household costs (T6, T34, T35), and has prompted intervention warnings (T13, T15).
- The FX-reserve surplus plan uses the first channel to fund spending; the same weak yen is what the government is trying to stop through intervention (T13, T15). This is a genuine policy tension, visible in the record without needing to infer motives.
- The tension is costly: Japan spent **¥27.13T** on yen-buying intervention in 2026 (T50–T52), drawing down reserves (T47, T53); Mizuho's Masafumi Yamamoto argues the root cause of yen weakness is the **proactive fiscal policy** itself plus the BOJ's cautious hiking, so intervention is only temporary (T52). The record thus contains a feedback loop — weak yen boosts the FX surplus that funds the fiscal stance, while the fiscal stance and the weak yen reinforce each other, and the government spends reserves to slow the yen's fall — without any official acknowledgement that this is the mechanism.

---

## 10. Theme 8 — The security-spending path (reported, not final)

### 10.1 The FY2026 baseline

- FY2026 **security-related spending** was about **¥10.6T**, comprising **≈¥8.8T defense** and **≈¥1.8T other** (T40; T41 puts the "other" at ¥1.79T for the Japan Coast Guard, R&D etc.; Defense Minister Koizumi, April 2026).
- The **Defense Buildup Program (DBP) expenditure budget** for FY2026 is **¥8,809bn**, with a **¥8,261bn** contract budget (D6); the MOF's "National Defense" line is **¥8,984.3bn** (D5). "Defense" is thus ¥8.8T on the DBP basis and ¥8.98T on the national-defense line; the ¥10.6T security-related total includes other items.
- The 2%-of-GDP defense budget goal was **brought forward to FY2025** using initial plus supplementary budgets; the review of the three strategic documents had already started (D6).

### 10.2 The reported 3% path

- The government planned to set a target of **3% of GDP for annual security-related spending by FY2031** in the revised **National Security Strategy** and two other documents (the "three security documents"), to be updated by **end-2026** (T37, citing Yomiuri 10 Dec).
- The 3% target is calculated against **FY2026 GDP**; based on Cabinet Office July projections, security-related spending would reach about **¥20.6T in FY2031**, nearly double the current level (T37, T40).
- Five-year defense and related spending from FY2027 was reported to **exceed ¥80T** (Kyodo, 11 Dec; T37) and defense alone to exceed **¥60T** (Yomiuri; T37) — pre-announcement figures. On **11 Dec 2026**, Takaichi announced **≈¥66.3T for defense over FY2027–2031**, plus **≈¥23T for defense-related costs**, together **≈¥90T** and roughly 3% of GDP over the plan (T38, T39, T42). The dollar conversion is reported as **US$411B** (T39) or **US$413B** (T38); the difference is an FX-conversion artifact.
- Comparison: the current five-year plan (FY2023–27) is **¥43T** (T37, T38, T39); Nikkei reported the government had earlier planned ¥50–60T for defense, while some LDP members pushed ~¥80T (T38).
- The **US State Department** welcomed the plan as putting Japan "on track for 3.5% by 2035," framing the 3% as "core defense in 2031" (T39). That is the US interpretation, not the Japanese documents' wording ("security-related spending").
- **Funding outline [post-brief].** Kyodo (11 Dec; T49) reports that, besides spending reform and revenue growth, Takaichi mentioned considering tax measures such as **future corporate tax hikes by end-2027**; related spending includes **≈¥2–3T for strengthening the industrial base** and **≈¥20T for public infrastructure and energy supply-chain security**; the FY2031 DBP object expense is **≈¥13.5T**; the government aims to secure **≈¥3.7T in FY2031** through budget-formulation reform, higher-than-expected existing tax revenue, continued spending reform and temporary non-tax revenue, with **≈¥0.9T more possibly from tax measures**. Bernama-Kyodo (12 Dec; T48) confirms the revenue-raising measures are to be considered by **end-2027**, that **corporate tax hikes are not ruled out**, that the plan falls short of the US's 3.5% target, and that Takaichi says the spending was calculated bottom-up rather than to hit a predetermined GDP percentage; FY2025 nominal GDP was ≈¥680T. This is a funding *outline*, not a final decision; details are to be discussed in the ruling-party tax commission.

### 10.3 Status on 16 December 2026: not final

- On 11 Dec, Takaichi received the report of the expert panel on revising the three security documents and announced the ¥66.3T/3% figures (NHK T42; Xinhua T37; Kyodo T44 context).
- The documents themselves were **not final** as of 16 Dec. NHK (16 Dec, 18:45) reported that LDP and JIP working teams were still negotiating, with disagreements over the handling of the **non-nuclear three principles** and whether to possess **nuclear submarines**; no conclusion on 16 Dec; cabinet approval targeted **within the week** (T43). On 15 Dec Takaichi briefed President Trump in Miami (~35 min) on the revision and declined to say whether a defense-spending increase was discussed (T44).
- The FY2027 defense budget was expected to be submitted to the Cabinet for approval in the week of 14–18 Dec (this timeline was in the CNA report; not included in the packet, but consistent with T43); the overall FY2027 budget was not approved as of 16 Dec (T7; T21).
- Funding: a funding outline now exists (T48, T49): revenue-raising measures including possible **corporate tax hikes** are to be considered by **end-2027**; FY2031 funding is sketched as ≈¥3.7T from budget reform/above-forecast existing tax revenue/spending reform/temporary non-tax revenue plus ≈¥0.9T possible from tax measures. It is not a final decision, and no legislation is in the record. D1's general doctrine says funding comes from growth and "without relying on deficit-financing bonds" (in the tax-cut context); the FY2026 budget includes a **special income tax related to defense** (D3) and **¥2,132.6bn "Revenue for Defense Build-up"** (D5), plus a special corporation tax for defense (¥576.0bn in the D5 chart). The missing piece is how the permanent/long-run funding will be legislated after 2027 and whether the corporate-tax option will be used.

### 10.4 Fiscal significance

The ¥90T five-year total implies an average of **¥18T/year** in defense + related spending, versus ¥10.6T security-related in FY2026; the 3% FY2031 level is about **¥20.6T** (T37). Even allowing for nominal GDP growth, this is a large, multi-year upward path running alongside the two-year tax cut, rising interest costs, and the BOJ's tightening. The record establishes the announced numbers and a funding outline (revenue measures by end-2027; corporate tax option open; ¥3.7T + ¥0.9T in FY2031); it does not establish that the plan is affordable or that it will be fully implemented. The three documents and the FY2027 budget are the next verification points.

---

## 11. Theme 9 — Political context and legislative arithmetic

- **Government:** Takaichi cabinet (took office October 2025; first anniversary 21 Oct 2026 — T3); LDP–Japan Innovation Party coalition.
- **Lower house:** 8 Feb 2026 election: LDP–JIP 352 of 465 (>2/3); LDP alone 316 (from 198); JIP 36; the Centrist Reform Alliance (CDP + Komeito) collapsed from 172 to 49 (T45). Takaichi called the election while proposing the two-year food-tax suspension in January 2026 (T21, T23).
- **Upper house:** the ruling coalition lacks a majority (T20, T21). The food-tax bill was rejected by the upper-house special committee on 11 Dec, then passed the full chamber 126–117 on 14 Dec with support from four independents and the Conservative Party of Japan (T21, T22, T23). This is the first such committee-to-plenary reversal for a government bill since 1979 (T21).
- **Opposition:** all opposition parties voted against in the lower house (T20, T21); the CDP called for permanent/across-the-board cuts, questioned benefit design, and criticized the reversal (T21). Komeito criticized the October flip-flop on deficit bonds (T3).
- **Takaichi's style/risk:** the October 19–21 sequence — a Diet answer that seemed to open the door to deficit bonds, an evening X clarification, an October 20 lower-house re-clarification, and opposition criticism — is a documented "clarification after clarification" episode (T1, T2, T3). This matters for how the "declared" record should be read: statements are sometimes narrowed or re-scoped after market and political reaction. The December FX and tax-cut announcements should be read with the same caution.
- **Approval:** Yonhap (21 Oct) reports Takaichi's approval around 50%, relatively high for a similar tenure (T3); this is a single report, not a polling series.

---

## 12. Source conflicts, ambiguities, and precision corrections (summary table)

| # | Lead's brief / common shorthand | What the record shows | Sources | Assessment |
|---|---|---|---|---|
| 1 | "8 Dec FX-reserve plan" | Takaichi announced **Mon 7 Dec**; reported 8 Dec; Katayama commented 8 Dec | T4, T5 | Date is reporting date, not announcement date |
| 2 | "8 Dec plan" vs "14 Dec yet to specify funding" | Source identified (FX surplus) but allocation/legislation not decided; funding strategy to be detailed in FY2027 budget by year-end | T4, T5, T20, T21, T22 | Both true at different levels; not a flat contradiction, but no allocated financing plan existed on 14 Dec |
| 3 | "No deficit-financing bonds" | Scoped to tax-cut funding; FY2026 budget still has ¥22.868T special deficit bonds and a five-year law extension bill; Takaichi says she does not reject bond issuance overall | D1, D2, D3, D5, T1, T2 | Not a contradiction once the object is specified; do not read as "no deficit bonds at all" |
| 4 | "10y 2.58% on 11 Dec (7-month low)" | 10y fell to **2.560% intraday on 11 Dec** (lowest since 12 May); **≈2.58% on 14 Dec** | T10, T11, T12 | Split the two days in the brief/report |
| 5 | "30y auction tail 19.1%" | 19.1099% = **allotment at lowest accepted price**; yield tail ≈1.3bp; price gap 0.18 vs 0.35 | T8, T9 | Relabel; "tail" in T9 is the price gap |
| 6 | "Yen ~160–161" | 160.87 (1 Dec); past 160 (3–8 Dec); ~161.9, then **162 range (15 Dec)** | T13, T15 | Use "160–162" or date the level |
| 7 | "BOJ sees underlying inflation at 2% and rising toward 3%" | BOJ Oct Outlook: underlying inflation **at ~2%**; CPI **clearly above 2%** near term, toward ~2% through FY2028; core CPI forecast 2.5/2.6/2.0; Reuters says "toward 3%" | T16, T26, T28, T32 | Attribute "toward 3%" to Reuters/near-term CPI, not the BOJ's medium-term forecast; Sept was "approaching 2%" |
| 8 | "Gross debt 199.4% (IMF WEO Oct 2026)" | Correct for Oct 2026 WEO; **202.9%** for IMF Article IV (3 Apr 2026; data as of 2 Mar 2026); **204.4%** for Apr 2026 WEO (MOF Aug 2026; Yonhap Oct 19); government target metric **187.6%**; JGB/GDP **165.5%** | T46, T17, T18, T19, D5, T2 | All real; label the vintage/product and the scope; the brief's 202.9% is the Article IV baseline |
| 9 | "Tax cut ~¥10T" | ¥10T = **tax-revenue loss** over two years; Asahi: ≈¥4.3T/yr tax loss, ≈¥5T/yr needed for cut + support; Nikkei/JRI: benefit outlay high ¥2T+/yr; no official consolidated cost | T20–T24; canonical T4, T13, T14 | Gross cost likely >¥10T; do not present ¥10T as total programme cost; estimates are media/think-tank |
| 10 | "Security ~¥90T over 5 years" | ¥66.3T defense + ¥23T related (announced 11 Dec); earlier ¥80T+ and >¥60T reports; prior plan ¥43T; US says "3% core defense by 2031, 3.5% by 2035"; funding outline: revenue measures by end-2027, corporate tax hike not ruled out, FY2031 ≈¥3.7T + ≈¥0.9T | T37–T42, T39, T48, T49 | Not final; distinguish defense vs security-related; dollar figures $411B vs $413B are conversions; funding is an outline, not a decision |
| 11 | "FY2026 security-related ¥10.6T (¥8.8T + ¥1.8T)" | ¥10.6T (Yomiuri); DBP ¥8,809bn; national-defense line ¥8,984.3bn | T40, T41, D5, D6 | Definitional differences; use the DBP figure for "defense" |
| 12 | "Q3 GDP contracted due to soft consumption" | Cabinet Office: −0.1% annualised, −0.02% q/q; Reuters attributes to soft consumption; BOJ Sept language "recovered moderately, although some weakness" | T36, T16, T26 | Shallow contraction; attribution is Reuters; BOJ did not declare recession |
| 13 | "FY2026 budget ¥122.31T / bond spending ¥31.28T / FY2025 ¥115.2T" | Exact: ¥122,309.2bn; national debt service ¥31,275.8bn; FY2025 initial ¥115,197.8bn | D5, D3 | Confirm exact; rounding fine |
| 14 | "Debt-to-GDP ratio target" | Qualitative target: "stable decline" of national+local debt/GDP (D7); no numeric target; PB managed over multiple years, temporary deterioration allowed | D1, D1-JP, D7 | Do not imply a numeric ceiling |
| 15 | "Takaichi 19 Oct X clarification" | Committee session 19 Oct; X post 19 Oct evening; Infomax says "previous day's" relative to 20 Oct publication; Oct 20 lower-house re-clarification | T1, T2, T3 | Date of X post = 19 Oct; committee date 19 Oct per Yonhap |
| 16 | "Security documents revised by end-2026" | As of 16 Dec still in LDP–JIP negotiation; cabinet approval targeted within the week | T43, T44 | Not final on case date |
| 17 | "BOJ hike on 17–18 Dec" | Meeting 17–18 Dec; hike to 1.5% widely expected (and Takata proposed 1.5% on 30 Oct); no outcome as of 16 Dec | T16, T27, T33, T10, T34, T9 | Outcome unknown at case date; label as expectation |
| 18 | "FY2027 budget / funding by year-end" | Basic policy approved 4 Dec; budget not yet approved; funding strategy to be detailed in FY2027 budget by year-end | T7, T21, T22, T4/T5 | Not final on case date |
| 19 | "FY2025 initial budget ¥115.2T" | ¥115,197.8bn per D5; D2 uses 24.9% bond dependency for FY2025 initial | D5, D2 | Exact figure confirmed; the FY2025 initial budget was the enacted initial budget |
| 20 | "FX surplus ~¥5.1T annual" | Described as surplus income "largely from foreign asset holdings and intervention profits"; yen weakness boosts yen-term earnings; no realised/valuation split | T4, T5 | Do not treat as recurring realised cash; gap |
| 21 | "Late-July intervention" / "~¥27T intervention" | 2026 interventions total **¥27.13T**: Q2 ¥11,734.9bn (30 Apr/4 May/6 May; solo) + Q3 ¥15,399.3bn (30 Jul/31 Jul/3 Aug; incl. joint action); reserves total $1.287T end-June (FX $1.091T), FX $1.09T end-July, $985.2B end-Oct; MOF may cut 2y JGB issuance due to intervention-driven short-term debt squeeze | T50–T53, T47, T13, T14 | Not just late July; use the full total and date the components; the "~¥27T" and "$1.287T end-June" memo items are now verified |
| 22 | "Security funding unspecified" | Takaichi says revenue-raising measures incl. possible **corporate tax hike** to be considered by end-2027; FY2031 ≈¥3.7T from reform/above-forecast existing revenue/spending reform/temporary non-tax revenue + ≈¥0.9T from tax measures; related spending ≈¥2–3T industrial base + ≈¥20T infrastructure/energy; FY2031 DBP ≈¥13.5T | T48, T49 | Funding outline exists; no final decision or legislation; detail to be discussed in ruling-party tax commission |
| 23 | "BOJ/JGB holdings shares" | Verified BOJ Review (end-Mar 2026): BOJ ¥528T/¥1,150T ≈45.9%; banks 14.2%; insurance 16.5%; pension 10.6%; overseas 8.2%; memo's 46.7%/15.6%/15.1%/7.6%/7.9%, ¥470T BOJ holdings unverified | T31 | Reconcile date/scope; use T31 or wait for newer official data |
| 24 | "Tankan +27" | +27 is from a Chinese market flash; TE only says strongest since 1991 | T11 | Do not cite +27 without a primary Tankan source |

---

## 13. What the record does not show

**Fiscal / funding**
1. No official breakdown of the FX Fund's ~¥5.1T annual surplus into **realised income vs valuation/translation gains**, and no official estimate of how much comes from intervention profits vs asset yields. No multi-year transfer schedule or legal instrument for relaxing the 30% rule was found; no Cabinet decision or Diet bill on the surplus rule as of 16 Dec.
2. No **allocated financing plan** for the food tax cut as of 14 Dec: no law, budget line, or Cabinet decision specifying how much of the FX surplus (or which other revenue) covers the ~¥10T tax loss; the government said it would be detailed in the FY2027 budget by year-end.
3. No **official consolidated cost estimate** for the tax cut plus cash benefits. The ¥10T is a tax-revenue-loss estimate; ≈¥4.3T/yr tax loss and ≈¥5T/yr including support are Asahi estimates; the ~¥2T+/yr benefit outlay is a Nikkei/JRI estimate. No official distributional-incidence or pass-through estimate; the tax cut does not start until April 2027, so no realised price data exists. JRI's finding that the broad cut benefits higher-income households more in absolute yen is a think-tank analysis, not an official estimate.
4. No FY2027 budget draft or Cabinet approval as of 16 Dec; only the 4 Dec basic policy. No FY2027 debt-service projection reflecting the December yield levels.
5. No official stress test or rule linking the §3.4 "flexible response" clause to specific triggers, instruments, or thresholds.
6. No final decision on the expiring special deficit-bond law or on the FY2027 treatment of the ¥22.9T special deficit-bond baseline.

**BOJ / markets**
7. No BOJ 17–18 Dec decision (after case date); the 1.5% outcome is an expectation. No BOJ statement after 30 Oct in this packet; Ueda's 30 Nov speech was read only through Reuters (T16). No January 2027 Outlook (not yet published).
8. No latest (end-Sep/Oct/Nov 2026) BOJ JGB holdings or investor breakdown; the only verified breakdown is end-March 2026 (T31). The symmetry memo's ~¥470T BOJ holdings and alternative shares are not verified here.
9. No investor breakdown for the 8 Dec 30-year auction; only bid-to-cover and price data. No data on foreign official/private buying at the auction.
10. MOF quarterly intervention data now cover Q2 and Q3 2026 (¥27.13T total), matching Reuters' 14 Dec "27 trillion yen"; the total implies no further intervention between September and 14 December, but no Oct–Dec intervention data is in the packet as such. There is no monthly reserve series after end-October, no official split of the US share in the late-July joint action, and no official profit/loss on the interventions. The "~¥27T" memo item is now verified (T47, T50–T52); the "$1.287T end-June" is total reserves (T53), not FX reserves.
11. No official "who holds JGBs" table for the latest quarter, and no direct evidence on whether banks' JGB demand is constrained by IRRBB in practice (T31 only notes the regulatory caveat).
12. No breakdown of the 10y yield move on 11 Dec by buyer type or JGB maturity; the safe-haven attribution (T10) is a market report, not a flow decomposition.

**Security**
13. No final three security documents as of 16 Dec; no final text to verify the 3% definition, the ¥66.3T/¥23T lines, the nuclear-principles language, or the nuclear-submarine question. The figures are announcements/negotiating positions.
14. A funding **outline** exists (T48, T49): revenue-raising measures incl. possible corporate tax hikes to be considered by end-2027; FY2031 ≈¥3.7T + ≈¥0.9T; related spending breakdown. But there is no final decision, no legislation, no corporate-tax rate/timing, and no post-2027 funding plan; the ruling-party tax commission discussion is not in the record.
15. No FY2027 defense budget as of 16 Dec; no detail on the "special income tax related to defense" beyond D3's mention and the FY2026 revenue lines (D5: ¥2,132.6bn defense build-up revenue; ¥576.0bn special corporation tax for defense).

**Macro / data**
16. No November nationwide CPI (due 18 Dec, after the case date), no November current account/trade data (only October), no Q4 GDP (only Q3 first preliminary), no November wages/household-spending data (only October), no December Tankan detail beyond the headline (T11; not separately sourced).
17. No full breakdown of the October current account beyond T6's summary, and no monthly import-value decomposition by commodity beyond crude.
18. No independent distributional analysis of who bears the weak-yen/energy cost vs who gains from the tax cut and benefits; the record shows aggregate wages/spending and benefit eligibility, not incidence. JRI's claim that the broad cut favours higher-income households in absolute yen and Asahi's ~¥36,000-per-person arithmetic are think-tank/media estimates, not a household-level incidence study.
19. No polling series for Takaichi's approval; only one Yonhap report (~50%, Oct 21; T3).
20. No direct archive of Takaichi's X posts (19 Oct and 14 Dec); they are known through Infomax/Kyodo/Yonhap reporting.
21. No official breakdown of intervention gains/losses, no official realised-vs-valuation split of the FX Fund surplus, and no legal instrument, Diet bill, or multi-year schedule for the 30% surplus-rule waiver as of 16 Dec.
22. No official month-by-month reconciliation of the reserve components (total reserves vs foreign-currency reserves vs securities/deposits) for end-June through end-October; the $1.287T vs $1.09T vs $985.2B labels and settlement timing cannot be fully reconciled from the reviewed sources. No BOJ JGB holdings or investor breakdown after end-March 2026.
23. No final corporate-tax or security-funding decision; no FY2027 defense budget as of 16 Dec; no explanation of how the ¥90T path is funded after 2027 beyond the outline in T48/T49.

---

## 14. Memo-cited / canonical-only items — verification status

**A. Now verified in this session (moved out of the pending list)**

1. **IMF Article IV (3 Apr 2026)** — T46: general-government gross debt **202.9%** of GDP in 2026 → **193.1%** in 2031; general-government primary balance **−1.5%** (2026), **−1.9%** (2027), **−2.0%** (2028), **−2.3%** (2029); overall balance −2.9% (2026); growth 0.8% (2026), 0.6% (2027); food-tax suspension should be "targeted to vulnerable households and firms, temporary, and budget neutral." Data as of 2 Mar 2026. Note the three "gross debt" vintages now in the record: Article IV 202.9% (T46), WEO April 2026 204.4% (T19), WEO October 2026 199.4% (T17/T18). They are different IMF products/vintages and should not be averaged or treated as revisions of one series; use "IMF Article IV (April 2026)" for 202.9%.
2. **Bernama/Kyodo, 12 Dec 2026** — T48: revenue-raising measures (including possible corporate tax hikes) to be considered by end-2027; ¥66.3T core defense, ≈¥90T defense-plus-related, ≈3% of GDP in FY2031; plan falls short of the US 3.5% target; Takaichi says the spending was calculated bottom-up, not to a predetermined percentage; FY2025 nominal GDP ≈¥680T. **Kyodo CN, 11 Dec** — T49: funding outline (≈¥3.7T + ≈¥0.9T in FY2031; FY2031 DBP ≈¥13.5T; related spending ≈¥2–3T industrial base + ≈¥20T infrastructure/energy; corporate tax rationale; ruling-party tax commission).
3. **Reserves/intervention** — T47, T50–T53: 2026 intervention **¥27,134.2bn** = Q2 ¥11,734.9bn (30 Apr/4 May/6 May; solo) + Q3 ¥15,399.3bn (30 Jul/31 Jul/3 Aug; incl. joint); reserves total **$1.287T** end-June (from $1.306T May; FX reserves $1.091T); FX reserves $1.09T end-July; $985.2B end-Oct; official reserve assets $1.179T end-Oct; MOF considering cutting 2-year JGB issuance to ease the intervention-driven FB/short-term debt squeeze. The "~¥27T" and "$1.287T end-June" memo items are therefore verified, with the component-label caveat in §6.4.
4. **Per-child top-up of ¥40,000** — canonical T15 (Kyodo, 7 Dec): up to ¥100,000/year per eligible worker plus ¥40,000 per child; dual-income two-child family up to ¥280,000. Verified by the Lead/symmetry team; in canonical `sources.json` (not re-fetched here). The Kyodo/Bernama 14 Dec reports (T21, T23) say only "additional payments based on the number of dependent children."
5. **"First reduction since 1989" / "47 years since 1979 reversal"** — verified (T20–T24). "First cut since 1989" is 37 years (2026 − 1989), so a "first cut in 37 years" headline is consistent, not a conflict; the separate "47 years" figure refers to the 1979 precedent for an upper-house committee rejection being reversed in plenary.

**B. Canonical-only sources (verified by the Lead/symmetry team; in canonical `sources.json`, not independently re-fetched here)**

- **T4 Asahi (14 Dec):** ≈¥4.3T/year revenue loss, ≈¥36,000 per person on a simple calculation; ≈¥5T/year needed for the cut and support payments; funding not specified; pass-through and rate-restoration warnings. Consistent with the verified ~¥10T over two years (T20–T23) and ~¥2T+/yr benefit outlay (T24; canonical T13).
- **T13 JRI (8 Dec):** full-scale benefit from FY2029 expected to cost in the high ¥2T range annually and require a permanent funding source; the two-to-three-year FX transfer is not permanent; 2027 tax cut plus advance benefits ≈¥4.2T; broad tax cut benefits higher-income households more in absolute yen. Consistent with T24 and the FX-plan analysis in §6.5.
- **T14 Yomiuri (15 Dec):** tax cut is temporary, the benefit system is permanent; securing benefit funding is the harder challenge; unsecured funding could push interest rates higher.
- **T15 Kyodo (7 Dec):** benefit design (¥100,000 + ¥40,000/child; ¥280,000 family).
- **T16 Bloomberg (8 Dec):** 30-year bid-to-cover 4.43 vs 12-month average 3.62 (corroborates T8/T9).

**C. Still unverified / pending**

1. **BOJ/JGB holdings alternative (symmetry memo):** BOJ 46.7%, banks 15.6%, insurers 15.1%, pensions 7.6%, overseas 7.9%; BOJ holdings ¥470T; ~¥2T/month purchases. *Not verified here.* The verified BOJ Review (T31) gives end-March 2026: BOJ ¥528T/¥1,150T ≈**45.9%**; depository ¥163T ≈14.2%; insurance ¥190T ≈16.5%; pension ¥122T ≈10.6%; overseas ¥94T ≈8.2%; households ¥20T ≈1.7%. The memo's numbers likely refer to a different date/scope/source; reconcile before use. The ~¥2T/month purchase level is consistent with T29/T30.
2. Any BOJ JGB holdings or investor breakdown for end-Sep/Oct/Nov 2026; not in this packet.
3. Monthly intervention or reserve data for Oct–Dec 2026; end-November reserves; the US share of the joint action; official intervention profit/loss; any reserve component reconciliation beyond the labels in T13/T53.
4. Official realised-vs-valuation split of the FX Fund surplus; the legal instrument for the 30% waiver; a multi-year transfer schedule.
5. Final three security documents; final corporate-tax decision; FY2027 defense budget; post-2027 security funding; the ruling-party tax-commission discussion.
6. Final FY2027 budget and the tax-cut funding allocation.
7. November nationwide CPI (due 18 Dec), November current account/trade data, Q4 GDP, November wages/household spending.
8. Independent distributional/pass-through studies; realised pass-through after April 2027.
9. The BOJ's 17–18 Dec decision and guidance.
10. Direct archive of Takaichi's X posts (19 Oct and 14 Dec); known through Infomax/Kyodo/Yonhap reporting.

---

## 15. Evidence-first notes for the Lead

**Strongest verified declarations**
- D1/D1-JP: the "Without growth" trio, the no-deficit-bond-for-food-tax-cut pledge, the "no need for concern" line, the debt-to-GDP/stable-decline target, multi-year PB management, and the "markets different from expectations" flexibility clause.
- D7: the actual target language ("stable decline" of debt/GDP; PB as a multi-year indicator; temporary deterioration allowed).
- D2/D3/D5: the FY2026 budget figures and the first-in-28-years PB surplus; the special deficit-bond bill. Canonical D3 = PM 26 Dec 2025 press conference; canonical D4 = MOF budget framework; canonical T3 = MOF fiscal speech.
- D3/D5: the special income tax for defense and ¥2,132.6bn defense build-up revenue; D6: DBP ¥8,809bn.

**Strongest evidence-supported tensions (for the kernel, not conclusions)**
1. **Promise scope:** "no deficit-financing bonds" for the tax cut coexists with ¥22.868T of special deficit-financing bonds in the FY2026 base budget and a five-year extension bill; the October clarification confirms the narrow reading.
2. **Funding announcement vs allocation:** the 7/8 Dec FX-surplus plan is a candidate source, not an allocated or legislated financing plan; the government itself said on 14 Dec that the funding strategy would be detailed in the FY2027 budget by year-end.
3. **Valuation vs income:** the FX surplus is boosted by yen weakness and intervention profits; no realised/valuation split is published. A weak yen that boosts the fund also raises import costs and squeezes households.
4. **Debt ratio vs debt stock:** the government's target ratio falls (187.6% FY2026) while the debt balance rises (¥1,199.9T → ¥1,293.0T) and nominal GDP does the work; interest costs already rise ¥2.51T in FY2026.
5. **Wages vs spending:** real wages +0.9% for 10 months, household spending −1.4% for 11 months; utilities −11.4%, clothing −9.9%, food −0.3%.
6. **Security path vs funding:** ¥66.3T + ¥23T ≈ ¥90T over five years, 3% by FY2031, announced but not final; a funding outline exists (revenue measures incl. possible corporate tax hike by end-2027; ≈¥3.7T + ≈¥0.9T in FY2031) but no final decision or legislation; the three documents were still being negotiated on 16 Dec. **[post-brief]**
7. **BOJ vs fiscal stance:** the BOJ is expected to raise to 1.5% on 18 Dec (having already hiked twice in 2026) while the government runs a "proactive" fiscal stance, a two-year tax cut, and a higher defense path; the BOJ's own outlook has underlying inflation at ~2% with upside risks.
8. **Intervention vs the FX surplus [post-brief]:** Japan spent a record ¥27.13T on yen-buying intervention in 2026 (Q2 + Q3), drawing down reserves, while the FX Fund's yen-term surplus rose with the weak yen and is now proposed as a funding source; MOF may cut 2-year JGB issuance because intervention has squeezed short-term debt (T47, T50–T53). The "weak yen funds the state" and "the state fights the weak yen" channels coexist.
9. **Debt-target metric:** the brief uses the IMF Article IV 202.9% (T46); the government's own target metric is the national+local public-debt/GDP ratio, projected at 187.6% for FY2026 (T19), and the central-government JGB/GDP ratio is 165.5% (D5). If the report says the government "targets" a debt ratio, the target is the stable decline of the 187.6%-type measure, not the IMF 202.9% level.

**What would change the picture**
- The 17–18 Dec BOJ outcome (a 1.5% hike vs a surprise hold; the vote and guidance).
- The FY2027 budget (funding mix for the tax cut; treatment of special deficit bonds; defense budget; debt-service estimate).
- The final three security documents (3% definition; defense/related split; nuclear language; funding).
- Pass-through evidence after April 2027 (not available at case date).
- Any official FX Fund surplus breakdown or legislation; any update to reserves or monthly intervention data beyond the Q2/Q3 totals already verified.
- Monthly JGB holdings/flow-of-funds data after March 2026; investor breakdown at auctions.

**Suggested citation discipline**
- Use exact dates for the FX plan (announced 7 Dec; reported 8 Dec) and the yield levels (10y 2.560% on 11 Dec; ≈2.58% on 14 Dec).
- Attribute "toward 3%" to Reuters/near-term CPI, not to the BOJ's Outlook; attribute "underlying inflation generally consistent with 2%" to the BOJ's October Outlook.
- Label the debt ratio with its source and scope: IMF Article IV (Apr 2026) 202.9%; IMF WEO Oct 2026 199.4%; IMF WEO Apr 2026 204.4%; national+local 187.6%; JGB/GDP 165.5%. The generated brief uses 202.9% (Article IV); if the report discusses the government's "target", note the 187.6% target metric.
- Treat the security figures as announced/negotiating positions until the documents and FY2027 budget are final.
- Treat the ~¥10T tax loss and the ~¥2T+/yr benefit outlay as separate figures; do not sum them into an "official" total.
- Mark the still-pending items in §14C; they are not in either source map.
- The generated brief correctly splits the 10y yield (below 2.55% on 11 Dec; ≈2.58% on 14 Dec) and attributes "toward 3%" to Reuters (T5). The BOJ's own October Outlook wording is "generally consistent with 2 percent" (underlying) and "clearly above 2 percent" near term — prefer that wording if quoting the BOJ directly.

---

## 16. Files and verification log (summary)

- **`sources.json` (canonical, brief-builder map):** 25 entries (D1–D4, T1–T23; canonical T17 and T19 are unused). Created by the Lead at the build stage to match `payload_full.json` / `brief.generated.md`; not written by this researcher. All entries have the canonical keys.
- **`sources.research.json` (research map):** 61 entries — 8 declared (D1, D1-JP, D2–D7), 53 traces (T1–T53). This is the fuller map this file's body cites; it includes the Lead's canonical-only sources as T46–T53 and many supporting official/BOJ/MOF documents. All six canonical keys present; no duplicate IDs; no Google search links.
- **`research-notes.md` (this file):** cites research-map IDs; §0.1 is the crosswalk to the canonical brief map. It was updated after the brief was generated; **[post-brief]** marks facts not in the brief.
- **Verification method:** direct HTTP fetch and text extraction for HTML pages; PDF download and text extraction (pypdf; MOF PDFs required empty-password decryption); Japanese/Korean/Chinese pages read in the original; IMF Article IV fetched via web_fetch. Paywalled/excerpted: T12, T24 (paywalled); T17, T39, T40, T41, T42, T43 (excerpt/partial); Yomiuri T40/T41 returned partial/blocked pages, cross-checked against T37 and T48; Nikkei T12/T24 read from search-result excerpts.
- **Post-brief additions (verified after the Lead generated the brief, 16 Dec ~18:32):** MOF Q2/Q3 intervention data (T50, T51) and total ¥27.13T (T47, T52); reserves end-June $1.287T and end-Oct official reserves $1.179T (T53); MOF 2-year JGB issuance / FB squeeze (T47); IMF Article IV (T46); Bernama/Kyodo funding timetable (T48); Kyodo CN funding arithmetic (T49); BOJ rate-path statements (T25–T30); BOJ Oct Outlook (T27/T28/T32); debt-metric nuance (T19); 2026 election arithmetic (T45).
- **Still unverified/pending:** §14C.
- Nothing in this packet is a forecast by the researcher; all forward-looking statements are attributed to their sources and labelled as expectations or plans.
