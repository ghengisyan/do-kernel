# Chen Jining case — EC Kernel rebuild

**Case id:** `chen-jining-2026` · **As of:** 17 December 2026 · **Byline:** Lin Suwen / 林素问 ·
**Series:** *The Plain Questions — EC Kernel Essays* · **Status:** rebuilt, reviewer-passed,
awaiting mandatory human legal/editorial review. **Not published.**

This is the first EC Kernel case, rebuilt under the corrected order:

```
research packet -> payload -> Lean EC kernel passes -> approved brief
  -> fresh staff writer (writer-note, essay, thread) -> writing gate
  -> independent critic + fact-check -> human legal/editorial review
  -> publish only with user approval
```

The pre-Lean essay, thread, brief, author note, self-review and public-report copy are under
[`draft-pre-lean/`](draft-pre-lean/) and **must not be published**. They were not inputs to
this rebuild.

## Current state

- **Payload:** schema 0.2; 62 sources, 15 holons, 11 boundary events, 1 closure, 1 descent,
  108 mode steps (16 load-bearing, 0 unsourced), 7 pin-mu, 4 De-Yi levels, 9 MS claims,
  14 unknowns, 9 falsifiers.
- **Lean core:** `kernel/ec/ECChecker.lean`, scope `nested_loop` + `pin_mu`, clean (0 hard,
  0 soft findings). The Lean core does not cover the other EC modules; it emits no gap
  register.
- **Python oracle:** clean; 0 hard errors, 0 soft warnings; 81 gaps (27 static + 54 case);
  13 open + 2 dormant cycles.
- **Brief:** approved Lean-derived brief; includes the Lean result hash, the Python
  verification reference, source labels, legal flags, and three optional readings. The
  writer chose the first.
- **Writer:** fresh Lin Suwen context received only the four files in [`writer-input/`](writer-input/).
  The writer-note is approved; the essay and thread were written from the brief and source
  packet only.
- **Writing gate:** exit 0; `passed: true`; 0 failures. One review flag:
  `FORMAT_THREAD_PLACEHOLDER` (`[ESSAY]` in non-opening post 10, to be replaced only after
  publication). Essay 2,045 words; 10 thread posts; 28 inline source URLs.
- **Independent critic/fact-check:** `PASS` after a post-revision addendum addressing two
  blocking factual/evidence-label items. See
  [`reviews/ec/critic-chen-jining-lean-r3.md`](../../../reviews/ec/critic-chen-jining-lean-r3.md).
  Its earlier `REVISE` verdict and post-revision hashes are preserved there.
- **Human legal/editorial review:** **outstanding.** Mandatory for the Huang and Shuoyao
  passages, and for the WSJ "Xi frustration" material and final copy. The critic does not
  grant this sign-off, and nothing here authorizes publication.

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
| `brief.md` | Approved Lean-derived brief; the writer's only case input. |
| `writer-input-manifest.json` | Manifest of the four writer inputs; `writer-input/` contains exactly `brief.md`, `sources.json`, `lin-suwen.md`, `sanity-checks.md`. |
| `writer-run/` | The writer's reviewed working copies (`writer-note.md`, `essay.md`, `thread.md`, `writing_checks.json`). The critic's hashes refer to these paths. |
| `writer-note.md`, `essay.md`, `thread.md` | Final copies promoted from `writer-run/`; identical bytes and hashes. |
| `writing_checks.json` | Mechanical gate report for the final text. |
| `draft-pre-lean/` | Archived pre-Lean essay, thread, brief, author note, self-review and public-report copy. **DO NOT PUBLISH.** |
| `../../../reviews/ec/critic-chen-jining-lean-r3.md` | Independent critic/fact-check, with post-revision addendum (PASS). |

Reviews live under `reviews/ec/`. The pre-Lean `critic-chen-jining.md`, `critic-re-review.md`,
`kernel-response.md` and `lead-response.md` are historical; they are not clearance for the
rebuilt text.

## Hashes

| Artifact | SHA-256 |
|---|---|
| `payload.json` | `976155248988adbea9e62aa37fa67b6011ea8cf38860915eeb6c0a44c6a5ef42` |
| `sources.json` | `ceaa4fd5e35af5918a9536d5ab915b81ebc32b7f0784da3095c2c7292cfae53c` |
| `brief.md` | `a855b1e9e4fcafb0894a1f5d21faa101c364444e0443f72d3317da09ccfefedb` |
| `lean_result.json` (wrapper) | `ca130cfdb0a51e347d9518745ea76b76298613270835baeecb32914df2030e73` |
| `leanResultSha256` (Lean stdout) | `f254474b06390356e16537b57461adfaefd6ac94fd631e3c6403df4d8846c3f9` |
| `verify_result.json` | `de12fde203bb6088f75415675af3f0d54807383ea8ead9377709156857941528` |
| `writer-note.md` | `147df1de2cc639b14d7183cb93c05d76b38cc9c6f8ebc34055c833a7cf26f4c2` |
| `essay.md` | `e2f193f6e0a59ad9c49d2b466d24632c81820fbae82d70e9068d069219574153` |
| `thread.md` | `877b9c2145130e414be46aa5c6e9f1c86066773300dc8093ba503c2669c051d7` |
| `writing_checks.json` | `ef5e56218233b62071f11df53a310b0112baa2ef044ce40a836aae6ee89e13b3` |

## The argument in one paragraph

On 7 December 2026 the party centre replaced Chen Jining as Shanghai party secretary and, in
the same official readout, restated the city's "five centres" growth mission and its
discipline language. The record therefore shows what the centre did — replaced the person,
kept the stated mission, left the reported costs to firms, banks, the city and the 2027
horizon, and published no reason for the inquiry — but not why it acted. The dramatic rival
converts a suggestive sequence (the BIS blacklist, the Songjiang hearing listing, the
reported rack and collateral, the fund review, the IPO halts, the WSJ frustration account)
into a confirmed AI scandal; the quieter temptation treats official silence as a complete
explanation or treats the replacement as proof that the growth model was discarded. Neither
is established by the record. The essay holds those limits: Chen is under investigation and
was replaced as party secretary, not expelled or formally removed from the Politburo; no
official has linked the inquiry to AI, Nvidia, the succession or any reported incident; the
crucial links and outcomes are Unknown.

The structural reading behind that argument is in the approved `brief.md`; the essay itself
uses plain English and no framework vocabulary.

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

- Human legal/editorial review of every Huang and Shuoyao passage, and of the WSJ "Xi
  frustration" material, the reported CSRC/IPO/collateral material, and final
  headline/standfirst/social copy. The critic's addendum is not that review.
- Confirm the legal and factual status has not changed after the 17 December 2026 cutoff.
- Replace `[ESSAY]` in thread post 10 with the published URL only after the essay is
  published; recheck the 280-character limit and re-run the gate.
- Publish only with the user's explicit approval; no auto-post, no auto-schedule, no push.
- Record the published URLs and any corrections.

*Lin Suwen is a pen name. The EC Kernel checks the structure and evidence discipline of the
argument; it does not establish truth, motive, guilt or legitimacy. The record wins.*
