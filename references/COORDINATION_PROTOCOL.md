# Coordination extraction protocol

Use this file when a host agent is building the optional `coordination` object of an
`AuditPayload` from a source packet and the core claims. The data shape, enums, and kernel
checks are defined in [COORDINATION_SCHEMA.md](COORDINATION_SCHEMA.md); this file is the
extraction and honesty protocol. Read both before writing.

The core extraction remains the entry point: claims, inference steps, and welfare
positions are still extracted and verified first. The coordination layer is a **second
pass** over the same source packet. It adds the three lenses that the core risk ledger
does not carry:

- the **holon map** — which levels of coordination exist, what each provides to its
  constituents, and how they nest;
- **contradictions and the buyer of last resort** — the conflicts that cannot be resolved
  at the level where they arise and the entity that closes them;
- the **promise ledger** and the **De-Yi tests** — what was promised and redeemed, and
  whether the coordinating centre is functional, accountable, nesting, and calibrated.

The framework is explained in [PHILOSOPHY_BRIEF.md](PHILOSOPHY_BRIEF.md). The report that
follows is described in [REPORT_PROTOCOL.md](REPORT_PROTOCOL.md) and graded with
[REPORT_RUBRIC.md](REPORT_RUBRIC.md).

**Suite note.** The four components described here are also the inputs to the pilot
[kernel suite](KERNEL_SUITE.md): `holon`, `promise`, `contradiction`, and `deyi` kernels
read slices of the same coordination object. The protocol remains the extraction guide;
the suite is the modular verification/research architecture and declares its known gaps.

---

## When to run this pass

Run the coordination pass when the packet can support at least one of the three lenses and
the report is meant to carry the full analysis. A packet with a declared text and a
meaningful execution trace usually can. Do not manufacture a coordination layer to fill a
form: if the packet cannot support any of the lenses, omit the `coordination` object and
say so in the working paper, or run a smaller core audit only.

You do not need to fill every field with findings. The object should contain what the
record supports and mark the rest honestly as `Unknown`, empty, or "none stated." An empty
`evidenceRefs` on a non-`Unknown` finding is a kernel finding, not a shortcut.

All fields shown in [COORDINATION_SCHEMA.md](COORDINATION_SCHEMA.md) are required once the
`coordination` object is present. Optional relationships use `""` (never a missing key).
Do not add non-schema keys; record narrative gaps in the fields the schema provides and in
the working paper's limits section.

---

## Inputs

- the source map from core extraction (`D`, `T1`, `T2`, ...), with URLs or file paths;
- the core claims (ids, actors, texts, units, source ids) — contradictions must reference
  at least two existing claim ids;
- the core positions (declared promise, actual mechanism, upside capturer, loss absorber,
  funded-underwriter flag) — keep the coordination layer consistent with them;
- the full source text for counterfactuals, promise conditions, and evidence.

## Workflow

1. **Holon map.** Choose the levels relevant to the coordination problem and state the
   perspective in `basis`.
2. **Contradictions and buyer of last resort.** Identify the tension between legitimate
   claims, the level where it arises, the buyer, and what the buyer did.
3. **Promise ledger.** Extract forward claims on coordination and test whether they were
   redeemed, partly redeemed, or defaulted.
4. **De-Yi tests.** Test the coordinating holon(s), including the buyer and any actor the
   report treats as legitimate.
5. **Coverage gaps.** Note what the packet cannot support and carry the gaps into the
   brief's Unknowns.
6. **Validate.** Run the core audit and the coordination audit; fix structural errors and
   genuine extraction mistakes, not evidence.

---

## Honesty rules (apply to every field)

These rules are stated once here and repeated where a field is easy to get wrong. They are
the difference between an analysis and a form filled in to look complete.

- **Unknown, claimed, and evidenced are different things.** `Unknown` means the record
  cannot settle it. A *claimed* status is an actor's assertion ("we delivered", "the bond
  is unnecessary") and belongs in the basis/outcome text as a claim, not as an evidenced
  outcome. An *evidenced* finding has a source reference to the delivered coordination, the
  shortfall, or the mechanism itself.
- **No inferred defaults.** Do not infer a `Defaulted` status, a buyer of last resort, a
  residual bearer, a self-audit, or a bond/mechanism from silence or from what would be
  sensible. Use `Unknown`, `""`, or empty lists when the record does not say.
- **No invented counterfactuals.** A removal counterfactual must come from the packet
  (shutdown, strike, natural experiment, comparison case, explicit substitute). If it is
  not there, the functional-substitution outcome is `Unknown`.
- **Roles are distinct.** Buyer of last resort, loss absorber, residual bearer, upside
  capturer, and funded underwriter answer different questions. Do not let one stand in for
  another.
- **Unknown is not failure.** Do not turn an `Unknown` outcome, a missing source, or an
  unstated mechanism into `Fail` or `Defaulted`.
- **Symmetric tests.** Test the buyer and any actor treated as legitimate on the same
  terms as the actor being criticized.
- **The holon map is perspective.** State whose frame and boundary you use; do not present
  it as the objective hierarchy.

---

## 1. Holons

A holon is a level of coordination, not merely a named actor. Name the function it
performs that its constituents cannot perform for themselves; a "holon" that only
re-labels an actor with no such function is not useful.

| Field | Extraction instruction |
|---|---|
| `id` | `H0`, `H1`, ...; refer to these ids everywhere else. |
| `name` | Human-readable name used by the report (the report will not use the id). |
| `kind` | household, firm, platform, state, market, regulator, species, ...; free-form. |
| `coordinationFunction` | What this level provides that its constituents cannot provide for themselves. Use a sentence, not a slogan. |
| `constituents` | Ids of the lower holons that constitute it; `[]` for an atomic holon. |
| `basis` | Why this boundary and level are chosen; whose frame is being applied. "Levels" are a perspective, not an objective ladder. |
| `evidenceRefs` | Source ids for the function or boundary; may be `[]` when the map is interpretive, but say so in `basis`/working notes. |

Include at least the level where the contradiction arises, the level below it, and the
buyer of last resort. Do not add levels solely to mirror every actor in the trace. Do not
claim a boundary is objective; the kernel checks that the graph is well-formed and
reference-complete, not that the levels are the true ones.

## 2. Contradictions and the buyer of last resort

A contradiction is a conflict between **two legitimate claims** that cannot be resolved at
the level where it arises. A disagreement where one side is simply wrong is not a
contradiction. A generic complaint that "the promise failed" is not a contradiction.

| Field | Extraction instruction |
|---|---|
| `id` | `X0`, `X1`, ... |
| `description` | The two claims in tension and the level at which they collide; one or two sentences. |
| `claimIds` | At least two core claim ids that are in tension. |
| `levelHolonId` | The holon/level where the contradiction arises. |
| `buyerOfLastResortHolonId` | The holon that cannot pass the contradiction up and closes it; `""` if none is named. |
| `resolution` | `Resolved`, `Unresolved`, `Deferred`, or `Unknown`. Use `Resolved` only when the record shows the contradiction was actually closed; `Unresolved` when it remains open; `Deferred` when closure is postponed by a stated rule or timeline; `Unknown` when the record does not show it. |
| `resolutionBasis` | What the buyer actually did: a rule, transfer, mechanism, or decision. Required unless `resolution` is `Unknown`. This is not the buyer's stated intention. |
| `buyerPerformance` | `Pass`, `Partial`, `Fail`, or `Unknown`: whether that performance earned the buyer's authority. Judge against what the buyer claimed to do, not against the buyer's good intentions. |
| `selfAuditMechanism` | How the buyer's own errors are corrected or audited; `""` when none is stated in the record. |
| `evidenceRefs` | Source ids for the resolution and performance. |

**Roles are not synonyms.** A buyer of last resort closes the contradiction by rule,
transfer, or mechanism. The loss absorber carries the cost; the residual bearer carries the
shortfall; the upside capturer takes the gain; a funded underwriter is bound by an
enforceable mechanism. An entity can occupy more than one role, but do not assume it does.
In particular:

- do not mark the state or regulator as the loss absorber because it changed the rule;
- do not mark a buyer as a funded underwriter unless the record shows an enforceable
  mechanism;
- do not invent a buyer when the record names none — set `buyerOfLastResortHolonId` to `""`
  and leave `resolution` honest;
- do not invent a self-audit; `""` means "none stated in the record," not "none exists."

## 3. Promises (the coordination ledger)

A promise is a forward claim on coordination. Extract the promises that are load-bearing
for the case, not every slogan. For each:

| Field | Extraction instruction |
|---|---|
| `id` | `P0`, `P1`, ... |
| `issuerHolonId` | Who issued the forward claim. |
| `beneficiaryHolonId` | Who was promised coordination. |
| `promise` | The promised coordination or outcome, in plain terms. |
| `unit` | What counts as one unit of the promise (a household bill, a loan, a listing allocation, a capacity reservation, a threshold). |
| `horizon` | Issuance-to-redemption window (dates or a stated period). |
| `redemptionCondition` | What would count as keeping the promise. This must be testable against the record. |
| `basis` | `contractual`, `regulatory`, `declared`, or `marketExpectation`. Use `declared` for a speech or statement of intent, `contractual` for a binding contract, `regulatory` for a rule or licence condition, `marketExpectation` for a price or expectation the record treats as relied on. |
| `status` | `Redeemed`, `Partial`, `Defaulted`, `Issued`, or `Unknown`. |
| `shortfall` | What was not delivered. Required for `Partial` and `Defaulted`; `""` otherwise. |
| `outcomeBasis` | What the trace shows. Required for every status except `Issued` and `Unknown`. |
| `residualBearerHolonId` | Who carries the shortfall; `""` if unresolved/unnamed. |
| `buyerOfLastResortHolonId` | Who closed or absorbed the default; `""` if none. |
| `evidenceRefs` | Source ids for the status and outcome. |

**Status rules.**

- `Issued`: the promise exists in the record; no redemption evidence yet.
- `Redeemed`: the promised coordination was delivered against the redemption condition,
  with evidence.
- `Partial`: some delivery, and a shortfall is evidenced.
- `Defaulted`: the redemption condition failed, with evidence.
- `Unknown`: the record cannot settle it. Explain why in `outcomeBasis` if useful.

`Issued` and `Unknown` must not be turned into `Defaulted`. Absence of evidence of
redemption is not evidence of default. Do not mark a promise `Redeemed` because the issuer
says it delivered; a claim of delivery is not delivered coordination. Put the self-report
in `outcomeBasis` and use `Unknown` unless the record shows delivery. A price, valuation,
margin, or fee is a claim or forecast about future coordination, not the coordination
surplus itself; it never by itself establishes `Redeemed`.

## 4. De-Yi tests

Assess the coordinating holon(s). At minimum, test the buyer of last resort or the main
issuer — and test any actor the report treats as legitimate or as the solution. A report
that only tests the "bad" actor is not symmetric and will fail the rubric.

Each assessment covers one `holonId`. `tests` must include the three core tests:

- **FunctionalSubstitution** — remove this level or function: do the lower rungs suffer
  measurable, attributable harm? The `counterfactual` is required unless the outcome is
  `Unknown`. It must be a real removal counterfactual (shutdown, strike, natural
  experiment, comparison case, explicit substitute), not a bad outcome while the function
  remains in force.
- **UpwardAccountability** — does the centre depend on the lower rungs in a structurally
  enforced way, or can it thrive while they suffer? Look for liability, shared exposure,
  dependence on lower-rung health/compliance/productivity, or a cost it cannot pass down.
  Look for decoupling: legal immunity, information asymmetry, self-set success metrics,
  extraction without replenishment.
- **Nesting** — does this level enable or suppress lower-level capacity? Look at what
  happens to lower-rung capacity, autonomy, and solvency over time.
- **Subsidiarity** (optional) — does the centre calibrate to growing lower-level capacity
  and yield function as it becomes performable? Refusal is calcification.

| Test field | Extraction instruction |
|---|---|
| `kind` | `FunctionalSubstitution`, `UpwardAccountability`, `Nesting`, or `Subsidiarity`. |
| `outcome` | `Pass`, `Partial`, `Fail`, or `Unknown`. |
| `basis` | The case-specific finding, not a restatement of the rule. |
| `counterfactual` | For functional substitution: what would happen if the function were removed; required unless `outcome` is `Unknown`; `""` otherwise. |
| `indicators` | Concrete units or metrics the verdict rests on (bills, arrears, entry, capacity, liabilities, cases). |
| `evidenceRefs` | Source ids; may be empty only when `outcome` is `Unknown`. |

`failureModes` is a list of `FunctionalDrift`, `AccountabilityDecoupling`,
`NestingInversion`, and/or `Calcification`. Failure modes must match the tests: drift
requires functional-substitution fail/partial; decoupling requires upward-accountability
fail/partial; inversion requires nesting fail/partial; calcification requires
subsidiarity fail/partial or an explicit absence of revision. Do not assert a failure
mode that no test supports.

`Unknown` is a first-class outcome. Missing counterfactuals, missing longitudinal data,
and missing sources produce `Unknown`, not `Fail`. Failure modes are not a scoring of the
holon's people; they describe which function broke.

`notes` should record coverage gaps and cautions for the writer (for example, "No removal
evidence in the packet; do not turn Unknown into a failure").

---

## 5. Consistency with the core layer

- Every `claimIds` entry and every non-blank holon reference must resolve.
- Keep roles consistent: if the core position names a loss absorber, the promise ledger
  and contradiction should not silently name a different one as the same role. If the
  coordination pass reveals that the core position conflated buyer with loss absorber,
  correct the core position too, or explain the difference in the brief; do not leave two
  contradictory accounts in one payload.
- Source labels must match the source map. Never cite a label absent from the packet.
- The coordination layer does not replace the core layer: the report still uses the core
  claims, steps, and positions, and the core audit still runs.
- The kernel checks structure, not truth. A structurally clean coordination object can
  still be wrong about the case; quote fidelity, source selection, and counterfactual
  honesty remain the extractor's responsibility.

---

## 6. Coverage gaps

Record gaps honestly and in the right place:

- missing counterfactual or longitudinal data → `outcome: "Unknown"` with a `basis` that
  says what is missing and what would settle it, plus `evidenceRefs: []`;
- no buyer named → `buyerOfLastResortHolonId: ""` and resolution `Unresolved`/`Unknown` as
  appropriate;
- no self-audit in the record → `selfAuditMechanism: ""` and a note that none is stated;
- no evidence of redemption → status `Issued` or `Unknown`, not `Defaulted`;
- operator contract or other key document absent → record it in `notes` on the relevant
  De-Yi assessment and in the working paper's limits;
- a promise whose beneficiary or unit is not described in the record → do not invent it;
  use the narrowest honest phrasing and mark the gap.

Do not add non-schema keys for coverage. The report brief builder carries missing fields,
empty evidence references, `Unknown` outcomes, and unresolved references into its
explicit Unknowns section; the report must preserve them.

---

## 7. Minimal example

A complete, small example is in
[tests/fixtures/coordination_payload.json](../tests/fixtures/coordination_payload.json).
Its shape, showing the required top-level keys, is:

```json
{
  "asOf": "2026-12-16",
  "holons": [{"id": "H0", "name": "...", "kind": "...", "coordinationFunction": "...", "constituents": [], "basis": "...", "evidenceRefs": ["D"]}],
  "contradictions": [{"id": "X0", "description": "...", "claimIds": ["C1", "C2"], "levelHolonId": "H1", "buyerOfLastResortHolonId": "H1", "resolution": "Resolved", "resolutionBasis": "...", "buyerPerformance": "Partial", "selfAuditMechanism": "", "evidenceRefs": ["D", "T1"]}],
  "promises": [{"id": "P0", "issuerHolonId": "H1", "beneficiaryHolonId": "H0", "promise": "...", "unit": "...", "horizon": "...", "redemptionCondition": "...", "basis": "regulatory", "status": "Partial", "shortfall": "...", "outcomeBasis": "...", "residualBearerHolonId": "H0", "buyerOfLastResortHolonId": "H1", "evidenceRefs": ["T1"]}],
  "deyi": [{"holonId": "H1", "tests": [{"kind": "FunctionalSubstitution", "outcome": "Unknown", "basis": "...", "counterfactual": "", "indicators": [], "evidenceRefs": []}], "failureModes": [], "notes": "..."}]
}
```

Every `deyi` assessment needs all three core tests, even when the outcome is `Unknown`.

---

## 8. Validation loop

1. Attach `coordination` to the payload JSON (top-level key beside `topic`, `claims`,
   `steps`, and `positions`) and run the core audit:

   ```bash
   python -m do_kernel verify --payload payload.json
   ```

2. Run the coordination audit (see [COORDINATION_SCHEMA.md](COORDINATION_SCHEMA.md) for the
   command and its checks):

   ```bash
   python -m do_kernel coord --payload payload.json
   ```

3. Fix structural errors and genuine extraction mistakes. Do not delete a `Unknown` or
   downgrade a finding to make the check pass. Do not add evidence that is not in the
   packet.
4. Build the report brief from the payload, the core audit, the coordination audit, and
   the source map; then write the report from the brief. See
   [REPORT_PROTOCOL.md](REPORT_PROTOCOL.md).
5. The kernel checks structure, not truth. The brief assembles the analysis; the writer
   renders it; the rubric checks the essay; a human decides.
