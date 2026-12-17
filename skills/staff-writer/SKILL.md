---
name: staff-writer
description: Run the repo-resident staff-writer step for an EC Kernel essay: fresh writer receives only the approved brief, source packet, writer guide, and sanity-checks gate.
---

# Staff writer

Use when an approved EC brief is ready. The writer is selected by `writers/staff.json`
(`lin-suwen` for The Plain Questions).

1. In the sibling private workspace (`..\DO Kernel-private`), prepare a clean writer
   directory containing **only** copies of the approved `brief.md`, the source packet
   `sources.json`, `writers/lin-suwen.md`, and `writers/sanity-checks.md`. The brief, writer
   note, drafts and gate output stay private; only passed, publishable files are copied to
   the public repo.
2. Start a fresh writer context with `writers/prompts/ec-essay.md`. The writer may read only
   those four files. No research chat, earlier essays, payload, or kernel files.
3. Stage 1: `writer-note.md` (thesis restating the brief's thesis, perspective, audience,
   stakes, opponent, falsifier, anchor, what will not claim). Stop for approval. The brief is
   the approved argument, not a menu; the writer may not silently choose another thesis.
4. Stage 2: after approval, `essay.md` and `thread.md` from scratch.
5. Run `scripts/writing_checks.py` and iterate until there are no automatic failures.
6. An independent critic runs `writers/prompts/ec-critic.md`. Fix or reject each blocking
   item, then record the critic's sensitive-claims/legal-risk flags (AI review, not a human
   legal opinion). No publication without explicit instruction.

Never give the writer the payload, `verify_result.json`, internal working notes, or another
case.
