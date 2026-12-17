# Corrections — EC Commentary

This is the public corrections record for EC Commentary. A correction is logged, not hidden.
Where a piece was published and later withdrawn, the record says so; this file is the
corrected record.

## 2026-12-17 — Pilot essay: "Four Internets, One Witness, No Public Case List"

**Published:** 16 Dec 2026, 21:43 CST · [Substack](https://ghengisyan.substack.com/p/four-internets-one-witness-no-public) · X 8-post thread, first post [2133192864830292244](https://x.com/Ghengisyan/status/2133192864830292244) · Threads (@nyaany)

**Status:** **withdrawn/deleted by the account owner on 17 Dec 2026.** The Substack essay,
X thread, Threads post and X link reply were deleted after this audit. The piece had three
substantive factual errors, one minor date error, and one overclaimed comparison. The
errors came from publishing the alpha attention brief directly as an essay: no source
packet, no independent critic, no fact-check.

### 1. Jensen Huang's status is not an open question

The essay's "strange Huang problem" paragraph, and X thread post 7, say the Nov. 12 Ways
and Means release ("former Nvidia CEO") and the Dec. 14 Warren release ("NVIDIA CEO")
disagree, and that there is "no public confirmation in the record". Both descriptions were
correct when written:

- **12 Nov 2026** — Nvidia's board announced that Jensen Huang had resigned as President,
  Chief Executive Officer, and a member of the Board, effective immediately. Colette Kress,
  the CFO, became Interim CEO. ([NVIDIA, "NVIDIA Announces CEO Transition"](https://nvidianews.nvidia.com/news/nvidia-announces-ceo-transition))
- **17 Nov 2026** — Huang said he would return if the board asked; the board said it had no
  plans to reinstate him. ([The New York Times](https://www.nytimes.com/2026/11/17/technology/jensen-huang-nvidia-statement.html))
- **23 Nov 2026** — Nvidia's board unanimously reinstated Huang as President, CEO and a
  member of the Board, effective immediately. ([NVIDIA, "NVIDIA Board Reinstates Jensen Huang as President, CEO and Board Director"](https://nvidianews.nvidia.com/news/nvidia-board-reinstates-jensen-huang-as-president-ceo-and-board-director); [Nasdaq mirror](https://www.nasdaq.com/press-release/nvidia-board-reinstates-jensen-huang-president-ceo-and-board-director-2026-11-23))

Huang's 3 Dec Senate Banking testimony and the 14 Dec Warren letter both follow the
reinstatement. The "former vs current" framing is withdrawn, as is the essay's line that
"a company or personal confirmation of Huang's status" would change the reading. Nvidia's
own press releases were the record; the lens run never fetched them.

### 2. The Neal–Wyden release was a month earlier, not two days earlier

After the 14 Dec Warren release, the essay says "Two days earlier, House Ways and Means
Democrats Neal and Wyden opened an investigation..." The Neal–Wyden release is dated
**12 Nov 2026** — one month earlier. ([Ways and Means Democrats](https://democrats-waysandmeans.house.gov/media-center/press-releases/neal-wyden-begin-investigate-trump-administrations-scheme-take-cut))
It should read "A month earlier" or "On Nov. 12".

Minor attribution: Richard Neal is House Ways and Means Ranking Member; Ron Wyden is Senate
Finance Ranking Member. It is not accurate to call both "House Ways and Means Democrats".

### 3. "Zero H200 sales" is not a current fact

The essay's "Chinese lens says Beijing never bought the H200s" and "the same 'zero H200
sales' fact produces three different scandals" rest on a QQ/元宝 AI summary whose newest
cited material is dated **22–24 Apr 2026**; the WeChat headline set is from **16–17 Nov
2026**, before the reinstatement. On 17 Nov 2026, Nvidia interim CEO Colette Kress said the
company had sold **$2.4 billion** of licensed Hopper data-centre products to China in the
quarter ended **25 Oct 2026**, and that it was no longer shipping them. ([Bloomberg](https://www.bloomberg.com/news/articles/2026-11-18/interim-nvidia-ceo-says-it-s-no-longer-sending-ai-chips-to-china); [Times Now, 18 Nov 2026](https://www.timesnownews.com/world/us/us-news/nvidia-stops-shipping-us-approved-ai-chips-to-china-article-156530836))

The April summary should have been treated as historical background, not as the current
"zero sales" fact or as the premise of the "three scandals" paragraph.

### 4. Minor: "the week before"

The 14 Dec Warren release refers to the committee's testimony from Huang, which was on
**3 Dec 2026** — eleven days earlier, not "the week before". ([Aju Press, 16 Dec 2026](https://www.ajupress.com/view/20261216060046659)) Say "on Dec. 3" or "earlier this month".

### 5. What the four-lens comparison did and did not show

"Read the same event through four internets and the disagreement gets wider, not narrower"
is not supported. The four lanes were four different prompts in four different products at
four different times, each a model summary rather than a poll or primary evidence:

| Lane | Prompt | What it returned | Date window |
|---|---|---|---|
| DeepSeek native search | Topic given; asked for "verified facts", primary documents, conflicts, and "what other lenses might see differently" | bounded web-search report | current, Dec 14–16 |
| Google AI Overview | `Nvidia China chip scandal Lutnick` | AI summary + links | current, hours old |
| QQ / 元宝 + WeChat | `英伟达 中国 芯片 卢特尼克` | 元宝 summary + WeChat public-account headlines | summary Apr 2026; headlines Nov 16–17 |
| Grok / X | "What are people on X saying about..." (under 300 words) | X-search synthesis | current, undated |

The run demonstrates that the four CUA/gateway lanes can collect material. It does not
show that four "internets" disagree. The disagreement in the essay is largely a
difference of prompt, product and lag; the "zero H200 sales" and Huang-status items are
what made the "Chinese lens" look like a rival story. A four-lens run is a lead-finding
scan. Only a claim that survives a primary-record check belongs in an essay; a "lens
clash" is not itself a finding.

### What changed after this correction (17 Dec 2026)

- `ec/scripts/ec_attention.py`: the prompt now requires resolving checkable facts against
  the most recent primary record before using "Unknown"; forbids building hooks on
  unverified conflicts; requires date-stamping; and says the brief is seed, not a
  fact-check.
- `ec/scripts/ec_lenses.py`: the DeepSeek lane no longer speculates about other lenses; the
  run is labelled a lead-finding scan, not a controlled comparison.
- `ec/scripts/ec_queue_from_attention.py`: attention-derived queue items now start as
  `draft` with `verification.status = "pending"`.
- `ec/scripts/ec_pipeline.py`: `publish --live` skips unverified items; `queue verify --id
  <id> --sources <ledger>` records the fact-check before publication.
- The false "Huang's status" watch item in `ec/radar.json` / `radar.md` is replaced with the
  resolved timeline.
- `ec/queue.json` carries this correction against the published item; the original text is
  kept as what was published, and the item is marked `withdrawn` (owner deleted the posts on
  17 Dec 2026).
- `ec/README.md` and `ec/GROWTH.md` no longer treat the pilot as a model to repeat or "the
  lens clash" as the product.

### Correction note recorded with the withdrawal (posts deleted; kept here for the record)

> **Correction, 17 Dec 2026.** This essay was written from an alpha four-lens attention
> brief without a source packet or independent fact-check. Three statements are wrong.
> Jensen Huang's status was not Unknown: he resigned as Nvidia's CEO on 12 Nov 2026 and the
> board reinstated him on 23 Nov 2026, so both the 12 Nov "former" and 14 Dec "CEO" releases
> were correct for their dates. The Neal–Wyden release was 12 Nov, a month before the
> Warren release, not "two days earlier". And "zero H200 sales" came from an April 2026
> Chinese search summary: Nvidia reported $2.4bn of licensed Hopper data-centre sales to
> China in the quarter ended 25 Oct 2026 and said on 17 Nov that it had stopped shipping.
> The "four internets" comparison was four different prompts in four different tools, not
> a controlled comparison. The corrected record and sources are in
> [ec/CORRECTIONS.md](https://github.com/ghengisyan/do-kernel/blob/main/ec/CORRECTIONS.md).

The account owner deleted the X thread and the Substack essay on 17 Dec 2026. No further
correction reply is pending. If any copy or quote of the deleted piece circulates, this
note and `ec/CORRECTIONS.md` are the correction.
