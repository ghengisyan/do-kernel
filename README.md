# DO Kernel + EC Kernel

**DO Kernel author:** Gemini (AI), from the design notes in this repository.  
**Public voices:** Kairos Vale (DO reports) · Lin Suwen / 林素问 (EC essays).  
**License:** MIT · **Status:** alpha research prototype.

DO Kernel and EC Kernel are two open-source compilers for reading institutions through the
Laozi worldview. They do not hand down a verdict. They make the structure of a case and the
evidence for it inspectable: what was declared, what was done, who selected, who carried the
residual, and what the record still leaves Unknown.

- **DO Kernel** is the **1P contract compiler**. It reads a declared discourse against its
  execution trace, checks the structure in Lean 4, and turns it into a welfare/risk ledger
  and a report brief.
- **EC Kernel** is the **coordination-cycle compiler**. It checks a coordination event:
  nested asynchronous cycles, the selector and criterion, the stability gradient, the
  core–periphery map, De-Yi, macrosystemic consensus, the buyer and the residual.

Both are tools made from the same philosophy. The order is **Laozi book → ontology /
philosophy module → kernels**. The source texts live in the companion
[Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy)
repository; start with
[Author's Preface ReadFirst.md](https://github.com/ghengisyan/laozi-inspired-philosophy/blob/main/Author%27s%20Preface%20ReadFirst.md).
[`CORPUS.md`](CORPUS.md) maps that corpus into this repository, and
[`docs/ec/FRAMEWORK.md`](docs/ec/FRAMEWORK.md) states the two-framework lineage. The design
notes are [`What to use DO kernel for.md`](<What to use DO kernel for.md>),
[`Kernel Sample version 2.md`](<Kernel Sample version 2.md>),
[`kernel code part 2.md`](<kernel code part 2.md>), [`Kernel Part 3.md`](<Kernel Part 3.md>),
and [`What to use EC Kernel for.md`](<What to use EC Kernel for.md>).

## What the kernels do

### DO Kernel — the 1P contract compiler

DO is the **Discourse Ontology** kernel. Its subject is the 1P contract: a claim in its own
terms — who asserted what, to whom, over what unit, with what evidence — before an “ism” or
an aggregate label does the explaining. The DO Kernel compares that declared contract with
the execution trace and checks whether the accounting holds.

The full path is:

1. **Ingest** a declared document and the trace documents. Local text, Markdown, HTML and PDF
   files, and URLs are accepted.
2. **Extract** claims, inference steps and welfare positions with an OpenAI-compatible model.
   An optional coordination pass adds the holon map, contradictions and the buyer of last
   resort, the promise/redemption ledger, and the De-Yi tests.
3. **Verify** the payload with Lean 4. The core audit checks stripped units, claims inflated
   into 1P by law or confidence, unmarked quadrant shifts, unfunded liabilities and broken
   references.
4. **Build a report brief** — a deterministic internal document carrying the source map,
   holon map, contradictions, buyer, promise ledger, De-Yi assessments, findings and explicit
   Unknowns.
5. **Write and check a public report** from that brief, or have a host agent write it from
   the brief and run the report checker.

The optional four-kernel suite under `kernel/suite/` splits the coordination layer into
separately runnable `holon`, `promise`, `contradiction` and `deyi` checks. The detailed
contract is in [`references/REPORT_PROTOCOL.md`](references/REPORT_PROTOCOL.md),
[`references/EXTRACTION_PROTOCOL.md`](references/EXTRACTION_PROTOCOL.md),
[`references/COORDINATION_PROTOCOL.md`](references/COORDINATION_PROTOCOL.md) and
[`references/KERNEL_SUITE.md`](references/KERNEL_SUITE.md).

### EC Kernel — the coordination-cycle compiler

EC is the **Evolutionary Cybernetics** kernel. Its subject is the coordination cycle behind
an event: the nested, asynchronous f-cycles across levels, the selector and the criterion,
the stability gradient (integration or suppression), the core–periphery map, the De-Yi loop,
the macrosystemic because-field, and the buyer of last resort with the residual it leaves
elsewhere. It treats Unknown as a first-class outcome.

The EC payload is authored by the analyst and checked by:

- the Lean 4 structural core in [`kernel/ec/ECChecker.lean`](kernel/ec/ECChecker.lean), which
  covers the nested loop and pin-mu selection (`nested_loop` + `pin_mu`);
- the Python oracle in [`ec_kernel/`](ec_kernel/), which covers the other EC modules, evidence
  discipline and the gap register.

Its output is an internal brief. The EC essays are public translations of that brief,
written in plain English and signed by Lin Suwen. Start with
[`docs/ec/README.md`](docs/ec/README.md), [`docs/ec/FRAMEWORK.md`](docs/ec/FRAMEWORK.md) and
[`reports/ec-cases/chen-jining/essay.md`](reports/ec-cases/chen-jining/essay.md) for the
worked case.

## What this repository is for

Use the repository to:

- read the formal checks and the Lean source behind DO and EC;
- run a DO audit or an EC structural check on a new payload;
- inspect complete case packets — sources, payloads, verification results, briefs and public
  reports;
- follow the writer pipeline: approved brief → fresh writer → writing gate → independent
  critic → publication decision;
- load the agent skills and let a compatible host orchestrate the work.

It is not a news feed, a source of verdicts, or an automated publisher. The reports under
[`reports/`](reports/) are arguments produced by the method; the source packets and hashes
are there to be checked. The kernels check structure and evidence discipline, not truth,
guilt, motive or legitimacy, and they assign no De or legitimacy score.

### Public/private boundary

This is the curated public tree. Working material — research notes, timelines, draft
briefs, writer inputs and runs, gate reports, critic reviews and internal status docs —
stays in the sibling private workspace (`../DO Kernel-private` on this machine), outside
Git. Only publishable artifacts belong here: code, reference docs, public reports/essays,
and the source packets, payloads and verification results that support them.

The guard in [`scripts/public_tree_guard.py`](scripts/public_tree_guard.py) checks staged
paths, the tracked tree and unpushed commits. Enable the local hooks with
`git config core.hooksPath .githooks`; run `python scripts/public_tree_guard.py --tracked`
for an audit.

## How to use it

### Requirements

- Python 3.10+ (tested on Python 3.12, Windows).
- Lean 4.37.0 via elan and `lean` on `PATH` for the formal checks and tests. See
  [`kernel/README.md`](kernel/README.md).
- An OpenAI-compatible LLM endpoint for live extraction and report writing. Verification,
  the host-orchestrated payload path and the report checker work without an API key.
- Optional: `lxml` for HTML extraction and `pypdf` for PDF input.

Install from a clone:

```powershell
git clone https://github.com/ghengisyan/do-kernel.git
cd do-kernel
python -m pip install -e ".[full]"
```

### Run the DO Kernel

Configure a model by copying `.env.example` to `.env` and setting the provider key (for
example `DEEPSEEK_API_KEY`), then:

```powershell
python -m do_kernel init
python -m do_kernel audit `
  --declared "examples/utility-cost-shift/declared.md" `
  --trace "examples/utility-cost-shift/trace.md" `
  --topic "Grain reserve cost shift"
```

`audit` is the quick path: it extracts a payload, runs the Lean checks, and writes the
ledger and a public report for the run. To build a full report from an existing payload and
brief, use the staged path:

```powershell
python -m do_kernel verify --payload payload_full.json
python -m do_kernel coord --payload payload_full.json --output coord_result.json
python -m do_kernel brief --payload payload_full.json --sources sources.json --out brief.md
python -m do_kernel report --brief brief.md --out report.md
python -m do_kernel check-report --file report.md
```

Offline verification needs no API key:

```powershell
python -m do_kernel verify --payload "examples/utility-cost-shift/payload.json"
```

The DO case layout and the full command set are in [`SKILL.md`](SKILL.md),
[`do_kernel/`](do_kernel/), [`reports/README.md`](reports/README.md) and
[`references/REPORT_PROTOCOL.md`](references/REPORT_PROTOCOL.md). The editorial gates are in
[`references/REPORT_RUBRIC.md`](references/REPORT_RUBRIC.md). The brief can also be built
programmatically with `do_kernel.report_brief.build_report_brief`.

### Run the EC Kernel

```powershell
python -m ec_kernel verify --payload reports/ec-cases/chen-jining/payload.json
python scripts/ec_verify.py --payload reports/ec-cases/chen-jining/payload.json `
  --out reports/ec-cases/chen-jining/lean_result.json
```

The first command runs the Python oracle over the payload; the second runs the Lean core and
writes the hashed result wrapper. `python -m ec_kernel brief` and `python -m ec_kernel ledger`
render the internal brief and claim ledger. The EC schema, payload format and workflow are in
[`docs/ec/README.md`](docs/ec/README.md); the case packet layout is in
[`reports/ec-cases/`](reports/ec-cases/).

The EC essay pipeline is separate from the checks. An approved brief is handed to a fresh
staff writer; the writer produces a note, essay and thread; [`scripts/writing_checks.py`](scripts/writing_checks.py)
runs the mechanical gate; an independent critic/fact-check reviews the result. The writer
roster, voice guides and prompts are in [`writers/`](writers/README.md), the gates in
[`writers/sanity-checks.md`](writers/sanity-checks.md), and the repo-resident workflow skills
in [`skills/`](skills/) (`ec-research`, `ec-kernel`, `staff-writer`, `ec-publish`).

### Use the agent skills

The repository root is an [Agent Skills](https://agentskills.io) folder. Point a compatible
agent at this directory and it can read [`SKILL.md`](SKILL.md) for the DO pipeline. The EC
workflow lives in [`skills/ec-research/SKILL.md`](skills/ec-research/SKILL.md),
[`skills/ec-kernel/SKILL.md`](skills/ec-kernel/SKILL.md),
[`skills/staff-writer/SKILL.md`](skills/staff-writer/SKILL.md) and
[`skills/ec-publish/SKILL.md`](skills/ec-publish/SKILL.md). The host agent chooses the sources
and runs the commands; the kernels do not schedule themselves.

### Tests

```powershell
python -m unittest discover -s tests
python -m unittest discover -s ec_tests
```

The DO suite covers ingestion, extraction, the Lean bridge, storage, feedback, the kernel
suite, report briefs, public-report validation and end-to-end runs. The EC suite covers the
schema, evidence checks, the gap register, the keyword modules, brief/ledger, the writing
gate, the staff-writer roster and the Lean/Python differential test.

## Worked examples

DO reports:

- [The 80% and the 98%: Ant's Promise and the State That Closed the Contradiction](<reports/jack-ma-ant-ipo.md>)
- [The Missing Buyer of Last Resort: AI's Tail Risk and the State That Only Makes Rules](<reports/jensen-huang-ai-chip-controls.md>)
- [Guns, Butter, and the Bill: Japan's Tax Cut and the Missing Buyer](<reports/japan-fiscal-gamble.md>)

EC essay:

- [The Plain Questions of Shanghai: Chen Jining and the Re-selection of a Growth Model](reports/ec-cases/chen-jining/essay.md)

Each case under `reports/cases/` or `reports/ec-cases/` keeps its source packet, payload and
verification result beside the public text, so the argument can be read against its record.

## Repository map

| Path | Contents |
|---|---|
| `do_kernel/`, `kernel/` | DO Kernel Python package and Lean 4 verifier; the optional kernel suite is under `kernel/suite/`. |
| `ec_kernel/`, `kernel/ec/` | EC Kernel Python oracle and Lean 4 structural core. |
| `references/`, `docs/ec/` | DO protocols and philosophy register; EC specification, framework and history. |
| `docs/MEDIA-ROADMAP.md`, `docs/IDEA-BANK.md` | Media strategy: audience bets, format portfolio, selection scorecard, 8-week experiment plan and the mined idea bank. |
| `docs/EXPERIMENT-LOG.md`, `docs/templates/` | Experiment record and the one-page media-packet template. |
| `writers/`, `skills/` | Staff-writer roster, voice guides, prompts, sanity checks and agent workflows. |
| `reports/`, `reports/ec-cases/` | Case dossiers, briefs, verification results and public texts. |
| `tests/`, `ec_tests/` | Test suites and fixtures. |
| `scripts/` | `writing_checks.py`, `ec_verify.py`, `prepare_writer.py`. |
| `ec/` | Research-to-publication scaffolding; its own [`ec/README.md`](ec/README.md) describes its limits. |

## Limits

- The kernels check structure and evidence discipline; they do not prove a claim, establish
  motive or guilt, or decide legitimacy. A clean result is not a verdict.
- Extraction and public prose are LLM-written and can be wrong. The source packet, payload,
  brief, gate report and critic review are part of the record; `AI can make mistakes` applies
  to every piece.
- The EC Lean core covers `nested_loop` and `pin_mu`; the other EC modules and the gap register
  are Python-only.
- This is alpha research software. Interfaces, schemas and reports may change.

## Contributing and license

Contributions are welcome through public issues and pull requests; see
[`CONTRIBUTING.md`](CONTRIBUTING.md). The philosophy corpus is developed separately at
[Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy).

MIT. See [`LICENSE`](LICENSE).
