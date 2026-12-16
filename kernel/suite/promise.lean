/-
  # DO Kernel suite — promise kernel

  Self-contained Lean 4 program:

      lean --run kernel/suite/promise.lean <slice.json>

  Reads one promise-ledger slice `{topic, asOf, holonIds, promises}` and prints one JSON
  result object with the common suite fields (`kernel`, `version`, `topic`, `asOf`,
  `structuralStatus`, `findings`, `counts`).  It ports the `checkPromises` semantics of
  `kernel/ECKernel.lean`: blank mandatory terms (including the shortfall required for
  `Partial`/`Defaulted`), duplicate ids, holon references, status/evidence rules, and
  unassigned default loss, using the same finding kinds, subjects, details and order.
  No import-path assumptions: only Lean core is imported and the minimal ordered JSON
  output helpers are copied locally.  `Unknown` never requires evidence or outcome basis
  and is never converted to a failure.
-/
import Lean

open Lean

namespace SuitePromise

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

/-- Redemption status of a coordination promise. -/
inductive PromiseStatus where
  | Redeemed
  | Partial
  | Defaulted
  | Issued
  | Unknown
  deriving DecidableEq, Repr, FromJson

/-- One entry in the coordination promise/redemption ledger.  Every field is required. -/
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
  deriving FromJson

/-- The promise kernel slice. -/
structure PromiseInput where
  topic : String
  asOf : String
  holonIds : List String
  promises : List CoordinationPromise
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

def promiseStatusName : PromiseStatus → String
  | .Redeemed => "Redeemed"
  | .Partial => "Partial"
  | .Defaulted => "Defaulted"
  | .Issued => "Issued"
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

/-- Join strings as an English list: `a`, `a and b`, `a, b and c`. -/
def joinWithAnd : List String → String
  | [] => ""
  | [x] => x
  | [x, y] => x ++ " and " ++ y
  | x :: rest => x ++ ", " ++ joinWithAnd rest

/-! ## Promise ledger checks -/

def promiseSubject (idx : Nat) (x : CoordinationPromise) : String :=
  if isBlank x.id then s!"promises[{idx}]" else x.id

/-- One `UnknownHolonReference` when `ref` is non-blank and is not a declared holon id. -/
def holonRefViolations (holonIds : List String) (subject fieldName ref : String) :
    List Finding :=
  if isBlank ref then []
  else if holonIds.any (fun h => h == ref) then []
  else
    [Finding.mk "UnknownHolonReference" subject
      s!"{fieldName} '{ref}' does not resolve to a declared holon"]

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
def checkPromises (holonIds : List String) (xs : List CoordinationPromise) :
    List Finding :=
  let rec go (idx : Nat) (seen : List String) : List CoordinationPromise → List Finding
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
          Finding.mk "BlankPromiseField" subject s!"{f} is blank")
        let shortfallVs :=
          if (x.status == .Partial || x.status == .Defaulted) && isBlank x.shortfall then
            [Finding.mk "BlankPromiseField" subject
              s!"shortfall is required when status is {promiseStatusName x.status}"]
          else []
        let dupVs :=
          if !isBlank x.id && seen.any (fun s => s == x.id) then
            [Finding.mk "DuplicatePromiseId" x.id
              s!"promise id '{x.id}' is declared more than once"]
          else []
        let refVs :=
          holonRefViolations holonIds subject "issuerHolonId" x.issuerHolonId ++
          holonRefViolations holonIds subject "beneficiaryHolonId" x.beneficiaryHolonId ++
          holonRefViolations holonIds subject "residualBearerHolonId" x.residualBearerHolonId ++
          holonRefViolations holonIds subject "buyerOfLastResortHolonId"
            x.buyerOfLastResortHolonId
        let statusVs :=
          match promiseStatusProblem x with
          | none => []
          | some detail => [Finding.mk "UnsupportedPromiseStatus" subject detail]
        let unassignedVs :=
          if (x.status == .Partial || x.status == .Defaulted) &&
              isBlank x.residualBearerHolonId && isBlank x.buyerOfLastResortHolonId then
            [Finding.mk "UnassignedDefaultLoss" subject
              s!"status {promiseStatusName x.status} names neither residualBearerHolonId nor buyerOfLastResortHolonId"]
          else []
        let seen' := if isBlank x.id then seen else x.id :: seen
        blankVs ++ shortfallVs ++ dupVs ++ refVs ++ statusVs ++ unassignedVs ++
          go (idx + 1) seen' rest
  go 0 [] xs

/-! ## Result and CLI -/

/-- Count findings of a given kind. -/
def countKind (kind : String) (findings : List Finding) : Nat :=
  (findings.filter (fun f => f.kind == kind)).length

/-- The kernel result object, in a fixed documented field order. -/
def resultOJson (input : PromiseInput) : OJson :=
  let findings := checkPromises input.holonIds input.promises
  let countStatus (st : PromiseStatus) : Nat :=
    (input.promises.filter (fun x => x.status == st)).length
  .obj [
    ("kernel", .str "promise"),
    ("version", .str "0.1"),
    ("topic", .str input.topic),
    ("asOf", .str input.asOf),
    ("structuralStatus", .str (if findings.isEmpty then "clean" else "findings")),
    ("findings", .arr (findings.map findingToOJson)),
    ("counts", .obj [
      ("promises", .nat input.promises.length),
      ("redeemed", .nat (countStatus .Redeemed)),
      ("partial", .nat (countStatus .Partial)),
      ("defaulted", .nat (countStatus .Defaulted)),
      ("issued", .nat (countStatus .Issued)),
      ("unknown", .nat (countStatus .Unknown)),
      ("unassignedDefaultLosses", .nat (countKind "UnassignedDefaultLoss" findings))
    ])
  ]

def usageText : String :=
  "usage: lean --run kernel/suite/promise.lean <slice.json>"

/-- Read and parse a promise slice file; every failure is returned as `Except.error`. -/
def loadSlice (path : String) : IO (Except String PromiseInput) := do
  try
    let raw ← IO.FS.readFile path
    match Json.parse raw with
    | .error err => pure (.error s!"{path}: JSON parse error: {err}")
    | .ok json =>
        match fromJson? (α := PromiseInput) json with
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

end SuitePromise

/-- `lean --run kernel/suite/promise.lean <slice.json>` entry point. -/
def main (args : List String) : IO Unit :=
  SuitePromise.runCli args
