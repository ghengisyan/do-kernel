/-
  # ECKernel — Discourse Ontology (DO) verifier

  Self-contained Lean 4 kernel (Lean core + `Lean` only, no Mathlib) implementing the
  Discourse Ontology "1P contract" verifier described in the project notes:

  * 2x2 discourse quadrants: `1L` Immanent Law, `2L` Transcendent Ground,
    `1P` Survival Pattern, `2P` Mythopoetic Periphery.
  * Five kernel checks: `StrippedUnits`, `LawInflatedAs1P`, `UnmarkedBoxShift`,
    `UnfundedLiability`, `BrokenReference`.
  * Deterministic risk-density report with `f4_Then` / `f6_Now` routing.
  * Optional coordination layer (holons, contradictions and buyers of last resort,
    coordination promises and their redemption/default, De-Yi tests) with its own
    deterministic `coord` audit and `{kind, subject, detail}` findings.
  * Five-condition `SocialContract` validator (`Kernel Part 3.md`).
  * `f(0-7)` `HolonState` transition guards with machine-checked invariants.

  CLI (the full JSON contract is documented in `README.md`):

  ```
  lean --run ECKernel.lean audit <payload.json> [payload2.json ...]
  lean --run ECKernel.lean <payload.json>
  lean --run ECKernel.lean contract <contract.json>
  lean --run ECKernel.lean coord <payload.json>
  ```
-/

import Lean

open Lean

namespace ECKernel

/-! ## 0. Ordered JSON output

`Lean.Json` objects are backed by a sorted map in this Lean version, so `Json.pretty`
does not preserve the documented field order.  `OJson` is a tiny ordered JSON AST used
for CLI output.  `ojsonToJson` lowers it to a standard `Lean.Json` value for callers
that want to consume the report programmatically. -/

inductive OJson where
  | str (s : String)
  | nat (n : Nat)
  | bool (b : Bool)
  | arr (xs : List OJson)
  | obj (fields : List (String × OJson))
  deriving Repr

/-- `n` spaces, used for 2-space indentation. -/
def spaces : Nat → String
  | 0 => ""
  | n + 1 => " " ++ spaces n

/-- Pretty-print an ordered JSON value with 2-space indentation. -/
partial def renderOJson (indent : Nat) : OJson → String
  | .str s => Json.renderString s
  | .nat n => toString n
  | .bool b => if b then "true" else "false"
  | .arr xs =>
      if xs.isEmpty then "[]"
      else
        let pad := spaces (indent + 2)
        "[\n" ++
          String.intercalate ",\n"
            (xs.map (fun x => pad ++ renderOJson (indent + 2) x)) ++
          "\n" ++ spaces indent ++ "]"
  | .obj fields =>
      if fields.isEmpty then "{}"
      else
        let pad := spaces (indent + 2)
        "{\n" ++
          String.intercalate ",\n"
            (fields.map (fun (k, v) =>
              pad ++ Json.renderString k ++ ": " ++ renderOJson (indent + 2) v)) ++
          "\n" ++ spaces indent ++ "}"

/-- Render an ordered JSON value at top level. -/
def OJson.render (j : OJson) : String :=
  renderOJson 0 j

/-- Lower an ordered JSON value to a standard `Lean.Json` value. -/
partial def ojsonToJson : OJson → Json
  | .str s => Json.str s
  | .nat n => toJson n
  | .bool b => Json.bool b
  | .arr xs => Json.arr (xs.map ojsonToJson).toArray
  | .obj fields => Json.mkObj (fields.map (fun (k, v) => (k, ojsonToJson v)))

/-! ## 1. Discourse Ontology types -/

/-- Question A (Ontological Split): is there a hidden ground behind observable reality?
`OneWorld` = no; `TwoWorlds` = yes. -/
inductive WorldSplit where
  | OneWorld
  | TwoWorlds
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Question B (Epistemic Posture): does the text claim closed universal necessity
(`Law`) or revisable, confidence-graded patterns (`Pattern`)? -/
inductive EpistemicPosture where
  | Law
  | Pattern
  deriving DecidableEq, Repr, FromJson, ToJson

/-- A discursive quadrant = ontological split x epistemic posture. -/
structure Quadrant where
  world : WorldSplit
  posture : EpistemicPosture
  deriving DecidableEq, Repr

def Q1L : Quadrant := ⟨.OneWorld, .Law⟩      -- Immanent Law
def Q2L : Quadrant := ⟨.TwoWorlds, .Law⟩     -- Transcendent Ground
def Q1P : Quadrant := ⟨.OneWorld, .Pattern⟩  -- Survival Pattern
def Q2P : Quadrant := ⟨.TwoWorlds, .Pattern⟩ -- Mythopoetic Periphery

/-- Compact machine-readable quadrant code (`1L`, `2L`, `1P`, `2P`). -/
def boxCode (q : Quadrant) : String :=
  match q.world, q.posture with
  | .OneWorld, .Law => "1L"
  | .TwoWorlds, .Law => "2L"
  | .OneWorld, .Pattern => "1P"
  | .TwoWorlds, .Pattern => "2P"

/-- Human-readable quadrant label. -/
def boxLabel (q : Quadrant) : String :=
  match q.world, q.posture with
  | .OneWorld, .Law => "1L (Immanent Law)"
  | .TwoWorlds, .Law => "2L (Transcendent Ground)"
  | .OneWorld, .Pattern => "1P (Survival Pattern)"
  | .TwoWorlds, .Pattern => "2P (Mythopoetic Periphery)"

/-- Recover the human-readable label from a compact quadrant code. -/
def boxLabelFromCode : String → String
  | "1L" => boxLabel Q1L
  | "2L" => boxLabel Q2L
  | "1P" => boxLabel Q1P
  | "2P" => boxLabel Q2P
  | other => other

/-- A claim extracted from a text, tagged with its quadrant, a confidence value and
the concrete practice units ("what counts as one") that give it grip. -/
structure Claim where
  id : String
  actor : String
  text : String
  world : WorldSplit
  posture : EpistemicPosture
  confidence : Nat
  units : List String
  deriving DecidableEq, Repr, FromJson, ToJson

/-- The quadrant of a claim. -/
def claimQuadrant (c : Claim) : Quadrant :=
  ⟨c.world, c.posture⟩

/-- An inference jump between two claims.  `isExplicitWeave = true` means the text
explicitly declares the cross-quadrant translation (会通) instead of smuggling it. -/
structure InferenceStep where
  premiseId : String
  conclusionId : String
  connective : String
  isExplicitWeave : Bool
  deriving DecidableEq, Repr, FromJson, ToJson

/-- A welfare position: who is promised what, how capital/risk actually flows, who
captures the upside and who absorbs the loss. -/
structure WelfarePosition where
  positionName : String
  declaredPromise : String
  actual1PMechanism : String
  upsideCapturer : String
  lossAbsorber : String
  hasFundedUnderwriter : Bool
  deriving DecidableEq, Repr, FromJson, ToJson

/-! ### 1.1 Coordination layer types (optional `coordination` object)

The coordination layer is specified in `references/COORDINATION_SCHEMA.md`.  All fields
are required once the optional `coordination` object is present; optional relationships
use `""` (never a missing key).  `Unknown` is a first-class resolution, promise status,
and test/performance outcome and is never treated as `Fail`. -/

/-- How a buyer of last resort resolved a contradiction. -/
inductive Resolution where
  | Resolved
  | Unresolved
  | Deferred
  | Unknown
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Redemption status of a coordination promise. -/
inductive PromiseStatus where
  | Redeemed
  | Partial
  | Defaulted
  | Issued
  | Unknown
  deriving DecidableEq, Repr, FromJson, ToJson

/-- The kind of a De-Yi test.  The first three are core and required in every assessment;
`Subsidiarity` is optional. -/
inductive DeYiTestKind where
  | FunctionalSubstitution
  | UpwardAccountability
  | Nesting
  | Subsidiarity
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Outcome shared by De-Yi tests and buyer-of-last-resort performance. -/
inductive TestOutcome where
  | Pass
  | Partial
  | Fail
  | Unknown
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Failure modes that must be consistent with the De-Yi test outcomes. -/
inductive FailureMode where
  | FunctionalDrift
  | AccountabilityDecoupling
  | NestingInversion
  | Calcification
  deriving DecidableEq, Repr, FromJson, ToJson

/-- One holon in the (asserted, non-fixed) holarchy. -/
structure Holon where
  id : String
  name : String
  kind : String
  coordinationFunction : String
  constituents : List String
  basis : String
  evidenceRefs : List String
  deriving DecidableEq, Repr, FromJson, ToJson

/-- A contradiction between claims and the buyer of last resort that closes it. -/
structure Contradiction where
  id : String
  description : String
  claimIds : List String
  levelHolonId : String
  buyerOfLastResortHolonId : String
  resolution : Resolution
  resolutionBasis : String
  buyerPerformance : TestOutcome
  selfAuditMechanism : String
  evidenceRefs : List String
  deriving DecidableEq, Repr, FromJson, ToJson

/-- One entry in the coordination promise/redemption ledger. -/
structure CoordinationPromise where
  id : String
  issuerHolonId : String
  beneficiaryHolonId : String
  promise : String
  unit : String
  horizon : String
  redemptionCondition : String
  basis : String
  status : PromiseStatus
  shortfall : String
  outcomeBasis : String
  residualBearerHolonId : String
  buyerOfLastResortHolonId : String
  evidenceRefs : List String
  deriving DecidableEq, Repr, FromJson, ToJson

/-- One De-Yi test outcome for a holon. -/
structure DeYiTest where
  kind : DeYiTestKind
  outcome : TestOutcome
  basis : String
  counterfactual : String
  indicators : List String
  evidenceRefs : List String
  deriving DecidableEq, Repr, FromJson, ToJson

/-- The De-Yi assessment for one holon: tests, failure modes, and free-text notes. -/
structure DeYiAssessment where
  holonId : String
  tests : List DeYiTest
  failureModes : List FailureMode
  notes : String
  deriving DecidableEq, Repr, FromJson, ToJson

/-- The optional coordination layer of an `AuditPayload`. -/
structure CoordinationData where
  asOf : String
  holons : List Holon
  contradictions : List Contradiction
  promises : List CoordinationPromise
  deyi : List DeYiAssessment
  deriving DecidableEq, Repr, FromJson, ToJson

/-- The full extraction payload handed to the kernel by the compiler front-end. -/
structure AuditPayload where
  topic : String
  claims : List Claim
  steps : List InferenceStep
  positions : List WelfarePosition
  coordination : Option CoordinationData := none
  deriving DecidableEq, Repr, FromJson, ToJson

/-! ## 2. Kernel violations and their JSON shape -/

/-- Every diagnostic the kernel can emit.  Each constructor carries the kind-specific
fields documented in `README.md`. -/
inductive KernelViolation where
  /-- A claim has no units or at least one blank unit. -/
  | StrippedUnits (claimId actor reason detail : String)
  /-- A `1P` claim is inflated to closed necessity (`confidence >= 100`). -/
  | LawInflatedAs1P (claimId actor : String) (confidence : Nat)
  /-- An unmarked inference step crosses quadrants (smuggling). -/
  | UnmarkedBoxShift (stepIndex : Nat) (premiseId conclusionId fromBox toBox connective : String)
  /-- A welfare position pushes losses onto a party without a funded underwriter,
  has an unnamed party, or separates upside capture from loss absorption. -/
  | UnfundedLiability (positionName upsideCapturer lossAbsorber : String)
      (hasFundedUnderwriter : Bool) (reasons : List String)
  /-- An inference step references a claim id that does not exist. -/
  | BrokenReference (stepIndex : Nat) (field missingId : String)
      (premiseId conclusionId : String)
  deriving DecidableEq, Repr

/-- The stable `"kind"` string of a violation. -/
def violationKind : KernelViolation → String
  | .StrippedUnits .. => "StrippedUnits"
  | .LawInflatedAs1P .. => "LawInflatedAs1P"
  | .UnmarkedBoxShift .. => "UnmarkedBoxShift"
  | .UnfundedLiability .. => "UnfundedLiability"
  | .BrokenReference .. => "BrokenReference"

/-- Explicit JSON shape of a violation: `"kind"` plus kind-specific fields. -/
def violationToOJson : KernelViolation → OJson
  | .StrippedUnits claimId actor reason detail =>
      .obj [
        ("kind", .str "StrippedUnits"),
        ("claimId", .str claimId),
        ("actor", .str actor),
        ("reason", .str reason),
        ("detail", .str detail)
      ]
  | .LawInflatedAs1P claimId actor confidence =>
      .obj [
        ("kind", .str "LawInflatedAs1P"),
        ("claimId", .str claimId),
        ("actor", .str actor),
        ("confidence", .nat confidence)
      ]
  | .UnmarkedBoxShift stepIndex premiseId conclusionId fromBox toBox connective =>
      .obj [
        ("kind", .str "UnmarkedBoxShift"),
        ("stepIndex", .nat stepIndex),
        ("premiseId", .str premiseId),
        ("conclusionId", .str conclusionId),
        ("fromBox", .str fromBox),
        ("toBox", .str toBox),
        ("fromLabel", .str (boxLabelFromCode fromBox)),
        ("toLabel", .str (boxLabelFromCode toBox)),
        ("connective", .str connective)
      ]
  | .UnfundedLiability positionName upsideCapturer lossAbsorber hasFunded reasons =>
      .obj [
        ("kind", .str "UnfundedLiability"),
        ("positionName", .str positionName),
        ("upsideCapturer", .str upsideCapturer),
        ("lossAbsorber", .str lossAbsorber),
        ("hasFundedUnderwriter", .bool hasFunded),
        ("reasons", .arr (reasons.map OJson.str))
      ]
  | .BrokenReference stepIndex field missingId premiseId conclusionId =>
      .obj [
        ("kind", .str "BrokenReference"),
        ("stepIndex", .nat stepIndex),
        ("field", .str field),
        ("missingId", .str missingId),
        ("premiseId", .str premiseId),
        ("conclusionId", .str conclusionId)
      ]

instance : ToJson KernelViolation :=
  ⟨fun v => ojsonToJson (violationToOJson v)⟩

/-! ## 3. Kernel checks -/

/-- `true` for the empty string and for strings consisting only of whitespace. -/
def isBlank (s : String) : Bool :=
  s.toList.all Char.isWhitespace

/-! ### 3.1 Claim checks: StrippedUnits and LawInflatedAs1P -/

/-- Classify a claim's unit problem, if any: `none` (gripped), `some ("noUnits", _)`,
or `some ("blankUnit", _)` with the index of the first blank unit. -/
def strippedUnitsInfo (c : Claim) : Option (String × String) :=
  if c.units.isEmpty then
    some ("noUnits", "claim declares no units")
  else
    match c.units.findIdx? isBlank with
    | some k => some ("blankUnit", s!"unit at index {k} is blank")
    | none => none

/-- Check 2 in the notes: a claim with no units or a blank unit has been stripped of
its concrete practice boundary. -/
def isStripped (c : Claim) : Bool :=
  (strippedUnitsInfo c).isSome

/-- A `1P` claim (OneWorld + Pattern) that claims `confidence >= 100` is inflating a
revisable survival pattern into closed necessity. -/
def isLawInflated (c : Claim) : Bool :=
  c.world == .OneWorld && c.posture == .Pattern && c.confidence >= 100

/-- Claim-level violations, in input claim order.  For a single claim,
`StrippedUnits` is emitted before `LawInflatedAs1P` when both apply. -/
def checkClaims (claims : List Claim) : List KernelViolation :=
  claims.foldl (fun acc c =>
    let acc :=
      match strippedUnitsInfo c with
      | some (reason, detail) => acc ++ [.StrippedUnits c.id c.actor reason detail]
      | none => acc
    if isLawInflated c then
      acc ++ [.LawInflatedAs1P c.id c.actor c.confidence]
    else
      acc) []

/-! ### 3.2 Step checks: BrokenReference and UnmarkedBoxShift -/

def findClaim (claims : List Claim) (cid : String) : Option Claim :=
  claims.find? (fun c => c.id == cid)

/-- Dangling references of one step: one `BrokenReference` per missing premise id or
conclusion id (in that order), with the step index and the missing id. -/
def brokenReferences (claims : List Claim) (stepIndex : Nat) (s : InferenceStep) :
    List KernelViolation :=
  let premiseMissing :=
    match findClaim claims s.premiseId with
    | none => [.BrokenReference stepIndex "premiseId" s.premiseId s.premiseId s.conclusionId]
    | some _ => []
  let conclusionMissing :=
    match findClaim claims s.conclusionId with
    | none => [.BrokenReference stepIndex "conclusionId" s.conclusionId s.premiseId s.conclusionId]
    | some _ => []
  premiseMissing ++ conclusionMissing

/-- Box-shift check for a step whose premise and conclusion claims both resolve.
An unmarked step (no explicit weave) whose endpoints sit in different quadrants is an
`UnmarkedBoxShift`; explicit weaves (会通) are exempt. -/
def auditResolvedStep (stepIndex : Nat) (s : InferenceStep) (premise conclusion : Claim) :
    List KernelViolation :=
  if s.isExplicitWeave then []
  else if claimQuadrant premise == claimQuadrant conclusion then []
  else
    [.UnmarkedBoxShift stepIndex premise.id conclusion.id
      (boxCode (claimQuadrant premise)) (boxCode (claimQuadrant conclusion)) s.connective]

/-- Step-level violations, in input step order.  For each step, dangling references are
reported first; the box-shift check only runs when both endpoints resolve. -/
def checkSteps (claims : List Claim) (steps : List InferenceStep) : List KernelViolation :=
  let rec go (idx : Nat) : List InferenceStep → List KernelViolation
    | [] => []
    | s :: rest =>
        let broken := brokenReferences claims idx s
        let shift :=
          match findClaim claims s.premiseId, findClaim claims s.conclusionId with
          | some p, some c => auditResolvedStep idx s p c
          | _, _ => []
        broken ++ shift ++ go (idx + 1) rest
  go 0 steps

/-! ### 3.3 Welfare checks: UnfundedLiability -/

/-- The reasons a welfare position fails the buyer-of-last-resort check, in fixed order:
`emptyUpsideCapturer`, `emptyLossAbsorber`, `unfundedUnderwriter`, `capturerNotAbsorber`. -/
def unfundedReasons (p : WelfarePosition) : List String :=
  (if isBlank p.upsideCapturer then ["emptyUpsideCapturer"] else []) ++
  (if isBlank p.lossAbsorber then ["emptyLossAbsorber"] else []) ++
  (if !p.hasFundedUnderwriter then ["unfundedUnderwriter"] else []) ++
  (if p.upsideCapturer != p.lossAbsorber then ["capturerNotAbsorber"] else [])

/-- One `UnfundedLiability` per failing position, in input position order.  The
position is counted once even when several reasons fire. -/
def checkWelfare (positions : List WelfarePosition) : List KernelViolation :=
  positions.foldl (fun acc p =>
    let reasons := unfundedReasons p
    if reasons.isEmpty then acc
    else acc ++ [.UnfundedLiability p.positionName p.upsideCapturer p.lossAbsorber
      p.hasFundedUnderwriter reasons]) []

/-! ## 4. The f(0-7) coordination state machine

`f4_Then` (resolved action plan) is guarded: it cannot be reached without a populated
`whyStake` (`f2_Why`), and an unresolved contradiction (`f5_What`) forces escalation to
`f6_Now` (axis generation) instead of blind execution. -/

inductive FMode where
  | f0_Halt
  | f1_Do
  | f2_Why
  | f3_If
  | f4_Then
  | f5_What
  | f6_Now
  | f7_Update
  deriving DecidableEq, Repr

/-- The stable string name of a mode (`"f4_Then"`, `"f6_Now"`, ...). -/
def fModeName : FMode → String
  | .f0_Halt => "f0_Halt"
  | .f1_Do => "f1_Do"
  | .f2_Why => "f2_Why"
  | .f3_If => "f3_If"
  | .f4_Then => "f4_Then"
  | .f5_What => "f5_What"
  | .f6_Now => "f6_Now"
  | .f7_Update => "f7_Update"

/-- A contradiction discovered during execution, and who absorbs its cost.  (The rich
coordination-layer `Contradiction` is defined in section 1.1; this is the minimal state
machine record used by the f(0-7) guards.) -/
structure ExecutionContradiction where
  description : String
  buyerOfLastResort : Option String
  deriving DecidableEq, Repr

/-- Holon state for the f(0-7) loop. -/
structure HolonState where
  mode : FMode
  activeUnits : List String
  whyStake : Option String
  contradiction : Option ExecutionContradiction
  deriving DecidableEq, Repr

/-- Transition guard: prevents acting (`f4_Then`) without a why (`f2_Why`), and routes
contradictions (`f5_What`) to `f6_Now` (axis generation). -/
def nextState (s : HolonState) (proposed : FMode) : HolonState :=
  match proposed with
  | .f4_Then =>
      match s.whyStake, s.contradiction with
      | none, _ => { s with mode := .f2_Why }       -- block blind action; force f2 discovery
      | _, some _ => { s with mode := .f6_Now }     -- unresolved contradiction; force axis generation
      | some _, none => { s with mode := .f4_Then }
  | .f5_What =>
      match s.contradiction with
      | some _ => { s with mode := .f6_Now }        -- contradiction detected -> escalate to f6
      | none => { s with mode := .f5_What }
  | _ => { s with mode := proposed }

/-- Theorem 1 (Kernel Sample Code): the kernel never permits `f4_Then` (action) when
`f2_Why` (`whyStake`) is missing. -/
theorem no_action_without_why (s : HolonState) (hNoWhy : s.whyStake = none) :
    (nextState s .f4_Then).mode ≠ .f4_Then := by
  simp [nextState, hNoWhy]

/-- Theorem 2 (Kernel Sample Code): an active contradiction (勿) forces escalation to
`f6_Now` instead of blind execution. -/
theorem contradiction_forces_axis_generation (s : HolonState) (w : String)
    (k : ExecutionContradiction) (hWhy : s.whyStake = some w) (hContra : s.contradiction = some k) :
    (nextState s .f4_Then).mode = .f6_Now := by
  simp [nextState, hWhy, hContra]

/-- Theorem 3 (Kernel Sample Code): any unmarked jump from `1P` (survival pattern) to
`2L` (transcendent destiny) is caught as an `UnmarkedBoxShift` by the step auditor. -/
theorem catch_pattern_to_destiny_smuggling (p c : Claim) (s : InferenceStep)
    (hpQ : claimQuadrant p = Q1P) (hcQ : claimQuadrant c = Q2L)
    (hWeave : s.isExplicitWeave = false) :
    auditResolvedStep 0 s p c =
      [.UnmarkedBoxShift 0 p.id c.id "1P" "2L" s.connective] := by
  simp [auditResolvedStep, hWeave, hpQ, hcQ, Q1P, Q2L, boxCode]

/-- A cross-quadrant step that declares itself an explicit weave (会通) is not flagged. -/
theorem explicit_weave_is_exempt (p c : Claim) (s : InferenceStep)
    (hWeave : s.isExplicitWeave = true) :
    auditResolvedStep 0 s p c = [] := by
  simp [auditResolvedStep, hWeave]

/-- A contradiction present while scanning vulnerability (`f5_What`) also escalates to
`f6_Now`. -/
theorem f5_contradiction_forces_f6 (s : HolonState) (k : ExecutionContradiction)
    (hContra : s.contradiction = some k) :
    (nextState s .f5_What).mode = .f6_Now := by
  simp [nextState, hContra]

/-! ## 5. Deterministic report and routing -/

/-- Routing decision: a payload with no violations is approved for coordinated action
(`f4_Then`); any violation halts it for axis and underwriter work (`f6_Now`). -/
def routeMode : List KernelViolation → FMode
  | [] => .f4_Then
  | _ :: _ => .f6_Now

/-- Weighted risk density:
`unfunded*3 + boxShift*2 + stripped + lawInflated + brokenReference`. -/
def riskScoreOf (unfunded boxShift stripped lawInflated brokenReference : Nat) : Nat :=
  unfunded * 3 + boxShift * 2 + stripped + lawInflated + brokenReference

/-- Count violations of a given `kind` in a violation list. -/
def countKind (kind : String) : List KernelViolation → Nat
  | [] => 0
  | v :: vs => (if violationKind v == kind then 1 else 0) + countKind kind vs

/-- The verified audit report.  All fields are explicit; `toJson` uses the documented
shape (`reportToOJson`) rather than a derived structure encoding. -/
structure AuditReport where
  topic : String
  routedMode : FMode
  violations : List KernelViolation
  validClaims : Nat
  totalClaims : Nat
  unfundedCount : Nat
  boxShiftCount : Nat
  strippedCount : Nat
  lawInflatedCount : Nat
  brokenReferenceCount : Nat
  riskScore : Nat
  deriving DecidableEq, Repr

/-- Audit a payload: run all five checks, compute counts, valid claims and risk score,
and route the result.  Violation order: claims (input order) ++ steps (input order) ++
positions (input order). -/
def auditPayload (payload : AuditPayload) : AuditReport :=
  let vClaims := checkClaims payload.claims
  let vSteps := checkSteps payload.claims payload.steps
  let vWelfare := checkWelfare payload.positions
  let violations := vClaims ++ vSteps ++ vWelfare
  let unfundedCount := countKind "UnfundedLiability" violations
  let boxShiftCount := countKind "UnmarkedBoxShift" violations
  let strippedCount := countKind "StrippedUnits" violations
  let lawInflatedCount := countKind "LawInflatedAs1P" violations
  let brokenReferenceCount := countKind "BrokenReference" violations
  let totalClaims := payload.claims.length
  let validClaims :=
    (payload.claims.filter (fun c => !isStripped c && !isLawInflated c)).length
  { topic := payload.topic
    routedMode := routeMode violations
    violations := violations
    validClaims := validClaims
    totalClaims := totalClaims
    unfundedCount := unfundedCount
    boxShiftCount := boxShiftCount
    strippedCount := strippedCount
    lawInflatedCount := lawInflatedCount
    brokenReferenceCount := brokenReferenceCount
    riskScore := riskScoreOf unfundedCount boxShiftCount strippedCount lawInflatedCount
      brokenReferenceCount }

/-- Explicit report JSON shape, in the documented field order. -/
def reportToOJson (r : AuditReport) : OJson :=
  .obj [
    ("topic", .str r.topic),
    ("routedMode", .str (fModeName r.routedMode)),
    ("violations", .arr (r.violations.map violationToOJson)),
    ("validClaims", .nat r.validClaims),
    ("totalClaims", .nat r.totalClaims),
    ("unfundedCount", .nat r.unfundedCount),
    ("boxShiftCount", .nat r.boxShiftCount),
    ("strippedCount", .nat r.strippedCount),
    ("lawInflatedCount", .nat r.lawInflatedCount),
    ("brokenReferenceCount", .nat r.brokenReferenceCount),
    ("riskScore", .nat r.riskScore)
  ]

instance : ToJson AuditReport :=
  ⟨fun r => ojsonToJson (reportToOJson r)⟩

/-- A payload with no violations routes to `f4_Then`; any violation routes to `f6_Now`. -/
theorem routedMode_f4_iff_no_violations (payload : AuditPayload) :
    (auditPayload payload).routedMode = .f4_Then ↔
      (auditPayload payload).violations = [] := by
  unfold auditPayload routeMode
  dsimp only
  cases checkClaims payload.claims ++ checkSteps payload.claims payload.steps ++
    checkWelfare payload.positions <;>
    simp

/-- `routeMode` only ever returns `f4_Then` or `f6_Now`. -/
theorem routeMode_eq_f6_of_ne_f4 (vs : List KernelViolation)
    (h : routeMode vs ≠ .f4_Then) : routeMode vs = .f6_Now := by
  cases vs <;> simp [routeMode] at h ⊢

/-- A payload whose report has any violation routes to `f6_Now`. -/
theorem violation_forces_f6 (payload : AuditPayload)
    (h : (auditPayload payload).violations ≠ []) :
    (auditPayload payload).routedMode = .f6_Now := by
  apply routeMode_eq_f6_of_ne_f4
  intro hf
  exact h ((routedMode_f4_iff_no_violations payload).mp hf)

/-! ## 6. Coordination layer audit (`coord`)

The optional `coordination` object on an `AuditPayload` is audited by `checkCoordination`.
Every finding has the uniform shape `{kind, subject, detail}` (`CoordViolation`).  The
kernel emits no legitimacy score, no De score, no macro-organism health score, and no
monetary redemption rate, and it never treats `Unknown` as `Fail`. -/

/-! ### 6.1 Finding kinds and the violation shape -/

/-- Every kind of coordination finding the kernel can emit. -/
inductive CoordViolationKind where
  | blankCoordinationField
  | blankHolonField
  | duplicateHolonId
  | unknownHolonReference
  | holonCycle
  | blankContradictionField
  | duplicateContradictionId
  | insufficientContradictionClaims
  | unknownClaimReference
  | unassignedBuyerOfLastResort
  | unsupportedBuyerPerformance
  | blankPromiseField
  | duplicatePromiseId
  | unsupportedPromiseStatus
  | unassignedDefaultLoss
  | blankDeYiField
  | duplicateDeYiAssessment
  | incompleteDeYiAssessment
  | unsupportedDeYiVerdict
  | inconsistentFailureMode
  deriving DecidableEq, Repr

/-- The stable `"kind"` string of a coordination finding. -/
def coordViolationKindName : CoordViolationKind → String
  | .blankCoordinationField => "BlankCoordinationField"
  | .blankHolonField => "BlankHolonField"
  | .duplicateHolonId => "DuplicateHolonId"
  | .unknownHolonReference => "UnknownHolonReference"
  | .holonCycle => "HolonCycle"
  | .blankContradictionField => "BlankContradictionField"
  | .duplicateContradictionId => "DuplicateContradictionId"
  | .insufficientContradictionClaims => "InsufficientContradictionClaims"
  | .unknownClaimReference => "UnknownClaimReference"
  | .unassignedBuyerOfLastResort => "UnassignedBuyerOfLastResort"
  | .unsupportedBuyerPerformance => "UnsupportedBuyerPerformance"
  | .blankPromiseField => "BlankPromiseField"
  | .duplicatePromiseId => "DuplicatePromiseId"
  | .unsupportedPromiseStatus => "UnsupportedPromiseStatus"
  | .unassignedDefaultLoss => "UnassignedDefaultLoss"
  | .blankDeYiField => "BlankDeYiField"
  | .duplicateDeYiAssessment => "DuplicateDeYiAssessment"
  | .incompleteDeYiAssessment => "IncompleteDeYiAssessment"
  | .unsupportedDeYiVerdict => "UnsupportedDeYiVerdict"
  | .inconsistentFailureMode => "InconsistentFailureMode"

/-- A coordination finding: stable kind, the entity it concerns, and a readable detail. -/
structure CoordViolation where
  kind : CoordViolationKind
  subject : String
  detail : String
  deriving DecidableEq, Repr

/-- Explicit JSON shape of a coordination finding: `{kind, subject, detail}`. -/
def coordViolationToOJson (v : CoordViolation) : OJson :=
  .obj [
    ("kind", .str (coordViolationKindName v.kind)),
    ("subject", .str v.subject),
    ("detail", .str v.detail)
  ]

instance : ToJson CoordViolation :=
  ⟨fun v => ojsonToJson (coordViolationToOJson v)⟩

/-! ### 6.2 Enum names and list helpers -/

def resolutionName : Resolution → String
  | .Resolved => "Resolved"
  | .Unresolved => "Unresolved"
  | .Deferred => "Deferred"
  | .Unknown => "Unknown"

def promiseStatusName : PromiseStatus → String
  | .Redeemed => "Redeemed"
  | .Partial => "Partial"
  | .Defaulted => "Defaulted"
  | .Issued => "Issued"
  | .Unknown => "Unknown"

def deYiTestKindName : DeYiTestKind → String
  | .FunctionalSubstitution => "FunctionalSubstitution"
  | .UpwardAccountability => "UpwardAccountability"
  | .Nesting => "Nesting"
  | .Subsidiarity => "Subsidiarity"

def testOutcomeName : TestOutcome → String
  | .Pass => "Pass"
  | .Partial => "Partial"
  | .Fail => "Fail"
  | .Unknown => "Unknown"

def failureModeName : FailureMode → String
  | .FunctionalDrift => "FunctionalDrift"
  | .AccountabilityDecoupling => "AccountabilityDecoupling"
  | .NestingInversion => "NestingInversion"
  | .Calcification => "Calcification"

/-- Non-blank entries of a string list (used for evidence and indicator checks). -/
def nonBlankEntries (xs : List String) : List String :=
  xs.filter (fun s => !isBlank s)

/-- `true` when at least one entry is non-blank. -/
def hasEvidence (xs : List String) : Bool :=
  !(nonBlankEntries xs).isEmpty

/-- Join strings as an English list: `a`, `a and b`, `a, b and c`. -/
def joinWithAnd : List String → String
  | [] => ""
  | [x] => x
  | [x, y] => x ++ " and " ++ y
  | x :: rest => x ++ ", " ++ joinWithAnd rest

/-- Index a list with 0-based positions. -/
def indexedAux {α : Type} (i : Nat) : List α → List (Nat × α)
  | [] => []
  | x :: rest => (i, x) :: indexedAux (i + 1) rest

def indexed {α : Type} (xs : List α) : List (Nat × α) :=
  indexedAux 0 xs

/-- Resolve a holon id to the first declared holon with that id. -/
def findHolon (holons : List Holon) (hid : String) : Option Holon :=
  holons.find? (fun h => h.id == hid)

/-! ### 6.3 Holon checks: blank fields, unique ids, constituent refs, cycles -/

/-- One `UnknownHolonReference` per blank or unresolved constituent entry, in list order. -/
def constituentViolations (holons : List Holon) (subject : String) (h : Holon) :
    List CoordViolation :=
  (indexed h.constituents).filterMap (fun (k, c) =>
    if isBlank c then
      some ⟨.unknownHolonReference, subject, s!"constituents[{k}] is blank"⟩
    else if (findHolon holons c).isSome then
      none
    else
      some ⟨.unknownHolonReference, subject,
        s!"constituents[{k}] '{c}' does not resolve to a declared holon"⟩)

/-- Resolved constituent ids of `hid`; blank and dangling ids are ignored. -/
def resolvedConstituents (holons : List Holon) (hid : String) : List String :=
  match findHolon holons hid with
  | none => []
  | some h => h.constituents.filter (fun c => !isBlank c && (findHolon holons c).isSome)

/-- Search for a path from `start` back to `start` along constituent edges.  `path` is the
current path starting at `start`; the `Nat` argument is the remaining search depth. -/
partial def cycleFromAux (holons : List Holon) (start current : String)
    (path : List String) : Nat → Option (List String)
  | 0 => none
  | fuel + 1 =>
      (resolvedConstituents holons current).findSome? (fun c =>
        if c == start then
          some (path ++ [start])
        else if path.any (fun x => x == c) then
          none
        else
          cycleFromAux holons start c (path ++ [c]) fuel)

/-- A constituent cycle through `start`, as a path `[start, ..., start]`, or `none`. -/
def cycleFrom (holons : List Holon) (start : String) : Option (List String) :=
  cycleFromAux holons start start [start] (holons.length + 1)

/-- One `HolonCycle` per detected cycle, reported at the first holon in input order that is
on the cycle; `reported` suppresses repeat reports for the other members of the cycle. -/
def holonCycleViolations (holons : List Holon) (reported : List String) (h : Holon) :
    List CoordViolation × List String :=
  if isBlank h.id then ([], reported)
  else if reported.any (fun x => x == h.id) then ([], reported)
  else if h.constituents.any (fun c => c == h.id) then
    ([⟨.holonCycle, h.id,
        s!"self-constitution: '{h.id}' lists itself as a constituent"⟩],
      h.id :: reported)
  else
    match cycleFrom holons h.id with
    | none => ([], reported)
    | some cyc =>
        let members := cyc.take (cyc.length - 1)
        ([⟨.holonCycle, h.id, "cycle: " ++ String.intercalate " -> " cyc⟩],
          members ++ reported)

/-- Structural checks for the holon map, in input order.  Per holon: blank mandatory fields
(`id`, `name`, `kind`, `coordinationFunction`, `basis`), duplicate id, constituent
references, then cycle membership.  A holon id resolves to the first holon with that id. -/
def checkHolons (holons : List Holon) : List CoordViolation :=
  let rec go (idx : Nat) (seen : List String) (reported : List String) :
      List Holon → List CoordViolation
    | [] => []
    | h :: rest =>
        let subject := if isBlank h.id then s!"holons[{idx}]" else h.id
        let blankFields :=
          (if isBlank h.id then ["id"] else []) ++
          (if isBlank h.name then ["name"] else []) ++
          (if isBlank h.kind then ["kind"] else []) ++
          (if isBlank h.coordinationFunction then ["coordinationFunction"] else []) ++
          (if isBlank h.basis then ["basis"] else [])
        let blankVs := blankFields.map (fun f =>
          ⟨.blankHolonField, subject, s!"{f} is blank"⟩)
        let dupVs :=
          if !isBlank h.id && seen.any (fun s => s == h.id) then
            [⟨.duplicateHolonId, h.id,
              s!"holon id '{h.id}' is declared more than once"⟩]
          else []
        let refVs := constituentViolations holons subject h
        let (cycleVs, reported') := holonCycleViolations holons reported h
        let seen' := if isBlank h.id then seen else h.id :: seen
        blankVs ++ dupVs ++ refVs ++ cycleVs ++ go (idx + 1) seen' reported' rest
  go 0 [] [] holons

/-! ### 6.4 Contradiction checks: claims, level/buyer refs, resolution, buyer performance -/

def contradictionSubject (idx : Nat) (x : Contradiction) : String :=
  if isBlank x.id then s!"contradictions[{idx}]" else x.id

/-- One `UnknownHolonReference` when `ref` is non-blank and resolves to no declared holon. -/
def holonRefViolations (holons : List Holon) (subject fieldName ref : String) :
    List CoordViolation :=
  if isBlank ref then []
  else if (findHolon holons ref).isSome then []
  else
    [⟨.unknownHolonReference, subject,
      s!"{fieldName} '{ref}' does not resolve to a declared holon"⟩]

/-- `claimIds` must contain at least two entries and each must resolve to a core claim. -/
def contradictionClaimViolations (claims : List Claim) (subject : String)
    (x : Contradiction) : List CoordViolation :=
  let countVs :=
    if x.claimIds.length < 2 then
      [⟨.insufficientContradictionClaims, subject,
        s!"claimIds must name at least two core claims, got {x.claimIds.length}"⟩]
    else []
  let refVs :=
    (indexed x.claimIds).filterMap (fun (k, cid) =>
      if isBlank cid then
        some ⟨.unknownClaimReference, subject, s!"claimIds[{k}] is blank"⟩
      else if (findClaim claims cid).isSome then
        none
      else
        some ⟨.unknownClaimReference, subject,
          s!"claimIds[{k}] '{cid}' does not resolve to a core claim"⟩)
  countVs ++ refVs

/-- Structural checks for contradictions, in input order.  Per contradiction: blank mandatory
fields (`id`, `description`, `levelHolonId`, and `resolutionBasis` unless resolution is
`Unknown`), duplicate id, `claimIds` count and references, `levelHolonId` and buyer
references, unassigned buyer of last resort, and unsupported buyer performance. -/
def checkContradictions (claims : List Claim) (holons : List Holon)
    (xs : List Contradiction) : List CoordViolation :=
  let rec go (idx : Nat) (seen : List String) : List Contradiction → List CoordViolation
    | [] => []
    | x :: rest =>
        let subject := contradictionSubject idx x
        let blankVs :=
          (if isBlank x.id then
              [⟨.blankContradictionField, subject, "id is blank"⟩] else []) ++
          (if isBlank x.description then
              [⟨.blankContradictionField, subject, "description is blank"⟩] else []) ++
          (if isBlank x.levelHolonId then
              [⟨.blankContradictionField, subject, "levelHolonId is blank"⟩] else []) ++
          (if x.resolution != .Unknown && isBlank x.resolutionBasis then
              [⟨.blankContradictionField, subject,
                s!"resolutionBasis is required when resolution is {resolutionName x.resolution}"⟩]
            else [])
        let dupVs :=
          if !isBlank x.id && seen.any (fun s => s == x.id) then
            [⟨.duplicateContradictionId, x.id,
              s!"contradiction id '{x.id}' is declared more than once"⟩]
          else []
        let claimVs := contradictionClaimViolations claims subject x
        let refVs :=
          holonRefViolations holons subject "levelHolonId" x.levelHolonId ++
          holonRefViolations holons subject "buyerOfLastResortHolonId"
            x.buyerOfLastResortHolonId
        let unassignedVs :=
          if (x.resolution == .Resolved || x.resolution == .Unresolved) &&
              isBlank x.buyerOfLastResortHolonId then
            [⟨.unassignedBuyerOfLastResort, subject,
              s!"resolution is {resolutionName x.resolution} but buyerOfLastResortHolonId is blank"⟩]
          else []
        let perfVs :=
          if x.buyerPerformance != .Unknown && !hasEvidence x.evidenceRefs then
            [⟨.unsupportedBuyerPerformance, subject,
              s!"buyerPerformance is {testOutcomeName x.buyerPerformance} but evidenceRefs has no non-blank source id"⟩]
          else []
        let seen' := if isBlank x.id then seen else x.id :: seen
        blankVs ++ dupVs ++ claimVs ++ refVs ++ unassignedVs ++ perfVs ++
          go (idx + 1) seen' rest
  go 0 [] xs

/-! ### 6.5 Promise ledger checks -/

def promiseSubject (idx : Nat) (x : CoordinationPromise) : String :=
  if isBlank x.id then s!"promises[{idx}]" else x.id

/-- Status/evidence problem for a `Redeemed`/`Partial`/`Defaulted` promise: it needs both a
non-blank outcome basis and at least one non-blank evidence ref. -/
def promiseOutcomeProblem (x : CoordinationPromise) : Option String :=
  let missing :=
    (if isBlank x.outcomeBasis then ["a non-blank outcomeBasis"] else []) ++
    (if !hasEvidence x.evidenceRefs then ["at least one non-blank evidenceRef"] else [])
  if missing.isEmpty then none
  else some s!"status {promiseStatusName x.status} requires {joinWithAnd missing}"

/-- Status/evidence rule for a promise, if unsatisfied.  `Unknown` requires nothing;
`Issued` requires evidence but no outcome basis; `Redeemed`, `Partial`, and `Defaulted`
require both an outcome basis and evidence. -/
def promiseStatusProblem (x : CoordinationPromise) : Option String :=
  match x.status with
  | .Unknown => none
  | .Issued =>
      if hasEvidence x.evidenceRefs then none
      else some "status Issued requires at least one non-blank evidenceRef"
  | .Redeemed => promiseOutcomeProblem x
  | .Partial => promiseOutcomeProblem x
  | .Defaulted => promiseOutcomeProblem x

/-- Structural checks for the promise ledger, in input order.  Per promise: blank mandatory
terms (`id`, `issuerHolonId`, `beneficiaryHolonId`, `promise`, `unit`, `horizon`,
`redemptionCondition`, `basis`, and `shortfall` for `Partial`/`Defaulted`), duplicate id,
holon references, unsupported status, and unassigned default loss. -/
def checkPromises (holons : List Holon) (xs : List CoordinationPromise) :
    List CoordViolation :=
  let rec go (idx : Nat) (seen : List String) : List CoordinationPromise → List CoordViolation
    | [] => []
    | x :: rest =>
        let subject := promiseSubject idx x
        let blankFields :=
          (if isBlank x.id then ["id"] else []) ++
          (if isBlank x.issuerHolonId then ["issuerHolonId"] else []) ++
          (if isBlank x.beneficiaryHolonId then ["beneficiaryHolonId"] else []) ++
          (if isBlank x.promise then ["promise"] else []) ++
          (if isBlank x.unit then ["unit"] else []) ++
          (if isBlank x.horizon then ["horizon"] else []) ++
          (if isBlank x.redemptionCondition then ["redemptionCondition"] else []) ++
          (if isBlank x.basis then ["basis"] else [])
        let blankVs := blankFields.map (fun f =>
          ⟨.blankPromiseField, subject, s!"{f} is blank"⟩)
        let shortfallVs :=
          if (x.status == .Partial || x.status == .Defaulted) && isBlank x.shortfall then
            [⟨.blankPromiseField, subject,
              s!"shortfall is required when status is {promiseStatusName x.status}"⟩]
          else []
        let dupVs :=
          if !isBlank x.id && seen.any (fun s => s == x.id) then
            [⟨.duplicatePromiseId, x.id,
              s!"promise id '{x.id}' is declared more than once"⟩]
          else []
        let refVs :=
          holonRefViolations holons subject "issuerHolonId" x.issuerHolonId ++
          holonRefViolations holons subject "beneficiaryHolonId" x.beneficiaryHolonId ++
          holonRefViolations holons subject "residualBearerHolonId" x.residualBearerHolonId ++
          holonRefViolations holons subject "buyerOfLastResortHolonId"
            x.buyerOfLastResortHolonId
        let statusVs :=
          match promiseStatusProblem x with
          | none => []
          | some detail => [⟨.unsupportedPromiseStatus, subject, detail⟩]
        let unassignedVs :=
          if (x.status == .Partial || x.status == .Defaulted) &&
              isBlank x.residualBearerHolonId && isBlank x.buyerOfLastResortHolonId then
            [⟨.unassignedDefaultLoss, subject,
              s!"status {promiseStatusName x.status} names neither residualBearerHolonId nor buyerOfLastResortHolonId"⟩]
          else []
        let seen' := if isBlank x.id then seen else x.id :: seen
        blankVs ++ shortfallVs ++ dupVs ++ refVs ++ statusVs ++ unassignedVs ++
          go (idx + 1) seen' rest
  go 0 [] xs

/-! ### 6.6 De-Yi checks: core tests, verdict support, failure-mode consistency -/

def deYiSubject (idx : Nat) (a : DeYiAssessment) : String :=
  if isBlank a.holonId then s!"deyi[{idx}]" else a.holonId

/-- The core De-Yi test kinds that every assessment must contain. -/
def coreDeYiTestKinds : List DeYiTestKind :=
  [.FunctionalSubstitution, .UpwardAccountability, .Nesting]

/-- Core test kinds missing from `tests`, in canonical order. -/
def missingCoreDeYiTests (tests : List DeYiTest) : List DeYiTestKind :=
  coreDeYiTestKinds.filter (fun k => !(tests.any (fun t => t.kind == k)))

/-- Missing support requirements for one De-Yi test; empty for `Unknown` outcomes. -/
def deYiVerdictProblems (t : DeYiTest) : List String :=
  if t.outcome == .Unknown then []
  else
    (if isBlank t.basis then ["a non-blank basis"] else []) ++
    (if !hasEvidence t.indicators then ["at least one non-blank indicator"] else []) ++
    (if !hasEvidence t.evidenceRefs then ["at least one non-blank evidenceRef"] else []) ++
    (if t.kind == .FunctionalSubstitution && isBlank t.counterfactual then
        ["a non-blank counterfactual"] else [])

/-- One `UnsupportedDeYiVerdict` per non-`Unknown` test that lacks required support. -/
def deYiTestViolations (subject : String) (t : DeYiTest) : List CoordViolation :=
  let problems := deYiVerdictProblems t
  if problems.isEmpty then []
  else
    [⟨.unsupportedDeYiVerdict, subject ++ ":" ++ deYiTestKindName t.kind,
      s!"outcome {testOutcomeName t.outcome} requires " ++ joinWithAnd problems⟩]

/-- Outcome of the first test of `kind`, if present. -/
def deYiOutcomeOf (tests : List DeYiTest) (kind : DeYiTestKind) : Option TestOutcome :=
  (tests.find? (fun t => t.kind == kind)).map (fun t => t.outcome)

/-- The test kind that must be `Fail` or `Partial` for a listed failure mode to be grounded.
`Calcification` requires a `Subsidiarity` test with outcome `Fail` or `Partial`; the
schema's free-text "explicit absence of revision" is not a structured field, so the kernel
does not infer calcification from prose. -/
def failureModeTestKind : FailureMode → DeYiTestKind
  | .FunctionalDrift => .FunctionalSubstitution
  | .AccountabilityDecoupling => .UpwardAccountability
  | .NestingInversion => .Nesting
  | .Calcification => .Subsidiarity

/-- One `InconsistentFailureMode` per listed failure mode not grounded in a matching
`Fail`/`Partial` test outcome.  `Unknown` never grounds a failure mode. -/
def failureModeViolations (subject : String) (tests : List DeYiTest)
    (mode : FailureMode) : List CoordViolation :=
  let kind := failureModeTestKind mode
  let kindName := deYiTestKindName kind
  let modeName := failureModeName mode
  match deYiOutcomeOf tests kind with
  | none =>
      [⟨.inconsistentFailureMode, subject,
        s!"failure mode {modeName} requires a {kindName} test, but none is present"⟩]
  | some outcome =>
      if outcome == .Fail || outcome == .Partial then []
      else
        [⟨.inconsistentFailureMode, subject,
          s!"failure mode {modeName} requires {kindName} outcome Fail or Partial, got {testOutcomeName outcome}"⟩]

/-- Structural checks for De-Yi assessments, in input order.  Per assessment: blank holonId,
unknown holon reference, duplicate assessment for the same holon, missing core tests,
unsupported non-`Unknown` verdicts, and failure modes inconsistent with test outcomes. -/
def checkDeYi (holons : List Holon) (xs : List DeYiAssessment) : List CoordViolation :=
  let rec go (idx : Nat) (seen : List String) : List DeYiAssessment → List CoordViolation
    | [] => []
    | a :: rest =>
        let subject := deYiSubject idx a
        let blankVs :=
          if isBlank a.holonId then
            [⟨.blankDeYiField, subject, "holonId is blank"⟩]
          else []
        let refVs := holonRefViolations holons subject "holonId" a.holonId
        let dupVs :=
          if !isBlank a.holonId && seen.any (fun s => s == a.holonId) then
            [⟨.duplicateDeYiAssessment, a.holonId,
              s!"holon '{a.holonId}' has more than one De-Yi assessment"⟩]
          else []
        let incompleteVs :=
          let missing := missingCoreDeYiTests a.tests
          if missing.isEmpty then []
          else
            [⟨.incompleteDeYiAssessment, subject,
              "missing required core tests: " ++
                String.intercalate ", " (missing.map deYiTestKindName)⟩]
        let testVs := a.tests.flatMap (fun t => deYiTestViolations subject t)
        let modeVs := a.failureModes.flatMap (fun m => failureModeViolations subject a.tests m)
        let seen' := if isBlank a.holonId then seen else a.holonId :: seen
        blankVs ++ refVs ++ dupVs ++ incompleteVs ++ testVs ++ modeVs ++
          go (idx + 1) seen' rest
  go 0 [] xs

/-! ### 6.7 Coordination report and routing -/

/-- Run every coordination-layer check.  Order: coordination-level fields, holons,
contradictions, promises, De-Yi assessments (input order within each section). -/
def checkCoordination (claims : List Claim) (coord : CoordinationData) :
    List CoordViolation :=
  let asOfVs :=
    if isBlank coord.asOf then
      [⟨.blankCoordinationField, "coordination", "asOf is blank"⟩]
    else []
  asOfVs ++
    checkHolons coord.holons ++
    checkContradictions claims coord.holons coord.contradictions ++
    checkPromises coord.holons coord.promises ++
    checkDeYi coord.holons coord.deyi

/-- Coordination routing: no findings route to `f4_Then`; any finding routes to `f6_Now`. -/
def coordRouteMode : List CoordViolation → FMode
  | [] => .f4_Then
  | _ :: _ => .f6_Now

/-- Count coordination findings of a given kind. -/
def countCoordKind (kind : CoordViolationKind) : List CoordViolation → Nat
  | [] => 0
  | v :: vs => (if v.kind == kind then 1 else 0) + countCoordKind kind vs

/-- Number of De-Yi tests with outcome `Unknown` across all assessments. -/
def countUnknownDeYiTests (assessments : List DeYiAssessment) : Nat :=
  (assessments.map (fun a => (a.tests.filter (fun t => t.outcome == .Unknown)).length)).sum

/-- The verified coordination audit report.  All fields are explicit and ordered. -/
structure CoordReport where
  topic : String
  asOf : String
  routedMode : FMode
  violations : List CoordViolation
  holonCount : Nat
  contradictionCount : Nat
  promiseCount : Nat
  deyiCount : Nat
  unassignedBuyerCount : Nat
  unassignedDefaultCount : Nat
  unknownDeYiTestCount : Nat
  deriving DecidableEq, Repr

/-- Audit the optional coordination layer of a payload.  The report counts are raw ledger
sizes (`holonCount`, `contradictionCount`, `promiseCount`, `deyiCount` = number of De-Yi
assessments), the two unassigned counts count `UnassignedBuyerOfLastResort` and
`UnassignedDefaultLoss` findings, and `unknownDeYiTestCount` counts De-Yi tests whose
outcome is `Unknown` (which is not a failure). -/
def coordinationReport (payload : AuditPayload) (coord : CoordinationData) : CoordReport :=
  let violations := checkCoordination payload.claims coord
  { topic := payload.topic
    asOf := coord.asOf
    routedMode := coordRouteMode violations
    violations := violations
    holonCount := coord.holons.length
    contradictionCount := coord.contradictions.length
    promiseCount := coord.promises.length
    deyiCount := coord.deyi.length
    unassignedBuyerCount := countCoordKind .unassignedBuyerOfLastResort violations
    unassignedDefaultCount := countCoordKind .unassignedDefaultLoss violations
    unknownDeYiTestCount := countUnknownDeYiTests coord.deyi }

/-- Explicit coordination report JSON shape, in the documented field order. -/
def coordReportToOJson (r : CoordReport) : OJson :=
  .obj [
    ("topic", .str r.topic),
    ("asOf", .str r.asOf),
    ("routedMode", .str (fModeName r.routedMode)),
    ("violations", .arr (r.violations.map coordViolationToOJson)),
    ("holonCount", .nat r.holonCount),
    ("contradictionCount", .nat r.contradictionCount),
    ("promiseCount", .nat r.promiseCount),
    ("deyiCount", .nat r.deyiCount),
    ("unassignedBuyerCount", .nat r.unassignedBuyerCount),
    ("unassignedDefaultCount", .nat r.unassignedDefaultCount),
    ("unknownDeYiTestCount", .nat r.unknownDeYiTestCount)
  ]

instance : ToJson CoordReport :=
  ⟨fun r => ojsonToJson (coordReportToOJson r)⟩

/-- A coordination report with no findings routes to `f4_Then`; any finding routes to
`f6_Now`. -/
theorem coord_routedMode_f4_iff_no_violations (payload : AuditPayload)
    (coord : CoordinationData) :
    (coordinationReport payload coord).routedMode = .f4_Then ↔
      (coordinationReport payload coord).violations = [] := by
  simp only [coordinationReport, coordRouteMode]
  cases checkCoordination payload.claims coord <;> simp

/-! ## 7. Five-condition 1P SocialContract (`Kernel Part 3.md`) -/

/-- A concrete boundary: what counts as one, over what window, with explicit exclusions. -/
structure PracticeUnit where
  boundaryName : String
  timeHorizon : String
  exclusions : String
  deriving DecidableEq, Repr, FromJson, ToJson

/-- A specific failure mode of the <100% 1P bet and who underwrites it. -/
structure FailureBranch where
  scenario : String
  estimatedFailurePct : Nat
  upsideCapturer : String
  lossAbsorber : String
  enforceableMechanism : String
  isFunded : Bool
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Built-in f(5) -> f(7) self-correction loop and subsidiarity boundary. -/
structure RevisionTrigger where
  falsificationMetric : String
  sunsetWindow : String
  protectedLowerHolon : String
  deriving DecidableEq, Repr, FromJson, ToJson

/-- A 1P social contract: a bounded survival bet with a funded underwriter and a
built-in self-correction trigger. -/
structure SocialContract where
  title : String
  world : WorldSplit
  posture : EpistemicPosture
  statedConfidencePct : Nat
  bottleneckWhy : String
  units : List PracticeUnit
  failureBranches : List FailureBranch
  revision : RevisionTrigger
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Condition 1 — Epistemic Honesty (`1P` register lock): OneWorld, Pattern, and
confidence strictly between 0 and 100. -/
def cond1_EpistemicHonesty (sc : SocialContract) : Bool :=
  sc.world == .OneWorld &&
  sc.posture == .Pattern &&
  sc.statedConfidencePct > 0 &&
  sc.statedConfidencePct < 100

/-- Condition 2 — Concrete Boundaries: non-empty units, each with a boundary name and
a time horizon.  (Following the `Kernel Part 3.md` formalisation, `exclusions` is part
of the schema but is not tested by this condition.) -/
def cond2_BoundedUnits (sc : SocialContract) : Bool :=
  !sc.units.isEmpty &&
  sc.units.all (fun u => !u.boundaryName.isEmpty && !u.timeHorizon.isEmpty)

/-- Condition 3 — Named Bottleneck (`物` / `f2_Why`): the concrete coordination failure
must be stated. -/
def cond3_NamedBottleneck (sc : SocialContract) : Bool :=
  !isBlank sc.bottleneckWhy

/-- Condition 4 — Funded Underwriter: non-empty failure branches; each acknowledges
fallibility (`estimatedFailurePct > 0`), is funded, names an enforceable mechanism and
a loss absorber. -/
def cond4_FundedUnderwriter (sc : SocialContract) : Bool :=
  !sc.failureBranches.isEmpty &&
  sc.failureBranches.all (fun fb =>
    fb.estimatedFailurePct > 0 &&
    fb.isFunded &&
    !isBlank fb.enforceableMechanism &&
    !isBlank fb.lossAbsorber)

/-- Condition 5 — Subsidiarity & Sunset Trigger: a falsification metric, a sunset
window and a protected lower holon must all be stated. -/
def cond5_SubsidiarityAndUpdate (sc : SocialContract) : Bool :=
  !isBlank sc.revision.falsificationMetric &&
  !isBlank sc.revision.sunsetWindow &&
  !isBlank sc.revision.protectedLowerHolon

/-- Master gate: a contract passes iff all five conditions hold. -/
def isValid1PContract (sc : SocialContract) : Bool :=
  cond1_EpistemicHonesty sc &&
  cond2_BoundedUnits sc &&
  cond3_NamedBottleneck sc &&
  cond4_FundedUnderwriter sc &&
  cond5_SubsidiarityAndUpdate sc

/-- Why a contract was rejected. -/
inductive ContractRejection where
  | DishonestRegister       -- claimed 1L/2L necessity or 100% certainty
  | UnboundedUnits          -- missing units or time horizons (cond2)
  | MissingBottleneck       -- no concrete contradiction (物) -> empty ritual (礼)
  | UnfundedTailRisk        -- missing failure branches or unfunded loss absorber
  | MissingSunsetOrNesting  -- no f5->f7 falsification trigger or subsidiarity boundary
  deriving DecidableEq, Repr, FromJson, ToJson

/-- The stable string name of a rejection (`"DishonestRegister"`, ...). -/
def rejectionName : ContractRejection → String
  | .DishonestRegister => "DishonestRegister"
  | .UnboundedUnits => "UnboundedUnits"
  | .MissingBottleneck => "MissingBottleneck"
  | .UnfundedTailRisk => "UnfundedTailRisk"
  | .MissingSunsetOrNesting => "MissingSunsetOrNesting"

/-- Contract audit: one rejection per failing condition, in condition order. -/
def auditContract (sc : SocialContract) : List ContractRejection :=
  let r1 := if cond1_EpistemicHonesty sc then [] else [.DishonestRegister]
  let r2 := if cond2_BoundedUnits sc then [] else [.UnboundedUnits]
  let r3 := if cond3_NamedBottleneck sc then [] else [.MissingBottleneck]
  let r4 := if cond4_FundedUnderwriter sc then [] else [.UnfundedTailRisk]
  let r5 := if cond5_SubsidiarityAndUpdate sc then [] else [.MissingSunsetOrNesting]
  r1 ++ r2 ++ r3 ++ r4 ++ r5

/-- Theorem (Kernel Part 3): any contract satisfying `isValid1PContract` produces zero
rejections. -/
theorem valid_contract_passes_audit (sc : SocialContract)
    (hValid : isValid1PContract sc = true) :
    auditContract sc = [] := by
  unfold isValid1PContract at hValid
  simp only [Bool.and_eq_true] at hValid
  rcases hValid with ⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩
  simp [auditContract, h1, h2, h3, h4, h5]

/-- Converse: a contract with zero rejections is valid, so CLI `valid` and
`rejections` can never disagree. -/
theorem audit_nil_iff_valid (sc : SocialContract) :
    auditContract sc = [] ↔ isValid1PContract sc = true := by
  unfold isValid1PContract auditContract
  cases h1 : cond1_EpistemicHonesty sc <;>
  cases h2 : cond2_BoundedUnits sc <;>
  cases h3 : cond3_NamedBottleneck sc <;>
  cases h4 : cond4_FundedUnderwriter sc <;>
  cases h5 : cond5_SubsidiarityAndUpdate sc <;>
  simp

/-- Contract CLI output: `{title, valid, rejections}`. -/
def contractToOJson (sc : SocialContract) : OJson :=
  .obj [
    ("title", .str sc.title),
    ("valid", .bool (isValid1PContract sc)),
    ("rejections", .arr ((auditContract sc).map (fun r => .str (rejectionName r))))
  ]

/-! ## 8. CLI -/

def usageText : String :=
  "Usage:\n" ++
  "  lean --run ECKernel.lean audit <payload.json> [payload2.json ...]\n" ++
  "  lean --run ECKernel.lean <payload.json>\n" ++
  "  lean --run ECKernel.lean contract <contract.json>\n" ++
  "  lean --run ECKernel.lean coord <payload.json>"

/-- Read and audit one payload file.  Read, parse and schema errors are returned as
`Except.error` so the CLI can report the offending path and exit non-zero. -/
def auditFile (path : String) : IO (Except String AuditReport) := do
  try
    let raw ← IO.FS.readFile path
    match Json.parse raw with
    | .error err => pure (.error s!"{path}: JSON parse error: {err}")
    | .ok json =>
        match fromJson? (α := AuditPayload) json with
        | .error err => pure (.error s!"{path}: payload schema mismatch: {err}")
        | .ok payload => pure (.ok (auditPayload payload))
  catch e =>
    pure (.error s!"{path}: cannot read file: {e}")

/-- Read and parse one social contract file. -/
def loadContract (path : String) : IO (Except String SocialContract) := do
  try
    let raw ← IO.FS.readFile path
    match Json.parse raw with
    | .error err => pure (.error s!"{path}: JSON parse error: {err}")
    | .ok json =>
        match fromJson? (α := SocialContract) json with
        | .error err => pure (.error s!"{path}: contract schema mismatch: {err}")
        | .ok sc => pure (.ok sc)
  catch e =>
    pure (.error s!"{path}: cannot read file: {e}")

/-- Read and audit the coordination layer of one payload file.  Read, parse, schema and
missing-coordination errors are returned as `Except.error` so the CLI can report the
offending path and exit non-zero. -/
def coordFile (path : String) : IO (Except String CoordReport) := do
  try
    let raw ← IO.FS.readFile path
    match Json.parse raw with
    | .error err => pure (.error s!"{path}: JSON parse error: {err}")
    | .ok json =>
        match fromJson? (α := AuditPayload) json with
        | .error err => pure (.error s!"{path}: payload schema mismatch: {err}")
        | .ok payload =>
            match payload.coordination with
            | none => pure (.error s!"{path}: payload has no coordination section")
            | some coord => pure (.ok (coordinationReport payload coord))
  catch e =>
    pure (.error s!"{path}: cannot read file: {e}")

/-- CLI entry point.  Returns normally on success; on any usage, read, parse or schema
error it prints a message to stderr and exits with code 1. -/
def runCli (args : List String) : IO Unit := do
  match args with
  | "audit" :: paths =>
      if paths.isEmpty then
        IO.eprintln usageText
        IO.Process.exit 1
      else
        let results ← paths.mapM auditFile
        match results.filterMap (fun r => match r with | .error msg => some msg | .ok _ => none) with
        | msg :: _ =>
            IO.eprintln msg
            IO.Process.exit 1
        | [] =>
            let reports := results.filterMap (fun r => match r with
              | .ok report => some report
              | .error _ => none)
            IO.println (OJson.render (.arr (reports.map reportToOJson)))
  | ["contract"] =>
      IO.eprintln usageText
      IO.Process.exit 1
  | ["contract", path] =>
      match ← loadContract path with
      | .error msg =>
          IO.eprintln msg
          IO.Process.exit 1
      | .ok sc => IO.println (OJson.render (contractToOJson sc))
  | ["coord"] =>
      IO.eprintln usageText
      IO.Process.exit 1
  | ["coord", path] =>
      match ← coordFile path with
      | .error msg =>
          IO.eprintln msg
          IO.Process.exit 1
      | .ok report => IO.println (OJson.render (coordReportToOJson report))
  | [path] =>
      match ← auditFile path with
      | .error msg =>
          IO.eprintln msg
          IO.Process.exit 1
      | .ok report => IO.println (OJson.render (reportToOJson report))
  | _ =>
      IO.eprintln usageText
      IO.Process.exit 1

end ECKernel

/-- `lean --run ECKernel.lean ...` entry point. -/
def main (args : List String) : IO Unit :=
  ECKernel.runCli args
