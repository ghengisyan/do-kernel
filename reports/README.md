# Public reports

These are the user-facing reports. Each is written from an approved internal **report
brief** built from a verified payload, the core audit, the optional coordination audit,
and the source map. The staged process is:

**verify → coord → brief → report --brief → check-report → rubric**

The protocols are [references/REPORT_PROTOCOL.md](../references/REPORT_PROTOCOL.md),
[references/COORDINATION_PROTOCOL.md](../references/COORDINATION_PROTOCOL.md),
[references/PHILOSOPHY_BRIEF.md](../references/PHILOSOPHY_BRIEF.md), and
[references/REPORT_RUBRIC.md](../references/REPORT_RUBRIC.md).

## Current reports

- [The 80% and the 98%: Ant's Promise and the State That Closed the Contradiction](<jack-ma-ant-ipo.md>) —
  Jack Ma's Bund Summit speech, the suspended Ant Group IPO, and the 2020–2023 platform-finance
  rectification. The state is analysed as the buyer of last resort (not the insurer or loss
  bearer); the promise/redemption ledger separates principal returned from listing gain and
  delivers explicit Unknowns about access and post-2023 outcomes. Dossier:
  [cases/ant/](cases/ant/).
- [The Missing Buyer of Last Resort: AI's Tail Risk and the State That Only Makes Rules](<jensen-huang-ai-chip-controls.md>) —
  Jensen Huang, Dario Amodei, export controls and the AI buildout. The essay distinguishes the
  buyer of last resort from the loss absorbers, residual bearers and funded underwriter, finds
  no named buyer for the tail-risk contradiction, and treats the buildout as a new organ whose
  feedback loop is incomplete. Dossier: [cases/jensen/](cases/jensen/).

Both reports pass `check-report` and were reviewed against
[references/REPORT_RUBRIC.md](../references/REPORT_RUBRIC.md) by independent critics. Both
reviews returned every editorial gate passing and signed off for publication; the Ant review
was a 10/10 pass and the Jensen review closed its remaining G5/G10 items on the final text.
The Jensen dossier is a structured reconstruction (see its notes), not a canonical
multi-source audit; the report says so in plain language.

## Kernel-suite pilot

Both case dossiers also have a four-kernel pilot under `cases/<slug>/suite/`:

- [Ant suite](cases/ant/suite/) — all four kernels structurally clean; 30 gaps (22 static
  manifest gaps + 8 case-specific Unknown De-Yi tests).
- [Jensen suite](cases/jensen/suite/) — holon, promise and De-Yi structurally clean;
  contradiction reports `UnassignedBuyerOfLastResort` on X0; 29 gaps (22 static + 7
  case-specific Unknowns).

Each suite directory contains per-kernel JSON results, a `gap_register.json`, a snapshot of
the manifest, `suite_result.json` (no composite verdict), and one deterministic brief per
kernel under `briefs/`. The suite is the multi-kernel research architecture described in
[references/KERNEL_SUITE.md](../references/KERNEL_SUITE.md). These pilot passes do not yet
replace the current reports; a multi-brief synthesis and final report are the next step.

## Provenance

- **Ant:** core payload and coordination layer in [cases/ant/payload_full.json](cases/ant/payload_full.json);
  `verify_result.json` records `f6_Now`, 16/17 valid claims, 3 unmarked box shifts, 1 stripped
  unit, 5 unfunded positions, risk score 22; `coord_result.json` records 20 holons, 3
  contradictions, 8 promises, 4 De-Yi assessments, 8 Unknown tests and no structural
  violations. The original working paper's canonical run is
  `run-20261216-062327-d7ba`; this report renders the extended case payload and brief rather
  than replacing that run in the database.
- **Jensen:** no canonical source-audit run exists. The core and coordination payloads in
  [cases/jensen/](cases/jensen/) are a structured dossier reconstructed from the historical
  working paper and direct sources; `verify_result.json` and `coord_result.json` record the
  formal checks. The report discloses the reconstruction in its limits. A multi-declared-source
  re-audit is recommended before treating it as a source-verified audit; the minimal source
  packet and falsifiers are in [cases/jensen/notes.md](cases/jensen/notes.md).

## Archived v0 reports

The previous reports are retained under [archive/v0/](archive/v0/) as anti-examples. They were
flat risk-transfer essays with no coordination layer, no promise/redemption ledger, no De-Yi
tests, and no explicit Unknowns; the Ant essay recast the state as the "effective loss
absorber" rather than the buyer of last resort. They fail the new rubric and the deterministic
checks catch their known defects. Do not use them as the template for a new report.

## Case dossiers and briefs

Each case directory under `reports/cases/<slug>/` contains:

- `payload_full.json` — the core payload plus the optional `coordination` layer;
- `verify_result.json` — the core audit report;
- `coord_result.json` — the coordination audit report;
- `sources.json` — the source map (IDs, titles, URLs, roles, status);
- `brief.md` — the approved report brief that the public report renders (with title, thesis,
  paragraph plan, and writer guardrails where added by the analyst);
- `notes.md` — dossier notes, provenance, source coverage, falsifiers, and limits.
- `suite/` — the optional four-kernel pilot (results, gap register, manifest snapshot, and
  per-kernel briefs); absent if the suite has not been run for a case.

The `brief` command builds the deterministic base brief from the payload and audit reports.
The `brief.md` files here are the approved briefs: they carry the base analysis plus
case-specific title, thesis, paragraph plan, and writer guardrails. If you regenerate a base
brief, write it to a different filename so the approved annotations are not overwritten.

## Building a new report

```powershell
python -m do_kernel verify --payload reports\cases\<slug>\payload_full.json `
  --output reports\cases\<slug>\verify_result.json

python -m do_kernel coord --payload reports\cases\<slug>\payload_full.json `
  --output reports\cases\<slug>\coord_result.json

python -m do_kernel brief --payload reports\cases\<slug>\payload_full.json `
  --sources reports\cases\<slug>\sources.json `
  --core-report reports\cases\<slug>\verify_result.json `
  --coord-report reports\cases\<slug>\coord_result.json `
  --out reports\cases\<slug>\brief.generated.md

python -m do_kernel report --brief reports\cases\<slug>\brief.md --out report.md
python -m do_kernel check-report --file report.md
```

`report --primary` and `report --run` remain for legacy working papers and stored runs; they
are not the path for a new full report. Passing `check-report` is necessary, not sufficient.
A human or LLM critic applies [references/REPORT_RUBRIC.md](../references/REPORT_RUBRIC.md)
against the approved brief and the sources. If an editorial gate fails because the analysis
is wrong, fix the brief and re-render; do not patch the analysis in prose. Published reports
must derive from a verified payload and an approved brief with recorded provenance.

The historical working papers remain internal primary material:

- [Kernel Applied to Jensen Case.md](<../Kernel Applied to Jensen Case.md>)
- [Kernel Applied to Jack Ma and Ant IPO Case.md](<../Kernel Applied to Jack Ma and Ant IPO Case.md>)
