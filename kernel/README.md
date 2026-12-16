# ECKernel - Discourse Ontology (DO) verifier

Self-contained Lean 4 implementation of the Discourse Ontology "1P contract" kernel:
the 2x2 discourse quadrants, five audit checks, deterministic risk-density report,
`f4_Then` / `f6_Now` routing, the optional coordination layer (holons, contradictions and
buyers of last resort, promise/redemption ledger, De-Yi tests) with its own deterministic
`coord` audit, the five-condition 1P `SocialContract` validator, and the `f(0-7)`
`HolonState` guards with machine-checked theorems.

- Toolchain: Lean 4.37.0 (`lean-toolchain`: `leanprover/lean4:v4.37.0`); no Mathlib,
  only Lean core + `Lean`.
- Entry point: `ECKernel.lean` (namespace `ECKernel`; root `main` for `lean --run`).
- Output is plain UTF-8 JSON on stdout; diagnostics go to stderr.

## Files

| path | purpose |
|---|---|
| `ECKernel.lean` | types, checks, report/routing, contract validator, state machine, theorems, CLI |
| `lean-toolchain` | pins `leanprover/lean4:v4.37.0` |
| `samples/violating.json` | audit payload triggering all five violation kinds |
| `samples/clean.json` | audit payload that routes to `f4_Then` |
| `samples/coordination_clean.json` | core-clean payload with a coordination layer that produces no `coord` findings (includes `Unknown`, `Issued`, and `Deferred` cases) |
| `samples/coordination_findings.json` | core-clean payload whose coordination layer produces findings across holons, contradictions, promises, and De-Yi |
| `samples/contract_valid.json` | passing 1P SocialContract |
| `samples/contract_partial.json` | contract failing two conditions |
| `samples/contract_failing.json` | contract failing all five conditions |
| `tests/edge_cases.json`, `tests/empty.json`, `tests/bad_json.json`, `tests/bad_schema.json` | core boundary, empty-payload and error regressions |
| `tests/coord_edge_cases.json`, `tests/coord_bad_schema.json` | coordination boundary regressions (Unknown, blank/duplicate fields, evidence rules, failure modes) and an invalid coordination enum |
| `tests/verify.ps1` | runs the acceptance commands and asserts the contract (80 checks) |
| `suite/` | pilot multi-kernel suite: `manifest.json`, schemas, self-contained `holon`, `promise`, `contradiction`, and `deyi` kernels, and clean sample slices; see [../references/KERNEL_SUITE.md](../references/KERNEL_SUITE.md) |

## Running

Commands below are run from the repository root so that `kernel/...` paths resolve.
Install Lean 4.37.0 with elan and make sure `lean` is on `PATH`; the `lean-toolchain` file
in this directory pins the version. The Python audit skill wraps this verifier; see
[../SKILL.md](../SKILL.md).

## CLI

| command | stdout |
|---|---|
| `lean --run kernel/ECKernel.lean audit <payload.json> [payload2.json ...]` | JSON array of reports, one per payload in argument order (even for a single path) |
| `lean --run kernel/ECKernel.lean <payload.json>` | one report object (legacy single-path form) |
| `lean --run kernel/ECKernel.lean contract <contract.json>` | `{title, valid, rejections}` |
| `lean --run kernel/ECKernel.lean coord <payload.json>` | coordination report object (`topic`, `asOf`, `routedMode`, `violations`, counts) |
| `lean --run kernel/suite/<kernel>.lean <slice.json>` | one pilot suite kernel result (`kernel`, `version`, `topic`, `asOf`, `structuralStatus`, `findings`, `counts`); wrappers and gap register are in `do_kernel.suite` |

- Exit code `0` on success; `1` on usage error, unreadable file, JSON parse error or
  schema mismatch, with a message on stderr.
- `audit` is all-or-nothing: if any payload fails to read/parse/validate, nothing is
  printed to stdout and the first error (in argument order) is reported.
- `coord` requires a full `AuditPayload` that contains the optional `coordination` section.
  Findings in the coordination layer are reported with exit code `0`; exit code `1` is for
  usage/read/JSON/schema errors and for a payload without a coordination section.
- Objects are pretty-printed with 2-space indentation and keys in the documented order.
  JSON object key order is not semantically significant.
- `ToJson AuditReport` and `ToJson KernelViolation` are explicit instances producing the
  same objects; they do not use derived constructor encodings.

## Audit payload (`AuditPayload`)

All fields are required (missing fields and wrong types fail with a schema error);
object key order does not matter and unknown extra fields are ignored.

```json
{
  "topic": "string",
  "claims": [
    {
      "id": "C1",
      "actor": "string",
      "text": "string",
      "world": "OneWorld",
      "posture": "Pattern",
      "confidence": 70,
      "units": ["concrete boundary or resource; [] if stripped"]
    }
  ],
  "steps": [
    {
      "premiseId": "C1",
      "conclusionId": "C2",
      "connective": "therefore",
      "isExplicitWeave": false
    }
  ],
  "positions": [
    {
      "positionName": "string",
      "declaredPromise": "string",
      "actual1PMechanism": "string",
      "upsideCapturer": "string",
      "lossAbsorber": "string",
      "hasFundedUnderwriter": false
    }
  ]
}
```

- `world`: `OneWorld` (no hidden ground) or `TwoWorlds` (appeals to a hidden ground).
- `posture`: `Law` (closed necessity) or `Pattern` (revisable, confidence-graded).
- Quadrants: `1L` = OneWorld+Law, `2L` = TwoWorlds+Law, `1P` = OneWorld+Pattern,
  `2P` = TwoWorlds+Pattern.
- `confidence` is a natural number; `100` means claimed necessity, `< 100` revisable.
- "blank" (for units and contract strings) means empty or consisting only of whitespace
  (`isBlank`: every character satisfies `Char.isWhitespace`).
- `coordination` is optional. Payloads without it parse and audit exactly as before, and the
  core `audit` ignores it when present. Its shape and semantics are specified in
  [../references/COORDINATION_SCHEMA.md](../references/COORDINATION_SCHEMA.md); `coord`
  requires it and runs the checks described under [Coordination layer](#coordination-layer-coord).

## Audit report

```json
{
  "topic": "...",
  "routedMode": "f4_Then",
  "violations": [],
  "validClaims": 0,
  "totalClaims": 0,
  "unfundedCount": 0,
  "boxShiftCount": 0,
  "strippedCount": 0,
  "lawInflatedCount": 0,
  "brokenReferenceCount": 0,
  "riskScore": 0
}
```

- `routedMode`: `"f4_Then"` iff `violations` is empty, otherwise `"f6_Now"`.
- `validClaims`: number of claims with neither `StrippedUnits` nor `LawInflatedAs1P`;
  a claim with both is counted invalid once. Step/position violations do not affect it.
- `totalClaims`: `claims.length`.
- `unfundedCount` = `UnfundedLiability` count, `boxShiftCount` = `UnmarkedBoxShift`,
  `strippedCount` = `StrippedUnits`, `lawInflatedCount` = `LawInflatedAs1P`,
  `brokenReferenceCount` = `BrokenReference`.
- `riskScore` = `unfundedCount*3 + boxShiftCount*2 + strippedCount + lawInflatedCount +
  brokenReferenceCount`.
- Violation order: claims (input order; `StrippedUnits` before `LawInflatedAs1P` on the
  same claim), then steps (input order; dangling references before a shift), then
  positions (input order).

### Checks and violation objects

Each object has `"kind"` plus the fields below.

**`StrippedUnits`** - claim has `units: []` or any blank unit.
`{kind, claimId, actor, reason, detail}`; `reason` is `"noUnits"` or `"blankUnit"`;
`detail` is `"claim declares no units"` or `"unit at index N is blank"` (first blank).
One violation per claim.

**`LawInflatedAs1P`** - `world = OneWorld`, `posture = Pattern`, `confidence >= 100`.
`{kind, claimId, actor, confidence}`. One violation per claim.

**`UnmarkedBoxShift`** - a step with `isExplicitWeave = false` whose resolved premise
and conclusion claims lie in different quadrants. `{kind, stepIndex, premiseId,
conclusionId, fromBox, toBox, fromLabel, toLabel, connective}`; `stepIndex` is 0-based;
`fromBox`/`toBox` are compact codes (`1L|2L|1P|2P`), `fromLabel`/`toLabel` are e.g.
`"2L (Transcendent Ground)"`. One violation per step; explicit weaves are exempt.

**`UnfundedLiability`** - position fails when any of: `upsideCapturer` is blank,
`lossAbsorber` is blank, `hasFundedUnderwriter = false`, or `upsideCapturer !=
lossAbsorber` (raw string inequality). `{kind, positionName, upsideCapturer,
lossAbsorber, hasFundedUnderwriter, reasons}`; `reasons` is a subset, in this order, of
`["emptyUpsideCapturer", "emptyLossAbsorber", "unfundedUnderwriter",
"capturerNotAbsorber"]`. One violation per position (counted once even if several
reasons fire).

**`BrokenReference`** - a step's `premiseId` or `conclusionId` matches no claim id.
`{kind, stepIndex, field, missingId, premiseId, conclusionId}`; `field` is
`"premiseId"` or `"conclusionId"`. One violation per dangling reference (so a step with
two unknown ids emits two, premise first). Checked for every step, explicit weave or not;
a step with a dangling reference is not box-shift checked.

## Coordination layer (`coord`)

> **Suite note.** This is the aggregate coordination checker retained for compatibility.
> The pilot kernel suite splits these four questions into independent self-contained
> kernels under `kernel/suite/`; see
> [references/KERNEL_SUITE.md](../references/KERNEL_SUITE.md). New kernels and new gap
> declarations belong in the suite, not in this aggregate command.

The optional `coordination` object adds the holon map, the contradiction/buyer-of-last-resort
ledger, the coordination promise ledger, and the De-Yi assessments. `coord` parses a full
`AuditPayload`, requires `coordination`, and prints one ordered JSON object:

```json
{
  "topic": "...",
  "asOf": "2026-12-16",
  "routedMode": "f4_Then",
  "violations": [],
  "holonCount": 4,
  "contradictionCount": 2,
  "promiseCount": 4,
  "deyiCount": 2,
  "unassignedBuyerCount": 0,
  "unassignedDefaultCount": 0,
  "unknownDeYiTestCount": 1
}
```

- `routedMode`: `"f4_Then"` iff `violations` is empty, otherwise `"f6_Now"`.
- `holonCount`, `contradictionCount`, `promiseCount`, `deyiCount`: raw ledger sizes
  (`deyiCount` counts De-Yi assessments, not tests).
- `unassignedBuyerCount` = number of `UnassignedBuyerOfLastResort` findings;
  `unassignedDefaultCount` = number of `UnassignedDefaultLoss` findings.
- `unknownDeYiTestCount` = number of De-Yi tests with `outcome = Unknown` across all
  assessments. `Unknown` is a first-class outcome and is not a finding by itself.
- Findings are a report, not a failure: `coord` exits `0` when the payload parses and has a
  coordination section, even when `violations` is non-empty. It exits `1` for usage, read,
  JSON, or schema errors, and for a payload without a coordination section.

### Data shape

All fields are required once `coordination` is present; optional relationships use `""`
(never a missing key). Enums are exact strings (no aliases):

| field | allowed values |
|---|---|
| `contradictions[].resolution` | `Resolved`, `Unresolved`, `Deferred`, `Unknown` |
| `promises[].status` | `Redeemed`, `Partial`, `Defaulted`, `Issued`, `Unknown` |
| `contradictions[].buyerPerformance`, `deyi[].tests[].outcome` | `Pass`, `Partial`, `Fail`, `Unknown` |
| `deyi[].tests[].kind` | `FunctionalSubstitution`, `UpwardAccountability`, `Nesting`, `Subsidiarity` |
| `deyi[].failureModes[]` | `FunctionalDrift`, `AccountabilityDecoupling`, `NestingInversion`, `Calcification` |

Sections and fields (all required; `[]` and `""` are valid empty values where noted):

- `asOf`
- `holons[]`: `id`, `name`, `kind`, `coordinationFunction`, `constituents`, `basis`, `evidenceRefs`
- `contradictions[]`: `id`, `description`, `claimIds`, `levelHolonId`,
  `buyerOfLastResortHolonId`, `resolution`, `resolutionBasis`, `buyerPerformance`,
  `selfAuditMechanism`, `evidenceRefs`
- `promises[]`: `id`, `issuerHolonId`, `beneficiaryHolonId`, `promise`, `unit`, `horizon`,
  `redemptionCondition`, `basis`, `status`, `shortfall`, `outcomeBasis`,
  `residualBearerHolonId`, `buyerOfLastResortHolonId`, `evidenceRefs`
- `deyi[]`: `holonId`, `tests[]` (`kind`, `outcome`, `basis`, `counterfactual`, `indicators`,
  `evidenceRefs`), `failureModes`, `notes`

"blank" means `isBlank` (empty or only whitespace). "has evidence" / "has indicators" means at
least one non-blank entry in the relevant list. A non-blank string that is not a declared
holon id (or core claim id, for `claimIds`) is a dangling reference finding, not a schema
error; missing keys, wrong JSON types, and unknown enum values are schema errors.

### Finding shape and order

Every coordination finding has exactly `{kind, subject, detail}`. `subject` is the entity id;
when the entity's id is itself blank, an indexed fallback is used (`holons[3]`,
`contradictions[0]`, `promises[4]`, `deyi[4]`). Per-test De-Yi findings use
`<holonId>:<testKind>` (for example `H2:FunctionalSubstitution`; with a blank `holonId`
the fallback becomes `deyi[i]:<testKind>`). A blank `asOf` uses `subject = "coordination"`.

Findings are emitted in a deterministic order: `asOf`, then `holons`, `contradictions`,
`promises`, and `deyi`, each in input order. Within an item, checks run in the order listed
below.

### Checks and finding kinds

**Coordination-level**

- `BlankCoordinationField` - `asOf` is blank.

**Holons** (per holon: blank fields, duplicate id, constituent references, cycle)

- `BlankHolonField` - `id`, `name`, `kind`, `coordinationFunction`, or `basis` is blank; one
  finding per blank field, detail `<field> is blank`.
- `DuplicateHolonId` - a non-blank id was already declared; one finding per later
  occurrence.
- `UnknownHolonReference` - a `constituents[k]` entry is blank or does not resolve to a
  declared holon; one finding per entry. The same kind is used for dangling holon-id
  references in contradictions, promises, and De-Yi (detail names the field and the id).
- `HolonCycle` - a holon lists itself (`detail = "self-constitution: 'H6' lists itself as a
  constituent"`) or is on a constituent cycle (`detail = "cycle: H4 -> H5 -> H4"`). One
  finding per cycle, reported at the first holon in input order that is on the cycle; the
  other members are not reported again. A holon id resolves to the first holon with that id.

**Contradictions** (blank fields, duplicate id, `claimIds`, holon references, unassigned
buyer, buyer performance)

- `BlankContradictionField` - `id`, `description`, or `levelHolonId` is blank; or
  `resolutionBasis` is blank while `resolution != Unknown`.
- `DuplicateContradictionId` - non-blank id already declared.
- `InsufficientContradictionClaims` - `claimIds` has fewer than two entries.
- `UnknownClaimReference` - a `claimIds[k]` entry is blank or does not resolve to a core
  claim; one finding per entry. Two entries that both resolve (even if they are the same
  claim id) satisfy the two-id minimum.
- `UnknownHolonReference` - non-blank `levelHolonId` or `buyerOfLastResortHolonId` does not
  resolve.
- `UnassignedBuyerOfLastResort` - `resolution` is `Resolved` or `Unresolved` and
  `buyerOfLastResortHolonId` is blank. `Deferred` and `Unknown` do not require a buyer. A
  non-blank dangling buyer id is reported as `UnknownHolonReference`, not as unassigned.
- `UnsupportedBuyerPerformance` - `buyerPerformance != Unknown` and `evidenceRefs` has no
  non-blank entry. `Unknown` performance never requires evidence and is never treated as
  `Fail`.

**Promises** (blank terms, duplicate id, holon references, status support, unassigned default)

- `BlankPromiseField` - `id`, `issuerHolonId`, `beneficiaryHolonId`, `promise`, `unit`,
  `horizon`, `redemptionCondition`, or `basis` is blank; or `shortfall` is blank while
  `status` is `Partial` or `Defaulted`.
- `DuplicatePromiseId` - non-blank id already declared.
- `UnknownHolonReference` - non-blank `issuerHolonId`, `beneficiaryHolonId`,
  `residualBearerHolonId`, or `buyerOfLastResortHolonId` does not resolve.
- `UnsupportedPromiseStatus` - `Unknown` requires nothing; `Issued` requires at least one
  non-blank `evidenceRefs` entry (but no `outcomeBasis`); `Redeemed`, `Partial`, and
  `Defaulted` require a non-blank `outcomeBasis` and at least one non-blank `evidenceRefs`
  entry. One finding per promise, detail names what is missing. `Issued` and `Unknown` are
  never treated as `Defaulted`.
- `UnassignedDefaultLoss` - `status` is `Partial` or `Defaulted` and both
  `residualBearerHolonId` and `buyerOfLastResortHolonId` are blank. A non-blank dangling
  reference is reported as `UnknownHolonReference` instead.

**De-Yi assessments** (blank `holonId`, holon reference, duplicate assessment, core tests,
verdict support, failure-mode consistency)

- `BlankDeYiField` - `holonId` is blank.
- `UnknownHolonReference` - non-blank `holonId` does not resolve.
- `DuplicateDeYiAssessment` - more than one assessment names the same holon.
- `IncompleteDeYiAssessment` - one finding per assessment missing any of the three core tests
  (`FunctionalSubstitution`, `UpwardAccountability`, `Nesting`); detail lists the missing
  kinds in that canonical order. `Subsidiarity` is optional. Duplicate test kinds are not
  flagged; every test is checked for support, and failure-mode grounding uses the first test
  of the required kind.
- `UnsupportedDeYiVerdict` - one finding per non-`Unknown` test that lacks a non-blank
  `basis`, at least one non-blank `indicator`, or at least one non-blank `evidenceRef`; a
  non-`Unknown` `FunctionalSubstitution` test must also have a non-blank `counterfactual`.
  `Unknown` outcomes require none of these and never produce this finding.
- `InconsistentFailureMode` - one finding per listed failure mode that is not grounded in a
  matching `Fail` or `Partial` outcome: `FunctionalDrift` needs `FunctionalSubstitution`;
  `AccountabilityDecoupling` needs `UpwardAccountability`; `NestingInversion` needs
  `Nesting`; `Calcification` needs `Subsidiarity`. A missing test or an outcome other than
  `Fail`/`Partial` (including `Unknown`) is flagged. The implication is one-directional: a
  `Fail`/`Partial` test does not have to be listed in `failureModes`.
  - `Calcification` operationalization: the schema's "explicit absence of revision" is not
    a structured field, so the kernel requires a `Subsidiarity` test with outcome `Fail` or
    `Partial`. It does not infer calcification from free-text `notes`.

### What this does not prove

- **No legitimacy, truth, De, or macro-organism health score, and no monetary redemption
  rate.** The kernel checks that the analysis names holons, tests, promises, evidence, and
  unknowns; it does not decide whether an institution is legitimate, whether a claim is
  true, or whether a coordination centre is good.
- **The holarchy is an asserted perspective.** The kernel checks that the constituent graph
  is well-formed and reference-complete; it does not decide what the true levels are or
  whether the stated `basis` is the right frame.
- **References are opaque.** `evidenceRefs` are source ids; the kernel checks that required
  lists contain a non-blank entry, not that the source exists or supports the claim.
  `indicators` are likewise only checked for presence, and free-text fields (`basis`,
  `counterfactual`, `notes`, `resolutionBasis`, `selfAuditMechanism`, ...) are only checked
  for presence/blankness where the schema requires them.
- **`Unknown` is never `Fail` or `Defaulted`.** `Unknown` resolutions, promise statuses,
  buyer performances, and De-Yi outcomes require no evidence and never produce an
  unsupported-verdict finding; conversely, `Unknown` does not ground a failure mode or
  satisfy a rule that requires `Fail`/`Partial`. Absence of evidence of redemption is not
  evidence of default.
- **The buyer of last resort is not a loss absorber or funded underwriter.** The
  coordination audit checks the coordination ledger's own cross-references; the core
  risk-transfer fields remain the core `audit`'s responsibility.
- **"Explicit absence of revision" in prose is not adjudicated.** See the `Calcification`
  operationalization above; a free-text note is not treated as evidence of calcification.

## Contract mode

```json
{
  "title": "string",
  "world": "OneWorld",
  "posture": "Pattern",
  "statedConfidencePct": 80,
  "bottleneckWhy": "string",
  "units": [
    {"boundaryName": "string", "timeHorizon": "string", "exclusions": "string"}
  ],
  "failureBranches": [
    {
      "scenario": "string",
      "estimatedFailurePct": 15,
      "upsideCapturer": "string",
      "lossAbsorber": "string",
      "enforceableMechanism": "string",
      "isFunded": true
    }
  ],
  "revision": {
    "falsificationMetric": "string",
    "sunsetWindow": "string",
    "protectedLowerHolon": "string"
  }
}
```

Output: `{"title": "...", "valid": true, "rejections": []}`.

Five conditions (`Kernel Part 3.md`; all must hold for `valid = true`):

1. `cond1_EpistemicHonesty`: `world == OneWorld`, `posture == Pattern`, and
   `0 < statedConfidencePct < 100`.
2. `cond2_BoundedUnits`: `units` non-empty and every unit has non-empty `boundaryName`
   and `timeHorizon`. Following the reference formalisation, `exclusions` is required by
   the schema but is not tested by `cond2`, and `boundaryName`/`timeHorizon` use
   `isEmpty` (not `isBlank`).
3. `cond3_NamedBottleneck`: `bottleneckWhy` is not blank.
4. `cond4_FundedUnderwriter`: `failureBranches` non-empty and every branch has
   `estimatedFailurePct > 0`, `isFunded = true`, non-blank `enforceableMechanism` and
   non-blank `lossAbsorber`.
5. `cond5_SubsidiarityAndUpdate`: `revision.falsificationMetric`, `sunsetWindow` and
   `protectedLowerHolon` are all non-blank.

`rejections` is a subset, in condition order, of `DishonestRegister`, `UnboundedUnits`,
`MissingBottleneck`, `UnfundedTailRisk`, `MissingSunsetOrNesting`.

Machine-checked theorems: `valid_contract_passes_audit` (valid contract -> zero
rejections) and `audit_nil_iff_valid` (zero rejections <-> valid), so `valid` and
`rejections` can never disagree.

## State machine and theorems

`FMode` has `f0_Halt, f1_Do, f2_Why, f3_If, f4_Then, f5_What, f6_Now, f7_Update`.
`HolonState` carries `mode`, `activeUnits : List String`, `whyStake : Option String` and
`contradiction : Option ExecutionContradiction` (a minimal execution record; the rich
coordination-layer `Contradiction` is a separate type). `nextState` guards:

- proposing `f4_Then` without `whyStake` -> `f2_Why`;
- proposing `f4_Then` with `whyStake` and an unresolved `contradiction` -> `f6_Now`;
- proposing `f5_What` with a `contradiction` -> `f6_Now`;
- all other proposals pass through unchanged.

The audit and coordination CLIs do not use the state machine. Theorems in `ECKernel.lean`:
`no_action_without_why`, `contradiction_forces_axis_generation`,
`catch_pattern_to_destiny_smuggling` (the three from `Kernel Sample Code.md`), plus
`explicit_weave_is_exempt`, `f5_contradiction_forces_f6`,
`routedMode_f4_iff_no_violations`, `routeMode_eq_f6_of_ne_f4`, `violation_forces_f6`,
`coord_routedMode_f4_iff_no_violations`, `valid_contract_passes_audit`,
`audit_nil_iff_valid`.

## Samples and verification

| command (from the repository root) | result |
|---|---|
| `lean --run kernel/ECKernel.lean audit kernel/samples/violating.json` | `f6_Now`, 13 violations, `validClaims 3 / totalClaims 6`, stripped 2, lawInflated 1, boxShift 2, brokenReference 4, unfunded 4, `riskScore 23` |
| `lean --run kernel/ECKernel.lean audit kernel/samples/clean.json` | `f4_Then`, no violations, `validClaims 4 / totalClaims 4`, all counts 0, `riskScore 0` |
| `lean --run kernel/ECKernel.lean audit kernel/samples/clean.json kernel/samples/violating.json` | JSON array of the two reports above, in argument order |
| `lean --run kernel/ECKernel.lean kernel/samples/clean.json` | single `f4_Then` report object (legacy form), `riskScore 0` |
| `lean --run kernel/ECKernel.lean contract kernel/samples/contract_valid.json` | `valid: true`, `rejections: []` |
| `lean --run kernel/ECKernel.lean contract kernel/samples/contract_partial.json` | `valid: false`, `["UnboundedUnits", "UnfundedTailRisk"]` |
| `lean --run kernel/ECKernel.lean contract kernel/samples/contract_failing.json` | `valid: false`, all five rejections in condition order |
| `lean --run kernel/ECKernel.lean coord kernel/samples/coordination_clean.json` | `f4_Then`, no findings; holons 4, contradictions 2, promises 4, De-Yi assessments 2, `unknownDeYiTestCount 1` |
| `lean --run kernel/ECKernel.lean coord kernel/samples/coordination_findings.json` | `f6_Now`, 25 findings; holons 8, contradictions 3, promises 4, De-Yi assessments 3, `unassignedBuyerCount 1`, `unassignedDefaultCount 1`, `unknownDeYiTestCount 1` |
| `lean --run kernel/ECKernel.lean coord kernel/tests/coord_edge_cases.json` | `f6_Now`, 27 findings; `unknownDeYiTestCount 10`, all four failure modes flagged against `Unknown` outcomes |
| `lean --run kernel/ECKernel.lean audit kernel/samples/coordination_findings.json` | `f4_Then`, `riskScore 0`: the core audit ignores the coordination layer |

`tests/edge_cases.json` (confidence 99 vs 100 vs 120, 2L/2P at 100, blank units, one
claim tripping both claim checks, a missing id used twice, blank capturer/absorber)
audits to `riskScore 10` with `validClaims 2 / totalClaims 5`, `strippedCount 3`,
`lawInflatedCount 2`, `brokenReferenceCount 2`, `unfundedCount 1`, `boxShiftCount 0`.
`tests/empty.json` audits to `f4_Then` with all zero counts.
`tests/coord_edge_cases.json` covers `Unknown` vs `Fail` semantics (including
`Calcification` against a `Subsidiarity` outcome of `Unknown`), blank-id fallback subjects,
duplicate ids across sections, promise status/evidence rules, and failure-mode consistency.

Full automated check, from the repository root (roughly two minutes; Lean re-elaborates
`ECKernel.lean` per run and the script now also exercises `coord`; `-ExecutionPolicy Bypass`
is needed on machines where script execution is disabled):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "kernel\tests\verify.ps1"
```

Expected last line: `ALL 80 CHECKS PASSED`.

## Notes

- `String.trim` is not available in Lean 4.37, so "blank" is defined by `isBlank` (all
  characters satisfy `Char.isWhitespace`), equivalent to the notes' `trim.isEmpty`.
- CLI output uses an ordered JSON AST (`OJson`) because Lean's `Json.pretty` does not
  preserve the documented field order in 4.37.
