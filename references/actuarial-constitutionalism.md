# Actuarial Constitutionalism

**Actuarial Constitutionalism: Compiling Implicit Social Contracts into Verifiable Risk Ledgers**

*Substack post by Yan Yan, 2026-12-16*  
*Source: <https://ghengisyan.substack.com/p/actuarial-constitutionalism>*  
*Saved locally as the register reference for the user-facing report writer, 2026-12-16.*

This file is a reference for the Actuarial Constitutionalism register. It is not a
primary source for any case report. The case facts and links must come from each case's
own primary document.

---

## Abstract

Modern institutions govern through uncompiled code. Laws, medical guidelines, corporate
charters, and technology policies routinely rely on sweeping moral absolutes or simplified
statistical thresholds to justify rules that carry real, asymmetric risks. When those rules
succeed, institutions and shareholders capture the upside; when they fail on edge cases,
households, patients, and workers absorb the loss. This paper introduces **Actuarial
Constitutionalism**—a practical framework and open-source verification pipeline (built in
Python and Lean 4) that translates any policy, contract, or institutional claim into an
explicit **Risk-Transfer Ledger**. Rather than debating whether an institution's stated
values are sincere, the compiler checks five concrete structural conditions: bounded
definitions, explicit failure rates, a named problem, a sunset trigger, and a **funded
underwriter** who pays when the rule fails.

## 1. The Bug in Modern Institutions: Uncompiled Rhetoric

Every law, clinical protocol, terms-of-service agreement, and public policy is, in
practice, a bet about how the world works. No policy succeeds 100% of the time. Every rule
involves trade-offs, blind spots, and edge cases where the rule causes harm.

Yet institutions rarely write their rules as fallible bets. Instead, they protect their
authority using two rhetorical shields:

1. **The Moral Shield (“Sacred Necessity”):** Framing a commercial or political
   arrangement as an unassailable moral imperative—appealing to “national survival,”
   “human dignity,” or “historic destiny”—so that questioning the cost distribution looks
   like heresy.
2. **The Statistical Shield (“Settled Inevitability”):** Taking a narrow empirical
   correlation (such as a `p < 0.05` clinical trial result or a short-term economic
   projection) and treating it as an exceptionless law of nature, stripping away the messy
   individual boundaries that did not fit the model.

Both shields serve the same function: **they hide accountability**. When a rule is
presented as a moral absolute or a scientific inevitability, no one has to name the edge
cases, and no one has to post collateral for what happens when the rule breaks.

The result is a persistent gap between the **Declared Contract** (what the institution
promises in speeches, mission statements, and guidelines) and the **Actual Contract** (how
liability waivers, rate hikes, arbitration clauses, and losses actually flow when things go
wrong).

## 2. The Core Principle: Ethical Legitimacy Requires Skin in the Game

To close the gap between declared promises and actual outcomes, we do not need a new theory
of ultimate truth. We need an **accounting standard for power**.

Actuarial Constitutionalism rests on a single foundational rule:

> **No institution has legitimate authority to impose a rule on others unless the parties
> capturing the upside of that rule are legally and financially bound to underwrite its
> foreseeable failures.**

Under this standard, ethics is no longer a debate over an institution's intentions. It
becomes a verifiable engineering problem: **Does this contract balance its risk ledger?**

## 3. The Five Conditions of a Valid Social Contract

Any law, medical guideline, corporate bylaw, or AI governance policy can be evaluated as
a formal specification. To pass verification—and earn legitimate authority—an agreement
must satisfy five conditions:

**Condition 1: Epistemic Honesty (Explicit Confidence Bounds)**

The agreement must state its rules as revisable, empirical bets rather than infallible
decrees. Every predictive claim must carry a realistic confidence bound (strictly below
100%) and disclose the conditions under which its assumptions break down. Jumping from a
statistical correlation to an unconditional mandate without declaring the leap is flagged
as an **Unmarked Inference Jump**.

**Condition 2: Bounded Units (No Stripped Abstractions)**

Every obligation, metric, and threshold must define **what counts as one**—specifying the
exact population, resource units, geographic scope, time horizon, and excluded edge cases.
Rules written in unitless abstractions (e.g., “broad economic abundance” or “reasonable
safety”) fail immediately because they obscure who is actually being counted and who is
being cropped out.

**Condition 3: A Named Bottleneck (Concrete Problem-Solving)**

The agreement must identify the specific, measurable coordination failure or survival
bottleneck it exists to solve. Rules that persist after their underlying problem has
disappeared—or rules designed merely to protect institutional prestige—fail as **Empty
Ritual**.

**Condition 4: A Funded Underwriter (Enforceable Loss Absorption)**

Because every real-world policy has a non-zero failure rate, the contract must enumerate
its foreseeable failure modes and bind the **Upside Capturer** to an enforceable
**Loss-Absorption Mechanism**—such as pre-posted escrow bonds, strict tort liability,
automatic consumer rebates, or mandatory restitution. If one group captures the financial
or political upside while transferring tail-risk losses onto ratepayers, patients, or
downstream users with zero recourse, the contract fails as an **Unfunded Liability**.

**Condition 5: Subsidiarity and a Sunset Trigger**

- **Local Autonomy:** The agreement must explicitly define the smaller-scale
  decision-making (households, local communities, independent builders) it protects rather
  than absorbs.
- **Built-In Falsification:** Every rule must include concrete empirical failure metrics
  and a mandatory **sunset date** (e.g., 12 to 36 months) at which point the rule
  automatically expires unless re-ratified against actual performance data.

## 4. How the Contract Compiler Works

Checking these five conditions across hundreds of pages of legislation, financial filings,
and legal fine print is too tedious for individuals to do manually—and too easy for
standard AI chatbots to gloss over, because language models naturally adopt the framing of
whatever text they summarize.

To solve this, we pair **Large Language Model extraction** with a deterministic **Lean 4
formal verification kernel**:

1. **Differential Ingestion:** The pipeline takes two inputs for any issue: the **Declared
   Text** (a speech, policy proposal, clinical guideline, or terms of service) and the
   **Execution Trace** (financial disclosures, utility rate schedules, liability waivers,
   or empirical failure rates).
2. **Structured Extraction:** An extraction layer parses both documents into a strict JSON
   ledger mapping every claim, inference step, upside capturer, and loss absorber across
   distinct stakeholder positions.
3. **Formal Type-Checking (Lean 4):** A lightweight theorem-prover kernel checks the JSON
   ledger against the five validity conditions. Because Lean is deterministic, the AI
   cannot talk its way around a missing underwriter or a unitless claim—the kernel halts
   compilation and emits a formal error (`UnfundedLiability`, `StrippedUnits`,
   `UnmarkedBoxShift`, or `MissingSunset`).
4. **Welfare Ledger Generation:** Finally, the compiler outputs a plain-English
   **Risk-Transfer Ledger** showing exactly how the contract affects each stakeholder
   position—and drafts repaired contract clauses that close the unfunded liabilities.

## 5. Practical Applications: Auditing Your Position in the System

Individuals and organizations can run this compiler against any agreement that affects
their livelihood, health, or capital:

- **Households & Utility Ratepayers:** Feed a regional energy mandate or data-center
  zoning bill alongside utility rate filings. The compiler isolates where infrastructure
  subsidies transfer grid-expansion costs onto residential bills without ratepayer
  rebates—and generates the exact escrow-bond clause required to balance the contract.
- **Patients & Families:** Feed a clinical treatment guideline (`p < 0.05`) alongside a
  hospital informed-consent waiver. The compiler flags where cohort-level statistics are
  presented as individual certainty while the consent form shifts 100% of catastrophic
  side-effect costs onto the patient.
- **Founders, Developers, & Workers:** Feed an AI platform's safety charter or enterprise
  employment agreement alongside its indemnification clauses and market pricing. The
  compiler exposes whether “safety” mandates are functioning as regulatory moats that lock
  out small builders while leaving downstream deployers uninsured against tail risks.
- **Citizens & Policy Analysts:** Run the compiler across competing legislative bills
  overnight to rank them by **Unfunded Liability Density**, cutting through partisan
  messaging to see which proposals actually bind decision-makers to their own predictions.

## 6. Conclusion

You do not need to win an ideological argument to renegotiate a bad contract—you only need
to make its hidden risk transfers visible. By treating social, legal, and institutional
agreements as executable specifications that must pass basic actuarial type-checking,
**Actuarial Constitutionalism** gives individuals a repeatable tool to audit the rules
governing their lives and demand enforceable skin in the game from the institutions that
write them.
