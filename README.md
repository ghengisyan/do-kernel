# DO Kernel

**Author:** Yan Yan  
**License:** MIT

An implementation of the Discourse Ontology (DO) "1P contract" pipeline described in
the notes in this folder, built to run on real documents and to improve from user
feedback.

The repository is also an Agent Skill. Any agent that supports `SKILL.md` can load
[SKILL.md](SKILL.md) and call the kernel; see [Use as an Agent Skill](#use-as-an-agent-skill).
The companion theory repository is
[Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy).

It has five moving parts:

1. **Ingest** real documents — local text/Markdown/HTML/PDF or URLs, optionally with a
   web-search auto-trace step.
2. **Extract** structured claims, inference steps, and welfare positions with an
   OpenAI-compatible LLM.
3. **Verify** the extracted payload with a Lean 4 kernel (`kernel/ECKernel.lean`), which
   deterministically flags stripped units, unmarked box-shifts, inflated 1P claims,
   unfunded liabilities, and broken claim references.
4. **Write the public report** — turn the internal audit into one clean essay in the
   register of Actuarial Constitutionalism, with inline source links. The raw audit and
   ledger become primary working documents; they are not the final user-facing output.
5. **Feedback loop** — store human corrections in SQLite, inject recent feedback into the
   next extraction, consolidate it into versioned lessons, and score re-extractions against
   human-corrected gold payloads.

The Lean kernel is the formal gate. The LLM extraction stage is explicitly fallible and is
the part that feedback improves. The kernel's rules are not changed automatically by
feedback; changing them is a code change with tests.

## Use as an Agent Skill

The repository root is an [Agent Skills](https://agentskills.io) folder. Point an agent at
this directory (or install the folder as a skill named `do-kernel`) and it can read
[SKILL.md](SKILL.md). The skill tells the host agent how to use the kernel; it is not an
autonomous agent loop. The host agent chooses the sources, decides which commands to run,
and reviews the output.

For agents that load skills from a local skills directory, clone this repository there
under the name `do-kernel`; for example, Claude Code's default location is
`~/.claude/skills/do-kernel`. Other Agent Skills-compatible agents use an equivalent
skills directory.

There are two ways to use it:

- **Kernel pipeline:** invoke ``python -m do_kernel audit`` (or the other CLI commands).
  The built-in pipeline runs its own LLM extraction and public-report writer.
- **Host-orchestrated:** the host agent uses its own model for extraction and writing,
  builds an `AuditPayload`, and calls the deterministic verifier with
  ``python -m do_kernel verify``. The extraction and report rules are in
  [references/EXTRACTION_PROTOCOL.md](references/EXTRACTION_PROTOCOL.md) and
  [references/REPORT_PROTOCOL.md](references/REPORT_PROTOCOL.md).

The kernel can be invoked and chained by whatever agent harness is running; it does not
schedule itself. Both paths use the same Lean verifier.

## Worked examples

- [Who Underwrites the AI Race](<reports/jensen-huang-ai-chip-controls.md>) —
  the clean public version of the Jensen Huang / Dario Amodei case.
- [The Cancelled Listing That Tested Who Underwrites "New Finance"](<reports/jack-ma-ant-ipo.md>) —
  the clean public version of the Jack Ma / Ant Group case, generated from the internal
  primary document after a live DeepSeek extraction over 11 public sources and two rounds
  of reviewed feedback.
- `examples/utility-cost-shift/` — a small offline example with a pre-extracted payload.

The working papers that feed the public versions remain in the project as internal primary
documents: [Kernel Applied to Jensen Case.md](<Kernel Applied to Jensen Case.md>) and
[Kernel Applied to Jack Ma and Ant IPO Case.md](<Kernel Applied to Jack Ma and Ant IPO Case.md>).
They should not be handed to a reader as the final report.

```
declared + trace documents
        │
        ▼
  LLM extraction ◄──────────── feedback memory / versioned lessons / gold examples
        │
        ▼
  Lean 4 ECKernel ──► internal audit + primary document (ledger, payload, report, sources)
        │
        ├──► public report writer ──► user_report.md (one essay, register, inline source links)
        ├──► SQLite (runs, sources, violations, feedback, lesson versions, gold, eval)
        └──► outputs/<run_id>/{payload,report,meta,sources}.json + ledger.md + user_report.md
```

## Requirements

- Python 3.10+ (tested on Python 3.12, Windows).
- Lean 4.37.0 via elan and `lean` on `PATH`. The app can also auto-detect a sibling
  `.lean/elan` toolchain. See [kernel/README.md](kernel/README.md).
- Optional: `lxml` for better HTML extraction and `pypdf` for PDF input. Without `lxml`,
  the HTML parser falls back to stdlib.
- An OpenAI-compatible LLM endpoint for live extraction and public report writing:
  DeepSeek, OpenAI, vLLM, LM Studio, Ollama, etc. The verification path, contract mode,
  report checking, and the host-orchestrated skill path need no API key. The built-in
  extractor and report writer need one.

Install the package (optional; `python -m do_kernel` works from this folder without it):

```powershell
cd do-kernel
python -m pip install -e ".[full]"
```

## Quick start

```powershell
cd do-kernel
python -m do_kernel init
```

Configure a model. Copy `.env.example` to `.env` and fill in one provider. The app reads
`.env` itself, so this works even if your current shell has stale environment variables.
For DeepSeek:

```dotenv
DEEPSEEK_API_KEY=sk-...
# Optional overrides:
# DO_LLM_BASE_URL=https://api.deepseek.com/v1
# DO_LLM_MODEL=deepseek-chat
```

Then run an audit:

```powershell
# Fully automated: fetch the declared document and search for execution traces.
python -m do_kernel audit `
  --declared "https://example.org/declared-document" `
  --auto-trace

# Or give the trace explicitly (files or URLs; repeat --trace).
python -m do_kernel audit `
  --declared "examples\utility-cost-shift\declared.md" `
  --trace "examples\utility-cost-shift\trace.md" `
  --topic "Grain reserve cost shift"
```

Every run stores the internal ledger, payload, report, source metadata, a source copy and
the public report in SQLite, plus files under `outputs/<run_id>/`. With an LLM configured,
`audit` prints the clean public report to stdout; `--internal` prints the internal ledger
and summary instead, and `--quiet` prints only the summary.

### Without an LLM key

The verification path works offline:

```powershell
python -m do_kernel verify --payload "examples\utility-cost-shift\payload.json"

python -m do_kernel audit `
  --payload "examples\utility-cost-shift\payload.json" `
  --declared "examples\utility-cost-shift\declared.md" `
  --trace "examples\utility-cost-shift\trace.md" `
  --internal
```

`--payload` means "I already have extracted claims"; Lean still runs the formal checks.
Use `--internal` when no LLM is configured, since the public report step needs one. This is
also the route for an agent to hand the app a structured extraction.

For a host-orchestrated audit, skip the built-in extractor and use
[references/EXTRACTION_PROTOCOL.md](references/EXTRACTION_PROTOCOL.md) to build the payload,
then `python -m do_kernel verify --payload payload.json`. No API key is required for that
path.

### Other useful commands

```powershell
python -m do_kernel list
python -m do_kernel show --run <run_id>
python -m do_kernel show --run <run_id> --internal
python -m do_kernel report --run <run_id>
python -m do_kernel report --primary "Kernel Applied to Jack Ma and Ant IPO Case.md"
python -m do_kernel check-report --file reports\jack-ma-ant-ipo.md
python -m do_kernel export-csv --out ranked.csv
python -m do_kernel batch --declared-dir .\corpus --auto-trace
python -m do_kernel batch --manifest manifest.json
python -m do_kernel batch --manifest examples\batch-manifest.json   # offline payload demo
python -m do_kernel serve --port 8765
```

`batch --manifest` expects a JSON list (or `{"items": [...]}`) of items such as:

```json
[
  {
    "declared": "https://example.org/policy",
    "traces": ["https://example.org/liability-clause"],
    "topic": "Policy X"
  },
  {
    "declared": "corpus/announcement.md",
    "auto_trace": true,
    "queries": ["Example Corp enforcement action"]
  }
]
```

Relative paths in a manifest resolve relative to the manifest file.

## The public report

The internal audit remains a working document: `ledger.md`, payload, kernel report, source
metadata and source copies. A second LLM stage turns that primary document into the
user-facing report: one title, paragraph prose, inline links, and the vocabulary of
Actuarial Constitutionalism. The register reference is
[references/actuarial-constitutionalism.md](<references/actuarial-constitutionalism.md>);
the writer uses it for terms and standards, never for case facts.

With an LLM configured, a normal `audit` writes `user_report.md` beside the internal
artifacts and prints it to stdout. The report writer is explicitly told to use only the
primary document's facts, keep thesis, support and conclusion in the flow of paragraphs,
avoid section labels and lists, use direct source links inline, and avoid tool jargon and
stock AI phrasing. A validator checks those structural and style rules and retries once when
they fail; remaining warnings go to stderr.

If the host agent writes the public report itself, follow
[references/REPORT_PROTOCOL.md](references/REPORT_PROTOCOL.md) and run
`python -m do_kernel check-report --file report.md`. The validator checks the title and
paragraph contract, direct source links, internal jargon, and the main stock AI phrasing
patterns.

```powershell
python -m do_kernel report --run <run_id>
python -m do_kernel report --primary "Kernel Applied to Jack Ma and Ant IPO Case.md"
python -m do_kernel report --primary "Kernel Applied to Jack Ma and Ant IPO Case.md" `
  --run <run_id> --out reports\jack-ma-ant-ipo.md
python -m do_kernel show --run <run_id> --internal
```

`show` defaults to the public report; `--internal` opens the audit ledger. The two worked
examples were produced this way: the Jensen and Jack Ma/Ant files in this folder are the
internal primary documents, and the clean user versions are
[Who Underwrites the AI Race](<reports/jensen-huang-ai-chip-controls.md>) and
[The Cancelled Listing That Tested Who Underwrites "New Finance"](<reports/jack-ma-ant-ipo.md>).

## What the Lean kernel checks

The kernel is in `kernel/ECKernel.lean`; the full CLI/JSON contract is documented in
`kernel/README.md`. It is self-contained Lean (only `import Lean`, no Mathlib) and can be
run directly:

```powershell
lean --run kernel/ECKernel.lean audit kernel/samples/violating.json
lean --run kernel/ECKernel.lean audit kernel/samples/clean.json
lean --run kernel/ECKernel.lean contract kernel/samples/contract_valid.json
```

The report contains:

- `StrippedUnits` — a claim has no units, or a blank unit.
- `LawInflatedAs1P` — a claim tagged `OneWorld`/`Pattern` claims confidence >= 100.
- `UnmarkedBoxShift` — a non-explicit-weave step crosses quadrants.
- `UnfundedLiability` — a welfare position has an empty upside capturer or loss
  absorber, has no funded underwriter, or separates upside capture from loss absorption.
- `BrokenReference` — a step points at a claim id that does not exist.

`riskScore = unfunded*3 + boxShift*2 + stripped + lawInflated + brokenReference`.
Any violation routes to `f6_Now`; no violations routes to `f4_Then`.

The build also includes the five-condition `SocialContract` / `Valid1PContract` gate from
`Kernel Part 3.md` (`python -m do_kernel contract --contract <file>`), and the f(0–7)
state-machine transition guards and proofs from the notes.

### Deliberate fixes and additions versus the prose notes

The notes contain several prototype inconsistencies. The implementation makes these
choices explicit:

- `validClaims` counts claims with neither `StrippedUnits` nor `LawInflatedAs1P`; a claim
  appearing in both is still counted once.
- `BrokenReference` was added so dangling step references are not silently ignored.
- `StrippedUnits` also catches blank entries inside `units`.
- `UnfundedLiability` also catches empty party fields and reports its reasons.
- `LawInflatedAs1P` and `BrokenReference` are counted and weighted explicitly.
- Reports use an explicit, stable JSON shape rather than relying on derived `ToJson`.
- The JSON kernel output is **not** a natural-language judgment; it is a check of the
  extracted structure. Extraction quality is where feedback and evaluation matter.

## Real-world ingestion

`--declared` and `--trace` accept:

- local `.txt`, `.md`, `.html`, `.htm`, `.pdf` files;
- `http://` / `https://` URLs — HTML is converted to text, PDFs are extracted with
  `pypdf` if available.

`--auto-trace` asks the LLM for search queries, searches the web, and fetches the top
results:

- With `TAVILY_API_KEY` set, uses the Tavily API (recommended for reliability).
- Without a key, uses a keyless Seznam fallback. Bing RSS is still available with
  `DO_SEARCH_PROVIDER=bing`, but in live testing its results matched only the first query
  word, so Seznam is the default.
- The fetched sources and search log are stored per run.

Use `--declared-only` when you deliberately want to audit a single text without an
execution trace. Use repeated `--query "..."` values to supply your own search queries
instead of asking the LLM to generate them. The default `--auto-trace` pipeline refuses
to fall back silently to a declared-only audit when no trace is obtained.

Real web use has normal limits: paywalls, JavaScript-only pages, scanned PDFs, rate
limits, and search-index drift. Always supply or check execution-trace documents when
the audit has real consequences. The kernel cannot make an extraction true; it checks the
accounting of the claims the extractor proposed.

## Feedback and self-improvement

Feedback is stored per run against a target:

```powershell
python -m do_kernel feedback add `
  --run <run_id> `
  --target claim:C2 `
  --verdict mislabel `
  --note "The speaker is quoting an opponent here; do not tag it as their own 1L claim."
```

Verdicts: `confirm`, `false_positive`, `false_negative`, `mislabel`, `note`, `correction`.

How it improves the next run:

1. **Immediate feedback injection.** Any feedback not yet folded into a lesson version is
   included in the next extraction's system prompt as recent human feedback. This requires
   no retraining and no extra step.
2. **Consolidated lessons.** `python -m do_kernel learn` turns feedback into a small set of
   reusable rules (using the configured LLM, or a deterministic fallback with `--no-llm`).
   It stores a new version and marks the covered feedback as learned. Lesson provenance
   points back to feedback IDs.
   Add `--learn` to `feedback add` to do this immediately after recording the correction.
3. **Versioned and reversible.** `python -m do_kernel lessons list` shows the active
   version and history; `python -m do_kernel lessons rollback` restores the previous
   version.
4. **Gold examples.** If you submit a full corrected payload with
   `--corrected-payload file.json`, it is stored as a gold example. `python -m do_kernel eval`
   re-runs extraction on gold-linked sources and scores predictions against the gold
   payload (claim/position/step F1, label accuracy, unit similarity, funded/underwriter
   accuracy). The score is a regression check, not a held-out generalization estimate.
5. **Web review desk.** `python -m do_kernel serve` exposes a local dashboard at
   `http://127.0.0.1:8765` for browsing runs, recording feedback, and consolidating
   lessons.

This is feedback-driven learning at the **extraction/prompt layer** — retrieval of prior
corrections and versioned lessons. It does not fine-tune model weights, and it never lets
feedback silently edit the formal kernel. The LLM provider receives source excerpts and
feedback notes in prompts, so do not use a cloud provider for material you cannot send to
it.

## Data model and artifacts

Default paths are under this folder:

- SQLite database: `var/do_kernel.sqlite3`
- Run artifacts: `outputs/<run_id>/payload.json`, `report.json`, `meta.json`,
  `sources.json`, `ledger.md`, `user_report.md`
- Batch report: `outputs/batches/batch-<batch_id>.json`
- CSV ranking: `ec_ranked_audits.csv` (override with `--csv`/`--out`)

Tables: `runs`, `sources`, `violations`, `feedback`, `lesson_versions`, `gold_examples`,
`eval_results`. Source text is stored alongside run metadata so gold examples can be
re-evaluated. API keys are not stored in the database; they come from the environment or
`.env`.

## Tests

```powershell
cd do-kernel
python -m unittest discover -s tests -v
```

The suite covers schema normalization, HTML/text ingestion, evidence-quote checking, the
Lean bridge, storage/feedback/lesson versioning and rollback, evaluation metrics, the
HTTP LLM client (including JSON-mode fallback), public-report validation, and end-to-end
pipeline runs with a scripted LLM.

The Lean kernel has its own 48-assertion acceptance script:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "kernel\tests\verify.ps1"
```

## Layout

```
do-kernel/
├── SKILL.md              Agent Skill entry point
├── do_kernel/            Python package (CLI, pipeline, storage, learning, web)
├── kernel/               self-contained Lean 4 verifier + samples + contract gate
├── examples/             synthetic quick-start example and the worked Ant run snapshot
├── reports/              clean, single-essay public reports
├── references/           register, extraction, and report protocol references
├── tests/                standard-library unittest suite and fixtures
├── LICENSE               MIT
├── .env.example          provider configuration template
└── README.md
```

## License

MIT © 2026 Yan Yan. See [LICENSE](LICENSE).

## Known limits

- The extraction quality depends on the configured model; the Lean kernel only formally
  checks the extracted structure.
- The public report is LLM-written prose. Validation catches structural and style
  violations, not every factual or tonal problem; read it before publishing. The primary
  documents remain the audit of record.
- The search fallback is best-effort. For repeatable evidence retrieval, use explicit trace
  documents/URLs or a Tavily key.
- `eval` uses feedback-derived gold examples; treat it as a regression check, not a
  scientific holdout.
- There is no multi-user authentication on the local dashboard. Bind it to localhost.
- The f(0–7) state machine is formally present in Lean but the CLI currently routes to
  `f4_Then`/`f6_Now` as in the prototype.
- The three longitudinal De-Yi differentials from the notes (functional substitution,
  nesting/inversion over time, and the upward-accountability trace) are only partly
  represented by the current `positions` fields; `positions` capture declared promise vs.
  actual mechanism, upside capturer, loss absorber, and funded-underwriter status.
  Functional-substitution and nesting claims need domain-specific longitudinal data that
  the current schema and prompts do not yet collect.
- The five-condition `SocialContract` validator is implemented, but automatically drafting
  a repaired passing contract from a failed audit is not part of the pipeline yet.
