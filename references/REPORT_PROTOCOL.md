# Public report protocol

Use this file when a host agent is writing or reviewing the user-facing report. The
built-in writer follows the same contract in `do_kernel/prompts.py::PUBLIC_REPORT_SYSTEM`
and `do_kernel/reporting.py`; the editorial gates are in
[REPORT_RUBRIC.md](REPORT_RUBRIC.md); the framework questions are in
[PHILOSOPHY_BRIEF.md](PHILOSOPHY_BRIEF.md); the coordination extraction rules are in
[COORDINATION_PROTOCOL.md](COORDINATION_PROTOCOL.md).

## Purpose

Turn the audit into an essay for a smart general reader. The essay renders an **approved
report brief** — the analysis assembled from the core audit, the optional coordination
audit, and the source map — and makes an argument about a coordination problem. It is not
a flat liability essay that answers only "who captured the upside and who absorbed the
loss?", and it is not a description of the tooling.

The framework behind the brief has three lenses: the macro-organism / holarchy (nested
levels that constitute and protect one another), the De-Yi loop (authority earned by
performance), and the coordination ledger (promises, redemption, default, residual). The
buyer of last resort is the holon that closes a contradiction by rule, transfer, or
mechanism; it is not automatically a loss absorber, residual bearer, or funded
underwriter. Actuarial Constitutionalism supplies the **public vocabulary for the repair**
— declared contract, actual contract, risk-transfer ledger, bounded units, confidence
bound, named bottleneck, funded underwriter, unfunded liability, loss absorber, upside
capturer, skin in the game, sunset trigger — not the whole theory and not a translation
table for every sentence.

The report is a reading of the brief, not a verdict on the case. There is no De score and
no legitimacy score. The kernel checks structure, not truth; the brief assembles the
analysis; the writer renders it; the critic applies the rubric; a human decides.

## Staged workflow (brief-driven)

The internal process is **verify → coord → brief → report → check-report → rubric**.

1. **Extract the core payload.** Follow [EXTRACTION_PROTOCOL.md](EXTRACTION_PROTOCOL.md)
   for claims, inference steps, and welfare positions.
2. **Extract the coordination layer** (optional, recommended for a full report). Follow
   [COORDINATION_PROTOCOL.md](COORDINATION_PROTOCOL.md): holons, contradictions and buyer
   of last resort, promise ledger, De-Yi tests, coverage gaps. Attach it as the
   `coordination` key of the payload.
3. **Run the audits.** `verify` checks the core layer; `coord` checks the coordination
   layer. Fix structural errors and genuine extraction mistakes. Do not delete an
   `Unknown` or downgrade a finding to make a check pass.
4. **Build the report brief.** The brief is deterministic, internal Markdown assembled by
   `do_kernel.report_brief.build_report_brief`. It contains the source map, holon map,
   contradictions and buyer of last resort, promise ledger, De-Yi assessments, core
   positions and findings, explicit Unknowns, and writer cautions. Store it at
   `reports/cases/<slug>/brief.md` (a short copy may also live at
   `outputs/<run_id>/report_brief.md`).
5. **Render the public report from the brief.** Use the built-in writer
   (`generate_public_report_from_brief`), or write the essay directly from the brief
   following this protocol and the rubric. Do not write a new-style report from a raw
   ledger or working paper; the legacy `--primary`/`--run` path remains for old material.
6. **Check the report** with `check-report`. Fix every issue and re-run.
7. **Apply the rubric.** A human or LLM critic marks the gates in
   [REPORT_RUBRIC.md](REPORT_RUBRIC.md), using the brief and the sources. If an editorial
   gate fails because the analysis is wrong, fix the brief and re-render; do not ask the
   writer to patch the analysis in prose.
8. **Publish with provenance.** Record the run ID, payload, coordination report, brief,
   and critic sign-off with the report. A published report must derive from a verified
   run and an approved brief.

The staged commands:

```bash
python -m do_kernel verify --payload payload_full.json --output verify_result.json
python -m do_kernel coord --payload payload_full.json --output coord_result.json
python -m do_kernel brief --payload payload_full.json --sources sources.json \
  --core-report verify_result.json --coord-report coord_result.json \
  --out reports/cases/<slug>/brief.md
python -m do_kernel report --brief reports/cases/<slug>/brief.md --out report.md
python -m do_kernel check-report --file report.md
```

**Command status.** `verify`, `coord`, `brief`, `report --brief`, `report --primary` /
`--run`, and `check-report` are available. The built-in `audit` pipeline still writes its
public report from the core working paper; use the staged path above for a new
coordination-layer report. The Python entry points
(`do_kernel.report_brief.build_report_brief`, `do_kernel.reporting.generate_public_report_from_brief`)
remain available for host orchestration.

## Output contract

- Return Markdown only. The first line is exactly one `# ` title. After that, write
  the byline line `By Kairos Vale`, then continuous paragraphs separated by blank lines.
- End with a horizontal rule (`---` on its own line, preceded by a blank line) and this
  italic disclosure footer as the final paragraph: `*Kairos Vale is a fictional pen name; the piece was written by an AI system, not a human. AI can make mistakes — verify claims against the linked sources. The framework, case packets, and writing pipeline are open source at [ghengisyan/do-kernel](https://github.com/ghengisyan/do-kernel); anyone can generate this kind of analysis.*`
  Do not omit or shorten the fictional-AI-author disclosure, “AI can make mistakes,” or the
  GitHub link.
- Quote analogical financial terms ("underwrite", "bill", "buyer of last resort", "currency",
  "account", "ledger") when they describe de or coordination; never write that de is money,
  a currency or an account. Literal finance stays unquoted.
- No section headings, subheadings, bullet points, numbered lists, tables, blockquotes,
  code fences, footnotes, or separate references list. Do not label "thesis", "support",
  or "conclusion".
- Thesis in the opening paragraph, evidence across the middle, conclusion and limits at the
  end. Let each paragraph follow from the facts and consequences it discusses. Avoid
  opening paragraphs with stock moves such as "Consider", "Start with", "Now follow", or
  "The next".
- Avoid antithetical templates: "the question is not X but Y", "this is not a failure of
  A; it is a failure of B", "it was not X. It was Y.", "was never the problem. The problem
  was", "is not the question. The question is", "the difference is not the issue. The
  issue is". State the positive claim directly.
- The title should be specific to the case, not a generic label such as "Risk Audit".
- Anchor factual claims with inline Markdown links to direct sources. Use only URLs in
  the brief's source map; never invent or alter a URL; do not cite search-result pages.
  Put each link in the sentence whose claim it supports, not in a heap at the end.
- Use only facts, numbers, dates, names, and quotes present in the brief and source
  material. Do not add outside facts, predictions, motives, or policy recommendations the
  material does not support. Do not assert unsupported universal negatives ("no one",
  "neither side", "every institution", "the public"). If the material is uncertain, say so
  in plain language.
- Write in the vocabulary of Actuarial Constitutionalism where it fits: declared
  contract, actual contract, risk-transfer ledger, bounded units, confidence bound, named
  bottleneck, funded underwriter, unfunded liability, loss absorber, upside capturer, skin
  in the game, sunset trigger. Use it to describe the repair; do not translate every
  finding into it and do not treat it as the whole framework.
- Do not use the older internal register: no "1L", "2L", "1P", "2P", "f6_Now", "f4_Then",
  "UnmarkedBoxShift", "StrippedUnits", "LawInflatedAs1P", "UnfundedLiability", "DO
  Kernel", "Discourse Ontology", "risk score", "payload", "JSON", or "Lean".
- Do not mention internal IDs (such as C4, T7, H0, X0, P0), run IDs, model names, the
  report brief, the audit process, the kernel, the extraction pipeline, or the verification
  machinery. Do not enumerate the analyst's positions or reproduce the brief's structure.
  The reader should see an argument about the case, not the tool.
- Write like a careful human essayist. Vary sentence length. Prefer concrete nouns and
  active verbs. Avoid stock AI phrasing such as "delve", "tapestry", "landscape", "pivotal",
  "moreover", "furthermore", "it is important to note", "it is worth noting", "in
  conclusion", "at its core", "the bottom line", "not just X but Y", "navigate", "unpack",
  "underscores", "testament", "robust", "seamless", "transformative", or "in today's world".
  No throat-clearing and no self-reference.
- Aim for 900–1,600 words; a complex case may run to about 1,900, but do not pad beyond that.

## What the essay must carry

The essay should carry these five movements in whatever order the case makes natural, in
plain prose and without announcing them. The rubric tests each one.

1. **The coordination problem.** Two legitimate claims in tension, the level where they
   arise, and why that level cannot resolve them. "Who captured the upside and who
   absorbed the loss?" is not enough.
2. **The levels.** Which holons are in play, what each provides that its constituents
   cannot, and whether the higher level enables or extracts.
3. **The promise and the redemption.** What was promised, by whom, to whom, over what
   horizon, what was delivered or missed, and who carried the shortfall.
4. **The tests.** Functional substitution with its real removal counterfactual (or an
   explicit Unknown), upward accountability (can the centre thrive while the lower rungs
   suffer?), nesting (does the higher level enable or suppress lower-level capacity?),
   and, where relevant, subsidiarity/calcification. A bad outcome or a rival stack while
   the function remains in force is not a removal counterfactual.
5. **The roles and the limits.** Who could not pass the contradiction up and closed it;
   who paid; who carried the residual; whether a funded underwriter exists. Test the
   buyer — including a state or regulator the essay treats as legitimate — on its own
   performance and self-audit. End with what the record cannot show and what evidence
   would change the reading.

A framework name (De-Yi, holon, macro-organism, Sacred Ledger, buyer of last resort) may
be used sparingly when it genuinely clarifies. Do not name-drop, build a glossary, or
make the reader learn the framework to follow the argument. A smart reader who has never
heard of it must be able to retell the case; a reader who knows it must be able to locate
the tests, the roles, and the Unknowns.

## Unknown handling

- **Unknown is a first-class result.** Missing counterfactuals, missing longitudinal
  indicators, and missing sources produce Unknown, not failure. Carry every Unknown from
  the brief into the essay, or say why it is out of scope. State what evidence would settle
  it.
- **Do not infer default from silence.** `Issued` and `Unknown` promises are not
  `Defaulted`. Absence of evidence of redemption is not evidence of default.
- **"None is stated in the record" is not "none exists."** Do not claim a bond, liability
  rule, review, or self-audit exists without evidence; do not claim one is absent from the
  world merely because the packet does not show it.
- **Do not assign unnamed roles.** If the brief names no buyer of last resort, residual
  bearer, or funded underwriter, do not supply one to make the essay tidier.
- **Do not turn price into surplus.** A price, valuation, margin, or fee is a claim or
  forecast about future coordination, not delivered coordination or coordination surplus.
- **Do not write unsupported universal negatives.** Scope the claim to the record and the
  sources.
- **A legacy working paper without a coordination layer** can support only a limited
  essay. Do not invent holons, promises, tests, or a buyer of last resort to fill the
  gap; say what cannot be assessed. Build the coordination layer and brief for a full
  report.

## Source rules

- Use direct URLs from the brief's source map (or the source index). Source IDs are for
  working notes, not for the reader.
- A source's assertion is a claim, not delivered coordination. Where the brief marks an
  outcome as Unknown or unevidenced, do not present the actor's self-report as proof.
- Do not present an unfunded position, a stripped unit, or an unmarked shift as already
  resolved. Reflect the uncertainty in plain language.
- Do not reproduce the brief's tables, headings, IDs, or analyst shorthand. The public
  report is one essay.

## Validation

```bash
python -m do_kernel check-report --file report.md
```

The check rejects extra headings, lists, tables, code fences, blockquotes, fewer than two
direct source links, search-engine citations, internal or legacy terms (including
coordination IDs such as H0, X0, P0; ordinary uses such as H100 GPUs, H2 2026, and P0
incident are left alone), audit-structure leakage ("all five positions", "the fourth
position", "the report brief", "the kernel found..."), banned antithetical templates,
stock AI phrasing, and reports outside the word limits. Fix the report and re-run until it
passes.

Passing the check does not prove the facts are correct and does not mean the essay carries
the analysis. The critic then applies [REPORT_RUBRIC.md](REPORT_RUBRIC.md). The kernel
checks structure, not truth; the rubric checks whether the essay carried the questions and
the evidence.

## Modular kernel briefs (pilot)

The staged report path in this file consumes one approved report brief. The pilot
[kernel suite](KERNEL_SUITE.md) instead runs independent `holon`, `promise`,
`contradiction`, and `deyi` kernels and writes a deterministic brief per kernel plus a
gap register. Those are **research passes**, not finished public reports. The next
reporting stage is a conflict-preserving synthesis brief that maps convergence,
kernel-specific findings, disagreements, and open gaps before the public writer runs.
The two current reports remain the two-kernel baseline until that stage is built.

## Provenance and examples

- A published report must derive from a verified run and an approved brief. Record the run
  ID (if any), payload, coordination report, brief path, and critic sign-off in the case
  dossier or run metadata. A case without a canonical run can still have a brief built
  from a verified payload; say so rather than implying a run exists.
- The current reports in [reports/](../reports/) were written from approved briefs. Their
  **v0** predecessors are kept under `reports/archive/v0/` as anti-examples: they fail the
  new rubric (flat risk-transfer framing, no promise ledger, no De-Yi tests, role
  conflation, and for the Ant essay the state recast as "loss absorber"). The Jensen case
  has no canonical source-audit run; its current dossier is a structured reconstruction and
  says so. Do not copy the v0 structure as the new template.
- A brief-derived report should be checked against the calibration in
  [REPORT_RUBRIC.md](REPORT_RUBRIC.md): a v0 essay fails; a v0 essay with framework
  buzzwords added still fails; a deep rewrite that changes the question and carries the
  tests, promises, roles, symmetry, and limits passes.
