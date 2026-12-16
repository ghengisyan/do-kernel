# Who buys the ride home? — Jacky Liang, Stop Asian Hate, and the safety contract

**Case:** the killing of Liang Jiecai ("Jacky"), 42, a Chinese immigrant chef in Brooklyn, on 25 November 2026; his death on 4 December; the charges against three youths; the city/state safety response; and the Stop Asian Hate / "Justice for Jacky Liang" reaction.
**Observation date:** 2026-12-16. The 17 December Family Court matters, the 8 February 2027 hearing, any trial verdicts, and any hate-crime determination are after the case date and are treated as pending.
**Question:** The state promised New Yorkers would feel safe "every time" they get on the subway; the movement promised to stop Asian hate; the law promised a fair trial and a hate-crime determination if the evidence supported it. Who bought the visible part, who carried the residual, and what does the record not show?

## Deliverables

| File | What it is |
|---|---|
| [`report.md`](report.md) | Public essay in the voice of Kairos Vale; passes `check-report`; 1,899 words; independent critic sign-off **PUBLISH — approved** on SHA-256 `E1F798C9C6D85795A71553C4C89F8B7D797F89E3C0455A788E27B5A593FAF435`. |
| [`../../jacky-liang-ride-home.md`](../../jacky-liang-ride-home.md) | Publication copy; byte-identical to `report.md` (same SHA-256). |
| [`brief.md`](brief.md) | Approved internal report brief: thesis, scale test, contradictions, holons, promise ledger, tests, symmetry, limits, paragraph plan, source map, guardrails. |
| [`case-design.md`](case-design.md) | Early case design: thesis, scale comparison, contradictions, holons, promise/tests sketch, ethics. |
| [`scale-note.md`](scale-note.md) | Internal memo: the same ethical system at two scales — Japan's fiscal deferral versus the Liang safety contract. |
| [`critic-review.md`](critic-review.md) | Independent critic review: G1–G10, factual/ethical checks, sensitive-case checklist, scale-test verdict, final addendum and sign-off. |
| [`payload_full.json`](payload_full.json) | Core audit plus coordination layer: 20 claims, 1 step, 2 positions, 4 holons, 3 contradictions, 4 promises, 3 De-Yi assessments. |
| [`sources.json`](sources.json) | Canonical source map (26 sources; 18 cited in the report); statuses and limitations recorded. |
| [`research-notes.md`](research-notes.md) | Detailed research packet (483 lines): verified facts, source conflicts, precision corrections, gaps, sensitive-case policy. |
| [`verify_result.json`](verify_result.json) | Core audit result. |
| [`coord_result.json`](coord_result.json) | Coordination audit result. |
| [`suite/`](suite/) | Four-kernel pilot: holon, promise, contradiction, deyi; gap register; per-kernel briefs. |
| [`brief.generated.md`](brief.generated.md) | Deterministic base brief from `python -m do_kernel brief` before case-specific annotations. |

**No social-media kit was produced.** The case is a real death and a family's grief; the publication decision, framing and distribution are the editor's. The essay is the deliverable; a promotional kit would treat the death as campaign content.

## Verification summary

- **Core audit:** `f6_Now`; 20/20 claims structurally valid; 1 unmarked box shift (C9→C7: the deployment/Guard/funding → "safe every time"); 2 unfunded positions (the Liang family/Asian-American riders; the accused minors/due-process constraint); risk score 8 (a structural count, not a legitimacy score); no stripped units, no law-inflated claims, no broken references.
- **Coordination audit:** `f6_Now`; 4 holons (H0 family/community; H1 city/state safety; H2 DA/court; H3 Stop Asian Hate reaction); 3 contradictions (X0 safety promise vs record — Deferred; X1 motive vs impact — Deferred; X2 the whole/family residual — Unresolved); 4 promises; 3 De-Yi assessments; 5 Unknown tests; 1 intended finding: `UnassignedBuyerOfLastResort` on X2; 0 unassigned defaults.
- **Promise ledger:** P3 (city/NYPD 100 officers/day; state Guard to >200 stations; 300 more; $154M/$77M) Redeemed; P0 (safety "every time") Partial; P2 (Stop Asian Hate) Partial; P1 (accountability/justice) Issued; 0 Defaulted.
- **De-Yi:** H1 city/state — FunctionalSubstitution Unknown, UpwardAccountability Partial, Nesting Partial, Subsidiarity Partial, one partial failure mode (`AccountabilityDecoupling`, temporal); H2 DA/court — Unknown/Partial/Partial/Unknown, no failure mode; H3 movement — Unknown/Partial/Partial/Unknown, no failure mode.
- **Suite:** holon clean; promise clean; contradiction flags the unassigned buyer on X2; De-Yi clean; 27 gaps (22 static + 5 case Unknowns).
- **Report:** `python -m do_kernel check-report --file report.md` passes; 1,899 words; 18 unique URLs / 28 link instances; every URL is in `sources.json`; no search-result links. Independent critic: G1–G10 all Pass (G4, G9, G10 with minor notes); **PUBLISH** on hash `E1F798C9C6D85795A71553C4C89F8B7D797F89E3C0455A788E27B5A593FAF435`. See `critic-review.md`.

## Reproduce

Run from `D:\2027Vault\DO Kernel`:

```powershell
python -m do_kernel verify --payload reports\cases\liang-safety-contract\payload_full.json `
  --output reports\cases\liang-safety-contract\verify_result.json
python -m do_kernel coord --payload reports\cases\liang-safety-contract\payload_full.json `
  --output reports\cases\liang-safety-contract\coord_result.json
python -m do_kernel suite --payload reports\cases\liang-safety-contract\payload_full.json `
  --all --out-dir reports\cases\liang-safety-contract\suite
python -m do_kernel brief --payload reports\cases\liang-safety-contract\payload_full.json `
  --sources reports\cases\liang-safety-contract\sources.json `
  --core-report reports\cases\liang-safety-contract\verify_result.json `
  --coord-report reports\cases\liang-safety-contract\coord_result.json `
  --out reports\cases\liang-safety-contract\brief.generated.md
python -m do_kernel check-report --file reports\cases\liang-safety-contract\report.md
```

## The finding, in one paragraph

The city and state bought the visible part: 100 additional NYPD officers a day, National Guard presence at more than 200 stations, more than 500 Guard members assigned, 300 more to be trained, $154 million plus a $77 million commitment, an indictment and an adult-court prosecution. The DA and court are the buyer of the legal question: the 17-year-old's case remains in adult court after a not-guilty plea; the 12-year-old faces an initial 18-month juvenile maximum, with possible annual extensions; the 15-year-old's charges were reduced; no hate-crime charge has been filed as of 16 December, the DA says the evidence "that we have now" does not reveal bias, and the office remains open to additional evidence. The Stop Asian Hate / "Justice for Jacky Liang" reaction bought recognition: more than 100 events across 80-plus US cities, 42 seconds of silence, K-pop stars, lawmakers, a bipartisan House moment, multiracial solidarity, and a GoFundMe above $12 million. Neither the state nor the movement bought the whole. The family carries the residual: the mother in China who has not been told, the 11-year-old son, the funeral on 18 December, the next rider. The record names no buyer and no funding rule for the integration — the enforceable safety contract that would bind someone to the next ride. That is the missing buyer. The report says "the record names no buyer," not that no buyer could exist; the state acted, the court is not a villain, and the movement's recognition is real.

## The scale test, in one paragraph

The Japan case asked who buys a fiscal contradiction; this case asks who buys a safety contradiction. In Japan, the Cabinet bought current relief, the central bank held price stability, and future taxpayers carried the post-2029 residual. In New York, the city/state buys patrols, the DA/court buys a trial, the movement buys recognition, and the family carries the rest. The unit changes — trillions of yen and future taxpayers become one 42-year-old man, one ride home, one mother, one son, one 42-second silence — but the structure repeats: the visible part has a buyer, the residual does not. At the macro scale, the residual was a future tax; here it is a family's loss that no ledger closes. The full comparison is in [`scale-note.md`](scale-note.md).

## Sensitive-case protocol

- **No minor is named.** The ages and charges are reported; the accused's names, race/ethnicity, prior records and any motive are not.
- **No "hate crime" as fact.** The report says no hate-crime charge has been filed as of 16 December; the DA says the evidence "that we have now" does not reveal bias; the family's attorney says the attack "has the impact of a hate crime." The investigation is open.
- **No graphic detail.** "Attacked on the train and platform"; "the video of the attack circulated publicly." The family's pain is recorded; the video is not described.
- **No "state did nothing" or "Stop Asian Hate failed."** The city and state deployed; the DA/court is prosecuting; the movement produced recognition and mutual aid. The finding is that no holon owns the whole.
- **The family is not a case study or a monolith.** Jacky Liang is named as a father, son and worker; the attorney speaks for the family; the record does not show whether every family member agrees on the hate-crime question.
- **The GoFundMe is mutual aid, not an underwriter.** It passed $12 million by 12 December; the record does not show distribution; it does not buy the next ride.
- **Accused minors / due process.** The 17-year-old's case remains in adult court; the 12-year-old faces an initial 18-month maximum, with possible annual extensions; the 15-year-old is not accused of causing death. The court is a legitimate buyer of the legal question, not a villain.
- **No social kit.** See above. Any public deployment of the essay must carry the persona disclosure in the role-play boundary.

## Role-play boundary

Kairos Vale is an invented character for this writing and strategy exercise. He is not a real person, not Marx, not Laozi, and not a spokesperson for any living organization. The essay is in his voice; the analysis is the editor's. Any public deployment of the essay or a derived social post must carry the disclosure: *"Kairos Vale is a fictional persona; this account is run by a human editor."*

## What the record does not show

- Whether racial bias motivated the attack (the DA says the evidence does not; the investigation is open); whether a hate-crime charge will be filed.
- The outcome of the cases: charges, the 17-year-old's not-guilty plea, the cases pending; no verdict or sentence. The 17 December Family Court matters and the 8 February 2027 hearing are after the case date.
- A permanent safety standard; an independent evaluation of the patrol surge; a removal/comparison case for what the patrols prevent.
- A state compensation or notification mechanism for the family; the exact final GoFundMe total and its distribution.
- The coordination, funding and exact count of the 100-plus events; the family's unanimity on the hate-crime question.
- Any public explanation of the evidence for the no-hate-crime-charge decision beyond the DA's "that we have now" statement.

**Falsifiers:** a hate-crime charge or a public DA explanation of the evidence; a trial verdict or sentence; a permanent, funded safety standard with an outcome metric; evidence that the patrols reduce felony assaults or that riders feel safer; a named actor accountable for the integration; a family compensation or notification mechanism; a movement policy win.
