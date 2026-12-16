# EC story prompt — {candidate_id}

**Candidate:** {candidate_title}  
**URL:** {candidate_url}  
**Source:** {candidate_source}  
**Date:** {date}  
**Case folder:** `{case_dir}`

You are running the **alpha** EC research-to-report loop for DO Kernel. The goal is a
source-grounded, auditable explanation of a public claim, not a hot take. The content wave
is low-broadcast: use native receipts on X/Threads and a weekly Substack essay. Nothing is
published until a human approves.

## 0. Kill test (do this first)

Read the candidate and at least one primary source. Ask: **is there a documented,
two-sided contradiction between a public promise and an execution trace, with a named
buyer (or a demonstrated absence of one) and a real residual?** If not, write
`KILLED.md` with one paragraph and stop. Do not force a case. The method is allowed to say
"no piece today."

## 1. Research packet

Create in the case folder:

- `research-notes.md` — verified facts, source statuses, conflicts, what the record does
  not show, sensitive-case notes, and the case for/against the thesis.
- `sources.json` — direct URLs; `D*` for declared texts, `T*` for traces; mark
  verified/truncated/paywalled.
- `candidate.json` — the candidate as received.
- A **falsifier list**: what evidence would change the reading.

Prefer primary sources: official transcripts, court/agency documents, filings, data
releases, audited reports. Use reporting for traces and context. Do not repeat a claim that
appears only in a search snippet; mark it.

## 2. Payload and audit

Build `payload_full.json` with:

- claims (linked to sources; units; Pattern/Law; confidence; no 100% Pattern claims unless
  the evidence warrants it);
- inference steps only where the source actually infers;
- welfare positions (declared promise, actual mechanism, upside capturer, loss absorber,
  funded underwriter);
- a coordination layer: holons, contradictions (buyer of last resort, resolution,
  performance, self-audit, evidence), promise ledger, De-Yi assessments.

Run from the repository root:

```powershell
python -m do_kernel verify --payload reports/cases/<slug>/payload_full.json --output reports/cases/<slug>/verify_result.json
python -m do_kernel coord --payload reports/cases/<slug>/payload_full.json --output reports/cases/<slug>/coord_result.json
python -m do_kernel suite --payload reports/cases/<slug>/payload_full.json --all --out-dir reports/cases/<slug>/suite
```

Fix structural violations. **Unknown is not failure.** Do not convert an Issued promise
into a default, or an Unknown test into a fail.

## 3. Brief and report

- Write `brief.md` (or generate and annotate) with the thesis, contradictions, holons,
  promise ledger, tests, limits, paragraph plan, source map, and writer guardrails.
- Write `report.md` (1,500–1,900 words) in the flagship voice, one title, continuous
  paragraphs, inline source links, no internal IDs or audit vocabulary.
- Run `python -m do_kernel check-report --file reports/cases/<slug>/report.md`.
- Have an **independent critic** apply `references/REPORT_RUBRIC.md` (G1–G10) and the
  sensitive-case rules. Record the review in `critic-review.md`; fix real errors.
- For a death, crime, trial, minor, or vulnerable person: no names of minors, no motive
  speculation, no graphic detail, no guilt assertions, no "state did nothing" or
  "the movement failed" overclaims. The record wins.

## 4. Story scope and philosophy reference

Write `story-scope.json` (see `reports/cases/*/story-scope.json` and the schema in
`do_kernel/story_scope.py`). It must name the scale, kernels, new axis, philosophy
references, kernel proposals, and falsifiers. Then regenerate:

```powershell
python -m do_kernel story-scope --cases-dir reports/cases `
  --philosophy-repo "..\Laozi Inspired Philosophy" `
  --out reports/story-scopes.json `
  --markdown "..\Laozi Inspired Philosophy\Story Scopes.md"
```

## 5. Delivery to the publisher

Write a `queue-item.json` for the publish queue:

- `kind`: `receipt` (daily, 150–400 words) or `anchor` (weekly essay, 1,500–1,900 words).
- `status`: `draft` until reviewed; `ready` when a human has approved.
- `approval`: `human` by default; `auto` only for an explicit, pre-approved receipt.
- For an anchor: `substack` with `title`, `body_path` (the report), `mode: draft`.
- For a receipt: `text` (native X/Threads; no link in the opening post at low broadcast).
- `source_case`, `report`, `link`, `publish_at`.

Do not post or publish from the research step. Return a concise summary: thesis,
contradictions, intended finding, what is Unknown, the critic's sign-off, and the queue item
path.

## House rules

- Cite direct URLs, not search-result pages.
- No claim of delivery before it occurs; no "cash benefits delivered" style errors.
- Separate buyer of last resort, loss absorber, residual bearer, and funded underwriter.
- Do not name minors; do not speculative-attribute motive or race; do not turn a death into
  campaign content.
- The kernel checks structure, not truth. An independent critic and a human editor are part
  of the method.
