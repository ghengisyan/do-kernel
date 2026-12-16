# The DO Kernel suite

A single kernel over the whole ethical field would either encode one contested normative
theory or hide that choice inside a composite score. The suite instead separates the
questions into independently runnable **kernels**, each with a declared scope, its own
normative premises, its own outputs, and **known gaps** that future scholars can work on.

This is not a master evaluator. The suite does not produce a De score, a legitimacy score,
a macro-organism health score, or a single verdict. It produces:

- per-kernel structural results;
- a **gap register** listing the open research questions attached to each kernel; and
- enough material for **multiple research passes and per-kernel briefs**, which a later
  synthesis stage can turn into a multi-faceted final report.

The relevant files are:

- `kernel/suite/manifest.json` — the live kernel registry and gap declarations;
- `kernel/suite/schemas/` — JSON Schemas for the manifest, kernel result, and gap register;
- `kernel/suite/holon.lean`, `promise.lean`, `contradiction.lean`, `deyi.lean` — the pilot
  kernels (self-contained Lean 4 programs);
- `do_kernel/suite.py` — slicing, execution, gap-register assembly, and kernel briefs;
- `reports/cases/<slug>/suite/` — pilot outputs for the two worked cases.

## 1. Kernel map

### Existing core

The current `audit` command in `kernel/ECKernel.lean` contains two tightly coupled checks:

- **Discourse / authorization** — claims, quadrants, units, inference steps, broken
  references.
- **Risk-transfer / funding** — positions, declared promise vs actual mechanism, upside
  capturer, loss absorber, funded underwriter.

These remain the core `audit` path. They are not yet split into separate suites.

### Pilot kernel split

The optional `coordination` layer previously bundled four questions inside one `coord`
command. The pilot splits it into four independent kernels:

| Kernel id | Question | Inputs (besides topic/asOf) | Counts reported |
|---|---|---|---|
| `holon` | Are the asserted holons well-formed, uniquely identified, and connected without cycles? | `holons` | `holons`, `constituentEdges` |
| `promise` | Is the promise/redemption ledger structurally complete and evidence-disciplined? | `holonIds`, `promises` | `promises`, `redeemed`, `partial`, `defaulted`, `issued`, `unknown`, `unassignedDefaultLosses` |
| `contradiction` | Are contradictions grounded in claims and levels, and is the buyer of last resort named and performance-supported? | `claimIds`, `holonIds`, `contradictions` | `contradictions`, `resolved`, `unresolved`, `deferred`, `unknown`, `unassignedBuyers` |
| `deyi` | Do De-Yi assessments contain the required tests, evidence, counterfactuals, and consistent failure modes? | `holonIds`, `deyi` | `assessments`, `tests`, `pass`, `partial`, `fail`, `unknown`, `failureModes` |

`constituentEdges` counts declared constituent entries across all holons, including blank
or dangling entries; findings identify the malformed entries. `structuralStatus` is a
structural result only and is never an ethical verdict.

The legacy `coord` command and `coordination` object remain for backward compatibility.
They are an aggregate convenience and should not be extended with new ethical questions;
new work belongs in the suite.

### Planned kernels

These are not implemented in the pilot. They are the next research modules:

- **Evidence / provenance** — source completeness, quote fidelity, selection bias, and
  evidence grading. The suite currently consumes a case record; it does not verify its
  truth or completeness.
- **Rights / voice / legitimacy** — standing, voice, exit, contestability, non-domination,
  consent, and the constraints a social contract places on what may be traded for
  coordination. This is a deliberately separate normative kernel, not a subsection of
  De-Yi.
- **Design / social choice** — candidate contracts, feasibility, incentive compatibility,
  trade-offs, and the weighting of incommensurable criteria. This layer should generate a
  design space, not a single optimum.
- **Reflexivity / governance** — who audits the suite, how capture and gaming are checked,
  and how disagreement between kernels is kept visible.

## 2. Shared case record and slices

One full `AuditPayload` remains the case record. Kernels receive only the slices they need:

```json
{
  "holon":         {"topic": "...", "asOf": "2026-12-16", "holons": []},
  "promise":       {"topic": "...", "asOf": "2026-12-16", "holonIds": [], "promises": []},
  "contradiction": {"topic": "...", "asOf": "2026-12-16", "claimIds": [], "holonIds": [], "contradictions": []},
  "deyi":          {"topic": "...", "asOf": "2026-12-16", "holonIds": [], "deyi": []}
}
```

- `claimIds` comes from the core `claims` array.
- `holonIds` comes from the coordination `holons` array.
- The suite runner constructs slices; no kernel needs to parse the full case record.

A kernel's dependency list is declarative, not a substitute for shared IDs and inputs. The
runner runs all four kernels independently and writes their results side by side.

## 3. Kernel contract

Each kernel is an independently runnable Lean program:

```text
lean --run kernel/suite/<kernel>.lean <slice.json>
```

It reads one JSON slice, checks its domain, and prints a JSON object with common fields:

```json
{
  "kernel": "holon",
  "version": "0.1",
  "topic": "case topic",
  "asOf": "2026-12-16",
  "structuralStatus": "clean",
  "findings": [],
  "counts": {"holons": 4, "constituentEdges": 0}
}
```

Common rules:

- `structuralStatus` is `"clean"` when `findings` is empty and `"findings"` otherwise. It is a
  structural status, not an ethical verdict.
- Findings are `{kind, subject, detail}` objects using the established finding kinds
  (`BlankHolonField`, `UnassignedBuyerOfLastResort`, `UnsupportedDeYiVerdict`, ...).
- `Unknown` results are first-class and never converted to `Fail`.
- No kernel emits `routedMode`, `f4_Then`/`f6_Now`, a legitimacy score, or a De score.
- No kernel decides questions that belong to its known gaps. The gap register carries those
  questions explicitly.

The manifest's `knownGaps` are attached to each kernel result by the suite runner, so a
kernel result is self-describing when read on its own. The Lean kernel's own output is the
structural core; metadata comes from the registry.

## 4. Manifest schema

The registry is `kernel/suite/manifest.json`, validated against
[`kernel/suite/schemas/kernel_manifest.schema.json`](../kernel/suite/schemas/kernel_manifest.schema.json).

Top-level fields:

| Field | Meaning |
|---|---|
| `schemaVersion` | manifest schema version (`"0.1"`) |
| `suite` | suite identifier |
| `updated` | date of this manifest revision |
| `composition` | `{"compositeVerdict": false, "policy": "..."}`; records the no-master-kernel rule |
| `commonInputs` | fields every kernel receives (`topic`, `asOf`) |
| `kernels` | list of kernel entries |
| `suiteGaps` | gaps that belong to the suite as a whole (for example, missing evidence and rights kernels) |

A kernel entry:

```json
{
  "id": "deyi",
  "name": "De-Yi / accountability kernel",
  "version": "0.1",
  "status": "pilot",
  "question": "Does the centre pass the removal, dependence, nesting and subsidiarity tests, or is the answer Unknown?",
  "entrypoint": "deyi.lean",
  "inputFields": ["topic", "asOf", "holonIds", "deyi"],
  "dependsOn": ["holon", "promise", "contradiction"],
  "normativePremises": ["Authority is earned by functional reciprocity, not consent or title."],
  "knownGaps": [
    {
      "id": "DEYI-01",
      "type": "empirical",
      "gap": "No removal counterfactual or causal identification.",
      "whatWouldFill": "A shutdown, comparison case, natural experiment, or other baseline that isolates the function's contribution.",
      "blocks": ["functional-substitution verdict", "causal attribution"]
    }
  ]
}
```

Gap types are `empirical`, `conceptual`, `normative`, `institutional`, or `reflexive`. Each
gap must say what it blocks and what would fill it. Ids are unique across the manifest.

## 5. Kernel result schema

The suite writes one result per kernel. Its schema is
[`kernel/suite/schemas/kernel_result.schema.json`](../kernel/suite/schemas/kernel_result.schema.json).

A result combines the Lean structural output with the manifest metadata:

```json
{
  "kernel": "holon",
  "name": "Holon / level kernel",
  "version": "0.1",
  "status": "pilot",
  "question": "Are the asserted holons well-formed, bounded, and functionally described?",
  "inputFields": ["topic", "asOf", "holons"],
  "dependsOn": [],
  "normativePremises": ["A holon boundary is a frame for locating coordination functions, not a natural hierarchy."],
  "knownGaps": [],
  "topic": "...",
  "asOf": "2026-12-16",
  "structuralStatus": "clean",
  "findings": [],
  "counts": {"holons": 4, "constituentEdges": 0}
}
```

## 6. Gap register schema

The gap register is a case-level research agenda. Its schema is
[`kernel/suite/schemas/gap_register.schema.json`](../kernel/suite/schemas/gap_register.schema.json).

```json
{
  "schemaVersion": "0.1",
  "case": "reports/cases/ant/payload_full.json",
  "asOf": "2026-12-16",
  "generatedBy": "do_kernel.suite",
  "gaps": [
    {
      "id": "HOLON-01",
      "kernel": "holon",
      "type": "conceptual",
      "status": "open",
      "gap": "Boundary choice: the holon map is an asserted perspective, not a discovered hierarchy.",
      "whatWouldFill": "Comparative boundary maps from different standpoints, with evidence that the chosen levels track actual coordination functions.",
      "blocks": ["holon-boundary validity", "nesting comparison"],
      "source": "manifest"
    },
    {
      "id": "CASE-DEYI-H5-NESTING",
      "kernel": "deyi",
      "type": "empirical",
      "status": "open",
      "gap": "Nesting outcome for H5 is Unknown in this case.",
      "whatWouldFill": "Longitudinal lower-holon capacity indicators before and after the intervention.",
      "blocks": ["deyi:H5:nesting"],
      "source": "case"
    }
  ]
}
```

- `source` is `manifest` (a static known gap carried by a kernel) or `case` (an unresolved
  item in this case, currently generated from De-Yi tests marked `Unknown`).
- `status` is `open`, `contested`, `partially_filled`, or `closed`.
- The suite also carries `suiteGaps` from the manifest; they appear with `kernel: "suite"`.
- A gap register does not resolve a case; it makes the limits of the current pass legible
  and assignable to future work.

## 7. Multiple briefs and synthesis

The suite enables multiple research passes without pretending they are one computation:

1. **Per-kernel result** — machine-readable structural output and counts.
2. **Per-kernel brief** — a deterministic research memo: question, scope, findings, counts,
   known gaps, case-specific Unknowns, and what the kernel cannot conclude.
3. **Synthesis brief / conflict map** — a later editorial stage that groups convergent
   findings, kernel-specific findings, genuine disagreements, and open gaps without
   averaging them into a master verdict.
4. **Public report** — written from the synthesis brief, with the gap register available as
   the technical dossier.

In this pilot, steps 1–2 and the gap register are implemented. The synthesis brief and
multi-brief final-report stage are the next step; the current public reports remain the
two-kernel (core + coordination) baseline.

## 8. Running the pilot

```powershell
# list the registry
python -m do_kernel suite --list

# a standalone kernel on its bundled clean slice
lean --run kernel/suite/holon.lean kernel/suite/samples/holon_clean.json

# one kernel, printed as JSON
python -m do_kernel suite --payload reports\cases\ant\payload_full.json --kernel holon

# all four kernels: results, gap register, manifest snapshot, and per-kernel briefs
python -m do_kernel suite --payload reports\cases\ant\payload_full.json --all `
  --out-dir reports\cases\ant\suite

python -m do_kernel suite --payload reports\cases\jensen\payload_full.json --all `
  --out-dir reports\cases\jensen\suite
```

Output in an `--out-dir`:

```text
suite/
├── kernel_manifest.json     # snapshot of the manifest used
├── holon.json
├── promise.json
├── contradiction.json
├── deyi.json
├── suite_result.json        # all kernel results; no composite verdict
├── gap_register.json
└── briefs/
    ├── holon.md
    ├── promise.md
    ├── contradiction.md
    └── deyi.md
```

`suite_result.json` wraps the selected kernel results:

```json
{
  "schemaVersion": "0.1",
  "topic": "...",
  "asOf": "2026-12-16",
  "case": "reports/cases/ant/payload_full.json",
  "manifest": {"suite": "do-kernel-suite", "updated": "2026-12-16", "status": "pilot"},
  "composition": {"compositeVerdict": false, "policy": "..."},
  "kernels": [ ...kernel results in manifest order... ]
}
```

The `case` value is the payload label supplied to the command. The suite does not add a
composite index or verdict.

## 9. Pilot results (2026-12-16)

Both worked cases were run through the four-kernel suite. Results live in
`reports/cases/ant/suite/` and `reports/cases/jensen/suite/`.

| Case | holon | promise | contradiction | deyi | gap register |
|---|---|---|---|---|---|
| Ant | clean: 20 holons, 19 constituent edges | clean: 8 promises (5 partial, 1 issued, 2 unknown) | clean: 3 contradictions (2 resolved, 1 deferred) | clean structurally: 4 assessments, 16 tests, 8 partial, 8 unknown, 3 failure modes | 30 gaps (22 manifest + 8 case-specific Unknowns) |
| Jensen | clean: 10 holons, 5 constituent edges | clean: 7 promises (4 partial, 2 issued, 1 unknown) | **1 finding:** `UnassignedBuyerOfLastResort` on X0; 3 unresolved contradictions | clean structurally: 4 assessments, 16 tests, 9 partial, 7 unknown, 0 failure modes | 29 gaps (22 manifest + 7 case-specific Unknowns) |

The Jensen contradiction finding is the central missing-buyer finding carried in the current
report. The Ant and Jensen reports remain the two-kernel baseline; a multi-brief synthesis
that consumes these kernel results and briefs is the next step.

### Working a gap

A gap record is a research object, not a defect ticket. Fill it by supplying evidence, a
conceptual argument, or a replacement kernel; then update its status in the case gap
register and state what changed. A static manifest gap should be revised in the manifest
only when the kernel's scope or limitation has actually changed, and the manifest version
or kernel version should move with it. Do not silently delete a gap: mark it closed and
record the filling evidence or new kernel, so later readers can see what was once unknown.

## 10. Adding or replacing a kernel

A future kernel should be added without editing existing kernels:

1. Define one question and its normative premises.
2. Add the standalone Lean program (or another checker with the same common result shape).
3. Add a manifest entry with inputs, dependencies and `knownGaps`.
4. Add a slice function for its inputs if it needs new fields.
5. Add tests against a known-good and a known-bad case.
6. Add its known gaps to the gap register; do not encode a global score.

A new kernel may disagree with an existing one. That is a finding for the synthesis stage,
not an error to be averaged away. Retiring a kernel means marking its manifest status, not
deleting its history.

## 11. What the pilot does not do

- It does not verify truth, causality, or source completeness; that needs the planned
  evidence kernel and causal research. The current case payloads inherit those limits.
- It does not implement the rights/voice/legitimacy kernel, so functional reciprocity is not
  yet challenged by an independent normative theory.
- It does not implement a design/social-choice kernel; it cannot produce candidate optimal
  contracts or trade-off weights.
- It does not compute a composite verdict, legitimacy score, or De score.
- It does not replace the current public reports. Those reports were written from the
  two-kernel baseline; a multi-brief synthesis is the next research/reporting step.
- It does not make the suite self-auditing. The reflexivity gap remains open.
