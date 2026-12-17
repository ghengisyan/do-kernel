# Independent critic and fact-check — Chen Jining, Lean rebuild r3

> **SUPERSEDED 17 December 2026.** This review covers the first Lean-first attempt (v1),
> whose brief was rejected by the user as an 82 KB fact dossier and whose essay was rejected as
> a summary with no point. It is retained as history and is **not clearance** for the current
> case. The current review is `reviews/ec/critic-chen-jining-lean-r4.md`.

**Review date:** 17 December 2026  
**Scope:** `writer-run` essay, thread and writer-note; approved brief and source packet; payload, Python verification and Lean result. I did not read the pre-Lean drafts, pre-Lean reviews, or another case.

## Verdict

**REVISE — 2 blocking items: 2 factual/evidence-label items and 0 writing/process items.**

The reconstructed essay is close. Its approved thesis is carried through without drift, the 7 December readout does real analytic work, and the piece is markedly disciplined about the Unknown. It is not publishable as it stands because one legally sensitive Huang sentence drops the packet's distinction between kinds of reporting, and the closing recapitulation turns the inquiry's *announcement* time into the time the inquiry *opened*. Both are narrow, fixable defects. Even after they are fixed, mandatory human legal/editorial sign-off remains outstanding; the gate and this review do not supply it.

## Files and hashes reviewed

SHA-256 values are of the files as read. Line references below are to these files.

| File | SHA-256 |
|---|---|
| `reports/ec-cases/chen-jining/writer-run/essay.md` | `a0966491b310656bac525841936ec22256704a4ff929851b4748a29a7135dfe1` |
| `reports/ec-cases/chen-jining/writer-run/thread.md` | `1d8a44c1fa3a22c19b824975c5405b1dcffa8b45469fa3af07e4bc2d04a5988b` |
| `reports/ec-cases/chen-jining/writer-run/writer-note.md` | `147df1de2cc639b14d7183cb93c05d76b38cc9c6f8ebc34055c833a7cf26f4c2` |
| `reports/ec-cases/chen-jining/brief.md` | `a855b1e9e4fcafb0894a1f5d21faa101c364444e0443f72d3317da09ccfefedb` |
| `reports/ec-cases/chen-jining/sources.json` | `ceaa4fd5e35af5918a9536d5ab915b81ebc32b7f0784da3095c2c7292cfae53c` |
| `reports/ec-cases/chen-jining/payload.json` | `976155248988adbea9e62aa37fa67b6011ea8cf38860915eeb6c0a44c6a5ef42` |
| `reports/ec-cases/chen-jining/lean_result.json` | `ca130cfdb0a51e347d9518745ea76b76298613270835baeecb32914df2030e73` |

The source and payload hashes match the values recorded in the brief. The Lean wrapper file's hash is `ca130cfd…`; its inner `leanResult` object hashes to `f254474b06390356e16537b57461adfaefd6ac94fd631e3c6403df4d8846c3f9`, which is the `leanResultSha256` recorded in the wrapper and the value cited by the brief. There is no mismatch once the wrapper and the hashed object are distinguished.

Also read for the audit: `verify_result.json` (`4ca977d5ed3033399d81d85bad156ca0707e302d8146e4505ecdf05643fdaca6`), `writer-run/writing_checks.json` (`39176c70cfa537556f117fd60be4b50b673c7eea5e80c09f61bac8959c76edbf`), `notes.md`, `timeline.md`, the two rubric files and `writers/lin-suwen.md`.

## Blocking items

### Factual and evidence-label blocks

1. **Huang's corporate description and “not charged” status lose their source grades — `essay.md` line 17.** The sentence is: “Alice Huang, Megaspeed's former executive and controlling shareholder, has not been charged with any crime, according to reporting.” The description “former executive and controlling shareholder” comes from a `reported` corporate-records account (S60; roles also reported in S41–S44), not a verified register. More importantly, “has not been charged with any crime” comes from S43, whose source note and brief instruction expressly require it to be treated as **`reported-unverified`**: Anadolu is summarising a CBS report that itself rests on unnamed sources. “According to reporting” is a generic hedge; it is not the packet's required label and is weaker than the grade the packet attaches. This is a label upgrade by omission in a passage the brief marks for mandatory legal review.  
   **Required fix:** attribute the corporate description as reported (for example, “according to corporate records reviewed by C4ADS and cited by reporting”) and label the charging-status account explicitly, for example: “A reported-unverified account, based on unnamed sources, said Huang has not been charged with any crime.” Do not promote either to verified or turn the charging status into an official finding. Keep “former executive and controlling shareholder,” not “founder.”

2. **The inquiry is said to have opened at the announcement time — `essay.md` line 25.** The sentence says: “It can say that the central leadership opened an inquiry into Chen at 19:30 on 24 November and that Shanghai's standing committee declared its support that evening.” S01 establishes that **Xinhua announced at 19:30** that Chen was then under review and investigation. It does not establish that the inquiry began at 19:30; it shows a public announcement of an inquiry already described as ongoing. The essay gets this right in its opening (“had announced”); the final limit paragraph slips from disclosure to commencement.  
   **Required fix:** “It can say that Xinhua announced at 19:30 on 24 November that Chen was under investigation …”. Do not date the opening, decision, or start of the investigation.

### Writing/process blocks

None. The remaining writing points below are improvements, not publication blockers.

## Thesis, perspective, stakes and anchor

- **Thesis carried:** The thesis in `essay.md` line 5 is substantively the approved `writer-note.md` thesis, not a new or weaker claim. The essay argues that the centre visibly changed the office-holder and kept the stated growth mission while leaving the reason and the reported costs unresolved. It takes a stance rather than surveying: the record establishes the action and retention, not cause, guilt, closure, or a final allocation.
- **Rivals:** The “dramatic rival” is a real interpretative camp in the packet: ABC's AI-scandal framing (S17) and the WSJ's reported-unverified frustration account (S24) are genuine examples. The “quieter rival” (line 21) — that official silence settles the matter or that the official's departure necessarily discards the policy — is a constructed foil rather than a documented position. It is clearly presented as a rival reading, and the dramatic rival is sufficient to give the essay a real opponent, so this is not a thesis failure. It would be stronger if the quiet alternative were framed as a temptation/inference rather than as a camp.
- **Perspective and stakes:** The stance is diagnostic and explicit: what the record can and cannot support, who is exposed, and what would settle the gap. The reader is asked to shift from “what did Chen do?” or “was it the chip scandal?” to “what did the centre do, what did it retain, and what remains unowned?” That is a usable change in attention. The body does not need a first-person claim to a special vantage; its restraint is the earned perspective.
- **Anchor:** The 7 December readout is not merely a decorative lead. It supplies the central contrast — a replacement and discipline language beside the retained “five centres” and “high-quality development” — and returns at lines 11, 21, 25 and 27. The final boundary (“shown what it did, not why”) is a real ending, not a slogan or a summary.
- **No structural overclaim:** The essay nowhere says that the framework, a kernel, a payload, or a formal proof establishes guilt, motive, competence, selection, learning, or closure. It does not state the actual selection criterion as fact, does not claim the inquiry was caused by AI/Nvidia, does not say the CSRC review is official, and does not say the 2027 criterion is settled.

## Fact-check table

Verdict key: `ok`, `upgrade`, `unsupported`, `wrong`, `Unknown-ok`. Labels in the table are the packet's grades, shown in plain form. “Official” here means verified as the official act or wording, not verified as proof of an underlying allegation.

| # | Load-bearing claim or quote | Source ID | Packet label | Verdict |
|---|---|---|---|---|
| 1 | 7 Dec citywide leading-cadres meeting; Shi Taifeng, Politburo member and Organization Department head, announced the central decision; Zhang Guoqing, Vice-Premier and Politburo member, appointed concurrently as member, Standing Committee member and Shanghai secretary | S11; S09–S10 | verified official | ok |
| 2 | At that meeting Zhang called the “five centres” the central mission, called for “high-quality implementation,” cited the Fifth Plenum decision, and said the Chen inquiry showed “no restricted zones, full coverage, zero tolerance”; Zhu pledged “full support, full cooperation” and named “high-quality development” | S11 | verified official | ok |
| 3 | 19:30 on 24 Nov: Xinhua announced Chen, Politburo member and Shanghai party secretary, was under CCDI review and NSC investigation for “suspected serious violations of discipline and law”; no further details | S01; S40, S02 | verified official | ok |
| 4 | “Thirteen days earlier”; the announcement preceded the 7 Dec appointment by 13 days | S01, S09 | verified official | ok |
| 5 | 29 Apr 2025 Xi visited Mo Su Space in Xuhui, accompanied by Chen and Gong Zheng; hub had hosted 100-plus companies | S08 | verified official | ok |
| 6 | Shanghai's three leading-industry mother funds launched 22 Jul 2024; AI fund RMB22.5bn | S33 | reported | ok — attributed to Xinhua Finance; distinct vehicle from the Future Industries Fund |
| 7 | Future Industries Fund under Shanghai Guotou expanded from RMB10bn to RMB15bn in early 2026 | S32, S34 | verified official | ok |
| 8 | Chen: Tsinghua president Jan 2012; environmental protection minister; Beijing acting mayor May 2017; mayor Jan 2018; Politburo member and Shanghai secretary Oct 2022 | S06, S07, S46, S02 | verified official | ok — no wrong month or conflated office |
| 9 | Fifth Plenum 26–29 Oct adopted the full-and-strict party-governance resolution and the 21st Congress is in Beijing in H2 2027 | S12 | verified official | ok — packet records the Congress timing from the official CPPCC readout |
| 10 | Chen chaired the 13 Nov standing committee meeting that deployed 21st Congress delegate-election work; eleven days before announcement | S05; S57 | verified official report; reported corroboration | ok — not “14 November” or “ten days” |
| 11 | 16 Nov citywide anti-corruption rectification meeting: Chen spoke | S04 | verified official | ok |
| 12 | Last publicly reported official activity: 19 Nov inspection of COSCO Shipping headquarters, viewing AI applications around cargo, ships and people | S31 | reported | ok — the earlier 18 Nov Roche meeting is not substituted |
| 13 | Same evening Shanghai Standing Committee met in expanded session, conveyed the central decision and pledged unanimous support | S03 | verified official | ok |
| 14 | 7 Dec Xinhua: Central Committee appointed Zhang to serve concurrently | S09 | verified official | ok |
| 15 | Zhang kept his Vice-Premiership and Politburo seat; SCMP's analysis read the dual role as buying Beijing time before the 2027 Congress | S36; S10 | analysis (factual report content); official confirmation of titles | ok — essay explicitly assigns “analysis” to the buying-time reading |
| 16 | BIS added seven entities in Malaysia, Singapore and Thailand to the Entity List effective 23 Nov, published 25 Nov, citing significant risk of diversion of advanced computing commodities to unauthorised ends; did not name Chen or his inquiry | S23 | verified legal primary | ok |
| 17 | Two media reproductions list Gao v. Shanghai Shuoyao Technology, pre-contractual liability, 09:30 on 24 Nov, Fifth Courtroom, Chedun Tribunal | S20, S54 | reported (media reproductions) | ok |
| 18 | Original Songjiang notice not retrieved; listing does not mention Nvidia, Megaspeed or Chen; occurrence, substance and wider link are Unknown | S20, S54; S17 only as ABC inference | Unknown | Unknown-ok — all three limits carried |
| 19 | Bloomberg, from lender filings: GB300 NVL72 rack at Yangtze River Delta Project; Shuoyao offered it as collateral for a RMB96m (about $14m) loan from Shanghai Innovation Bank | S18; S19; S55 for bank name | reported; bank name verified official | ok |
| 20 | Rack, pledge and loan are not a finding of unlawful diversion or other wrongdoing | S18–S19; brief §9 | Unknown as to illegality | Unknown-ok |
| 21 | Shuoyao said it is one of Megaspeed's service providers and the relationship is limited to ordinary commercial cooperation; company's own account | S53 | reported (company statement) | ok — attributed, not adopted as a finding |
| 22 | 4 Dec Reuters: StepFun and Infinigence halted Hong Kong IPO plans shortly after the 24 Nov announcement | S26 | reported | ok — Dealroom is the packet's Reuters summary, not treated as an official filing |
| 23 | Other reporting: CSRC reviewing Chen-linked technology investments including the Future Industries Fund; fund said some information “does not match the actual situation”; no commission statement or decision retrieved | S25 | reported; regulator status Unknown | ok as to report and denial; Unknown-ok as to regulator status |
| 24 | Alice Huang described as Megaspeed's former executive and controlling shareholder without a visible source grade | S60; S41–S44 | reported | upgrade — label is not carried; fix with item 1, not a change of substance |
| 25 | Huang “has not been charged with any crime, according to reporting” | S43 | reported; instruction: treat as reported-unverified | upgrade — generic hedge drops the required specific grade; blocking item 1 |
| 26 | Singapore MHA “in a verified official statement” on 12 Nov: insufficient evidence to establish offences relating to possible inaccurate declarations | S58; S44 | verified official primary | ok — wording does not convert an insufficiency result into exoneration |
| 27 | MHA also records SPF assessed she knowingly provided inaccurate information to police to downplay her role in Megaspeed; stern warning; barred from re-entry | S58 | verified official primary | ok — adverse branch is present |
| 28 | MHA says she was not investigated for espionage; investigations into Megaspeed and six others continuing | S58 | verified official primary | ok |
| 29 | Megaspeed rejected reported supply-chain claims; said Huang left on 30 Aug 2025 and no longer has a role | S59 | reported (company statement) | ok — clear company attribution, not a finding |
| 30 | No official record links the inquiry to Nvidia, Megaspeed, Shuoyao, Songjiang, funds, securities review, IPO decisions, 2027 succession, or Xi's reported frustration | S01; S23; absence recorded in brief and payload | verified official wording/absence; link Unknown | Unknown-ok — absence of an official link is not proof of no link |
| 31 | WSJ as summarised by TechTimes: Xi's frustration with Shanghai AI development reportedly helped bring Chen down; AI executives reportedly summoned; people familiar; original not read; no official AI link; “reported-unverified, not a fact” | S24 | reported-unverified | ok — both the attribution and the no-link caveat are carried |
| 32 | Analysts offer over-prominence, factional competition, network ties and chip procurement as competing causes; they do not agree | S28 | analysis (attributed) | ok — alternative hypotheses, not findings |
| 33 | “Suspected serious violations of discipline and law” is the stated ground, not particulars or an adjudication; no conduct, date, amount, timing explanation or outcome published | S01 | verified official wording; truth/particulars Unknown | Unknown-ok |
| 34 | Lianhe Zaobao analysts warned of risk aversion and a “deep freeze” in private AI | S37 | reported with attributed analyst views | ok |
| 35 | Reuters analysts: Chen had been a Standing Committee contender; eight of last ten Shanghai party bosses reached it; path now far less predictable | S15; S16 | reported with attributed analysis | ok — reported pattern, not a rule or forecast stated as fact |
| 36 | Reported costs sit with firms, bank, fund and city; they are reports, attributed predictions and exposure, not measured losses, findings of misconduct, or a formal owner | S18–S19, S25–S26, S37, S15–S16; residual-distribution gap | reported/analysis; effects Unknown | Unknown-ok — caveat matches the record, and no legal owner is asserted |
| 37 | “Opened an inquiry into Chen at 19:30 on 24 November” | S01 | source dates only the announcement | unsupported — blocking item 2 |
| 38 | Record cannot say what Chen is alleged to have done, whether rack/loan/listing/fund review/IPO decisions connect, or what regulator/courts decide | S01; payload U01–U14 | Unknown | Unknown-ok |
| 39 | Bank collateral marking/value, IPO revival, and next leadership lineup Unknown; 21st Congress H2 2027, lineup not chosen | S01, S13–S14, S25–S26, S58; payload U04, U07–U10 | Unknown; Congress timing verified official | Unknown-ok |

No claim in the table is left marked `wrong` after the two required fixes and no affirmative claim is marked `unsupported` other than the opening time at row 37. In particular: “founder” is absent; “expelled,” “formally removed from the Politburo,” “ousted,” “purge,” the 25-percent arithmetic, ABC's $21.9m and $10bn conversions, the wrong May/June 2017 date, and the wrong fund identity are all absent. The essay avoids a private-life or intelligence-label description of Huang. The WSJ item never migrates into factual narration.

## Structural fidelity

`lean_result.json` reports `findings: []`, `hardErrors: 0`, `softWarnings: 0`, `structuralStatus: "clean"`, but its declared scope is only **`nested_loop` + `pin_mu`**. That check does not establish the Python-only modules' content, truth, motive, guilt, legitimacy, a closed cycle, or correct selection. `verify_result.json` records seven Python checks run, `schemaValid: true`, no hard errors or soft warnings, but also 81 open gaps (27 static, 54 case), 13 open cycles and two dormant cycles, one f(4)-only closure (not a learning closure), seven pin-mu entries, and 14 Unknowns. I have treated “clean” as a passed consistency check on submitted structure and evidence discipline, not as an epistemic certificate.

The essay's structural reading stays inside those limits:

- It reports an announced action, a replacement and a stated mission retention, not a proven causal chain. Payload boundary event E04 — the alleged AI/Nvidia shock to the centre's sensor — is `unknown`; the essay never says that event occurred or caused the inquiry.
- It does not claim learning, wrap, f(7) integration, or a closed case. It says outcome and line-up remain open. The only closure in the payload is H12's f(4)-only He Weidong closure, with residual `unknown`, and the essay does not use it as a completed learning result.
- It does not adopt PM6's proposed discipline-first criterion as the actual 2027 rule. It presents the criterion as an expectation the next composition must test.
- It does not treat PM7's external US selector as part of the Chinese selector. BIS is described as a separate legal action.
- It does not claim a legally allocated residual owner. “Dispersion is the pattern” is presented as an analytic observation about reported exposure, not as proof of causation or a measured bill.
- The essay's caution is stronger than some hypothesis language in the payload itself. That is not a fidelity defect; it correctly declines to convert the analyst hypothesis into public fact.

The only structural-adjacent slip is wording, not a kernel overclaim: it dates the inquiry's opening rather than its announcement (blocking item 2).

## Reader test

**Retelling in my own words:** The party centre can investigate a senior Shanghai official and replace him as party secretary. It announced Chen's inquiry on 24 November, and on 7 December it installed Zhang Guoqing while the official readout kept the city's growth mission and discipline language together. The record does not say what Chen is accused of doing or why he was investigated, and it does not say he was expelled. Around the same dates there were real reports of Nvidia-linked chip exposure, a collateral loan, a court listing and a regulatory review that coincided with paused IPOs. Those reports matter, but officials have not connected them to Chen, the reporting is contested in places, and analysts disagree about the cause. The costs or exposure may fall on firms, a fund, a bank and the wider political horizon, but they are predictions and reported exposure, not proven losses or findings of guilt. The centre has settled who holds the office and restated its mission; it has not explained itself or closed the case. More records could change the picture.

That retelling matches the writer's thesis. It also matches the intended stakes: a reader can now separate the question “what did the centre visibly do?” from “what was the true reason?” and can state the Unknowns without help from any framework.

**Parsing:** No framework/Laozi term is used. The two sentences I would send back for plain-language copyediting are:

- Line 7: “Neither, by the official record, was Chen a peripheral figure: …” The “Neither” has no sensible antecedent after the preceding fund facts and reads as a false start for “Nor.” Replace with “Nor, by the official record, was Chen a peripheral figure: …”.
- Line 23: “Shanghai Innovation Bank was reported to hold a server rack as collateral for a RMB96 million loan, an exposure whose marking and value are not public.” “Marking” is finance jargon; say “how the bank values the collateral on its books is not public” or drop “marking.” “Pre-contractual liability” (line 13) is a legal term of art, but its role as a civil case label is clear enough from “case” and the Unknown caveat.

The first paragraph is dense with offices and titles, but the audience posited in the writer-note is assumed to know “Politburo member” and “party secretary”; everything essential to the claim is stated. “The five centres” could benefit from a short plain gloss (“Shanghai's development blueprint”) but its function in the sentence is apparent without one.

**Process/context hygiene:** No internal file name, ID, earlier case, unpublished note, URL outside the packet, “as I wrote earlier,” kernel/payload/framework authority claim, or gate-listed AI cliché occurs in the essay or thread. “The original notice was not retrieved,” “the original was not read,” and “no commission statement or decision was retrieved” are sourcing limits, not workshop chatter. No banned term is present; no Chinese term is present in the body.

## Legal and editorial flags

These are flags for a human, not approvals. **Mandatory human legal review of the Huang and Shuoyao passages, and human approval of the final copy, have not been supplied by this review.**

1. **Huang and Megaspeed — `essay.md` line 17, all six sentences.** This includes (i) “The people and companies around those reports are not defendants in a proved case …”; (ii) the Alice Huang descriptor and charge-status sentence; (iii) “Singapore's Ministry of Home Affairs … insufficient evidence …”; (iv) “It also recorded the police assessment that she knowingly provided inaccurate information …”; (v) “The ministry said she was not investigated for espionage …”; and (vi) “Megaspeed rejected reported claims … Huang left on 30 August 2025 …”. The two MHA branches, the espionage distinction, the absence of a charge, and the company's denial are all present, which is the right baseline. The first sentence is awkward legal shorthand (“defendants in a proved case” is not a status) and should not be allowed to imply that the Songjiang civil listing names no defendant. Fix the S43 grade as item 1 above. Review the link on “Alice Huang,” whose source URL contains an adverse intelligence allegation that the prose does not repeat, and review the naming/descriptor of her role. No charge, conviction, espionage finding, or private-life allegation should be added or implied.

2. **Shuoyao, Songjiang, the rack, loan and fund review — `essay.md` lines 13, 15 and 23.**
   - Line 13, “Two media reproductions of a Songjiang District court hearing listing …” and “The original notice was not retrieved … whether the hearing occurred, what the case concerns and whether it had any wider link are Unknown.” These two sentences and the naming of the individual only as “Gao” require review: the listing is `reported`, not a retrieved court record; the private plaintiff must not be further identified or characterised; no Nvidia, Megaspeed or Chen link may be added to the court case.
   - Line 15, the Bloomberg sentence (“a GB300 NVL72 rack was installed … Shanghai Shuoyao offered the hardware as collateral … RMB96 million … Shanghai Innovation Bank”); the caveat sentence (“That is a report of a rack, a pledge and a loan, not a finding of unlawful diversion or any other wrongdoing.”); the Shuoyao statement sentence and “that is the company's account”; the Reuters IPO sentence; and the CSRC/fund-review sentence ending “no commission statement or decision was retrieved.” Keep reported-only status, unknown occurrence/substance/link, the company's account, and the fund's partial denial together.
   - Line 23, the sentences beginning “StepFun and Infinigence…,” “The Future Industries Fund…,” “Shanghai Innovation Bank…,” “Analysts quoted by Lianhe Zaobao…,” “Analysts quoted by Reuters…,” and “These are reports, attributed predictions and exposure….” These turn reported exposures and predictions into cost-bearer analysis; legal review should confirm they do not read as measured losses or as an accusation against the bank, fund or companies.

3. **WSJ / Xi-frustration / summoned executives — `essay.md` line 19.** Review the three sentences beginning “The Wall Street Journal, as summarised by TechTimes…,” “The account was attributed to people familiar…” and “It is reported-unverified, not a fact,” and the closing sentence “The overlap of dates is why the scandal story is tempting….” The first sentence is attributed and the third expressly downgrades it; it must stay that way in headline, deck, standfirst, alt text and social copy. Do not turn “helped bring Chen down” into narration. No official link to AI may be asserted.

4. **Chen's allegation, status, motive and outcome — throughout, especially `essay.md` lines 3, 5, 11, 19, 21, 23, 25 and 27.** At minimum: line 3's announced charge and “It gave no further details”; all five sentences of the thesis paragraph at line 5; line 11's “If the aim was to close the case against Chen…”; line 19's sentences beginning “None of this is an official account…,” “Xinhua's announcement gave no details…,” and “That absence matters…”; line 21's “The phrase … states the ground of an inquiry…” through “Silence is where the public account stops…” and “That does not prove…”; line 23's “They do not appear in the announcement as a penalty or a finding”; all of line 25; and the falsifier sentences in line 27 that discuss publication of alleged conduct. Review for no guilt, no motive, no actual trigger, no predicted outcome, no claim of expulsion or formal Politburo removal, and no official causal link.

5. **Other reported/regulatory/analyst material and names requiring legal/editorial review.** The SCMP material on Zhang's dual role (`essay.md` line 11); the BIS legal record (line 13); the analyst causes and named schools/views in line 19; the reported costs, fund denial and springboard analysis in line 23; and the conditional future records in line 27. Check final names, titles, dates, conversions, fund identities, titles of sources and headline/standfirst/social copy against the brief. There is no private-life, sexual, family or minors material in the essay or thread; keep it out. Do not add a cross-link or a new URL.

6. **Thread — entire file, with special attention to posts 4, 5, 6, 8 and 10.** Post 4 relies on SCMP for the retention and analysis of Zhang's dual role; post 5 attributes the dramatic AI-scandal story and says reports are not findings; post 6 carries the reported CSRC/IPO material and fund denial; post 8 says “Who bears the cost? Not a named defendant.” Read in isolation, that last line is legally ambiguous: Shanghai Shuoyao is a named **civil** defendant in the media-reproduced listing, even though no one is a proved criminal defendant. Rewrite it to say, for example, “These are reported exposures and warnings, not findings of wrongdoing.” “Real reporting” in post 5 would also be clearer as “reported, not findings.” Post 10's `[ESSAY]` is allowed only until publication; replace it with the actual published URL afterward, then recheck the character count. No Huang, MHA, Shuoyao or WSJ material appears in the thread, so those thread-specific risks are absent rather than “cleared.”

## Non-blocking notes

- **Add the exact Chen status once.** The piece never says he was expelled or removed from the Politburo, which is correct, but it also never plainly tells the reader that the official record shows neither. A short sentence after line 11 or in line 25 would make the status unmistakable: “The official record shows him replaced as Shanghai party secretary; it does not show expulsion or formal removal from the Politburo.” This is a reader-fairness improvement, not a factual defect in the present text.
- **Keep the quiet rival modest.** Calling it a “rival” that “draws the opposite conclusion from the same silence” can sound like an attributed school when no holder is named. “The quieter temptation” or “the inference some readers will draw” would be more honest while preserving the argument.
- **Plain-language edits:** change “Neither” to “Nor” (line 7); replace “marking” with “valuation on the books” (line 23); optionally gloss “five centres” as Shanghai's development blueprint and “pre-contractual liability” as a dispute before a contract was formed.
- **Thread post 8 and “real reporting”:** the suggested rewrites above improve precision and readability; the post remains under the limit either way.
- **Do not overread “clean.”** Neither the Lean core nor the Python checker is a truth machine. The essay's own caveats are doing the necessary epistemic work; preserve them in any headline, standfirst or social adaptation.
- **Strength to keep:** the opening readout, the refusal to let either the AI-scandal story or official silence become a verdict, the explicit Songjiang Unknown, both MHA branches, the company statements, and the final paragraph's concrete falsifiers. These are the rebuilt essay's best features and should survive copyediting.

## Gate result

I re-ran the mechanical gate read-only against the reviewed `writer-run` files and `writers/lin-suwen.md` (no `--out`, so no report was overwritten):

```text
python -B scripts\writing_checks.py \
  --writer-note reports\ec-cases\chen-jining\writer-run\writer-note.md \
  --essay reports\ec-cases\chen-jining\writer-run\essay.md \
  --thread reports\ec-cases\chen-jining\writer-run\thread.md \
  --brief reports\ec-cases\chen-jining\brief.md \
  --sources reports\ec-cases\chen-jining\sources.json \
  --writer writers\lin-suwen.md
```

- **Exit code:** `0`.
- **`passed`:** `true`; **`failureCount`:** `0`; **`failures`:** `[]`; **`reviewFlagCount`:** `1`.
- **Review flag:** `FORMAT_THREAD_PLACEHOLDER` — “`[ESSAY]` placeholder present; replace only after the essay is published.” It is on non-opening post 10, as permitted before publication, and is not an automatic failure. Replace it only after publication and then recheck the thread.
- **Checks:** 2,004 essay words (within 1,800–2,600); one H1 title; no banned framework/Laozi terms; no Chinese terms in the body; 28 unique inline URLs, all in `sources.json`; zero sentences over 55 words; 10 thread posts; all thread posts within the estimated 280-character limit including a 23-character t.co/placeholder allowance (maximum post 3 at 260); no opening link; no banned terms in any post.
- **Stored report:** `writer-run/writing_checks.json` agrees on all counts and the single flag. It records a `writer-input` copy of the guide as its writer; my rerun used the approved `writers/lin-suwen.md` and produced the same result.

Gate green is necessary, not sufficient. It does not detect either blocking wording/label issue above, and it cannot grant the mandatory human legal sign-off. After the two fixes and human legal/editorial review, the underlying essay is publishable in substance; it is not yet cleared now.

## Post-revision addendum

**Updated verdict: PASS. Remaining blocking items: none.** This supersedes the earlier `REVISE` verdict; the analysis above is retained as the revision history. **Mandatory human legal/editorial review remains outstanding and has not been supplied or replaced by this addendum.**

**Revised files reviewed and new SHA-256 values:**

| File | SHA-256 |
|---|---|
| `reports/ec-cases/chen-jining/writer-run/essay.md` | `e2f193f6e0a59ad9c49d2b466d24632c81820fbae82d70e9068d069219574153` |
| `reports/ec-cases/chen-jining/writer-run/thread.md` | `877b9c2145130e414be46aa5c6e9f1c86066773300dc8093ba503c2669c051d7` |
| `reports/ec-cases/chen-jining/writer-run/writing_checks.json` | `ef5e56218233b62071f11df53a310b0112baa2ef044ce40a836aae6ee89e13b3` |

`writer-note.md` is unchanged (`147df1de2cc639b14d7183cb93c05d76b38cc9c6f8ebc34055c833a7cf26f4c2`); the brief, sources, payload and Lean result are unchanged. The approved thesis still governs.

**Requested checks:**

1. **Huang grades — fixed.** Line 17 now says corporate records reviewed by C4ADS and cited in reporting describe Huang as former executive and controlling shareholder, and calls the “has not been charged” account a “reported-unverified account, based on unnamed sources.” The grades now match S60 and the S43 instruction. The opening sentence is now “No one named here is a proved criminal defendant,” so it no longer negates the Songjiang civil listing or says there is no civil defendant. “Proved criminal defendant” is slightly awkward phrasing, but it is narrowly accurate for the purpose and is not a blocking error.
2. **Inquiry opening — fixed.** Line 25 now says Xinhua “announced at 19:30 on 24 November that Chen was under investigation,” not that the inquiry opened then. This matches S01 and the opening paragraph.
3. **Chen status — accurate.** The new line 11 sentence, “The official record shows Chen replaced as Shanghai party secretary; it does not show his expulsion or formal removal from the Politburo,” is supported as an absence in the official record at the cutoff (S01, S09, S11) and uses the correct hedged wording.
4. **Copyedits — correct and consistent.** Line 7 now reads “Nor, by the official record, was Chen a peripheral figure”; line 21 calls the quiet alternative a “temptation”; line 23 replaces “marking” with “an exposure whose value on the bank's books is not public.” The thread now uses “reported claims” (post 5), “quieter temptation” (post 7), and replaces the ambiguous defendant line with “These are reported exposures and warnings, not findings of wrongdoing” (post 8). No new factual or structural overclaim was introduced.
5. **Thread — compliant.** Ten posts; no URLs or opening link; only non-opening post 10 carries `[ESSAY]`. Estimated lengths including the 23-character URL/placeholder allowance are 244, 230, 279, 255, 203, 210, 273, 225, 240 and 249 characters: all at or below 280, with post 3 at 279 and post 7 at 273 (tight margins). Labels and Unknown remain visible (`Verified official`; `reported claims`; `reported` securities review; `Unknown`; reported exposures/warnings). No banned jargon or process talk.

**Gate re-run (read-only, approved `writers/lin-suwen.md`): exit code `0`; `passed: true`; `failureCount: 0`; `failures: []`; one review flag, `FORMAT_THREAD_PLACEHOLDER` on non-opening post 10.** The stored revised gate report agrees. Checks: 2,045 essay words (within 1,800–2,600), one H1, no banned terms, no CJK terms, 28 source URLs, no sentences over 55 words, 10 thread posts, all within the estimated limit.

**Disposition:** The prior two blocks are cleared. The piece passes the independent critic/fact-check gate and is publishable in substance **subject to mandatory human legal/editorial review and approval**. This review does not grant that sign-off or authorize publication. Replace and recheck the non-opening `[ESSAY]` placeholder only after publication.
