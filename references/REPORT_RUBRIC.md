# Report Rubric

This rubric is for the critic who reviews a public report before publication. It is
separate from the deterministic report check: `check-report` enforces format, style, and
leakage rules; this rubric asks whether the essay actually carries the analysis. A report
that passes `check-report` can still fail the rubric. A report that fails the rubric must
not be published as the finished essay.

Use it as a gate checklist, not a score. Do not average the gates into a legitimacy score
for the institution, and do not treat a pass as proof that the report is true. The kernel
checks structure; the writer renders an approved analysis; the critic applies this rubric;
a human makes the publication decision.

The framework questions are explained in [PHILOSOPHY_BRIEF.md](PHILOSOPHY_BRIEF.md). The
brief that a report must render is described in
[REPORT_PROTOCOL.md](REPORT_PROTOCOL.md).

---

## Preconditions

1. **Provenance.** The report derives from a verified run and an approved report brief
   (or, for host-orchestrated work, an equivalent analysis that names its sources and
   core audit). The run, payload, brief, and report should be traceable to one another.
2. **Read the brief first.** The critic compares the essay against the brief, not against
   the critic's own view of the case. If the brief is wrong, fix the brief; do not ask the
   writer to patch it in prose.
3. **Read the sources when a claim is load-bearing.** The report may use only facts,
   numbers, dates, names, and quotes present in the source material. Check that inline
   links point to the source that supports the sentence.
4. **No coordination analysis, no new-style report.** If neither the payload's coordination
   audit nor an equivalent analysis in the brief supplies holons, promises, and tests, the
   report can only be a legacy risk-transfer essay; it cannot pass gates G1–G6. Build the
   coordination layer and brief first.

---

## Hard gates (automated or mechanically checkable)

Run:

```bash
python -m do_kernel check-report --file report.md
```

The check must pass. It enforces:

- one `# ` title, then continuous paragraphs; no section headings, subheadings, bullet or
  numbered lists, tables, blockquotes, code fences, footnotes, or separate references list;
- at least two inline links to direct sources; no search-engine result links;
- no internal or legacy terms: `1L`, `2L`, `1P`, `2P`, `f6_Now`, `f4_Then`, internal
  violation names, `DO Kernel`, `Discourse Ontology`, `risk score`, `payload`, `JSON`,
  `Lean`, internal claim/source IDs such as `C4` or `T7`, or coordination IDs such as
  `H0`, `X0`, or `P0` (ordinary uses such as `H100` GPUs, `H2 2026`, and `P0 incident` are
  left alone);
- no audit-structure leakage: no "all five positions", "the fourth position", "the
  report brief", "the coordination layer", or "the kernel found..." phrasing; do not
  describe the audit process or enumerate the analyst's position table;
- no banned antithetical templates such as "was never the problem. The problem was",
  "is not the question. The question is", or "the difference is not the issue. The issue
  is";
- no stock AI phrasing from the configured list, and no report outside the word limits.

A passing check is necessary, not sufficient. The critic then applies the editorial gates.

---

## Editorial gates

Each gate is Pass, Fail, or Needs work. A failure must cite the sentence or missing
element. The five movements below are what the gates are asking the essay to carry; the
essay should not announce them.

### G1 — The coordination contradiction

**Question.** What are the two legitimate claims in tension, at what level do they arise,
and why can that level not resolve them?

**Pass when.** The essay states a specific contradiction between two claims that have a
real basis in the record — not a generic attack on "rhetoric" and not simply "the promise
was not kept." Both sides are granted their legitimacy. The essay shows why the conflict
cannot be settled at the level where it starts and therefore who or what has to close it.

**Fail when.** The essay only says that someone captured upside and someone else absorbed
a loss; or it treats one claim as obviously false from the start; or it lists several
disconnected gripes without a contradiction.

### G2 — The holon map and the level story

**Question.** Which levels of coordination are in play, what does each provide that its
constituents cannot provide for themselves, and does the higher level leave the lower more
capable?

**Pass when.** At least two levels are named and related: who constitutes whom, what the
higher level coordinates or protects, and whether the relationship is reciprocal or
extractive. The essay treats the boundary as a perspective where that matters, and it
asks what happens to lower-level capacity, not only what happens to the centre.

**Fail when.** "Holon" or "level" is a label attached to a list of actors with no function
attached; the essay treats the state or market as an undifferentiated backdrop; or it
assumes a hierarchy is natural without saying what each level does.

### G3 — The promise and redemption trace

**Question.** What was promised, by whom, to whom, over what horizon, and what was
redeemed, partially redeemed, or defaulted?

**Pass when.** At least one concrete promise is traced from issuer to beneficiary through
the record: the unit, horizon, redemption condition, delivered coordination or shortfall,
evidence, residual bearer, and who closed the gap. The essay distinguishes a price,
valuation, margin, or announcement from delivered coordination. It does not call an
`Issued` or `Unknown` promise defaulted.

**Fail when.** "Promise" means only "the rhetoric said X" with no redemption test; the
essay treats a valuation or fee as proof of delivered benefit; or it asserts default from
the absence of evidence.

### G4 — The De-Yi tests, applied or explicitly unknown

**Question.** Is the coordinating centre functional, upwardly accountable, selective in
what it enables, and calibrated? What did the removal counterfactual, the dependence
trace, and the lower-level capacity show — or why is the answer Unknown?

**Pass when.** The essay applies the tests in plain language to at least the main
coordinating centre:

- **functional substitution** — what would happen to the lower rungs if this level or
  function were removed, with a real removal counterfactual; a bad outcome while the
  function remains in force is not a removal counterfactual;
- **upward accountability** — whether the centre depends on the lower rungs in an
  enforced way or can thrive while they suffer;
- **nesting** — whether lower-level capacity grows or atrophies under the higher level;
- where relevant, **subsidiarity/calcification** — whether the centre yields as lower
  capacity grows.

Each applied test names the evidence and the indicator it rests on. Where the record
cannot settle a test, the essay says Unknown and says what evidence would settle it. It
does not convert Unknown into failure.

**Fail when.** The tests are named but not applied; "functional substitution" is used as a
synonym for "the policy failed"; a test verdict has no counterfactual, indicator, or
evidence; an Unknown is reported as a failure; or failure modes are asserted without the
test they come from.

### G5 — Buyer of last resort, loss absorber, residual bearer, underwriter

**Question.** Who could not pass the contradiction up and closed it; who actually paid;
who carried the residual; who posted enforceable capital?

**Pass when.** The essay distinguishes these roles and names each from the record. The
buyer of last resort is identified by what it did — a rule, transfer, or mechanism — not
by its title. The buyer is not automatically called the loss absorber or the insurer. The
essay says whether a funded underwriter exists and, if none does, says so without
pretending an intention or a backstop is a mechanism.

**Fail when.** "The state was the loss absorber" because the state acted; "the
underwriter" is used for whoever ended up paying; a bond, liability rule, or review is
claimed without evidence; or the report stops at "no enforceable underwriter" without
explaining who did buy the contradiction.

### G6 — Symmetry

**Question.** Are the same tests applied to the actor the report treats as legitimate, the
state, the regulator, or the buyer of last resort?

**Pass when.** The buyer's performance and self-audit are examined on the same terms as
the actor it overrides — the same demand for evidence, counterfactuals, indicators, and
limits. The essay does not treat the state's closure as self-justifying or its claims as
neutral facts. If the record cannot settle the buyer's performance, the essay says
Unknown.

**Fail when.** Only the declared actor, platform, or "villain" is tested; the state or
regulator is treated as the solution, the neutral referee, or the "real loss absorber"
without a test; or the state's own promises are exempted from the promise ledger.

### G7 — Limits and falsifiers

**Question.** What does the record not show, and what would count against the report's
reading?

**Pass when.** The essay states the limits of the evidence and the report's claims:
missing counterfactuals, unmeasured outcomes, sources not in the packet, and at least one
concrete observation or document that would change the verdict. Unknowns are explicit and
have the same standing as findings.

**Fail when.** There are no unknowns; uncertainty is a closing hedge; the report implies
the audit has settled what the source packet cannot; or it recommends policy beyond what
the record supports.

### G8 — Anti-generic test

**Pass when.** A reader can identify the case from the essay's facts: named actors, dates,
amounts, units, mechanisms, and the specific contradiction. The analysis would not survive
a find-and-replace to another case.

**Fail when.** The paragraphs could be moved to any corporate scandal, any regulator, or
any "AI race" essay; the essay is mostly framework vocabulary plus generic claims about
power.

### G9 — Anti-name-drop and both reader tests

**Pass when.**

- **Framework-naive reader:** can retell the coordination problem, who promised what, what
  was redeemed, who carried the residual, who closed the contradiction, and what the
  tests found — in ordinary language, without needing the framework names.
- **Framework-aware reader:** can locate the three De-Yi tests, the buyer of last resort,
  the promise/redemption trace, and the holon levels in the essay, and can see which test
  outcomes are Unknown and why.

Framework names may appear sparingly where they clarify. Every name used earns its place
with a case-specific consequence; the essay does not read like a glossary, a checklist,
or a sermon. A good essay can omit the names entirely and still satisfy the
framework-aware reader.

**Fail when.** The essay is a tour of terms; it names "De-Yi", "holon", "macro-organism",
or "Sacred Ledger" without a case-specific finding; a reader can retell the jargon but
not the case; or the tests cannot be located because the essay only uses generic language
about "accountability" and "risk".

### G10 — Evidence discipline

**Pass when.** Every load-bearing fact, number, date, name, and quote traces to the source
packet and is linked inline; the report distinguishes what the record shows from what an
actor claims; it does not assert universal negatives ("no one," "neither side," "every
institution") without evidence; it does not treat price/valuation/margin as surplus; it
does not claim a mechanism or self-audit exists without evidence; and it does not present
the audit as a truth certificate.

**Fail when.** Any invented fact, URL, or mechanism; an actor's claim is reported as
delivered capacity; a universal negative is used for rhetorical force; or the essay
implies a verdict the brief does not support.

---

## The five movements

The essay does not need section headings, and it should not announce a plan. A passing
report carries the following five movements in some natural order; the gates test whether
each movement is actually there.

1. **The coordination problem.** The contradiction between legitimate claims, the level
   where it arises, and why that level cannot resolve it. (G1)
2. **The levels and what they provide.** The holon map: who constitutes whom, what each
   level provides, and whether the higher level enables or extracts. (G2)
3. **What was promised and what was redeemed.** The promise ledger: issuer, beneficiary,
   unit, horizon, redemption, shortfall, residual. (G3)
4. **What the tests find.** Functional substitution with a real counterfactual, upward
   accountability, nesting, and the unknowns. (G4)
5. **Who buys the contradiction and who carries the residual.** Buyer of last resort
   against loss absorber, residual bearer, and funded underwriter; the buyer's own
   performance and self-audit; limits and falsifiers. (G5, G6, G7)

A report can open with the contradiction and then move through the levels, the promises,
the tests, and the roles; or it can open with the promise and work outward. What it must
not do is write a flat liability essay and leave the framework's questions unanswered.

---

## Anti-patterns (automatic fail)

- **Flat liability essay.** The thesis is only "upside was captured by X and losses were
  absorbed by Y," with no coordination problem, levels, promises, tests, or buyer of last
  resort.
- **Generic risk-transfer story.** "Risk was transferred to the public" or "the state
  stepped in" without naming the mechanism, the level, the promise, or the evidence.
- **Buzzword dump.** Framework terms sprinkled over the same v0 essay. If removing the
  terms leaves the argument unchanged, they are decoration.
- **Misapplied functional substitution.** Calling any policy failure or backlash a
  functional-substitution failure without stating what would happen to the lower rungs if
  the function were removed.
- **Universal negatives without evidence.** "Neither side posted capital," "no one
  underwrite it," "every institution extracts" — scope these to the record or drop them.
- **Price as surplus.** A valuation, fee, margin, or listing price quoted as the benefit
  delivered, or as proof of coordination.
- **Role collapse.** Calling the buyer of last resort the "loss absorber" or the
  "underwriter"; treating the state's action as the state's loss; treating an announced
  backstop as a funded mechanism.
- **Unknown turned into failure.** "No evidence of redemption, so it defaulted"; "no
  counterfactual, so the function failed."
- **Missing symmetry.** Testing only the platform, the founder, or the "bad" actor while
  treating the regulator or state as the neutral solution.
- **Audit-structure leakage.** "The pattern across all five positions is the same"; "the
  second position"; "the kernel found"; internal IDs such as `C4`, `T7`, `H2`, `X0`,
  `P0`; describing the brief or the extraction process.
- **Checklist prose.** A sequence of "test one... test two..." paragraphs or bullet points
  disguised as prose; the five movements are an argument, not a form.
- **Invented mechanism or fact.** "The operator would be liable," "a review board
  oversees it," "the state will cover the losses" without a source; any URL or number not
  in the source packet.
- **No limits.** No unknowns, no falsifiers, and a closing verdict that outruns the brief.

---

## Calibration

The rubric is calibrated against the v0 reports and against a deep rewrite. The point is
to separate an essay that merely uses the old register from one that carries the
philosophy's questions.

| Essay | Deterministic check | Editorial gates | Verdict |
|---|---|---|---|
| v0 Jensen report (`reports/archive/v0/jensen-huang-ai-chip-controls.md`) | Fails: "the difference is not the issue. The issue is" antithetical template; flat "who pays" framing. The case has no canonical run. | Fails G1–G7 and G9: a risk-transfer and valuation essay; no holon map, no promise ledger, no De-Yi tests or counterfactuals; functional substitution is asserted rather than tested; no symmetry on the state/regulator; the opening and closing are generic "who underwrites." | **Fail** |
| v0 Ant report (`reports/archive/v0/jack-ma-ant-ipo.md`) | Fails: "The pattern across all five positions is the same" audit-structure leakage. | Fails G1–G7 and G9: flat liability essay; the state is recast as "the effective loss absorber" when it acted as the buyer of last resort; no promise ledger; no levels; no explicit Unknowns; the regulators' own public-interest language is noted but not tested. | **Fail** |
| v0 + buzzword stuffing ("holon," "De-Yi," "macro-organism," "Sacred Ledger," "coordination promise" added to the same essay) | May pass format if no banned pattern is added. | Still fails G1–G7 and G9: the terms have no case-specific tests, counterfactuals, or promise trace; the roles are still conflated; the state is still untested. | **Fail** |
| Current Ant report (`reports/jack-ma-ant-ipo.md`) | Passes. | All G1–G10 pass; independent critic sign-off. | **Pass** |
| Current Jensen report (`reports/jensen-huang-ai-chip-controls.md`) | Passes. | All G1–G10 pass; independent critic sign-off; reconstruction disclosed. | **Pass** |
| Deep rewrite from the new brief | Passes. | Passes G1–G10: names the contradiction and the level; maps holons and what each provides; traces at least one promise through redemption or default; applies the tests with evidence and counterfactuals or explicit Unknowns; separates buyer of last resort from loss absorber, residual bearer, and funded underwriter; tests the buyer/state too; states limits and falsifiers; reads as a case essay, not a framework checklist. | **Pass** |

**What makes a deep rewrite different.** It does not add new adjectives to the v0 essay.
It changes the question. The old essay asks "who captures the upside and who absorbs the
loss?" The new one asks: what contradiction could not be resolved at the level where it
arose; which levels constitute which; what did the higher level promise and what was
redeemed; does the coordinating centre pass the removal, dependence, and nesting tests or
is the answer Unknown; who could not pass the contradiction up and closed it; and who
carried the residual while that happened. The buyer of last resort — the state suspending
a listing, the state rewriting a rule, the regulator setting a capital boundary — is
tested on its own performance and self-audit, not treated as the loss absorber or the
solution.

A critic should be able to mark the calibration essays the same way from the briefs and
the v0 files themselves. If a buzzword-stuffed v0 passes, the critic is scoring vocabulary
instead of argument. If the deep rewrite fails, the critic is demanding a phrase rather
than the test.

---

## Reviewer procedure

1. Run `python -m do_kernel check-report --file report.md`. If it fails, stop; return the
   issues to the writer.
2. Read the report once as a framework-naive reader, then once with
   [PHILOSOPHY_BRIEF.md](PHILOSOPHY_BRIEF.md) and the brief at hand. Record the
   framework-naive retelling in one paragraph.
3. Mark G1–G10 as Pass, Fail, or Needs work. For each fail, quote the sentence or state
   the missing element and name the brief row that should have supplied it.
4. Check that every Unknown in the brief is either carried into the report as Unknown or
   explained as out of scope. An Unknown silently turned into a finding is a G4/G7 fail.
5. Do not average the gates into a score for the institution. Do not ask for the names of
   the framework to appear. Ask whether the questions were answered.
6. If the gates pass, check provenance (run, brief, sources) and hand the report to the
   human for publication.

The report is a reading of the brief, not a verdict on the case. The kernel checks
structure; the writer renders the analysis; the rubric checks whether the essay carried
the questions and the evidence; the human decides whether to publish.
