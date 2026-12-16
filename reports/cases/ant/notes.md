# Notes — Ant Case Coordination Dossier

**Case:** Jack Ma's Bund Summit speech (24 October 2020), the suspended Ant Group dual listing, and China's platform-finance rectification (2020–2023).
**Observation date:** 2026-12-16. **Evidence cut-off:** 2023-07-07.
**Scope:** Internal analysis for the DO Kernel / report-brief process. Not a public report and not a verdict on any institution.

---

## 1. Files created

All writes are under `reports/cases/ant/`. No existing code, report, primary working paper or shared doc was modified.

| File | Purpose |
|---|---|
| `coordination.json` | The coordination layer: 20 holons, 3 contradictions/BoLR entries, 8 promises, 4 De-Yi assessments. |
| `payload_full.json` | The core AuditPayload (17 claims, 5 inference steps, 5 welfare positions) plus the coordination layer. |
| `brief.md` | Internal report brief for the public writer, including source map, holon map, contradiction/BoLR table, promise ledger, De-Yi tests, core findings, thesis, title and paragraph plan. |
| `notes.md` | This file: coverage, changes, validation, limits and falsifiers. |
| `sources.json` | Case source index. The 11 packet sources preserve the packet metadata; `T7-CN` is an added fetched companion. |
| `verify_result.json` | Saved output of `python -m do_kernel verify --payload reports/cases/ant/payload_full.json`. |
| `coord_result.json` | Saved output of `python -m do_kernel coord --payload reports/cases/ant/payload_full.json`. |

The packet URLs (D, T1–T10) were re-fetched on 2026-12-16 to check content and live status. `T7-CN` (the PBC Chinese companion to T7) was fetched as well. No post-2023 source was added. The original source packet was not edited.

---

## 2. What the packet establishes

**The declared promise (`D`).** On 24 October 2020 Ma said Ant's listing price had been fixed in Shanghai the previous night; called it the largest listing in history priced outside New York; described internet finance as requiring rich data, big-data risk control and a credit system; said P2P is not internet finance; warned that risk-free innovation kills innovation and setting risk control to zero is the biggest risk; criticised banks' pawnshop/collateral mentality; called for finance to move from 20% to 80% of small businesses and young people; made inclusion, greenness and sustainability the sole evaluation criterion; described the "add one, subtract three" rule-simplification practice at Taobao; and said new finance would rise regardless of regulators, with Ant willing to be wrong to the end. These are published-transcript statements, not a filed contract.

**The public sequence.** Four regulators held a joint talk with Ma, Jing Xiandong and Hu Xiaoming on 2 November 2020 (`T1`); the CBIRC, with the PBC and others, issued draft online micro-lending rules for comment; the SSE suspended the STAR Market listing on 3 November under Articles 26 and 60 after consulting sponsors (`T2`); Ant also suspended its Hong Kong listing (`T3`); Ant and its lead underwriters agreed to refund online, offline and strategic subscription funds from 6 November, with CSRC recognition and guidance (`T10`); the four regulators held a second talk on 26 December 2020 (`T5`) and a third on 12 April 2021 (`T7`); SAMR fined Alibaba RMB 18.228 billion for "choose one of two" on 10 April 2021 (`T6`); Ant said it had no IPO plan and no shareholder would control it in January 2023 (`T8`); and on 7 July 2023 the financial regulators fined Ant and its subsidiaries RMB 7.123 billion, ordered Xianghubao shut with consumer compensation, and shifted to normalized regulation (`T9`).

**The credit structure.** At end-June 2020 Ant's credit scale was RMB 2.154 trillion: RMB 1.73 trillion consumer loans and RMB 0.42 trillion business loans; 98% of the funds came from partner banks and ABS; Ant's two Chongqing micro-lending subsidiaries had RMB 12 billion and RMB 4 billion in registered capital (`T4`). NIFD reports a commentator's 1:9 estimate of Ant's share in joint loans; it is an estimate, not an Ant disclosure (`T4`). The draft rule would require at least 30% own contribution in a joint loan and a three-year transition; it would cap natural-person balances at RMB 300,000 or one-third of three-year average income, cap corporate borrowers at RMB 1 million, bar inducing over-indebtedness, and bar unapproved cross-provincial lending (`T4`). The existing notice cited by NIFD caps micro-lending leverage at five times net assets (`T4`).

**The two official findings.** The PBC-published Q&A on behalf of the four regulators after the December talk found unsound governance, weak legal awareness, regulatory arbitrage, use of market dominance to exclude competitors, and harmed consumer rights/complaints; it set five rectification areas including payment fundamentals, licensed credit reporting, a financial holding company, prudential rectification, and securities/fund/ABS compliance (`T5`). The April 2021 Q&A set five areas including disconnecting Alipay from Huabei/Jiebei and correcting credit embedded in payment links, licensed personal credit reporting, Ant as a financial holding company, control of high leverage and risk contagion, and Yu'ebao liquidity/scale-down; it pledged business continuity, no decline in service experience, and inclusive-finance improvement (`T7`). The July 2023 notice says most prominent problems were rectified, imposes the RMB 7.123 billion penalty, orders Xianghubao's shutdown and consumer compensation, and shifts to normalized regulation (`T9`).

**The Ant/Alibaba distinction.** T6 is an Alibaba case, not an Ant penalty. T3 calls Ant an Alibaba affiliate; T8 calls Ant Alibaba's financial arm; the packet does not give an ownership map. The dossier treats Ant, Alibaba and Ant's shareholders as separate holons and does not transfer Alibaba's antitrust violation to Ant.

---

## 3. What is missing, and why it matters

1. **No prospectus, listing application, subscription terms or underwriting agreement.** The $34.4 billion raise and ~$315 billion valuation are media estimates based on public filings (`T3`), not audited figures or received proceeds. The refund record (`T10`) states the principal arrangement but not amounts per investor, lock-up, compensation terms or whether any subscriber had a contractual entitlement to a listing gain. This is why P2's basis is `marketExpectation`, not `contractual`, and why the "expected listing gain" is treated as an expectation, not a contracted sum.
2. **No final online micro-lending rule text.** T4 describes a draft for public comment. The 30% own-contribution floor, the RMB 300,000/one-third cap, the RMB 1 million corporate cap and the three-year transition are proposals in that draft. The packet does not give final adoption, changes, implementation date or compliance. The 5x leverage ceiling is from a separate existing notice cited by T4, not from the draft. Do not write "the rules required 30%" as if final; write "the draft rules would have required."
3. **No post-2023 outcomes.** The packet ends 7 July 2023. Missing: whether Xianghubao compensation was paid or its amount/coverage; whether Ant established the financial holding company and obtained the required licences; actual capital/leverage after the transition; whether the 30% draft rule took effect as proposed; whether credit access for low-income/young/small-business borrowers changed; loan defaults and ABS performance; Ant's IPO status after January 2023; whether Ant's three-year compliance reports or the regulators' normalized supervision produced the promised outcomes.
4. **No state self-audit or independent evaluation.** T9 is a regulator statement that most prominent problems were rectified; T5/T7 are regulator Q&As; T6's three years of self-inspection reports apply to Alibaba. There is no independent audit of the regulators' decisions, no ex post cost-benefit or access evaluation, no published review/sunset trigger, and no evidence of a Party or State Council document specifically ordering the Ant suspension or fine. The record shows the direction (`T5`, `T7`) and the FSDC call (`T4`), not a single decision document.
5. **No removal counterfactual or baseline access data.** There is no measure of who used Ant's credit before 2020, how many of the 80% were reached, what terms they paid, or what would have happened without Ant. This drives the `Unknown` outcomes on Ant's and Alibaba's functional-substitution tests and the `Partial`/`No outcome` limits on the state's closure. A bad outcome while the function remains in force is not a removal counterfactual.
6. **No fee, margin, cost-of-capital or loss data for Ant.** The record supports a small own-capital share (98% bank/ABS; estimated 1:9; draft 30% floor) but not a calculation of coordination surplus, rent or capture. It does not disclose Ant's fee revenue, net margin, funding cost, default rates, or borrower-level pricing. The $315 billion valuation and $34.4 billion raise cannot be treated as delivered value or surplus.
7. **No bank/ABS loss or risk-control data.** The source aggregates banks and ABS at 98% and does not break down exposure, seniority, guarantees, risk retention, losses or risk-control performance. No realised bank/ABS losses are reported. No state-funded insurance, guarantee, fiscal transfer or public backstop is reported. P4 is `Unknown`, not `Defaulted`.
8. **No borrower- or merchant-level outcomes.** There are no borrower demographics or counts, no Ant-specific student-lending data, no over-indebtedness rates, no Xianghubao participant count or compensation amounts, no merchant survey, no merchant loss or compensation data, and no longitudinal merchant-capacity measure. T4 discusses campus lending as a sector-wide concern; it does not show Ant lent to students. The consumer-harm finding in T5 is not quantified.
9. **No HKEX primary notice.** The Hong Kong suspension is known only through T3; T2 covers the SSE only. The dossier attributes the Hong Kong suspension to Ant's announcement as reported by T3, not to an HKEX decision.
10. **Source-type limits.** D is a published speech transcript; T3/T8 are media reports; T4 is a think-tank/media analysis of a draft rule; T5/T7/T9 are official but self-reported regulator accounts; T2/T10/T6 are official decisions/notices. The packet cannot adjudicate private negotiations, the counterfactual path of the IPO, or the full incidence of losses.

These gaps are recorded as gaps, not as findings of failure. The status `Unknown` and the outcome `Unknown` are used where the packet cannot determine the answer; `Partial` and `Deferred` are used where some action/delivery is evidenced and some element is not.

---

## 4. Source URL and access notes

- **No source ID URL was changed.** All resolved on 2026-12-16. The packet's `sources.json` metadata (fetched at 2026-12-16T06:23Z) is preserved in `reports/cases/ant/sources.json`; a `dossier_checked_at` field records the re-check.
- **T3 and T8 (China Daily):** the packet's `global.chinadaily.com.cn` URLs resolve; the pages' own share links use `www.chinadaily.com.cn` / `global.chinadailyglobal.com`. Use the packet URLs above; no dead-link substitution is needed.
- **T5/T7/T9 (PBC):** the packet's URLs sit on 2025 re-paths (`.../20250922...`) and resolved. T5 was published 2020-12-27; T7 on 2021-04-12; T9 on 2023-07-07.
- **T7 English page:** the packet's English URL resolved, but the fetched extraction did not expose the full body; the Chinese companion **T7-CN** was fetched independently: https://www.pbc.gov.cn/goutongjiaoliu/113456/113469/2025092212551563271/index.html. It is the same official Q&A and confirms the five rectification points and the continuity/inclusive-finance pledge. T7-CN is added to `sources.json` with a note; it is **not** used as a source ID in `coordination.json` evidenceRefs, because the prompt asked to use existing source IDs where possible. The public writer may cite the English T7 page or T7-CN for the five points, but should not quote wording they have not checked on the linked page.
- **T3/T6/T4/T1/T2/T10/T8/T9** content was accessible. The SAMR penalty decision and administrative guidance are linked as `.docx`/`.doc` attachments on T6; the attachments themselves were not downloaded; the official page summary is the source used.
- **D** is a Sina Finance/Economic Observer transcript, not an official filing; the speech quotes in the core payload are from that transcript. No splice was added.
- **No search-result page is used as a citation.** T7-CN was located by a web search but is cited by its direct official URL and was fetched.
- **No post-2023 page was added.** The asOf is 2026-12-16, but the evidentiary cut-off remains 2023-07-07.

---

## 5. Changes to the core payload

**Claims and inference steps are unchanged.** All 17 claims and 5 steps in `payload_full.json` are equal as parsed JSON to `examples/jack-ma-ant-ipo/payload.json` (checked by JSON comparison, not a textual diff). The five positions keep their names and `hasFundedUnderwriter=false`; their prose was corrected to remove role conflation and unsupported quantification.

| Position | Change | Rationale |
|---|---|---|
| 1. IPO subscribers | Actual mechanism now records that Ant later said it had no IPO plan; loss absorber states principal was returned but opportunity cost/use of funds was not compensated. | Distinguishes principal, listing and expected gain; links the 2023 no-IPO statement; avoids treating principal return as full redemption. |
| 2. Partner banks / ABS | Actual labels the 1:9 own-contribution figure as a commentator's reported estimate; states that defaults, losses and fee revenue are not reported; capturer/loss absorber no longer imply quantified fees or realised losses. | The packet has no default/loss/fee data; 1:9 is an estimate in T4, not an Ant disclosure. |
| 3. Borrowers | Removed the unquantified claim that Ant "captured origination and service fees on RMB 1.73 trillion"; actual now includes the T5 consumer-harm finding and T9 Xianghubao order; loss absorber records compensation ordered but not evidenced. | Fee revenue is not in the packet; consumer harm and the Xianghubao order are. This keeps the position grounded without treating price/fee as surplus. |
| 4. Merchants | Loss absorber records that no merchant compensation is recorded. | The penalty was imposed on Alibaba; the packet does not record compensation to merchants. |
| 5. Ant shareholders / Ma | Removed "Regulators and the state" as upside capturer; corrected "summoned twice" to the three recorded talks (2 Nov 2020, 26 Dec 2020, 12 Apr 2021); changed "paid" to "penalty imposed" on Ant and its units; recorded no IPO proceeds and no state-funded insurance/fiscal transfer; capturer and loss absorber are now the same pre-IPO equity/control bloc. | The state's role is buyer of last resort, not equity upside-taker or insurer. The fine is imposed on the company and its units, not proved paid by Ma personally. The block held the private upside and bore the penalty/loss of control; the kernel still flags `unfundedUnderwriter` because no dedicated funded mechanism is recorded. This removes the misleading `capturerNotAbsorber` reason for that position, while the five-position unfunded count and risk score remain unchanged. |

**Verify result (saved in `verify_result.json`):**

```text
python -m do_kernel verify --payload reports/cases/ant/payload_full.json
route: f6_Now
validClaims: 16 / totalClaims: 17
boxShiftCount: 3
strippedCount: 1
unfundedCount: 5
lawInflatedCount: 0
brokenReferenceCount: 0
riskScore: 22
```

Positions 1–4 still carry both `unfundedUnderwriter` and `capturerNotAbsorber`; position 5 carries only `unfundedUnderwriter` after the role correction. The five `UnfundedLiability` violations, three `UnmarkedBoxShift` findings and one `StrippedUnits` finding are unchanged from the example payload.

**Why not change the fifth position's `hasFundedUnderwriter`?** The kernel's field asks whether a funded, enforceable mechanism exists. The equity/control bloc bore losses after the fact (penalty on the company/units; lost control; no IPO proceeds), but the packet records no ex ante bond, insurance, liability rule or automatic rebate binding the upside holders to the promise's failure. The flag remains; the brief warns not to read it as a state gain or a state-paid loss.

**Caution on position 5:** the state did gain compliance authority and a penalty was imposed; the packet does not show whether the penalty was collected or what the state's administrative costs were. The position does not say the state gained nothing; it says the state was not the equity capturer or the loss insurer.

---

## 6. Coordination design and validation

### 6.1 Holons and levels

- **20 holons** cover the required minimum: small businesses (`H0`), young people/students/low-income households and Xianghubao participants (`H1`), merchants (`H2`), partner banks/ABS (`H3`), IPO subscribers (`H4`), Ant (`H5`), Alibaba (`H6`), Ant shareholders/Ma (`H7`), SSE/HKEX (`H8`), the Party centre (`H9`), State Council/FSDC (`H10`), PBC (`H11`), CBIRC (`H12`), CSRC (`H13`), SAFE (`H14`), SAMR (`H15`), local governments/local financial regulators (`H16`), the composite state (`H17`), the credit chain (`H18`), and the financial macro-organism (`H19`).
- **The state is decomposed, not black-boxed.** Party centre, FSDC, four regulators, SSE, CSRC refund role, SAMR's Alibaba case and local prior supervision are distinct. `H17` is only a composite for locating the buyer-of-last-resort function; specific acts are attributed to components in the contradictions/promises and in the notes.
- **No single "Beijing" decision.** The packet has no Party or State Council document specifically ordering the Ant suspension or fine. The Party centre's anti-monopoly/disorderly-capital direction is documented (`T5`, `T7`); the FSDC's call for all financial activities to be regulated is documented (`T4`); the line regulators, SSE and CSRC acted through their own instruments.
- **Alibaba is separate from Ant.** SAMR's case (`T6`) is not an Ant penalty. The merchant conflict is handled as promise P5 and Alibaba's De-Yi assessment, not as an Ant contradiction.
- **Ant shareholders/Ma are separate from Ant.** H7 is the declarant/control bloc; its De-Yi tests are `Unknown` because the packet lacks controller-level governance/counterfactual/outcome data. This prevents the promise issuer from being silently treated as tested while keeping the operational tests at Ant.
- **The macro-organism is a frame, not an agent.** H19 is not scored for health and has no De-Yi assessment; the tests apply to Ant, Alibaba, Ma/controller and the state. This follows the philosophy brief's warning against a macro-organism health score.
- **Why no separate holons for lead underwriters, the Xianghubao pool or Yu'ebao investors?** The lead underwriters appear only in the refund (`T10`), not as a separately evidenced actor; Xianghubao participants are consumer beneficiaries in H1; Yu'ebao appears only as a T7 rectification item, not as a separately documented constituency. Adding them would create holons without distinct functions/evidence.

### 6.2 Contradictions / buyer of last resort

| ID | Contradiction | Level | Buyer | Resolution | Buyer performance | Self-audit |
|---|---|---|---|---|---|---|
| X0 | Inclusion/innovation vs consumer protection | H18 credit chain | H17 composite state | `Resolved` at rule/enforcement level | `Partial` | None stated; regulator-led rectification only |
| X1 | Light-capital growth vs prudential stability/risk retention | H18 credit chain | H17 composite state | `Deferred` | `Partial` | None stated; regulator-led review only |
| X2 | Priced listing/subscriber expectation vs regulatory/listing conditions | H8 listing venues | H17 composite state (SSE suspension; CSRC refund guidance) | `Resolved` at listing/refund level | `Partial` | None stated; SSE rules/CSRC guidance only |

`Resolved` means the buyer acted at the rule/enforcement/listing level; it does not mean the lower-rung outcome is measured or achieved. That is why buyer performance is `Partial` in all three. `Deferred` for X1 reflects the draft 30% rule, the three-year transition and the absence of post-2023 end-state data. No buyer is unnamed where one is required; no buyer performance is unsupported by evidence.

The merchant conflict is not one of the three formal contradictions because the speech's "add one, subtract three" claim is not one of the core claim IDs. It is handled as P5, with SAMR (`H15`) as the buyer for the merchant shortfall. This is a representational choice, not a claim that the merchant harm is minor.

### 6.3 Promises / status logic

| ID | Promise | Status | Why not another status |
|---|---|---|---|
| P0 | Ma/controller → consumer inclusion | `Partial` | Consumer harm/caps and the Xianghubao order are evidenced shortfalls; no baseline access measure. Not `Defaulted`: scale and some delivery are recorded, and no access failure is measured. |
| P1 | Ma/controller → small-business inclusion | `Unknown` | RMB 0.42t business loans recorded, but no coverage, pricing, collateral or post-2023 outcomes. Not `Defaulted`: absence of evidence is not default. |
| P2 | Ant → IPO subscribers | `Partial` | Principal returned; listing and expected gain not delivered; no compensation recorded. Not `Redeemed`; not `Defaulted` because principal came back and the record shows a partial remedy, not a total failure of the financial arrangement. |
| P3 | State → public interest | `Partial` | Rules, talks, penalties and normalized regulation recorded; no verified compensation completion or access/service outcome; T9's statement is a regulator claim, not an outcome audit. |
| P4 | Ant → banks/ABS risk control | `Unknown` | 98% funding and Ant's role recorded; no default/loss/bank risk-control data. Not `Defaulted`: no loss finding in the packet. |
| P5 | Alibaba → merchants platform-rule simplification | `Partial` | SAMR finds coercive exclusivity/harm; rule-count reduction unmeasured; no merchant compensation. |
| P6 | State → Xianghubao consumers compensation | `Issued` | Order recorded; no completion evidence. Not `Defaulted`. |
| P7 | Ant → state rectification/FHC/normalized regulation | `Partial` | Regulator says most prominent problems rectified; no independent verification/FHC/licensing/capital/post-2023 evidence. |

**No promise is `Defaulted`.** This is deliberate and consistent with the rubric: the listing and merchant-rule promises have serious shortfalls, but P2's principal was returned and P5's specific rule-count promise is unmeasured; the others have evidenced delivery or no default evidence. If a critic prefers a stricter reading, P2 and P5 are the most arguable candidates for `Defaulted`; the brief explains why `Partial` was chosen. P3/P7 are `Partial` because the state/Ant acted but the record does not verify completion; this is a judgment call and should be revisited if post-2023 evidence appears.

### 6.4 De-Yi and failure modes

- **Ant (H5):** FunctionalSubstitution `Unknown` (no removal counterfactual); UpwardAccountability `Partial` (risk externalised; consumer harm; later penalty/control loss); Nesting `Partial` (access/credit vs consumer harm/caps/Xianghubao; post-2023 access unmeasured); Subsidiarity `Unknown`; failure mode `AccountabilityDecoupling` (partial only).
- **Alibaba (H6):** FunctionalSubstitution `Unknown`; UpwardAccountability `Partial`; Nesting `Partial`; Subsidiarity `Unknown`; failure modes `AccountabilityDecoupling`, `NestingInversion` (partial). This is Alibaba/SAMR, not Ant.
- **H7 controller/declarant:** all four `Unknown`; no failure mode. The packet lacks controller-level governance, accountability and outcome data; the operational tests are at Ant.
- **State (H17):** FunctionalSubstitution `Partial` (real closure; counterfactual stated; net outcome unmeasured); UpwardAccountability `Partial`; Nesting `Partial`; Subsidiarity `Partial`; no failure mode established. The self-audit and outcome gaps are `Partial`/`Unknown`, not `Fail`.
- **Unknowns are first-class.** Eight Unknown tests are recorded: Ant (2), Alibaba (2) and H7 (4); the state has no Unknown test but its four outcomes are Partial. The auto-generated brief flags 8 unknown De-Yi tests total (H5 2, H6 2, H7 4) and 12 Unknown items overall.
- **Failure-mode consistency:** every asserted failure mode maps to a Partial/Fail test; no failure mode is inferred from an Unknown. State has no failure mode; H7 has none.

### 6.5 Contribution versus capture

The packet acknowledges Ant's contribution: innovation/efficiency/inclusion (`T5`), and platform efficiency/inclusion/lower transaction costs (`T7`). It records a 98% external funding share and a reported 1:9 own-contribution estimate (`T4`), plus the draft 30% floor. It does not record fee revenue, margin, cost of capital, losses, or a counterfactual access gain. The reported $315 billion valuation and $34.4 billion raise are media estimates/offering expectations (`T3`), not delivered proceeds. Therefore:

- no "coordination surplus" is computed;
- no finding that Ant's capture exceeded its contribution is made;
- no finding that Ant's return was pure rent is made;
- the structural finding is limited to the small loss-bearing capital share relative to the funding intermediated, and the regulatory response to it.

This is the most important correction to the v0's implicit framing, alongside the state-as-loss-absorber error.

### 6.6 Commands and validation

The `coord` command became available during this work and was run against `payload_full.json`:

```text
python -m do_kernel coord --payload reports/cases/ant/payload_full.json
exit code: 0
routedMode: f4_Then
violations: []
holonCount: 20
contradictionCount: 3
promiseCount: 8
deyiCount: 4
unassignedBuyerCount: 0
unassignedDefaultCount: 0
unknownDeYiTestCount: 8
```

The output is saved in `coord_result.json`. A manual shape/reference check was also run over `coordination.json`:

- JSON parses; top-level keys are exactly `asOf`, `holons`, `contradictions`, `promises`, `deyi`; counts 20/3/8/4.
- Holon IDs unique; constituents resolve; no self-constitution or cycles; all required fields nonblank.
- Contradiction claim IDs resolve to core claims C1–C17; level/buyer IDs resolve; IDs unique; statuses/enums valid; non-Unknown resolution bases, performance evidence and buyer assignments present.
- Promise issuer/beneficiary/residual/buyer IDs resolve; statuses valid; `Partial`/`Defaulted` shortfalls present; non-Unknown statuses have outcome bases and evidence; no `UnassignedDefaultLoss`.
- De-Yi: unique holon refs; all three core tests present; non-Unknown tests have basis/evidence; non-Unknown FunctionalSubstitution has a counterfactual; failure modes consistent with outcomes.
- All evidenceRefs resolve to `D` or `T1`–`T10`.

The deterministic report-brief builder (`do_kernel.report_brief.build_report_brief`) was run with the payload, core report, coord report and `sources.json`; it produced a brief with 12 Unknowns and no "untested promise issuer" warning after the H7 assessment was added. Its output was used only as a cross-check; `brief.md` is the case-specific writer brief.

No public report was written and `check-report` was not run on a public essay.

---

## 7. Source-to-claim coverage map

| Fact used | Source |
|---|---|
| Speech claims, price fixed, 80%, 20%, "add one, subtract three", new finance, 16 years | D |
| Joint talk 2 Nov 2020; Ma/Jing/Hu; four regulators | T1 |
| SSE suspension; Articles 26/60; material matters; 5 Nov application | T2 |
| HK suspension; $34.4b raise; ~$315b valuation; 5 Nov debut; Aramco comparison | T3 |
| FSDC two days before; draft 30%; caps; 3-year transition; cross-province; no inducement; no outsourcing; 2.154t; 98%; 1.73t/0.42t; registered capital; 1:9 estimate; 5x leverage | T4 |
| Consumer harm/complaints; five rectification areas; policy orientation; Party context | T5 |
| Alibaba "choose one of two" from 2015; 18.228b; 4% of 455.712b; 3-year reports; no merchant compensation | T6 |
| Second talk five points; Alipay/Huabei/Jiebei; FHC; high leverage/risk contagion; Yu'ebao; continuity/inclusive finance pledge; Party context | T7 (T7-CN companion for five-point wording) |
| No IPO plan; no controlling shareholder; Ma no longer controls | T8 |
| 7.123b penalty; Xianghubao shutdown/compensation; most prominent problems rectified; normalized regulation | T9 |
| Refund from 6 Nov; CSRC recognition/guidance | T10 |

No fact in the coordination layer or brief relies on an unlisted source. The T7-CN page is used only to verify/complement T7; T7 remains the packet's source entry.

---

## 8. What would change the verdict

**Toward a stronger state performance finding / a more positive reading**

- Final rule text and implementation data showing the 30% own-contribution rule and caps were adopted, enforced, and did not reduce access for the 80%.
- Verified Xianghubao compensation completion and evidence that consumer harm fell.
- Independent evaluation or audit showing the state's closure improved borrower welfare or financial stability; published outcome metrics, review dates or sunset triggers.
- Verified establishment/licensing of Ant's financial holding company and credible capital/leverage data.
- Post-2023 evidence that Ant resumed a listing on terms that protected subscribers, or that the state compensated subscribers for the cancelled allocation.

**Toward a more negative state performance finding**

- Evidence the new rules cut credit access for low-income/young/small-business borrowers, or that the income cap excluded students/low-income borrowers in a measured way.
- Evidence compensation was not paid, or Xianghubao consumers bore losses without recourse.
- Evidence the state's closure was driven by a direct Party/State Council order rather than rule-based action, or that regulators had no self-correction/outcome review; evidence of state fiscal costs/backstop.
- Evidence the listing suspension was arbitrary or not grounded in the stated disclosure/listing conditions; evidence subscribers were misled.

**Toward a different contribution/capture finding**

- Ant fee/revenue, net margin, cost-of-capital, loss/ABS-performance, borrower-level pricing/access data, or a credible counterfactual showing whether its coordination contribution exceeded its capture (or vice versa).
- Evidence banks/ABS suffered material losses or that Ant's risk-control model performed worse/better than the record shows.

**Toward different attributions**

- A prospectus/underwriting agreement showing contractual listing or compensation promises to subscribers (would strengthen a `Defaulted` or contractual-basis reading of P2).
- An HKEX primary notice or filing with different Hong Kong facts.
- A Party/State Council document specifically ordering the Ant suspension/fine (would change the composite-buyer attribution).
- Evidence that Ant and Alibaba are not meaningfully separate for the relevant conduct, or that Ant's shareholders/controller had different exposures (would change H6/H7).

**Toward a different merchant finding**

- Merchant-level evidence of losses or capacity atrophy, or evidence on whether "add one, subtract three" reduced rule count/burden, or evidence of merchant compensation.

---

## 9. Open evidence gaps, prioritized

1. Ant IPO prospectus/registration/filing, subscription terms, refund mechanics and underwriter agreement.
2. Final online micro-lending rules and implementation/transition data.
3. Post-2023 outcomes: Xianghubao compensation; FHC establishment/licensing; capital/leverage; credit access; loan performance; Ant IPO status; normalized-regulation results.
4. Independent audit/outcome evaluation of the regulators' choices; state self-audit; any Party/State Council decision record.
5. Removal counterfactual and baseline access data for Ant's credit model and Alibaba's platform.
6. Ant fee/revenue/margin/cost-of-capital/loss data; bank/ABS exposure and loss data.
7. Borrower-level data (income, loan size, pricing, defaults, student lending); Xianghubao participant data.
8. Merchant-level data (count, channel access, losses, compensation, compliance reports).
9. HKEX primary filing/notice.
10. Evidence on local government/regulator actions and on the Ant/Alibaba ownership/control structure.

---

## 10. Reproduce

From the repository root:

```powershell
python -m do_kernel verify --payload "reports\cases\ant\payload_full.json"
python -m do_kernel coord --payload "reports\cases\ant\payload_full.json"
```

The saved outputs are `verify_result.json` and `coord_result.json`. The source index is `sources.json`; T7-CN is marked as a fetched companion.

---

## 11. Limits of this dossier

- The kernel checks structure and internal consistency, not the truth of the extraction; the source packet is the factual limit.
- The state composite and macro-organism are interpretive frames; the component holons and specific acts are where the evidence sits.
- Promise statuses P2/P3/P5/P7 involve judgment; the reasoning is stated in §6.3 and the brief so a critic can challenge it.
- The H7 De-Yi tests are all Unknown; this is a limit, not a failure finding.
- No post-2023 source was fetched; the dossier deliberately preserves the gap rather than filling it with current news.
- The T7 English page was not fully extractable; the official Chinese companion was used and is disclosed. The public writer should verify any direct quotation against the linked page.
- No source URL was altered, and no invented URL, date, quote or amount is used.

---

## 12. Editorial review record

- **Report:** `reports/jack-ma-ant-ipo.md`. **Approved brief:** `reports/cases/ant/brief.md`.
- **Deterministic check:** `check-report` passed; the text is under the brief's 1,900-word ceiling.
- **Independent critic, round 1:** 8 gates pass, G4 and G10 needed work, with must-fix items M1–M9 (chronology, role separation and "buyer of last resort" naming, state upward accountability, pledge/transition attribution, Ant/Alibaba removal and subsidiarity Unknowns, rules-drafting attribution, "lower of" cap wording, payer precision, link attribution, and the length target). The text and brief were revised.
- **Independent critic, round 2:** all ten gates (G1–G10) pass; no must-fix items; **publish**. Non-blocking note: 1,888 words is 88 over the 1,800 target but within the brief's 1,900 ceiling.
- The report's residual risk lies in the packet's gaps, not in the prose: no prospectus, no final rule text, no independent audit of the regulators, and no post-2023 outcomes. Those are carried as Unknown/Issued and falsifiers.

---

## 13. Kernel suite pilot (2026-12-16)

The optional coordination layer was also run as four independent kernels through the new
kernel suite (`python -m do_kernel suite ...`). Outputs are in `suite/`:

- `holon`: clean; 20 holons, 19 constituent edges.
- `promise`: clean; 8 promises (5 partial, 1 issued, 2 unknown).
- `contradiction`: clean; 3 contradictions (2 resolved, 1 deferred).
- `deyi`: structurally clean; 4 assessments, 16 tests, 8 partial, 8 unknown, 3 failure modes.
- `gap_register.json`: 30 gaps — 22 static manifest gaps (17 kernel gaps plus 5 suite gaps)
  and 8 case-specific Unknown De-Yi tests.
- `briefs/{holon,promise,contradiction,deyi}.md`: one internal brief per kernel; no
  composite verdict or score is produced.

These are pilot research passes, not a revised public report. The current
`reports/jack-ma-ant-ipo.md` remains the two-kernel (core + coordination) baseline; a
multi-brief synthesis for the suite is the next reporting step.
