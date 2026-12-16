# Public reports

These are the user-facing reports. Each is one title, continuous paragraphs, inline links
to source documents, and the register of Actuarial Constitutionalism. They are produced by
the `report` stage from internal primary documents; the raw audit ledgers and primary
working papers are working material, not the public report.

- [Who Underwrites the AI Race](<jensen-huang-ai-chip-controls.md>) — Jensen
  Huang, Dario Amodei, export controls and the AI buildout.
- [The Cancelled Listing That Tested Who Underwrites "New Finance"](<jack-ma-ant-ipo.md>) —
  Jack Ma's Bund Summit speech, the suspended Ant Group IPO and the 2020–2023 regulatory
  record.

The primary working papers they were built from:

- [Kernel Applied to Jensen Case.md](<../Kernel Applied to Jensen Case.md>)
- [Kernel Applied to Jack Ma and Ant IPO Case.md](<../Kernel Applied to Jack Ma and Ant IPO Case.md>)

The Ant public report is also attached to its canonical run,
`run-20261216-062327-d7ba`. The register reference is
[references/actuarial-constitutionalism.md](<../references/actuarial-constitutionalism.md>).

Regenerate from the project root:

```powershell
python -m do_kernel report --primary "Kernel Applied to Jensen Case.md" `
  --out reports\jensen-huang-ai-chip-controls.md --quiet

python -m do_kernel report --primary "Kernel Applied to Jack Ma and Ant IPO Case.md" `
  --run run-20261216-062327-d7ba --out reports\jack-ma-ant-ipo.md --quiet
```
