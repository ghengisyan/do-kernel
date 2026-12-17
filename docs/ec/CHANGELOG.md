# Changelog

All notable changes to EC Kernel and its payload schema. The kernel follows a simple alpha
rule: **behaviour** changes bump `KERNEL_VERSION`; **payload-shape** changes bump
`schemaVersion` in `schema/ec_payload.schema.json` and the payload; both get a migration note
here. The template (`examples/ec/_template/payload.json`) and the fixtures
(`ec_tests/fixtures/`) are regenerated with the schema.

## [Unreleased] — 2026-12-17 — rebuild: one repo, Lean core, staff writers

- Folded the EC Kernel repository into the DO Kernel repository; source history preserved in
  tag `ec-kernel-premerge` and `docs/ec/ec-kernel-history.bundle` (see `MERGE-NOTE.md`).
- Added the Lean 4 structural core `kernel/ec/ECChecker.lean` covering the nested
  asynchronous f-cycle core and pin-mu selection, with `ec_tests/test_lean_kernel.py` as the
  differential test against the Python oracle and `scripts/ec_verify.py` as the hashing bridge.
- Kept the Python package as the schema/evidence/gap-register/brief/ledger implementation and
  differential oracle; static gaps `KERNEL-01` and `KERNEL-04` now describe the partial Lean
  scope and the remaining DO sibling differential.
- Added repo-resident staff writers (`writers/staff.json`, voice guides, prompts, and
  `writers/sanity-checks.md`) and the mechanical writing gate `scripts/writing_checks.py`.
- Archived the pre-Lean Chen Jining essay, thread, brief, author note and public-report copy
  under `reports/ec-cases/chen-jining/draft-pre-lean/`; they are not publishable and are not
  inputs to the rewrite.
- The first Lean-first Chen brief/essay (v1) was rejected by the user as an 82 KB fact dossier
  and a summary with no point; it is archived under `draft-superseded-v1/`. The v2 brief is
  the 29,970-byte, one-thesis Lean/philosophy-derived reading; the fresh writer produced a
  2,269-word essay and a 10-post thread. The writing gate passed and the independent critic
  (`reviews/ec/critic-chen-jining-lean-r4.md`) returned `PASS` with no blocking items. The
  review's legal/editorial flags are sensitive-claims risk annotations from an AI critic, not
  a human legal opinion. The repository is public and pushed; the essay has not been posted to
  any publication channel.
- Recorded the two-framework lineage: the DO Kernel is the 1P contract compiler and the EC
  Kernel is the sibling coordination-cycle compiler. Added `docs/ec/FRAMEWORK.md`,
  `What to use EC Kernel for.md`, and the framework spine in the v2 brief.
- Added the Sacred Ledger house style to both public writer guides (`lin-suwen.md`,
  `kairos-vale.md`), `writers/sanity-checks.md` and the gate: money is a proxy/trace of de,
  not de itself; analogical financial terms ("underwrite", "bill", de-as-currency language)
  are quoted, literal finance stays unquoted. The gate adds `STYLE_DE_MONEY_CONFLATION` and
  `STYLE_METAPHOR_UNQUOTED`; the v2 essay now quotes its four figurative uses of "bill" and
  its two uses of "buyer of last resort".
- Added the required publication frame: every public piece opens with its byline and ends
  with `---` and the fictional-AI-author disclosure ("AI can make mistakes" plus the
  https://github.com/ghengisyan/do-kernel link and "anyone can generate this kind of
  analysis"). The EC gate adds `FORMAT_BYLINE_MISSING` and `FORMAT_DISCLOSURE_MISSING`; both
  writer guides, the sanity checks, the EC prompts, the Kairos report prompt/protocol and the
  v2 essay/thread files carry the frame. Byline and footer are outside the body word count
  and thread post character limits.
- No schema change: payload schema remains 0.2.
- Process correction: removed the supposed "human legal/editorial review" gate from active
  workflow/status docs. This is an AI-run operation; verification is the writing gate plus an
  independent AI critic/fact-check. Sensitive-claims/legal-risk flags are annotations, not a
  lawyer's or human editor's sign-off.

## [0.2.0] — 2026-12-17 — critic-response and positioning revision

Response to the independent critic review [`reviews/ec/critic-chen-jining.md`](../../reviews/ec/critic-chen-jining.md)
(task-14) before the first EC Kernel essay is published. Item-by-item disposition:
[`reviews/ec/kernel-response.md`](../../reviews/ec/kernel-response.md). **Schema 0.2 is backward
compatible**: every addition is optional, and payloads with `schemaVersion: "0.1"` remain
valid.

### Positioning and brand (docs)

- Rewrote README "Why a second kernel", the comparison table, `references/ec/EC_KERNEL.md` §1,
  `AUTHORS.md` and `STATUS.md`: DO Kernel already has Lean f(0–7) `HolonState` guards,
  holon/contradiction-buyer/De-Yi kernels, and a coordination layer. EC's genuine delta is
  named plainly: nested asynchronous f-cycles across holons (stack/descent/tempo/event
  ascent/open snapshots/step dating), pin-mu, stability gradient, core–periphery, MS f²
  union/truncation + foreign-why translation, and evidence/gap discipline. De-Yi/buyer is
  shared EC ground, reimplemented, with no differential test against DO (`KERNEL-04`).
- Recommended a **paired DO audit** of the same case; noted the Chen case has no DO payload;
  disambiguated DO's `kernel/ECKernel.lean` from EC Kernel.
- Brand separation: the EC Kernel essay series is **"The Plain Questions — EC Kernel
  Essays"** (Lin Suwen / 林素问, working label). **EC Commentary** is the DO distribution
  pipeline with Kairos Vale; shared umbrella only. No Kairos byline on EC Kernel essays.
- Disclosed the **f(1) and f(6)** corpus tensions (EC Terms 乾/do, 兑/now) as well as
  f(3)/f(4); documented the Function Space pin and why (`F_STEPS.md` §1.1–1.2).

### Schema 0.2 additions (optional, additive)

- **`reported` status** added to `boundaryEvent`, `coreItem`, `phenomenonItem`,
  `theoryItem`, `sisoSide`, `msClaim` status enums: supported by professional reporting or
  a reproduced document; not a retrieved primary record. `ReportedWithoutEvidence` is hard;
  `reported` is exempt from `IndirectOnlyEvidence`; SISO ranks become
  `unknown < alleged < reported < verified`; `MotiveGuiltAsVerified` still applies to
  verified/high-confidence language.
- **`holon.fCycle.cycleStatus`**: `"open" | "dormant" | "closed"` (optional). `open` is the
  default for a mid-cycle snapshot (generates `CASE-OPEN-*`); `dormant` marks an
  observer/standing holon with no expected closure (no open gap); `closed` is for rest. A
  mismatch is hard `CycleStatusMismatch`; invalid value is `InvalidCycleStatus`.
  `counts.openCycles` / `counts.dormantCycles` distinguish them.
- **`pinMu[].selectorScope`**: `"core" | "delegated" | "external"` (optional). Closes the
  null-selector bypass: `core` must match the declared core; `delegated` must be a
  descendant; `external` is neither (gap `CASE-PINMU-<id>-EXTERNAL`, not a warning); no
  holon and no scope → soft `SelectorScopeUnspecified`; inconsistent scope → hard
  `SelectorScopeMismatch`.
- **`pinMu[].capture.basis`**: for `not_observed`, a non-blank `basis` or `note` is required
  as the assurance; evidence alone no longer satisfies `CaptureAssuranceUnsupported`.
- **`residualOwner.status: "distributed"`** and **`ownerHolons[]`**: residual carried by
  multiple carriers; gap `CASE-DEYI-<level>-RESIDUAL` (not a warning); missing carriers →
  hard `ResidualOwnerWithoutCarrier`; each carrier must resolve.
- **`modeStep.evidence`** now load-bearing: triggered / descend / rest / wrap steps without
  evidence produce `CASE-STEP-DATING`; `counts.modeSteps`, `counts.loadBearingSteps`,
  `counts.loadBearingStepsUnsourced` added. New static gap `NESTED-06`.
- **`schemaVersion`** accepts `"0.1"` and `"0.2"`; `"0.2"` is current. `title` is
  "EC Kernel payload (alpha 0.2)". Static gap `NESTED-07` (ascent-only event model) and
  `KERNEL-04` (no differential test against DO) added; static gaps now 27.

### Behaviour changes

- **`CoreNotLowEntropy`** is now hard only for a **high**-entropy core under a normal
  gradient; a **medium**-entropy core is soft **`CoreEntropyNotLow`** (new code). (Critic
  C.4.1; tests updated; `CoreEntropyNotLow` is the only new stability code.)
- **Contested MS gaps**: `CASE-MS-CONTESTED-<claim>` is emitted only for claims whose status
  is `alleged` or `unknown`. A `verified`/`reported` claim in the contested region records
  an interpretive contest without a gap. (Critic C.4.2; reduces gap inflation; verified
  claims are no longer labelled factual unknowns.)
- **`claimsComplete: false`** now always emits `CASE-MS-PERSPECTIVE`, even when the union
  matches the recorded agents; `PerspectiveTruncation` remains only for missing reactions.
  (Critic C.4.3 / Chen feedback.)
- **Time-of-day ordering**: date-only vs datetime comparison now uses calendar dates when
  either side is date-only and UTC instants when both carry a time, so a same-day date-only
  response is not "before" a timed event and 09:30 vs 19:30 is expressible. New tests and a
  same-day timed example in the template. (Critic C.4 / Chen feedback.)
- **`IntegratedTheoryAlleged`** and **`WeakIntegratedTheory`** (soft + gap): an integrated
  theory whose status is `alleged`/`unknown` or whose confidence is `low` is flagged. The
  template's T1 is now `reported`/high. The case team verified T1 as `verified`/high in 0.2.0,
  so the current Chen payload does not trigger it. (Critic C.4 missing check #1.)
- **`CASE-CP-NOAXIS`**: an open contradiction with no f(6) step or f(6) learning content
  anywhere in the record generates a case gap (EC Terms Axiom 5). (Critic missing check #2.)
- **`PathPhenomenonNotInTheory`** (soft): a path's `from` should be in the via-theory's
  `fromPhenomena`. **`BuyerWithoutOrigin`** (soft): a named buyer without `arisesAtHolon`;
  the at/above check is documented as optional.
- **Language lint**: negation window widened from 64 to 200 characters, resetting only at
  sentence boundaries, so colon-introduced negative lists ("does not claim: ..., or that the
  kernel establishes ...") are exempt. Fixes the Chen-case false positive.
- **Template**: E3 and T1 now use `reported`; PM1 has `selectorScope: "core"`; holons carry
  `cycleStatus: "closed"`; load-bearing steps carry evidence; case limits disclose
  periodisation; E1/H1 demonstrate same-day time-of-day ordering. Template result:
  **33 gaps (27 static + 6 case)**.
- **Fixtures**: regenerated from the template; 27 targeted fixtures (added dormant cycle,
  unsourced step dating, medium core entropy, external selector, integrated alleged theory,
  claimsComplete=false, distributed residual, reported without evidence, contested verified
  claim). `tests` now **300 tests**.
- **Docs**: README/EC_KERNEL/F_STEPS/KEYWORDS/STATUS/AUTHORS/template README updated for
  0.2.0, positioning, brand, new statuses/fields/checks/limits; added
  `reviews/ec/kernel-response.md`. LICENSE (MIT) and `.gitignore` were added by the project
  owner.

### Deferred to beta (recorded, not silently dropped)

Substance-weighted `IndirectOnlyEvidence` (still all-or-nothing; `direct` analyst-assigned);
semantic falsifier quality beyond lexical `VagueFalsifier`; `gapClass`/two-level gap
register; downward/endorsement event kind (`NESTED-07`); per-clause status inside a verified
event; union distinctness beyond distinct `agentHolon`s; learning-closure content quality;
`ms_native` causal-model evidence beyond named model + f² evidence; `arisesAtHolon` required
for named buyers; residual owner-string vs ownerHolon agreement; Lean 4 formalization;
differential tests against DO's De-Yi/f-mode Lean (`KERNEL-04`); automatic extraction and an
automated/independent critic stage (`KERNEL-02`/`KERNEL-03`). See `reviews/ec/kernel-response.md`.

### Migration notes (0.1 → 0.2)

- **No payload break.** 0.1 payloads remain valid; `schemaVersion: "0.1"` is accepted.
  Update to `"0.2"` when convenient; the new optional fields are ignored until used.
- **Output changes even for unchanged 0.1 payloads**: 27 static gaps (up from 24), new
  `CASE-STEP-DATING` when load-bearing steps lack evidence, `CASE-MS-PERSPECTIVE` when
  `claimsComplete` is false, `IntegratedTheoryAlleged` for integrated alleged theories,
  `CASE-CP-NOAXIS` for open contradictions without f(6), softer medium-core entropy
  (`CoreEntropyNotLow`), and no contested gap for verified/reported contested claims.
  Re-run `verify` and refresh saved result/brief/ledger/hashes.
- **Chen case (reports/ec-cases/chen-jining/)**: the payload is the case agent's scope. The case team
  adopted 0.2.0 in the payload (`schemaVersion: "0.2"`, `reported` statuses, PM7
  `selectorScope: "external"`, H40/H35 `cycleStatus: "dormant"`, DY1/DY2 `distributed`
  residual, T1 `verified`/high, 16/16 load-bearing steps evidenced, `claimsComplete: false`).
  A fresh run at the time of writing is **clean: 0 hard errors, 0 soft warnings, 81 gaps
  (27 static + 54 case)**, and the saved `verify_result.json` matches. If the case payload
  changes further, the case agent refreshes the result/brief/ledger/hashes. See README "For
  the Chen Jining analyst".
- **Fixture/template regeneration**: run `python ec_tests/fixtures/build_fixtures.py` after any
  template change; `ec_tests/test_fixtures.py` fails on drift.

## [0.1.0] — 2026-12-17 — initial alpha

First public alpha of the EC Kernel sibling to DO Kernel: nested asynchronous f-cycle
verification for Evolutionary Cybernetics.

### Added

- `ec_kernel/` pure-Python package (stdlib only): data model/index, self-contained JSON
  Schema (draft 2020-12 subset) validator, six keyword check modules plus cross-cutting
  evidence discipline, static gap register, deterministic brief and claim ledger, CLI.
- `schema/ec_payload.schema.json` (`schemaVersion: "0.1"`): case, sources, holons with nested
  f-cycles, boundary events, pin mu, stability gradient, core–periphery, De-Yi, macrosystemic
  consensus, unknowns, falsifiers.
- `references/ec/EC_KERNEL.md` (formal spec), `references/ec/F_STEPS.md` (nested/async semantics),
  `references/ec/KEYWORDS.md` (six modules + evidence discipline: definitions, codes, failure
  patterns).
- `examples/ec/_template/` synthetic payload + guide.
- `ec_tests/`: 12 unittest modules, 18 targeted failure fixtures generated from the template,
  and a fixture builder (`ec_tests/fixtures/build_fixtures.py`).
- `README.md`, `STATUS.md`, `AUTHORS.md`, `CHANGELOG.md`, `pyproject.toml`.

### Conventions pinned

- **Levels:** `level` 0 is the lowest analyzed holon; the unique root (the macrosystem) is
  the highest. A child's level is strictly lower than its parent's; levels normally decrease
  by 1 per rung. This matches the template (H0=0, H1=1, H2=2 root) and the "root is highest"
  prose. `LevelOrderViolation` now fires when `child_level >= parent_level`; `LevelGap` warns
  unless `parent_level = child_level + 1`.
- **f(3)/f(4) terminology:** the corpus describes the middle of the cycle differently
  (`Function Space.md`: f3 evaluation, f4 selection; `fsteps clarified.md`: f3 distributed
  search, f4 destructive interference; EC Terms: f3 震/if, f4 离/then). The kernel pins the
  Function Space mapping operationally: **f3 = conditional search/evaluation, f4 =
  selection/action/closure, f5 = residual comparison, f6 = new axis/structural revision,
  f7 = integration**. fsteps-clarified "destructive interference" is read as the f(4)
  action/resolution; this is why f(4) is the closure point. See `references/ec/F_STEPS.md`.
- **Open f-cycles:** an open snapshot (current mode 1–7, or an open descent, at the cutoff;
  no closure) is legitimate. It becomes a case gap `CASE-OPEN-<holon>`, never an error. The
  kernel does not require every cycle to close; the Chen Jining central f(7) incomplete at
  17 December is this case.
- **Evidence tokens:** evidence arrays hold source IDs only; `"Unknown"`/`N/A` tokens are
  rejected (`UnknownEvidenceToken`). Unknown is represented by `status: "unknown"` with an
  empty evidence list.
- **No score, no verdict, no publish:** results carry no legitimacy score, De score, composite
  verdict, routed f-mode, or publish action; the package has no network code and no
  auto-publish path.

### Corrections made before the first release (no external migration needed)

These were caught during the 2026-12-17 build, before any payload was published; they are
recorded for traceability.

1. **Level order (schema text + check).** The first draft of `holon.level` said both "0 =
   lowest" and "child level must be greater than parent" (contradictory), and
   `nested_loop.py` enforced `child > parent`, which would have flagged the template. Fixed:
   root is highest, child < parent, child normally = parent − 1; schema description and check
   corrected; template unchanged and now clean. **If you drafted a payload against the first
   draft and made the root level 0, flip the levels so the root is the highest number.**
2. **`fromPhenomena` emptiness.** The schema's `minItems: 1` on `theory.fromPhenomena` was
   relaxed so that an empty list reaches the semantic check and reports
   `TheoryWithoutPhenomenon` (rather than a schema error). Payloads with a non-empty list are
   unaffected.
3. **EC byline.** The EC byline is **Lin Suwen / 林素问** (female, institutional
   diagnostician; provisional working name), separate from Yan Yan and from Kairos Vale (the
   DO Kernel byline). An earlier working note used "Kairos"; that is not the EC byline and
   must not be used. See `AUTHORS.md`.
4. **Forbidden-field vs schema.** `additionalProperties: false` rejects unknown payload
   fields before semantic checks run; `ForbiddenField` is therefore belt-and-braces (and is
   tested by calling the evidence module directly). The schema-invalid result carries
   `SchemaViolation` hard errors and the static gaps only.

### Migration notes

- None required for the initial public draft. If you are adapting the template, keep the
  level convention (root highest) and the f-step pinning above.
- `schemaVersion` is `"0.1"`; a payload with another value is a schema error.
- The template and all 18 fixtures are generated/derived from the same template; if you change
  the template shape, run `python ec_tests/fixtures/build_fixtures.py` and re-run the test suite.

### Known gaps at 0.1.0

24 static gaps (see `STATUS.md` and `references/ec/KEYWORDS.md`), including no Lean 4
formalization, no automatic extraction, no independent critic stage, and heuristic language
lint. No Lean module is shipped; the Lean core is a beta gap, not a stub.

## Unreleased

- Nothing yet.
