# DO Kernel + EC Kernel

**Authors:** Yan Yan (DO Kernel) · EC Kernel byline: Lin Suwen / 林素问  
**License:** MIT

> **Status: ALPHA (research prototype).** DO Kernel 0.1.0; EC Kernel 0.2.0 (schema 0.2); one
> repository (package version 0.2.0). The kernels check structure, not truth; they assign no
> legitimacy score and no De score. Interfaces, schemas and the distribution pipeline may
> change without notice. See [STATUS.md](STATUS.md) for what alpha means and the informal
> beta exit criteria. The `ec/` automation pipeline is an even earlier agent-in-the-loop
> alpha.

## One repository, two kernels

| | DO Kernel | EC Kernel |
|---|---|---|
| Object | discourse contract: claims, promises, risk transfer, funding, buyer of last resort | nested asynchronous f-cycles across levels, selection, stability gradient, core–periphery, De-Yi, macrosystemic consensus |
| Lean | `kernel/ECKernel.lean` and `kernel/suite/` | `kernel/ec/` — Lean 4 core for the nested asynchronous f-cycle and pin-mu selection |
| Python | `do_kernel/` | `ec_kernel/` — schema validation, evidence/gaps, brief/ledger, and differential oracle |
| Public voice | Kairos Vale (DO reports / EC Commentary) | Lin Suwen / 林素问 (*The Plain Questions — EC Kernel Essays*) |
| Docs | this README, `SKILL.md`, `references/` | [`docs/ec/README.md`](docs/ec/README.md), `references/ec/` |
| Tests | `tests/` | `ec_tests/` |
| Case dossiers | `reports/cases/` | `reports/ec-cases/` |

**Two frameworks, one source.** The DO Kernel is the **1P contract compiler**: declared
rhetoric versus execution traces, forced through Lean into a welfare/risk ledger (stripped
units, unmarked quadrant shifts, unfunded liabilities, the funded underwriter, the sunset
trigger). The EC Kernel is the **coordination-cycle compiler**: nested asynchronous f-cycles,
the selector and criterion, the stability gradient, the core–periphery map, the buyer of last
resort and the residual, and the macrosystemic because-field as union or truncation. Both
are translations of the original Laozi worldview into contemporary institutions; see
[`CORPUS.md`](CORPUS.md) and the DO design notes `What to use DO kernel for.md`,
`Kernel Sample version 2.md`, `kernel code part 2.md`, and `Kernel Part 3.md`. The EC
counterpart to those design notes is [`What to use EC Kernel for.md`](<What to use EC Kernel for.md>). The Lean core
currently checks `nested_loop` and `pin_mu`; the Python oracle covers the remaining EC modules
and the gap register.

**Required order for an EC essay:** research packet → payload → **Lean EC kernel passes** →
approved brief → fresh staff writer (`writer-note.md`, then `essay.md` + `thread.md`) →
`scripts/writing_checks.py` → independent AI critic + fact-check → sensitive-claims/legal-risk
flags recorded → publish only on explicit instruction. This is an AI-run operation: there is
no separate human legal/editorial reviewer. **No essay is drafted before the Lean kernel
passes and the brief is approved.**

**Staff writers are repository-resident.** [`writers/staff.json`](writers/staff.json) is the
machine-readable roster; `writers/lin-suwen.md`, `writers/kairos-vale.md`, and
`writers/yan-yan.md` are the voice guides; [`writers/sanity-checks.md`](writers/sanity-checks.md)
is the gate that blocks context-window leakage, framework jargon in public prose, and
thesis-less writing. The writer receives only the approved brief, the approved source packet,
their writer guide, and the gate. No research chat, payload, prior essays, or other cases.

**Where this sits in the corpus.** The conceptual order is **the Laozi book → the ontology /
philosophy module → the kernels**. The companion
[Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy) starts with
[`Author's Preface ReadFirst.md`](https://github.com/ghengisyan/laozi-inspired-philosophy/blob/main/Author%27s%20Preface%20ReadFirst.md)
and the Laozi Silkscroll reading; the kernels are tools made from that seed, not the source of
the philosophy. See [`CORPUS.md`](CORPUS.md) for the local paths and the consequences for the
writing gate. The public essays use plain English and do not borrow the corpus as authority.

The pre-Lean Chen Jining essay and thread are archived under
[`reports/ec-cases/chen-jining/draft-pre-lean/`](reports/ec-cases/chen-jining/draft-pre-lean/)
and **must not be published**. The first Lean-first attempt (v1) was rejected by the user as a
fact-dossier brief and a summary-like essay with AI writing ticks; it is archived under
[`reports/ec-cases/chen-jining/draft-superseded-v1/`](reports/ec-cases/chen-jining/draft-superseded-v1/)
and is not current. The merge history and source commits are recorded in
[`MERGE-NOTE.md`](MERGE-NOTE.md).

---

## DO Kernel

An implementation of the Discourse Ontology (DO) "1P contract" pipeline described in
the notes in this folder, built to run on real documents and to improve from user
feedback.

The repository is also an Agent Skill. Any agent that supports `SKILL.md` can load
[SKILL.md](SKILL.md) and call the kernel; see [Use as an Agent Skill](#use-as-an-agent-skill).
The companion theory repository is
[Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy).
The theory repository also hosts the generated
[Story Scopes](https://github.com/ghengisyan/laozi-inspired-philosophy/blob/main/Story%20Scopes.md)
index: the scale, philosophy references and kernel proposals for each public case dossier.

It has six pipeline stages and a pilot **kernel suite**:

1. **Ingest** real documents — local text/Markdown/HTML/PDF or URLs, optionally with a
   web-search auto-trace step.
2. **Extract** structured claims, inference steps, and welfare positions with an
   OpenAI-compatible LLM. An optional **coordination pass** adds the philosophy's other
   three lenses: the holon map, contradictions and the buyer of last resort, the
   promise/redemption ledger, and the De-Yi tests.
3. **Verify** the extracted payload with a Lean 4 kernel (`kernel/ECKernel.lean`): the core
   audit flags stripped units, unmarked box-shifts, inflated 1P claims, unfunded
   liabilities, and broken claim references; a separate coordination audit checks the
   optional layer's structure and references without assigning a legitimacy score.
4. **Build a report brief** — deterministically assemble the source map, holon map,
   contradictions and buyer of last resort, promise ledger, De-Yi assessments, core
   positions/findings, and explicit Unknowns. The brief is the internal analysis the writer
   renders.
5. **Write the public report from the brief** — one clean essay in plain prose with inline
   source links, grounded in the philosophy brief and carrying the coordination problem,
   the tests, the promise trace, the role distinctions, and the limits. Actuarial
   Constitutionalism supplies the public vocabulary for the repair. The raw audit and
   ledger are working documents; they are not the final user-facing output.
6. **Feedback loop** — store human corrections in SQLite, inject recent feedback into the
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
  builds an `AuditPayload`, and calls the deterministic audits with
  ``python -m do_kernel verify`` and (when the optional coordination layer is present)
  ``python -m do_kernel coord`` or ``python -m do_kernel suite``. The protocols are
  [references/EXTRACTION_PROTOCOL.md](references/EXTRACTION_PROTOCOL.md),
  [references/COORDINATION_PROTOCOL.md](references/COORDINATION_PROTOCOL.md) (schema:
  [references/COORDINATION_SCHEMA.md](references/COORDINATION_SCHEMA.md)),
  [references/KERNEL_SUITE.md](references/KERNEL_SUITE.md) (modular kernel suite),
  [references/REPORT_PROTOCOL.md](references/REPORT_PROTOCOL.md),
  [references/PHILOSOPHY_BRIEF.md](references/PHILOSOPHY_BRIEF.md), and the editorial gates
  in [references/REPORT_RUBRIC.md](references/REPORT_RUBRIC.md).

The kernel can be invoked and chained by whatever agent harness is running; it does not
schedule itself. Both paths use the same Lean verifier.

**EC workflow skills.** The repository also ships repo-resident agent skills for the EC
pipeline under `skills/`: `ec-research` (research packet), `ec-kernel` (Lean + Python
verification and brief), `staff-writer` (fresh-context writer step and gate), and `ec-publish`
(post-gate publication only). See [`writers/README.md`](writers/README.md) for the writer
protocol and [`reports/ec-cases/README.md`](reports/ec-cases/README.md) for the case layout.

## Kernel suite (pilot)

A single kernel should not be asked to compute the whole ethical field. The pilot kernel
suite splits the former coordination layer into four independently runnable kernels —
`holon`, `promise`, `contradiction`/buyer of last resort, and `deyi` — each with a declared
question, normative premises, output schema, and **known gaps** that future scholars can
work on. The legacy `coord` command and `coordination` object remain for compatibility;
they are an aggregate convenience, not the future home of new ethical questions.

- `kernel/suite/manifest.json` — the kernel registry and gap declarations.
- `kernel/suite/{holon,promise,contradiction,deyi}.lean` — self-contained Lean kernels.
- `kernel/suite/schemas/` — manifest, kernel-result, and gap-register JSON Schemas.
- [references/KERNEL_SUITE.md](references/KERNEL_SUITE.md) — architecture, schemas,
  composition rules, and how to add or replace a kernel.

The suite does not produce a composite verdict, legitimacy score, or De score. It produces
per-kernel results, per-kernel briefs, and a **gap register**: 22 static manifest gaps plus
case-specific Unknown De-Yi tests. Built-in case pilots are under
`reports/cases/ant/suite/`, `reports/cases/jensen/suite/`,
`reports/cases/japan-fiscal-gamble/suite/`, and
`reports/cases/liang-safety-contract/suite/`; all three current public reports remain the
two-kernel baseline while the multi-brief synthesis is developed.

```powershell
python -m do_kernel suite --list
python -m do_kernel suite --payload reports\cases\ant\payload_full.json --all `
  --out-dir reports\cases\ant\suite
python -m do_kernel suite --payload reports\cases\jensen\payload_full.json --kernel contradiction
```

## Worked examples

The three current reports render approved briefs built from verified payloads and their
case dossiers:

- [The 80% and the 98%: Ant's Promise and the State That Closed the Contradiction](<reports/jack-ma-ant-ipo.md>) —
  Jack Ma's Bund Summit speech, the suspended Ant Group IPO and China's 2020–2023
  platform-finance rectification. The state is the buyer of last resort, not the insurer
  or loss bearer; the ledger distinguishes returned principal from unredeemed listing gain,
  and the open questions are stated as Unknown.
- [The Missing Buyer of Last Resort: AI's Tail Risk and the State That Only Makes Rules](<reports/jensen-huang-ai-chip-controls.md>) —
  Jensen Huang, Dario Amodei, export controls and the AI buildout. The report finds no
  named buyer for the tail-risk contradiction, separates buyer, loss absorber, residual
  bearer and funded underwriter, and reads the buildout as a new organ whose feedback loop
  is incomplete.
- [Guns, Butter, and the Bill: Japan's Tax Cut and the Missing Buyer](<reports/japan-fiscal-gamble.md>) —
  Japan's December 2026 food tax cut, FX-reserve transfer, BOJ rate decision and reported
  rearmament. The Cabinet buys the current relief; the BOJ is not the buyer; the record
  names no buyer or funding rule for the post-2029 residual.

A separate **scale test** applies the same framework at the scale of one life:
[Who Buys the Ride Home? Jacky Liang, Stop Asian Hate, and the Safety Contract](<reports/jacky-liang-ride-home.md>) —
the city/state buys patrols and the Guard, the DA/court buys a trial, the Stop Asian Hate
reaction buys recognition, and the family carries the residual; the record names no buyer for
the whole. The dossier is [reports/cases/liang-safety-contract/](reports/cases/liang-safety-contract/)
and the comparison with Japan is in its
[scale note](reports/cases/liang-safety-contract/scale-note.md). This is a field test, not a
replacement for the three current reports.

Each report is built from `reports/cases/<slug>/payload_full.json`, `sources.json` and an
approved `brief.md`; the case directories hold the verification output, coordination audit,
notes, and limits. The Jensen dossier is a structured reconstruction rather than a canonical
source audit and the report says so; the Japan dossier is source-grounded and records its
own limits. Reviewers apply
[references/REPORT_RUBRIC.md](references/REPORT_RUBRIC.md); `check-report` is necessary but
not sufficient. See [reports/README.md](reports/README.md) for provenance, commands, and
the archived v0 reports under [reports/archive/v0/](reports/archive/v0/), which fail the new
rubric and the new deterministic checks.

- `examples/utility-cost-shift/` — a small offline example with a pre-extracted payload.
- `reports/cases/` — case dossiers and approved report briefs.

The historical working papers remain in the project as internal primary material:
[Kernel Applied to Jensen Case.md](<Kernel Applied to Jensen Case.md>) and
[Kernel Applied to Jack Ma and Ant IPO Case.md](<Kernel Applied to Jack Ma and Ant IPO Case.md>).
The Jensen memo predates the new report and is not a canonical audit; the current reports,
not those papers, are the versions for readers.

```
declared + trace documents
        │
        ▼
  LLM extraction ◄──────────── feedback memory / versioned lessons / gold examples
        │
        ├── core payload (claims, steps, positions)
        └── optional coordination pass (holons, contradictions/BoLR, promises, De-Yi tests)
        │
        ▼
  Lean 4 ECKernel ──► core audit + coordination audit (ledger, payload, reports, sources)
        │
        ├──► report brief (deterministic: source map, holons, contradictions, promises, tests, Unknowns)
        ├──► public report writer ──► user_report.md (one essay from the brief, inline source links)
        ├──► check-report ──► critic applies REPORT_RUBRIC.md
        ├──► SQLite (runs, sources, violations, feedback, lesson versions, gold, eval)
        └──► outputs/<run_id>/{payload,report,meta,sources}.json + ledger.md + user_report.md
             reports/cases/<slug>/{payload_full,verify_result,coord_result,sources,brief}.json/md
```

## EC story scopes and distribution (alpha)

Each public case can carry a `story-scope.json` beside its payload. The scope records the
scale the case tests, the kernels it exercises, the new axis it opens, the philosophy texts
it draws on, and the kernel additions/updates/tests it proposes. The index is generated into
the companion theory repository:

```powershell
python -m do_kernel story-scope --cases-dir reports\cases `
  --philosophy-repo "..\Laozi Inspired Philosophy" `
  --out reports\story-scopes.json `
  --markdown "..\Laozi Inspired Philosophy\Story Scopes.md"
```

The generated [Story Scopes](https://github.com/ghengisyan/laozi-inspired-philosophy/blob/main/Story%20Scopes.md)
index is the bridge from cases back to the philosophy corpus: it makes the kernel proposals
of each case reviewable on their own and lets later cases build on earlier ones.

The `ec/` directory is the **alpha, agent-in-the-loop** research-to-publication pipeline:
four-lens research (DeepSeek native search, Google AI Overview, QQ/元宝 + WeChat, Grok/X), a
factual attention brief, a queue/watchlist, a CUA publishing adapter (native X/Threads,
X threads, Substack draft), growth/low-broadcast dials, and a GitHub sync mechanism. See
[ec/README.md](ec/README.md) and [ec/GROWTH.md](ec/GROWTH.md). Research, kernel briefs,
and criticism are AI-run with independent-critic review; the current alpha adapters still
leave the final publish action manual. The repository status is **alpha**; see
[STATUS.md](STATUS.md).

## Requirements

- Python 3.10+ (tested on Python 3.12, Windows).
- Lean 4.37.0 via elan and `lean` on `PATH`. The app can also auto-detect a sibling
  `.lean/elan` toolchain. See [kernel/README.md](kernel/README.md). The EC Lean core under
  `kernel/ec/` uses the same toolchain.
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
python -m do_kernel coord --payload payload_full.json --output coord_result.json
python -m do_kernel suite --list
python -m do_kernel suite --payload reports\cases\ant\payload_full.json --all --out-dir reports\cases\ant\suite
python -m do_kernel suite --payload reports\cases\jensen\payload_full.json --kernel contradiction
python -m do_kernel brief --payload payload_full.json --sources sources.json --out reports\cases\<slug>\brief.md
python -m do_kernel report --brief reports\cases\<slug>\brief.md --out report.md
python -m do_kernel report --run <run_id>
python -m do_kernel report --primary "Kernel Applied to Jack Ma and Ant IPO Case.md"
python -m do_kernel check-report --file reports\jack-ma-ant-ipo.md
python -m do_kernel export-csv --out ranked.csv
python -m do_kernel batch --declared-dir .\corpus --auto-trace
python -m do_kernel batch --manifest manifest.json
python -m do_kernel batch --manifest examples\batch-manifest.json   # offline payload demo
python -m do_kernel serve --port 8765
```

`brief` and `report --brief` are now wired alongside `verify` and `coord`; the Python entry
points `do_kernel.report_brief.build_report_brief` and
`do_kernel.reporting.generate_public_report_from_brief` remain available for host
orchestration. The staged process is documented in
[references/REPORT_PROTOCOL.md](references/REPORT_PROTOCOL.md). `report --primary` and
`report --run` remain the legacy path for old working papers and stored runs.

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

## The coordination layer and the report brief

The core audit answers the discourse and risk-transfer questions (declared promise,
actual mechanism, upside capturer, loss absorber, funded-underwriter status). The optional
`coordination` object adds the philosophy's other three lenses:

- **holons** — which levels of coordination exist, what each provides that its constituents
  cannot, and how they nest;
- **contradictions and the buyer of last resort** — the conflict between legitimate claims,
  the level where it arises, the entity that closes it, its performance, and its self-audit;
- **promises and De-Yi tests** — what was promised, redeemed, or defaulted; and whether the
  coordinating centre is functional, upwardly accountable, nesting, and calibrated
  (functional substitution with a removal counterfactual, upward accountability, nesting,
  optional subsidiarity/calcification).

The shape is in [references/COORDINATION_SCHEMA.md](references/COORDINATION_SCHEMA.md);
the extraction and honesty rules are in
[references/COORDINATION_PROTOCOL.md](references/COORDINATION_PROTOCOL.md); the framework
questions are in [references/PHILOSOPHY_BRIEF.md](references/PHILOSOPHY_BRIEF.md).

```powershell
python -m do_kernel verify --payload payload_full.json
python -m do_kernel coord --payload payload_full.json --output coord_result.json
```

`coord` checks the coordination layer with Lean and reports structural findings: holon
references and cycles, unassigned buyers of last resort, unsupported performance, status
or De-Yi verdicts, missing promise terms, and inconsistent failure modes. It does not
assign a legitimacy score or decide whether the levels are the "true" ones. The kernel
checks structure, not truth.

The **report brief** is the bridge between the audit and the essay. It is assembled
deterministically by `do_kernel.report_brief.build_report_brief` (no LLM, no clock) from
the payload, the core audit, the coordination audit, and the source map. It contains:
topic and observation date; source map; holon map; contradictions and buyer of last resort
(resolution, performance, self-audit, Unknown); promise ledger (issuer, beneficiary, basis,
horizon, status, shortfall, residual bearer, buyer); De-Yi assessments (outcomes, bases,
counterfactuals, indicators, evidence); core positions and findings; an explicit Unknowns
and limits section; and writer cautions. Headings, tables, and IDs are fine in the brief
because it is internal; the public report must not reproduce them. Store a case brief at
`reports/cases/<slug>/brief.md` (a short copy may live at
`outputs/<run_id>/report_brief.md`).

## The public report

The public report renders the brief, not the raw ledger. The writer receives the approved
brief, [references/PHILOSOPHY_BRIEF.md](references/PHILOSOPHY_BRIEF.md), and the
Actuarial Constitutionalism register
([references/actuarial-constitutionalism.md](<references/actuarial-constitutionalism.md>)).
The register supplies the public vocabulary for the repair; it is not the whole theory and
not a source for case facts.

The essay should make the coordination problem, the holon-level story, the
promise/redemption trace, the De-Yi tests (or their explicit Unknowns), and the buyer of
last resort legible in plain language. It distinguishes the buyer from the loss absorber,
residual bearer, and funded underwriter; applies the tests to the actor treated as
legitimate (state, regulator, buyer) as well as the "villain"; keeps Unknown as Unknown;
does not invent a bond or mechanism; states its limits and falsifiers; and does not use
internal IDs or turn into a framework glossary. The format contract is unchanged: one
title, continuous paragraphs, inline direct links, thesis/support/conclusion in the flow,
no headings/lists/tables, no tool jargon, no stock AI phrasing, 900–1,600 words for a
simple case and up to about 1,900 for a complex one.

```powershell
python -m do_kernel brief --payload payload_full.json --sources sources.json `
  --core-report verify_result.json --coord-report coord_result.json `
  --out reports\cases\<slug>\brief.md
python -m do_kernel report --brief reports\cases\<slug>\brief.md --out report.md
python -m do_kernel check-report --file report.md
```

If the host agent writes the report itself, follow
[references/REPORT_PROTOCOL.md](references/REPORT_PROTOCOL.md) and run `check-report`. The
deterministic check covers the format contract, direct links, internal and legacy terms
(including coordination IDs such as H0, X0, P0, with ordinary uses such as H100 GPUs,
H2 2026, and P0 incident exempted), audit-structure leakage ("all five positions", "the
fourth position", "the report brief", "the kernel found..."), banned antithetical
templates, and the AI-phrase list. It does not check whether the argument is right or
whether it carries the framework's questions.

The editorial gates are in [references/REPORT_RUBRIC.md](references/REPORT_RUBRIC.md).
A human or LLM critic marks the gates against the brief and sources: coordination
contradiction, holon-level analysis, promise/redemption trace, De-Yi tests applied or
explicitly Unknown, buyer-of-last-resort vs loss-absorber/underwriter distinction,
symmetry, limits/falsifiers, anti-generic and anti-name-drop tests, and both reader tests
(a framework-naive reader can retell the case; a framework-aware reader can locate the
tests). Passing `check-report` is necessary, not sufficient. If an editorial gate fails
because the analysis is wrong, fix the brief and re-render; do not patch the analysis in
prose. Published reports must derive from a verified run/payload and an approved brief,
with the provenance recorded.

The built-in `audit` pipeline and the `report --primary` / `report --run` commands remain
the **legacy** path: they render a working paper without a coordination brief and should
not be used for a new full report. The new path is `verify` → `coord` → `brief` →
`report --brief` → `check-report`; the current top-level reports in [reports/](reports/)
were written from approved case briefs. See [reports/README.md](reports/README.md).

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

### Coordination audit (optional layer)

`python -m do_kernel coord --payload payload_full.json` runs a separate Lean audit on the
payload's optional `coordination` object. It prints JSON with `topic`, `asOf`,
`routedMode`, `violations`, and counters; violations use a separate
`{kind, subject, detail}` shape. Structural checks cover holon ids, references, cycles and
self-constitution; contradiction claim/level/buyer references, resolution bases, named
buyers for resolved/unresolved contradictions, and evidence for non-Unknown buyer
performance; promise references and terms, evidence for non-Unknown statuses, and a
residual bearer or buyer for `Partial`/`Defaulted` promises; the three core De-Yi tests,
case-specific bases, evidence for non-Unknown outcomes, a counterfactual for non-Unknown
functional-substitution findings, and consistency between failure modes and test
outcomes. The exact checks are listed in
[references/COORDINATION_SCHEMA.md](references/COORDINATION_SCHEMA.md).

The coordination audit **does not** emit a De score, a legitimacy score, a macro-organism
health score, a monetary redemption rate, or a verdict that an institution is
legitimate/illegitimate. It checks that the analysis names the holons, tests, promises,
evidence, and unknowns; the public report makes the argument, and the critic applies the
rubric. `Unknown` is a first-class outcome and is never treated as `Fail`.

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
  `sources.json`, `ledger.md`, `user_report.md` (plus `report_brief.md` /
  `coord_report.json` where the brief stages were run)
- Case dossiers and briefs: `reports/cases/<slug>/` with `payload_full.json`,
  `verify_result.json`, `coord_result.json`, `sources.json`, and `brief.md`
- The optional `coordination` layer is stored inside the payload JSON; the core audit and
  coordination audit are separate reports.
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
HTTP LLM client (including JSON-mode fallback), coordination parsing and auditing, the
four-kernel suite (manifest, slicing, gap register, kernel briefs, and real Lean runs),
public-report validation (including audit-leakage and antithetical-template checks),
report-brief assembly, the brief-driven writer prompt, and end-to-end pipeline runs with a
scripted LLM.

The EC suite (schema, evidence, gap register, six keyword modules, brief/ledger, writing
gate, staff-writer roster, and the Lean/Python differential test) is separate and uses the
merged tree:

```powershell
python -m unittest discover -s ec_tests -v
```

The writing gate is `scripts/writing_checks.py`; see
[`writers/sanity-checks.md`](writers/sanity-checks.md). The Lean EC result is produced by
`scripts/ec_verify.py` and recorded in `reports/ec-cases/<slug>/lean_result.json`.

The Lean kernel has its own acceptance script:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "kernel\tests\verify.ps1"
```

## Layout

```
do-kernel/
├── SKILL.md              Agent Skill entry point
├── STATUS.md             alpha status, what the kernel does not prove, beta exit criteria
├── do_kernel/            Python package (CLI, pipeline, storage, learning, web)
├── kernel/               self-contained Lean 4 verifier + samples + contract gate
│   └── suite/            pilot multi-kernel suite: manifest, schemas, four Lean kernels, samples
│   └── ec/               EC Kernel Lean 4 structural core (nested asynchronous f-cycle + pin-mu)
├── ec_kernel/            EC Kernel Python package (schema, evidence, gaps, brief, ledger, oracle)
├── schema/               EC payload JSON Schema 0.2
├── writers/              repo-resident staff writers: roster, voice guides, prompts, sanity-checks gate
├── skills/               repo-resident EC workflow skills (research, kernel, staff-writer, publish)
├── scripts/              writing_checks.py, ec_verify.py, prepare_writer.py
├── ec/                   alpha research-to-publication pipeline: watch, queue, CUA publisher, GitHub sync, skills
├── examples/             synthetic quick-start example and the worked Ant run snapshot
│   └── ec/               EC template payload and guide
├── reports/              public reports; reports/cases/<slug>/ holds briefs, dossiers, and suite outputs; reports/archive/v0/ holds the superseded first reports
│   └── ec-cases/         EC Kernel cases; pre-Lean Chen Jining drafts are under draft-pre-lean/
├── reviews/              pre-Lean EC critic reviews; current EC reviews use writers/prompts/ec-critic.md
├── reports/story-scopes.json  aggregated story scopes for the philosophy corpus
├── references/           extraction, coordination, kernel suite, report, philosophy, register, rubric
│   └── ec/               EC Kernel spec, f-step semantics, six keyword modules
├── tests/                standard-library unittest suite and fixtures
├── ec_tests/             EC Kernel tests, fixtures, writer roster and writing-gate tests
├── docs/ec/              EC Kernel README, STATUS, AUTHORS, CHANGELOG, merge history
├── MERGE-NOTE.md         how the EC repository was folded into this repository
├── LICENSE               MIT
├── .env.example          provider configuration template
└── README.md
```

## Contributing

Contributions are welcome through public issues and forked pull requests; see
[CONTRIBUTING.md](CONTRIBUTING.md) for the workflow, tests, and analysis conventions. The
companion [Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy)
corpus is also open to public issues and pull requests; the author retains final review and
merge on both repositories.

## License

MIT © 2026 Yan Yan. See [LICENSE](LICENSE).

## Known limits

- The extraction quality depends on the configured model; the Lean kernel only formally
  checks the extracted structure.
- The report brief is deterministic assembly, not verification: it carries what the audit
  supplied, including its Unknowns and unresolved references. A wrong extraction produces
  a clean-looking brief.
- The public report is LLM-written (or host-written) prose rendered from the brief.
  `check-report` catches structural, style, and leakage violations, not every factual,
  tonal, or analytical problem; the editorial gates in
  [references/REPORT_RUBRIC.md](references/REPORT_RUBRIC.md) require a human or LLM critic.
  The case payloads, source maps, and approved briefs are the provenance record; the
  historical primary working papers are internal material.
- There is no automatic rubric critic and no De score, legitimacy score, or macro-organism
  health score. The coordination audit checks structure and references; it does not decide
  whether a holon boundary is the right perspective or whether a removal counterfactual is
  true.
- The search fallback is best-effort. For repeatable evidence retrieval, use explicit trace
  documents/URLs or a Tavily key.
- `eval` uses feedback-derived gold examples; treat it as a regression check, not a
  scientific holdout.
- There is no multi-user authentication on the local dashboard. Bind it to localhost.
- The f(0–7) state machine is formally present in Lean but the CLI currently routes to
  `f4_Then`/`f6_Now` as in the prototype.
- The coordination layer represents the three De-Yi differentials (functional
  substitution, upward accountability, nesting) and the promise/redemption ledger, but
  longitudinal indicators and removal counterfactuals still depend on the source packet;
  where they are missing the layer records `Unknown`.
- The built-in `audit` pipeline still writes its public report from the working paper
  (legacy path) rather than from a coordination brief; it does not automatically extract the
  optional coordination layer. Use `verify` → `coord` → `brief` → `report --brief` for a
  new-style report, or the staged host-orchestrated path in [SKILL.md](SKILL.md).
- The kernel suite is a pilot. It splits the four coordination questions into independently
  runnable kernels and writes per-kernel results, briefs, and a gap register, but it does
  not yet include the planned evidence/provenance, rights/voice/legitimacy, or
  design/social-choice kernels. It computes no composite verdict or legitimacy score, and
  all three current public reports remain the two-kernel baseline; the Liang scale-test
  dossier also has a four-kernel pilot under `reports/cases/liang-safety-contract/suite/`;
  see [references/KERNEL_SUITE.md](references/KERNEL_SUITE.md).
- The Jensen case has no canonical source-audit run; its dossier is a structured
  reconstruction with recorded provenance and limits. New reports must derive from a
  verified payload and an approved report brief with recorded provenance.
- The five-condition `SocialContract` validator is implemented, but automatically drafting
  a repaired passing contract from a failed audit is not part of the pipeline yet.
