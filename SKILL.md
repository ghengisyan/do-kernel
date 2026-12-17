---
name: do-kernel
description: Audit a policy, contract, speech, or institutional claim with the DO Kernel. Use when the user wants a source-grounded risk-transfer and coordination audit (holons, De-Yi tests, promise/redemption ledger, buyer of last resort), a five-condition social-contract check, or Lean 4 verification of an AuditPayload and a brief-driven public report.
license: MIT
maturity: alpha
---

# DO Kernel

**Author:** Gemini (AI), DO Kernel design · **License:** MIT · **Status: ALPHA (research prototype)**

Alpha means the kernel checks structure, not truth, and assigns no legitimacy or De score;
interfaces and schemas may change. See [STATUS.md](STATUS.md). The companion
[Story Scopes](https://github.com/ghengisyan/laozi-inspired-philosophy/blob/main/Story%20Scopes.md)
index maps cases to philosophy references and kernel proposals.

**Sibling EC Kernel (same repository).** The EC Kernel is a separate structural checker for
nested asynchronous f-cycles across levels, selection, stability gradient, core–periphery,
De-Yi and macrosystemic consensus. Its Lean 4 core is `kernel/ec/`; its Python package is
`ec_kernel/`; its documentation is [`docs/ec/README.md`](docs/ec/README.md). The EC essay
series *The Plain Questions — EC Kernel Essays* has a separate byline, Lin Suwen / 林素问,
and its writers are repository-resident under [`writers/`](writers/README.md). The required
EC order is **Lean → brief → fresh staff writer → writing gate → independent critic → human
review**; no EC essay is drafted before the Lean kernel passes and the brief is approved.
See `skills/` for the EC research, kernel, staff-writer and publish skills.

DO Kernel is a deterministic Lean 4 verifier with a Python audit harness. It turns a
declared document and its execution traces into a structured audit, checks that audit, and
renders a public report from an approved **report brief**. The audit has two layers, plus a
pilot modular kernel suite:

- the **core layer**: discourse claims and the risk-transfer ledger (declared promise,
  actual mechanism, upside capturer, loss absorber, funded-underwriter status);
- the optional **coordination layer**: the macro-organism / holarchy, contradictions and
  the buyer of last resort, the promise/redemption ledger, and the De-Yi tests. See
  [references/COORDINATION_SCHEMA.md](references/COORDINATION_SCHEMA.md) and
  [references/COORDINATION_PROTOCOL.md](references/COORDINATION_PROTOCOL.md).
- the **kernel suite (pilot)**: four independent kernels — `holon`, `promise`,
  `contradiction`, and `deyi` — with declared scope, normative premises, known gaps, and
  per-kernel briefs. See [references/KERNEL_SUITE.md](references/KERNEL_SUITE.md).

The report is written from the brief and checked against
[references/REPORT_RUBRIC.md](references/REPORT_RUBRIC.md), with
[references/PHILOSOPHY_BRIEF.md](references/PHILOSOPHY_BRIEF.md) as the framework and
[references/actuarial-constitutionalism.md](references/actuarial-constitutionalism.md) as
the public vocabulary for the repair. The companion theory repository is
[Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy).

**The host agent owns the loop.** The kernel is a tool, not an autonomous agent. You decide
which sources to gather, which commands to run, and what to report. The built-in `audit`
pipeline is a one-shot pipeline you invoke; the kernel does not schedule itself or run
follow-up work on its own.

## When to use

Use this skill when the user wants to:

- audit a policy, law, contract, speech, corporate filing, or institutional claim for
  hidden risk transfers;
- ask who is the **buyer of last resort** for a contradiction, who actually paid, and
  whether a funded underwriter exists — without conflating those roles;
- trace what was promised and what was redeemed or defaulted, and who carried the
  residual;
- apply the De-Yi tests (functional substitution with a real removal counterfactual,
  upward accountability, nesting, and optionally subsidiarity/calcification) to a
  coordinating centre — including a state or regulator — without turning Unknown into
  failure;
- check whether a proposal has bounded units, a confidence bound, a named bottleneck, a
  funded underwriter, and a sunset trigger;
- run the Lean kernel on a structured `AuditPayload` or a five-condition `SocialContract`;
- run the modular four-kernel pilot suite and inspect its gap register and per-kernel
  briefs;
- produce a clean, source-linked public report from a verified brief.

## Requirements

- Python 3.10+ for the CLI (`python -m do_kernel`).
- Lean 4.37.0 via elan for verification (core, coordination, and suite kernels); see
  [README.md](README.md) and [kernel/README.md](kernel/README.md).
- For the built-in LLM stages only: an OpenAI-compatible endpoint configured in `.env`
  (copy `.env.example`). Verification, contract checking, coordination audits, brief
  assembly, and report checking need no API key.
- Run commands from the repository root (the directory containing this file).

Check the local setup with:

```bash
python -m do_kernel init
```

## Path A — let the kernel run the pipeline

Use this when you want the kernel's built-in extraction and report writer. The built-in
pipeline makes its own LLM calls.

```bash
python -m do_kernel audit \
  --declared "path/or/url/to/declared-document" \
  --trace "path/or/url/to/trace" \
  --topic "short topic"
```

- With an LLM configured, stdout is the clean public report. Artifacts are written under
  `outputs/<run_id>/`.
- Add `--auto-trace` to generate search queries and fetch trace material; add repeated
  `--trace` arguments for explicit sources.
- Use `--internal` to print the internal ledger and audit summary instead of the public
  report, and `--quiet` for only the summary.
- To verify an existing payload without LLM extraction:

```bash
python -m do_kernel audit --payload payload.json --internal
```

Or use the standalone verifier:

```bash
python -m do_kernel verify --payload payload.json
```

The full brief-driven staged workflow is below; see [README.md](README.md) for the current
CLI status.

## Path B — host-orchestrated (use your own model)

Use this when the harness should own extraction and writing. The kernel only performs
deterministic checks.

1. Gather the declared text and its execution traces. Keep a source map so the final report
   can link directly to each source.
2. Build the core payload. Read [kernel/README.md](kernel/README.md) for the `AuditPayload`
   schema and [references/EXTRACTION_PROTOCOL.md](references/EXTRACTION_PROTOCOL.md) for the
   extraction rubric.
3. **Optional coordination pass.** Follow
   [references/COORDINATION_PROTOCOL.md](references/COORDINATION_PROTOCOL.md) to add the
   `coordination` object: holons, contradictions and buyer of last resort, promises, De-Yi
   tests, coverage gaps. Schema:
   [references/COORDINATION_SCHEMA.md](references/COORDINATION_SCHEMA.md).
4. Run the deterministic audits:

   ```bash
   python -m do_kernel verify --payload payload.json
   python -m do_kernel coord --payload payload.json
   ```

   Or call Lean directly: `lean --run kernel/ECKernel.lean audit payload.json`.
5. Read the findings, inspect every violation, and revise only genuine extraction errors.
   Do not relabel a claim or delete an `Unknown` just to make it pass. The kernel checks
   structure, not truth.
6. **Build the report brief.** The brief is the analysis the report must render: source
   map, holon map, contradictions and buyer of last resort, promise ledger, De-Yi tests,
   core positions/findings, explicit Unknowns, and writer cautions. The deterministic
   Python entry point is `do_kernel.report_brief.build_report_brief(payload=...,
   core_report=..., coord_report=..., sources=...)`; the staged CLI command is
   `python -m do_kernel brief --payload payload.json --sources sources.json --out
   reports/cases/<slug>/brief.md`.
7. **Write the clean public report from the brief.** Follow
   [references/REPORT_PROTOCOL.md](references/REPORT_PROTOCOL.md),
   [references/PHILOSOPHY_BRIEF.md](references/PHILOSOPHY_BRIEF.md), and the editorial gates
   in [references/REPORT_RUBRIC.md](references/REPORT_RUBRIC.md). The built-in writer is
   `generate_public_report_from_brief`; the staged CLI command is
   `python -m do_kernel report --brief reports/cases/<slug>/brief.md --out report.md`.
   Do not write a new-style report from a raw working paper; the legacy `report --primary`
   / `--run` path remains for old material only.
8. Check the writing contract:

   ```bash
   python -m do_kernel check-report --file report.md
   ```

   Passing the check is necessary, not sufficient. A human or LLM critic applies
   [references/REPORT_RUBRIC.md](references/REPORT_RUBRIC.md); fix analysis in the brief,
   not by patching prose. Publish with provenance (run, payload, coordination report,
   brief, sources, critic sign-off).
9. **Write the story scope and regenerate the philosophy index.** Add a
   `story-scope.json` beside the payload (scale, kernels, new axis, philosophy refs,
   kernel proposals, falsifiers), then:

   ```powershell
   python -m do_kernel story-scope --cases-dir reports\cases `
     --philosophy-repo "..\Laozi Inspired Philosophy" `
     --out reports\story-scopes.json `
     --markdown "..\Laozi Inspired Philosophy\Story Scopes.md"
   ```

You can also run the five-condition contract gate directly:

```bash
python -m do_kernel contract --contract contract.json
```

**Command status.** `verify`, `coord`, `brief`, `report --brief`, `report --primary`/`--run`,
`check-report`, and `story-scope` are available. The built-in `audit` pipeline still writes its public report
from the core working paper; use the staged `brief` / `report --brief` path above for a new
coordination-layer report.

## Kernel suite (multi-pass pilot)

The staged report path above still uses the aggregate coordination layer. For a modular,
multi-pass research process, run the pilot **kernel suite**:

```bash
python -m do_kernel suite --list
python -m do_kernel suite --payload payload.json --all --out-dir reports/cases/<slug>/suite
python -m do_kernel suite --payload payload.json --kernel contradiction
```

- Four independent kernels: `holon`, `promise`, `contradiction` (buyer of last resort),
  and `deyi`. Each has declared scope, normative premises, and known gaps in
  [references/KERNEL_SUITE.md](references/KERNEL_SUITE.md) and
  `kernel/suite/manifest.json`.
- Outputs: per-kernel JSON results, `suite_result.json`, `gap_register.json`, a manifest
  snapshot, and deterministic per-kernel briefs under `briefs/`.
- The suite produces **no composite verdict, legitimacy score, or De score**. The gap
  register lists static known gaps plus case-specific Unknown De-Yi tests.
- All three current public reports remain the two-kernel baseline; the suite is the pilot
  architecture for multiple research passes and a future multi-brief synthesis. Do not
  describe it as already replacing the final report process. The Liang scale-test dossier
  (`reports/cases/liang-safety-contract/`) also has a pilot suite and is not one of the
  three current reports.

## Reading the audit

- `routedMode` is `f4_Then` when there are no violations and `f6_Now` otherwise.
- Core violations: `StrippedUnits`, `LawInflatedAs1P`, `UnmarkedBoxShift`,
  `UnfundedLiability`, `BrokenReference`.
- Coordination findings (separate shape `{kind, subject, detail}`) cover well-formedness,
  unassigned buyers of last resort, unsupported performance/status/De-Yi verdicts,
  inconsistent failure modes, and incomplete promise terms. See
  [references/COORDINATION_SCHEMA.md](references/COORDINATION_SCHEMA.md).
- **Unknown is not failure.** A missing counterfactual, indicator, or source is not a
  `Fail`; `Issued`/`Unknown` promises are not `Defaulted`.
- The audit is a check of the extracted structure. Extraction quality, quote fidelity, and
  source choice remain your responsibility. There is no De score or legitimacy score.
- Do not show the raw ledger or brief as the user-facing report unless the user asks for the
  internal working paper.

## Public report

The clean report is one title plus continuous paragraphs, with the thesis in the opening
paragraph and direct source links inline. No section headings, lists, tables, separate
source list, or internal tool jargon. It carries the coordination problem, the levels, the
promise/redemption trace, the De-Yi tests (or their explicit Unknowns), and the buyer of
last resort distinct from the loss absorber and the funded underwriter; it tests the actor
treated as legitimate too, and states its limits. A v0 report that only answers "who
captured upside and who absorbed loss?" does not meet the rubric. If the user wants only
internal analysis, provide the ledger/brief path and summary instead.

## Feedback and learning (optional)

The built-in extractor supports review feedback, versioned lessons, evaluation, and a
local review dashboard; see [README.md](README.md). In host-orchestrated mode, keep review
feedback in your own harness. Feedback only affects extraction; it never changes the
formal kernel.

## Files

- [README.md](README.md) — installation, full CLI, architecture, limits.
- [kernel/README.md](kernel/README.md) — Lean verifier schema, CLI, checks, contract gate.
- [references/](references/) — extraction, coordination, report, philosophy, register, and
  rubric references, including [KERNEL_SUITE.md](references/KERNEL_SUITE.md).
- [examples/](examples/) — small offline payloads and worked artifacts.
- [reports/](reports/) — current public reports, archived v0 versions, and case dossiers
  with their briefs and suite pilot outputs.
- [.env.example](.env.example) — provider configuration template.
