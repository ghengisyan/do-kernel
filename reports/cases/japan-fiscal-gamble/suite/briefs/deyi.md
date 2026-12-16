# De-Yi / accountability kernel — kernel brief

- Kernel: `deyi` (version 0.1, status pilot)
- Case: reports\cases\japan-fiscal-gamble\payload_full.json
- Topic: Japan's weak-yen fiscal gamble: the food tax cut, the FX-reserve transfer, the BOJ's rate decision, and the missing buyer (16 December 2026)
- As of: 2026-12-16

**One pass only.** This brief reports a single kernel's structural pass. It is not a composite verdict, score, or legitimacy finding; the suite reports kernels side by side and does not average them, and the gap register carries what this kernel cannot conclude.

## Question

Do De-Yi assessments contain the required tests, evidence, counterfactuals, and consistent failure modes?

## Scope and inputs

- Input fields: `topic`, `asOf`, `holonIds`, `deyi`
- Depends on: `holon`, `promise`, `contradiction`
- Normative premises:
  - Authority is earned by functional reciprocity, not consent or title.

## Structural status

- Structural status: `clean`
- Findings: 0
- A clean structural status means the kernel's declared formal checks raised no findings; it is not an ethical verdict or a finding of legitimacy.

## Findings

None. The kernel reported no structural findings.

## Counts

- `assessments`: 2
- `tests`: 8
- `pass`: 0
- `partial`: 5
- `fail`: 0
- `unknown`: 3
- `failureModes`: 1

## Known gaps

- **`DEYI-01`** (`empirical`) — A removal counterfactual or causal identification is usually unavailable.
  - What would fill it: A shutdown, comparison case, natural experiment, or other baseline that isolates the function's contribution to lower-rung harm.
  - Blocks: `functional-substitution verdict`, `causal attribution`
- **`DEYI-02`** (`empirical`) — Longitudinal lower-holon indicators are missing or not comparable.
  - What would fill it: Consistent time-series measures of lower-rung capacity, autonomy, solvency, and exit before and after the intervention.
  - Blocks: `nesting verdict`, `enablement-vs-extraction finding`
- **`DEYI-03`** (`conceptual`) — Indicator selection and comparison cases are theory-laden; different metrics can produce different test outcomes.
  - What would fill it: Pre-registered indicator sets, transparent metric justification, and multiple comparison cases.
  - Blocks: `cross-case comparison`, `verdict robustness`
- **`DEYI-04`** (`normative`) — Subsidiarity and legitimate authority involve more than functional performance.
  - What would fill it: A normative account of when a centre must yield, who decides, and what rights constrain the arrangement.
  - Blocks: `subsidiarity verdict`, `legitimacy of authority`
- **`DEYI-05`** (`institutional`) — Independent evaluation and self-audit mechanisms are rarely evidenced.
  - What would fill it: Independent review, sunset or revision triggers, and a record of corrections made after error.
  - Blocks: `self-audit finding`, `buyer-of-last-resort accountability`

## Case-specific gaps

These are items the kernel could not decide in this case (for De-Yi, test outcomes recorded as `Unknown`). They are open, not failures.

- **`CASE-DEYI-H3-FUNCTIONALSUBSTITUTION`** (`empirical`, `open`) — FunctionalSubstitution outcome for H3 is Unknown in this case. Recorded basis: No removal counterfactual is in the packet: there is no comparison case, shutdown, or explicit substitute for the Cabinet and Finance Ministry's tax, transfer, debt-issuance, and defense functions. The record shows the functions but not what lower holons would lose if they were removed. Do not infer failure from the absence of a counterfactual. Missing: a counterfactual.
  - What would fill it: A removal counterfactual or comparison baseline that isolates this holon's contribution to the relevant outcomes, with indicator series and evidence references.
  - Blocks: `deyi:H3:functionalsubstitution`
- **`CASE-DEYI-H4-FUNCTIONALSUBSTITUTION`** (`empirical`, `open`) — FunctionalSubstitution outcome for H4 is Unknown in this case. Recorded basis: No removal counterfactual is in the packet for the BOJ's monetary function. The record shows the policy rate, inflation, the yen, and the JGB market, but not what lower holons would lose if the central bank were removed or replaced. Do not infer failure. Missing: a counterfactual.
  - What would fill it: A removal counterfactual or comparison baseline that isolates this holon's contribution to the relevant outcomes, with indicator series and evidence references.
  - Blocks: `deyi:H4:functionalsubstitution`
- **`CASE-DEYI-H4-SUBSIDIARITY`** (`empirical`, `open`) — Subsidiarity outcome for H4 is Unknown in this case. Recorded basis: The packet does not show whether the BOJ calibrates its path to the capacity of lower holons or yields as their capacity grows; it follows inflation, the yen, and its mandate. No conclusion is warranted.
  - What would fill it: Evidence on whether the function is exercised at the lowest capable level, including the review or revision mechanism, its criteria, and evidence references.
  - Blocks: `deyi:H4:subsidiarity`

## What this kernel cannot conclude

The kernel checks only its declared structural question over its input slice. The known gaps and case-specific gaps above mark what remains open; a clean structural status does not settle the underlying ethical question. This is one kernel's pass, not a composite verdict.
