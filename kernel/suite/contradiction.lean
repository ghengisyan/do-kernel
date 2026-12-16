/-
  # DO Kernel suite — contradiction kernel

  Self-contained Lean 4 program:

      lean --run kernel/suite/contradiction.lean <slice.json>

  Reads one contradiction slice `{topic, asOf, claimIds, holonIds, contradictions}` and prints
  one JSON result object with the common suite fields (`kernel`, `version`, `topic`, `asOf`,
  `structuralStatus`, `findings`, `counts`).  It ports the `checkContradictions` semantics of
  `kernel/ECKernel.lean`: blank mandatory fields, duplicate ids, claim grounding, level and
  buyer-of-last-resort references, resolution/buyer assignment, and buyer-performance
  evidence, using the same finding kinds, subjects, details and order.  No import-path
  assumptions: only Lean core is imported and the minimal ordered JSON output helpers are
  copied locally.  `Unknown` is first-class and never converted to a failure.
-/
import Lean

open Lean

namespace SuiteContradiction

/-! ## Ordered JSON output (minimal copy of ECKernel's `OJson`) -/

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

/-! ## Input schema -/

/-- How a buyer of last resort resolved a contradiction. -/
inductive Resolution where
  | Resolved
  | Unresolved
  | Deferred
  | Unknown
  deriving DecidableEq, Repr, FromJson

/-- Outcome shared by De-Yi tests and buyer-of-last-resort performance. -/
inductive TestOutcome where
  | Pass
  | Partial
  | Fail
  | Unknown
  deriving DecidableEq, Repr, FromJson

/-- A contradiction between claims and the buyer of last resort that closes it.  Every field
is required. -/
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
  deriving FromJson

/-- The contradiction kernel slice. -/
structure ContradictionInput where
  topic : String
  asOf : String
  claimIds : List String
  holonIds : List String
  contradictions : List Contradiction
  deriving FromJson

/-! ## Findings and name helpers -/

/-- A structural finding: stable kind, the entity it concerns, and a readable detail. -/
structure Finding where
  kind : String
  subject : String
  detail : String

/-- Explicit JSON shape of a finding: `{kind, subject, detail}`. -/
def findingToOJson (f : Finding) : OJson :=
  .obj [
    ("kind", .str f.kind),
    ("subject", .str f.subject),
    ("detail", .str f.detail)
  ]

def resolutionName : Resolution → String
  | .Resolved => "Resolved"
  | .Unresolved => "Unresolved"
  | .Deferred => "Deferred"
  | .Unknown => "Unknown"

def testOutcomeName : TestOutcome → String
  | .Pass => "Pass"
  | .Partial => "Partial"
  | .Fail => "Fail"
  | .Unknown => "Unknown"

/-- `true` for the empty string and for strings consisting only of whitespace. -/
def isBlank (s : String) : Bool :=
  s.toList.all Char.isWhitespace

/-- Non-blank entries of a string list (used for evidence checks). -/
def nonBlankEntries (xs : List String) : List String :=
  xs.filter (fun s => !isBlank s)

/-- `true` when at least one entry is non-blank. -/
def hasEvidence (xs : List String) : Bool :=
  !(nonBlankEntries xs).isEmpty

/-- Index a list with 0-based positions. -/
def indexedAux {α : Type} (i : Nat) : List α → List (Nat × α)
  | [] => []
  | x :: rest => (i, x) :: indexedAux (i + 1) rest

def indexed {α : Type} (xs : List α) : List (Nat × α) :=
  indexedAux 0 xs

/-! ## Contradiction checks: claims, level/buyer refs, resolution, buyer performance -/

def contradictionSubject (idx : Nat) (x : Contradiction) : String :=
  if isBlank x.id then s!"contradictions[{idx}]" else x.id

/-- One `UnknownHolonReference` when `ref` is non-blank and is not a declared holon id. -/
def holonRefViolations (holonIds : List String) (subject fieldName ref : String) :
    List Finding :=
  if isBlank ref then []
  else if holonIds.any (fun h => h == ref) then []
  else
    [Finding.mk "UnknownHolonReference" subject
      s!"{fieldName} '{ref}' does not resolve to a declared holon"]

/-- `claimIds` must contain at least two entries and each must resolve to a core claim. -/
def contradictionClaimViolations (claimIds : List String) (subject : String)
    (x : Contradiction) : List Finding :=
  let countVs :=
    if x.claimIds.length < 2 then
      [Finding.mk "InsufficientContradictionClaims" subject
        s!"claimIds must name at least two core claims, got {x.claimIds.length}"]
    else []
  let refVs :=
    (indexed x.claimIds).filterMap (fun (k, cid) =>
      if isBlank cid then
        some (Finding.mk "UnknownClaimReference" subject s!"claimIds[{k}] is blank")
      else if claimIds.any (fun c => c == cid) then
        none
      else
        some (Finding.mk "UnknownClaimReference" subject
          s!"claimIds[{k}] '{cid}' does not resolve to a core claim"))
  countVs ++ refVs

/-- Structural checks for contradictions, in input order.  Per contradiction: blank mandatory
fields (`id`, `description`, `levelHolonId`, and `resolutionBasis` unless resolution is
`Unknown`), duplicate id, `claimIds` count and references, `levelHolonId` and buyer
references, unassigned buyer of last resort, and unsupported buyer performance. -/
def checkContradictions (claimIds : List String) (holonIds : List String)
    (xs : List Contradiction) : List Finding :=
  let rec go (idx : Nat) (seen : List String) : List Contradiction → List Finding
    | [] => []
    | x :: rest =>
        let subject := contradictionSubject idx x
        let blankVs :=
          (if isBlank x.id then
              [Finding.mk "BlankContradictionField" subject "id is blank"] else []) ++
          (if isBlank x.description then
              [Finding.mk "BlankContradictionField" subject "description is blank"] else []) ++
          (if isBlank x.levelHolonId then
              [Finding.mk "BlankContradictionField" subject "levelHolonId is blank"] else []) ++
          (if x.resolution != .Unknown && isBlank x.resolutionBasis then
              [Finding.mk "BlankContradictionField" subject
                s!"resolutionBasis is required when resolution is {resolutionName x.resolution}"]
            else [])
        let dupVs :=
          if !isBlank x.id && seen.any (fun s => s == x.id) then
            [Finding.mk "DuplicateContradictionId" x.id
              s!"contradiction id '{x.id}' is declared more than once"]
          else []
        let claimVs := contradictionClaimViolations claimIds subject x
        let refVs :=
          holonRefViolations holonIds subject "levelHolonId" x.levelHolonId ++
          holonRefViolations holonIds subject "buyerOfLastResortHolonId"
            x.buyerOfLastResortHolonId
        let unassignedVs :=
          if (x.resolution == .Resolved || x.resolution == .Unresolved) &&
              isBlank x.buyerOfLastResortHolonId then
            [Finding.mk "UnassignedBuyerOfLastResort" subject
              s!"resolution is {resolutionName x.resolution} but buyerOfLastResortHolonId is blank"]
          else []
        let perfVs :=
          if x.buyerPerformance != .Unknown && !hasEvidence x.evidenceRefs then
            [Finding.mk "UnsupportedBuyerPerformance" subject
              s!"buyerPerformance is {testOutcomeName x.buyerPerformance} but evidenceRefs has no non-blank source id"]
          else []
        let seen' := if isBlank x.id then seen else x.id :: seen
        blankVs ++ dupVs ++ claimVs ++ refVs ++ unassignedVs ++ perfVs ++
          go (idx + 1) seen' rest
  go 0 [] xs

/-! ## Result and CLI -/

/-- Count findings of a given kind. -/
def countKind (kind : String) (findings : List Finding) : Nat :=
  (findings.filter (fun f => f.kind == kind)).length

/-- The kernel result object, in a fixed documented field order. -/
def resultOJson (input : ContradictionInput) : OJson :=
  let findings := checkContradictions input.claimIds input.holonIds input.contradictions
  let countResolution (r : Resolution) : Nat :=
    (input.contradictions.filter (fun x => x.resolution == r)).length
  .obj [
    ("kernel", .str "contradiction"),
    ("version", .str "0.1"),
    ("topic", .str input.topic),
    ("asOf", .str input.asOf),
    ("structuralStatus", .str (if findings.isEmpty then "clean" else "findings")),
    ("findings", .arr (findings.map findingToOJson)),
    ("counts", .obj [
      ("contradictions", .nat input.contradictions.length),
      ("resolved", .nat (countResolution .Resolved)),
      ("unresolved", .nat (countResolution .Unresolved)),
      ("deferred", .nat (countResolution .Deferred)),
      ("unknown", .nat (countResolution .Unknown)),
      ("unassignedBuyers", .nat (countKind "UnassignedBuyerOfLastResort" findings))
    ])
  ]

def usageText : String :=
  "usage: lean --run kernel/suite/contradiction.lean <slice.json>"

/-- Read and parse a contradiction slice file; every failure is returned as `Except.error`. -/
def loadSlice (path : String) : IO (Except String ContradictionInput) := do
  try
    let raw ← IO.FS.readFile path
    match Json.parse raw with
    | .error err => pure (.error s!"{path}: JSON parse error: {err}")
    | .ok json =>
        match fromJson? (α := ContradictionInput) json with
        | .error err => pure (.error s!"{path}: slice schema mismatch: {err}")
        | .ok input => pure (.ok input)
  catch e =>
    pure (.error s!"{path}: cannot read file: {e}")

/-- CLI entry point: exactly one slice path.  Errors go to stderr with exit code 1;
success prints only the result JSON to stdout. -/
def runCli (args : List String) : IO Unit := do
  match args with
  | [path] =>
      match ← loadSlice path with
      | .error msg =>
          IO.eprintln msg
          IO.Process.exit 1
      | .ok input => IO.println (OJson.render (resultOJson input))
  | _ =>
      IO.eprintln usageText
      IO.Process.exit 1

end SuiteContradiction

/-- `lean --run kernel/suite/contradiction.lean <slice.json>` entry point. -/
def main (args : List String) : IO Unit :=
  SuiteContradiction.runCli args
