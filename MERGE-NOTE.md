# Merge note — EC Kernel folded into the DO Kernel repository

**Date:** 17 December 2026
**Source repository:** `D:\2027Vault\EC Kernel` (local-only git repository, branch `main`, no remote)
**Source HEAD:** `6768447` — *Mark pre-Lean draft for rebuild; point to handoff*
**Source history (newest first):**
- `6768447` Mark pre-Lean draft for rebuild; point to handoff
- `e7cb465` EC Kernel 0.2.0: independent critic, re-review, P1-P4 fixes, Lin Suwen Chen case
- `3a060e9` EC Kernel alpha 0.2.0: nested async f-cycle kernel and Chen Jining case

The history is preserved in this repository in two forms:

1. tag `ec-kernel-premerge` points at `6768447` (the exact pre-merge EC Kernel tree);
2. `docs/ec/ec-kernel-history.bundle` is a git bundle of all EC Kernel refs. Inspect or fetch it with:

   ```powershell
   git bundle verify docs\ec\ec-kernel-history.bundle
   git fetch .\docs\ec\ec-kernel-history.bundle refs/heads/main:refs/heads/ec-kernel-history
   ```

The working tree was imported into this repository on 17 December 2026; the separate
`D:\2027Vault\EC Kernel` checkout was retained until the import was verified, then removed as a
duplicate working copy (its entire history and all three commits remain in the tag and the
bundle above). Before removal, all 133 source files were mapped to a destination in this
repository and every mapping was confirmed; the source tree was clean at `6768447`.

## Where the EC files went

| EC Kernel path | Merged path |
|---|---|
| `ec_kernel/` | `ec_kernel/` |
| `schema/ec_payload.schema.json` | `schema/ec_payload.schema.json` |
| `references/*` | `references/ec/*` |
| `examples/_template/` | `examples/ec/_template/` |
| `examples/chen-jining/` | `reports/ec-cases/chen-jining/` |
| `examples/chen-jining/{essay,thread,brief,author,critic-review}.md` | `reports/ec-cases/chen-jining/draft-pre-lean/` (pre-Lean; do not publish) |
| `reports/chen-jining.md` | `reports/ec-cases/chen-jining/draft-pre-lean/public-report.md` |
| `reviews/` | `reviews/ec/` |
| `tests/` | `ec_tests/` |
| `README.md`, `STATUS.md`, `AUTHORS.md`, `CHANGELOG.md`, `REBUILD.md` | `docs/ec/` |
| `pyproject.toml` | merged into the root `pyproject.toml` (one package with both CLIs) |

## What changed in the merge

- One repository: `do-kernel` on GitHub (not pushed by this rebuild) with one `pyproject.toml`,
  one test suite entry point per kernel (`tests/` for DO, `ec_tests/` for EC), and shared
  `references/`, `reports/`, `writers/`, `kernel/`.
- EC code paths were updated for the new locations in `ec_kernel/paths.py`,
  `ec_tests/support.py`, `ec_tests/fixtures/build_fixtures.py`, and registry tests.
- The EC Kernel 0.2.0 Python kernel and its history remain the **differential oracle**; the
  new authoritative structural checker is `kernel/ec/` (Lean 4), introduced after this merge.
- The pre-Lean Chen Jining essay/thread/brief are archived under `draft-pre-lean/` and must
  not be published. See `reports/ec-cases/chen-jining/draft-pre-lean/README.md`.

## Rollback

To recover the pre-merge EC Kernel exactly:

```powershell
git worktree add ..\ec-kernel-premerge ec-kernel-premerge
# or:
git clone .\docs\ec\ec-kernel-history.bundle ..\ec-kernel-restored
```
