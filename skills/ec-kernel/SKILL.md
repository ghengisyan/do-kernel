---
name: ec-kernel
description: Run or extend the EC Kernel (Lean 4 authoritative core + Python schema/evidence/gap oracle) and produce a Lean-verified brief for a case.
---

# EC Kernel

Use when verifying an EC payload or changing the EC kernel.

- **Authoritative structural checker:** `kernel/ec/` (Lean 4). It checks the nested
  asynchronous f-cycle core, closures, boundary-event order, pin-mu selection, and the other
  formalized structural invariants. Run it on the payload and save `lean_result.json`.
- **Python oracle and supporting checks:** `ec_kernel/` — schema validation, evidence and
  gap register, six keyword modules, brief/ledger rendering. Do not use Python as the only
  authority for the formal core.
- **Differential test:** `ec_tests/test_lean_kernel.py` runs the same fixtures through the
  Lean checker and the Python oracle and compares the shared code set.
- **Brief:** after Lean passes, follow `writers/prompts/ec-brief.md`; include the Lean result
  hash and the Python `verify_result` reference. Write it in the private workspace, not this
  repo. Do not draft the essay in this step.
- **Gaps:** update the static gap register honestly; do not claim "Lean complete" beyond the
  formalized scope.

Commands (from the repository root):

```powershell
python -m ec_kernel verify --payload reports\ec-cases\<slug>\payload.json
lean --run kernel\ec\ECKernel.lean reports\ec-cases\<slug>\payload.json
python ec_tests\fixtures\build_fixtures.py
python -m unittest discover -s ec_tests
```
