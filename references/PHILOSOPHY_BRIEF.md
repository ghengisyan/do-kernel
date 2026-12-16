# Philosophy Brief: The Three Lenses Behind a DO Kernel Report

This is the working framework for analysts who build a report brief and writers who
render it. It summarizes the three lenses of the Laozi-inspired philosophy that the
coordination layer makes operational:

1. the **macro-organism / holarchy** — which levels of coordination exist and what they
   give and take from the levels that constitute them;
2. the **De-Yi loop** — whether a coordinating centre earns its authority by performance
   and keeps itself accountable to the lower rungs;
3. the **coordination ledger** — what was promised, what was redeemed, what defaulted,
   and who carried the residual.

It is not a scoring system, not a source of case facts, and not a verdict. The kernel
checks the structure of an audit; the writer renders the analysis as an argument; the
rubric checks whether the essay actually carries these questions. Read this together with
[COORDINATION_SCHEMA.md](COORDINATION_SCHEMA.md) (data shape) and
[REPORT_RUBRIC.md](REPORT_RUBRIC.md) (editorial gates).

---

## 1. The macro-organism and the holarchy

A macro-organism persists by nesting coordination. Lower holons constitute a higher one;
the higher one in return coordinates and protects them. Cells constitute tissues, tissues
organs, organs a body. Households constitute grids, firms, and communities; those
constitute markets, agencies, and states. Each level exists because there is a function
the lower levels cannot perform for themselves: a household cannot build and balance a
power grid; a four-person startup cannot set a chip export regime or run a payments
clearing house.

**Reciprocal constitution.** The higher level is made of the lower one, and in return it
protects and enables it. The lower rungs accept coordination because the higher level
solves a problem they cannot solve alone. A level that takes resources, authority, or
risk-bearing capacity from the lower rungs while returning no coordination is extracting,
not coordinating.

**Levels are a perspective, not a ladder.** A boundary is chosen for a question. The same
firm is a higher holon relative to its teams and a constituent relative to its market or
regulator. The `basis` field records whose frame is being applied. A holon map is an
assertion of perspective; the kernel checks that it is well-formed, not that it is the one
true hierarchy. State the frame in the report when it matters.

**Enablement versus extraction.** Ask whether the higher level leaves the lower holons
more capable — more secure, more autonomous, better able to persist — or consumes their
capacity while leaving them the cost. Growth of the centre is not evidence of coordination;
what matters is what happens to the lower rungs that constitute it.

Plain questions:

- At what level is this coordination happening, and who constitutes whom?
- What does this level provide that its constituents cannot provide for themselves?
- Does the higher level leave the lower rungs more capable, or does it take their capacity
  and leave them the bill?

---

## 2. The De-Yi loop

*De* (德) is the attractor or functional quality that makes coordination coalesce around a
centre. It is authority as **authorship** — the capacity to generate a coherent pattern
others can participate in — not authority as command. *Yi* (一) is the unity that results.
The loop runs: functional De attracts participation, generates Yi, and persistence
validates and refines De. Power without functional benefit fails to generate genuine
unity; it produces coercion rather than coordination and eventually breaks.

Legitimacy in this framework is not granted by consent and not measured by a score. It is
diagnosed by **performance**: does the centre perform a function the lower rungs cannot
perform for themselves, under conditions that keep it accountable to their flourishing?

### The tests

**Functional substitution.** Remove this level or function. Do the lower rungs suffer
measurable, attributable harm? Not "do they complain?" and not harm only to the
coordinating body's own interests. If removal causes no measurable lower-rung harm, the
function may be spent or may be serving the centre rather than the lower rungs.

This test requires a **removal counterfactual**: a shutdown, strike, natural experiment,
historical comparison, or explicit evidence of what actually substitutes. A policy that
produces a bad outcome or a rival stack while it remains in force has not thereby failed
the functional-substitution test; that is evidence about its effects, which may belong to
accountability or nesting. State the counterfactual, or mark the test Unknown.

**Upward accountability.** Does the coordinating centre depend on the lower rungs for its
own persistence, and is that dependence structurally enforced? A centre passes when it
cannot thrive while the components it coordinates suffer — when their failure reaches it
through liability, shared exposure, dependence on their productivity or compliance, or a
consequence it cannot pass down. It is decoupled when it can externalise the cost: legal
immunity, information asymmetry, self-defined success metrics, extraction without
replenishment, and the ability to send the bill to someone below it.

**Nesting.** Does this level enable, rather than suppress, the flourishing of legitimate
lower-level coordination? A higher level that protects local capacity and steps in only
when it is exceeded passes. One that absorbs or eliminates lower sources of coordination
— independent builders, local institutions, competing platforms, household autonomy —
inverts the relationship. Look at what happens to lower-level capacity over time: its
atrophy while the centre grows is the inversion signal.

**Subsidiarity (optional, dynamic).** Does the centre calibrate its intervention to the
growing capacity of the lower rungs and yield function as they become able to perform it?
Refusal to adapt is **calcification**. Over-function is as illegitimate as under-function.

### Failure modes

| Failure mode | The break | Linked test |
|---|---|---|
| Functional Drift | The centre persists after its function is spent; removing it causes no measurable lower-rung harm. | Functional substitution |
| Accountability Decoupling | The centre severs its dependence on the lower rungs and can thrive while they suffer. | Upward accountability |
| Nesting Inversion | The centre consumes or suppresses lower-level capacity instead of enabling it. | Nesting |
| Calcification | The centre refuses to yield or recalibrate as lower capacity grows. | Subsidiarity |

**Unknown is a first-class outcome.** A missing counterfactual, a missing longitudinal
indicator, or a missing source is not a Fail. Say Unknown and say what evidence would
settle it. Failure modes must follow the test outcomes; never assert a failure mode
independently of the test it comes from.

---

## 3. The buyer of last resort

A **contradiction** is a conflict between two legitimate claims that cannot be resolved at
the level where it arises. Two communities share a river: one needs water for irrigation,
the other for drinking. Both claims are legitimate. A founder promises inclusion while a
regulator must protect solvency. A lab promises safety while its business depends on
deployment. A state promises a listing will be priced and then must decide whether to
suspend it.

The **buyer of last resort** is the holon that cannot pass the contradiction up and closes
it. It "buys" the contradiction by providing a resolution — a rule, a transfer, a
coordination mechanism, a backstop — that prevents the conflict from cascading into
collapse. Its authority is earned by performance: when it cannot buy the contradiction,
the unity fragments. A buyer is identified by function and by what it actually did, not by
its title, its size, or its stated intentions.

### Do not collapse the roles

The buyer is not automatically an insurer, a loss absorber, or a funded underwriter. Keep
these distinct; they can coincide in one entity, and usually do not.

| Role | What it does | Question to ask |
|---|---|---|
| **Buyer of last resort** | Closes the contradiction by a rule, transfer, or mechanism at the level where it can no longer be passed up. | Who could not pass it up, what did they do, and did it work? |
| **Loss absorber** | Actually carries the cost when a promise or rule fails. | Who pays? |
| **Residual bearer** | Carries the shortfall after a promise is partly kept or defaulted. | Who is left with the gap? |
| **Upside capturer** | Takes the margin, rent, gain, or authority. | Who benefits? |
| **Funded underwriter** | Is legally or financially bound, by an enforceable mechanism, to absorb specified failures. | Who posted enforceable capital against the failure? |

The state that suspends a listing is the buyer of last resort; subscribers, partner banks,
and borrowers carry losses and residuals. A regulator that rewrites a rule is a buyer, not
the loss absorber merely because it imposes costs. An announcement, an intention, or a
"the government will handle it" is not a funded mechanism. A bond, insurance contract,
liability rule, or automatic rebate is a funded mechanism only when the record shows it
exists and binds the party.

For the buyer, ask three things: what did they do; did performance match the claim; and
how are their own errors corrected or audited? `selfAuditMechanism` is how the buyer's own
mistakes are caught and fixed. "None stated in the record" means the source packet does
not show one; it does not prove that none exists in the world. Apply the same tests and
the same evidence standard to the buyer — especially when the buyer is a state, regulator,
or other actor the report treats as legitimate. That is the **symmetry** requirement.

---

## 4. The Sacred Ledger: promises, redemption, and the residual

Coordination runs on promises: forward claims on coordination issued by a holon. Money,
credit, listing prices, safety commitments, capacity reservations, and guarantees are
promises or claims about future coordination. The **ledger** is the record of what was
promised, by whom, to whom, over what horizon, what was redeemed, what defaulted, and who
carried the residual.

A complete entry names the **issuer**, the **beneficiary**, the **promise**, the **unit**
(what counts as one unit of the promise), the **horizon**, the **redemption condition**
(what would count as keeping it), the **basis** (contractual, regulatory, declared, or
market expectation), and the **status**.

**Redemption is delivered coordination, not a price.** A price, valuation, margin, fee, or
announcement is a claim or forecast about future coordination; it is not the coordination
surplus itself. A promise-issuer saying it delivered is a claim, not evidence of delivery.
Look for delivered capacity, a measured outcome, or the beneficiary actually receiving what
was promised. The **coordination surplus** is additional coordination capacity generated
beyond what the intervention consumed — solved problems, added capacity, security, or
access that did not exist before. **Rent** is payment for a position, scarcity, or
authority without delivered capacity. A fee on a flow or a margin on a valuation is not
proof of surplus.

| Status | Meaning |
|---|---|
| Issued | The promise exists in the record; no redemption evidence yet. |
| Redeemed | The promised coordination was delivered against its condition, with evidence. |
| Partial | Some delivery; a shortfall is evidenced. |
| Defaulted | The redemption condition failed, with evidence. |
| Unknown | The status cannot be determined from the record. |

`Issued` and `Unknown` must never be turned into `Defaulted`: absence of evidence of
redemption is not evidence of default. `Partial` and `Defaulted` require a shortfall; any
outcome status requires an outcome basis and evidence.

When a promise is partly kept or defaulted, ask who carries the **residual** and who
**closed** it. The residual bearer is often a lower holon; the buyer of last resort may be
the entity that steps in by rule or transfer. Those are different questions, and the
report should answer both.

Plain questions:

- What was promised, by whom, to whom, over what horizon?
- What would count as redemption, and what was actually redeemed?
- Was the status Redeemed, Partial, Defaulted, Issued, or Unknown — and on what evidence?
- Who carried the shortfall, and who closed the contradiction?
- Is the gain new coordination capacity, or rent on a position?

---

## 5. Plain-language mapping

The public essay carries these questions in ordinary English. Framework names may appear
sparingly when they clarify, but the argument must not depend on them.

| Lens or term | Ask in plain English | What makes it a finding |
|---|---|---|
| Coordination problem | Which two legitimate claims collide at a level that cannot resolve them? | The conflict is pushed down; one claim is treated as inevitable or as a future that must arrive. |
| Holon / level | At what level is this coordinated, and who constitutes whom? | Levels are conflated; a gain at the centre is counted as a gain for the lower rungs it takes from. |
| Enablement vs extraction | Does the higher level leave the lower more capable? | Lower capacity atrophies while the centre grows; the lower rung gets the cost and no added capacity. |
| Functional substitution | What breaks for the lower rungs if this level or function is removed? | There is a removal counterfactual and lower-rung harm is absent; or no counterfactual exists and the test is Unknown. |
| Upward accountability | Can the centre thrive while the lower rungs suffer? | Dependence is not enforced; immunity, information asymmetry, self-set metrics, or cost passed down. |
| Nesting | Does the higher level enable or suppress lower-level capacity? | The centre absorbs or eliminates legitimate lower sources of coordination. |
| Subsidiarity / calcification | Does the centre yield as lower capacity grows? | Over-function persists; no revision, sunset, or calibration to lower capacity. |
| Buyer of last resort | Who cannot pass the contradiction up, and what did they do? | No buyer is named where one is needed; or the buyer's performance and self-audit are not examined. |
| Loss absorber / residual bearer | Who pays when the promise fails? | A named lower holon carries the cost with no recourse; the state is mislabelled as the loss absorber. |
| Funded underwriter | Who posted enforceable capital against the failure? | No bond, liability rule, rebate, or other enforceable mechanism exists; only an intention is named. |
| Promise / redemption | What was promised and what was redeemed? | A delivered-capacity gap; price or announcement treated as redemption. |
| Coordination surplus vs rent | Is the gain new capacity, or a toll on a position? | Valuation, margin, or fee presented as delivered benefit. |
| Self-audit | How does the centre correct its own errors? | No mechanism is stated in the record; the report claims one exists without evidence. |

---

## 6. Cautions for the report

- **No De score, no legitimacy score.** There is no index, rank, or "legitimate/illegitimate"
  certificate. Findings are case-specific test outcomes with evidence and unknowns.
- **No checklist and no name-dropping.** A public essay is an argument, not a glossary. Do
  not sprinkle "De-Yi", "holon", "macro-organism", or "Sacred Ledger" to sound deep. Use a
  framework name only when it genuinely clarifies, and always with a case-specific
  consequence. A framework-naive reader should be able to retell the case; a
  framework-aware reader should be able to locate the tests.
- **Do not turn Unknown into failure.** Missing counterfactuals, missing longitudinal data,
  and missing sources are Unknown. Say what is unknown and what would settle it.
- **Do not claim a bond or mechanism exists without evidence.** "The state would step in,"
  "the operator would be liable," and "a review would catch it" are claims, not mechanisms,
  unless the record shows the rule, contract, or practice.
- **Do not infer default from silence.** `Issued` and `Unknown` are not `Defaulted`.
- **Do not invent universal negatives.** "No one," "neither side," "every institution," and
  "the public" need evidence; scope the claim to what the record shows.
- **Do not treat price, valuation, margin, or fee as surplus.** These are claims or
  forecasts about future coordination, not delivered coordination.
- **Do not conflate the roles.** Buyer of last resort, loss absorber, residual bearer,
  upside capturer, and funded underwriter answer different questions.
- **Do not audit only the villain.** Apply the tests to the state, regulator, platform, or
  other actor the report treats as legitimate. The buyer must be tested too.
- **Do not claim a self-audit exists because none is mentioned.** Say "none is stated in
  the record."
- **Do not state more than the record supports.** The kernel checks structure, not truth;
  the source packet is the limit of the facts; the report states its limits and the
  evidence that would falsify its reading.
