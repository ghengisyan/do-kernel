# Staff writers

This repository ships its writers. Every public essay names a writer from
[`staff.json`](staff.json); that writer's guide, the writing gate, and the prompt templates are
part of the repository. There are no ad-hoc author notes outside `writers/`.

## Roster

| id | Name | Series / beat | Public? | Kernel |
|---|---|---|---|---|
| `yan-yan` | Yan Yan | Framework architect; kernel proposals and formalism | No — internal voice only | Both |
| `kairos-vale` | Kairos Vale | **EC Commentary** and DO Kernel public reports; "cold ledger, warm blood"; male | Yes | DO |
| `lin-suwen` | Lin Suwen / 林素问 | **The Plain Questions — EC Kernel Essays**; institutional diagnostician; calm, clinical, exact; female | Yes | EC |

The series, methods, and bylines are separate. EC Commentary is the DO Kernel distribution
series with Kairos Vale; The Plain Questions is the EC Kernel essay series with Lin Suwen. An
EC Kernel essay never carries a Kairos Vale byline and EC Commentary is never its series label.

## The order of work

```
research packet -> payload -> Lean EC kernel passes -> approved brief
  -> writer-note (thesis, perspective, stakes) -> essay + thread
  -> writing_checks.py -> independent AI critic + fact-check
  -> sensitive-claims/legal-risk flags recorded -> publish only on explicit instruction
```

**No essay is drafted before the Lean EC kernel passes and the brief is approved.** Drafts
and internal working briefs are not part of this public repository.
This is an AI-run operation: there is no separate human legal/editorial reviewer. The
reviewer's legal/editorial flags are sensitive-claims risk annotations, not a lawyer's sign-off.

**The brief is the argument; the writer is the translator.** A brief must be short and
pointed: one thesis, one central finding, the Lean-verified structure and the philosophy
spine, the buyer/residual analysis, and the writer instructions. It is not a fact dossier and
not a menu of optional readings. It gives the writer the point; the writer owns the voice, the
anchor scene, the paragraph rhythm, and the public translation. The writer-note must restate
the brief's thesis; the essay must carry it through the middle. If the writer thinks the
thesis is wrong, the writer flags it to the editor rather than substituting another.

The writing gate also treats antithetical templates ("not X but Y", "This is not a verdict;
it is a summary"), stock scaffolding ("the dramatic rival", "the record can answer a narrower
set of questions", "a boundary to be named"), and stock AI phrases as failures or review
flags. The point is a human argument, not a model summarizing a dossier.

**House style for both public writers — the Sacred Ledger rule.** Money is a proxy or trace
of de, not de itself. At publication level, do not conflate them. Quote analogical financial
terms ("underwrite" / "underwriter", "bill", "buyer of last resort", "pay", "debt", "credit",
"currency", "ledger", "price", "buy", "sell", "account", "balance", "capital", "surplus",
"reserve") when they
describe de or coordination. Never write "de is money", "de is a currency", "the market prices
de", "de account" or "de balance". Literal finance — a bank loan, an IPO underwriter, a
legislative bill — stays unquoted; the quotation marks signal the analogy. Prefer
non-financial verbs ("carries the burden", "absorbs the contradiction", "bears the residual").
See `writers/sanity-checks.md` §B and both writer guides.

**Publication frame (both series).** Every public piece opens with the title and then its
byline (`By Lin Suwen (林素问)` or `By Kairos Vale`), and ends with a `---` line and this
disclosure footer as one italic paragraph:
`*<Name> is a fictional pen name; the piece was written by an AI system, not a human. AI can make mistakes — verify claims against the linked sources. The framework, case packets, and writing pipeline are open source at [ghengisyan/do-kernel](https://github.com/ghengisyan/do-kernel); anyone can generate this kind of analysis.*`
The same byline/footer frame applies to thread files (byline after the title, footer after
the numbered posts). Byline and footer are not part of the essay word count or thread post
character limits; do not abbreviate the fictional AI author disclosure, “AI can make
mistakes,” or the repository link. See `writers/sanity-checks.md` §B.

## What a writer receives

Exactly four things, in a fresh context:

1. the approved `brief.md` for the case;
2. the approved `sources.json` source packet;
3. `writers/<writer-id>.md` (this directory);
4. `writers/sanity-checks.md` (the gate).

The writer does **not** receive the research conversation, earlier essays, other cases, the
payload, kernel code, `verify_result.json`, `kernel_brief.md`, `kernel_ledger.md`, or
unpublished working notes. Ideas from the framework must be restated in plain English. See
the gate's "Context-window hygiene" section.

## Files

| File | What it is |
|---|---|
| `staff.json` | Machine-readable roster: id, byline, series, beat, register, constraints, pipeline order. |
| `yan-yan.md` | Internal framework/architect voice and constraints. |
| `kairos-vale.md` | DO public voice and EC Commentary register. |
| `lin-suwen.md` | EC Kernel public voice, the only byline for The Plain Questions. |
| `sanity-checks.md` | The writing gate: context hygiene, jargon, point and perspective, evidence and ethics, format, thread, process. |
| `prompts/ec-brief.md` | Prompt template for turning a Lean-verified payload + source packet into the approved brief. |
| `prompts/ec-essay.md` | Prompt template for the fresh-context staff-writer step. |
| `prompts/ec-critic.md` | Prompt template for the independent critic and fact-check. |

Repo-resident agent skills that wrap this flow live under `skills/`:
`ec-research`, `ec-kernel`, `staff-writer`, and `ec-publish`.

## Commands

Internal working artifacts live outside this repository, in the sibling private workspace
(`..\DO Kernel-private` by default; `DO_KERNEL_PRIVATE` overrides it). Briefs, writer-input
bundles, `writer-note.md`, essay/thread drafts, gate reports and reviews belong there. The
public repo keeps only publishable artifacts, such as a finished case's `essay.md`,
`thread.md`, `sources.json`, `payload.json`, `verify_result.json` and `lean_result.json`.
The public-tree guard and hooks block internal paths; see `CONTRIBUTING.md`.

Run the writing gate after the writer produces `writer-note.md`, `essay.md`, and `thread.md`:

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

Exit code `0` means no automatic gate failed; review flags still require the independent
critic/editor. Exit code `1` means at least one automatic gate failed.

## Provisional names

Lin Suwen / 林素问, Kairos Vale, and the series label are working names. Renaming is a one-place
change in `staff.json`, the relevant writer guide, and the case metadata; the method and the
work do not change. Lin Suwen is a pen name, not a claimed biography.
