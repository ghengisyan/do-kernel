---
name: do-kernel
description: Audit a policy, contract, speech, or institutional claim with the DO Kernel. Use when the user wants a source-grounded risk-transfer audit, a five-condition social-contract check, or Lean 4 verification of an extracted AuditPayload.
license: MIT
---

# DO Kernel

**Author:** Yan Yan · **License:** MIT

DO Kernel is a deterministic Lean 4 verifier with a Python audit harness. It turns a
declared document and its execution traces into a structured risk ledger, checks that
ledger, and can render a clean public report in the Actuarial Constitutionalism register.
The companion theory repository is
[Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy).

**The host agent owns the loop.** The kernel is a tool, not an autonomous agent. You decide
which sources to gather, which commands to run, and what to report. The built-in `audit`
pipeline is a one-shot pipeline you invoke; the kernel does not schedule itself or run
follow-up work on its own.

## When to use

Use this skill when the user wants to:

- audit a policy, law, contract, speech, corporate filing, or institutional claim for
  hidden risk transfers;
- check whether a proposal has bounded units, a confidence bound, a named bottleneck, a
  funded underwriter, and a sunset trigger;
- run the Lean kernel on a structured `AuditPayload` or a five-condition `SocialContract`;
- produce a clean Actuarial Constitutionalism report with inline source links.

## Requirements

- Python 3.10+ for the CLI (`python -m do_kernel`).
- Lean 4.37.0 via elan for verification; see [README.md](README.md) and
  [kernel/README.md](kernel/README.md).
- For the built-in LLM stages only: an OpenAI-compatible endpoint configured in `.env`
  (copy `.env.example`). Verification, contract checking, and report checking need no API
  key.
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
- Regenerate a clean report from a stored run with `python -m do_kernel report --run <id>`,
  or from a primary Markdown working paper with
  `python -m do_kernel report --primary <file>`.
- To verify an existing payload without LLM extraction:

```bash
python -m do_kernel audit --payload payload.json --internal
```

Or use the standalone verifier:

```bash
python -m do_kernel verify --payload payload.json
```

For the full CLI, artifacts, and storage/feedback model, see [README.md](README.md).

## Path B — host-orchestrated (use your own model)

Use this when the harness should own extraction and writing. The kernel only performs
deterministic checks.

1. Gather the declared text and its execution traces. Keep a source map so the final report
   can link directly to each source.
2. Read [kernel/README.md](kernel/README.md) for the `AuditPayload` schema and
   [references/EXTRACTION_PROTOCOL.md](references/EXTRACTION_PROTOCOL.md) for the
   extraction rubric. Build `payload.json`.
3. Run the deterministic verifier:

   ```bash
   python -m do_kernel verify --payload payload.json
   ```

   Or call Lean directly: `lean --run kernel/ECKernel.lean audit payload.json`.
4. Read the report, inspect every violation, and revise only genuine extraction errors.
   Do not relabel a claim just to make it pass. The kernel checks structure, not truth.
5. Write the clean public report following
   [references/REPORT_PROTOCOL.md](references/REPORT_PROTOCOL.md) and
   [references/actuarial-constitutionalism.md](references/actuarial-constitutionalism.md).
   Use the reports in [reports/](reports/) as examples.
6. Check the report against the writing contract:

   ```bash
   python -m do_kernel check-report --file report.md
   ```

You can also run the five-condition contract gate directly:

```bash
python -m do_kernel contract --contract contract.json
```

## Reading the audit

- `routedMode` is `f4_Then` when there are no violations and `f6_Now` otherwise.
- Violations: `StrippedUnits`, `LawInflatedAs1P`, `UnmarkedBoxShift`,
  `UnfundedLiability`, `BrokenReference`.
- The report is a check of the extracted structure. Extraction quality, quote fidelity, and
  source choice remain your responsibility.
- Do not show the raw ledger as the user-facing report unless the user asks for the
  internal working paper.

## Public report

The clean report is one title plus continuous paragraphs, with the thesis in the opening
paragraph and direct source links inline. No section headings, lists, tables, separate
source list, or internal tool jargon. If the user wants only internal analysis, provide the
ledger path and summary instead.

## Feedback and learning (optional)

The built-in extractor supports review feedback, versioned lessons, evaluation, and a
local review dashboard; see [README.md](README.md). In host-orchestrated mode, keep review
feedback in your own harness. Feedback only affects extraction; it never changes the
formal kernel.

## Files

- [README.md](README.md) — installation, full CLI, architecture, limits.
- [kernel/README.md](kernel/README.md) — Lean verifier schema, CLI, checks, contract gate.
- [references/](references/) — extraction, report, and register references.
- [examples/](examples/) — small offline payloads and worked artifacts.
- [reports/](reports/) — clean public report examples.
- [.env.example](.env.example) — provider configuration template.
