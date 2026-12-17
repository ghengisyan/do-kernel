# Status: alpha

**Version:** 0.1.0 (alpha)  
**As of:** 2026-12-16

**One repository, two kernels (17 December 2026):** DO Kernel (0.1.0) and EC Kernel
(0.2.0, schema 0.2) now live in this repository; package version 0.2.0. EC status, its
beta criteria and its own known gaps are in [`docs/ec/STATUS.md`](docs/ec/STATUS.md).

The EC Kernel has a Lean 4 structural core under `kernel/ec/` (nested asynchronous f-cycle
and pin-mu selection) and a Python oracle under `ec_kernel/` (schema validation, evidence,
gap register, the other keyword modules, brief/ledger). The remaining EC modules are not yet
formalized in Lean; no "Lean complete" claim is made. The required essay order is
**Lean → brief → fresh staff writer → writing gate → independent critic → human review**;
see [`writers/README.md`](writers/README.md) and [`writers/sanity-checks.md`](writers/sanity-checks.md).
The pre-Lean Chen Jining drafts are archived and must not be published.

**Chen Jining rebuild state (17 Dec 2026, v2):** the first Lean-first attempt (v1) was rejected
by the user as a fact-dossier brief and a summary-like essay with AI ticks and is archived
under `reports/ec-cases/chen-jining/draft-superseded-v1/`. The v2 rebuild has a clean Lean core
(scope `nested_loop` + `pin_mu`), a clean Python oracle (0 hard, 0 soft, 81 gaps), a 30 KB
one-thesis Lean/philosophy-derived brief, a fresh staff-writer `writer-note.md` /
`essay.md` / `thread.md` (2,269 words), a passing writing gate, and an independent
critic/fact-check `PASS` (confirmed by post-copyedit, post-style and post-publication-frame addenda). **Mandatory human
legal/editorial review is outstanding; nothing has been published, scheduled, or pushed.** See
[`reports/ec-cases/chen-jining/README.md`](reports/ec-cases/chen-jining/README.md).

DO Kernel is a **research prototype**. The interfaces, report schemas, kernel-set composition,
and distribution pipeline may change without notice. Nothing in this repository is a
production service, a legal or investment opinion, or a guarantee of correctness.

What the kernel does:
- checks the **structure, completeness and evidence discipline** of a submitted audit;
- runs a Lean 4 verifier over the audit payload and the optional coordination layer;
- builds a report brief and checks a public report against a writing contract.

What it does not do:
- it does not prove the sources true, the institution legitimate, the accused guilty, or the
  policy just;
- it does not assign a De score or a legitimacy score;
- it does not replace an independent critic, a human editor, or legal/ethical review;
- it does not guarantee that a published report is right. **The record wins.**

The `ec/` distribution pipeline is even earlier: it is an **alpha agent-in-the-loop** system.
Distribution mechanics are tested; the research/critic/editorial layer remains human-supervised
until the alpha gates in `ec/README.md` are met.

**Beta exit criteria (informal, not a contract):**
1. At least 20 published case reports with an independent critic sign-off and a corrections
   rate that is measured and falling.
2. A stable report/schema version with a migration note for breaking changes.
3. Reproducible distribution runs for X, Threads and Substack across at least four weeks,
   including re-login and failure recovery.
4. At least two independent authors using the method under their own names, with review.
5. The public story-scope index and kernel proposals cycle back into the philosophy corpus
   without breaking prior cases.

Until then: **treat everything here as alpha.** If you cite it, cite the case and the audit;
do not cite the tool as an authority.
