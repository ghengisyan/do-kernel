# DO Kernel Ledger — Jack Ma's Bund Summit speech, the suspended Ant Group IPO, and China's fintech policy reversal (2020-2023)

- **Run:** `run-20261216-062327-d7ba`
- **Created:** 2026-12-16T06:23:27Z
- **Route:** `f6_Now` — halted for axis/underwriter review
- **Risk score:** 22
- **Claims:** 16 valid / 17 total
- **Violations:** 9 (unfunded 5, box shifts 3, stripped units 1, law inflation 0, broken references 0)
- **Extraction:** model `deepseek-chat`, prompt `do-kernel-2026-12-16.1`, learning version `2`

> The kernel checks internal consistency of the extracted tags and accounting fields. It does not prove that the tags faithfully describe the source text; that is why human feedback is part of the loop.

## Source documents
| ID | Role | Title | URI | Type | Chars |
|---|---|---|---|---|---:|
| D | declared | 【直击外滩峰会】马云谈蚂蚁金服：已经确定上市定价，史上最大规模IPO在纽约之外定价“这是第一次”_手机新浪网 | https://finance.sina.cn/2020-10-24/detail-iiznezxr7822222.d.html?sinawapsharesource=newsapp | text/html | 4618 |
| T1 | trace | 四部门联合约谈蚂蚁集团有关人员_中国证券监督管理委员会 | https://www.csrc.gov.cn/csrc/c100028/c1000675/content.shtml | text/html | 393 |
| T2 | trace | Decision to Suspend the Listing of Ant Group Co., Ltd. on the STAR Market \| SHANGHAI STOCK EXCHANGE | https://english.sse.com.cn/news/newsrelease/c/5253317.shtml | text/html | 1413 |
| T3 | trace | Ant Group's IPO suspended - Chinadaily.com.cn | http://global.chinadaily.com.cn/a/202011/03/WS5fa15639a31024ad0ba82dc9.html | text/html | 1911 |
| T4 | trace | 严禁跨省、联合贷款"限杠杆"，网络小贷新规对蚂蚁影响多大 | http://www.nifd.cn/mediacoverage/Details/454 | text/html | 3242 |
| T5 | trace | 中国人民银行副行长潘功胜就金融管理部门约谈蚂蚁集团有关情况答记者问 | https://www.pbc.gov.cn/goutongjiaoliu/113456/113469/2025092212551250640/index.html | text/html | 1413 |
| T6 | trace | 市场监管总局依法对阿里巴巴集团控股有限公司在中国境内网络零售平台服务市场实施"二选一"垄断行为作出行政处罚 | https://www.samr.gov.cn/zt/qhfldzf/art/2021/art_a10f74fa09cd49ee8db7804ba834db2a.html | text/html | 918 |
| T7 | trace | PBC Deputy Governor Pan Gongsheng Answers Press Questions on Second Regulatory Talk with Ant Group | https://www.pbc.gov.cn/en/3688110/3688175/2025080817533693660/index.html | text/html | 8561 |
| T8 | trace | No plan to launch IPO, Ant Group says - Chinadailyglobal.com | http://global.chinadaily.com.cn/a/202301/09/WS63bb7c69a31057c47eba8747.html | text/html | 986 |
| T9 | trace | 金融管理部门善始善终推进平台企业金融业务整改 着力提升平台企业常态化金融监管水平 | https://www.pbc.gov.cn/goutongjiaoliu/113456/113469/2025092212553350317/index.html | text/html | 773 |
| T10 | trace | CSRC Spokesman Commented on Ant Group’s Plan to Refund Investors’ A-share Subscription Funds_CSRC | https://www.csrc.gov.cn/csrc_en/c102030/c1370477/content.shtml | text/html | 1129 |

## Claims and registers
| ID | Actor | Claim | Register | Conf. | Units | Kernel flag |
|---|---|---|---|---:|---|---|
| C1 | Jack Ma (Alibaba founder), Bund Summit speech | Ant Group's listing price was fixed in Shanghai the night before, and pricing the largest IPO in human history outside New York is a first. | 1P / Survival Pattern | 90 | Ant Group IPO listing price fixed in Shanghai, 23 October 2020; largest IPO in human history priced outside New York | clear |
| C2 | Jack Ma, Bund Summit speech | Internet finance requires three core elements — rich data, big-data-based risk control technology, and a credit system — and by that standard P2P is not internet finance at all. | 1P / Survival Pattern | 85 | three core elements: rich data, big-data risk control technology, big-data credit system; several thousand P2P companies in China | clear |
| C3 | Jack Ma, Bund Summit speech | Doing risk-free innovation is killing innovation; setting risk control to zero is the biggest risk of all. | 1L / Immanent Law | 95 | — (empty) | StrippedUnits |
| C4 | Jack Ma, Bund Summit speech | Supervision and control are two different things: supervision watches you develop, control intervenes when there is a problem; China's control capacity is strong but its supervisi… | 1P / Survival Pattern | 80 | supervision (监) capacity vs control (管) capacity of Chinese regulators | clear |
| C5 | Jack Ma, Bund Summit speech | China's problem is not systemic financial risk but a lack of a financial ecosystem; the Basel Accords resemble an old-age club treating the aging of a decades-old financial system. | 1P / Survival Pattern | 75 | Basel Accords risk-control standards; China's financial ecosystem (lakes, ponds, streams, wetlands) | clear |
| C6 | Jack Ma, Bund Summit speech | The essence of finance is credit; banks still operate on a pawnshop mentality of collateral and guarantees, which must be replaced by a big-data-based credit system. | 1L / Immanent Law | 90 | collateral and guarantee requirements of Chinese banks; big-data-based credit system | clear |
| C7 | Jack Ma, Bund Summit speech | The future financial system must move from serving 20% of people to serving 80% small businesses and young people, judged solely by inclusiveness, greenness and sustainability, wi… | 2L / Transcendent Ground | 85 | 20% of people served today vs 80% small businesses and young people; big data, cloud computing, blockchain technologies | clear |
| C8 | Jack Ma, Bund Summit speech | New finance is the direction of the future and will rise regardless of whether anyone likes it or does it; if inclusiveness, greenness and sustainability are a mistake, Ant is wil… | 2L / Transcendent Ground | 90 | Ant Group's 16 years of exploration | clear |
| C9 | PBC, CBIRC, CSRC, SAFE (four financial regulators) | On 2 November 2020 the four regulators jointly conducted a regulatory talk with Ant Group's actual controller Jack Ma, chairman Eric Jing and president Simon Hu. | 1L / Immanent Law | 100 | four regulators: PBC, CBIRC, CSRC, SAFE; Ant Group actual controller Jack Ma, chairman Jing Xiandong, president Hu Xiaoming; 2 November 2020 | clear |
| C10 | Shanghai Stock Exchange | Because Ant Group reported material matters including a change in the regulatory environment for fintech, it may no longer meet listing or disclosure conditions, and the SSE suspe… | 1L / Immanent Law | 100 | Ant Group STAR Market listing application of 5 November 2020; Article 26, Measures for Administration of Registration of IPO Stocks on the… | clear |
| C11 | Ant Group and lead underwriters, as reported by CSRC | Following the SSE suspension, Ant Group and its lead underwriters agreed to refund IPO subscription funds to all online, offline and strategic investors starting 6 November 2020. | 1L / Immanent Law | 100 | online, offline and strategic IPO investors; refund process starting 6 November 2020; A-share subscription funds | clear |
| C12 | CBIRC and PBC (draft rules), reported by NIFD | The draft online micro-lending rules require a micro-lender's own contribution in any single joint loan to be at least 30%, cap a natural person's single-borrower balance at RMB 3… | 1L / Immanent Law | 95 | 30% minimum own contribution per joint loan; RMB 300,000 single natural-person balance cap; one-third of three-year average annual income;… | clear |
| C13 | NIFD report on Ant Group's lending structure | As of end-June 2020 Ant Group had RMB 2.154 trillion in credit scale, of which 98% of funds came from partner banks and ABS issuance, with RMB 1.73 trillion consumer loans and RMB… | 1P / Survival Pattern | 90 | RMB 2.154 trillion credit scale as of end-June 2020; 98% of funds from partner banks and ABS; RMB 1.73 trillion consumer loans; RMB 0.42 tr… | clear |
| C14 | PBC Deputy Governor Pan Gongsheng, on behalf of four regula… | Regulators found Ant Group's governance unsound, its legal awareness weak with regulatory arbitrage, its use of market dominance to exclude competitors, and consumer rights harmed… | 1L / Immanent Law | 100 | five rectification requirements: payment fundamentals, licensed personal credit reporting, financial holding company, prudential lending/in… | clear |
| C15 | State Administration for Market Regulation (SAMR) | SAMR found Alibaba abused dominance in China's online retail platform services market since 2015 through 'choose one of two' requirements on merchants, and on 10 April 2021 fined… | 1L / Immanent Law | 100 | RMB 18.228 billion fine; 4% of RMB 455.712 billion 2019 China sales; conduct since 2015; three years of compliance self-inspection reports;… | clear |
| C16 | Financial regulators (PBC, CBIRC, CSRC, SAFE) | On 7 July 2023 regulators fined Ant Group and its subsidiaries RMB 7.123 billion including confiscated illegal gains, ordered the shutdown of the irregular 'Xianghubao' mutual-aid… | 1L / Immanent Law | 100 | RMB 7.123 billion fine including confiscated illegal gains; Xianghubao business shutdown; 7 July 2023; normalized regulation transition | clear |
| C17 | Ant Group spokesperson | Ant Group has no plan to launch an IPO and no shareholder, alone or jointly, will control the company after voting-rights adjustments, meaning Jack Ma no longer controls Ant. | 1P / Survival Pattern | 90 | Ant Group IPO plan; shareholder voting rights adjustments, January 2023 | clear |

## Inference steps
| Step | Premise | Conclusion | Connective | Explicit weave? |
|---:|---|---|---|---|
| 0 | C2 | C3 | implies ⚠ unmarked shift | no |
| 1 | C4 | C5 | implies | no |
| 2 | C6 | C7 | demands ⚠ unmarked shift | no |
| 3 | C7 | C8 | proves | no |
| 4 | C1 | C8 | implies ⚠ unmarked shift | no |

## Welfare positions (declared vs. actual)
| Position | Declared promise | Actual 1P mechanism | Upside capturer | Loss absorber | Funded? |
|---|---|---|---|---|---|
| Retail and strategic IPO subscribers (online, offline, strategic inve… | A record IPO priced outside New York, with the listing price already fixed in Shanghai on 23 October 2020 and debut scheduled for 5 Novembe… | The SSE suspended the STAR Market listing on 3 November 2020 and Ant and its underwriters refunded subscription funds from 6 November 2020; the Hong Kong listi… | Ant Group and its pre-IPO shareholders, who had the pricing fixed bef… | Subscribers, who bore the opportunity cost and locked-up funds during… | NO |
| Partner banks and ABS investors funding Ant's RMB 2.154 trillion cred… | Big-data risk control and a credit system would replace the pawnshop mentality and extend finance to 80% small businesses and young people. | 98% of Ant's credit funds came from partner banks and ABS while Ant's own micro-lending subsidiaries contributed roughly 1:9 in joint loans; the draft rules ra… | Ant Group, which originated, approved and serviced the loans while ho… | Partner banks and ABS holders, who held most of the credit exposure a… | NO |
| Individual online micro-borrowers (natural persons, including student… | Inclusive finance serving 80% small businesses and young people, with credit equal to wealth and no collateral required. | Regulators capped single natural-person balances at RMB 300,000 or one-third of three-year average annual income, barred inducing over-indebtedness, and ordere… | Ant Group and its lending partners, who captured origination and serv… | Borrowers, who absorbed over-indebtedness risk and the loss of Xiangh… | NO |
| Platform merchants on Alibaba's online retail market | A platform ecosystem governed by rules such as 'add one, subtract three' that would keep regulation thin and let merchants operate freely. | SAMR found Alibaba since 2015 required merchants to 'choose one of two' platforms, excluding competitors and harming merchant rights, and fined Alibaba RMB 18.… | Alibaba Group, which used platform rules, data and algorithms to main… | Merchants, who lost access to competing platforms and absorbed the re… | NO |
| Ant Group shareholders and Jack Ma as controlling shareholder | Ant's 16-year exploration of inclusiveness, greenness and sustainability would be vindicated by history, with new finance rising regardless… | Ant was summoned twice, forced into a five-part rectification including a financial holding company, fined RMB 7.123 billion in 2023, and in January 2023 restr… | Regulators and the state, which captured compliance authority and nor… | Ant shareholders and Jack Ma, who lost control, the IPO proceeds and… | NO |

## Kernel violations
1. **StrippedUnits** — Claim `C3` (Jack Ma, Bund Summit speech): claim declares no units
2. **UnmarkedBoxShift** — `C2` (1P) → `C3` (1L) via 'implies'.
3. **UnmarkedBoxShift** — `C6` (1L) → `C7` (2L) via 'demands'.
4. **UnmarkedBoxShift** — `C1` (1P) → `C8` (2L) via 'implies'.
5. **UnfundedLiability** — Position `Retail and strategic IPO subscribers (online, offline, strategic investors)`: upside captured by `Ant Group and its pre-IPO shareholders, who had the pricing fixed before the suspension`, loss absorbed by `Subscribers, who bore the opportunity cost and locked-up funds during the refund window; no compensation for the lost allocation is recorded`; issue(s): unfundedUnderwriter, capturerNotAbsorber.
6. **UnfundedLiability** — Position `Partner banks and ABS investors funding Ant's RMB 2.154 trillion credit book`: upside captured by `Ant Group, which originated, approved and serviced the loans while holding a small share of the capital`, loss absorbed by `Partner banks and ABS holders, who held most of the credit exposure and the tail risk of consumer loans`; issue(s): unfundedUnderwriter, capturerNotAbsorber.
7. **UnfundedLiability** — Position `Individual online micro-borrowers (natural persons, including students)`: upside captured by `Ant Group and its lending partners, who captured origination and service fees on RMB 1.73 trillion of consumer loans`, loss absorbed by `Borrowers, who absorbed over-indebtedness risk and the loss of Xianghubao coverage without a funded underwriter`; issue(s): unfundedUnderwriter, capturerNotAbsorber.
8. **UnfundedLiability** — Position `Platform merchants on Alibaba's online retail market`: upside captured by `Alibaba Group, which used platform rules, data and algorithms to maintain and enhance its market power`, loss absorbed by `Merchants, who lost access to competing platforms and absorbed the restriction on their sales channels`; issue(s): unfundedUnderwriter, capturerNotAbsorber.
9. **UnfundedLiability** — Position `Ant Group shareholders and Jack Ma as controlling shareholder`: upside captured by `Regulators and the state, which captured compliance authority and normalized oversight over platform finance`, loss absorbed by `Ant shareholders and Jack Ma, who lost control, the IPO proceeds and paid RMB 7.123 billion in fines and confiscations`; issue(s): unfundedUnderwriter, capturerNotAbsorber.

## Evidence anchors
- **C1** [D]: “昨晚在上海确定了蚂蚁金服的上市定价。“这么大一次全人类有史以来最大的上市，在纽约以外定价，这是第一次” — EN: “Last night in Shanghai the listing price of Ant Financial was fixed. 'Such a huge listing, the largest in human history, priced outside New York — this is the first time.'”
- **C2** [D]: “互联网金融必须要有三个核心的要素——丰富的数据、基于大数据的风控技术和信用体系。用这三个标准来衡量，P2P根本不是互联网金融” — EN: “Internet finance must have three core elements — rich data, big-data-based risk control technology, and a credit system. Measured by these three standards, P2P is not internet finance at all.”
- **C3** [D]: “做没有风险的创新，就是扼杀创新，很多时候，把风险控制为零才是最大的风险。” — EN: “Doing risk-free innovation is strangling innovation; often, setting risk control to zero is the greatest risk.”
- **C4** [D]: “监和管是两回事，监是看着你发展，管是有问题的时候来管。我们现在是管的能力越来越强，而监的能力不足。” — EN: “Supervision and control are two different things: supervision watches you develop, control intervenes when there is a problem. Our control capacity is growing stronger while our supervision capacity is insufficient.”
- **C5** [D]: “巴塞尔比较象一个老年人俱乐部，要解决的是运转了几十年的金融体系老化的问题，系统复杂的问题。但是中国的问题正好相反，不是金融系统性风险，而是缺乏金融生态系统的风险。” — EN: “Basel is like an old-age club, solving the aging and complexity of a financial system that has run for decades. But China's problem is the opposite: not systemic financial risk, but the risk of lacking a financial ecosystem.”
- **C6** [D]: “金融的本质是信用，我们必须改掉金融的当铺思想，依靠信用体系。” — EN: “The essence of finance is credit; we must abandon the pawnshop mentality in finance and rely on a credit system.”
- **C7** [D]: “未来的金融体系，要从帮助20%的人，到帮助80%的小企业和年轻人” — EN: “The future financial system must move from helping 20% of people to helping 80% small businesses and young people.”
- **C8** [D]: “新金融是未来的方向，不管我们高兴不高兴，它一定会起来；不管我们做不做，一定会有人去做。” — EN: “New finance is the direction of the future; whether we are happy or not, it will surely rise; whether we do it or not, someone will surely do it.”
- **C9** [T1]: “中国人民银行、中国银保监会、中国证监会、国家外汇管理局对蚂蚁集团实际控制人马云、董事长井贤栋、总裁胡晓明进行了监管约谈。” — EN: “The People's Bank of China, China Banking and Insurance Regulatory Commission, China Securities Regulatory Commission and State Administration of Foreign Exchange conducted a regulatory talk with Ant Group's actual controller Jack Ma, chairman Jing Xiandong and president Hu Xiaoming.”
- **C10** [T2]: “Due to the material matters reported, your company may no longer meet the conditions for offering and listing, or the requirements for information disclosure.”
- **C11** [T10]: “The Ant Group and its lead underwriters have therefore reached consensus to refund IPO subscription funds to all online, offline and strategic investors, with a process starting from Friday, November 6, 2020.”
- **C12** [T4]: “在单笔联合贷款中，经营网络小额贷款业务的小额贷款公司的出资比例不得低于30%。” — EN: “In a single joint loan, the contribution ratio of a micro-lending company operating online micro-lending business must not be lower than 30%.”
- **C13** [T4]: “蚂蚁集团目前有共计21540亿元信贷规模，其中98%的资金来自合作银行和发行ABS。” — EN: “Ant Group currently has a total credit scale of RMB 2,154 billion, of which 98% of funds come from partner banks and ABS issuance.”
- **C14** [T5]: “公司治理机制不健全；法律意识淡漠，藐视监管合规要求，存在违规监管套利行为；利用市场优势地位排斥同业经营者；损害消费者合法权益，引发消费者投诉等。” — EN: “Corporate governance mechanisms are unsound; legal awareness is weak, regulatory compliance requirements are disregarded, and there is regulatory arbitrage; market dominance is used to exclude同业 competitors; consumer rights are harmed, triggering consumer complaints.”
- **C15** [T6]: “并处以其2019年中国境内销售额4557.12亿元4%的罚款，计182.28亿元。” — EN: “and imposed a fine of 4% of its 2019 China sales of RMB 455.712 billion, totaling RMB 18.228 billion.”
- **C16** [T9]: “对蚂蚁集团及旗下机构处以罚款（含没收违法所得）71.23亿元。要求蚂蚁集团关停违规开展的“相互宝”业务，并依法补偿消费者利益。” — EN: “Imposed a fine (including confiscation of illegal gains) of RMB 7.123 billion on Ant Group and its subsidiaries, and required Ant Group to shut down the irregularly operated 'Xianghubao' business and compensate consumers according to law.”
- **C17** [T8]: “Ant Group has been focusing on its business rectification and optimization, and does not have a plan for an IPO”
- **position:0** [T10]: “The Ant Group and its lead underwriters have therefore reached consensus to refund IPO subscription funds to all online, offline and strategic investors, with a process starting from Friday, November 6, 2020.”
- **position:1** [T4]: “蚂蚁集团目前有共计21540亿元信贷规模，其中98%的资金来自合作银行和发行ABS。” — EN: “Ant Group currently has a total credit scale of RMB 2,154 billion, of which 98% of funds come from partner banks and ABS issuance.”
- **position:2** [T4]: “对自然人的单户网络小额贷款余额原则上不得超过人民币30万元，不得超过其最近3年年均收入的三分之一” — EN: “For a natural person, the single-borrower online micro-loan balance in principle must not exceed RMB 300,000 and must not exceed one-third of their average annual income over the last three years.”
- **position:3** [T6]: “对平台内商家提出“二选一”要求，禁止平台内商家在其他竞争性平台开店或参加促销活动” — EN: “Imposed 'choose one of two' requirements on platform merchants, prohibiting them from opening stores or joining promotions on other competing platforms.”
- **position:4** [T8]: “The move means Alibaba's founder Jack Ma will no longer control the Chinese financial technology company after a series of adjustments that change the exercise of voting rights from Ant's major shareholders.”

## Questions the kernel surfaces
1. What concrete unit, boundary, or survival problem was erased to make claim `C3` look universal?
2. How does `C2` (1P) become `C3` (1L) through the unmarked connective 'implies'?
3. How does `C6` (1L) become `C7` (2L) through the unmarked connective 'demands'?
4. How does `C1` (1P) become `C8` (2L) through the unmarked connective 'implies'?
5. If the bet behind 'Retail and strategic IPO subscribers (online, offline, strategic investors)' fails, who actually pays — Ant Group and its pre-IPO shareholders, who had the pricing fixed before the suspension or Subscribers, who bore the opportunity cost and locked-up funds during the refund window; no compensation for the lost allocation is recorded — and what enforceable mechanism makes that transfer real?
6. If the bet behind 'Partner banks and ABS investors funding Ant's RMB 2.154 trillion credit book' fails, who actually pays — Ant Group, which originated, approved and serviced the loans while holding a small share of the capital or Partner banks and ABS holders, who held most of the credit exposure and the tail risk of consumer loans — and what enforceable mechanism makes that transfer real?
7. If the bet behind 'Individual online micro-borrowers (natural persons, including students)' fails, who actually pays — Ant Group and its lending partners, who captured origination and service fees on RMB 1.73 trillion of consumer loans or Borrowers, who absorbed over-indebtedness risk and the loss of Xianghubao coverage without a funded underwriter — and what enforceable mechanism makes that transfer real?
8. If the bet behind 'Platform merchants on Alibaba's online retail market' fails, who actually pays — Alibaba Group, which used platform rules, data and algorithms to maintain and enhance its market power or Merchants, who lost access to competing platforms and absorbed the restriction on their sales channels — and what enforceable mechanism makes that transfer real?
9. If the bet behind 'Ant Group shareholders and Jack Ma as controlling shareholder' fails, who actually pays — Regulators and the state, which captured compliance authority and normalized oversight over platform finance or Ant shareholders and Jack Ma, who lost control, the IPO proceeds and paid RMB 7.123 billion in fines and confiscations — and what enforceable mechanism makes that transfer real?

## Feedback loop
Record a correction so the next extraction can use it:

```powershell
python -m do_kernel feedback add --run run-20261216-062327-d7ba --target claim:C1 --verdict false_positive --note "why this flag is wrong"
```

Optional consolidation into versioned lessons: `python -m do_kernel learn`. Rollback: `python -m do_kernel lessons rollback`.
