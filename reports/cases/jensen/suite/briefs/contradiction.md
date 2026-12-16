# Contradiction / buyer-of-last-resort kernel — kernel brief

- Kernel: `contradiction` (version 0.1, status pilot)
- Case: reports\cases\jensen\payload_full.json
- Topic: Jensen Huang, Dario Amodei, and the AI export-control standoff (structured dossier reconstructed from the working paper and its direct links; not a canonical source audit)
- As of: 2026-12-16

**One pass only.** This brief reports a single kernel's structural pass. It is not a composite verdict, score, or legitimacy finding; the suite reports kernels side by side and does not average them, and the gap register carries what this kernel cannot conclude.

## Question

Are contradictions grounded in claims and levels, and is the buyer of last resort named and performance-supported?

## Scope and inputs

- Input fields: `topic`, `asOf`, `claimIds`, `holonIds`, `contradictions`
- Depends on: `holon`
- Normative premises:
  - A contradiction needs a buyer of last resort, and the buyer's authority is tested by what it actually did and by how its own errors are corrected.

## Structural status

- Structural status: `findings`
- Findings: 1

## Findings

- `UnassignedBuyerOfLastResort` — subject `X0`: resolution is Unresolved but buyerOfLastResortHolonId is blank

## Counts

- `contradictions`: 3
- `resolved`: 0
- `unresolved`: 3
- `deferred`: 0
- `unknown`: 0
- `unassignedBuyers`: 1

## Known gaps

- **`BOLR-01`** (`empirical`) — Closure and self-audit evidence is usually missing; the kernel can structure a claim but cannot verify the buyer's performance.
  - What would fill it: Decision records, implementation data, an independent audit, and the buyer's own error-correction record.
  - Blocks: `buyer-performance verdict`, `self-audit finding`
- **`BOLR-02`** (`conceptual`) — Whether the stated contradiction is genuine, and whether both claims are legitimate, is an interpretive judgment.
  - What would fill it: Independent reconstruction of the competing claims and an explicit test of their legitimacy and mutual incompatibility.
  - Blocks: `contradiction validity`, `level attribution`
- **`BOLR-03`** (`normative`) — Effective closure is not the same as justified closure; a buyer can close a contradiction coercively.
  - What would fill it: A normative theory of justified resolution: rights constraints, voice, and limits on what may be imposed.
  - Blocks: `legitimacy of closure`, `rights comparison`
- **`BOLR-04`** (`institutional`) — Decision records, contestability, and appeal rights are absent from the case record.
  - What would fill it: Public decisions, reasons, notice-and-comment or appeal evidence, and a record of who could challenge the closure.
  - Blocks: `symmetry testing`, `institutional legitimacy`

## Case-specific gaps

None for this kernel in this case.

## What this kernel cannot conclude

The kernel checks only its declared structural question over its input slice. The known gaps and case-specific gaps above mark what remains open; a clean structural status does not settle the underlying ethical question. This is one kernel's pass, not a composite verdict.
