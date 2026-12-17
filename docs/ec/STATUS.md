# Status: alpha

**Version:** 0.2.0 (alpha) · **Schema:** 0.2 (0.1 payloads remain valid) · **As of:** 2026-12-17
**EC byline:** Lin Suwen / 林素问 (provisional working name; see [AUTHORS.md](AUTHORS.md))
**Series:** "The Plain Questions — EC Kernel Essays" (working label). EC Commentary is the
separate DO distribution pipeline with Kairos Vale; see [AUTHORS.md](AUTHORS.md).

EC Kernel is a **research prototype**. The schema, check codes, result shape, brief/ledger
rendering, and CLI may change without notice. Nothing here is a production service, a legal or
investment opinion, a truth claim, or a guarantee of correctness.

## Positioning vs DO Kernel

The DO Kernel is not a discourse-only tool. It already contains a Lean f(0–7) `HolonState`
transition guard (`kernel/ECKernel.lean`), holon / contradiction-buyer / De-Yi kernels
(`kernel/suite/`), and a coordination layer (holons, contradictions and buyer of last resort,
promise ledger, De-Yi tests). EC Kernel is a **sibling, not a replacement**, and its De-Yi /
buyer / residual checks are a reimplementation of shared EC ground — not unique to EC Kernel.
The siblings have no differential test yet (`KERNEL-04`).

EC Kernel's genuine delta is narrower and named plainly:

1. **Nested asynchronous f-cycles across holons** — mode stack with descent/return, local
   tempos, boundary-event ascent, closure discipline (f4-only vs f5–f7 learning), open/dormant
   snapshots, and step-dating checks. DO's f(0–7) state machine is a single-holon transition
   guard; DO does not model descent/async holons.
2. **Pin-mu selection** — selector/selectee, criterion, outcome partition, direction, scope,
   capture/inversion.
3. **Stability gradient (央化)** — low-entropy core, mutating periphery, arbitration,
   integration vs mere suppression.
4. **Core–periphery** — 现实 / 现象 / 理论 / 论理, confidence, contradictions, path to core,
   sensor, absorption, integrated-theory status.
5. **Macrosystemic consensus** — MS claims and regions, SISO, MS f² union/truncation,
   foreign-why translation.
6. **Evidence/gap discipline applied to all of it** — direct/reported/alleged/Unknown,
   reference integrity, heuristic language lint, gap register.

**Recommendation.** Run a **paired DO audit of the same case** so the two kernels can agree,
disagree, or cover different ground without averaging. The Chen Jining case currently has
**no DO payload**; a DO audit (coordination layer / Lean suite) is the natural next test of
the sibling claim. Disambiguation: DO's verifier is `kernel/ECKernel.lean`; this
sibling is "EC Kernel" (the `ec_kernel` package).

**Chen Jining rebuild (17 December 2026, v2).** The first Lean-first attempt (v1) was rejected
by the user as a fact-dossier brief and a summary-like essay with AI ticks; it is archived
under `draft-superseded-v1/`. The v2 rebuild produced a clean Lean result (`nested_loop` +
`pin_mu` scope), a clean Python oracle result (81 gaps), a 30 KB one-thesis Lean/philosophy
brief, a fresh-context Lin Suwen writer-note/essay/thread (2,269 words), a green writing gate,
and an independent critic/fact-check `PASS` with no blocking items (post-copyedit, post-style and post-publication-frame addenda
confirm). The review's legal/editorial flags are sensitive-claims risk annotations from an AI
critic, not a human legal opinion; this is an AI-run operation with no separate human
legal/editorial reviewer. The repository is public and pushed; the essay has not been posted
to any publication channel. See
[`reports/ec-cases/chen-jining/README.md`](../../reports/ec-cases/chen-jining/README.md) and
[`reviews/ec/critic-chen-jining-lean-r4.md`](../../reviews/ec/critic-chen-jining-lean-r4.md).

## What the kernel does

- validates a case payload against `schema/ec_payload.schema.json` (0.2; 0.1 accepted) with a
  self-contained validator (no third-party runtime dependency);
- runs six keyword check modules — nested asynchronous loop, pin mu, stability gradient,
  core–periphery, De-Yi loop, macrosystemic consensus — plus cross-cutting evidence
  discipline;
- distinguishes **hard errors** (structural contradictions, dangling references, missing
  required reasoning/evidence, temporal violations, prohibited content), **soft warnings**
  (coordination-order alerts and case findings), and a **gap register** (27 static gaps plus
  case gaps);
- treats **Unknown** as first-class: an open f-cycle snapshot is a legitimate snapshot and a
  case gap, never an error; `cycleStatus: "dormant"` marks an observer holon with no expected
  closure (no open gap);
- supports `reported` (professional reporting / reproduced document) distinct from `verified`
  (direct source), `selectorScope`, `cycleStatus`, distributed residual ownership, and
  time-of-day ordering via ISO datetimes;
- renders a deterministic internal **brief** and **claim ledger**;
- exits 0/1/2 with a clear CLI contract; works offline with Python 3.10+.

## What the kernel does not do

- It does **not** prove the claims true, the sources authentic, the institution legitimate, or
  any person guilty; it does **not** assess motive.
- It does **not** assign a legitimacy score, De score, macro-organism health score, or
  composite verdict, and does **not** route the case to an f-mode.
- It does **not** decide whether the holon boundary, level mapping, tempo, confidence, or
  entropy labels are correct. Those are analyst frames.
- It does **not** verify source authenticity or quote fidelity, identify causal effects, or
  discover unrecorded contradictions, agents, imports, or rejected variations.
- It does **not** extract claims from sources, write the public essay, run an automated
  independent critic stage, or publish/distribute anything. There is no network path and no
  auto-publish.
- The **Lean 4 core** (`kernel/ec/ECChecker.lean`) formalizes the nested asynchronous f-cycle
  and pin-mu selection and has a differential test against the Python oracle for those
  modules. The other modules stay Python-only, and there is still no differential test
  against DO's De-Yi/f-mode Lean semantics.
- The **language lint and `VagueFalsifier` are heuristic/lexical**; they can miss paraphrase
  and can flag quoted language.
- A **clean** result means schema-valid, no hard errors, no soft warnings — not that the case
  is true, balanced, or legitimate.

## Critic review and 0.2.0 response

An independent critic review of EC Kernel 0.1.0 and the first EC Kernel case is
[`reviews/ec/critic-chen-jining.md`](../../reviews/ec/critic-chen-jining.md) (task-14; the critic is
independent of the kernel and case authors). The kernel's item-by-item response is
[`reviews/ec/kernel-response.md`](../../reviews/ec/kernel-response.md).

**Fixed in 0.2.0 (code/schema/docs):** DO positioning and brand separation; f(1)/f(6) and
f(3)/f(4) corpus tensions disclosed; `CoreNotLowEntropy` (medium core) is now soft
(`CoreEntropyNotLow`), high remains hard; contested MS gaps only for alleged/unknown claims
(verified/reported contested claims record an interpretive contest without a gap);
`claimsComplete: false` always produces `CASE-MS-PERSPECTIVE`; `reported` status added;
`selectorScope` (core/delegated/external) closes the null-selector bypass; `cycleStatus`
(open/dormant/closed) reduces open-cycle noise honestly; load-bearing mode-step evidence and
`CASE-STEP-DATING` added (static gap `NESTED-06`); time-of-day/mixed date-datetime comparison
rule and tests; `CaptureAssuranceUnsupported` now requires a `basis`/`note` describing the
check rather than evidence of an absence; integrated-theory status (`IntegratedTheoryAlleged`,
`WeakIntegratedTheory`); `CASE-CP-NOAXIS` (open contradiction with no f(6) axis);
`PathPhenomenonNotInTheory`; `BuyerWithoutOrigin`; residual `distributed` + `ownerHolons`;
`ReportedWithoutEvidence`; wider language-lint negation window (colon-list regression);
static gaps `NESTED-06`, `NESTED-07`, `KERNEL-04`; paired-DO-audit recommendation.

**Deferred to beta (recorded in STATUS/CHANGELOG/kernel-response):** substance-weighted
`IndirectOnlyEvidence` (currently all-or-nothing; `direct` is analyst-assigned);
semantic falsifier quality beyond lexical `VagueFalsifier`; `gapClass` / two-level gap
register; a downward/endorsement event kind (the model is ascent-only, gap `NESTED-07`);
per-clause status inside a verified event; union distinctness beyond distinct `agentHolon`s;
learning-closure content quality beyond non-blank f5/f6/f7/revised/evidence; `ms_native`
causal-model evidence beyond a named model + f² evidence; `arisesAtHolon` remains optional
for a named buyer (soft `BuyerWithoutOrigin`); residual owner-string vs ownerHolon agreement;
Lean 4 formalization of the remaining EC modules; differential tests against DO's De-Yi/f-mode semantics (`KERNEL-04`);
automatic extraction and an automated/independent critic stage (`KERNEL-02`/`KERNEL-03`).

## Known gaps (alpha)

The static gap register (`ec_kernel/gaps.py`) carries **27** open items; the main clusters:

| Cluster | Gap ids | What is missing |
|---|---|---|
| Nested async loop | `NESTED-01`–`NESTED-07` | boundary/level frames are asserted; tempo and entropy are proxies; no-central-clock is checked structurally only; descent counterfactual not identified; open snapshots cannot be known to complete; **f-step dating is asserted, not measured**; **event model is ascent-only** (no downward endorsement kind) |
| Pin mu | `PINMU-01`–`PINMU-03` | criterion quality not measurable ex ante; rejected-variation bias; selector independence not measured |
| Stability gradient | `GRAD-01`–`GRAD-02` | entropy/mutation rates unmeasured; integration quality/adaptation not judged |
| Core–periphery | `CORE-01`–`CORE-03` | confidence calibration/inter-rater reliability; unrecorded contradictions; unrecorded sensor loss/absorption |
| De-Yi | `DEYI-01`–`DEYI-03` | removal counterfactual/causal identification; accountability measurement; legitimacy is not decided |
| Macrosystemic consensus | `MS-01`–`MS-03` | unmodelled agents/reactions (and union distinctness); unregistered foreign imports; SISO is a status ordering, not a causal measurement |
| Evidence | `EVID-01`–`EVID-02` | source authenticity/quote fidelity, analyst-assigned `direct`, all-or-nothing indirect check; heuristic/lexical lint and falsifier check |
| Kernel-level | `KERNEL-01`–`KERNEL-04` | Lean core only for nested loop + pin-mu (other modules Python-only); no auto-extraction or automated critic stage; no downstream-overclaim gate; **no differential test against DO's De-Yi/f-mode semantics** |

See [references/ec/KEYWORDS.md](../../references/ec/KEYWORDS.md) for the gap descriptions and what would
fill each. Case-specific gaps (Unknowns, open cycles/paths/contradictions, unowned/distributed
residuals, unknown diagnostics, unsourced step dates, etc.) are generated per payload.

### Specific beta gaps

- **Lean 4 module:** the nested asynchronous f-cycle core (mode stack, closures, boundary-event
  order, tempo/as-of checks) and pin-mu selection are formalized in
  `kernel/ec/ECChecker.lean`, with a differential test against the Python oracle over the
  template, the Chen payload, and the targeted fixtures. The stability-gradient,
  core–periphery, De-Yi, macrosystemic-consensus and evidence modules remain Python-only.
  A differential test against DO's `kernel/ECKernel.lean` / `kernel/suite/deyi.lean` remains
  the sibling beta artifact (`KERNEL-01`, `KERNEL-04`). The template, fixtures, and docs do
  not pretend otherwise.
- **f(1)/f(6) and f(3)/f(4) terminology:** see [F_STEPS.md](../../references/ec/F_STEPS.md) §1. The
  kernel pins Function Space operationally; EC Terms' 乾/do at f(1), 兑/now (checksum) at f(6)
  and 离/then (integration) at f(4) are disclosed as tensions and read as compatible emphases.
- **No open-cycle closure pressure:** the kernel never forces a closure; a payload at 17
  December with the central f(7) incomplete verifies cleanly with an open-cycle case gap
  (or none if marked `dormant`).
- **No promise/risk ledger:** EC Kernel deliberately does not duplicate DO Kernel's
  claim/promise/risk-transfer contract. A case that needs both should carry both payloads and
  undergo a paired audit, kept separate.
- **No authoring tooling:** the payload is written by the analyst (or an agent); `template`
  copies the synthetic example only. There is no extraction prompt, no gold-example loop, and
  no feedback store in alpha.

## Beta exit criteria (informal, not a contract)

1. **Cases:** at least 10 source-grounded EC case payloads verified through the schema, each
   with an independent critic review and a measured, falling corrections rate.
2. **Schema stability:** a stable schema with a migration note and compatibility policy;
   breaking changes recorded in `CHANGELOG.md`; fixtures and template regenerated and green.
3. **Inter-rater reliability (or replacement):** confidence, entropy, and diagnostic finding
   labels either show acceptable agreement across independent coders or are replaced by
   measurable indicators; the calibration gap (`CORE-01`, `GRAD-01`) is worked.
4. **Causal/removal discipline:** at least one case per De-Yi level supplies a real removal
   counterfactual or comparison, closing `DEYI-01` for that case; the kernel distinguishes
   asserted from identified counterfactuals.
5. **Evidence gate:** a source-authentication and quote-fidelity procedure exists for case
   packets (closing `EVID-01` for published cases), even if outside the kernel; `reported` /
   directness labels are reviewed.
6. **Lean core + sibling differential:** the Lean core formalizes the nested-loop and pin-mu
   modules and is checked against the Python oracle; the remaining EC modules are formalized
   next, and a shared fixture set differentially tests EC's De-Yi/f-mode semantics against
   DO's `kernel/suite/deyi.lean` and DO verifier (`KERNEL-01`, `KERNEL-04`).
7. **Editorial/critic stage:** an independent EC critic rubric and provenance gate check the
   essay against the payload, findings, and gap register for every published case
   (`KERNEL-02`/`KERNEL-03`). The first independent critic review exists; the rubric and
   corrections log are still to be institutionalized.
8. **Independent authors:** at least two authors publish under distinct bylines (Lin Suwen
   and another, or Lin Suwen plus a co-author) with the method, and no essay is attributed
   across voices; the EC Commentary / The Plain Questions separation is maintained.
9. **No overclaim:** published essays do not present the kernel as proving truth or
   legitimacy, do not use legitimacy/De scores, and carry the gap register's limits in plain
   language.
10. **Gap register worked:** at least one third of the static gaps closed or restated with
    evidence and a version bump; no gap silently deleted.
11. **Paired DO audit:** at least one EC case (ideally the Chen Jining case) also carries a
    DO audit so the sibling relationship is tested on the same record; disagreements remain
    visible.

Until then: **treat everything here as alpha.** Cite the case, the payload, the kernel
version, and the verified result; do not cite the tool as an authority.

*The kernel is a method; the essay is authored by Lin Suwen. The record wins.*
