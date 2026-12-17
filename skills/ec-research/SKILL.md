---
name: ec-research
description: Build or refresh an EC Kernel research packet (sources, timeline, notes, payload) from primary records and reporting, before any essay drafting.
---

# EC research

Use when starting an EC Kernel case or refreshing the Chen Jining packet.

1. Read existing `sources.json` in the public `reports/ec-cases/<slug>/` folder and
   `timeline.md`, `notes.md` in the sibling private workspace (`..\DO Kernel-private`).
2. Collect primary records first (official announcements, readouts, filings, court notices),
   then professional reporting, then party assertions. Record direct URLs, dates, outlets,
   labels (`verified`/`reported`/`alleged`/`unknown`), quotes, conflicts, falsifiers, and
   open items.
3. Build or update `payload.json` against `schema/ec_payload.schema.json` (schema 0.2) and
   keep `build_payload.py` as the reproducible builder where one exists.
4. Run the Lean EC kernel (`kernel/ec/`) and the Python oracle:
   `python scripts/ec_verify.py --payload reports/ec-cases/<slug>/payload.json --out reports/ec-cases/<slug>/lean_result.json`
   and `python -m ec_kernel verify --payload reports/ec-cases/<slug>/payload.json`.
5. Only after Lean passes, generate the approved `brief.md` using
   `writers/prompts/ec-brief.md`; write the brief and research notes to the private
   workspace, never to the public tree. Copy only checked, publishable files into the repo.

Never draft essay prose here. The writer step is separate and receives only the approved
brief, source packet, writer guide, and sanity checks. Do not use a pre-Lean essay as a
source.
