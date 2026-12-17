# Two frameworks, one source

The companion corpus's `Author's Preface ReadFirst.md` records the order: the Laozi Silkscroll
translation came first; the ontology module came from trying to understand it; the kernels
make the philosophy *do something* in the contemporary world.

The repository is the second of two frameworks built from that seed.

## DO Kernel — the 1P contract compiler

The DO Kernel was designed from `What to use DO kernel for.md`, `Kernel Sample version 2.md`,
`kernel code part 2.md`, and `Kernel Part 3.md`. Its movement is:

```
declared rhetoric + execution traces -> Lean-checked claims, inference steps and welfare
positions -> rejection log and welfare/risk ledger (stripped units, unmarked box shifts,
unfunded liabilities, named bottleneck, funded underwriter, sunset trigger)
```

It is not a neutral summary engine. The point is to force an AI to stop smoothing over
institutional bluffs: every authority claim must show its concrete unit, its named bottleneck,
its funded underwriter, and its revision trigger. Its normative stance is explicit
functional reciprocity, not a disguised value-neutral mirror. The human stays in the f(7)
loop: the kernel maps; the human decides.

## EC Kernel — the coordination-cycle compiler

The EC Kernel is the sibling framework for the coordination geometry that DO does not
model. Its movement is:

```
official coordination map + execution trace -> EC payload -> Lean core + Python oracle
-> gap register, structural findings, buyer/residual ledger and brief -> public essay
```

The EC differential is the official map against the record:

| The official/declared map says | The execution trace shows | What the kernel forces into view |
|---|---|---|
| a stable centre, legitimate authority, a chosen direction | a 13-day inquiry-and-replacement sequence; a retained mission; reported costs at the periphery | the **selector and criterion** (pin-mu): who selects, by what stated criterion, and whether the selector can reject the variation it chose |
| a stepped, paced administration | nested cycles with different tempos; the announcement as a nested action; an open central cycle | the **nested asynchronous f-cycle**: where the action sits in the loop, what is closed, what is still open |
| a coherent ruling map | a core of official claims and a periphery of reported phenomena; contested theories; open contradictions | the **core–periphery map**: what the core absorbs, what it leaves peripheral, and where the official map is silent |
| a centre that commands | a centre that both integrates the growth mission and contains the exposed network/funds | the **stability gradient**: integration versus mere suppression, and who retains capacity |
| a mission and a decision | four De-Yi levels, partial diagnostics, named buyer and distributed residual | the **buyer of last resort and the residual**: who can close the contradiction, what it actually closes, and who pays |
| the official account and its critics | a union of agent because-fields plus systemic reactions, with omissions | the **macro because-field**: whether it is a union or one agent's perspective projected as the whole |

The EC module outputs are the differential:

- **Lean core:** `kernel/ec/ECChecker.lean` checks `nested_loop` and `pin_mu` (all registered
  codes). It is the authoritative structural gate for those modules.
- **Python oracle:** `ec_kernel/` checks the stability gradient, core–periphery, De-Yi,
  macrosystemic consensus, evidence discipline and the gap register, and renders the internal
  brief/ledger. It is not a backup for the Lean core; it is the implementation of the other
  lenses.
- **The gap register** is the positive output, not a failure: it names what the record does
  not establish, what would fill it, and what it blocks. A clean structural result with 81
  gaps is not a solved case.

## What this means for a case brief and a public essay

- The brief is the EC framework's reading, written by the analyst, not a fact dossier. It
  states one thesis, the selector/criterion, the nested cycle, the core–periphery map, the
  buyer/residual analysis, the perspective truncation, and the emergent questions the
  framework forces. It includes the Lean result hash and the Python verification reference.
- The writer translates the brief into public prose. The writer owns voice, anchor, rhythm
  and concrete detail, not the thesis. The essay must make the framework's point without
  naming the framework or using its jargon.
- **The Sacred Ledger rule:** money is a proxy or trace of de, not de itself. Analogical
  financial terms ("underwrite", "bill", "buyer of last resort", "currency", "account", "ledger") are quoted when they
  describe de or coordination; literal finance is unquoted. The writer must not turn the
  framework into a cash-account of de.
- **The publication frame:** the title is followed by the byline (`By Lin Suwen (林素问)`);
  the piece ends with a `---` rule and the disclosure that Lin Suwen is a fictional pen name,
  the piece was written by an AI system not a human, AI can make mistakes, and the
  framework/cases/writing pipeline are open source at
  https://github.com/ghengisyan/do-kernel for anyone to generate this kind of analysis.
- The framework does not prove truth, guilt, motive, legitimacy or a De score. It shows the
  structure of the declared map, the trace, and the gaps. The review layer is the writing gate
  plus an independent AI critic/fact-check; its legal/editorial flags are sensitive-claims risk
  annotations, not a human legal opinion. This is an AI-run operation with no separate human
  legal/editorial reviewer. Publication to a channel is a separate action.
- The Laozi book → ontology → kernel order remains the source order. The public essay does
  not cite the lineage as authority; it shows the lineage by making the structure visible.

See [`CORPUS.md`](../../CORPUS.md), [`docs/ec/README.md`](README.md), and the DO design notes
in the repository root.
