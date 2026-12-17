# Targeted failure fixtures

Each `*.json` fixture is a deep copy of `examples/ec/_template/payload.json` with **one**
targeted mutation that should produce a known structural finding. `expected.json` records the
expected hard codes, soft codes, and case gaps; `ec_tests/test_fixtures.py` asserts exact
equality of the hard/soft code sets and that the listed gaps are present.

The fixtures are **generated artifacts**. Do not edit them by hand. Edit
`build_fixtures.py` and regenerate from the repository root:

```powershell
cd "D:\2027Vault\DO Kernel"
python ec_tests\fixtures\build_fixtures.py
```

The builder prints each fixture's actual status/codes and rewrites `expected.json`;
`ec_tests/test_fixtures.py::test_fixtures_are_in_sync_with_builder` fails if the checked-in
files drift from the builder.

| Fixture | Mutation | Expected |
|---|---|---|
| `nested_response_before_event` | H1 f(2) dated before the E1 it cites | hard `ResponsePrecedesEvent` |
| `nested_forward_skip` | H0 ascends f(1)→f(4) | hard `InvalidAscend`; gap `CASE-OPEN-H0` |
| `nested_f4_only_with_residual` | CL1 `f4_only` with `residual: "present"` | hard `F4OnlyClosureWithResidual`; soft `UnresolvedResidual`; gap `CASE-RESIDUAL-H0` |
| `nested_descent_unclosed_wrap` | H2 wraps while descent to f(3) is open | hard `InvalidWrap`, `UnclosedDescent` |
| `nested_open_snapshot_clean` | H2 stops at f(7), no closure | clean; gaps `CASE-OPEN-H2`, `CASE-NODESCENT` |
| `pinmu_no_selector` | selector and selectorHolon null | hard `NoSelector` |
| `pinmu_selection_without_criterion` | criterion blank | hard `SelectionWithoutCriterion` |
| `pinmu_inversion` | direction `variation_selects_core` | soft `SelectorInversion` only |
| `gradient_core_merely_suppresses` | suppression mode, no integration, pervasive suppression | soft `CoreMerelySuppresses`; gap `CASE-GRAD-SUPPRESSION` |
| `core_premature_consensus` | consensusStatus `settled` over open X1 | hard `PrematureConsensus` |
| `core_calcified_sensor` | sensorStatus `calcified` | soft `CalcifiedSensor`; gap `CASE-CP-CALCIFIED` |
| `deyi_unowned_residual` | residualOwner status `unowned` (with evidence) | soft `UnownedResidual`; gap `CASE-DEYI-DY1-RESIDUAL` |
| `deyi_failure_contradiction` | nesting_inversion present while nesting test passes | hard `FailureModeContradictsDiagnostic` |
| `ms_single_perspective` | union with one agent f(2) | hard `SinglePerspectiveAsMsF2` |
| `ms_incomplete_union` | union omits R7 while claimsComplete=true | hard `IncompleteMsF2` |
| `ms_untranslated_why` | why import `translated: false` | hard `UntranslatedForeignWhy` |
| `evidence_kernel_proves` | claimScope says "the kernel proves ..." | hard `KernelProvesPhrase` |
| `evidence_verified_no_evidence` | E2 verified with empty evidence | hard `VerifiedWithoutEvidence` |

Additional targeted mutations are exercised in the per-module tests (`ec_tests/test_*.py`) to
cover every check code; the fixtures here are the key checks called out in the README and the
architecture brief.

**Remember:** a fixture's hard error is a structural defect in the payload; a fixture's soft
warning is a case finding to carry into the analysis. Neither is a verdict on truth or
legitimacy.
