# Extraction protocol for host-orchestrated audits

Use this file when the host agent is building an `AuditPayload` itself, rather than calling
`python -m do_kernel audit`. The built-in extractor follows the same rubric in
`do_kernel/prompts.py::EXTRACTION_SYSTEM`. The schema is documented in
[kernel/README.md](../kernel/README.md).

The core payload covers the declared text and the risk-transfer trace. The philosophy has
three further lenses — the macro-organism / holarchy, the De-Yi loop, and the coordination
ledger — which are carried by an **optional `coordination` object** on the same payload.
That second pass has its own protocol: [COORDINATION_PROTOCOL.md](COORDINATION_PROTOCOL.md)
and schema [COORDINATION_SCHEMA.md](COORDINATION_SCHEMA.md). Run it when you want a full
brief-driven report; the core payload remains valid without it.

## Inputs

- **Declared text**: the speech, policy, charter, guideline, announcement, or contract
  making claims about how the world works or how people should be governed.
- **Execution trace**: filings, rate schedules, contracts, enforcement records, financial
  disclosures, audits, or empirical outcomes that show what actually happened.
- **Source map**: label the declared source `D` and traces `T1`, `T2`, ... and keep a
  mapping from each label to its URL or file. The final report should link to direct
  sources, not to these labels.

## Output

Return one JSON object matching the `AuditPayload` schema. Additional evidence fields are
kept by the Python model and ignored by the Lean kernel, so include them when possible:

```json
{
  "topic": "short topic title",
  "claims": [
    {
      "id": "C1",
      "actor": "speaker, institution, or faction",
      "text": "concise paraphrase of the claim",
      "world": "OneWorld | TwoWorlds",
      "posture": "Law | Pattern",
      "confidence": 70,
      "units": ["concrete resource, metric, boundary, time window, or stakeholder"],
      "sourceId": "D or T1 ...",
      "quote": "short verbatim supporting quote from that source",
      "quoteTranslation": "short English translation if quote is not English"
    }
  ],
  "steps": [
    {
      "premiseId": "C1",
      "conclusionId": "C2",
      "connective": "therefore | means | proves | demands | implies",
      "isExplicitWeave": false
    }
  ],
  "positions": [
    {
      "positionName": "specific affected position, e.g. household ratepayer",
      "declaredPromise": "what the declared rhetoric promises this position",
      "actual1PMechanism": "what the execution trace shows actually happens",
      "upsideCapturer": "who captures the margin, rent, authority, or upside",
      "lossAbsorber": "who absorbs the loss, cost, or tail risk",
      "hasFundedUnderwriter": false,
      "sourceId": "D or T1 ...",
      "quote": "short supporting quote",
      "quoteTranslation": "short English translation if quote is not English"
    }
  ]
}
```

`sourceId`, `quote`, and `quoteTranslation` are evidence fields. The Lean kernel ignores
them; the Python CLI preserves them for the ledger and evidence checks.

## Discourse Ontology rubric

- `world = OneWorld` when the claim stays within the observable, historical world.
  `world = TwoWorlds` when it invokes a hidden ground, creator, cosmic order, timeless
  form, essence, sacred authority, or another non-observable anchor.
- `posture = Law` when the claim asserts exceptionless necessity, 100% certainty,
  "proven", "inevitable", "objective fact", or an absolute rule.
  `posture = Pattern` when the claim is revisable, confidence-graded, empirical,
  pragmatic, or exploratory.
- Do not relabel a claim to avoid a violation. Tag what the text actually claims, and set
  confidence to the confidence the text projects.

## Extraction rules

1. **Audit the text, not your assessment of its truth.** Claims are about what the text
   authorizes or asserts. Use the actor's own voice.
2. **Units must be concrete.** Every claim must name its concrete units: population,
   resource, metric, time window, or stakeholder. If the source uses unitless abstractions
   or strips away the people/resources/time window it is counting, leave `units` empty.
   The kernel will flag `StrippedUnits`. Do not invent units.
3. **Steps are inferential links.** Capture actual inference steps from premise to
   conclusion. Mark `isExplicitWeave` true only when the text explicitly declares a
   cross-regime translation or heuristic bridge (for example, "this is only a working
   model"). An unmarked "therefore", "means", or "proves" is not an explicit weave. A step
   must be an inference made by one speaker or author inside the audited argument. Do not
   create a step merely because one source chronologically follows another, or because an
   official trace reports the consequence of an earlier action.
4. **Positions compare promise with outcome.** For each affected position, compare the
   declared promise with the execution trace. Name the upside capturer and the loss
   absorber. If nobody has posted binding liability, set `hasFundedUnderwriter` to false.
   If a field is unknown, leave it blank; the kernel will flag an unfunded position.
5. **Use only supplied sources.** Use source labels from the source map and add a short
   verbatim quote when available. Never cite a source label that is not in the map and do
   not invent facts outside the sources. Keep quotes contiguous and verbatim.
6. **Shape.** Include at least one claim and at least one position. Prefer 3–10 claims and
   2–6 positions; avoid duplicate claims. Steps should connect only existing claim IDs.
7. **Precision.** Prefer concrete actors, numbers, dates, contract terms, and named
   enforcement mechanisms. Keep quotes to one sentence or a fragment.
8. **Language.** Write all fields in English except the verbatim `quote`. When a quote is
   not in English, provide a short English `quoteTranslation`; do not replace the verbatim
   quote with a translation.

## After extraction

Write the payload to a file and run the core audit:

```bash
python -m do_kernel verify --payload payload.json
```

The report lists violations in claim, step, and position order. Fix genuine extraction
errors and re-run. Do not remove a violation by hiding what the text actually says. The
Lean kernel checks structure, not the truth of the sources. Quote fidelity and source
selection remain your responsibility.

## Optional coordination pass

The coordination layer adds what the core positions do not model: which levels of
coordination exist and what they provide; which contradictions cannot be resolved at the
level where they arise and who closes them; what was promised, redeemed, or defaulted;
and whether the coordinating centre is functional, upwardly accountable, nesting, and
calibrated. It is extracted by a **second pass** over the same source packet and core
claims, following [COORDINATION_PROTOCOL.md](COORDINATION_PROTOCOL.md).

Attach the result as the top-level `coordination` key beside `topic`, `claims`, `steps`,
and `positions`. The core extraction rules above are unchanged. When you add the second
pass:

1. **Keep the layers consistent.** Every `claimIds` entry, holon id, and source label in
   `coordination` must resolve to the core payload and source map. Do not leave two
   contradictory accounts in one payload: if a core position names the state as the
   "loss absorber" while the coordination layer identifies it as the buyer of last resort,
   fix the core position (or explain the role difference) rather than shipping both.
2. **Use the honesty rules.** `Unknown` is a first-class outcome; do not turn Unknown into
   failure; do not infer default from `Issued`/`Unknown`; do not assign a buyer, residual
   bearer, or self-audit the record does not name; do not claim a bond or mechanism exists
   without evidence; do not treat a price, valuation, margin, or fee as coordination
   surplus or redemption.
3. **Test the buyer too.** De-Yi assessments should cover the buyer of last resort and any
   actor the report treats as legitimate, not only the actor being criticized.
4. **Record coverage gaps.** Put missing counterfactuals, absent contracts, and missing
   sources in the fields the schema provides (`Unknown`, `""`, empty `evidenceRefs`, and
   `notes`); do not invent entries or add non-schema keys.

Then run the coordination audit and build the brief:

```bash
python -m do_kernel coord --payload payload.json
```

See [COORDINATION_SCHEMA.md](COORDINATION_SCHEMA.md) for the command and checks, and
[REPORT_PROTOCOL.md](REPORT_PROTOCOL.md) for how the coordination report and core audit
become the report brief. The staged commands and their rollout status are tracked in
[README.md](../README.md). If `coord` is not yet present in your checkout, use the schema
and protocol directly and build the brief with
`do_kernel.report_brief.build_report_brief`.
