# ECKernel - Discourse Ontology (DO) verifier

Self-contained Lean 4 implementation of the Discourse Ontology "1P contract" kernel:
the 2x2 discourse quadrants, five audit checks, deterministic risk-density report,
`f4_Then` / `f6_Now` routing, the five-condition 1P `SocialContract` validator, and the
`f(0-7)` `HolonState` guards with machine-checked theorems.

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
| `samples/contract_valid.json` | passing 1P SocialContract |
| `samples/contract_partial.json` | contract failing two conditions |
| `samples/contract_failing.json` | contract failing all five conditions |
| `tests/edge_cases.json`, `tests/empty.json`, `tests/bad_json.json`, `tests/bad_schema.json` | boundary, empty-payload and error regressions |
| `tests/verify.ps1` | runs the acceptance commands and asserts the contract (48 checks) |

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

- Exit code `0` on success; `1` on usage error, unreadable file, JSON parse error or
  schema mismatch, with a message on stderr.
- `audit` is all-or-nothing: if any payload fails to read/parse/validate, nothing is
  printed to stdout and the first error (in argument order) is reported.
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
`contradiction : Option Contradiction`. `nextState` guards:

- proposing `f4_Then` without `whyStake` -> `f2_Why`;
- proposing `f4_Then` with `whyStake` and an unresolved `contradiction` -> `f6_Now`;
- proposing `f5_What` with a `contradiction` -> `f6_Now`;
- all other proposals pass through unchanged.

The audit CLI does not use the state machine. Theorems in `ECKernel.lean`:
`no_action_without_why`, `contradiction_forces_axis_generation`,
`catch_pattern_to_destiny_smuggling` (the three from `Kernel Sample Code.md`), plus
`explicit_weave_is_exempt`, `f5_contradiction_forces_f6`,
`routedMode_f4_iff_no_violations`, `routeMode_eq_f6_of_ne_f4`, `violation_forces_f6`,
`valid_contract_passes_audit`, `audit_nil_iff_valid`.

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

`tests/edge_cases.json` (confidence 99 vs 100 vs 120, 2L/2P at 100, blank units, one
claim tripping both claim checks, a missing id used twice, blank capturer/absorber)
audits to `riskScore 10` with `validClaims 2 / totalClaims 5`, `strippedCount 3`,
`lawInflatedCount 2`, `brokenReferenceCount 2`, `unfundedCount 1`, `boxShiftCount 0`.
`tests/empty.json` audits to `f4_Then` with all zero counts.

Full automated check, from the repository root (about a minute; Lean re-elaborates
`ECKernel.lean` per run; `-ExecutionPolicy Bypass` is needed on machines where script
execution is disabled):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "kernel\tests\verify.ps1"
```

Expected last line: `ALL 48 CHECKS PASSED`.

## Notes

- `String.trim` is not available in Lean 4.37, so "blank" is defined by `isBlank` (all
  characters satisfy `Char.isWhitespace`), equivalent to the notes' `trim.isEmpty`.
- CLI output uses an ordered JSON AST (`OJson`) because Lean's `Json.pretty` does not
  preserve the documented field order in 4.37.
