# Contributing to DO Kernel

Thanks for taking the time to improve the kernel, the case work, or the documentation.

## Where contributions go

- **DO Kernel** is the contribution repository: code, schemas, Lean kernels, protocols,
  tests, case dossiers, and public reports.
- **[Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy)** is
  the companion corpus and is also open to public issues and pull requests. The author
  retains final review and merge there as well.

Public issues and pull requests are welcome on both repositories. Fork the repository, make
a focused branch, and open a PR against `main`; direct write access is reserved for the
author, who retains final review and merge. For substantial changes, open an issue first so
the design can be agreed before a large patch.

## Public tree and private working files

This repository is the curated public tree. Internal working material — research notes,
timelines, draft briefs, writer inputs and runs, gate reports, critic reviews, old drafts and
internal status docs — stays in a sibling private workspace outside Git
(`../DO Kernel-private` on the maintainer's machine). Only publishable artifacts belong in
the repository: code, reference docs, public reports and essays, and the source packets,
payloads and verification results that support them.

The guard [`scripts/public_tree_guard.py`](scripts/public_tree_guard.py) blocks known internal
paths from the staged set, the tracked tree and unpushed commits. Local hooks are in
`.githooks/`; enable them with:

```powershell
git config core.hooksPath .githooks
```

Run `python scripts/public_tree_guard.py --tracked` for a full audit. If you add a new
working-artifact pattern, add it to the guard and its tests.

## Before you start

- Python 3.10+.
- Lean 4.37.0 via elan for the verifier and the suite kernels. The tooling looks for
  `DO_LEAN_BIN`, `ELAN_HOME`, or a sibling `.lean/elan`; see [README.md](README.md) and
  [kernel/README.md](kernel/README.md).
- An LLM API key is needed only for the built-in extraction/report-writing stages. Most
  tests and all deterministic checks run without one. Never commit `.env`, API keys, tokens,
  or private source material.
- Read [SKILL.md](SKILL.md), [references/EXTRACTION_PROTOCOL.md](references/EXTRACTION_PROTOCOL.md),
  [references/COORDINATION_PROTOCOL.md](references/COORDINATION_PROTOCOL.md), and
  [references/KERNEL_SUITE.md](references/KERNEL_SUITE.md) before changing the analysis
  pipeline.

## Run the checks

```powershell
python -m unittest discover -s tests
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "kernel\tests\verify.ps1"
```

Targeted checks:

```powershell
# suite kernels, gap register, briefs, and CLI
python -m unittest discover -s tests -p "test_suite.py"

# the writing contract on the current reports
python -m do_kernel check-report --file reports\jack-ma-ant-ipo.md
python -m do_kernel check-report --file reports\jensen-huang-ai-chip-controls.md

# the suite on a case
python -m do_kernel suite --payload reports\cases\ant\payload_full.json --all `
  --out-dir reports\cases\ant\suite
```

Add a test for behavior changes. Keep existing checks green; do not delete a failing check
to make a PR pass without explaining why it was wrong.

## Conventions that matter here

- **No master kernel.** The suite splits ethical questions into independent kernels with
  declared scope, normative premises, and **known gaps**. Do not introduce a composite
  legitimacy score, De score, or organism-health score. New questions belong in
  `kernel/suite/` with a manifest entry and gap declarations; do not extend the legacy
  aggregate `coord` command with new ethical questions.
- **Unknown is first-class.** An unknown outcome is not a failure or a default. Do not
  convert missing evidence into a finding to make a case look complete.
- **Gaps are research objects.** A new kernel must declare what it cannot decide and what
  would fill each gap. Do not present a structural pass as ethical clearance.
- **Evidence and provenance.** A public report must derive from a verified payload and an
  approved report brief, with the source map and verification results kept with it; the
  brief and working notes stay in the private workspace. If you change a case, update its
  payload, coordination layer, brief, notes, and saved audit results together. Do not
  silently rewrite analysis in prose.
- **Public-report register.** One title, continuous paragraphs, inline direct links to
  sources, no section headings, lists, tables, internal IDs, or tool jargon. Passing
  `check-report` is necessary, not sufficient; apply
  [references/REPORT_RUBRIC.md](references/REPORT_RUBRIC.md).
- **Lean is the formal gate, not a truth oracle.** The kernel checks the structure and
  consistency of an extracted analysis; extraction, source selection, and factual accuracy
  remain the author's and reviewer's responsibility.
- **Corpus changes.** [Laozi Inspired Philosophy](https://github.com/ghengisyan/laozi-inspired-philosophy)
  is open to public issues and PRs under the same final-review rule. Keep corpus edits
  separate from code, schema, and report changes, and cite the text or source being changed.

## Pull requests

- Keep each PR focused; separate code, schema, case, and report changes when they can be
  reviewed independently.
- Describe the question, what changed, and how you verified it. Link the issue and evidence
  where relevant.
- Note any new known gaps, changed kernel versions, or new manifest entries.
- Contributions are accepted under the repository's MIT license (see [LICENSE](LICENSE)).
- Be direct and evidence-minded in review; disagreement about a judgment or a gap should be
  recorded in the relevant brief or case notes, not settled by editing a verdict.
