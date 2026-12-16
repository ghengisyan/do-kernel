/-
  # DO Kernel suite — holon kernel

  Self-contained Lean 4 program:

      lean --run kernel/suite/holon.lean <slice.json>

  Reads one holon slice `{topic, asOf, holons}` and prints one JSON result object with the
  common suite fields (`kernel`, `version`, `topic`, `asOf`, `structuralStatus`, `findings`,
  `counts`).  It ports the `checkHolons` semantics of `kernel/ECKernel.lean`: blank mandatory
  fields, unique ids, constituent references, and cycles, using the same finding kinds,
  subjects, details and order.  No import-path assumptions: only Lean core is imported and
  the minimal ordered JSON output helpers are copied locally.  `Unknown` is never converted
  to a failure.
-/
import Lean

open Lean

namespace SuiteHolon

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

/-- One asserted holon.  Every field is required in the slice schema. -/
structure Holon where
  id : String
  name : String
  kind : String
  coordinationFunction : String
  constituents : List String
  basis : String
  evidenceRefs : List String
  deriving FromJson

/-- The holon kernel slice. -/
structure HolonInput where
  topic : String
  asOf : String
  holons : List Holon
  deriving FromJson

/-! ## Findings -/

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

/-! ## Holon checks: blank fields, unique ids, constituent refs, cycles -/

/-- `true` for the empty string and for strings consisting only of whitespace. -/
def isBlank (s : String) : Bool :=
  s.toList.all Char.isWhitespace

/-- Index a list with 0-based positions. -/
def indexedAux {α : Type} (i : Nat) : List α → List (Nat × α)
  | [] => []
  | x :: rest => (i, x) :: indexedAux (i + 1) rest

def indexed {α : Type} (xs : List α) : List (Nat × α) :=
  indexedAux 0 xs

/-- Resolve a holon id to the first declared holon with that id. -/
def findHolon (holons : List Holon) (hid : String) : Option Holon :=
  holons.find? (fun h => h.id == hid)

/-- One `UnknownHolonReference` per blank or unresolved constituent entry, in list order. -/
def constituentViolations (holons : List Holon) (subject : String) (h : Holon) :
    List Finding :=
  (indexed h.constituents).filterMap (fun (k, c) =>
    if isBlank c then
      some (Finding.mk "UnknownHolonReference" subject
        s!"constituents[{k}] is blank")
    else if (findHolon holons c).isSome then
      none
    else
      some (Finding.mk "UnknownHolonReference" subject
        s!"constituents[{k}] '{c}' does not resolve to a declared holon"))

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
    List Finding × List String :=
  if isBlank h.id then ([], reported)
  else if reported.any (fun x => x == h.id) then ([], reported)
  else if h.constituents.any (fun c => c == h.id) then
    ([Finding.mk "HolonCycle" h.id
        s!"self-constitution: '{h.id}' lists itself as a constituent"],
      h.id :: reported)
  else
    match cycleFrom holons h.id with
    | none => ([], reported)
    | some cyc =>
        let members := cyc.take (cyc.length - 1)
        ([Finding.mk "HolonCycle" h.id ("cycle: " ++ String.intercalate " -> " cyc)],
          members ++ reported)

/-- Structural checks for the holon map, in input order.  Per holon: blank mandatory fields
(`id`, `name`, `kind`, `coordinationFunction`, `basis`), duplicate id, constituent
references, then cycle membership.  A holon id resolves to the first holon with that id. -/
def checkHolons (holons : List Holon) : List Finding :=
  let rec go (idx : Nat) (seen : List String) (reported : List String) :
      List Holon → List Finding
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
          Finding.mk "BlankHolonField" subject s!"{f} is blank")
        let dupVs :=
          if !isBlank h.id && seen.any (fun s => s == h.id) then
            [Finding.mk "DuplicateHolonId" h.id
              s!"holon id '{h.id}' is declared more than once"]
          else []
        let refVs := constituentViolations holons subject h
        let (cycleVs, reported') := holonCycleViolations holons reported h
        let seen' := if isBlank h.id then seen else h.id :: seen
        blankVs ++ dupVs ++ refVs ++ cycleVs ++ go (idx + 1) seen' reported' rest
  go 0 [] [] holons

/-! ## Result and CLI -/

/-- The kernel result object, in a fixed documented field order. -/
def resultOJson (input : HolonInput) : OJson :=
  let findings := checkHolons input.holons
  let edges := (input.holons.map (fun h => h.constituents.length)).sum
  .obj [
    ("kernel", .str "holon"),
    ("version", .str "0.1"),
    ("topic", .str input.topic),
    ("asOf", .str input.asOf),
    ("structuralStatus", .str (if findings.isEmpty then "clean" else "findings")),
    ("findings", .arr (findings.map findingToOJson)),
    ("counts", .obj [
      ("holons", .nat input.holons.length),
      ("constituentEdges", .nat edges)
    ])
  ]

def usageText : String :=
  "usage: lean --run kernel/suite/holon.lean <slice.json>"

/-- Read and parse a holon slice file; every failure is returned as `Except.error`. -/
def loadSlice (path : String) : IO (Except String HolonInput) := do
  try
    let raw ← IO.FS.readFile path
    match Json.parse raw with
    | .error err => pure (.error s!"{path}: JSON parse error: {err}")
    | .ok json =>
        match fromJson? (α := HolonInput) json with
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

end SuiteHolon

/-- `lean --run kernel/suite/holon.lean <slice.json>` entry point. -/
def main (args : List String) : IO Unit :=
  SuiteHolon.runCli args
