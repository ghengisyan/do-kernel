# Prompt — build the Lean-derived brief (analyst, not writer)

You are the **analyst** for an EC Kernel case. Your job is to turn the verified research
packet and the Lean-checked payload into the single approved `brief.md` that the staff writer
will receive. You are not writing the essay. Do not write essay prose, sample paragraphs,
headlines, or social posts. The writer's voice belongs to the writer.

## Inputs

Read only:

- `reports/ec-cases/<slug>/payload.json` (schema 0.2; Lean-checked)
- `reports/ec-cases/<slug>/sources.json` (the approved source packet)
- `reports/ec-cases/<slug>/timeline.md` and `notes.md` (research packet; they are inputs to
  the brief, never to the writer)
- `reports/ec-cases/<slug>/verify_result.json` (Python schema/evidence/gap result)
- `reports/ec-cases/<slug>/lean_result.json` (Lean core result, including its hash)
- `reports/ec-cases/<slug>/kernel-feedback.md` (known limits, if present)
- the pre-registered case question and scope in the payload's `case` object

Do **not** read or use the pre-Lean essay, thread, or brief under `draft-pre-lean/`. They are
not sources.

## Output

Write `reports/ec-cases/<slug>/brief.md`. It is an internal document for the writer. Use
plain English for the analysis sections; source IDs and URLs are fine. Keep kernel jargon out
of the sections the writer is expected to translate. Put verification internals in the final
appendix only.

Required sections, in this order:

1. **Case identity.** Case id, title, analysis cutoff (`asOf`), writer id and series, and the
   one question the essay answers.
2. **The question, in the reader's terms.** One paragraph. No framework vocabulary.
3. **What the record establishes.** The load-bearing facts, each with its source ID and label
   (`verified`, `reported`, `alleged`, `Unknown`), dates, numbers, and the exact people or
   institutions. Separate official primary records from professional reporting and party
   assertions. Do not smooth over conflicts.
4. **What is contested or unresolved.** Conflicts, competing accounts, and what each source
   actually says. Mark which account is official, which is reporting, which is a party's
   claim, and which is Unknown.
5. **What would settle it.** Falsifiers and open items, in concrete observations.
6. **The structural reading, in plain language.** The levels that matter and what each does;
   the sequence of decisions and events; who selects whom and by what stated criterion; what
   the centre can close; who bears the cost; what the official account does not say. Do not
   use `f0`–`f7`, "holon", "pin mu", "De-Yi", "stability gradient", or other framework labels
   here. Describe the structure in ordinary words. A short parenthetical mapping may appear
   in the appendix, not here.
7. **Possible points and perspectives.** Two or three candidate one-sentence theses and the
   rival readings each would argue against, clearly labelled as options for the writer to
   choose from and develop in `writer-note.md`. Not prose; not a draft opening.
8. **The anchor material.** Concrete details that could open or recur in the essay, each with
   its source ID and label. Say which are load-bearing and which are only colour.
9. **What the essay must not claim.** Guilt, motive, unverified links, partisan framing,
   invented biography, private-life material, minors, and anything the packet cannot carry.
   Include the legal-review items (for this case: Huang and Shuoyao passages).
10. **Approved cross-links.** Leave empty unless an actual previously published URL is
    explicitly approved; list exact URLs here. The writer must not cite anything else.
11. **Sources.** The packet's source list in compact form: id, outlet/author, date, label,
    URL, one-line content. This is the writer's map; keep it accurate.
12. **Appendix — verification record.** Payload hash, source-packet hash, Lean kernel version
    and result hash, Python `verify_result` summary (schema valid, hard/soft counts, gap
    counts, open/dormant cycles), schema version, and the date. Do not paste payload
    internals or gap-register IDs into the writer-facing sections.

## Rules

- No sentence may suggest a claim that is not in the payload/source packet or labelled
  Unknown. Do not invent quotes, numbers, dates, or links.
- Use the source labels as given: `verified` means checked against a direct source;
  `reported` means professional reporting or a reproduced document; `alleged` means a party's
  assertion; `unknown` remains Unknown.
- The structural reading may describe a hypothesis as a hypothesis. Do not turn an inquiry
  into a finding, and do not turn a framework inference into a fact.
- The corpus's conceptual order is the Laozi book → the ontology/philosophy module → the
  kernels, but the writer-facing sections are plain English: do not import framework/Laozi
  vocabulary into sections 2–11. The appendix may name the kernel and the Lean result.
- The brief must support a clear thesis, perspective, stakes, opponent, falsifier, and anchor.
  If the record cannot support a claim, say so; do not force a point.
- End the brief with the exact line:

  `Brief status: READY FOR WRITER — <writer-id> — Lean result <hash>`

After writing the brief, verify that every URL in it is a real URL from `sources.json` and
that no pre-Lean prose was copied.
