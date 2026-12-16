/-
  # ECKernel — Discourse Ontology (DO) verifier

  Self-contained Lean 4 kernel (Lean core + `Lean` only, no Mathlib) implementing the
  Discourse Ontology "1P contract" verifier described in the project notes:

  * 2x2 discourse quadrants: `1L` Immanent Law, `2L` Transcendent Ground,
    `1P` Survival Pattern, `2P` Mythopoetic Periphery.
  * Five kernel checks: `StrippedUnits`, `LawInflatedAs1P`, `UnmarkedBoxShift`,
    `UnfundedLiability`, `BrokenReference`.
  * Deterministic risk-density report with `f4_Then` / `f6_Now` routing.
  * Five-condition `SocialContract` validator (`Kernel Part 3.md`).
  * `f(0-7)` `HolonState` transition guards with machine-checked invariants.

  CLI (the full JSON contract is documented in `README.md`):

  ```
  lean --run ECKernel.lean audit <payload.json> [payload2.json ...]
  lean --run ECKernel.lean <payload.json>
  lean --run ECKernel.lean contract <contract.json>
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

/-- The full extraction payload handed to the kernel by the compiler front-end. -/
structure AuditPayload where
  topic : String
  claims : List Claim
  steps : List InferenceStep
  positions : List WelfarePosition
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

/-- A contradiction discovered during execution, and who absorbs its cost. -/
structure Contradiction where
  description : String
  buyerOfLastResort : Option String
  deriving DecidableEq, Repr

/-- Holon state for the f(0-7) loop. -/
structure HolonState where
  mode : FMode
  activeUnits : List String
  whyStake : Option String
  contradiction : Option Contradiction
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
    (k : Contradiction) (hWhy : s.whyStake = some w) (hContra : s.contradiction = some k) :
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
theorem f5_contradiction_forces_f6 (s : HolonState) (k : Contradiction)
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

/-! ## 6. Five-condition 1P SocialContract (`Kernel Part 3.md`) -/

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

/-! ## 7. CLI -/

def usageText : String :=
  "Usage:\n" ++
  "  lean --run ECKernel.lean audit <payload.json> [payload2.json ...]\n" ++
  "  lean --run ECKernel.lean <payload.json>\n" ++
  "  lean --run ECKernel.lean contract <contract.json>"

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
