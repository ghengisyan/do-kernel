# Japan's weak-yen fiscal gamble — case dossier (16 December 2026)

**Case:** Japan's December 2026 fiscal cluster — the two-year food tax cut, the plan to tap
the Foreign Exchange Fund surplus, the Bank of Japan's 17–18 December rate decision, the
FY2026 budget, the JGB market, and the reported security build-up.
**Observation date:** 2026-12-16. The BOJ decision, the final security documents, and the
FY2027 budget are after the case date and are treated as pending.
**Question:** Can Japan protect households from inflation, fund a rising security build-up,
and keep public finances and the yen on a credible path — by financing a temporary tax cut
and defense spending from the yen-value surplus of the foreign-exchange fund while the
central bank tightens? Who buys the contradiction, who carries the residual, and what does
the record not show?

## Deliverables

| File | What it is |
|---|---|
| [`report.md`](report.md) | Public essay in the voice of the Kairos Vale persona; passes `check-report`; 1,899 words; final critic sign-off **PUBLISH — approved** on SHA-256 `12665907…B760E7`. |
| [`brief.md`](brief.md) | Approved internal report brief: thesis, contradictions, holons, promise ledger, tests, symmetry, limits, paragraph plan, source map, writer guardrails. |
| [`persona.md`](persona.md) | Kairos Vale: person, voice, ethics, social-media posture, do/don't, sample lines, role-play boundary. |
| [`orientation.md`](orientation.md) | How the Laozi-inspired ontology and the DO kernels relate, what the kernel can and cannot prove, and what that means for a revolutionary persona. |
| [`social-media-kit.md`](social-media-kit.md) | Platform-native distribution kit: receipt thread, Mastodon, LinkedIn, Substack, video, carousel, FAQ, timing, metrics, guardrails. |
| [`critic-review.md`](critic-review.md) | Independent rubric and fact-check review. |
| [`payload_full.json`](payload_full.json) | Core audit plus coordination layer (33 claims, 2 steps, 3 positions, 6 holons, 2 contradictions, 8 promises, 2 De-Yi assessments). |
| [`sources.json`](sources.json) | Canonical source map matching the payload IDs (28 sources; 22 used in the report). |
| [`sources.research.json`](sources.research.json) | Full research map (61 sources) and ID crosswalk; preserved for provenance. |
| [`research-notes.md`](research-notes.md) | Detailed research notes, timeline, source conflicts, precision corrections, and what the record does not show. |
| [`symmetry-notes.md`](symmetry-notes.md) | Counterevidence and symmetry memo: strongest pro-government facts, strongest critical facts, gaps, and fair buyer phrasing. |
| [`case-design.md`](case-design.md) | Early case design; thesis, contradictions, holons, tests, open questions. |
| [`verify_result.json`](verify_result.json) | Lean core audit result. |
| [`coord_result.json`](coord_result.json) | Lean coordination audit result. |
| [`suite/`](suite/) | Four-kernel pilot: holon, promise, contradiction, deyi; gap register; per-kernel briefs. |
| [`brief.generated.md`](brief.generated.md) | Deterministic base brief from `python -m do_kernel brief` before case-specific annotations. |

## Verification summary

- **Core audit:** `f6_Now`; 33/33 claims structurally valid; 2 unmarked box shifts
  (C1→C2, C3→C4); 3 unfunded positions; risk score 13 (a structural count, not a
  legitimacy score); no stripped units, no law-inflated claims, no broken references.
- **Coordination audit:** `f6_Now`; 6 holons, 2 contradictions, 8 promises, 2 De-Yi
  assessments; 1 intended finding: `UnassignedBuyerOfLastResort` on X1 (the post-2029
  residual); 0 unassigned defaults; 3 Unknown De-Yi tests.
- **Promise ledger:** P4 (new JGB issuance below ¥30T for a second year) Redeemed; P0 and
  P3 Partial; P1, P2, P5, P6, P7 Issued; 0 Defaulted.
- **De-Yi:** H3 fiscal state — functional substitution Unknown, upward accountability
  Partial, nesting Partial, subsidiarity Partial, one partial failure mode
  (`AccountabilityDecoupling`, temporal); H4 BOJ — functional substitution Unknown,
  upward accountability Partial, nesting Partial, subsidiarity Unknown, no failure mode.
- **Suite:** holon clean; promise clean; contradiction flags the unassigned buyer on X1;
  De-Yi clean (5 Partial, 3 Unknown, 1 failure mode); gap register with 22 static gaps
  plus case Unknowns.
- **Report:** `python -m do_kernel check-report --file report.md` passes; 1,899 words.
  Independent critic: G1–G10 all Pass; final sign-off **PUBLISH — approved** on SHA-256
  `12665907ED48DB9E2519AF2BAE7D1AA7C9C80FF07F9353478BE645621FB760E7`. See
  `critic-review.md`. The publication copy is at [`reports/japan-fiscal-gamble.md`](../../japan-fiscal-gamble.md).

## Reproduce

Run from `D:\2027Vault\DO Kernel`:

```powershell
python -m do_kernel verify --payload reports\cases\japan-fiscal-gamble\payload_full.json `
  --output reports\cases\japan-fiscal-gamble\verify_result.json
python -m do_kernel coord --payload reports\cases\japan-fiscal-gamble\payload_full.json `
  --output reports\cases\japan-fiscal-gamble\coord_result.json
python -m do_kernel suite --payload reports\cases\japan-fiscal-gamble\payload_full.json `
  --all --out-dir reports\cases\japan-fiscal-gamble\suite
python -m do_kernel brief --payload reports\cases\japan-fiscal-gamble\payload_full.json `
  --sources reports\cases\japan-fiscal-gamble\sources.json `
  --core-report reports\cases\japan-fiscal-gamble\verify_result.json `
  --coord-report reports\cases\japan-fiscal-gamble\coord_result.json `
  --out reports\cases\japan-fiscal-gamble\brief.generated.md
python -m do_kernel check-report --file reports\cases\japan-fiscal-gamble\report.md
```

## Orientation, in one paragraph

The Laozi-inspired philosophy supplies an ontology of coordination and a set of normative
questions: **De** as the attractor or authorship that makes a level of coordination
coalesce; **Yi** as the unity that results; the **macro-organism / holarchy** as nested
levels that constitute and protect one another; **予一人** as the one who absorbs the
residual of social contradiction (the buyer of last resort); the **Sacred Ledger** of
promises and redemption; **物** as the concrete trouble; **礼 vs 德** as declared ritual
against actual performance; **无为** as non-overfunctioning and subsidiarity; and **道** as
a historical, fallible path. The DO kernels turn a selected subset of those questions into
checkable structure: the Discourse Ontology quadrants and the five core checks; the
coordination layer (holons, contradictions/buyer, promise ledger, De-Yi tests); and the
four pilot kernels (holon, promise, contradiction, deyi). The Lean verifier checks the
structure, completeness, and evidence discipline of the submitted audit. It does not prove
the sources true, the institution legitimate, or the policy just; there is no De score or
legitimacy score, and Unknown is first-class. Read the full memo in `orientation.md`.

## The persona, in one paragraph

Kairos Vale (@KairosVale; *The Ripe Moment*) is an original fictional public intellectual
and "ledger revolutionary" in the lineage of Marx, a student of Laozi's ethics of
authority, and a user of the DO kernel. He opens on a receipt, holds power to its own
promises, tests the buyer as well as the opponent, and treats the kernel as a discipline of
receipts and immanent critique rather than a truth machine. He wants to decommodify the
basics, democratize coordination infrastructure, shift risk upward to upside capturers, and
build coordination literacy; he refuses vanguardism, authoritarianism, xenophobia,
disinformation, doxxing, harassment, and violence. The persona is fictional; any public
deployment must label it and human-edit it. Read the full card in `persona.md`.

## The finding, in one paragraph

The Takaichi government has not hidden the bill; it has found a way to defer it. The yen's
weakness has swollen the yen-denominated earnings of the Foreign Exchange Fund; the
government plans to spend that windfall on relief from the very weakness that is raising
import costs. The tax cut is real but temporary, the reserve transfer is finite, the
security path is long, and debt service is already ¥31.28 trillion. The Cabinet buys the
current relief contradiction (X0) and defers the structural gap. The record names no holon
or funding rule for the post-2029 residual (X1): the permanent income-linked benefit, the
security build-up, and the debt service after the two-year tax cut and two-to-three-year
reserve transfer end. That missing buyer is the finding — not a claim that no mechanism
could exist, and not a claim that the short-term relief was unbought.

## Role-play boundary

Kairos Vale is an invented character for this writing and strategy exercise. He is not
Karl Marx, any real person, or a representative of any party, union, government, or firm.
The biography, newsletter, archive, and ledger circles are fictional. The report's facts
come only from the source packet; fiction never enters the evidence. Any public deployment
must carry a clear "fictional persona" label and a human editor responsible for corrections,
legal review, and ethical review.

**Required disclosure line (every account and publication):** *Kairos Vale is a fictional
persona; this account is run by a human editor.*
