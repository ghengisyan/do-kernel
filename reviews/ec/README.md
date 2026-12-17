# EC reviews

- **Review model (current):** all reviewers are AI agents. The writing gate and independent
  critic/fact-check are the verification layer. "Legal/editorial flags" in reviews are
  sensitive-claims/legal-risk annotations, not a lawyer's sign-off, and there is no separate
  human legal/editorial reviewer in this operation. Historical references to a "human legal
  check" or human gate are superseded.

- `critic-chen-jining.md` — independent critic review of EC Kernel 0.1.0 and the first EC
  case (r1). It was written before the Lean-first rebuild; it is a historical artifact and
  is **not** a publication clearance for any essay.
- `critic-re-review.md` — the pre-Lean re-review (r2). Its "publish after human legal check"
  sign-off was on the Python-kernel-first draft and is superseded by the architecture
  correction. Do not treat it as current approval.
- `kernel-response.md` — the kernel's item-by-item response to the r1 review.
- `lead-response.md` — the pre-Lean P1–P4 fixes record.
- `critic-chen-jining-lean-r3.md` — **superseded** review of the v1 Lean-first attempt. Its
  `PASS` applied to a brief the user rejected as a fact dossier and an essay the user rejected
  as a summary with no point. It is historical and not clearance for the current case.
- `critic-chen-jining-lean-r4.md` — **current** independent critic/fact-check for the v2
  rebuild. Verdict `PASS`, no blocking items, with post-copyedit, post-style and post-publication-frame addenda confirming
  `PASS` after the non-blocking precision/copy edits. Its legal/editorial flags are
  sensitive-claims risk annotations from an AI critic, not a human legal opinion. The review
  does not itself publish.

New reviews use `writers/prompts/ec-critic.md` and are written as `critic-<slug>.md`. A
current critic review must name the exact files and hashes it reviewed, check the approved
brief and source packet, and return `PASS`, `REVISE`, or `REJECT`. It never publishes.

For the Chen Jining rebuild, the pre-Lean file names are kept, so each iteration uses a
distinct name. The current review is `critic-chen-jining-lean-r4.md`. Never overwrite a
historical review.
