# De-Yi / accountability kernel — kernel brief

- Kernel: `deyi` (version 0.1, status pilot)
- Case: reports\cases\jensen\payload_full.json
- Topic: Jensen Huang, Dario Amodei, and the AI export-control standoff (structured dossier reconstructed from the working paper and its direct links; not a canonical source audit)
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

- `assessments`: 4
- `tests`: 16
- `pass`: 0
- `partial`: 9
- `fail`: 0
- `unknown`: 7
- `failureModes`: 0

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

- **`CASE-DEYI-H3-FUNCTIONALSUBSTITUTION`** (`empirical`, `open`) — FunctionalSubstitution outcome for H3 is Unknown in this case. Recorded basis: No removal counterfactual is in the packet. The safety-gate and evaluation function is asserted by Amodei (T1) and by Anthropic's position (T3), and the lab's own Model 7 update shows safeguards were inadequate for an internal system (T1); but the packet does not show what lower holons would lose if that function were removed, nor that the safety benefit is measurable. The memo's claim that safety is a moat is not tested. Missing: a counterfactual.
  - What would fill it: A removal counterfactual or comparison baseline that isolates this holon's contribution to the relevant outcomes, with indicator series and evidence references.
  - Blocks: `deyi:H3:functionalsubstitution`
- **`CASE-DEYI-H3-SUBSIDIARITY`** (`empirical`, `open`) — Subsidiarity outcome for H3 is Unknown in this case. Recorded basis: The packet does not show whether the labs calibrate release and testing to the capacity of lower holons. Anthropic's testing-first position is stated as global and mandatory for all sufficiently capable models (T3), but the record does not show how it would treat small builders or whether it would yield function as their capacity grows.
  - What would fill it: Evidence on whether the function is exercised at the lowest capable level, including the review or revision mechanism, its criteria, and evidence references.
  - Blocks: `deyi:H3:subsidiarity`
- **`CASE-DEYI-H4-FUNCTIONALSUBSTITUTION`** (`empirical`, `open`) — FunctionalSubstitution outcome for H4 is Unknown in this case. Recorded basis: No removal counterfactual is in the packet. Open-weight diffusion and GPU supply plausibly lower entry costs for builders and provide a check on closed-model pricing (T3, T9, T23); removing them would likely raise costs and concentrate access, but the packet has no measured counterfactual. The memo's claim that export bans backfire is a policy forecast, not a removal test. Missing: a counterfactual.
  - What would fill it: A removal counterfactual or comparison baseline that isolates this holon's contribution to the relevant outcomes, with indicator series and evidence references.
  - Blocks: `deyi:H4:functionalsubstitution`
- **`CASE-DEYI-H4-SUBSIDIARITY`** (`empirical`, `open`) — Subsidiarity outcome for H4 is Unknown in this case. Recorded basis: The coalition asks Washington not to restrict downloadable weights and to expand compute access for startups and researchers (T3); whether its preferred regime protects lower-level autonomy or shifts power to hardware and cloud vendors is not tested. RITS notes the letter asks for openness at the model layer while leaving chip access, data residency, and proprietary software untouched.
  - What would fill it: Evidence on whether the function is exercised at the lowest capable level, including the review or revision mechanism, its criteria, and evidence references.
  - Blocks: `deyi:H4:subsidiarity`
- **`CASE-DEYI-H6-FUNCTIONALSUBSTITUTION`** (`empirical`, `open`) — FunctionalSubstitution outcome for H6 is Unknown in this case. Recorded basis: The v0 report's claim that the control regime 'failed its functional-substitution test' is not a removal test: the observed DeepSeek–Huawei stack is evidence of adaptation to controls, not evidence of what would happen if controls were absent. The packet has no counterfactual for Chinese frontier capability, U.S. semiconductor share, or lower-holon welfare without controls. The containment claim (C27) is a declared policy forecast, not a measured removal effect. Missing: a counterfactual.
  - What would fill it: A removal counterfactual or comparison baseline that isolates this holon's contribution to the relevant outcomes, with indicator series and evidence references.
  - Blocks: `deyi:H6:functionalsubstitution`
- **`CASE-DEYI-H6-SUBSIDIARITY`** (`empirical`, `open`) — Subsidiarity outcome for H6 is Unknown in this case. Recorded basis: The regime's controls and Fleet Intelligence verification reach non-U.S. data centers (T9); the packet does not show whether the regime calibrated to middle-power capacity or consulted them. The working paper's 'vassalage' claim is an interpretation, not a finding.
  - What would fill it: Evidence on whether the function is exercised at the lowest capable level, including the review or revision mechanism, its criteria, and evidence references.
  - Blocks: `deyi:H6:subsidiarity`
- **`CASE-DEYI-H5-SUBSIDIARITY`** (`empirical`, `open`) — Subsidiarity outcome for H5 is Unknown in this case. Recorded basis: The packet shows the state acting at multiple levels (federal export controls, state rate cases, ratepayer legislation) but does not report whether it calibrated to middle-power or local capacity; the working paper's 'vassalage' is interpretive.
  - What would fill it: Evidence on whether the function is exercised at the lowest capable level, including the review or revision mechanism, its criteria, and evidence references.
  - Blocks: `deyi:H5:subsidiarity`

## What this kernel cannot conclude

The kernel checks only its declared structural question over its input slice. The known gaps and case-specific gaps above mark what remains open; a clean structural status does not settle the underlying ethical question. This is one kernel's pass, not a composite verdict.
