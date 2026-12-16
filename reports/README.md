# Public reports

**Status: alpha (research prototype).** These reports are arguments grounded in audited
records, not verdicts; the kernel checks structure, not truth. See
[../STATUS.md](../STATUS.md). Each case dossier carries a `story-scope.json`; the aggregated
index lives in the companion philosophy corpus as
[Story Scopes](https://github.com/ghengisyan/laozi-inspired-philosophy/blob/main/Story%20Scopes.md).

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
- [Guns, Butter, and the Bill: Japan's Tax Cut and the Missing Buyer](<japan-fiscal-gamble.md>) —
  Japan's December 2026 food tax cut, FX-reserve transfer, BOJ rate decision and reported
  rearmament. The Cabinet buys the current relief; the BOJ is not the buyer; the record names
  no buyer or funding rule for the post-2029 residual. Dossier:
  [cases/japan-fiscal-gamble/](cases/japan-fiscal-gamble/).

All three reports pass `check-report` and were reviewed against
[references/REPORT_RUBRIC.md](../references/REPORT_RUBRIC.md) by independent critics. All
three reviews returned every editorial gate passing and signed off for publication; the Ant
review was a 10/10 pass, the Jensen review closed its remaining G5/G10 items on the final
text, and the Japan review returned G1–G10 all Pass with a final PUBLISH sign-off.
The Jensen dossier is a structured reconstruction (see its notes), not a canonical
multi-source audit; the report says so in plain language.

## Scale test: the same framework at the scale of one life

- [Who Buys the Ride Home? Jacky Liang, Stop Asian Hate, and the Safety Contract](<jacky-liang-ride-home.md>) —
  a field test of the same ethical system at the scale of one death, one family and one
  subway ride. The city/state buys patrols and the Guard; the DA/court buys a trial; the Stop
  Asian Hate / "Justice for Jacky Liang" reaction buys recognition; the family carries the
  residual. The record names no buyer or funding rule for the whole. Dossier:
  [cases/liang-safety-contract/](cases/liang-safety-contract/). The companion
  [scale note](cases/liang-safety-contract/scale-note.md) compares this case with the Japan
  fiscal case.

The scale test is separate from the three current reports: it is a new public essay and
source-grounded dossier, not a replacement for the Ant, Jensen or Japan reports. It passes
`check-report` (1,899 words; 18 unique URLs) and was reviewed against
[references/REPORT_RUBRIC.md](../references/REPORT_RUBRIC.md) by an independent critic
(G1–G10 all Pass; final sign-off **PUBLISH** on SHA-256
`E1F798C9C6D85795A71553C4C89F8B7D797F89E3C0455A788E27B5A593FAF435`). No social-media kit was
produced: the case is a real death and the family's grief, not campaign content.

## Kernel-suite pilot

The three current case dossiers and the scale-test dossier also have a four-kernel pilot
under `cases/<slug>/suite/`:

- [Ant suite](cases/ant/suite/) — all four kernels structurally clean; 30 gaps (22 static
  manifest gaps + 8 case-specific Unknown De-Yi tests).
- [Jensen suite](cases/jensen/suite/) — holon, promise and De-Yi structurally clean;
  contradiction reports `UnassignedBuyerOfLastResort` on X0; 29 gaps (22 static + 7
  case-specific Unknowns).
- [Japan suite](cases/japan-fiscal-gamble/suite/) — holon, promise and De-Yi structurally
  clean; contradiction reports `UnassignedBuyerOfLastResort` on X1; 25 gaps (22 static + 3
  case-specific Unknowns).
- [Liang scale-test suite](cases/liang-safety-contract/suite/) — holon, promise and De-Yi
  structurally clean; contradiction reports `UnassignedBuyerOfLastResort` on X2; 27 gaps
  (22 static + 5 case-specific Unknowns).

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
- **Japan:** core payload and coordination layer in
  [cases/japan-fiscal-gamble/payload_full.json](cases/japan-fiscal-gamble/payload_full.json);
  `verify_result.json` records `f6_Now`, 33/33 valid claims, 2 unmarked box shifts, 3 unfunded
  positions, risk score 13; `coord_result.json` records 6 holons, 2 contradictions, 8 promises,
  2 De-Yi assessments, 3 Unknown tests and 1 intended finding
  (`UnassignedBuyerOfLastResort` on X1). Report: [japan-fiscal-gamble.md](japan-fiscal-gamble.md);
  full dossier and source map: [cases/japan-fiscal-gamble/](cases/japan-fiscal-gamble/).
  Final report SHA-256: `12665907ED48DB9E2519AF2BAE7D1AA7C9C80FF07F9353478BE645621FB760E7`.
- **Liang scale test:** core payload and coordination layer in
  [cases/liang-safety-contract/payload_full.json](cases/liang-safety-contract/payload_full.json);
  `verify_result.json` records `f6_Now`, 20/20 valid claims, 1 unmarked box shift, 2 unfunded
  positions, risk score 8; `coord_result.json` records 4 holons, 3 contradictions, 4 promises,
  3 De-Yi assessments, 5 Unknown tests and 1 intended finding
  (`UnassignedBuyerOfLastResort` on X2). Report: [jacky-liang-ride-home.md](jacky-liang-ride-home.md);
  full dossier and source map: [cases/liang-safety-contract/](cases/liang-safety-contract/).
  Final report SHA-256: `E1F798C9C6D85795A71553C4C89F8B7D797F89E3C0455A788E27B5A593FAF435`.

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
- `story-scope.json` — optional alpha companion: scale, kernels, philosophy references,
  new axis, kernel proposals, falsifiers; aggregated by `python -m do_kernel story-scope`;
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
