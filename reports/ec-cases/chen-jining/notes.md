# Research and analysis packet — Chen Jining / Shanghai / Nvidia periphery

**Prepared for:** EC Kernel case `chen-jining-2026`, 17 December 2026; **revision r2** after the independent critic review (`EC Kernel/reviews/critic-chen-jining.md`).
**Analyst / essayist:** Lin Suwen (林素问), pen name.
**Sources:** `sources.json` (ids `S01`–`S62`; 62 sources, 16 recorded conflicts). **Chronology:** `timeline.md`. **Payload:** `payload.json`. **Essay:** `essay.md`.

This packet is the working notebook behind the payload and essay. It separates what the record shows from what analysts infer and what remains Unknown. The kernel checks structure, not truth; nothing here is a finding of guilt.

---

## 0. Two housekeeping notes

**0.1 "What the Duke Sees."** The lead asked whether "what the general saw" refers to `Laozi Inspired Philosophy/Ontology Module/What the Duke Sees.md`. It does. A vault-wide search for "What the General" / "general saw" returns no other file; the only relevant piece is *What the Duke Sees: f1 Is Invariant, f2 Is Where Perspective Lives* (filed as by Glen Trifoci / 林三影, written 2026-06-23). I treat that file as the intended source and refer to it as *What the Duke Sees* throughout.

**0.2 Byline and series.** The earlier DO Kernel persona, Kairos Vale, is male and writes in a "cold ledger, warm blood" revolutionary-audit register. This case uses a different author: **林素问 / Lin Suwen**, female, a diagnostician of institutions. 素问 ("Plain Questions") is the first section of the *Huangdi Neijing* (Yellow Emperor's Inner Classic). The pen name is provisional; no fake biography is claimed. The series is **The Plain Questions — EC Kernel Essays** (not the DO/EC Commentary pipeline, not Kairos Vale). DO Kernel uses DO; EC Kernel uses EC; Lin Suwen is the EC byline. See `author.md`.

**0.3 Revision r2.** Applied the independent critic's R1–R12: 13 Nov (reported 14 Nov) and eleven days; RMB45bn ≈ $6.7bn (Nov 2026 rates); Chen under investigation and replaced, not expelled or formally removed from the Politburo; Huang as former executive/controlling shareholder, with Singapore MHA's adverse finding and Megaspeed's denial; Songjiang hearing listing (media-reproduced; occurrence/substance/link Unknown); causal-framing and attribution fixes; payload fidelity (T1 official account, T7 truth-of-violations, PM7 external selector, distributed residual, E01 convention, mode-step evidence/periodisation, MS7 to core, U14 for claimsComplete); thread labels and method note; brand and methods footer. Remaining open issues are in `critic-review.md` §8 and the final report.

---

## 1. What is actually established (verified / reported / alleged / Unknown)

### Verified (official or legal primary record)

1. On 24 November 2026, Xinhua announced at 19:30 CST that Politburo member and Shanghai party secretary Chen Jining was under CCDI disciplinary review and NSC supervisory investigation for "suspected serious violations of discipline and law" (涉嫌严重违纪违法). No further details were given (S01, S40, S02).
2. The same evening, the Shanghai Municipal Party Standing Committee held an expanded meeting to convey the decision and pledged support (S03).
3. On 7 December 2026, the CPC Central Committee appointed Politburo member and Vice-Premier Zhang Guoqing to concurrently serve as Shanghai party secretary (S09, S10). At the Shanghai citywide leading-cadres meeting that day, Organization Department head Shi Taifeng announced the decision; Zhang and Mayor Zhu Zhongming spoke (S11). Zhang named the "five centres" and called for "high-quality implementation" (高质量抓好落实); Zhu named "high-quality development" and pledged "full support and full cooperation" with Zhang's work (S11). Chen has not been expelled or formally removed from the Politburo; he was replaced as Shanghai party secretary (S01, S09, S11).
4. The 20th Central Committee's Fifth Plenum met 26–29 October 2026, adopted the *Resolution on Certain Major Issues concerning Persevering with Full and Rigorous Party Self-Governance*, and set the 21st National Congress for the second half of 2027 (S12). Zhang Shengmin was added to the Politburo (S13).
5. Chen's career: born February 1964 in Lishu, Jilin; Tsinghua president from January 2012; environmental protection minister from February 2015; acting Beijing mayor from May 2017; Beijing mayor from January 2018; Politburo member and Shanghai party secretary from October 2022 (S06, S07).
6. Xi visited Shanghai's Mo Su Space AI hub on 29 April 2025, accompanied by Chen Jining and then-mayor Gong Zheng (S08).
7. Chen chaired a Shanghai standing-committee meeting on 13 November 2026 (reported 14 November) that included deploying work on 21st Congress delegate elections — eleven days before the announcement (S05, S57); he spoke at a citywide anti-corruption rectification meeting on 16 November (S04); he inspected COSCO Shipping on 19 November, his last publicly reported official activity (S31).
8. On 23 November 2026, the US BIS added seven entities to the Entity List, effective that day, including Megaspeed International Pte. Ltd. and Apex Enterprise Solutions (Singapore) Pte. Ltd., over significant risk of diversion of advanced computing commodities (S23).
9. Bloomberg (27 Nov) reported that a GB300 NVL72 rack was installed at the Yangtze River Delta Project and that Shanghai Shuoyao pledged it as collateral for a RMB96m (about $14m) loan from Shanghai Innovation Bank, per filings (S18, S19, S21; Zaobao S56). The bank's Chinese name is 上海科创银行 and its own English name is Shanghai Innovation Bank (S55); some Chinese reports render it 上海创新银行. A commercial database gives case number (2026)沪0117民初29895号 for the Gao v. Shuoyao hearing (S54 note). Shuoyao said in a public statement that it is one of Megaspeed's service providers, on ordinary commercial terms (S53); Megaspeed rejects reported claims about its supply-chain practices and says Huang left on 30 August 2025 (S59). ABC links the company and the unit to Huang — described as Megaspeed's former executive and controlling shareholder (C4ADS via S60), not its founder — via Chinese corporate records (S17).
10. Reuters (4 Dec) reported that StepFun and Infinigence halted Hong Kong IPO plans and that the CSRC was reviewing Chen-linked tech investments; the Future Industries Fund said some information did not match the facts (S25, S26).
11. Zhu Zhongming was elected Shanghai mayor on 30 September 2026 (S39).
12. Singapore's MHA (12 Nov) records that SPF found insufficient evidence to establish that Huang committed offences relating to possible inaccurate declarations, but assessed that she knowingly provided inaccurate information to police to downplay her role in Megaspeed; she received a stern warning and was barred from re-entry; MHA says she was not investigated for espionage and that investigations into Megaspeed and six others continue (S58).

### Reported, not independently verified

- The Songjiang hearing listing: Gao v. Shanghai Shuoyao Technology, pre-contractual liability, listed for 09:30 on 24 November, Chedun Fifth Courtroom (S20, S54; two independent media reproductions of the court listing agree; the original court notice was not retrieved). That the case connects to the Nvidia rack is ABC's inference (S17), not a court or official statement. The hearing's occurrence, the case's substance and any wider link are Unknown. This is why the kernel emits an IndirectOnlyEvidence warning for this item.
- Shuoyao's public statement that it is one of Megaspeed's service providers and that the relationship is limited to ordinary commercial cooperation (S53); this is the company's own account, not an adjudicated finding.
- The Yangtze River Delta Project's promised RMB45bn investment and nearly 16-hectare footprint (S17); that the rack links to Alice Huang and Megaspeed through corporate filings (S17, S18, S53, S56); the WSJ report that Xi's frustration with Shanghai's AI development helped topple Chen and that AI executives were summoned (S24, S25); the Future Industries Fund's approval of RMB5.3bn by end-April (S25); the Reuters accounts of previous Politburo cases (S14); Zhang Guoqing's retention of the Vice-Premiership (S36); the claim that the Politburo "shrunk by 25 percent" (S27, analysis; four of 24 elected members, not a literal 25% subtraction).
- CNN's report that Shanghai government platforms removed posts mentioning Chen (S30).

### Alleged / unproven

- That Chen committed any of the violations for which he is under investigation. There is no published case detail, no charge, no trial.
- That the inquiry is about Nvidia, Megaspeed, the Shuoyao loan, the AI funds, or the 2027 succession. Every such link is inference by outlets or analysts. WSJ's "Xi frustration" framing is reported via unnamed sources; no official has linked the inquiry to AI (S24).
- US allegations that Alice Huang is a Chinese intelligence asset / foreign agent: the US DOJ/FBI foreign-agent investigation is reported (CBS/Anadolu, S43); she has not been charged. Singapore's MHA found insufficient evidence on the declarations offences, but recorded knowingly inaccurate information, a stern warning and a re-entry bar, and says its inquiry was not about espionage (S58, S44). Megaspeed rejects reported supply-chain claims and says she left on 30 August 2025 (S59, S42). The essay omits private-life allegations entirely; the packet's S56/S60 titles were neutralised for hygiene; she appears only in the documented corporate chain.

### Unknown

- The conduct alleged; when it occurred; whether it predates or postdates the Shanghai AI build-out.
- Whether the central inquiry was triggered by the Nvidia/Megaspeed/Shuoyao phenomena, by a pre-existing audit, or by something else.
- The substance and outcome of the Songjiang case; the CSRC review's status; the future of the StepFun and Infinigence listings.
- The consequences for Shanghai AI investment, bank lending against server collateral, and private AI financing.
- The 21st Congress line-up and whether Zhang Guoqing's dual role ends before it.
- The evidentiary basis and outcome of any US investigation of Huang.

The Unknown list is carried into `payload.json` and becomes the kernel's gap register.

---

## 2. Holons and levels

The analysis treats the macrosystem as the unique root. The tree is analytic, not a claim that the Chinese state literally contains Nvidia or the US Senate. The macrosystem in EC's sense includes language, humans, technology, agriculture and wild nature at the margin; the external technology-and-security complex is a constituent of that macrosystem, not a child of the party. Boundary events that cross from the external complex into the Chinese party-state are modelled as environmental events (`fromHolon: null`) or as detection at the Chinese holon where the phenomenon physically lands (the Shanghai AI/data complex).

**Level convention:** the kernel's canonical convention is root = highest numeric level, children descending (root 4, …, leaves 0); this is analysis-local numbering, not the Self/Dyad/… table in EC Terms. The kernel had a bug here (the check briefly required `child > parent`, contradicting the template); ec-kernel fixed it during this case. See `kernel-feedback.md`.

| Id | Holon | Level | Parent | Function | Tempo (proxy) |
|---|---|---|---|---|---|
| `H00` | Macrosystem (中国/文明 consensus-reality holon) | 4 | — | Holds the shared map (现实) across party, market, technology and foreign actors; absorbs contradictions no lower holon can. | ~10 years |
| `H10` | Party centre — Xi/PSC–Politburo | 3 | H00 | Final selector of cadres and direction; 2027 line-up; buyer of last resort. | ~5 years (Congress-to-Congress) |
| `H20` | External AI/export-control complex | 3 | H00 | Cross-border chip flows, export enforcement, market discipline. | ~1 year |
| `H40` | Foreign analytical complex (Western media, think tanks, Taiwanese scholars) | 3 | H00 | Interprets the case; generates competing because-fields. | ~1 month |
| `H11` | 21st National Congress (2027) | 2 | H10 | Periodic selection/legitimation event; ratifies the next Central Committee and PSC. | ~2.5 years (preparation) |
| `H12` | CCDI / NSC | 2 | H10 | Discipline and supervision apparatus; investigates, re-labels, reports. | ~quarter |
| `H13` | Organization Department | 2 | H10 | Cadre vetting, appointment, announcement; implements the selector's choices. | ~half-year |
| `H21` | Nvidia / Megaspeed / Alice Huang corporate chain | 2 | H20 | Hardware supply and third-country routing; the peripheral commercial variation. | ~month |
| `H22` | US regulators, courts and legislature (BIS, USTR, Senate, DOJ) | 2 | H20 | Export controls, sanctions, hearings, investigations. | ~quarter |
| `H30` | Shanghai party-state complex | 2 | H10 | Local coordination of growth, security and personnel in China's economic core. | ~half-year |
| `H31` | Shanghai Municipal Party Committee (Chen's office) | 1 | H30 | Local direction, discipline, 21st Congress delegate work. | ~month |
| `H32` | Shanghai government / SASAC / Shanghai Guotou / state banks / courts | 1 | H30 | Fiscal, financial and legal instruments; funds and lending. | ~2 months |
| `H33` | Shanghai AI/data complex (Mo Su Space, YRD project, Shuoyao, StepFun, Infinigence, private AI) | 1 | H30 | AI capability, projects, collateral, listings. | ~week |
| `H34` | Shanghai AI funds (Future Industries Fund, AI mother fund) | 1 | H30 | Equity investment in AI and future industries. | ~quarter |
| `H35` | Songjiang District People's Court | 0 | H32 | Adjudicates civil disputes; the sensor where the 24 Nov docket sits. | ~2 weeks |

Tempo is a proxy for the kernel, not a measured clock. The table makes the central point: the inquiry and replacement took *under two weeks* in the political loop, the AI build-out took *years*, and the 2027 selection runs on a *five-year* loop. There is no central clock.

---

## 3. The f-cycles: what each scale was doing

Operational mapping pinned by the kernel (from `Function Space.md`): f0 labelling → f1 detection → f2 because-field → f3 evaluation → f4 selection/action → f5 residual comparison → f6 structural revision/new axis → f7 integration. `fsteps clarified.md` (f3 distributed search; f4 destructive interference) and EC Terms (f3 震/if; f4 离/then) describe the same cycle with different emphases; the kernel's canonical operation is Function Space's. See `kernel-feedback.md`.

### Party centre (`H10`) — the loop that is visibly in motion

**Mapping note (after the independent critic).** The outer cycle's f(6) is the Fifth Plenum (29 Oct 2026); the nested f(4) is the 24 Nov announcement; the 7 Dec appointment is the re-ascent to the saved f(6); f(7) is open. The brief's phrase "f(4)/f(6) public events" should be read as that mapping, not as both events being both modes.

- **f0** labels the relevant variables for 2027: Politburo composition, PSC candidacy, factional networks, policy loyalty, growth performance, corruption risk.
- **f1** detects boundary events: the Nvidia/Megaspeed/US blacklist/Shuoyao/IPO phenomena; the "Tsinghua network" talk; Chen's prominence; the Fifth Plenum's discipline Decision. Which of these actually tripped the detector is Unknown.
- **f2** is *plural*. At least five because-fields are live: (a) CCDI discipline (serious violations, no details); (b) security/export-control (chips diverted through third countries, US blacklist, Senate scrutiny); (c) local growth model (state-backed AI, green channels, collateral loans, IPO pipeline); (d) 2027 succession (PSC contender, springboard, "seven up, eight down", Xi's fourth term); (e) Western analysis (factional purge, Xi's whim, "clearing the ground"). The MS f2 is their union plus systemic reactions, not any one of them.
- **f3** evaluates: loyalty, risk, evidence, precedents (Chen Liangyu 2006; Sun Zhengcai 2017; He/Zhang/Ma 2025–26), the Fifth Plenum's "discipline machine".
- **f4** selects/acts: the inquiry is announced; the replacement is chosen (Zhang Guoqing, a Vice-Premier with industrial/state-asset credentials); the city's cadres re-pledge loyalty.
- **f5** residual: the StepFun/Infinigence IPO suspensions, the CSRC review, the Future Industries Fund's denial, the "do less, stay safer" warning, the still-unfilled CMC seats, the unanswered 2027 question.
- **f6** new axis/structural revision: the Fifth Plenum's discipline Decision has already proposed a revised selection axis — discipline and political reliability as the criterion for the 1970s cohort who must staff Xi's fourth term (Carnegie). The 24 Nov announcement and the 7 Dec replacement are public events where that axis is applied. Whether it becomes a durable rule is Unknown.
- **f7** integration: not complete as of 17 December. H10's `currentMode` is 7 (open snapshot; no wrap closure); the 21st Congress is in the second half of 2027; the case is unresolved; the IPO/CSRC residual is open. The kernel treats this as legitimate.

### Shanghai party committee (`H31`) — the local loop

- **f0** labels: growth, the "five centres", 21st Congress delegates, discipline, AI hub.
- **f1** detects: central signals (Fifth Plenum, Xi's instructions), local incidents, the Shuoyao docket, the WSJ/CSRC scrutiny.
- **f2** (local): continuity of the AI strategy; protect cadres; support Zhang; avoid risk.
- **f3** evaluates: which investments and officials are exposed; which projects are "State-backed" and which are private.
- **f4** acts: the 24 Nov evening expanded meeting pledges support; the 7 Dec cadres meeting pledges cooperation.
- **f5** residual: officials' risk aversion; the private AI sector's "deep freeze" (Zaobao); the fund review; the damaged "Shanghai springboard" brand.
- **f6/f7**: the local cycle is re-labelled around Zhang's leadership; not complete.

### Shanghai AI/data complex (`H33`) — the fast peripheral loop

- **f0** labels: compute, chips, projects, clients, listings, collateral.
- **f1** detects: chip availability and US controls; IPO windows; lender scrutiny; the Songjiang docket.
- **f2** generates: more projects, more green channels, more collateral lending, more listings — the "Shanghai model".
- **f3** evaluates: which firms/projects are state-backed, which are private; which can list.
- **f4** acts: build the Yangtze River Delta Project; pledge the rack; file for IPOs.
- **f5** residual: chips that are "still in boxes" and can't be serviced (per the Senate/ABC reporting); collateral that may be unsellable; listings suspended.
- **f6/f7**: not closed; the firms wait, the CSRC reviews, the banks hold collateral.

### External complex (`H20`/`H21`/`H22`) — the slower security loop

- **f1** detects: chip diversion; Megaspeed's role; the YRD rack; Huang's alleged links; congressional pressure.
- **f2**: export controls, entity listing, hearings, investigations.
- **f4**: BIS listing effective 23 Nov; Senate hearing 3 Dec; USTR refusal to loosen controls 14 Dec.
- **f5** residual: the US–China tariff truce expires 10 Jan 2027; Nvidia's China business; enforcement against third-country hubs.
- **f6/f7**: not closed; no US finding on Huang; no public resolution of the YRD rack's status.

### 2027 Congress (`H11`) — the slow selector

- Not yet convened. Its preparatory cycle (delegate elections, vetting, the Fifth Plenum's discipline framework) is under way. Chen's replacement changes the candidate field. The f7 of the 2027 cycle cannot be observed before it happens.

---

## 4. Nested asynchronous events (what actually crossed which boundary)

1. **External shocks.** The BIS Entity List (effective 23 Nov; S23) and US scrutiny of Megaspeed are exogenous to the Chinese chain but land on Chinese entities and projects. In the payload they are modelled as external/environmental events entering the party centre's sensorium, not as actions of the Shanghai holons.
2. **The Shanghai sensor.** The Songjiang civil docket (24 Nov, S20) and the GB300 collateral filings (Bloomberg 27 Nov, S18) are Shanghai-level phenomena. The docket's existence is verified; its connection to Nvidia/Megaspeed is inference. The rack's presence and the loan are reported with documentary citations (regulatory/lender filings).
3. **Ascent.** The sequence "US blacklist → Songjiang docket → Bloomberg filing → CSRC review → StepFun/Infinigence IPO halt" is the ladder by which a low-confidence periphery phenomenon (现象) becomes visible to the centre. The record does not show which rung the centre actually stood on when it decided to investigate. The WSJ report says Xi's frustration with the AI build-out was a factor; officials have said nothing.
4. **Central descent.** The CCDI/NSC inquiry is the central holon descending to f1–f4: collecting evidence, evaluating, selecting action. The public 24 Nov announcement is the f4/f6 public event inside the central loop — an action/selection step and a proposed axis (discipline as the criterion for 2027).
5. **Re-labelling.** On 24 Nov, Shanghai's official platforms removed posts mentioning Chen (CNN, S30); the city's standing committee met the same evening (S03). On 7 Dec, the cadres meeting re-labelled the city under Zhang (S11). In EC terms, this is re-synchronisation: the lower holon updates its map (f0/f7) to match the centre's new label.
6. **Residual.** The IPO suspensions, CSRC review, fund scrutiny, risk aversion, and the empty CMC seats are f5 residuals that have not yet produced an f6/f7. The 2027 Congress is where they may be integrated.

The key epistemic point: **the same-day coincidence (24 Nov) is not proof of causation.** The temporal sequence is consistent with several because-fields. The record cannot pick one. What it can show is that the old official map ("Shanghai is the AI showcase; Chen is a rising technocrat") and the new official map ("serious violations; discipline everywhere") are incompatible, and that the re-labelling happened fast and locally.

---

## 5. Contradictions (勿) — the load-bearing tensions

1. **Growth vs discipline.** The Shanghai model produced the AI hub and the "new quality productive forces" showcase; the same model produced risky collateral lending, green channels and state-backed IPO pipelines. The centre selected the growth and rejected the risk — or the risk is being used to discipline the growth. Both claims have force; the record does not say which was decisive.
2. **Local De vs upward accountability.** Chen's local De was real: he delivered growth, foreign investment confidence (LVMH's The Louis, per Reuters), the AI hub, the "five centres". But his authority came from above, and his exposure ran through the same vertical. The De-Yi loop is not "local autonomy vs central control"; it is a nested loop where local De is constituted by upward selection and can be revoked upward.
3. **Technocratic competence vs political reliability.** Chen was a scientist-administrator (Tsinghua, Imperial, environmental ministry); Zhang is a defence-industry manager and regional fixer. The selection criterion visible in the Fifth Plenum's Decision and the "1970s cohort" vetting is discipline/loyalty. This is an axis conflict inside the selector: "who can govern complexity" vs "who can be trusted with the 2027 transition."
4. **Shanghai as economic core vs political periphery.** Shanghai is a core of capital, talent and trade and a periphery of political selection: its party secretary is chosen by the centre, is a springboard for the PSC, and can be removed from the centre. "Core" and "periphery" are relative to the system you are measuring: Shanghai is core in the economy, periphery in the succession.
5. **The official consensus vs the market/AI consensus.** Official: "serious discipline violations, no details, full support, zero tolerance." Market/AI: the value of the AI ecosystem rests on the same state-backed funds, green channels, IPO pipelines and chip supply chains now under review. The official map and the market map do not agree on what "the Shanghai AI model" is: a national success or a risk article.
6. **Sanction as signal vs sanction as constraint.** The US Entity List is both an external constraint on chip flows and a signal that increases the regime's sense that its peripheral technology channels are under attack. The party centre's f2 can read it as security risk, as US interference, or as an opportunity to discipline local recklessness.
7. **The self-audit paradox.** The party is the buyer of last resort (党的领导：买方之终极). When the buyer's own agents are the contradiction, the buyer must audit itself. The CCDI/NSC is the auditing arm of the same holon; the record shows it acting against a Politburo member, which demonstrates capacity, but the criterion remains internal. This is the structural reason the case is both impressive (no protected zone) and opaque (no external reader).
8. **"No, it wasn't factional" vs "it was factional."** The official/discipline lens says the inquiry is about violations of discipline and law, not factions; the factional/analyst lens says a Shanghai springboard to the PSC is a succession threat. The record cannot settle the difference: no case details, no explanation, and both lenses are compatible with the observable sequence. The essay must not let either lens masquerade as the whole because-field.

---

## 6. Pin mu (牝牡) and the stability gradient

### The selector and the selectees

The **stable core selector** is not one person's whim. It is the party centre's selection mechanism: Politburo/PSC + Organization Department + CCDI/NSC, operating within a long-established map (现实) of what a future-ready cadre is. Its "low entropy" is *relative*: it is more stable than the peripheral variations it selects, but it also mutates (the Fifth Plenum's discipline Decision; the anti-corruption drive; the 2027 succession rules). The "core" in EC's stability gradient is the more stable map/selector, not an ontologically fixed thing.

Candidate selections:

**P1. Chen as a selected variation (2012–2025).** The selector chose Chen from the periphery of technocratic talent: Tsinghua president, environmental minister, Beijing mayor, Shanghai secretary. Criterion (inferred from the record): technical competence + delivery + political reliability. Outcome: selected, integrated into the core line; he became a public face of the Shanghai AI hub (Xi's visit, 29 Apr 2025). Evidence: S06, S08, S15, S16.

**P2. Chen as a rejected variation (2026).** The same selector rejects the variation it selected. Criterion: the official record says "discipline and law" (S01); analysts say loyalty, succession risk, factional exposure, or AI-related risk (S15, S16, S24, S28). Outcome: rejected (removed from active post; under investigation; not yet expelled). Evidence: S01, S03, S09, S11. This is the central pin-mu pair: **the core selects the variation it later rejects.** The interesting EC point: the selector's rejection does not prove the selection was wrong or the rejection is about the original criterion; the criterion itself may have changed (discipline axis) or may be multiple.

**P3. Shanghai's AI model as a selected variation (2024–2025).** The core selected the Shanghai AI model as a positive variation: Xi's visit; the AI hub as "new quality productive forces"; the funds, green channels, IPOs. Criterion: growth and national technological self-reliance. Outcome: selected/endorsed, then partially suspended (IPO halts, CSRC review, risk aversion). Evidence: S08, S17, S25, S26, S37.

**P4. Zhang Guoqing as the replacement variation.** A different kind of selectee: industrial manager, state-asset fixer, regional stabiliser. Criterion: reliability and crisis management; "buying time" before 2027. Outcome: selected (temporarily, dual role). Evidence: S09, S11, S35, S36, S37.

**P5. Shanghai party secretary post as a selectee.** The post is a highly visible variation in the leadership pipeline (eight of ten recent bosses to the PSC, S16). The selector selects people into the post and can select them out. The post's high visibility is also a risk: the "springboard" is a selection environment with a high false-positive rate. Evidence: S16, S29.

**P6. Megaspeed/YRD rack as a peripheral variation.** The external commercial variation (chips, third-country routing, collateral) is selected/rejected by US enforcement and by Chinese state-backed finance; the Chinese core may integrate the hardware while rejecting the supplier. Criterion: capability vs compliance/security. Outcome: mixed (US blacklists Megaspeed; the rack is in Shanghai; the Chinese side's disposition Unknown). Evidence: S17–S23.

### Capture check

Is there evidence of **selector capture** — the selectee controlling the selector? The record does not show it. There are *reported* links between Nvidia/Megaspeed and Shanghai capital, and *alleged* intelligence links; there is no evidence that those actors captured the party's selection mechanism. The opposite risk is more plausible from the record: a selector that is *over-responsive to external shock* (US blacklist, WSJ reporting, security panic) or *over-centralised* (personalised selection). The essay should say: we see a core selecting and rejecting, not a captured selector; and we should not personalise the selector as Xi's whim. The "Xi's frustration" report (WSJ, unverified) is a personalisation of the f2; the structural reading is that the selection criterion itself is being re-written (the Fifth Plenum's discipline Decision; the 1970s cohort vetting).

### Stability gradient

- **Core selector:** `H10` (party centre) — low entropy relative to the periphery. `coreEntropy: low`.
- **Periphery:** Shanghai AI/data complex (high variation: projects, chips, collateral, IPOs); Shanghai funds (medium); Nvidia/Megaspeed chain (high); Shanghai party committee (medium — it is a local selector but itself a selectee); the 2027 candidate field (high).
- **Arbitration mechanism:** CCDI/NSC investigation + central appointment + local re-sync; criteria: discipline/law, political reliability, growth/security balance, 2027 succession.
- **Mode:** mixed — integration (the AI model, the growth agenda, the 2027 framework are being retained, partly re-labelled) and suppression (Chen's network and the exposed projects/IPO pipeline are being contained). The record shows both: Zhang's brief explicitly retains the "five centres" and the growth mission while asserting discipline.
- **Integrated variations:** (a) the Shanghai AI growth agenda (retained, under new leadership); (b) the discipline Decision as a new axis for 2027; (c) the "five centres" as the city's mission; (d) the anti-corruption campaign as normal governance.
- **Suppressed/contained variations:** Chen and his network; the exposed IPO pipeline; the green-channel/collateral model (under review, not publicly repudiated); the "Tsinghua network" (BBC; contested by NCCU's PKU counterpoint).
- **Gradient direction:** core_to_periphery, but with a notable inversion risk at the local level: the party centre's discipline apparatus reaches into the core economic hub, while the periphery's risk (the rack/collateral) reaches back into the centre. This is not a flat gradient; it is a *nested* gradient with cross-cutting flows.

---

## 7. Core–periphery (现实 / 现象 / 理论 / 论理)

### Before 24 November: the official consensus core

High-confidence propositions (official reality):
- Chen Jining is a rising technocrat, a Politburo member and Shanghai party secretary; Shanghai is the showcase of "new quality productive forces"; the AI hub is a national success; Chen is a possible PSC entrant (analyst consensus, not official).
- Xi's April 2025 visit to Mo Su Space is a high-confidence endorsement. "Five centres" is the mission. Growth, foreign investment and AI are to be protected.
- The central anti-corruption campaign is continuous and "no restricted zones" is the line.

Peripheral phenomena (low confidence, before 24 Nov):
- NYT profile of Alice Huang/Megaspeed (10 Nov); Singapore's "insufficient evidence" (12 Nov); the US Entity List effective 23 Nov; the Songjiang docket; the GB300 collateral filings (surfacing 27 Nov); the future of the StepFun/Infinigence IPOs; Nvidia's export-control exposure.
- These are mostly *outside* the official consensus core; they are market/tech/security phenomena. The Shanghai AI model's value depends on them, but they were not part of the official narrative of success.

### After 24 November: re-labelling

New/re-shaped core propositions:
- "Chen Jining is under investigation for suspected serious violations of discipline and law; the central decision is correct; discipline has no restricted zone." (S01, S03, S11)
- "Shanghai's mission remains the five centres and high-quality development under the central leadership; Zhang Guoqing leads; cadres support and cooperate." (S11)
- "Discipline is the criterion for selecting the 2027 cohort." (Fifth Plenum Decision; Carnegie)
- Contested: whether the inquiry is connected to AI/Nvidia; whether "factional" or "discipline"; whether the Shanghai AI model is a success or a risk; what happens to the exposed firms and funds.
- Periphery: the fate of the Songjiang docket; the rack; CSRC review; Huang; StepFun/Infinigence; the "Tsinghua network"; the 2027 PSC line-up.

### Path to core

- **Completed path 1:** BIS listing (external) → public reporting → official re-labelling? Not completed; the official core does not mention US controls or Nvidia. The path from the peripheral tech/security phenomenon to the official consensus core is *blocked*; the official core says only "serious violations of discipline and law."
- **Completed path 2:** Chen's inquiry and replacement → official announcement → local pledge → appointment. This path is complete (an official re-labelling); it does not establish the truth of the conduct.
- **Open path 3:** WSJ/Reuters/ABC reporting → public understanding → official confirmation (or denial) of an AI/Nvidia link. Open/blocked.
- **Open path 4:** CSRC review → IPO resumption or further suspension → market consensus. Open.
- **Open path 5:** CCDI case report → expulsion/prosecution or closure → 2027 selection. Open.

### Consensus status

- **Contested**, not settled and not premature. The official core asserts a "settled" disciplinary fact (under investigation) and a "settled" political decision (support), but the *cause* and the *consequences* remain contested. A "settled" reading would be premature given the open contradictions. The official core is high-confidence on the *event* (the inquiry) and low-confidence/Unknown on the *explanation* (why).
- **Confidence gradient:** core_high_periphery_low, with the official core's confidence high on the facts of the inquiry and the political response but not on the cause. On the AI/Nvidia link, the confidence is inverted: the periphery (market/security reporting) has higher confidence than the official core, which is silent. That inversion is a key finding for the essay: **the centre's official map is silent where the periphery's evidence is loudest.**
- **Sensor status:** *active*, not calcified — the centre detected and acted on something fast; but the sensor's *resolution* is unknown (it may have detected discipline, security risk, or succession risk). The fact of fast detection argues against calcification; the absence of public explanation leaves a different gap.
- **Absorption:** *selective* — the centre absorbed the growth/AI model and the discipline agenda; it did not absorb the whole Shanghai model, and it did not absorb the peripheral explanation into the official map. There is a risk of *over-absorption* of the discipline frame (everything becomes a discipline case; risk aversion; "do less, stay safer"). The record shows both selective absorption and the risk of over-absorption.

---

## 8. De-Yi loop (德一)

### Chen / Shanghai party committee level

- **Coordination function:** deliver growth, foreign investment, AI hub, and political order in China's economic core; translate central direction into local execution.
- **De:** Chen's local De was real: growth, the AI hub, foreign business confidence, the "five centres". It was functional — measurable in the AI ecosystem and investor confidence. Evidence: S08, S17, S16 (analyst/European official quotes).
- **Yi:** the local unity of party committee, government, SOEs, banks, firms and foreign investors around the Shanghai growth model.
- **Participation:** lower holons (firms, banks, foreign businesses, district officials) participated in the model; but their participation was structured through state-backed funds, green channels and collateral, not through independent local accountability.
- **Diagnostics:**
  - *Functional substitution:* if the Shanghai party committee were removed, would the lower holons suffer measurable harm? The party committee is the coordinating node for the AI funds, the green channels and the political protection that make the model work; removing it (or suspending its head) does produce a measurable chill (IPO halts, risk aversion). So the function is real. But is it the party committee or the state-backed capital/lending structure that does the work? The record can't disentangle fully; partial.
  - *Upward accountability:* the Shanghai leadership depends on the centre for its own persistence (appointment, discipline, policy space). The dependence is structurally enforced (the centre can remove and replace within days). The local De is *constituted* by upward selection rather than grounded in local accountability. That is the structural vulnerability: a local growth model that depends on upward protection is not accountable to the local periphery in a way that could have corrected the risk before the centre acted.
  - *Nesting:* did the Shanghai level enable lower-level De (firms, banks, districts) or suppress it? It enabled the state-backed AI firms and funds, but also created dependence and risk (collateral, green channels, centralised selection of winners). Mix: enabling for state-backed firms, suppression/over-absorption for private AI and for banks (who lent against illiquid GPU collateral). The "deep freeze" in private AI (Zaobao) is evidence of nesting stress.
- **Failure modes:**
  - *Functional drift:* not evident at the local level; the growth/AI function was active. Present: false.
  - *Accountability decoupling:* partial — the local model depended on upward protection and central funds; the centre could remove the head quickly; local actors (firms, banks) had little voice in the selection. Present: partial/unknown (the record shows structure, not a proven decoupling).
  - *Nesting inversion:* partial — state-backed firms and funds were enabled, but private AI and banks' balance sheets were exposed to a model they could not control; the "deep freeze" and the IPO suspensions are evidence of lower-level cost. Present: partial.
  - *Calcification:* unknown — the fast replacement argues against calcification at the centre; at the local level we can't tell whether the model would have adapted without the shock.
- **Buyer of last resort:** the party centre (`H10`) bought the contradiction: the risk of the state-backed AI model, the political risk of a potential successor, and the discipline risk of a Politburo member. The centre is the only holon that can absorb the exposure without collapsing the local model (it replaces the head, keeps the mission, and contains the firms). The central buyer is *named* (party centre). The contradiction arises at the Shanghai/AI level (growth vs risk) and at the centre (succession vs discipline).
- **Residual owner:** the cost is carried by:
  - StepFun/Infinigence (IPO timing lost; private investors and Shanghai state capital exposed);
  - AI startups and private AI (risk aversion, "deep freeze");
  - Shanghai's state-backed banks (collateral that may be hard to value/sell; borrower exposure);
  - Shanghai as a political unit (loss of its rising star, reduced pipeline, reputational risk);
  - The 2027 succession (reduced candidate field; uncertainty over the rules);
  - The party centre (if the case is found to be political rather than disciplinary, the legitimacy cost falls on the selector).
  The residual is *named but distributed*: no single formal owner; the record shows the cost is borne by the periphery (firms, banks, private AI, Shanghai) and by the succession horizon. That is the De-Yi cost of a fast central correction.

### Other levels (for the payload)

- **CCDI/NSC (`H12`):** De = investigating and enforcing discipline; the "no restricted zones" line. Buyer function: absorbs the contradiction between a Politburo member and the party's discipline rules. Residual owner: the announced-but-unproven case; the discipline campaign's credibility if the case is unexplained.
- **Shanghai AI funds (`H34`):** De = patient capital for future industries; but the fund is almost entirely municipal money, and its investments are now under review. Its De was functional (capital allocation) but vulnerable to political selection; residual owners are LPs/state and the portfolio.
- **AI firms (`H33`):** De = build models/compute; they cannot resolve the political/security contradiction themselves; they bear the listing/collateral residual.
- **Nvidia/Megaspeed (`H21`/`H22`):** De = hardware supply; the US enforcement holon absorbs the diversion/security contradiction; the residual is borne by the Chinese users and by Nvidia's compliance.

---

## 9. Macrosystemic consensus (MS)

### The MS holon

`H00` — the highest, unique root: China's consensus-reality holon in EC's sense, including the party-state, economy, technology, and the foreign technology/security complex that co-constitutes the AI regime. It is not "Chinese public opinion"; it is the full map that the system uses to navigate, including its contradictions.

### SISO

- **Sovereign in (input):** the party centre's direction, the Fifth Plenum's discipline framework, Xi's priorities, the 2027 selection timetable, the local AI growth model, the foreign chip/security shock.
- **Sovereign out (output):** the official announcement, the replacement, the local re-sync, the open case, the 21st Congress line-up (future), the residual risk. The output sovereignty cannot exceed the input sovereignty: the centre can remove a Politburo member and replace him, but it cannot manufacture a public explanation or close the case before the investigation; it cannot make the periphery's costs disappear. The output is a *re-labelling*, not a full resolution.

### The MS f2 as union

The MS because-field is the union of the agents' because-fields plus systemic reactions:

- **Party centre's because-field:** discipline/law; 2027 succession; growth/security balance; loyalty; the Fifth Plenum's discipline Decision.
- **CCDI/NSC's because-field:** investigate, verify, discipline; "no restricted zones"; process the case.
- **Shanghai party committee's because-field:** support the centre, stabilise the city, protect the AI agenda, avoid further exposure.
- **Shanghai AI firms' because-field:** preserve IPOs, seek clarity, reduce risk, maintain state relations.
- **Banks/funds' because-field:** mark collateral, limit exposure, review investments, avoid blame.
- **Foreign analysts' because-field:** succession risk, factional politics, policy uncertainty, "do less, stay safer", China's AI competitiveness.
- **US regulators/companies' because-field:** export enforcement, compliance, congressional scrutiny, market access.
- **Taiwanese analysts' because-field:** multiple hypotheses (功高震主, factional competition, Tsinghua network, AI chips).
- **Systemic reactions:** risk aversion across local officials; delayed IPOs; collateral uncertainty; a chill in private AI; possible changes to the Shanghai growth model; changes to the 2027 candidate field; possible US–China trade-truce effects; the self-reinforcing "discipline machine" (more cases, more vetting).

**MS f2 is not any one of these.** It is the union plus systemic effects. The failure of Western commentary is often to take one agent's f2 — e.g., "it's a factional purge" (the succession lens) or "it's just anti-corruption" (the discipline lens) or "it's the Nvidia scandal" (the security lens) — and present it as the MS f2. *What the Duke Sees* says: f1 is invariant; f2 is where perspective lives; MS f2 is the union; and **perspective truncation is f2-incompleteness**. If you read only f1/f4 (the announcement and the replacement), you see a sudden replacement and a new appointment; you miss the nested async loop that made both possible.

### What each lens sees

| Lens | What it sees as f1 | Its f2 | What it misses |
|---|---|---|---|
| Official/CCDI | "Serious violations of discipline and law" | Discipline, investigation, no restricted zones | The AI/Nvidia/2027 causal chain; the cost to the periphery; the open case |
| Western reporting (Reuters, CNN, ABC, SCMP) | A Politburo member removed; Nvidia/Megaspeed blacklisted; a springboard broken | Succession, factional risk, security, market uncertainty | The internal discipline logic; the Chinese official framing's coherence; the nested local re-sync |
| Market/AI reporting (Bloomberg, Reuters, WSJ, TechOrange) | A rack, a loan, IPO suspensions, a fund review | Collateral, IPO windows, state-backed capital, risk aversion | The political selection logic; the long-term AI strategy; the difference between reported and official |
| Taiwanese analysts (NCCU) | A high-flyer removed; six personnel changes; 5-day turnaround | Competing hypotheses: 功高震主, factional competition, Tsinghua network, AI chips | Which hypothesis is true; the official record (they are outside it) |
| US security lens (BIS, Senate, DOJ) | Chip diversion, Megaspeed, alleged intelligence links | Export control, national security, compliance | The Chinese domestic political logic; the collateral/credit exposure; the difference between allegation and finding |
| Chinese domestic public (inferred) | A senior official under investigation; the centre's authority; the AI hub's future | Stability, discipline, growth, jobs | The case details; the fund/IPO mechanics; the 2027 succession dynamics |

### Why Westerners find it mysterious

1. **f1/f4-only reading.** Western coverage often reports the *public event* (the announcement, the replacement) and treats it as the whole cycle. The f1 boundary event (Nvidia/Megaspeed/civil-case 现象 reaching the centre), the plural f2 (discipline, security, growth, succession), and the f5/f6/f7 (residual, new discipline axis, incomplete integration into 2027) are invisible.
2. **Factional f2 vs discipline f2.** The Western default is to read Chinese elite politics as factional. The official and structural lens reads it as discipline. Both are partial; the record cannot adjudicate. Treating one as the MS f2 produces either "Xi's whim" or "just anti-corruption", neither of which explains the speed, the local re-sync, the AI/IPO fallout, or the 2027 horizon.
3. **The missing nested async loop.** Western political time is the election cycle; Chinese elite time has multiple clocks (the 5-year Congress, the annual plenum, the quarterly campaign, the weekly standing committee, the 24-hour announcement). The 24 Nov → 7 Dec gap (13 days elapsed, 14 inclusive) looks like a crisis; in the nested loop it is a *re-synchronisation* of a slow 2027 selector and a fast local administration. The replacement is both sudden (f1/f4) and prepared (f0/f2/f6: the Fifth Plenum's discipline Decision, the anti-corruption campaign, the candidate vetting).
4. **The self-audit paradox.** A Western reader looks for an external check, a court, a free press, an opposition. The case shows an internal audit that is fast and powerful but does not publish its grounds. The opacity is not necessarily a cover-up; it is the structural form of a buyer of last resort auditing itself. It can both demonstrate capacity and produce unaccountable selection.
5. **The missing explanation.** The official announcement gives no details, and no official has linked the inquiry to AI. The Western reader fills the gap with the most salient available story (Nvidia/Megaspeed, or factional purge). The EC reading says: the gap is real; the salient story is an f2 hypothesis, not the MS f2.

---

## 10. What the Duke Sees, demonstrated

*What the Duke Sees* (Glen Trifoci / 林三影, 2026-06-23) distinguishes:
- **f1** is a tensor operation: threshold detection on the SoA; perspective-invariant; the perturbation mask is the same for every observer *if they track the same variables*.
- **f2** is perspective-dependent: the because-field depends on the agent's action space, knowledge, and goals. **MS f2 is the union** of all agent f2s plus systemic reactions.
- **Perspective truncation is f2-incompleteness.** A smaller because-field produces actions that leave a larger residual at f5.
- **f0 matters:** perspective-invariance of f1 requires that relevant agents track the same variables. An f0 that omits them is a defective f0.

Applied to Chen Jining:

- **f1 invariant:** the *event* "Politburo member and Shanghai party secretary under CCDI/NSC investigation" is the same threshold crossing for everyone. So is "Zhang Guoqing appointed". So is "BIS added Megaspeed to the Entity List on 23 November". The dates and figures are not perspective-dependent. (Even here, f0 matters: a US security analyst tracks chip flows; a Shanghai market analyst tracks IPOs; a Chinese official tracks discipline. If they don't track the same variables, they don't see the same f1. The essay should note that f1 invariance is conditional on shared f0 — that is exactly the "unknown variables" problem.)
- **f2 divergent:** the *because* is not. The CCDI's because-field: serious violations of discipline and law. The party centre's: 2027 succession, discipline, growth/security. Shanghai's: stability, protect the AI model, support the centre. The AI firms': IPOs, collateral, survival. The banks': exposure. US regulators': diversion, security. Western analysts': factionalism, succession, policy risk. Taiwanese analysts': multiple hypotheses. Each is a valid *partial* because-field. No agent's f2 contains the MS f2.
- **MS f2 = union:** the complete reaction space includes all of the above plus systemic reactions: risk aversion, "do less, stay safer", IPO delays, collateral valuation problems, a chill in private AI, a change in the 2027 candidate field, a possible recalibration of the Shanghai growth model, US–China trade-truce effects. This is not a "perspective" with a goal; it is the causal structure of the reaction space.
- **Don't let one agent's f2 masquerade as MS f2:** the essay should not say "the reason was Xi's frustration" (WSJ, one agent's/unnamed sources' f2) or "it was a factional purge" (analyst f2) or "it was the Nvidia scandal" (security f2) as the MS f2. It can say: the record does not establish which because-field the centre acted on; the MS f2 is plural; the observable outcome is consistent with several; and the *cost* is spread across the union.
- **Perspective truncation = f2-incompleteness:** the Western reader who sees only the announcement (f1) and replacement (f4) has an f2 that omits the discipline Decision (f6 upstream), the local re-sync (f7 at the city level), the IPO/CSRC residual (f5), and the 2027 selection (f7 future). Their because-field is too small, so the event looks arbitrary. Conversely, the Chinese official reader who sees only "serious violations, no details" has an f2 that omits the Nvidia/Megaspeed/security chain, the collateral exposure, and the market cost; their because-field is also too small, so the event looks complete when it is not.
- **The essay's demonstration:** open with a concrete f1 (the 24 Nov announcement; or the 19 Nov COSCO visit; or the Songjiang hearing listing at 09:30 and the Xinhua notice at 19:30). Then show the *same* f1 read from several holons (the CCDI, the Shanghai standing committee, the AI firm, the bank, the US regulator, the Western analyst), each with a different because-field. Then show the union and the systemic reactions. Then show where the evidence stops (Unknown) and why a Western reader's f2 is truncated. That is the "Duke sees" insight in action, not a citation.

---

## 11. What the kernel can and cannot show

- **Can:** check the holon tree, the nesting of f-cycles, whether boundary events ascend, whether closures are consistent with f4-only or learning cycles, whether pin-mu has a selector/selectee/criterion, whether the stability gradient integrates or suppresses, whether the core-periphery claims are partitioned, whether the De-Yi diagnostics and failure modes are assessed, whether the MS f2 is a union with at least two agents and whether claims are complete or truncated, and whether Unknowns and falsifiers are present.
- **Cannot:** establish Chen's guilt or innocence; establish the actual cause of the inquiry; decide whether the official discipline frame or the factional frame is true; measure the real tempo; prove the counterfactuals; establish legitimacy; or replace the missing CCDI case report, court judgment, CSRC decision, or 2027 line-up.
- **The gap register** is the honest output: what the record cannot settle is listed as Unknowns with what would resolve them.

### r2 payload changes and counts (after the independent critic; kernel 0.2.0 / schema 0.2)

**Note on the kernel version.** While r2 was in progress, ec-kernel released **0.2.0** (schema 0.2), which adds exactly the fields the case had asked for: `status: "reported"`, `selectorScope`, `cycleStatus`, `residualOwner.status: "distributed"` with `ownerHolons`, and a case gap for `claimsComplete: false`. The r2 payload uses schema 0.2, so the earlier workarounds are gone and the result is **clean**.

- **Core–periphery:** 6 core claims (C1, C2, C4, C5, C6, C7), all verified; C7 states that Chen has not been expelled or formally removed from the Politburo and was replaced as Shanghai party secretary. 10 phenomena (P0–P9; P1/P4/P5/P7 now `reported`); 7 theories (T1–T7); 6 paths; 3 open contradictions. T1 is the **official discipline-and-law account** (verified as an account, not as truth); T7 is the **truth-of-violations account** (status unknown, state candidate); PT1 consolidates the official account into C4 and says so.
- **Pin mu:** PM7 has `selectorHolon: H22`, `selectorScope: "external"`. The kernel records **`CASE-PINMU-PM7-EXTERNAL`** as a case gap (not a warning), which is the right treatment of an external selector.
- **MS:** MS7 moved from `contested` to `core` (high/verified). Contested: MS4–MS6 (alleged). `claimsComplete: false` now produces **`CASE-MS-PERSPECTIVE`** in the kernel's own gap register; U14 remains as the explicit unknown.
- **De-Yi:** DY1 buyer cites the official acts (inquiry, replacement, stated mission); the reported CSRC review is separated and cited to S25/S26 in the residual, not counted as a verified buyer act. DY1 and DY2 residuals use `status: "distributed"` with `ownerHolons`; the kernel records `CASE-DEYI-*-RESIDUAL` gaps. DY3/DY4 remain named.
- **Boundary events:** E01 carries the top-down endorsement convention (no endorsement event kind yet); E03/P3 use `status: "reported"` (hearing listing reproduced by two outlets; original notice not retrieved; occurrence/substance/link Unknown); E04 remains `unknown` and the H10 descent cites it only as a hypothesis.
- **Mode steps:** load-bearing steps carry `evidence` (Fifth Plenum, 13 Nov meeting, 24 Nov announcement, BIS, Bloomberg, Reuters, 7 Dec appointment, rest closure, etc.); 16 load-bearing steps, **0 unsourced**. Remaining dates are declared analyst periodisation in `case.limits`.
- **Cycles:** H35 (Songjiang court) and H40 (foreign analysts) are `cycleStatus: "dormant"` — observer holons with no expected closure at this horizon. 13 open cycles, 2 dormant.
- **Counts:** 62 sources; 15 holons; 11 boundary events; 1 closure; 1 descent; 108 mode steps; 13 open + 2 dormant cycles; 7 pin-mu; 4 De-Yi levels; 9 MS claims; 7 theories; 14 unknowns; 9 falsifiers. **Verify: schema valid (0.2), 0 hard errors, 0 soft warnings, clean; 81 gaps (27 static + 54 case).**

---

## 12. Open questions (the short list)

1. What is the alleged conduct, and when did it occur?
2. Is the inquiry connected to Nvidia/Megaspeed/the Shuoyao loan/the AI funds/the IPO pipeline? If so, how?
3. Was the trigger a pre-existing audit, the US blacklist, the WSJ-style reporting, or a succession calculation? Or several?
4. What happens to StepFun, Infinigence, the Future Industries Fund and the AI mother fund? Do the reviews end in a freeze, a reorganization, or a resumption?
5. Do banks mark down the GPU collateral? Is there a broader freeze of lending against server racks?
6. Does Zhang Guoqing stay dual-hatted? Who is the permanent Shanghai party secretary?
7. What happens to the "Tsinghua network" and Chen's former protégés? Is the "Tsinghua system" decline real or a narrative?
8. Does the 2027 Congress confirm the discipline axis (loyalty/discipline) over the technocratic-delivery axis? Is "seven up, eight down" still binding?
9. Does the official silence on the cause persist, or does a CCDI case report eventually reveal the grounds?
10. What is the evidentiary status of the US allegations about Alice Huang? Does any US case proceed?
11. What does the 21st Congress line-up imply for the 2028 NPC and the succession after Xi?
12. Can the Shanghai model be rebuilt without green channels/collateral/state-backed IPOs, or is the model structurally dependent on them?

---

## 13. Terms and mapping (for readers and for the kernel)

- **f-cycle:** eight nested modes; f0 labels, f1 detects, f2 generates the because-field, f3 evaluates, f4 selects/acts, f5 compares residual, f6 proposes a new axis/structural revision, f7 integrates. Higher holons run slower; no central clock; f(k) contains earlier modes asynchronously.
- **物 / 现象 / 现实 / 理论 / 论理:** system event / emerging low-confidence data / high-confidence consensus reality / theory / dialogical consolidation.
- **牝牡 (pin mu):** selector (stable core) / selectee (variation). **央化 (stability gradient):** the core arbitrages variation it can integrate; selection, not mere suppression.
- **德 (De):** functional quality that makes coordination coalesce at a level; not moral virtue. **一 (Yi):** coordinated whole. **德一 (De-Yi):** the loop.
- **买方之终极 (buyer of last resort):** the holon that absorbs contradictions no lower holon can resolve. **勿 (contradiction):** conflict of two legitimate claims at a level that cannot resolve it.
- **MS (Macrosystem):** highest holon; **SISO:** sovereign in, sovereign out; output sovereignty cannot exceed input sovereignty.
- **Terminology tension:** Function Space (f3 evaluation, f4 selection) vs `fsteps clarified.md` (f3 distributed search, f4 destructive interference) vs EC Terms (f3 震/if, f4 离/then). The kernel pins Function Space; the essay uses ordinary language ("evaluation", "selection", "resolution") and avoids numbering except where it clarifies. See `kernel-feedback.md`.

---

## 14. What the essay must not do

- Assert Chen's guilt, or that the inquiry is "really" about Nvidia, AI, the succession, or a faction.
- Present Xi's reported frustration (WSJ) or any analyst's f2 as the MS f2.
- Use "purge" as a neutral description; the word is a Western frame. Use "the inquiry", "the replacement", "the change of post", and name the frame when discussing it.
- Use official euphemism as if it were explanation ("serious violations of discipline and law" is the official wording; quote it and say it is undefined).
- Invent a quote, a figure, a date, or a private detail about a person.
- Treat the Songjiang hearing listing, the BIS listing, or the WSJ report as if they were officially linked to Chen's case.
- Let the kernel "prove" anything. The kernel checks structure; the essay argues.
- Turn Alice Huang into a villain; the allegations are unproven and she has not been charged. Keep her in the corporate chain, not in the dock.
- Pretend the record is complete. The essay's strongest sentence is "the record does not say."
