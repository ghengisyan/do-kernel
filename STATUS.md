# Status: alpha

**Version:** 0.1.0 (alpha)  
**As of:** 2026-12-16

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
