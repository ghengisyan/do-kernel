# Coordination layer (v1)

The core audit checks two things: how a text authorizes its claims (`world`,
`posture`, units, inference steps) and how a welfare position transfers risk
(`declaredPromise`, `actual1PMechanism`, `upsideCapturer`, `lossAbsorber`,
`hasFundedUnderwriter`).

The coordination layer adds the other three lenses of the philosophy:

- **macro-organism / holarchy** — which holons exist, what each level provides
  that its constituents cannot, and how they nest;
- **De-Yi loop** — whether a coordinating centre is functional, upwardly
  accountable, nesting, and calibrated: the test is performance, not consent;
- **coordination ledger** — what was promised, by whom, to whom, over what
  horizon, whether it was redeemed or defaulted, and who carried the residual.

It is an optional `coordination` object on an `AuditPayload`. Existing payloads
remain valid, and the core `audit` command continues to run its existing checks.
A payload with a coordination object can be checked with the `coord` command, and
the report process uses it to build an internal **report brief** for the writer.

**Evolution note.** This single object is the aggregate form used by `coord` and the
current report brief. The pilot kernel suite
([KERNEL_SUITE.md](KERNEL_SUITE.md)) splits its four components into independent
`holon`, `promise`, `contradiction`, and `deyi` kernels, each with its own manifest entry,
output, and known gaps. New ethical questions belong in the suite, not appended to this
object; keep the fields here compatible with the slices the suite consumes.

## Payload shape

```json
{
  "topic": "short topic",
  "claims": [ ...core claims... ],
  "steps": [ ...core steps... ],
  "positions": [ ...core welfare positions... ],
  "coordination": {
    "asOf": "2026-12-16",
    "holons": [
      {
        "id": "H0",
        "name": "Utility-bill households",
        "kind": "household",
        "coordinationFunction": "reproduce labour and absorb the grid's fixed costs",
        "constituents": [],
        "basis": "billing unit nested in a local grid and state rate case",
        "evidenceRefs": ["T3"]
      }
    ],
    "contradictions": [
      {
        "id": "X0",
        "description": "The declared containment promise conflicts with the observed parallel Chinese stack.",
        "claimIds": ["C1", "C2"],
        "levelHolonId": "H2",
        "buyerOfLastResortHolonId": "H3",
        "resolution": "Resolved",
        "resolutionBasis": "The state suspended shipments and rewrote the rule.",
        "buyerPerformance": "Partial",
        "selfAuditMechanism": "none stated in the record",
        "evidenceRefs": ["T1", "T2"]
      }
    ],
    "promises": [
      {
        "id": "P0",
        "issuerHolonId": "H2",
        "beneficiaryHolonId": "H0",
        "promise": "The buildout will deliver cheaper, abundant intelligence.",
        "unit": "household electricity bill and access to AI services",
        "horizon": "2025-2027",
        "redemptionCondition": "Measurable net reduction in household cost or increase in access.",
        "basis": "declared",
        "status": "Partial",
        "shortfall": "Bills rose while access gains are not measured in the packet.",
        "outcomeBasis": "Rate increases and arrears appear in the trace; the dividend is not measured.",
        "residualBearerHolonId": "H0",
        "buyerOfLastResortHolonId": "H3",
        "evidenceRefs": ["T3", "T4"]
      }
    ],
    "deyi": [
      {
        "holonId": "H2",
        "tests": [
          {
            "kind": "FunctionalSubstitution",
            "outcome": "Unknown",
            "basis": "No removal counterfactual in the packet.",
            "counterfactual": "",
            "indicators": ["household bills", "small-builder entry"],
            "evidenceRefs": []
          },
          {
            "kind": "UpwardAccountability",
            "outcome": "Partial",
            "basis": "The centres depend on ratepayers but can externalise the bill.",
            "counterfactual": "",
            "indicators": ["liability caps", "rate-case exposure"],
            "evidenceRefs": ["T3"]
          },
          {
            "kind": "Nesting",
            "outcome": "Partial",
            "basis": "The buildout creates some capacity but raises fixed costs for marginal households.",
            "counterfactual": "",
            "indicators": ["small-builder entry", "household arrears"],
            "evidenceRefs": ["T3", "T4"]
          }
        ],
        "failureModes": ["AccountabilityDecoupling"],
        "notes": "Performance evidence is incomplete; do not turn Unknown into a failure."
      }
    ]
  }
}
```

All fields are required within `coordination` once the object is present. Optional
relationships use `""` (never a missing key): for example
`buyerOfLastResortHolonId = ""` means no buyer of last resort is named.

### `holons`

| Field | Meaning |
|---|---|
| `id` | unique holon id (`H0`, `H1`, ...); refer to it from other sections |
| `name` | human-readable name |
| `kind` | free-form: household, firm, platform, state, market, species, ... |
| `coordinationFunction` | what this level provides that its constituents cannot provide for themselves |
| `constituents` | ids of lower holons that constitute it (`[]` for an atomic holon) |
| `basis` | why this boundary/level is being used; whose frame is being applied |
| `evidenceRefs` | source ids supporting the function/boundary (may be empty when the map is interpretive) |

The holarchy is not a fixed ladder. `kind` is free-form and the graph is an
assertion of perspective, not an objective hierarchy. The kernel checks that the
graph is well-formed and reference-complete; it does not decide what the true
levels are.

### `contradictions` and the buyer of last resort

| Field | Meaning |
|---|---|
| `id` | unique contradiction id |
| `description` | the conflict between two legitimate claims that cannot be resolved at the level where it arises |
| `claimIds` | at least two core claim ids in tension |
| `levelHolonId` | the holon/level at which the contradiction arises |
| `buyerOfLastResortHolonId` | the holon that cannot pass the contradiction up and closes it; `""` if none is named |
| `resolution` | `Resolved`, `Unresolved`, `Deferred`, or `Unknown` |
| `resolutionBasis` | what the buyer actually did; required unless `resolution = Unknown` |
| `buyerPerformance` | `Pass`, `Partial`, `Fail`, or `Unknown` — whether that performance earned its authority |
| `selfAuditMechanism` | how the buyer's own errors are corrected or audited; `""` if none is stated |
| `evidenceRefs` | source ids for the resolution and performance |

A buyer of last resort is **not** a loss absorber or a funded underwriter. It
buys the contradiction by providing a resolution — a rule, a transfer, a
coordination mechanism. The Ant state and the U.S. export-control regime are
different kinds of final closure; the schema must be able to say so.

### `promises` (the coordination ledger)

| Field | Meaning |
|---|---|
| `id` | unique promise id |
| `issuerHolonId` | who issued the forward claim |
| `beneficiaryHolonId` | who was promised coordination |
| `promise` | the promised coordination or outcome |
| `unit` | what counts as one unit of the promise |
| `horizon` | issuance-to-redemption window |
| `redemptionCondition` | what would count as keeping the promise |
| `basis` | `contractual`, `regulatory`, `declared`, or `marketExpectation` (free-form string) |
| `status` | `Redeemed`, `Partial`, `Defaulted`, `Issued`, or `Unknown` |
| `shortfall` | what was not delivered; required for `Partial` and `Defaulted` |
| `outcomeBasis` | what the trace shows; required for any status other than `Issued`/`Unknown` |
| `residualBearerHolonId` | who carries the shortfall; `""` if unresolved |
| `buyerOfLastResortHolonId` | who closed or absorbed the default; `""` if none |
| `evidenceRefs` | source ids for the status and outcome |

`status = Issued` or `Unknown` must not be turned into `Defaulted`: absence of
evidence of redemption is not evidence of default. A price, valuation, margin,
or fee is a claim or a forecast, not the coordination surplus itself.

### `deyi` (the De-Yi loop)

Each assessment is for one `holonId`. `tests` must contain at least the three
core tests (`FunctionalSubstitution`, `UpwardAccountability`, `Nesting`);
`Subsidiarity` is optional.

| Test field | Meaning |
|---|---|
| `kind` | `FunctionalSubstitution`, `UpwardAccountability`, `Nesting`, `Subsidiarity` |
| `outcome` | `Pass`, `Partial`, `Fail`, `Unknown` |
| `basis` | the case-specific finding, not a restatement of the rule |
| `counterfactual` | for `FunctionalSubstitution`: what would happen if the function were removed; required unless `outcome = Unknown` |
| `indicators` | concrete units or metrics the verdict rests on |
| `evidenceRefs` | source ids (may be empty only when `outcome = Unknown`) |

`failureModes` is a list of `FunctionalDrift`, `AccountabilityDecoupling`,
`NestingInversion`, and/or `Calcification`, and must be consistent with the
tests: drift implies functional-substitution fail/partial, decoupling implies
upward-accountability fail/partial, inversion implies nesting fail/partial, and
calcification implies subsidiarity fail/partial or an explicit absence of
revision. `Unknown` is a first-class outcome and must not be represented as
`Fail`.

## Kernel checks

The coordination audit emits findings using a separate violation shape
`{kind, subject, detail}`. Structural checks include:

- holon ids are non-blank and unique; mandatory fields are non-blank;
  constituents resolve to holons; no self-constitution or cycles;
- contradiction ids are unique; `claimIds` has at least two ids and all resolve
  to core claims; `levelHolonId` and any non-blank buyer/performance references
  resolve; `resolutionBasis` is present for non-`Unknown` resolutions;
  `UnassignedBuyerOfLastResort` fires when a contradiction is `Resolved` or
  `Unresolved` but no buyer is named; `UnsupportedBuyerPerformance` fires when a
  non-`Unknown` performance has no evidence;
- promise references resolve; ids are unique; mandatory promise terms are
  non-blank; `UnsupportedPromiseStatus` fires when a non-`Unknown` status lacks
  an outcome basis or evidence; `UnassignedDefaultLoss` fires when a `Partial`
  or `Defaulted` promise names neither a residual bearer nor a buyer of last
  resort; `Partial`/`Defaulted` require a shortfall;
- De-Yi assessments have unique holon refs; the three core tests are present;
  non-`Unknown` outcomes require basis and evidence; a non-`Unknown`
  functional-substitution outcome requires a counterfactual; failure modes must
  match outcomes; `IncompleteDeYiAssessment`, `UnsupportedDeYiVerdict`, and
  `InconsistentFailureMode` are emitted accordingly.

### Kernel implementation notes (v1)

Where the prose above leaves room, the v1 kernel in `kernel/ECKernel.lean` takes these
deterministic positions (the full finding vocabulary, ordering, and report counts are in
`kernel/README.md`):

- `Calcification` is grounded only by a `Subsidiarity` test with outcome `Fail` or
  `Partial`. "Explicit absence of revision" is not a structured field, so the kernel does
  not infer calcification from free-text `notes`; `Unknown` never grounds a failure mode.
- `Issued` promises require at least one non-blank evidence ref (but no outcome basis);
  `Unknown` promises require nothing; `Redeemed`/`Partial`/`Defaulted` require both an
  outcome basis and evidence.
- Non-`Unknown` De-Yi outcomes also require at least one non-blank indicator. The
  functional-substitution counterfactual rule applies only to non-`Unknown` outcomes.
- `IncompleteDeYiAssessment` is emitted once per assessment, listing missing core tests in
  canonical order (`FunctionalSubstitution`, `UpwardAccountability`, `Nesting`).
- Failure-mode consistency is one-directional: a listed failure mode must be grounded by a
  matching `Fail`/`Partial` outcome, but a `Fail`/`Partial` test need not be listed in
  `failureModes`.
- `UnassignedBuyerOfLastResort` and `UnassignedDefaultLoss` fire only when the relevant
  reference is blank; a non-blank dangling id is reported as `UnknownHolonReference`.
- `unassignedBuyerCount` and `unassignedDefaultCount` count those two finding kinds;
  `unknownDeYiTestCount` counts De-Yi tests whose outcome is `Unknown`; `deyiCount` counts
  assessments, not tests.

The kernel **does not** emit a legitimacy score, a De score, a macro-organism
health score, a monetary redemption rate, or a verdict that an institution is
legitimate/illegitimate. It checks that the analysis names the holons, tests,
promises, evidence, and unknowns. The public report makes the argument.

## Commands

```bash
# core discourse + risk-transfer audit (unchanged)
python -m do_kernel verify --payload payload.json

# coordination audit on the optional coordination layer of the same payload
python -m do_kernel coord --payload payload.json
```

`coord` prints a JSON object with `topic`, `asOf`, `routedMode`, `violations`,
and counts. It exits 1 if the payload has no coordination layer or fails to
parse. The report process runs both commands and builds a report brief.

## Report process

The final essay is written from a **report brief**, not from an internal risk
ledger alone. The brief is assembled from the core audit, the coordination
audit, the payload's evidence references, and the source index. It includes:

1. the topic, observation date, and source map;
2. the holon map;
3. the contradiction(s), the buyer(s) of last resort, and what the record says
   about performance and self-audit;
4. the promise/redemption ledger with status, shortfall, and residual bearers;
5. the De-Yi tests with outcomes, counterfactuals, indicators, and unknowns;
6. the core risk-transfer positions and findings;
7. explicit `Unknown`/missing-evidence notes.

The writer's job is to render that analysis as one readable essay. It must not
invent facts, turn `Unknown` into failure, or name-check De-Yi/macro-organism
terms without a case-specific consequence. The rubric and plain-language
mapping are in `references/PHILOSOPHY_BRIEF.md` and
`references/REPORT_RUBRIC.md`.
