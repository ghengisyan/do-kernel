# Rebuild note — one repo, Lean first, staff writers baked in

**17 December 2026.** The user corrected the architecture and the order of work:

- DO Kernel and EC Kernel must be **one repo**.
- The repo must come with its **staff writers baked in**.
- The EC kernel must be built **in Lean before** the essay.
- The required shape is **Lean → brief → human writing**.
- The writing step needs sanity checks for context-window leakage (do not cite another
  article just because it is in context), framework/Laozi jargon ordinary readers cannot
  understand, and a clear point and perspective.

## What changed

- The EC Kernel repository was folded into the DO Kernel repository. Its history is preserved
  in tag `ec-kernel-premerge` and in `docs/ec/ec-kernel-history.bundle`; see
  [`MERGE-NOTE.md`](../../MERGE-NOTE.md).
- The Lean 4 structural core lives in `kernel/ec/ECChecker.lean`. It covers the nested
  asynchronous f-cycle core and pin-mu selection and is differentially tested against the
  Python oracle. The other EC modules remain Python-only; there is **no "Lean complete"**
  claim.
- The Python package `ec_kernel/` remains the schema/evidence/gap-register/brief/ledger
  implementation and the differential oracle. `scripts/ec_verify.py` runs the Lean core and
  writes the hashed `lean_result.json`.
- The staff writers are repository-resident: `writers/staff.json`, the voice guides
  (`lin-suwen.md`, `kairos-vale.md`, `yan-yan.md`), the prompts under `writers/prompts/`, and
  the gate `writers/sanity-checks.md`. The mechanical gate is `scripts/writing_checks.py`.
- The pre-Lean Chen Jining essay, thread, brief, author note and public-report copy were moved
  to [`reports/ec-cases/chen-jining/draft-pre-lean/`](../../reports/ec-cases/chen-jining/draft-pre-lean/).
  They are not publishable and are not inputs to the rewrite.

## Required order

```
research packet -> payload -> Lean EC kernel passes -> approved brief
  -> writer-note -> essay + thread -> writing gate
  -> independent AI critic + fact-check -> sensitive-claims/legal-risk flags recorded
  -> publish only on explicit instruction
```

No essay is drafted before the Lean kernel passes and the brief is approved. The brief includes
the Lean result hash and the Python `verify_result` reference.
This is an AI-run operation: there is no separate human legal/editorial reviewer. The critic's
legal/editorial flags are sensitive-claims risk annotations, not a lawyer's sign-off.

See [`reports/ec-cases/README.md`](../../reports/ec-cases/README.md),
[`writers/README.md`](../../writers/README.md), and
[`writers/sanity-checks.md`](../../writers/sanity-checks.md).

The conceptual order of the corpus remains **the Laozi book → the ontology/philosophy module
→ the kernels**; see [`CORPUS.md`](../../CORPUS.md) and the companion corpus's `Author's
Preface ReadFirst.md`. The rebuild changes the tool architecture, not that order.
The DO Kernel is the 1P contract compiler designed in `What to use DO kernel for.md`,
`Kernel Sample version 2.md`, `kernel code part 2.md` and `Kernel Part 3.md`; the EC Kernel is
the sibling coordination-cycle compiler. Both are translations of the Laozi worldview into
contemporary institutions. See [`What to use EC Kernel for.md`](<../../What to use EC Kernel for.md>)
and [`docs/ec/FRAMEWORK.md`](FRAMEWORK.md).

## Outcome (17 December 2026)

- `kernel/ec/ECChecker.lean` compiles and returns clean on the template and the Chen Jining
  payload; it covers all 68 registered `nested_loop` + `pin_mu` codes. The differential test
  is green against the Python oracle.
- The Chen payload is clean in Lean (`nested_loop` + `pin_mu`) and clean in the Python oracle
  (0 hard, 0 soft; 81 gaps). `lean_result.json` is recorded.
- The first Lean-first brief and essay (v1) were rejected by the user as an 82 KB fact
  dossier and a summary with no point. They are archived under
  `reports/ec-cases/chen-jining/draft-superseded-v1/` and are not current.
- The v2 brief is the 29,970-byte, one-thesis Lean/philosophy-derived reading. The fresh Lin
  Suwen writer produced `writer-note.md`, `essay.md` (2,269 words) and `thread.md` (10 posts)
  from the approved brief and source packet only. The mechanical gate passed (one expected
  `[ESSAY]` placeholder flag); the independent critic/fact-check is `PASS` with no blocking
  items, confirmed after copy edits, the Sacred Ledger style pass and the publication-frame check.
- **Review model:** the independent critic/fact-check is AI, and its legal/editorial flags are
  sensitive-claims risk annotations, not a human legal opinion. There is no separate human
  legal/editorial reviewer. The repository is public and has been pushed; the essay has not
  been posted to any publication channel or scheduled.
