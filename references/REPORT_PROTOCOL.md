# Public report protocol

Use this file when the host agent is writing the user-facing report itself. The built-in
writer follows the same contract in `do_kernel/prompts.py::PUBLIC_REPORT_SYSTEM` and
`do_kernel/reporting.py::validate_public_report`.

## Purpose

Turn the audit into an essay for a smart general reader. The essay makes an argument about
the case; it does not describe the tooling. Its register is Actuarial Constitutionalism:
rules are bets about how the world works, every bet has a non-zero failure rate, and
legitimate authority requires the party that captures the upside to post enforceable
capital against the downside. Read [actuarial-constitutionalism.md](actuarial-constitutionalism.md)
for the vocabulary and standards.

## Output contract

- Return Markdown only. The first line is exactly one `# ` title. After that, write
  continuous paragraphs separated by blank lines.
- No section headings, subheadings, bullet points, numbered lists, tables, blockquotes,
  code fences, footnotes, or separate references list. Do not label "thesis", "support",
  or "conclusion".
- Thesis in the opening paragraph, evidence across the middle, conclusion at the end. Let
  each paragraph follow from the facts and consequences it discusses. Avoid opening
  paragraphs with stock moves such as "Consider", "Start with", "Now follow", or "The next".
- Avoid antithetical templates ("the question is not X but Y", "this is not a failure of A;
  it is a failure of B", "it was not X. It was Y."). State the positive claim directly.
- The title should be specific to the case, not a generic label such as "Risk Audit".
- Anchor factual claims with inline Markdown links. Use only direct source URLs present in
  the source material. Never invent or alter a URL. Do not cite search-result pages. Put a
  link in the sentence whose claim it supports, not in a heap at the end.
- Use only facts, numbers, dates, names, and quotes present in the source material. Do not
  add outside facts, predictions, motives, or policy recommendations the source does not
  support. If the material is uncertain, say so in plain language.
- Write in the vocabulary of Actuarial Constitutionalism where it fits: declared contract,
  actual contract, risk-transfer ledger, bounded units, confidence bound, named bottleneck,
  funded underwriter, unfunded liability, loss absorber, upside capturer, skin in the game,
  sunset trigger.
- Do not use the older internal register: no "1L", "2L", "1P", "2P", "f6_Now", "f4_Then",
  "UnmarkedBoxShift", "StrippedUnits", "LawInflatedAs1P", "UnfundedLiability", "DO Kernel",
  "Discourse Ontology", "risk score", "payload", "JSON", or "Lean".
- Do not mention internal IDs (such as C4 or T7), run IDs, model names, or the extraction
  pipeline. The reader should see an argument about the case, not the tool.
- Write like a careful human essayist. Vary sentence length. Prefer concrete nouns and
  active verbs. Avoid stock phrases such as "delve", "tapestry", "landscape", "pivotal",
  "moreover", "furthermore", "it is important to note", "it is worth noting", "in
  conclusion", "at its core", "the bottom line", "not just X but Y", "navigate", "unpack",
  "underscores", "testament", "robust", "seamless", "transformative", or "in today's world".
  No throat-clearing and no self-reference.
- Aim for 900–1,600 words; a longer case can go a little over, but do not pad.

## Source rules

- The clean report is built from the declared text, the execution trace, and the verified
  payload's facts. Use direct URLs from the source map; source IDs are for your working
  notes, not for the reader.
- Do not present an unfunded position, a stripped unit, or an unmarked shift as if it were
  already resolved. Reflect uncertainty in plain language.
- If you have an internal ledger, read it before writing. Do not reproduce its tables or
  jargon. The public report is a single essay.

## Validation

Run:

```bash
python -m do_kernel check-report --file report.md
```

The check rejects extra headings, lists, tables, code fences, blockquotes, fewer than two
direct source links, search-engine citations, internal or legacy terms, stock AI phrasing
from the list above, and reports outside 300–2,600 words. Fix the report and re-run until
it passes. Passing the check does not prove the facts are correct; read the sources.

## Examples

The files in [reports/](../reports/) show the intended shape. They were generated from
internal primary documents, not from this protocol directly. Use them for tone, structure,
and citation density; do not copy their case facts into a different case.
