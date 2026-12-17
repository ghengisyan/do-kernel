# EC Kernel cases

An EC case lives under `reports/ec-cases/<slug>/`. The same repository holds the DO cases
under `reports/cases/`; the two case families are separate and are not averaged.

## Required order

```
research packet -> payload -> Lean EC kernel passes
  -> approved brief -> writer-note -> essay + thread
  -> writing gate -> independent critic + fact-check
  -> sensitive-claims/legal-risk flags recorded -> publish only on explicit instruction
```

**Do not draft an essay before the Lean kernel passes and the brief is approved.**

## Files in a case directory

| File | Purpose |
|---|---|
| `sources.json` | The approved source packet: direct URLs, dates, outlets, labels, conflicts, falsifiers, open items. |
| `timeline.md` | Dated chronology with source labels. |
| `notes.md` | Research and analysis packet (internal; never given to the writer). |
| `payload.json` | EC payload, schema 0.2; the input to both the Lean core and the Python oracle. |
| `build_payload.py` | Reproducible payload builder, where the case has one. |
| `verify_result.json` | Python oracle result: schema, evidence, gap register, counts. |
| `lean_result.json` | Lean core result wrapper: payload hash, Lean result hash, findings. |
| `kernel_brief.md`, `kernel_ledger.md` | Deterministic Python internal brief and claim ledger. |
| `kernel-feedback.md` | What using the kernel taught the case team; schema/check gaps. |
| `brief.md` | The approved Lean-derived brief the writer receives. It carries the Lean result hash and the Python verify reference. |
| `writer-note.md` | The writer's thesis, perspective, audience, stakes, opponent, falsifier, anchor, and what will not be claimed. Required before the essay. |
| `writer-input/` | The clean writer bundle: copies of `brief.md`, `sources.json`, `writers/lin-suwen.md`, `writers/sanity-checks.md`; the only files the writer receives. |
| `writer-run/` | The writer's in-progress `writer-note.md`, `essay.md`, `thread.md`, and gate output. Moved to the case root after editorial approval. |
| `essay.md`, `thread.md` | The public artifacts after the writer has passed the gate and the critic. Not posted to a publication channel; publication is a separate action. |
| `writing_checks.json` | The mechanical writing-gate report. |
| `draft-pre-lean/` | Archived pre-Lean drafts. **DO NOT PUBLISH.** |
| `draft-superseded-v1/` | An iteration rejected by the editor/user (case-specific). **DO NOT PUBLISH.** |

Reviews live under `reviews/ec/` (shared across EC cases). Pre-Lean reviews are historical;
the current critic review for a case is named `reviews/ec/critic-<slug>.md`.

## Commands (from the repository root)

```powershell
python -m ec_kernel verify --payload reports\ec-cases\<slug>\payload.json --out reports\ec-cases\<slug>\verify_result.json
python scripts\ec_verify.py --payload reports\ec-cases\<slug>\payload.json --out reports\ec-cases\<slug>\lean_result.json
python -m unittest discover -s ec_tests
```

The writing gate and writer prompts are documented in `writers/README.md` and
`writers/sanity-checks.md`.
