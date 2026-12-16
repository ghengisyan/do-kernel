/-
  # DO Kernel suite — De-Yi / accountability kernel

  Self-contained Lean 4 program:

      lean --run kernel/suite/deyi.lean <slice.json>

  Reads one De-Yi slice `{topic, asOf, holonIds, deyi}` and prints one JSON result object with
  the common suite fields (`kernel`, `version`, `topic`, `asOf`, `structuralStatus`,
  `findings`, `counts`).  It ports the `checkDeYi` semantics of `kernel/ECKernel.lean`:
  blank/unknown holon ids, duplicate assessments, missing core tests, support requirements
  for non-`Unknown` verdicts, and failure modes consistent with test outcomes, using the
  same finding kinds, subjects, details and order.  No import-path assumptions: only Lean
  core is imported and the minimal ordered JSON output helpers are copied locally.
  `Unknown` is first-class: it requires nothing, grounds no failure mode, and is never
  turned into `Fail`.
-/
import Lean

open Lean

namespace SuiteDeYi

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

/-- The kind of a De-Yi test.  The first three are core and required in every assessment;
`Subsidiarity` is optional. -/
inductive DeYiTestKind where
  | FunctionalSubstitution
  | UpwardAccountability
  | Nesting
  | Subsidiarity
  deriving DecidableEq, Repr, FromJson

/-- Outcome of a De-Yi test. -/
inductive TestOutcome where
  | Pass
  | Partial
  | Fail
  | Unknown
  deriving DecidableEq, Repr, FromJson

/-- Failure modes that must be consistent with the De-Yi test outcomes. -/
inductive FailureMode where
  | FunctionalDrift
  | AccountabilityDecoupling
  | NestingInversion
  | Calcification
  deriving DecidableEq, Repr, FromJson

/-- One De-Yi test outcome for a holon.  Every field is required. -/
structure DeYiTest where
  kind : DeYiTestKind
  outcome : TestOutcome
  basis : String
  counterfactual : String
  indicators : List String
  evidenceRefs : List String
  deriving FromJson

/-- The De-Yi assessment for one holon: tests, failure modes, and free-text notes. -/
structure DeYiAssessment where
  holonId : String
  tests : List DeYiTest
  failureModes : List FailureMode
  notes : String
  deriving FromJson

/-- The De-Yi kernel slice. -/
structure DeYiInput where
  topic : String
  asOf : String
  holonIds : List String
  deyi : List DeYiAssessment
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

/-- `true` for the empty string and for strings consisting only of whitespace. -/
def isBlank (s : String) : Bool :=
  s.toList.all Char.isWhitespace

/-- Non-blank entries of a string list (used for indicator and evidence checks). -/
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

/-! ## De-Yi checks: core tests, verdict support, failure-mode consistency -/

def deYiSubject (idx : Nat) (a : DeYiAssessment) : String :=
  if isBlank a.holonId then s!"deyi[{idx}]" else a.holonId

/-- One `UnknownHolonReference` when `ref` is non-blank and is not a declared holon id. -/
def holonRefViolations (holonIds : List String) (subject fieldName ref : String) :
    List Finding :=
  if isBlank ref then []
  else if holonIds.any (fun h => h == ref) then []
  else
    [Finding.mk "UnknownHolonReference" subject
      s!"{fieldName} '{ref}' does not resolve to a declared holon"]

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
def deYiTestViolations (subject : String) (t : DeYiTest) : List Finding :=
  let problems := deYiVerdictProblems t
  if problems.isEmpty then []
  else
    [Finding.mk "UnsupportedDeYiVerdict" (subject ++ ":" ++ deYiTestKindName t.kind)
      (s!"outcome {testOutcomeName t.outcome} requires " ++ joinWithAnd problems)]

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
    (mode : FailureMode) : List Finding :=
  let kind := failureModeTestKind mode
  let kindName := deYiTestKindName kind
  let modeName := failureModeName mode
  match deYiOutcomeOf tests kind with
  | none =>
      [Finding.mk "InconsistentFailureMode" subject
        s!"failure mode {modeName} requires a {kindName} test, but none is present"]
  | some outcome =>
      if outcome == .Fail || outcome == .Partial then []
      else
        [Finding.mk "InconsistentFailureMode" subject
          s!"failure mode {modeName} requires {kindName} outcome Fail or Partial, got {testOutcomeName outcome}"]

/-- Structural checks for De-Yi assessments, in input order.  Per assessment: blank holonId,
unknown holon reference, duplicate assessment for the same holon, missing core tests,
unsupported non-`Unknown` verdicts, and failure modes inconsistent with test outcomes. -/
def checkDeYi (holonIds : List String) (xs : List DeYiAssessment) : List Finding :=
  let rec go (idx : Nat) (seen : List String) : List DeYiAssessment → List Finding
    | [] => []
    | a :: rest =>
        let subject := deYiSubject idx a
        let blankVs :=
          if isBlank a.holonId then
            [Finding.mk "BlankDeYiField" subject "holonId is blank"]
          else []
        let refVs := holonRefViolations holonIds subject "holonId" a.holonId
        let dupVs :=
          if !isBlank a.holonId && seen.any (fun s => s == a.holonId) then
            [Finding.mk "DuplicateDeYiAssessment" a.holonId
              s!"holon '{a.holonId}' has more than one De-Yi assessment"]
          else []
        let incompleteVs :=
          let missing := missingCoreDeYiTests a.tests
          if missing.isEmpty then []
          else
            [Finding.mk "IncompleteDeYiAssessment" subject
              ("missing required core tests: " ++
                String.intercalate ", " (missing.map deYiTestKindName))]
        let testVs := a.tests.flatMap (fun t => deYiTestViolations subject t)
        let modeVs := a.failureModes.flatMap (fun m => failureModeViolations subject a.tests m)
        let seen' := if isBlank a.holonId then seen else a.holonId :: seen
        blankVs ++ refVs ++ dupVs ++ incompleteVs ++ testVs ++ modeVs ++
          go (idx + 1) seen' rest
  go 0 [] xs

/-! ## Result and CLI -/

/-- The kernel result object, in a fixed documented field order. -/
def resultOJson (input : DeYiInput) : OJson :=
  let findings := checkDeYi input.holonIds input.deyi
  let tests := input.deyi.flatMap (fun a => a.tests)
  let countOutcome (o : TestOutcome) : Nat :=
    (tests.filter (fun t => t.outcome == o)).length
  let failureModeCount := (input.deyi.map (fun a => a.failureModes.length)).sum
  .obj [
    ("kernel", .str "deyi"),
    ("version", .str "0.1"),
    ("topic", .str input.topic),
    ("asOf", .str input.asOf),
    ("structuralStatus", .str (if findings.isEmpty then "clean" else "findings")),
    ("findings", .arr (findings.map findingToOJson)),
    ("counts", .obj [
      ("assessments", .nat input.deyi.length),
      ("tests", .nat tests.length),
      ("pass", .nat (countOutcome .Pass)),
      ("partial", .nat (countOutcome .Partial)),
      ("fail", .nat (countOutcome .Fail)),
      ("unknown", .nat (countOutcome .Unknown)),
      ("failureModes", .nat failureModeCount)
    ])
  ]

def usageText : String :=
  "usage: lean --run kernel/suite/deyi.lean <slice.json>"

/-- Read and parse a De-Yi slice file; every failure is returned as `Except.error`. -/
def loadSlice (path : String) : IO (Except String DeYiInput) := do
  try
    let raw ← IO.FS.readFile path
    match Json.parse raw with
    | .error err => pure (.error s!"{path}: JSON parse error: {err}")
    | .ok json =>
        match fromJson? (α := DeYiInput) json with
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

end SuiteDeYi

/-- `lean --run kernel/suite/deyi.lean <slice.json>` entry point. -/
def main (args : List String) : IO Unit :=
  SuiteDeYi.runCli args
