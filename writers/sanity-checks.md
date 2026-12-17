# Writing gate — sanity checks for public essays

**Version:** 2026-12-17. This gate is part of the repository, not a style memo. It is run
mechanically by `scripts/writing_checks.py`, then applied by an independent critic and a human
editor. A green run is necessary, not sufficient.

The writer receives **only**: the approved `brief.md`, the approved `sources.json`, their
writer guide (`writers/<id>.md`), and this file. The writer's `writer-note.md`, `essay.md`,
and `thread.md` are checked here.

The method's conceptual order is **the Laozi book → the ontology/philosophy module → the
kernels** (see `CORPUS.md` and the companion corpus's `Author's Preface ReadFirst.md`). The
public essay is downstream of that lineage, but it does not cite the lineage as authority or
use its jargon; restate any needed idea in plain English.

## A. Context-window hygiene

The writer must not refer to other articles, other cases, or unpublished notes just because
they were in the brief's background or the model's context.

- **Allowed citations:** URLs in `sources.json`, plus any prior published series link
  explicitly approved in the brief. Nothing else.
- **Forbidden in the body:** unpublished notes (for example *What the Duke Sees*), earlier
  cases (Japan, Ant, Jensen, Liang) unless the brief explicitly approves a cross-link,
  "as I wrote earlier," "in a previous piece," "the corpus," internal IDs
  (`H12`, `PM3`, `C1`, `T1`, `E4`, `DY1`, `MS4`, `U1`, `S01`), and internal file names
  (`payload.json`, `verify_result.json`, `kernel_brief.md`, `kernel_ledger.md`, `brief.md`,
  `sources.json`, `notes.md`, `timeline.md`).
- **No process talk:** no "when I built the kernel," "the payload says," "the framework
  shows," "this analysis applies the EC kernel." A short plain-language methods note is
  allowed only if the brief requires one, with no internal IDs or file names.
- **Restate ideas in plain English.** If a framework idea is needed, translate it. If an
  unpublished note is essential, either publish it separately first or drop it.
- **Legitimate series cross-links** are allowed only when the brief explicitly approves the
  URL; the gate's URL allowlist is `sources.json` plus the brief.

Gate flags: `CONTEXT_UNKNOWN_URL`, `CONTEXT_PRIOR_CASE`, `CONTEXT_INTERNAL_FILE`,
`CONTEXT_PROCESS_TALK`, `CONTEXT_INTERNAL_ID`.

## B. Jargon and plain language

The public essay uses plain English. Technical terms belong in the brief, the payload, and
the kernel, not in the essay body. The reader may have never heard of Laozi or EC.

**Ban list (public body) unless an editor explicitly approves a defined exception:**
`holon`, `holonic`, `De-Yi`, `德一`, `pin mu`, `牝牡`, `stability gradient`, `央化`,
`macrosystemic consensus`, `macrosystemic because-field`, `f0`–`f7`/`f(4)`/`f6`, `selectee`,
`core selector`, `because-field` (the plain words are
"the range of explanations" or "who can do what"), `SISO`, `现象` / `现实` / `理论` / `论理`
untranslated, `The Duke Sees`, `EC Kernel`, `payload`, `gap register`, `schema 0.2`,
`f-cycle`, `nested stack`, `closure` as a kernel term, `f4-only`, `learning closure`,
`falsifier` as a table label, `de-Yi`, `holarchy`, `macro-organism`, `dyad`, `cybernetics`,
`ontology`. "Buyer of last resort" is an analogical financial term; quote it as "buyer of last
resort" and, if the piece needs it, explain it once in ordinary language: who can close the
contradiction and who pays.

- At most **one** Chinese or technical term in the body, defined in plain English at first
  use, and only if the piece cannot work without it. Prefer none.
- Do not quote or name-drop Laozi, the Daodejing, or the philosophy corpus as authority unless
  it is genuinely the subject.
- Prefer concrete verbs and nouns: "the party centre," "the selectors," "the variation," "the
  local growth model," "the bill," "the loop," "the official story," "the centre's map of
  reality" (only after definition).
- The gate checks the ban list and term count; the independent critic/editor judges whether the piece
  actually explains rather than name-drops.

Gate flags: `JARGON_BANNED`, `JARGON_TOO_MANY_TERMS`, `JARGON_UNEXPLAINED`.

### De and money: quote the metaphor

The **Sacred Ledger** thesis is that money is a proxy or trace of de, not de itself. The
publication must not collapse the proxy into the thing.

- When a financial term is used **analogically** for de or coordination, put it in quotation
  marks: "underwrite" / "underwriter", "bill", "buyer of last resort", "pay", "payment",
  "debt", "credit", "currency", "ledger", "price", "buy", "sell", "account", "balance",
  "capital", "surplus", "reserve".
- **Never** write "de is money", "de is a currency", "the market prices de", "de account",
  "de balance" or "de debt" — quoted or unquoted — as a definition. If the analogy is needed,
  say what is meant: money tracks or signals de-like trust; it is not de.
- Prefer non-financial verbs where possible: "carries the burden", "absorbs the
  contradiction", "bears the residual".
- **Literal finance stays unquoted.** A bank loan, an IPO underwriter, a tax or legislative
  bill, a collateral value is not an analogy; do not confuse the reader by quoting it.
  Quotation marks are the signal that the term is being used by analogy.
- The same caution applies to nearby financial metaphors when they could be read as literal
  cash; quote or explain them at first use.

Gate flags: `STYLE_DE_MONEY_CONFLATION` (failure), `STYLE_METAPHOR_UNQUOTED` (review flag for
unquoted "underwrite"/"bill"; the editor decides literal finance from analogy).

### Publication frame: byline, fictional AI author, repo link

Every public piece — including the thread file and DO reports — carries the same frame.

- After the title, the byline line: `By Lin Suwen (林素问)` for *The Plain Questions* pieces, or
  `By Kairos Vale` for DO reports / EC Commentary.
- End with a horizontal rule (`---` on its own line, preceded by a blank line) and the exact
  disclosure footer as one italic paragraph. Lin Suwen's footer:
  `*Lin Suwen (林素问) is a fictional pen name; the piece was written by an AI system, not a human. AI can make mistakes — verify claims against the linked sources. The framework, case packets, and writing pipeline are open source at [ghengisyan/do-kernel](https://github.com/ghengisyan/do-kernel); anyone can generate this kind of analysis.*`
  Kairos Vale's footer is the same with `Kairos Vale` in place of `Lin Suwen (林素问)`.
- For a thread file, put the byline after the title and the footer after the numbered posts.
- The byline and footer sit outside the body: they are not counted in the essay word count or
  the thread post character limits, and they are not scanned for banned jargon or source
  allowlisting. Do not omit, shorten or paraphrase the fictional-pen-name disclosure, the
  "AI can make mistakes" line, the "anyone can generate" claim or the GitHub link.
- Never claim a human wrote the piece. Do not turn the disclosure into a claim that the
  analysis is infallible; the footer says the opposite.

Gate flags: `FORMAT_BYLINE_MISSING`, `FORMAT_DISCLOSURE_MISSING`.

## C. Point and perspective

Before drafting, the writer writes `writer-note.md`. Required sections, all non-empty:

| Section | What it must say |
|---|---|
| **Thesis** | One sentence: the claim the essay defends. Not a topic, not a question, not "both sides." |
| **Perspective** | Who is speaking, from where, and why this writer is the one to say it. Not a neutral summary. |
| **Audience** | The smart reader who finds the subject opaque. |
| **Stakes** | What the reader should think or do differently; who bears the cost. |
| **What I am arguing against** | The conventional story or rival reading. |
| **What would change my mind** | Concrete observations that would falsify the claim. |
| **Anchor scene** | One concrete detail or receipt the essay opens from or returns to. |
| **What I will not claim** | No guilt, no motive, no unverified link. |

**The brief carries one approved thesis.** The brief must contain exactly one one-sentence
thesis and must not offer a menu of optional readings. The writer-note must restate that
thesis in the writer's own plain words; the essay must carry it through the middle. If the
writer thinks the thesis is wrong, the writer must flag that to the editor rather than silently
choose another one.

The critic rejects: no clear thesis; a thesis that drifts from the approved brief; a "both
sides" summary with no claim; framework exposition as the point; a topic with no stakes; a
thesis contradicted by its own evidence; a thesis that is only a question; no anchor; no
falsifier; an essay that reads as a chronology or fact summary rather than an argument.

Gate flags: `POINT_MISSING_NOTE`, `POINT_MISSING_THESIS`, `POINT_MISSING_SECTION`,
`POINT_THESIS_NOT_ONE_SENTENCE`, `POINT_NO_PERSPECTIVE`, `POINT_NO_FALSIFIER`,
`POINT_THESIS_DRIFT`, `BRIEF_MULTIPLE_THESES`.

## D. Evidence and ethics

- Every public claim maps to a source in the packet or is labelled Unknown. No
  context-window citations, no invented facts, quotes, numbers, or links.
- No "the kernel proves"; no guilt or motive as fact; no private-person targeting; no minors,
  death, or other protected content; Huang and Shuoyao passages require sensitive-claims
  review and recorded flags. The critic is an AI reviewer; this is not a human legal opinion.
- No "the record shows" if the record does not. No "learning" claim when the cycle is open.
  No partial IPO window stated as fact.
- Label verified / reported / alleged / Unknown the way the packet supports. Do not upgrade
  reported to verified. Do not treat an inquiry as a finding.
- **Unknown means the record does not resolve it, not that the search did not.** Before
  writing Unknown (or a "status conflict"), check the most recent primary record. Two
  documents dated weeks apart are not a contradiction if something changed in between:
  state the change and its date. A stale title or a stale search summary is not an open
  question. If a fact is settled by a company filing, official notice, court document or
  transcript, report it as fact and cite it.
- No legitimacy score, De score, or composite verdict.

Gate flags: `EVIDENCE_KERNEL_PROVES`, `EVIDENCE_GUILT_AS_FACT`, `EVIDENCE_UNKNOWN_AS_FACT`,
`EVIDENCE_URL_NOT_IN_PACKET`.

## E. Process and format

- One title, continuous prose, one essay. No headings inside the body, no bullet lists, no
  tables, no separate source list, no footnotes, no internal IDs, no status footer.
- 1,800–2,400 words (body, excluding the title; markdown link URLs are not counted).
- No generic AI cadence, no fake intimacy, no purple prose, no listicle, no stacked rhetorical
  questions, no real ending missing.
- Thread: 8–10 posts, each ≤280 characters including any t.co link, no link in the opening,
  no jargon, labels and Unknown carried over. A non-opening post may carry `[ESSAY]` as the
  essay-link placeholder; it is replaced only after publication and is a review flag before
  then. The thread file is a title line followed by a numbered list, one post per item.

Gate flags: `FORMAT_TITLE`, `FORMAT_HEADINGS`, `FORMAT_LISTS`, `FORMAT_LENGTH`,
`FORMAT_THREAD_COUNT`, `FORMAT_THREAD_LENGTH`, `FORMAT_THREAD_OPENING_LINK`,
`FORMAT_THREAD_PLACEHOLDER`, `FORMAT_PROCESS_TALK`.

### AI writing ticks (hard failures where marked)

The essay must read like an argument written by a person, not a model summarizing a dossier.
The following are failures or review flags:

- **Antithetical templates (failure):** "not X but Y", "This is not a verdict; it is a
  summary", "It is not A. It is B.", "the question is not X; the question is Y", "was never
  the problem. The problem was".
- **Stock scaffolding (failure/review):** "The dramatic rival…", "The quieter rival…", "The
  quieter temptation…", "That readout contains the episode in miniature", "The overlap of
  dates is why…", "The record can answer a narrower set of questions", the repeated
  "It can say… It cannot say…" frame, "This is a claim about…, not a verdict", "not proof of",
  "a boundary to be named", "not a riddle to be solved with a favourite motive".
- **Over-hedging (review):** repeating "this is not a finding of guilt", "not proof of",
  "Unknown" or "the record does not" in every paragraph. Label the key claims once, then
  argue.
- **Stock AI phrases (review/failure at the critic):** "at its core", "ultimately", "crucially",
  "significantly", "more than just", "not just", "in conclusion", "delve", "tapestry",
  "landscape", "pivotal", "moreover", "furthermore", "navigate", "unpack", "underscores",
  "testament", "seamless", "transformative", "it is worth noting", "it is important to note".

The writer should state the positive claim directly, use concrete dates, names, amounts and
verbs, vary sentence length, and end paragraphs by advancing the argument. The gate flags
these patterns; the critic judges whether the prose still reads like a summary or a list of
disclaimers.

## F. Gates after the mechanical check

1. **Independent critic + fact-check** (`writers/prompts/ec-critic.md`): thesis, perspective,
   evidence mapping, labels, plain-language reader test ("can a framework-naive reader retell
   the case?"), overclaim, fairness to the actor treated as legitimate, the Unknown, the
   falsifier, and the absence of context leakage. The critic is independent of the writer.
2. **Sensitive-claims/legal-risk check (independent AI critic)**: especially Huang and
   Shuoyao passages; confirm legal status at the cutoff; confirm no post-cutoff change in
   facts; record flags. This is not a human legal opinion; there is no separate human
   legal/editorial reviewer in this operation.
3. **Publication**: only with the user's explicit approval, only through the approved publish
   path, no auto-post, no auto-schedule, no credentials in the repo.

## Running the mechanical gate

```powershell
$private = "..\DO Kernel-private"
python scripts\writing_checks.py `
  --writer-note "$private\reports\ec-cases\<slug>\writer-note.md" `
  --essay "$private\reports\ec-cases\<slug>\essay.md" `
  --thread "$private\reports\ec-cases\<slug>\thread.md" `
  --brief "$private\reports\ec-cases\<slug>\brief.md" `
  --sources reports\ec-cases\<slug>\sources.json `
  --writer writers\lin-suwen.md `
  --out "$private\reports\ec-cases\<slug>\writing_checks.json"
```

The script writes a JSON report with `passed`, `failures`, `reviewFlags`, and per-check
details. Exit `0` = no automatic failure; exit `1` = at least one failure. Review flags are
not passes: the critic/editor still decides.

The writer-note, brief, essay/thread drafts and gate report live in the sibling private
workspace (`..\DO Kernel-private`), not in this repo. Only checked, publishable artifacts
are copied here.
