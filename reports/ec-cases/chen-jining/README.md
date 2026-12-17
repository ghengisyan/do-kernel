# Chen Jining case — EC Kernel rebuild (v2)

**Case id:** `chen-jining-2026` · **As of:** 17 December 2026 · **Byline:** Lin Suwen / 林素问 ·
**Series:** *The Plain Questions — EC Kernel Essays* · **Status:** v2 rebuilt; Lean and Python
clean; approved Lean/philosophy-derived brief; fresh staff writer; writing gate passed;
independent AI critic/fact-check **PASS**; sensitive-claims/legal-risk flags recorded as AI
annotations, not a human legal opinion. **Repository public and pushed; essay/thread not
posted to any publication channel.**

This is the first EC Kernel case, rebuilt under the corrected order:

```
research packet -> payload -> Lean EC kernel passes -> approved brief
  -> fresh staff writer (writer-note, essay, thread) -> writing gate
  -> independent AI critic + fact-check -> sensitive-claims/legal-risk flags recorded
  -> publish only on explicit instruction
```

The case is the EC framework's reading of the November 2026 inquiry into Chen Jining and the
7 December replacement by Zhang Guoqing. The DO Kernel is the sibling **1P contract compiler**;
the EC Kernel is the **coordination-cycle compiler**. Both are translations of the original
Laozi worldview into contemporary institutions. See [`CORPUS.md`](../../../CORPUS.md) and
[`docs/ec/FRAMEWORK.md`](../../../docs/ec/FRAMEWORK.md).

## Current state (v2)

- **Payload:** schema 0.2; 62 sources, 15 holons, 11 boundary events, 1 closure, 1 descent,
  108 mode steps (16 load-bearing, 0 unsourced), 7 pin-mu, 4 De-Yi levels, 9 MS claims,
  14 unknowns, 9 falsifiers.
- **Lean core:** `kernel/ec/ECChecker.lean`, scope `nested_loop` + `pin_mu`, clean (0 hard,
  0 soft findings). The Lean core does not cover the other EC modules; it emits no gap
  register.
- **Python oracle:** clean; 0 hard errors, 0 soft warnings; 81 gaps (27 static + 54 case);
  13 open + 2 dormant cycles; one `f4_only` closure (CL-H12-1).
- **Brief:** the 29,970-byte v2 brief: one thesis, one central finding, the Lean-verified
  structure, the philosophy spine, the DO/EC two-framework lineage, and a “what the kernel
  forces the case to show” section with five emergent questions. It replaces the 82 KB v1
  fact dossier.
- **Writer:** a fresh DeepSeek subagent (`deepseek-official/deepseek-flash`) received only
  the four files in [`writer-input/`](writer-input/). The writer-note restates the brief's
  thesis; the essay and thread are written from the brief and source packet only.
- **Writing gate:** exit 0; `passed: true`; 0 failures. One review flag:
  `FORMAT_THREAD_PLACEHOLDER` (`[ESSAY]` in non-opening post 10, to be replaced only after
  publication). Essay **2,269 words**; 10 thread posts; 34 inline source URLs.
- **Publication frame:** title → `By Lin Suwen (林素问)` → body → `---` + disclosure footer
  naming the byline as a fictional pen name, the writer as an AI system (not a human),
  "AI can make mistakes", and the open-source repo link; both the essay and thread carry it.
  The gate excludes the frame from the essay word count and thread post character limits.
- **Independent critic/fact-check:** **PASS**, no blocking items; post-copyedit, post-style
  and post-publication-frame addenda confirm the verdict. Review:
  [`reviews/ec/critic-chen-jining-lean-r4.md`](../../../reviews/ec/critic-chen-jining-lean-r4.md).
  Non-blocking notes remain in the review; none is a blocking factual or process finding.
- **Review model:** the independent critic/fact-check is AI. Its legal/editorial flags are
  sensitive-claims risk annotations, not a lawyer's or human editor's sign-off; this is an
  AI-run operation with no separate human legal/editorial reviewer. The repository is public
  and pushed; the essay has not been posted to any publication channel.
- **Legacy wording:** the frozen approved brief, its writer-input copy, the writer-note and
  the earlier review text retain the pre-correction phrase "human legal/editorial review."
  That phrase is superseded by the review model above; it is not a pending human gate. The
  critic review now ends with a process note saying so.

### Superseded versions

- **v1** (the first Lean-first attempt) was rejected by the user: its brief was an 82 KB fact
  dossier with three optional readings, and its essay read like a summary with no point and
  AI writing ticks. It is archived under
  [`draft-superseded-v1/`](draft-superseded-v1/) and its critic PASS is historical
  (`reviews/ec/critic-chen-jining-lean-r3.md`). **Not current; not publishable.**
- **Pre-Lean drafts** (essay, thread, brief, author note, self-review, public-report copy) are
  under [`draft-pre-lean/`](draft-pre-lean/). **Not publishable.**

## Files

| File | What it is |
|---|---|
| `sources.json` | Approved source packet: 62 sources, direct URLs, dates, statuses, conflicts, falsifiers, open items. |
| `timeline.md` | Dated chronology with source labels. |
| `notes.md` | Research and analysis packet (internal; not a writer input). |
| `payload.json` | EC payload, schema 0.2; input to the Lean core and Python oracle. |
| `build_payload.py` | Reproducible payload builder. |
| `verify_result.json` | Current Python oracle result: schema valid 0.2, clean, 81 gaps. |
| `lean_result.json` | Hashed Lean-core result wrapper: `nested_loop` + `pin_mu`, clean. |
| `kernel_brief.md`, `kernel_ledger.md` | Python-generated internal brief and claim ledger. |
| `kernel-feedback.md` | What using the kernel taught the case team; schema/check gaps. |
| `brief.md` | v2 approved Lean/philosophy-derived brief; the writer's only case input. |
| `writer-input-manifest.json` | Manifest of the four writer inputs. `writer-input/` contains exactly `brief.md`, `sources.json`, `lin-suwen.md`, `sanity-checks.md`. |
| `writer-run/` | The writer's reviewed working copies (`writer-note.md`, `essay.md`, `thread.md`, `writing_checks.json`). The critic's hashes refer to these paths. |
| `writer-note.md`, `essay.md`, `thread.md` | Final copies promoted from `writer-run/`; identical bytes and hashes. |
| `writing_checks.json` | Mechanical gate report for the final text. |
| `draft-superseded-v1/` | Rejected v1 brief/essay/thread/writer outputs. **Do not publish.** |
| `draft-pre-lean/` | Archived pre-Lean essay, thread, brief, author note, self-review and public-report copy. **Do not publish.** |
| `../../../reviews/ec/critic-chen-jining-lean-r4.md` | Current independent critic/fact-check, with post-copyedit, post-style and post-publication-frame addenda (PASS). |

## Hashes

| Artifact | SHA-256 |
|---|---|
| `payload.json` | `976155248988adbea9e62aa37fa67b6011ea8cf38860915eeb6c0a44c6a5ef42` |
| `sources.json` | `ceaa4fd5e35af5918a9536d5ab915b81ebc32b7f0784da3095c2c7292cfae53c` |
| `brief.md` | `cdf33b293e13ebabca09d26525144d3bdc81bf37b2da38f915f8d3373d6b4ab2` |
| `lean_result.json` (wrapper) | `ca130cfdb0a51e347d9518745ea76b76298613270835baeecb32914df2030e73` |
| `leanResultSha256` (Lean stdout) | `f254474b06390356e16537b57461adfaefd6ac94fd631e3c6403df4d8846c3f9` |
| `verify_result.json` | `de12fde203bb6088f75415675af3f0d54807383ea8ead9377709156857941528` |
| `writer-note.md` | `d433d0da6671c767b410fa32d959c5fe347fd7f339c4c631b73d0864b093a1c4` |
| `essay.md` | `b08de9176a128d4762d6d86310000c30d7cb7e20e0ae28ca3264eae97677dc1f` |
| `thread.md` | `14d8210b9d87a6fc7ced0197aa7a626146f054e242723a22d4310dd2b583d9df` |
| `writing_checks.json` | `eafaf55a15d48a937c3a2adab1d3bf17ab86087f755f23f5e7c5419ee4351329` |
| `reviews/ec/critic-chen-jining-lean-r4.md` | `0f4e5171767402b5c8cc64b47b856a17485708bc2ab6842e24f183f43004f708` |

## The argument in one paragraph

The party centre is re-selecting Shanghai's growth model, not losing control: it is rejecting
Chen Jining, the variation it chose, against a discipline criterion, while retaining the
stated growth mission and leaving the bill with the firms, banks and the 2027 political field
— a pattern the record shows but does not explain. The party centre is the buyer of last
resort for the growth–discipline contradiction: it closes the personnel question, keeps the
mission, leaves the cause unpublished, and distributes the residual across the Shanghai AI
complex, banks and funds, the city's political pipeline and the 2027 field. The because-field
is plural; single-cause stories — the Nvidia scandal, a factional purge, Xi's whim, official
silence as a complete explanation — are perspective truncations. The record establishes the
action, not the motive.

The structural reading behind that argument is in the approved `brief.md`; the essay uses
plain English and no framework vocabulary.

## What this case does not claim

- That Chen committed any violation; that the inquiry is "really" about Nvidia, AI,
  succession, a faction or Xi's reported frustration.
- That Chen was expelled or formally removed from the Politburo. He is under investigation
  and was replaced as Shanghai party secretary.
- That the Songjiang hearing listing, the BIS Entity List action, the reported rack or
  collateral, the CSRC review or the IPO halts are officially linked to Chen's inquiry.
- That Alice Huang is guilty, a spy or an intelligence asset. Corporate records cited in
  reporting describe her as Megaspeed's former executive and controlling shareholder, not
  founder; she has not been charged; Singapore's MHA carries both an insufficient-evidence
  finding on declarations offences and an adverse finding on knowingly inaccurate
  information (stern warning, re-entry bar), and says it did not investigate espionage;
  Megaspeed denies the reported supply-chain claims and says she left on 30 August 2025.
- That Shuoyao's statement is a finding or admission; the company describes an ordinary
  commercial relationship with Megaspeed. The Songjiang listing is reported only; its
  occurrence, substance and any wider link are Unknown; the private plaintiff is named only
  as "Gao".
- That the kernel proves truth, motive, guilt or legitimacy. The Lean core checks
  `nested_loop` + `pin_mu` only; the full structural check and gap register are in the Python
  oracle.
- That the "bill" is a literal invoice or that de is money. The essay quotes the analytical
  financial terms ("bill", "buyer of last resort"); the Sacred Ledger rule treats money as a
  proxy or trace of de-like trust, not de itself.

## Reproduce

From the repository root (`D:\2027Vault\DO Kernel`):

```powershell
python -m ec_kernel verify --payload reports\ec-cases\chen-jining\payload.json --out reports\ec-cases\chen-jining\verify_result.json
python scripts\ec_verify.py --payload reports\ec-cases\chen-jining\payload.json --out reports\ec-cases\chen-jining\lean_result.json
python scripts\writing_checks.py --writer-note reports\ec-cases\chen-jining\writer-note.md --essay reports\ec-cases\chen-jining\essay.md --thread reports\ec-cases\chen-jining\thread.md --brief reports\ec-cases\chen-jining\brief.md --sources reports\ec-cases\chen-jining\sources.json --writer writers\lin-suwen.md --out reports\ec-cases\chen-jining\writing_checks.json
python -m unittest discover -s ec_tests
```

The Lean toolchain is at `D:\2027Vault\.lean`; set `ELAN_HOME=D:\2027Vault\.lean\elan` and put
`D:\2027Vault\.lean\elan\bin` on `PATH` if `lean` is not already on `PATH`.

## Release checklist (before any publication)

- Re-read every Huang, Shuoyao/Songjiang, WSJ, CSRC/fund and BIS passage and final
  headline/standfirst/social copy; record any sensitive-claims/legal-risk flags. These are
  AI risk annotations, not legal advice or a human legal opinion.
- Confirm the legal and factual status has not changed after the 17 December 2026 cutoff.
- Replace `[ESSAY]` in thread post 10 with the published URL only after the essay is
  published; recheck the 280-character limit and re-run the gate.
- Publish only on explicit instruction; no auto-post, no auto-schedule.
- Record the published URLs and any corrections.

*Lin Suwen is a pen name. The EC Kernel checks the structure and evidence discipline of the
argument; it does not establish truth, motive, guilt or legitimacy. The record wins.*
