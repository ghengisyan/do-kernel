# f-step semantics for EC Kernel

This note states how EC Kernel interprets f(0)–f(7), how nesting and asynchrony are modelled,
and how the interpretation maps onto the payload. It also records the terminology tensions in
the source corpus — at **f(1)**, **f(3)/f(4)**, and **f(6)** — and the mapping the kernel pins.
See §1.1 and §1.2; this revision (0.2.0) responds to the independent critic's finding that only
the f(3)/f(4) tension was disclosed.

**Sources.** `Function Space.md` (type signatures, the f-cycle as a function space, the
functional-ANOVA identity); `fsteps clarified.md` (f0–f7 prose, the coefficient identity);
`Evolutionary Cybernetics Terms.md` Axiom 5 (德步律), Axiom 4 (文明律); `What the Duke Sees.md`
(f1 invariance, f2 perspective, MS f2 union); `党的领导：买方之终极.md` (buyer of last resort,
holarchy); `Evolutionary Cybernetics Part One.md` / `Part Two.md` (SISO, closed/open loop,
f(2) → f(4) closure and f(5)–f(7) learning).

---

## 1. The mapping the kernel pins

The kernel uses the **Function Space** type signatures as its operational mapping, in the
order the lead's precision note gives:

```
f0 labeling      state of affairs -> tracked variables / initial condition (IC)
f1 detection     boundary event / perturbation mask (物): a delta crosses a threshold
f2 generation    because-field: the set of possible reactions; agent f2 vs MS f2 union
f3 evaluation    conditional search over the because-field; scored alternatives
f4 selection     action plan / resolution / closure (the cycle may close here)
f5 comparison    residual scan: what did the action actually produce?
f6 proposal      structural revision / new axis (now)
f7 integration   new state space S′ (update); the cycle spirals to f(0) enriched
```

| Mode | EC Terms (德步) | Function Space | fsteps clarified | Kernel operation |
|---|---|---|---|---|
| f(0) | 坤 halt | labeling: S → X₀ | initial condition / rest | `start` at f(0); rest after `rest`/`wrap` |
| f(1) | 乾 do | detection: X₀ → X₁ | threshold detector, SoA* | `boundaryEvents`; detection is not action |
| f(2) | 巽 why | generation: X₁ → X₂ | because-field, "why"/"because" | `macrosystemicConsensus.f2`; f2 is plural |
| f(3) | 震 if | evaluation: X₂ → X₃ | distributed self-organizing search | `ascend` into f(3); conditional search |
| f(4) | 离 then | selection: X₃ → X₄ | destructive interference, action | f(4) closure point: action, resolution, selection |
| f(5) | 坎 what | comparison: X₄ → X₅ | SoA1 check / residual | `learning.f5`, `residual` |
| f(6) | 兑 now | proposal: X₅ → X₆ | revise f0 labels / new axis | `learning.f6`, `learning.revised` |
| f(7) | 艮 update | integration: X₆ → S′ | new coherence / OS update | `learning.f7`; `wrap` to f(0) |

### Terminology note: f(3)/f(4) differ across the corpus

The corpus describes the middle of the cycle with different words:

- **Function Space.md:** f(3) is **evaluation** (scored alternatives); f(4) is **selection**
  (action plan).
- **fsteps clarified.md:** f(3) is **distributed self-organizing search**; f(4) is
  **destructive interference** / acting on the because-field; "f4 is when MS-1 acts in
  response to f1" and the goal is to make deltas cancel out.
- **EC Terms (Axiom 5):** f(3) is 震 / **if** (conditional variation, search space opens);
  f(4) is 离 / **then** (integration, return a resolved state, new equilibrium).

These are not treated as contradictory at the level the kernel checks. The kernel pins the
Function Space mapping as its operational vocabulary — **f(3) = conditional search /
evaluation, f(4) = selection / action / closure** — and reads the fsteps-clarified "destructive
interference" as the action/resolution that happens **at f(4)**, which is exactly why f(4) is
the closure point. In other words:

- "which alternatives are searched and evaluated" belongs to **f(3)**;
- "what the holon selects, does, resolves, or integrates as a closure" belongs to **f(4)**;
- "what the action actually produced" is **f(5)**;
- "what new axis or structural revision was proposed" is **f(6)**;
- "what was integrated into the new state space" is **f(7)**.

The kernel's checks do not try to classify f(3) sub-steps. They enforce the structural
distinctions that matter for diagnosis: **f(1) detection/event ≠ f(4) action ≠ f(5)–f(7)
learning**, no forward skipping, closures consistent with what was run, and no f(4)-only
closure claiming learning. This pinning is recorded in [CHANGELOG.md](../../docs/ec/CHANGELOG.md).

### Terminology note: f(1) and f(6) also differ across the corpus

The critic correctly noted that the corpus tension is not confined to f(3)/f(4):

- **Function Space.md:** f(1) is **detection** (a perturbation mask from threshold comparison);
  f(6) is **proposal** (structural revision / a new axis, via causal discovery); f(7) is
  **integration** (a new state space S′).
- **EC Terms (Axiom 5):** f(1) is 乾 / **do** — "the imperative to persist. The holon acts.
  Coordination begins with a shared 'do'." f(6) is 兑 / **now** — "self-reflection… checksum…
  debugging as proprioception." f(4) is 离 / **then** — "integration… a new equilibrium."
- **`What the Duke Sees.md`:** f(1) is the perspective-invariant perturbation mask ("a pure
  tensor operation"); "detection is invariant" is that working note's claim, not EC Terms'
  乾/do.

**What the kernel pins, and why:**

1. **f(1) = detection / boundary event.** The kernel needs a clean separation between an event
   (物/现象 detected at a boundary), an action (f(4)), and learning (f(5)–f(7)). If f(1) were
   "the holon acts" (乾/do), an action and a detected perturbation would share a mode, and the
   event-ascent / response-precedes-event checks would have no anchor. The kernel therefore
   adopts the Duke/Function Space reading: f(1) is detection, and the action is f(4). EC Terms'
   乾/do is read as the imperative that puts the holon into motion (the cycle begins), not as
   the located action itself.
2. **f(6) = structural revision / new axis.** The kernel distinguishes f(4)-only closure (no
   learning) from f(5)–f(7) learning; f(6) must name what new axis, category, or structural
   revision was proposed. EC Terms' 兑/now "checksum / debugging as proprioception" is read as
   the same reflective moment: the system becomes aware of its state and proposes a revision.
   f(7) is integration into the new state space; EC Terms' 艮/update matches this.
3. **f(4) = selection / action / closure.** See the f(3)/f(4) note above: EC Terms' 离/then
   "integration, resolved state, new equilibrium" is read as the closure point; fsteps
   clarified's "destructive interference" is the action/resolution at f(4).

The tensions are disclosed rather than hidden: a reader who comes from EC Terms should see
that 乾/do is read as the onset of action and 兑/now as the structural-revision moment, not as
the kernel's "detection" and "new axis" labels by fiat. The choice is a convention for
diagnosis; the corpus remains the source of the modes. No claim is made that the corpus is
internally uniform on these labels; the pin is recorded in [CHANGELOG.md](../../docs/ec/CHANGELOG.md).

---

## 2. f(0)–f(7) in detail

### f(0) — labeling / rest (坤)

Before a cycle, the state of affairs is labelled into tracked variables (f0) and the holon is
at rest. `fsteps clarified.md` is unsure whether f0 is the labelling function or the initial
condition as such; for the kernel, f0 is the `start` of a recorded cycle (usually mode 0) and
the rest state after `rest` or `wrap`. The kernel does not check which variables are tracked;
boundary choice is gap `NESTED-01` and f0-choice is part of it.

### f(1) — detection / boundary event (乾)

`What the Duke Sees.md` argues that f(1) is **perspective-invariant**: a pure tensor operation
comparing the SoA to thresholds; every observer sees the same perturbation mask. What differs
is what they can do about it (f2). In the kernel, f(1) is the detection of a delta and its
appearance as a **boundary event** (物/现象). The event is not the action and not the learning:
a local unit detecting a stockout (`E1`) is f(1); the unit's reallocation is f(4); the
macrosystem evaluating a conditional is not f(1). Note that an f(4) action can itself generate
new boundary events (externalities) that ascend later; the kernel does not forbid this. The
invariance claim is a theoretical claim in the corpus; the kernel only checks that events
ascend and are not cited before they occur.

**Pin disclosure.** EC Terms' f(1) is 乾/**do** ("the holon acts"); the kernel pins f(1) as
**detection/boundary event** (Function Space / *What the Duke Sees*) and locates action at
f(4). The 乾/do moment is read as the cycle's onset, not as the located action. See §1.2.

### f(2) — because-field / perspective (巽)

f(2) is perspective-dependent: it depends on the agent's action space, knowledge, and goals,
and it generates the set of reactions that makes f(3) search and f(4) selection possible. The
Macrosystem's f(2) is the **union** of all agent f(2)s plus systemic reactions that no agent
intends:

```
MS.f2(f1(SoA)) = ⋃_{agent a} a.f2(f1(SoA)) ∪ systemic_effects(f1(SoA))
```

The kernel represents this in `macrosystemicConsensus.f2`:

- `agentF2s[]` — one perspective per agent holon (at least two distinct agents for a union);
- `systemicReactions[]` — effects no agent intends;
- `msF2Union[]` — the claimed union;
- `basis: "union" | "ms_native"` — union of agent f(2)s, or an MS-native generation from a
  named causal model (`causalModel`); the f(2) evidence is required, but the causal model
  itself is not separately evidenced (deferred beta; see `kernel-response.md`).

**Perspective truncation** (`What the Duke Sees.md` §5) is f2-incompleteness: the because-field
actually computed is smaller than the MS union. In the kernel:

- union with fewer than two distinct agents → hard `SinglePerspectiveAsMsF2`;
- missing reactions with `claimsComplete: true` → hard `IncompleteMsF2`;
- `claimsComplete: false` **always** → gap `CASE-MS-PERSPECTIVE`, even with no missing
  reactions; when reactions are also missing, a soft `PerspectiveTruncation` is added;
- extra reactions not attributable to any agent or systemic effect → soft
  `UnlabeledMsF2Reaction`;
- no systemic reactions → soft `NoSystemicReactions`.

This matches the corpus: the missing reactions still happen, but the analysis did not account
for them; the residual (f5) is where they would show up. The kernel cannot know which agents
or reactions were omitted from the real system (gap `MS-01`); it checks the payload's own
union.

### f(3) — conditional search / evaluation (震)

The because-field opens a set of possible searches. The kernel only records that f(3) was
visited (mode 3 in the stack) and that the cycle did not skip forward to f(4)/f(7). The
content of the search is in the payload's prose, closures, and source record; the kernel does
not evaluate search quality. A holon can descend to f(3) from a higher mode to evaluate a
conditional (the macrosystem in the template does this from f(7) after a new 现象 arrives).

### f(4) — selection / action / closure (离)

f(4) is where the holon selects, acts, resolves, or integrates a step. **f(4) is the closure
point of the cycle.** The kernel distinguishes:

- **f4-only closure** (`kind: "f4_only"`, linked from a `rest` step at f(4)→f(0)): the cycle
  closed at action/resolution without f(5)–f(7). Legitimate for a routine fix. It may not
  record a present residual, include modes 5–7, or use learning language.
- **learning closure** (`kind: "learning"`, linked from a `wrap` step at f(7)→f(0)): the
  cycle ran f(5) residual, f(6) new axis, f(7) integration, with a concrete `revised` item
  and evidence.

`Rest` and `wrap` are the only ways to return to f(0) after acting. A holon at f(4) at the
cutoff with no closure is an open snapshot; a closure may only be recorded when the cycle
actually closed.

### f(5) — residual comparison (坎)

"What new problems did we create?" The residual is the divergence between what f(4) predicted
and what the action actually produced (`SoA0.9` in `fsteps clarified.md`). In the payload,
f(5) appears as `closure.residual` and `closure.learning.f5`. A present residual cannot be
closed by f(4) alone; it requires f(6)/f(7) or an honest open state.

### f(6) — structural revision / new axis (兑)

The system becomes aware of its own state and proposes a new axis, category, or revision
(`learning.f6`, `learning.revised`). In `What the Duke Sees.md`, f(6) can operate on f(2)
itself (expanding the because-field with newly recognised reactions), not only on f(0). The
kernel does not require every learning closure to change f0; it requires that f(6) names
what structural revision or new axis was proposed, and that f(7) says what was integrated.

**Pin disclosure.** EC Terms' f(6) is 兑/**now** — "self-reflection… checksum… debugging as
proprioception". The kernel pins f(6) as **structural revision / new axis** (Function Space's
"proposal" / causal discovery) and reads the checksum/self-reflection as the same moment: the
system becomes aware of its state and proposes an axis or revision. The kernel does not check
the quality of the axis (see gap `NESTED-05` / `KERNEL-02` and the critic's learning-closure
content-quality finding; deferred).

**Contradictions and f(6).** EC Terms Axiom 5 treats a contradiction as a signal to ascend to
f(6) and invent a new axis. The kernel records open contradictions in `corePeriphery`; if a
contradiction is open and **no f(6) step or f(6) learning content is recorded anywhere**, it
raises case gap `CASE-CP-NOAXIS`. It does not require every contradiction to have closed; it
records the absence of an axis proposal as an open item.

### f(7) — integration / update (艮)

The cycle completes and returns to rest enriched: the new state space S′ (or a revised shared
map/criterion) is integrated. `wrap` closes an f(7) learning cycle. In the template, the
macrosystem's f(7) is revised after a descent to f(3); in the Chen Jining case, the central
f(7) is **incomplete** at the 17 December cutoff, which the kernel records as an open snapshot
and case gap, not an error. An observer/standing holon that is mid-cycle at the cutoff but is
not expected to close at this horizon can be marked `cycleStatus: "dormant"`; it then does not
generate an open-cycle gap.

### The coefficient identity and functional ANOVA

`fsteps clarified.md` proposes that the composed cycle can also be written as a
coefficient-weighted contribution of each step:
`f(7(6(⋯(0)))) = f{a₀, b₁, c₂, d₃, e₄, f₅, g₆, h₇}`. `Function Space.md` formalizes this as a
functional ANOVA / Sobol decomposition and notes that the coefficient form is the first-order
approximation. **EC Kernel does not estimate these coefficients and does not verify the
identity.** It checks the structural ordering and closure conditions that any such
decomposition presupposes. This is a beta gap (the kernel has no quantitative path).

---

## 3. Nesting: f(k) contains earlier modes

`f(k)` contains all `f(i)` for `i < k` as sub-modes that can be activated asynchronously. A
holon in f(7) can descend to f(3) to evaluate a conditional and return to f(7) without losing
its place.

The kernel models this as a **stack** over `modeHistory`:

```
start  f(0)                                         stack []
ascend f(1)                                         stack []
...
ascend f(7)                                         stack []
descend f(3)   [trigger E3]                         stack [7]
ascend f(4)                                         stack [7]   (nested evaluation)
ascend f(5)                                         stack [7]
ascend f(6)                                         stack [7]
ascend f(7)    -> equals saved mode, auto-pop       stack []    (returned)
wrap   f(0)    [learning closure CL3]               stack []    (cycle complete)
```

Rules:

- **Ascend** is exactly `mode + 1`; a forward skip (e.g. f(3)→f(5), f(4)→f(7)) is
  `InvalidAscend`. There is no implicit "skip to the interesting step".
- **Descend** enters an earlier mode (`mode < current`), pushes the current mode, and must
  cite a `triggerEvent` or give a `reason`. It is how a higher holon re-enters an earlier
  f-mode in response to a boundary event.
- **Return** jumps back to the saved enclosing mode; **re-ascending** to the saved mode pops
  the stack automatically. Both are tested.
- A **rest/wrap while the stack is non-empty** is `UnclosedDescent`; the descent must be
  closed first. A non-empty stack at the cutoff is an open snapshot (legitimate; gap
  `CASE-OPEN-<holon>` unless marked `cycleStatus: "dormant"`).
- Rest and wrap require f(4) and f(7) respectively as the current mode.
- A closure's `modesRun` must be a subset of the modes visited since the previous rest/wrap.
  A learning closure must include f(4)–f(7); an f4_only closure must end at f(4) and exclude
  f(5)–f(7).

### Open snapshots (legitimate)

An analyst often writes at a cutoff before a cycle finishes. The kernel treats these as
**snapshots**, not errors:

- `currentMode` 1–7 with no closure → clean except for the case gap `CASE-OPEN-<holon>`.
- an open descent (stack non-empty) at the cutoff → same, with a gap note.
- a holon at f(4) without a closure → open.
- an open f(5)/f(6)/f(7) with `residual` not yet recorded → open; do not invent a closure to
  close it.
- `cycleStatus: "dormant"` on a mid-cycle observer/standing holon → clean, **no** open-cycle
  gap; `cycleStatus: "open"` is the default for a live snapshot; `cycleStatus: "closed"` is
  only for a holon at rest. A mid-cycle snapshot declared closed is `CycleStatusMismatch`.
- load-bearing steps (a `triggerEvent`, or `descend`/`rest`/`wrap`) should carry `evidence`;
  unsourced load-bearing steps produce case gap `CASE-STEP-DATING` (static gap `NESTED-06`).

This is the Chen Jining convention: the central f(7) incomplete as of 17 December is modelled
by ending `modeHistory` at the last evidenced mode, with no `wrap` and no closure. Observer
holons that are not expected to close at this horizon can be marked `dormant`.

What the kernel does **not** accept: an open cycle that contains a *declared* closure not
linked to a rest/wrap (`UnlinkedClosure`), a closure linked from a rest/wrap whose date differs
(`ClosureTimeMismatch`), or a `rest`/`wrap` taken from the wrong mode.

---

## 4. Asynchrony, tempo, and boundary events

### Local tempos

Higher holons operate at slower tempos; lower holons at faster tempos. There is no central
clock. In the payload:

- every holon declares `tempo.periodHours` (order-of-magnitude proxy; not measured);
- parent period must be ≥ child period (`TempoInversion` if parent faster);
- equal parent/child periods (`TempoCollapse`) or one period for all holons
  (`NoAsyncTempo`) are soft warnings;
- `case.clockPolicy` must be `"local-tempos"` (`CentralClockDeclared` otherwise).

The kernel does not require a global round, common timestamp grid, or synchronised clocks. The
only temporal couplings are (a) event/response ordering and (b) the analysis cutoff. Tempo
numbers are proxies; see gaps `NESTED-02`–`NESTED-03`.

### Boundary events ascend

物/现象 are detected at a lower holon (or enter from outside with `fromHolon: null`) and
ascend to a strict ancestor (`toHolon`). The kernel checks:

- `toHolon` resolves and is a strict ancestor of `fromHolon` (`EventDoesNotAscend`);
- events and steps/closures are not dated after `case.asOf` (`EventAfterCutoff`,
  `HistoryAfterCutoff`, `ClosureAfterCutoff`);
- any step citing a `triggerEvent` is dated at/after the event (`ResponsePrecedesEvent`);
- the comparison uses the mixed date/datetime rule: if both sides carry a time, compare UTC
  instants; if either is date-only, compare calendar dates (same day = not before). This lets
  a case encode 09:30 vs 19:30 on the same day with ISO datetimes;
- a step citing an event addressed above the responder is not "upstream" for it
  (`TriggerEventNotUpstream`, soft).

The template's ascent chain: `E1` (H0→H1, phenomenon) → `E2` (H1→H2, contradiction) →
`E3` (H1→H2, phenomenon). H2 receives E2 at f(2) and later descends to f(3) on E3.

### f(1) detection ≠ f(4) action ≠ f(5)–f(7) learning

This distinction is enforced structurally:

- an **event** is a `boundaryEvents[]` entry with an ascent; it has no `kind` of "action" or
  "learning" and cannot be used as a closure;
- an **action** is a mode step at f(4) and, if the cycle closes, an f4_only closure linked
  from `rest` (or the opening of a learning cycle that continues);
- **learning** is a `learning` closure linked from a `wrap`, with f(5), f(6), f(7), `revised`,
  and evidence.

An f4-only closure with `residual: "present"` is a contradiction (`F4OnlyClosureWithResidual`):
the action is known to have left a residual, so the cycle cannot honestly close at f(4). An
f4-only closure whose claim says it "learned" or "revised" is flagged
(`F4OnlyLearningLanguage`): learning was not run.

---

## 5. Worked example (template)

The synthetic template (`examples/ec/_template/payload.json`) is a three-holon, three-event,
three-closure case. It pins the conventions:

**Holons and tempos**

| Holon | Level | Parent | Tempo | Role |
|---|---|---|---|---|
| H0 Frontline unit | 0 | H1 | 12 h | detects shortage, local reallocation |
| H1 Regional body | 1 | H2 | 168 h | cross-district reallocation, escalates contradiction |
| H2 Macrosystem | 2 | — (root) | 8760 h | shared map, buyer of last resort |

**Cycles**

- **H0** (f4-only): `0 → 1 → 2 → 3 → 4 → rest → 0` at 2026-10-05, closure `CL1` (`f4_only`,
  residual `none`, evidence S1). No learning claimed.
- **H1** (learning): `0 → 1 → 2 [E1] → 3 → 4 → 5 → 6 → 7 → wrap → 0` at 2026-10-11, closure
  `CL2` (`learning`, residual `present`: the regional fix shifted the shortage to the boundary
  district; f6: include the affected district in the criterion; f7: integrate the revised
  criterion; evidence S1, S2).
- **H2** (learning + descent): `0 → 1 → 2 [E2] → 3 → 4 → 5 → 6 → 7 → descend 3 [E3] →
  return 7 → wrap → 0` at 2026-10-17, closure `CL3` (`learning`, residual `present`, f5/f6/f7
  with evidence S2, S3). The descent from f(7) to f(3) and return is the nested re-entry
  pattern; the wrap is valid because the stack is empty after the return.

**Boundary events**

- `E1` 2026-10-03 H0→H1, phenomenon, verified S1.
- `E2` 2026-10-07 H1→H2, contradiction, verified S1, S2.
- `E3` 2026-10-14 H1→H2, phenomenon, reported S2, S3.

**Timing and status.** E1 is timed (`2026-10-03T08:00:00+08:00`); H1 responds at
`2026-10-03T09:30:00+08:00` the same day, and H1's earlier f(1) is date-only on 3 October
(same-day, not before). The template is at rest at the cutoff (`cycleStatus: "closed"`), and
its load-bearing steps carry evidence.

**Pinned f-step reading.** H0's local fix is f(4) and closes only at f(4). H1's escalation
`E2` is a boundary event produced at f(4)/f(5) and sent upward; its learning is f(5)–f(7)
inside `CL2`. H2's response is an f(4) selection plus f(5)–f(7) learning; its descent to f(3)
on `E3` is a nested evaluation that does not skip the sequence. The Nov 24 announcement in
the Chen case is analogously an f(4)/f(6) public event, while the Nvidia/Megaspeed/civil-case
现象 reaching the centre are f(1) boundary events.

**Why the template is clean.** All six modules are satisfied structurally: selector,
criterion and `selectorScope` present; core and periphery evidenced; T1 is `reported`/high and
integrated (so not `IntegratedTheoryAlleged`); a buyer and residual owner named; MS f(2) as a
three-agent union plus systemic reactions; SISO verified→verified; verified claims use direct
sources and E3/T1 use `reported`; concrete falsifiers; Unknowns declared; load-bearing steps
evidenced. The residue is the gap register: **27 static gaps plus 6 case gaps** (open path
PT2, open contradiction X1, contested alleged MS2, and three declared Unknowns; 33 total). A
clean template is not a solved case.

---

## 6. Mapping summary: f-step → payload

| f-step concept | Payload field(s) | Checked by |
|---|---|---|
| holon, parent, level, tempo | `holons[]` | nested_loop |
| cycle start / rest / wrap | `fCycle.modeHistory[].kind`, `currentMode`, `cycleCount`, `cycleStatus` | nested_loop |
| step dating | `modeHistory[].evidence`; load-bearing trigger/descent/rest/wrap | nested_loop (gap `CASE-STEP-DATING`) |
| f(1) boundary event | `boundaryEvents[]` | nested_loop |
| f(2) because-field (agent/MS) | `macrosystemicConsensus.f2`, `agentF2s`, `systemicReactions`, `msF2Union` | macrosystemic_consensus |
| f(4) action / closure | `modeHistory` at f(4), `closures[]` kind `f4_only`, `rest` | nested_loop |
| f(5) residual | `closures[].residual`, `closures[].learning.f5` | nested_loop |
| f(6) new axis | `closures[].learning.f6`, `learning.revised` | nested_loop |
| f(7) integration | `closures[].learning.f7`, `wrap` | nested_loop |
| descent / nested re-entry | `descend`, `return` steps | nested_loop |
| open / dormant / closed snapshot | `currentMode` ≠ 0, no closure; `cycleStatus` | nested_loop (open gap only for `open`) |
| tempo / no central clock | `holons[].tempo.periodHours`, `case.clockPolicy` | nested_loop |
| SISO | `macrosystemicConsensus.siso` | macrosystemic_consensus |
| foreign why | `macrosystemicConsensus.whyImports` | macrosystemic_consensus |
| 现实 / 现象 / 理论 / 论理 | `corePeriphery.*` | core_periphery |
| 牝牡 / 央化 | `pinMu[]`, `stabilityGradient` | pin_mu, stability_gradient |
| 德一 / 勿 / 买方 / residual | `deYi.levels[]` | de_yi |
| Evidence / Unknown / falsifier | `sources[]`, `evidence[]`, `unknowns[]`, `falsifiers[]` | evidence |

---

## 7. What the kernel does not check about f-steps

- **No quantitative model**: no Sobol indices, no coefficient estimates, no measured tempo or
  entropy. f-step contributions and the coefficient identity are not verified.
- **No causal identification**: a descent, a closure, or a buyer's effect is taken from the
  record. Removal counterfactuals are checked for presence, not truth.
- **No f(0) variable-list validation**: whether the tracked variables are the right ones is
  the analyst's frame (`NESTED-01`).
- **No f(2) completeness against the world**: only against the payload's own agent list
  (`MS-01`).
- **No f(3) search-quality check**: whether the search was adequate is not assessed; only
  that it was not skipped.
- **No f(7) outcome check**: whether the integration actually improved adaptation is not
  assessed; only that it was recorded with evidence and that f(5)/f(6)/f(7) were run.
- **No f-step dating measurement**: mode-step dates are periodisation except where a step
  carries evidence; load-bearing unsourced steps raise `CASE-STEP-DATING`, but the kernel
  cannot prove a date (`NESTED-06`).
- **No learning-content quality check**: `LearningClosureUnsupported` checks that f(5)/f(6)/f(7),
  `revised`, and evidence are non-blank, not that they are substantive or that the evidence
  supports the claim. Boilerplate can pass (deferred beta; `KERNEL-02`).
- **Ascent-only events**: a top-down endorsement/action has no downward event kind; it must be
  modelled as a mode step or a documented convention (`NESTED-07`).
- **No differential test against DO's f-mode Lean**: DO's `HolonState` guards and EC's mode
  stack are separate implementations; drift is not detected (`KERNEL-04`). The EC Lean core
  (`kernel/ec/ECChecker.lean`) is differentially tested against the EC Python oracle for the
  nested-loop and pin-mu modules; that does not compare it with DO.

*See [KEYWORDS.md](KEYWORDS.md) for the full check catalogue and [EC_KERNEL.md](EC_KERNEL.md)
for the result/CLI contract. EC Kernel 0.2.0-alpha; "The Plain Questions — EC Kernel Essays"
is Lin Suwen's series; EC Commentary is the separate DO pipeline.*
