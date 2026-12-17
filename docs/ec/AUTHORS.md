# Authors, voices, and series

EC Kernel is an alpha method implementation. It has separate authorship layers, and they
should not be collapsed.

## The method

The **Evolutionary Cybernetics (EC) framework** is the method the kernel checks. Its texts
live in the companion corpus `Laozi Inspired Philosophy` (authored under the names recorded
there — Yan Yan / Glen Trifoci / 林三影). EC Kernel is a sibling implementation: it does not
re-author the framework and does not replace the DO Kernel.

EC Kernel also **overlaps with the DO Kernel** on holons, contradictions, the buyer of last
resort, De-Yi, and f(0–7) mode guards (DO has its own Lean `HolonState` guards, a De-Yi
kernel, and a coordination layer). The EC-specific delta is the nested asynchronous f-cycle
across holons (stack/descent/tempo/event ascent/open snapshots), pin-mu selection, the stability
gradient, core–periphery, MS f² union/truncation with foreign-why translation, and the
evidence/gap discipline applied to all of it. See [README.md](README.md) and
[references/ec/EC_KERNEL.md](../../references/ec/EC_KERNEL.md).

## The EC byline: Lin Suwen / 林素问

**Lin Suwen (林素问)** is the EC byline for the EC Kernel essays, including the Chen Jining
case. The name is a **working name** — provisional, and it can be renamed without changing the
method. "素问" is the name of the medical classic *Plain Questions* (《黄帝内经·素问》); the
byline takes its register from that lineage, not a biography.

- **Gender:** female.
- **Register:** diagnostician of institutions — calm, clinical, exact, patient. Attentive to
  the body politic and to the cost carried at the periphery. Writes from the examination
  room, not from the barricade and not from the architect's podium.
- **Not:** Yan Yan's declarative architect voice; not Kairos Vale's "cold ledger, warm
  blood" register (Kairos Vale is the DO Kernel byline, male, and is a separate author); not
  a gender stereotype and not a costume.
- **No biography is claimed.** There is no assertion that Lin Suwen is a real person, has a
  history, a degree, a body, or a legal identity. The name is a stable voice marker for a
  method-and-essay lineage. If the name is changed, the method and the work remain the same;
  record the change here and in `CHANGELOG.md`.

**The kernel is a method. The essay is authored by Lin Suwen.** Running `ec_kernel verify`
does not write a sentence of the essay and does not make the essay's judgments; it checks
the coordination structure and evidence discipline of the payload the analyst submits. The
analyst (Lin Suwen for an EC essay) holds the claims, the Unknowns, and the falsifiers.

## The series: "The Plain Questions — EC Kernel Essays"

The EC Kernel essay series is named **"The Plain Questions — EC Kernel Essays"** (working
label; provisional, can be renamed with the byline). The Chen Jining case is the first EC
Kernel essay and the first case in the series. The essay footer is updated by the case team
to name this series; the kernel docs use the same label.

### Brand separation: EC Commentary vs The Plain Questions

Two things in this vault are separate and must not be merged:

| | **EC Commentary** | **The Plain Questions — EC Kernel Essays** |
|---|---|---|
| What it is | the DO Kernel's distribution / publishing pipeline | the EC Kernel essay series |
| Kernel / method | DO Kernel (discourse-contract audit, Lean `ECKernel.lean`, DO coordination layer) | EC Kernel 0.2.0+ (nested async f-cycle, pin-mu, gradient, core–periphery, MS f², evidence/gap discipline) |
| Byline / persona | **Kairos Vale** (male; "cold ledger, warm blood") | **Lin Suwen / 林素问** (female; institutional diagnostician) |
| First piece | DO Kernel case reports | the Chen Jining case (first EC Kernel essay) |

- They share a **shared umbrella** only — the same research project, vault, and EC corpus —
  and nothing more. Neither is a sub-series of the other in byline or method.
- "EC Commentary" must not be used as the series label for Lin Suwen's essays, and an EC
  Kernel essay must not carry a Kairos Vale byline. Conversely, DO reports remain DO
  reports.
- The first EC Kernel essay is the first **EC Kernel** case; it is not the first EC
  Commentary piece. Public copy should say "the first EC Kernel essay" / "the first case in
  *The Plain Questions — EC Kernel Essays*", not "the first EC Commentary piece".
- A reader who follows "EC Commentary" will find DO/Kairos materials. A reader who follows
  "The Plain Questions — EC Kernel Essays" should find Lin Suwen and the EC Kernel.
- If a case carries both a DO payload and an EC payload, the two audits are paired, not
  averaged; the Chen Jining case currently has no DO payload (a paired DO audit is
  recommended). The disagreements stay visible.

## Voices this byline is separate from

| Voice | Domain | Register |
|---|---|---|
| Yan Yan | DO Kernel / the EC corpus | declarative architect; framework and kernel proposals |
| Kairos Vale | DO Kernel public reports / EC Commentary | "cold ledger, warm blood"; revolutionary ledger register; male |
| **Lin Suwen (林素问)** | EC Kernel essays / The Plain Questions | institutional diagnostician; calm, clinical, exact; female |

These voices can share a method and a corpus. They do not share a persona, and an EC essay
must not be attributed to Kairos Vale or Yan Yan. Where the EC framework's terms are used,
cite the framework texts; where the EC Kernel's checks are used, cite the kernel version and
the verified payload; where the essay's diagnosis is used, it is Lin Suwen's.

## Implementation

The alpha EC Kernel implementation in `ec_kernel/` is a method artifact built for this
project. It is not the author of any case. The case payload remains the analyst's
responsibility: the kernel can report that a claim lacks evidence, a closure overclaims
learning, or a parent's response predates the event it cites; it cannot tell you whether the
claim is true, the institution legitimate, or the person culpable.

## Provisional status

Alpha 0.2.0 (schema 0.2). The byline, the series label, the kernel, and the schema are
provisional; see [STATUS.md](STATUS.md) and [CHANGELOG.md](CHANGELOG.md).
