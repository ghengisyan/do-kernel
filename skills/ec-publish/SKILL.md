---
name: ec-publish
description: Publish or schedule EC Kernel essays only after the full gate, and use the EC Commentary distribution pipeline without auto-posting.
---

# EC publish

Use only after an EC Kernel essay has passed:

1. Lean EC kernel + Python verification, approved brief;
2. `writer-note.md`, `essay.md`, `thread.md`;
3. `scripts/writing_checks.py` with no failures;
4. independent critic verdict `PASS` (or all blocking items fixed and re-reviewed);
5. sensitive-claims/legal-risk flags recorded by the independent AI critic (Huang/Shuoyao
   passages where relevant);
6. explicit publication instruction.

Publication mechanics live in the DO Kernel distribution pipeline under `ec/` (see
`ec/README.md`, `ec/GROWTH.md`, and the EC Commentary commands). The EC Kernel essay series
*The Plain Questions* is separate from EC Commentary and carries Lin Suwen's byline.
Drafts, writer inputs, gate reports and critic reviews stay in the private workspace; only
the publishable essay, thread, public evidence and code belong in this repository.

- Replace `[ESSAY]` only after the essay URL exists.
- Do not auto-post, auto-schedule, or store credentials in the repo.
- Keep provenance: payload hash, Lean result hash, verify result, brief, critic sign-off,
  explicit publication instruction, published URLs, and corrections.
- If a gate fails because the analysis is wrong, fix the payload/brief and re-render; do not
  patch the analysis in prose.
