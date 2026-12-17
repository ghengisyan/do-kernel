# EC Lean structural core

`ECChecker.lean` is the self-contained Lean 4 structural checker for the EC Kernel. It uses
only `import Lean` (no Mathlib) and is built with Lean 4.37.0.

**Name disambiguation:** DO Kernel's verifier is `kernel/ECKernel.lean`. This is the EC
Kernel's Lean core at `kernel/ec/ECChecker.lean`. They check different objects.

## Scope (honest)

The Lean core implements the **nested asynchronous f-cycle core** and **pin-mu selection**:

- holon tree/level/tempo structure, duplicate ids, parent references, roots and msHolon;
- mode stack transitions (`start`, `ascend`, `descend`, `return`, `rest`, `wrap`), closure
  discipline and closure validation, cycle counts/status, open/dormant snapshots;
- boundary-event ascent, event/response ordering, as-of dates, trigger scope, and the
  nested-loop soft findings (step-dating gaps remain Python-only);
- pin-mu selector/selectee, criterion, outcome partition, direction, capture, selector scope
  and the selector-state contradiction with `corePeriphery.theories`.

It emits finding objects only (hard errors and soft warnings) for `nested_loop` and `pin_mu`.
It covers all 51 registered `nested_loop` codes (44 hard + 7 soft) and all 18 `pin_mu` codes
(12 hard + 6 soft), 68 codes in total, for schema-valid payloads.
It does **not** emit the gap register. The Python oracle (`ec_kernel/`) remains the
implementation for schema validation, evidence, the gap register, the other keyword modules
(stability gradient, core-periphery, De-Yi, macrosystemic consensus), and brief/ledger
rendering. This module is **not** a "Lean complete" formalization of the EC Kernel.

## Commands

From the repository root:

```powershell
lean kernel/ec/ECChecker.lean
lean --run kernel/ec/ECChecker.lean examples/ec/_template/payload.json
python scripts/ec_verify.py --payload reports/ec-cases/chen-jining/payload.json --out reports/ec-cases/chen-jining/lean_result.json
python -m unittest ec_tests.test_lean_kernel -v
```

The checker prints one JSON object:

```json
{
  "kernel": "EC Kernel (Lean core)",
  "version": "0.2.0",
  "scope": ["nested_loop", "pin_mu"],
  "schemaVersion": "0.2",
  "findings": [],
  "counts": {"hardErrors": 0, "softWarnings": 0},
  "structuralStatus": "clean"
}
```

Exit codes: `0` = checked with no hard errors (soft warnings allowed), `1` = at least one hard
finding, `2` = usage, unreadable file, JSON parse error or schema mismatch. The bridge
`scripts/ec_verify.py` preserves the hard-finding exit code and writes the hashed wrapper
`lean_result.json` (payload SHA-256, exact Lean stdout SHA-256, parsed result).

## Formal core

The checker uses the definitions in the top of the file (`Mode`, `StepKind`, `StackState`,
`applyStep?`, `Transition`, and the closure-shape predicates). The transition relation is the
graph of `applyStep?`; the JSON checker calls the same function. Machine-checked theorems
include:

| Theorem | What it establishes |
|---|---|
| `ascend_accepted_target_next` | An accepted ascend is not from f(7) and its target is the next mode. |
| `descend_accepted_target_lt` | An accepted descend targets a strictly earlier mode. |
| `return_accepted_head` | An accepted return needs a non-empty stack whose head is the target, and pops it. |
| `rest_accepted_f4_to_f0` | An accepted rest starts at f(4), lands at f(0), and requires an empty stack. |
| `wrap_accepted_f7_to_f0` | An accepted wrap starts at f(7), lands at f(0), and requires an empty stack. |
| `f4_only_closure_excludes_learning_modes` | An f(4)-only closure shape excludes f(5), f(6), f(7). |
| `learning_closure_requires_modes_and_ends_at_seven` | A learning closure requires f(4)–f(7) and ends at f(7). |
| `ascend_apply_visited`, `descend_apply_visited`, `return_apply_visited`, `rest_apply_visited`, `wrap_apply_visited` | Each accepted step puts the target mode in the visited set. |
| `accepted_transition_target_in_visited` | The combined version over any step kind. |

The differential test checks the Lean findings against the Python oracle for
`(module, severity, code, subject)` on the template, the Chen Jining payload, and every
fixture in `ec_tests/fixtures/`. It also enforces that the file contains no `sorry`, `admit`
or top-level `axiom`.

## Scope note

The lack of Lean coverage for the remaining EC modules is recorded honestly in the static gap
register (`KERNEL-01`) and in `docs/ec/README.md`; the sibling differential against DO's
De-Yi/f-mode Lean remains `KERNEL-04`.
