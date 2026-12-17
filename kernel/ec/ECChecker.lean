/-
  # EC Kernel — Lean 4 structural checker (nested asynchronous f-cycle + pin-mu)

  Scope of this Lean module: the **nested asynchronous f-cycle core** and **pin-mu
  selection** only.  It is the authoritative Lean structural checker for those two
  modules and is differentially tested against the Python oracle in
  `ec_kernel/checks/nested_loop.py` and `ec_kernel/checks/pin_mu.py`.

  The other EC Kernel modules — stability gradient, core-periphery, De-Yi,
  macrosystemic consensus, evidence discipline — and the schema / gap register /
  brief / ledger implementation remain Python.  This file does not claim to
  formalize the full EC Kernel.  Its formal core proves the transition and closure
  invariants listed in Section 1 below.

  CLI:

    lean --run kernel/ec/ECChecker.lean <payload.json>
    lean --run kernel/ec/ECChecker.lean check <payload.json>

  Stdout is one JSON object:

    {
      "kernel": "EC Kernel (Lean core)",
      "version": "0.2.0",
      "scope": ["nested_loop", "pin_mu"],
      "schemaVersion": "0.2",
      "findings": [
        {"module": "...", "code": "...", "severity": "error"|"warning",
         "subject": "...", "detail": "..."}
      ],
      "counts": {"hardErrors": 0, "softWarnings": 0},
      "structuralStatus": "clean"|"warnings"|"findings"
    }

  Findings only; gaps are Python-only.  Exit codes:

    0  payload parsed and checked, no hard errors
    1  at least one hard error was found (stdout still carries the JSON result)
    2  usage error, unreadable file, JSON parse error, or schema mismatch

  Toolchain: Lean 4.37.0, `import Lean` only, no Mathlib.  No placeholder proofs.
-/

import Lean

open Lean

namespace ECLean

/-! ## 0. Ordered JSON output

`Lean.Json` objects are backed by a sorted map, so `Json.pretty` does not preserve
the documented field order.  `OJson` is a small ordered JSON AST used for CLI output. -/

inductive OJson where
  | str (s : String)
  | nat (n : Nat)
  | bool (b : Bool)
  | arr (xs : List OJson)
  | obj (fields : List (String × OJson))
  deriving Repr

def spaces : Nat → String
  | 0 => ""
  | n + 1 => " " ++ spaces n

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

def OJson.render (j : OJson) : String :=
  renderOJson 0 j

/-- Python-like `repr` for the scalar values used in EC details. -/
def pyRepr (s : String) : String := "'" ++ s ++ "'"

/-- Render a list of strings the way Python renders it inside an f-string. -/
def pyStringList (xs : List String) : String :=
  "[" ++ String.intercalate ", " (xs.map pyRepr) ++ "]"

/-- Render a list of natural numbers the way Python renders it inside an f-string. -/
def pyNatList (xs : List Nat) : String :=
  "[" ++ String.intercalate ", " (xs.map toString) ++ "]"

/-! ## 1. Formal core: modes, steps, stack state, transitions, closures

The checker below uses `Mode`, `StepKind`, `applyStep?`, and the closure shape
predicates defined here.  The transition relation is the graph of `applyStep?`.
-/

inductive Mode where
  | f0 | f1 | f2 | f3 | f4 | f5 | f6 | f7
  deriving BEq, DecidableEq, Repr, Inhabited

def Mode.toNat : Mode → Nat
  | .f0 => 0
  | .f1 => 1
  | .f2 => 2
  | .f3 => 3
  | .f4 => 4
  | .f5 => 5
  | .f6 => 6
  | .f7 => 7

def Mode.ofNat? : Nat → Option Mode
  | 0 => some .f0
  | 1 => some .f1
  | 2 => some .f2
  | 3 => some .f3
  | 4 => some .f4
  | 5 => some .f5
  | 6 => some .f6
  | 7 => some .f7
  | _ => none

def Mode.next? : Mode → Option Mode
  | .f0 => some .f1
  | .f1 => some .f2
  | .f2 => some .f3
  | .f3 => some .f4
  | .f4 => some .f5
  | .f5 => some .f6
  | .f6 => some .f7
  | .f7 => none

def Mode.label : Mode → String
  | .f0 => "f(0) halt / 坤"
  | .f1 => "f(1) do / 乾"
  | .f2 => "f(2) why / 巽"
  | .f3 => "f(3) if / 震"
  | .f4 => "f(4) then / 离"
  | .f5 => "f(5) what / 坎"
  | .f6 => "f(6) now / 兑"
  | .f7 => "f(7) update / 艮"

inductive StepKind where
  | start | ascend | descend | return | rest | wrap
  deriving BEq, DecidableEq, Repr, Inhabited

def StepKind.ofString? : String → Option StepKind
  | "start" => some .start
  | "ascend" => some .ascend
  | "descend" => some .descend
  | "return" => some .return
  | "rest" => some .rest
  | "wrap" => some .wrap
  | _ => none

structure StackState where
  mode : Mode
  stack : List Mode
  visited : List Mode
  deriving Repr, Inhabited

/-- Apply one structural step.  `none` means the transition is not accepted by
the core rules; `some s'` records the target mode, stack effect, and visited set. -/
def applyStep? (s : StackState) (k : StepKind) (target : Mode) : Option StackState :=
  match k with
  | .start => none
  | .ascend =>
      if s.mode = .f7 then
        none
      else
        match s.mode.next? with
        | none => none
        | some expected =>
            if expected = target then
              let stack' :=
                match s.stack with
                | head :: rest => if head = target then rest else s.stack
                | [] => []
              some { mode := target, stack := stack', visited := target :: s.visited }
            else
              none
  | .descend =>
      if target.toNat < s.mode.toNat then
        some { mode := target, stack := s.mode :: s.stack, visited := target :: s.visited }
      else
        none
  | .return =>
      match s.stack with
      | [] => none
      | head :: rest =>
          if target = head then
            some { mode := target, stack := rest, visited := target :: s.visited }
          else
            none
  | .rest =>
      if s.mode = .f4 ∧ target = .f0 ∧ s.stack = [] then
        some { mode := target, stack := [], visited := [target] }
      else
        none
  | .wrap =>
      if s.mode = .f7 ∧ target = .f0 ∧ s.stack = [] then
        some { mode := target, stack := [], visited := [target] }
      else
        none

def Transition (s : StackState) (k : StepKind) (target : Mode) (s' : StackState) : Prop :=
  applyStep? s k target = some s'

theorem ascend_accepted_target_next {s target s'} (h : Transition s .ascend target s') :
    s.mode ≠ .f7 ∧ s.mode.next? = some target := by
  rcases s with ⟨mode, stack, visited⟩
  cases mode <;> cases target <;> simp [Transition, applyStep?, Mode.next?] at h ⊢

theorem descend_accepted_target_lt {s target s'} (h : Transition s .descend target s') :
    target.toNat < s.mode.toNat := by
  rcases s with ⟨mode, stack, visited⟩
  cases mode <;> cases target <;> simp [Transition, applyStep?, Mode.toNat] at h ⊢

theorem return_accepted_head {s target s'} (h : Transition s .return target s') :
    ∃ rest, s.stack = target :: rest ∧ s'.stack = rest := by
  rcases s with ⟨mode, stack, visited⟩
  cases stack with
  | nil => simp [Transition, applyStep?] at h
  | cons head rest =>
      by_cases heq : target = head
      · refine ⟨rest, ?_, ?_⟩
        · exact heq.symm ▸ rfl
        · subst heq
          simp [Transition, applyStep?] at h
          rw [← h]
      · simp [Transition, applyStep?, heq] at h

theorem rest_accepted_f4_to_f0 {s target s'} (h : Transition s .rest target s') :
    s.mode = .f4 ∧ target = .f0 ∧ s.stack = [] := by
  rcases s with ⟨mode, stack, visited⟩
  simp [Transition, applyStep?] at h
  exact h.1

theorem wrap_accepted_f7_to_f0 {s target s'} (h : Transition s .wrap target s') :
    s.mode = .f7 ∧ target = .f0 ∧ s.stack = [] := by
  rcases s with ⟨mode, stack, visited⟩
  simp [Transition, applyStep?] at h
  exact h.1

def listLast? {α : Type} : List α → Option α
  | [] => none
  | [x] => some x
  | _ :: xs => listLast? xs

def memMode (m : Mode) : List Mode → Bool
  | [] => false
  | x :: xs => if x = m then true else memMode m xs

theorem memMode_iff (m : Mode) (modes : List Mode) :
    memMode m modes = true ↔ m ∈ modes := by
  induction modes with
  | nil => simp [memMode]
  | cons x xs ih =>
      by_cases h : x = m
      · subst h
        simp [memMode]
      · have h' : m ≠ x := fun hh => h hh.symm
        simp [memMode, h, ih, h']

def f4OnlyHasF4AndEndsAtF4 (modes : List Mode) : Prop :=
  memMode Mode.f4 modes = true ∧ listLast? modes = some Mode.f4

def f4OnlyExcludesLearningModes (modes : List Mode) : Prop :=
  memMode Mode.f5 modes = false ∧ memMode Mode.f6 modes = false ∧
    memMode Mode.f7 modes = false

def f4OnlyClosureShape (modes : List Mode) : Prop :=
  f4OnlyHasF4AndEndsAtF4 modes ∧ f4OnlyExcludesLearningModes modes

def learningClosureShape (modes : List Mode) : Prop :=
  memMode Mode.f4 modes = true ∧ memMode Mode.f5 modes = true ∧
    memMode Mode.f6 modes = true ∧ memMode Mode.f7 modes = true ∧
    listLast? modes = some Mode.f7

instance (modes : List Mode) : Decidable (f4OnlyHasF4AndEndsAtF4 modes) := by
  unfold f4OnlyHasF4AndEndsAtF4
  infer_instance

instance (modes : List Mode) : Decidable (f4OnlyExcludesLearningModes modes) := by
  unfold f4OnlyExcludesLearningModes
  infer_instance

instance (modes : List Mode) : Decidable (f4OnlyClosureShape modes) := by
  unfold f4OnlyClosureShape
  infer_instance

instance (modes : List Mode) : Decidable (learningClosureShape modes) := by
  unfold learningClosureShape
  infer_instance

theorem f4_only_closure_excludes_learning_modes {modes : List Mode}
    (h : f4OnlyClosureShape modes) :
    Mode.f5 ∉ modes ∧ Mode.f6 ∉ modes ∧ Mode.f7 ∉ modes := by
  refine ⟨?_, ?_, ?_⟩
  · intro hmem
    have htrue : memMode Mode.f5 modes = true := (memMode_iff Mode.f5 modes).mpr hmem
    have hfalse : memMode Mode.f5 modes = false := h.2.1
    rw [hfalse] at htrue
    simp at htrue
  · intro hmem
    have htrue : memMode Mode.f6 modes = true := (memMode_iff Mode.f6 modes).mpr hmem
    have hfalse : memMode Mode.f6 modes = false := h.2.2.1
    rw [hfalse] at htrue
    simp at htrue
  · intro hmem
    have htrue : memMode Mode.f7 modes = true := (memMode_iff Mode.f7 modes).mpr hmem
    have hfalse : memMode Mode.f7 modes = false := h.2.2.2
    rw [hfalse] at htrue
    simp at htrue

theorem learning_closure_requires_modes_and_ends_at_seven {modes : List Mode}
    (h : learningClosureShape modes) :
    Mode.f4 ∈ modes ∧ Mode.f5 ∈ modes ∧ Mode.f6 ∈ modes ∧ Mode.f7 ∈ modes ∧
      listLast? modes = some Mode.f7 := by
  refine ⟨?_, ?_, ?_, ?_, h.2.2.2.2⟩
  · exact (memMode_iff Mode.f4 modes).mp h.1
  · exact (memMode_iff Mode.f5 modes).mp h.2.1
  · exact (memMode_iff Mode.f6 modes).mp h.2.2.1
  · exact (memMode_iff Mode.f7 modes).mp h.2.2.2.1

theorem ascend_apply_visited {s target s'} (h : applyStep? s .ascend target = some s') :
    target ∈ s'.visited := by
  rcases s with ⟨mode, stack, visited⟩
  simp only [applyStep?] at h
  by_cases h7 : mode = .f7
  · simp [h7] at h
  · cases hnext : mode.next? with
    | none => simp [h7, hnext] at h
    | some expected =>
        by_cases heq : expected = target
        · simp [h7, hnext, heq] at h
          cases h
          simp
        · simp [h7, hnext, heq] at h

theorem descend_apply_visited {s target s'} (h : applyStep? s .descend target = some s') :
    target ∈ s'.visited := by
  rcases s with ⟨mode, stack, visited⟩
  simp only [applyStep?] at h
  by_cases hlt : target.toNat < mode.toNat
  · simp [hlt] at h
    cases h
    simp
  · simp [hlt] at h

theorem return_apply_visited {s target s'} (h : applyStep? s .return target = some s') :
    target ∈ s'.visited := by
  rcases s with ⟨mode, stack, visited⟩
  cases stack with
  | nil => simp [applyStep?] at h
  | cons head rest =>
      by_cases heq : target = head
      · simp [applyStep?, heq] at h
        cases h
        simp [heq]
      · simp [applyStep?, heq] at h

theorem rest_apply_visited {s target s'} (h : applyStep? s .rest target = some s') :
    target ∈ s'.visited := by
  rcases s with ⟨mode, stack, visited⟩
  by_cases hrest : mode = .f4 ∧ target = .f0 ∧ stack = []
  · simp [applyStep?, hrest] at h
    cases h
    simp [hrest.2.1]
  · simp [applyStep?, hrest] at h

theorem wrap_apply_visited {s target s'} (h : applyStep? s .wrap target = some s') :
    target ∈ s'.visited := by
  rcases s with ⟨mode, stack, visited⟩
  by_cases hwrap : mode = .f7 ∧ target = .f0 ∧ stack = []
  · simp [applyStep?, hwrap] at h
    cases h
    simp [hwrap.2.1]
  · simp [applyStep?, hwrap] at h

theorem accepted_transition_target_in_visited {s k target s'} (h : Transition s k target s') :
    target ∈ s'.visited := by
  cases k
  · simp [Transition, applyStep?] at h
  · exact ascend_apply_visited h
  · exact descend_apply_visited h
  · exact return_apply_visited h
  · exact rest_apply_visited h
  · exact wrap_apply_visited h

/-! ## 2. Payload data model (focused on the two Lean-checked modules)

Field names match the EC payload JSON.  Extra keys are ignored by the derived
`FromJson` instances; optional fields are `Option`. -/

structure CaseInfo where
  asOf : String
  clockPolicy : String
  deriving FromJson, Repr, Inhabited

structure Tempo where
  periodHours : Float
  deriving FromJson, Repr, Inhabited

structure Learning where
  f5 : String
  f6 : String
  f7 : String
  revised : String
  evidence : List String
  deriving FromJson, Repr, Inhabited

structure Closure where
  id : String
  «at» : String
  kind : String
  modesRun : List Int
  residual : String
  claim : String
  evidence : List String
  learning : Option Learning
  deriving FromJson, Repr, Inhabited

structure ModeStep where
  mode : Int
  «at» : String
  kind : String
  triggerEvent : Option String
  reason : Option String
  closureId : Option String
  evidence : Option (List String)
  deriving FromJson, Repr, Inhabited

structure FCycle where
  currentMode : Int
  cycleCount : Option Int
  cycleStatus : Option String
  modeHistory : List ModeStep
  closures : List Closure
  deriving FromJson, Repr, Inhabited

structure Holon where
  id : String
  level : Int
  parent : Option String
  tempo : Tempo
  fCycle : FCycle
  deriving FromJson, Repr, Inhabited

structure BoundaryEvent where
  id : String
  «at» : String
  fromHolon : Option String
  toHolon : String
  status : String
  deriving FromJson, Repr, Inhabited

structure Capture where
  status : String
  basis : Option String
  evidence : List String
  note : Option String
  deriving FromJson, Repr, Inhabited

structure PinMu where
  id : String
  selector : Option String
  selectorHolon : Option String
  selectorScope : Option String
  selectee : String
  selecteeHolon : Option String
  direction : String
  criterion : Option String
  criterionEvidence : Option (List String)
  outcome : String
  selected : List String
  rejected : List String
  pending : List String
  capture : Capture
  evidence : List String
  deriving FromJson, Repr, Inhabited

structure StabilityGradient where
  coreSelectorHolon : String
  deriving FromJson, Repr, Inhabited

structure MacrosystemicConsensus where
  msHolon : String
  deriving FromJson, Repr, Inhabited

structure Theory where
  id : String
  state : String
  deriving FromJson, Repr, Inhabited

structure CorePeriphery where
  theories : List Theory
  deriving FromJson, Repr, Inhabited

structure Payload where
  «case» : CaseInfo
  holons : List Holon
  boundaryEvents : List BoundaryEvent
  pinMu : List PinMu
  stabilityGradient : StabilityGradient
  macrosystemicConsensus : MacrosystemicConsensus
  corePeriphery : CorePeriphery
  deriving FromJson, Repr, Inhabited

/-! ## 3. Shared helpers

Python-like blank/evidence/list helpers, lookups, and timestamp parsing. -/

def isBlank (s : String) : Bool :=
  s.toList.all Char.isWhitespace

def stripLeft : List Char → List Char
  | [] => []
  | c :: cs => if c.isWhitespace then stripLeft cs else c :: cs

def pyStrip (s : String) : String :=
  String.ofList ((stripLeft ((stripLeft s.toList).reverse)).reverse)

def isBlankOption : Option String → Bool
  | none => true
  | some s => isBlank s

def nonBlankStrings (xs : List String) : List String :=
  xs.filter (fun s => !isBlank s)

def evidenceOf? : Option (List String) → List String
  | none => []
  | some xs => nonBlankStrings xs

def uniqueStrings : List String → List String
  | xs =>
      let rec go (seen : List String) : List String → List String
        | [] => []
        | x :: rest =>
            if seen.contains x then go seen rest
            else x :: go (x :: seen) rest
      go [] xs

structure Timestamp where
  day : Int
  seconds : Int
  micros : Nat
  hasTime : Bool
  deriving Repr, Inhabited

def isLeapYear (y : Nat) : Bool :=
  y % 4 == 0 && (y % 100 != 0 || y % 400 == 0)

def daysInMonth (y m : Nat) : Nat :=
  match m with
  | 1 => 31
  | 2 => if isLeapYear y then 29 else 28
  | 3 => 31
  | 4 => 30
  | 5 => 31
  | 6 => 30
  | 7 => 31
  | 8 => 31
  | 9 => 30
  | 10 => 31
  | 11 => 30
  | 12 => 31
  | _ => 0

def daysBeforeYear (y : Nat) : Nat :=
  if y == 0 then 0
  else
    let n := y - 1
    365 * n + n / 4 - n / 100 + n / 400

def daysBeforeMonth (y m : Nat) : Nat :=
  let leap := if isLeapYear y then 1 else 0
  match m with
  | 1 => 0
  | 2 => 31
  | 3 => 59 + leap
  | 4 => 90 + leap
  | 5 => 120 + leap
  | 6 => 151 + leap
  | 7 => 181 + leap
  | 8 => 212 + leap
  | 9 => 243 + leap
  | 10 => 273 + leap
  | 11 => 304 + leap
  | 12 => 334 + leap
  | _ => 0

def dayIndexOf (y m d : Nat) : Int :=
  Int.ofNat (daysBeforeYear y + daysBeforeMonth y m + (d - 1))

def isDigitChar (c : Char) : Bool :=
  c.toNat >= 48 && c.toNat <= 57

def parseFixedDigits (n : Nat) (cs : List Char) : Option (Nat × List Char) :=
  go n cs 0
where
  go : Nat → List Char → Nat → Option (Nat × List Char)
  | 0, rest, acc => some (acc, rest)
  | _ + 1, [], _ => none
  | n + 1, c :: cs, acc =>
      if isDigitChar c then
        go n cs (acc * 10 + (c.toNat - 48))
      else
        none

def parseAllDigits (cs : List Char) : Option (Nat × Nat × List Char) :=
  go cs 0 0
where
  go : List Char → Nat → Nat → Option (Nat × Nat × List Char)
  | [], count, value => some (count, value, [])
  | c :: cs, count, value =>
      if isDigitChar c then
        go cs (count + 1) (value * 10 + (c.toNat - 48))
      else
        some (count, value, c :: cs)

def floorDiv (a b : Int) : Int :=
  if a >= 0 then a / b else - ((-a + b - 1) / b)

structure DatePrefix where
  year : Nat
  month : Nat
  day : Nat
  rest : List Char

structure TimeSuffix where
  hour : Nat
  minute : Nat
  second : Nat
  micros : Nat
  rest : List Char

def fracMicros (count value : Nat) : Nat :=
  if count < 6 then value * (10 ^ (6 - count)) else value / (10 ^ (count - 6))

def parseFraction (cs : List Char) : Option (Nat × List Char) :=
  match parseAllDigits cs with
  | none => none
  | some (0, _, _) => none
  | some (count, value, rest) => some (fracMicros count value, rest)

def parseSecondOrFraction (cs : List Char) : Option (Nat × Nat × List Char) :=
  match cs with
  | ':' :: rest =>
      match parseFixedDigits 2 rest with
      | none => none
      | some (second, rest') =>
          match rest' with
          | '.' :: rest'' =>
              match parseFraction rest'' with
              | none => none
              | some (micros, rest''') => some (second, micros, rest''')
          | ',' :: rest'' =>
              match parseFraction rest'' with
              | none => none
              | some (micros, rest''') => some (second, micros, rest''')
          | _ => some (second, 0, rest')
  | '.' :: rest =>
      match parseFraction rest with
      | none => none
      | some (micros, rest') => some (0, micros, rest')
  | ',' :: rest =>
      match parseFraction rest with
      | none => none
      | some (micros, rest') => some (0, micros, rest')
  | _ => some (0, 0, cs)

def parseDatePrefix (cs : List Char) : Option DatePrefix :=
  match parseFixedDigits 4 cs with
  | none => none
  | some (year, rest1) =>
      match rest1 with
      | '-' :: rest2 =>
          match parseFixedDigits 2 rest2 with
          | none => none
          | some (month, rest3) =>
              match rest3 with
              | '-' :: rest4 =>
                  match parseFixedDigits 2 rest4 with
                  | none => none
                  | some (day, rest5) =>
                      if year < 1 || month < 1 || month > 12 || day < 1 ||
                          day > daysInMonth year month then
                        none
                      else
                        some { year := year, month := month, day := day, rest := rest5 }
              | _ => none
      | _ => none

def parseTimeSuffix (cs : List Char) : Option TimeSuffix :=
  match parseFixedDigits 2 cs with
  | none => none
  | some (hour, rest1) =>
      match rest1 with
      | ':' :: rest2 =>
          match parseFixedDigits 2 rest2 with
          | none => none
          | some (minute, rest3) =>
              match parseSecondOrFraction rest3 with
              | none => none
              | some (second, micros, rest4) =>
                  some { hour := hour, minute := minute, second := second,
                         micros := micros, rest := rest4 }
      | _ => none

def parseOffset (cs : List Char) : Option (Int × List Char) :=
  match cs with
  | [] => some (0, [])
  | 'Z' :: rest => if rest.isEmpty then some (0, []) else none
  | 'z' :: rest => if rest.isEmpty then some (0, []) else none
  | sign :: rest =>
      if sign != '+' && sign != '-' then none
      else
        match parseFixedDigits 2 rest with
        | none => none
        | some (offHour, rest1) =>
            let signVal : Int := if sign == '+' then 1 else -1
            match rest1 with
            | [] =>
                if offHour > 23 then none
                else some (signVal * (offHour * 3600), [])
            | ':' :: rest2 =>
                match parseFixedDigits 2 rest2 with
                | none => none
                | some (offMin, rest3) =>
                    if rest3.isEmpty && offHour <= 23 && offMin <= 59 then
                      some (signVal * (offHour * 3600 + offMin * 60), [])
                    else none
            | _ =>
                match parseFixedDigits 2 rest1 with
                | none => none
                | some (offMin, rest2) =>
                    if rest2.isEmpty && offHour <= 23 && offMin <= 59 then
                      some (signVal * (offHour * 3600 + offMin * 60), [])
                    else none

def parseTimestamp (value : String) : Option Timestamp :=
  match parseDatePrefix (pyStrip value).toList with
  | none => none
  | some date =>
      if date.rest.isEmpty then
        some { day := dayIndexOf date.year date.month date.day,
               seconds := 0, micros := 0, hasTime := false }
      else
        match date.rest with
        | sep :: timeChars =>
            if sep != 'T' && sep != 't' && sep != ' ' then none
            else
              match parseTimeSuffix timeChars with
              | none => none
              | some time =>
                  if time.hour > 23 || time.minute > 59 || time.second > 59 then none
                  else
                    match parseOffset time.rest with
                    | none => none
                    | some (offsetSeconds, trailing) =>
                        if !trailing.isEmpty then none
                        else
                          let localSeconds : Int :=
                            Int.ofNat time.hour * 3600 + Int.ofNat time.minute * 60 +
                              Int.ofNat time.second
                          let daySeconds : Int :=
                            dayIndexOf date.year date.month date.day * 86400 +
                              localSeconds - offsetSeconds
                          let d := floorDiv daySeconds 86400
                          let s := daySeconds - d * 86400
                          some { day := d, seconds := s, micros := time.micros, hasTime := true }
        | [] => none

def timestampTotalMicros (t : Timestamp) : Int :=
  t.day * 86400000000 + t.seconds * 1000000 + Int.ofNat t.micros

def compareTimestamps (left right : String) : Option Int :=
  match parseTimestamp left, parseTimestamp right with
  | some l, some r =>
      if !l.hasTime || !r.hasTime then
        some (if l.day < r.day then -1 else if l.day > r.day then 1 else 0)
      else
        let lt := timestampTotalMicros l
        let rt := timestampTotalMicros r
        some (if lt < rt then -1 else if lt > rt then 1 else 0)
  | _, _ => none

def parseDay (value : String) : Option Int :=
  (parseTimestamp value).map (fun t => t.day)

def modeLabelOfInt (m : Int) : String :=
  if m >= 0 && m <= 7 then
    match Mode.ofNat? m.toNat with
    | some mode => mode.label
    | none => s!"f({m})"
  else
    s!"f({m})"

def modeNumText : Option Mode → String
  | none => "None"
  | some m => toString m.toNat

/-! ## 4. Lookups and small list algorithms -/

def findFirst? {α : Type} (p : α → Bool) : List α → Option α
  | [] => none
  | x :: xs => if p x then some x else findFirst? p xs

def findLast? {α : Type} (p : α → Bool) : List α → Option α
  | [] => none
  | x :: xs =>
      match findLast? p xs with
      | some y => some y
      | none => if p x then some x else none

def holonById? (holons : List Holon) (id : String) : Option Holon :=
  findLast? (fun h => h.id == id) holons

def eventById? (events : List BoundaryEvent) (id : String) : Option BoundaryEvent :=
  findLast? (fun e => e.id == id) events

def theoryById? (theories : List Theory) (id : String) : Option Theory :=
  findLast? (fun t => t.id == id) theories

def uniqueHolonIds (holons : List Holon) : List String :=
  uniqueStrings (holons.map (fun h => h.id))

def uniqueEventIds (events : List BoundaryEvent) : List String :=
  uniqueStrings (events.map (fun e => e.id))

def uniqueClosureIds (closures : List Closure) : List String :=
  uniqueStrings (closures.map (fun c => c.id))

def uniquePinMuIds (entries : List PinMu) : List String :=
  uniqueStrings (entries.map (fun p => p.id))

def indicesOfString (xs : List String) (value : String) : List Nat :=
  (List.range xs.length).filter (fun i => xs.getD i "" == value)

def duplicateGroups (xs : List String) : List (String × List Nat) :=
  (uniqueStrings xs).filterMap (fun id =>
    let idx := indicesOfString xs id
    if idx.length > 1 then some (id, idx) else none)

def parentOf (holons : List Holon) (id : String) : Option String :=
  match holonById? holons id with
  | none => none
  | some h => h.parent

def isAncestor (holons : List Holon) (ancestor : String) (node : String) : Bool :=
  let rec go (fuel : Nat) (seen : List String) (current : Option String) : Bool :=
    match fuel with
    | 0 => false
    | fuel + 1 =>
        match current with
        | none => false
        | some c =>
            if seen.contains c then false
            else if c == ancestor then true
            else go fuel (c :: seen) (parentOf holons c)
  go (holons.length + 1) [node] (parentOf holons node)

def isAncestorOrSelf (holons : List Holon) (ancestor : String) (node : String) : Bool :=
  ancestor == node || isAncestor holons ancestor node

def chainLoops (holons : List Holon) (start : String) : Bool :=
  let rec go (fuel : Nat) (seen : List String) (current : Option String) : Bool :=
    match fuel with
    | 0 => false
    | fuel + 1 =>
        match current with
        | none => false
        | some c =>
            if seen.contains c then true
            else go fuel (c :: seen) (parentOf holons c)
  go (holons.length + 1) [] (some start)

def sortedHolonIds (holons : List Holon) : List String :=
  (uniqueHolonIds holons).mergeSort (fun a b => a ≤ b)

def sortModesByNat (modes : List Mode) : List Mode :=
  modes.mergeSort (fun a b => a.toNat ≤ b.toNat)

def dedupModes (modes : List Mode) : List Mode :=
  modes.foldl (fun acc m => if acc.contains m then acc else acc ++ [m]) []

def modeNums (modes : List Mode) : List Nat :=
  (sortModesByNat (dedupModes modes)).map Mode.toNat

def closureModes (closure : Closure) : List Mode :=
  closure.modesRun.filterMap (fun i =>
    if i >= 0 then Mode.ofNat? i.toNat else none)

inductive HolonRefResult where
  | ok (id : String)
  | empty
  | dangling (id : String)
  deriving Repr, Inhabited

def resolveHolonRef (holons : List Holon) (id : Option String) : HolonRefResult :=
  match id with
  | none => .empty
  | some s =>
      if isBlank s then .empty
      else if (holons.any (fun h => h.id == s)) then .ok s
      else .dangling s

def requireHolonDetail (holons : List Holon) (role : String) : HolonRefResult → Option String
  | .ok _ => none
  | .empty => some s!"{role} is empty; it must name a declared holon."
  | .dangling id =>
      some s!"{role} {pyRepr id} is not a declared holon (declared: {pyStringList (sortedHolonIds holons)})."

inductive Severity where
  | error
  | warning
  deriving BEq, Repr, Inhabited

def Severity.label : Severity → String
  | .error => "error"
  | .warning => "warning"

structure Finding where
  module : String
  code : String
  severity : Severity
  subject : String
  detail : String
  deriving Repr, Inhabited

def mkFinding (moduleName : String) (sev : Severity) (code subject detail : String) : Finding :=
  { module := moduleName, code := code, severity := sev, subject := subject, detail := detail }

def pushFinding (fs : List Finding) (f : Finding) : List Finding := fs ++ [f]

def nlError (code subject detail : String) : Finding :=
  mkFinding "nested_loop" .error code subject detail

def nlWarning (code subject detail : String) : Finding :=
  mkFinding "nested_loop" .warning code subject detail

def pmError (code subject detail : String) : Finding :=
  mkFinding "pin_mu" .error code subject detail

def pmWarning (code subject detail : String) : Finding :=
  mkFinding "pin_mu" .warning code subject detail

def indexed {α : Type} (xs : List α) : List (Nat × α) :=
  let rec go (i : Nat) : List α → List (Nat × α)
    | [] => []
    | x :: xs => (i, x) :: go (i + 1) xs
  go 0 xs

def closureById? (closures : List Closure) (id : String) : Option Closure :=
  findLast? (fun c => c.id == id) closures

/-! ### Learning-language approximation for the f4-only soft finding

Case-insensitive word-boundary scan approximating
`\b(learned|learning|updated|updates|revised|new axis|new category|structural
revision|integrated|permanent(?:ly)?)\b` from `nested_loop.py`. -/

def isAsciiWordChar (c : Char) : Bool :=
  let n := c.toNat
  (n >= 48 && n <= 57) || (n >= 65 && n <= 90) || (n >= 97 && n <= 122) || n == 95

def listPrefixOf {α : Type} [BEq α] (needle hay : List α) : Bool :=
  match needle, hay with
  | [], _ => true
  | _ :: _, [] => false
  | n :: ns, h :: hs => n == h && listPrefixOf ns hs

def phraseMatchesAt (needle : List Char) (prev : Option Char) (suffix : List Char) : Bool :=
  if listPrefixOf needle suffix then
    let beforeOk :=
      match prev with
      | none => true
      | some c => !isAsciiWordChar c
    let afterOk :=
      match suffix.drop needle.length with
      | [] => true
      | c :: _ => !isAsciiWordChar c
    beforeOk && afterOk
  else
    false

def scanPhrase (needle : List Char) : Option Char → List Char → Bool
  | _, [] => false
  | prev, c :: cs =>
      if phraseMatchesAt needle prev (c :: cs) then
        true
      else
        scanPhrase needle (some c) cs

def hasPhraseInString (text needle : String) : Bool :=
  scanPhrase (needle.toList.map Char.toLower) none (text.toList.map Char.toLower)

def hasLearningClaimLanguage (text : String) : Bool :=
  let phrases := [
    "learned", "learning", "updated", "updates", "revised", "new axis",
    "new category", "structural revision", "integrated", "permanent", "permanently"
  ]
  phrases.any (fun phrase => hasPhraseInString text phrase)

/-! ### Closure validation -/

def validateClosure (asOf : Option Int) (closure : Closure) (step : ModeStep)
    (stepKind : String) (cycleModes : List Mode) : List Finding := Id.run do
  let cid := closure.id
  let mut fs : List Finding := []
  let closureTs := parseTimestamp closure.«at»
  let stepTs := parseTimestamp step.«at»
  match closureTs with
  | none =>
      fs := pushFinding fs (nlError "InvalidTimestamp" cid
        s!"closure timestamp {pyRepr closure.«at»} is not an ISO date or datetime.")
  | some cts =>
      match asOf with
      | some a =>
          if cts.day > a then
            fs := pushFinding fs (nlError "ClosureAfterCutoff" cid
              s!"closure {cid} is dated {closure.«at»} after the analysis cutoff.")
      | none => pure ()
      match stepTs with
      | some sts =>
          if cts.day != sts.day then
            fs := pushFinding fs (nlError "ClosureTimeMismatch" cid
              s!"closure {cid} is dated {closure.«at»} but its linked {stepKind} step is dated {step.«at»}; use the same date.")
      | none => pure ()

  let modes := closureModes closure
  let residual := closure.residual
  let evidence := nonBlankStrings closure.evidence
  let learning := closure.learning
  let claim := closure.claim

  let missing := dedupModes (modes.filter (fun m => !cycleModes.contains m))
  if !missing.isEmpty then
    fs := pushFinding fs (nlError "ClosureModeNotVisited" cid
      s!"closure {cid} claims mode(s) {pyNatList (modeNums missing)} that were not visited in the linked cycle (visited since the previous rest/wrap: {pyNatList (modeNums cycleModes)}).")

  if evidence.isEmpty then
    fs := pushFinding fs (nlWarning "ClosureWithoutEvidence" cid
      s!"closure {cid} states a claim without any source id in evidence.")

  if stepKind == "rest" then
    if closure.kind != "f4_only" then
      fs := pushFinding fs (nlError "RestClosureMismatch" cid
        s!"rest closes an f(4)-only cycle and must link a closure of kind 'f4_only'; got {pyRepr closure.kind}.")
    else
      if f4OnlyHasF4AndEndsAtF4 modes then
        pure ()
      else
        fs := pushFinding fs (nlError "RestClosureMismatch" cid
          "an f4_only closure must include f(4) and end at f(4).")
      if f4OnlyExcludesLearningModes modes then
        match learning with
        | none => pure ()
        | some _ =>
            fs := pushFinding fs (nlError "F4OnlyClosureIncludesLearning" cid
              "an f4_only closure may not include f(5)-f(7) modes or a learning object; use kind='learning' with a wrap if the cycle ran f(5)-f(7).")
      else
        fs := pushFinding fs (nlError "F4OnlyClosureIncludesLearning" cid
          "an f4_only closure may not include f(5)-f(7) modes or a learning object; use kind='learning' with a wrap if the cycle ran f(5)-f(7).")
      if residual == "present" then
        fs := pushFinding fs (nlError "F4OnlyClosureWithResidual" cid
          "an f4_only closure cannot record residual='present': a known residual requires an f(5)-f(7) learning cycle (or the residual must be recorded as unknown).")
      else if residual == "unknown" then
        pure ()
      if hasLearningClaimLanguage claim then
        fs := pushFinding fs (nlWarning "F4OnlyLearningLanguage" cid
          "the closure is f4_only but its claim uses learning/update language; an f(4)-only close does not establish f(5)-f(7) learning.")
  else
    if closure.kind != "learning" then
      fs := pushFinding fs (nlError "WrapClosureMismatch" cid
        s!"wrap completes an f(7) learning cycle and must link a closure of kind 'learning'; got {pyRepr closure.kind}.")
    else
      if learningClosureShape modes then
        pure ()
      else
        let required : List Mode := [.f4, .f5, .f6, .f7]
        let missingModes := required.filter (fun m => !modes.contains m)
        let missingText :=
          if missingModes.isEmpty then "none"
          else pyNatList (missingModes.map Mode.toNat)
        let lastText :=
          match listLast? modes with
          | some m => toString m.toNat
          | none => "none"
        fs := pushFinding fs (nlError "LearningClosureMissingModes" cid
          s!"a learning closure must include modes 4, 5, 6, 7 and end at f(7); missing={missingText}, last={lastText}.")
      match learning with
      | none =>
          fs := pushFinding fs (nlError "LearningClosureUnsupported" cid
            "a learning closure requires a learning object with f5, f6, f7, revised, and evidence.")
      | some l =>
          let missingFields :=
            (if isBlank l.f5 then ["f5"] else []) ++
            (if isBlank l.f6 then ["f6"] else []) ++
            (if isBlank l.f7 then ["f7"] else []) ++
            (if isBlank l.revised then ["revised"] else [])
          let learningEvidence := nonBlankStrings l.evidence
          if !missingFields.isEmpty || learningEvidence.isEmpty then
            let problems :=
              (if missingFields.isEmpty then []
               else [s!"blank: {pyStringList missingFields}"]) ++
              (if learningEvidence.isEmpty then ["learning.evidence is empty"] else [])
            fs := pushFinding fs (nlError "LearningClosureUnsupported" cid
              s!"a learning closure must state f5 (residual), f6 (new axis), f7 (integration), revised (what changed), and cite evidence; {String.intercalate "; " problems}.")
  return fs

structure StepRunState where
  mode : Option Mode
  stack : List Mode
  visited : List Mode
  wraps : Nat
  linked : List String
  previousAt : Option String
  deriving Repr, Inhabited

def stackTopText (stack : List Mode) : String :=
  match stack with
  | head :: _ => toString head.toNat
  | [] => "None"

def checkHolonCycle (holons : List Holon) (events : List BoundaryEvent)
    (asOf : Option Int) (asOfText : String) (holon : Holon) : List Finding := Id.run do
  let hid := holon.id
  let steps := holon.fCycle.modeHistory
  let closures := holon.fCycle.closures
  let mut fs : List Finding := []

  for (cid, idxs) in duplicateGroups (closures.map (fun c => c.id)) do
    fs := pushFinding fs (nlError "DuplicateId" cid
      s!"closure id {pyRepr cid} appears {idxs.length} times in holon {hid}.")

  if steps.isEmpty then
    fs := pushFinding fs (nlError "EmptyModeHistory" hid
      s!"holon {hid} has no recorded f-cycle history; a start step is required.")
    return fs

  let mut state : StepRunState := {
    mode := none,
    stack := [],
    visited := [],
    wraps := 0,
    linked := [],
    previousAt := none
  }

  for (stepIndex, step) in indexed steps do
    let atValue := step.«at»
    match parseTimestamp atValue with
    | none =>
        fs := pushFinding fs (nlError "InvalidTimestamp" hid
          s!"mode step timestamp {pyRepr atValue} is not an ISO date or datetime.")
    | some ts =>
        match asOf with
        | some a =>
            if ts.day > a then
              fs := pushFinding fs (nlError "HistoryAfterCutoff" hid
                s!"mode step at {atValue} is after the analysis cutoff {asOfText}.")
        | none => pure ()
        match state.previousAt with
        | some prev =>
            match compareTimestamps atValue prev with
            | some cmp =>
                if cmp < 0 then
                  fs := pushFinding fs (nlError "NonMonotonicHistory" hid
                    s!"mode step at {atValue} precedes the previous step; modeHistory must be chronological.")
            | none => pure ()
        | none => pure ()
        state := { state with previousAt := some atValue }

    let rawMode := step.mode
    if rawMode < 0 || rawMode > 7 then
      fs := pushFinding fs (nlError "InvalidStep" hid
        s!"mode must be an integer 0..7; got {rawMode}.")
      continue
    let target : Mode := (Mode.ofNat? rawMode.toNat).getD .f0

    match step.triggerEvent with
    | none => pure ()
    | some trigger =>
        match eventById? events trigger with
        | none =>
            fs := pushFinding fs (nlError "DanglingEventRef" hid
              s!"triggerEvent {pyRepr trigger} is not a declared boundary event.")
        | some event =>
            match compareTimestamps atValue event.«at» with
            | some cmp =>
                if cmp < 0 then
                  fs := pushFinding fs (nlError "ResponsePrecedesEvent" hid
                    s!"mode step at {atValue} precedes the cited boundary event {trigger} at {event.«at»}; a response cannot precede the event it cites.")
            | none => pure ()
            if (holons.any (fun h => h.id == event.toHolon)) &&
                !isAncestorOrSelf holons event.toHolon hid then
              fs := pushFinding fs (nlWarning "TriggerEventNotUpstream" hid
                s!"step cites boundary event {trigger} addressed to {event.toHolon}, which is neither {hid} nor an ancestor of {hid}; verify the event actually reached this holon.")

    if stepIndex == 0 then
      if step.kind != "start" then
        fs := pushFinding fs (nlError "InvalidStartStep" hid
          s!"the first mode step must be kind='start'; got {pyRepr step.kind}.")
      state := { state with mode := some target, visited := [target] }
      continue

    match step.kind with
    | "start" =>
        fs := pushFinding fs (nlError "InvalidStartStep" hid
          "kind='start' may only appear as the first mode step.")
        state := { state with mode := some target, visited := target :: state.visited }
    | "ascend" =>
        match state.mode with
        | some m =>
            let s : StackState := { mode := m, stack := state.stack, visited := state.visited }
            match applyStep? s .ascend target with
            | some s' =>
                state := { state with mode := some s'.mode, stack := s'.stack, visited := s'.visited }
            | none =>
                fs := pushFinding fs (nlError "InvalidAscend" hid
                  s!"ascend from f({modeNumText state.mode}) to f({rawMode}); an ascend must move to the next mode, and f(7) must wrap or descend rather than ascend.")
                state := { state with mode := some target, visited := target :: state.visited }
        | none =>
            fs := pushFinding fs (nlError "InvalidAscend" hid
              s!"ascend from f({modeNumText state.mode}) to f({rawMode}); an ascend must move to the next mode, and f(7) must wrap or descend rather than ascend.")
            state := { state with mode := some target, visited := target :: state.visited }
    | "descend" =>
        match state.mode with
        | some m =>
            let s : StackState := { mode := m, stack := state.stack, visited := state.visited }
            match applyStep? s .descend target with
            | some s' =>
                state := { state with mode := some s'.mode, stack := s'.stack, visited := s'.visited }
            | none =>
                fs := pushFinding fs (nlError "InvalidDescend" hid
                  s!"descend from f({modeNumText state.mode}) to f({rawMode}); a descent must enter an earlier mode.")
                state := { state with mode := some target, stack := m :: state.stack,
                                      visited := target :: state.visited }
        | none =>
            fs := pushFinding fs (nlError "InvalidDescend" hid
              s!"descend from f({modeNumText state.mode}) to f({rawMode}); a descent must enter an earlier mode.")
            state := { state with mode := some target, visited := target :: state.visited }
        if isBlankOption step.triggerEvent && isBlankOption step.reason then
          fs := pushFinding fs (nlError "DescentWithoutTrigger" hid
            "a descend step must cite a triggerEvent or give a reason for re-entering an earlier mode.")
    | "return" =>
        let s : StackState := {
          mode := (match state.mode with | some m => m | none => .f0),
          stack := state.stack, visited := state.visited
        }
        match applyStep? s .return target with
        | some s' =>
            state := { state with mode := some s'.mode, stack := s'.stack, visited := s'.visited }
        | none =>
            if state.stack.isEmpty then
              fs := pushFinding fs (nlError "InvalidReturn" hid
                "return without a matching open descent.")
            else
              fs := pushFinding fs (nlError "InvalidReturn" hid
                s!"return to f({rawMode}) does not match the saved enclosing mode f({stackTopText state.stack}).")
            state := { state with mode := some target, visited := target :: state.visited }
    | "rest" =>
        if state.mode != some .f4 then
          fs := pushFinding fs (nlError "InvalidRest" hid
            s!"rest closes an f(4)-only cycle and must start from f(4); current mode is f({modeNumText state.mode}).")
        if target != .f0 then
          fs := pushFinding fs (nlError "InvalidRest" hid
            s!"rest must land at f(0); got f({rawMode}).")
        if !state.stack.isEmpty then
          fs := pushFinding fs (nlError "UnclosedDescent" hid
            s!"rest at f({modeNumText state.mode}) while a descent to f({stackTopText state.stack}) is still open; close the descent with return or re-ascend first.")
        match step.closureId with
        | none =>
            fs := pushFinding fs (nlError "RestRequiresClosure" hid
              "a rest step must link a closureId (the f4_only closure of this cycle).")
        | some cid =>
            if isBlank cid then
              fs := pushFinding fs (nlError "RestRequiresClosure" hid
                "a rest step must link a closureId (the f4_only closure of this cycle).")
            else
              match closureById? closures cid with
              | none =>
                  fs := pushFinding fs (nlError "DanglingClosureRef" hid
                    s!"closureId {pyRepr cid} is not a closure declared on holon {hid}.")
              | some closure =>
                  if !state.linked.contains cid then
                    state := { state with linked := cid :: state.linked }
                  fs := fs ++ validateClosure asOf closure step "rest" state.visited
        state := { state with mode := some .f0, stack := [], visited := [.f0] }
    | "wrap" =>
        if state.mode != some .f7 then
          fs := pushFinding fs (nlError "InvalidWrap" hid
            s!"wrap completes an f(7) learning cycle and must start from f(7); current mode is f({modeNumText state.mode}).")
        if target != .f0 then
          fs := pushFinding fs (nlError "InvalidWrap" hid
            s!"wrap must land at f(0); got f({rawMode}).")
        if !state.stack.isEmpty then
          fs := pushFinding fs (nlError "UnclosedDescent" hid
            s!"wrap at f({modeNumText state.mode}) while a descent to f({stackTopText state.stack}) is still open; return to f(7) before wrapping.")
        match step.closureId with
        | none =>
            fs := pushFinding fs (nlError "WrapRequiresClosure" hid
              "a wrap step must link a closureId (the learning closure of this cycle).")
        | some cid =>
            if isBlank cid then
              fs := pushFinding fs (nlError "WrapRequiresClosure" hid
                "a wrap step must link a closureId (the learning closure of this cycle).")
            else
              match closureById? closures cid with
              | none =>
                  fs := pushFinding fs (nlError "DanglingClosureRef" hid
                    s!"closureId {pyRepr cid} is not a closure declared on holon {hid}.")
              | some closure =>
                  if !state.linked.contains cid then
                    state := { state with linked := cid :: state.linked }
                  fs := fs ++ validateClosure asOf closure step "wrap" state.visited
        state := { state with mode := some .f0, stack := [], visited := [.f0],
                                wraps := state.wraps + 1 }
    | _ =>
        fs := pushFinding fs (nlError "InvalidStepKind" hid
          s!"unknown mode step kind {pyRepr step.kind}; expected one of start, ascend, descend, return, rest, wrap.")
        state := { state with mode := some target, visited := target :: state.visited }

  for cid in uniqueClosureIds closures do
    if !state.linked.contains cid then
      fs := pushFinding fs (nlError "UnlinkedClosure" cid
        s!"closure {cid} is not linked from any rest or wrap step of holon {hid}; every closure must be the closure of exactly one rest/wrap.")

  match listLast? steps with
  | none => pure ()
  | some lastStep =>
      let lastModeRaw := lastStep.mode
      if holon.fCycle.currentMode != lastModeRaw then
        fs := pushFinding fs (nlError "CurrentModeMismatch" hid
          s!"currentMode is {holon.fCycle.currentMode} but the last modeHistory mode is {lastModeRaw}; currentMode must equal the last recorded mode.")
      match holon.fCycle.cycleCount with
      | some declared =>
          if declared != Int.ofNat state.wraps then
            fs := pushFinding fs (nlError "CycleCountMismatch" hid
              s!"cycleCount is {declared} but {state.wraps} wrap transition(s) are recorded; cycleCount counts completed f(0)-f(7) cycles.")
      | none => pure ()
      let isSnapshot := lastModeRaw != 0 || !state.stack.isEmpty
      match holon.fCycle.cycleStatus with
      | none => pure ()
      | some status =>
          if status != "open" && status != "dormant" && status != "closed" then
            fs := pushFinding fs (nlError "InvalidCycleStatus" hid
              s!"cycleStatus is {pyRepr status}; expected one of open, dormant, closed, or omit it.")
          else if status == "closed" && isSnapshot then
            fs := pushFinding fs (nlError "CycleStatusMismatch" hid
              s!"cycleStatus is 'closed' but {hid} is at {modeLabelOfInt lastModeRaw} at the cutoff with no rest/wrap closure.")
          else if (status == "open" || status == "dormant") && !isSnapshot then
            fs := pushFinding fs (nlError "CycleStatusMismatch" hid
              s!"cycleStatus is {pyRepr status} but {hid} is at rest (f(0), empty descent stack) at the cutoff; use 'closed' or omit cycleStatus.")

      let residualPresent := closures.filter (fun c => c.residual == "present")
      let hasLearning := closures.any (fun c => c.kind == "learning")
      match residualPresent with
      | closure :: _ =>
          if !hasLearning then
            fs := pushFinding fs (nlWarning "UnresolvedResidual" closure.id
              s!"holon {hid} records a present residual in closure {closure.id} but has no learning closure (f5-f7) addressing it; a residual cannot be closed by f(4) alone.")
      | [] => pure ()
  return fs

def checkNestedLoop (payload : Payload) : List Finding := Id.run do
  let caseInfo := payload.«case»
  let holons := payload.holons
  let events := payload.boundaryEvents
  let asOf := parseDay caseInfo.asOf
  let asOfText := caseInfo.asOf
  let mut fs : List Finding := []

  if caseInfo.clockPolicy != "local-tempos" then
    fs := pushFinding fs (nlError "CentralClockDeclared" "case"
      s!"clockPolicy is {pyRepr caseInfo.clockPolicy}; EC requires local tempos with no central clock (use 'local-tempos').")

  for (hid, idxs) in duplicateGroups (holons.map (fun h => h.id)) do
    fs := pushFinding fs (nlError "DuplicateId" hid
      s!"holon id {pyRepr hid} appears {idxs.length} times (indices {pyNatList idxs}).")

  for holon in holons do
    match holon.parent with
    | none => pure ()
    | some parent =>
        if parent == holon.id then
          fs := pushFinding fs (nlError "HolonCycle" holon.id
            s!"holon {holon.id} is its own parent.")
        else if !(holons.any (fun h => h.id == parent)) then
          fs := pushFinding fs (nlError "DanglingHolonRef" holon.id
            s!"parent {pyRepr parent} is not a declared holon.")

  for hid in uniqueHolonIds holons do
    if chainLoops holons hid then
      fs := pushFinding fs (nlError "HolonCycle" hid
        s!"holon {hid} sits on a parent cycle; the holon tree must be acyclic.")

  let roots := (uniqueHolonIds holons).filter (fun id => (parentOf holons id).isNone)
  if roots.isEmpty then
    fs := pushFinding fs (nlError "NoRoot" "holons"
      "no root holon (parent=null) is declared.")
  else if roots.length > 1 then
    fs := pushFinding fs (nlError "MultipleRoots" "holons"
      s!"exactly one root (the macrosystem) is required; found roots {pyStringList roots}.")

  let msId := payload.macrosystemicConsensus.msHolon
  if !(holons.any (fun h => h.id == msId)) then
    fs := pushFinding fs (nlError "DanglingHolonRef" msId
      s!"msHolon {pyRepr msId} is not a declared holon.")
  else
    match parentOf holons msId with
    | some parent =>
        fs := pushFinding fs (nlError "MsHolonNotRoot" msId
          s!"msHolon {msId} has parent {parent}; the macrosystem must be the unique root.")
    | none =>
        if roots.length == 1 then
          match roots with
          | root :: _ =>
              if root != msId then
                fs := pushFinding fs (nlError "MsHolonNotRoot" msId
                  s!"msHolon {msId} is not the unique root {root}.")
          | [] => pure ()

  let mut periods : List Float := []
  for holon in holons do
    let period := holon.tempo.periodHours
    periods := periods ++ [period]
    match holon.parent with
    | none => pure ()
    | some parentId =>
        match holonById? holons parentId with
        | none => pure ()
        | some parentHolon =>
            if holon.level >= parentHolon.level then
              fs := pushFinding fs (nlError "LevelOrderViolation" holon.id
                s!"child {holon.id} level {holon.level} must be lower than parent {parentHolon.id} level {parentHolon.level}; the root is the highest level and level 0 is the lowest analyzed holon.")
            else if parentHolon.level != holon.level + 1 then
              fs := pushFinding fs (nlWarning "LevelGap" holon.id
                s!"child {holon.id} level {holon.level} is not one rung below parent level {parentHolon.level}; levels normally decrease by 1 per rung.")
            let parentPeriod := parentHolon.tempo.periodHours
            if parentPeriod < period then
              fs := pushFinding fs (nlError "TempoInversion" holon.id
                s!"parent {parentHolon.id} period {parentPeriod}h is faster than child {holon.id} period {period}h; higher holons must not be faster than their children.")
            else if parentPeriod == period then
              fs := pushFinding fs (nlWarning "TempoCollapse" holon.id
                s!"parent {parentHolon.id} and child {holon.id} share period {period}h; the tempos are not differentiated (check for a de facto shared clock).")

  if holons.length >= 2 then
    match periods with
    | first :: _ =>
        if periods.all (fun p => p == first) then
          fs := pushFinding fs (nlWarning "NoAsyncTempo" "holons"
            "all holons declare the same tempo period; the model then has no asynchronous tempo difference across levels.")
    | [] => pure ()

  for (eid, idxs) in duplicateGroups (events.map (fun e => e.id)) do
    fs := pushFinding fs (nlError "DuplicateId" eid
      s!"boundary event id {pyRepr eid} appears {idxs.length} times (indices {pyNatList idxs}).")

  for event in events do
    let eid := event.id
    match parseTimestamp event.«at» with
    | none =>
        fs := pushFinding fs (nlError "InvalidTimestamp" eid
          s!"event timestamp {pyRepr event.«at»} is not an ISO date or datetime.")
    | some ts =>
        match asOf with
        | some a =>
            if ts.day > a then
              fs := pushFinding fs (nlError "EventAfterCutoff" eid
                s!"boundary event {eid} is dated {event.«at»} after the analysis cutoff {asOfText}.")
        | none => pure ()

    let toRes := resolveHolonRef holons (some event.toHolon)
    match requireHolonDetail holons "toHolon" toRes with
    | some detail =>
        fs := pushFinding fs (nlError "DanglingHolonRef" eid detail)
    | none => pure ()
    let toOk : Option String :=
      match toRes with
      | .ok id => some id
      | _ => none

    let mut fromOk : Option String := none
    match event.fromHolon with
    | none => pure ()
    | some fromRaw =>
        let fromRes := resolveHolonRef holons (some fromRaw)
        match requireHolonDetail holons "fromHolon" fromRes with
        | some detail =>
            fs := pushFinding fs (nlError "DanglingHolonRef" eid detail)
        | none => pure ()
        fromOk :=
          match fromRes with
          | .ok id => some id
          | _ => none

    match toOk, fromOk with
    | some toId, some fromId =>
        if fromId == toId then
          fs := pushFinding fs (nlError "EventDoesNotAscend" eid
            s!"boundary event {eid} stays at {toId}; it must ascend to a higher holon.")
        else if !isAncestor holons toId fromId then
          fs := pushFinding fs (nlError "EventDoesNotAscend" eid
            s!"boundary event {eid} goes from {fromId} to {toId}, but {toId} is not an ancestor of {fromId}; 现象 must ascend to a higher holon.")
    | _, _ => pure ()

  for holon in holons do
    fs := fs ++ checkHolonCycle holons events asOf asOfText holon
  return fs

def sortStrings (xs : List String) : List String :=
  xs.mergeSort (fun a b => a ≤ b)

def optionText : Option String → String
  | none => "None"
  | some s => s

def checkPinMu (payload : Payload) : List Finding := Id.run do
  let entries := payload.pinMu
  let holons := payload.holons
  let coreId := payload.stabilityGradient.coreSelectorHolon
  let coreOk := holons.any (fun h => h.id == coreId)
  let mut fs : List Finding := []

  for (pid, idxs) in duplicateGroups (entries.map (fun p => p.id)) do
    fs := pushFinding fs (pmError "DuplicateId" pid
      s!"pin-mu id {pyRepr pid} appears {idxs.length} times (indices {pyNatList idxs}).")

  for entry in entries do
    let pid := entry.id
    let selected := nonBlankStrings entry.selected
    let rejected := nonBlankStrings entry.rejected
    let pending := nonBlankStrings entry.pending
    let evidence := nonBlankStrings entry.evidence
    let criterionEvidence := evidenceOf? entry.criterionEvidence
    let captureEvidence := nonBlankStrings entry.capture.evidence

    if isBlankOption entry.selector then
      fs := pushFinding fs (pmError "NoSelector" pid
        "no selector (牝) is named; a pin-mu selection requires a stable core or named selector that chooses the variation.")

    let mut selectorHolon : Option String := none
    match entry.selectorHolon with
    | some raw =>
        let res := resolveHolonRef holons (some raw)
        match requireHolonDetail holons "selectorHolon" res with
        | some detail =>
            fs := pushFinding fs (pmError "DanglingHolonRef" pid detail)
        | none => pure ()
        selectorHolon :=
          match res with
          | .ok id => some id
          | _ => none
    | none =>
        match entry.selector with
        | some sel =>
            if holons.any (fun h => h.id == sel) then
              selectorHolon := some sel
        | none => pure ()

    let mut selecteeHolon : Option String := none
    match entry.selecteeHolon with
    | some raw =>
        let res := resolveHolonRef holons (some raw)
        match requireHolonDetail holons "selecteeHolon" res with
        | some detail =>
            fs := pushFinding fs (pmError "DanglingHolonRef" pid detail)
        | none => pure ()
        selecteeHolon :=
          match res with
          | .ok id => some id
          | _ => none
    | none => pure ()

    let sameSelectorText :=
      match entry.selector with
      | some sel =>
          !isBlank sel && !isBlank entry.selectee &&
            pyStrip sel == pyStrip entry.selectee
      | none => false
    let sameSelectorHolon :=
      match selectorHolon, selecteeHolon with
      | some a, some b => a == b
      | _, _ => false
    if sameSelectorText || sameSelectorHolon then
      fs := pushFinding fs (pmError "SelectorIsSelectee" pid
        "the selector and the selectee are the same entity; a variation cannot select itself as the stable core.")

    if isBlankOption entry.criterion then
      if entry.outcome != "unknown" then
        fs := pushFinding fs (pmError "SelectionWithoutCriterion" pid
          "a selection outcome is recorded without a stated criterion; the selector must say by what standard the variation was judged.")
    else if criterionEvidence.isEmpty then
      fs := pushFinding fs (pmWarning "CriterionWithoutEvidence" pid
        "the selection criterion is stated but cites no source; record the basis for the criterion (normative criteria may be marked as such in the criterion text).")

    let allOutcomeItems := uniqueStrings (selected ++ rejected ++ pending)
    for item in allOutcomeItems do
      let names :=
        (selected.filter (fun x => x == item)).map (fun _ => "selected") ++
        (rejected.filter (fun x => x == item)).map (fun _ => "rejected") ++
        (pending.filter (fun x => x == item)).map (fun _ => "pending")
      if names.length > 1 then
        let uniqueNames := sortStrings (uniqueStrings names)
        fs := pushFinding fs (pmError "OverlappingSelectionOutcome" pid
          s!"selectee {pyRepr item} appears in more than one outcome list: {pyStringList uniqueNames}.")

    let selecteeText := entry.selectee
    if entry.outcome == "selected" then
      if !(selected.contains selecteeText) then
        fs := pushFinding fs (pmError "UnclassifiedSelectee" pid
          s!"outcome is 'selected' but the focal selectee {pyRepr selecteeText} is not in the selected list.")
    else if entry.outcome == "rejected" then
      if !(rejected.contains selecteeText) then
        fs := pushFinding fs (pmError "UnclassifiedSelectee" pid
          s!"outcome is 'rejected' but the focal selectee {pyRepr selecteeText} is not in the rejected list.")
    else if entry.outcome == "pending" then
      if !(pending.contains selecteeText) then
        fs := pushFinding fs (pmError "UnclassifiedSelectee" pid
          s!"outcome is 'pending' but the focal selectee {pyRepr selecteeText} is not in the pending list.")
    else if entry.outcome == "mixed" then
      let nonEmptyCount :=
        (if selected.isEmpty then 0 else 1) + (if rejected.isEmpty then 0 else 1) +
          (if pending.isEmpty then 0 else 1)
      if nonEmptyCount < 2 then
        fs := pushFinding fs (pmError "OutcomeListMismatch" pid
          "outcome is 'mixed' but fewer than two outcome lists are non-empty; a mixed outcome needs at least one selection and one rejection/pending.")
      if !(selected.contains selecteeText || rejected.contains selecteeText ||
          pending.contains selecteeText) then
        fs := pushFinding fs (pmError "UnclassifiedSelectee" pid
          s!"outcome is 'mixed' but the focal selectee {pyRepr selecteeText} is not classified in any outcome list.")

    if entry.outcome != "unknown" && evidence.isEmpty then
      fs := pushFinding fs (pmError "SelectionWithoutEvidence" pid
        "a selection outcome is recorded without any source id in evidence; cite the record that shows the criterion was applied.")

    match theoryById? payload.corePeriphery.theories selecteeText with
    | some theory =>
        let contradiction : Option String :=
          if entry.outcome == "selected" && theory.state == "rejected" then
            some "outcome 'selected' but the theory state is 'rejected'"
          else if entry.outcome == "rejected" && theory.state == "integrated" then
            some "outcome 'rejected' but the theory state is 'integrated'"
          else if entry.outcome == "pending" && theory.state == "integrated" then
            some "outcome 'pending' but the theory state is 'integrated'"
          else none
        match contradiction with
        | some text =>
            fs := pushFinding fs (pmError "SelectorStateContradiction" pid
              s!"selectee {pyRepr selecteeText} contradicts corePeriphery.theories: {text}.")
        | none => pure ()
    | none => pure ()

    if entry.direction == "variation_selects_core" then
      if evidence.isEmpty then
        fs := pushFinding fs (pmError "UnsupportedSelectionFinding" pid
          "a selector inversion is recorded without evidence.")
      else
        fs := pushFinding fs (pmWarning "SelectorInversion" pid
          "the direction of selection is recorded as variation_selects_core: the selectee selects or captures the core. This is a case finding to carry into the analysis, not a kernel error.")

    if entry.capture.status == "observed" then
      if captureEvidence.isEmpty then
        fs := pushFinding fs (pmError "UnsupportedSelectionFinding" pid
          "selector capture is recorded as observed without evidence.")
      else
        fs := pushFinding fs (pmWarning "SelectorCapture" pid
          "selector capture is recorded as observed: the selectee or another party controls the selector's criterion or decision. Carry this into the analysis.")
    else if entry.capture.status == "not_observed" then
      if isBlankOption entry.capture.basis && isBlankOption entry.capture.note then
        fs := pushFinding fs (pmWarning "CaptureAssuranceUnsupported" pid
          "capture is recorded as not observed but neither capture.basis nor capture.note says what was checked; citing sources alone is not treated as assurance of an absence. State the check (channels, appointments, funding, information flows).")

    let selectorHolonOk :=
      match selectorHolon with
      | some id => holons.any (fun h => h.id == id)
      | none => false
    let isCore :=
      coreOk && selectorHolonOk &&
        (match selectorHolon with | some id => id == coreId | none => false)
    let selectorIsStrictDescendant :=
      match selectorHolon with
      | some id =>
          coreOk && selectorHolonOk && id != coreId && isAncestor holons coreId id
      | none => false
    let isDescendant := coreOk && selectorHolonOk && selectorIsStrictDescendant

    match entry.selectorScope with
    | some "core" =>
        if coreOk && selectorHolonOk && !isCore then
          fs := pushFinding fs (pmError "SelectorScopeMismatch" pid
            s!"selectorScope is 'core' but selectorHolon is {optionText selectorHolon}, not the declared stability-gradient core {coreId}.")
    | some "delegated" =>
        if !selectorHolonOk then
          fs := pushFinding fs (pmWarning "SelectorScopeUnspecified" pid
            "selectorScope is 'delegated' but no selectorHolon is given; the delegation from the declared core cannot be checked.")
        else if coreOk && !isDescendant then
          fs := pushFinding fs (pmError "SelectorScopeMismatch" pid
            s!"selectorScope is 'delegated' but selectorHolon {optionText selectorHolon} is not a descendant of the declared core {coreId}.")
    | some "external" =>
        if coreOk && selectorHolonOk && (isCore || isDescendant) then
          fs := pushFinding fs (pmError "SelectorScopeMismatch" pid
            s!"selectorScope is 'external' but selectorHolon {optionText selectorHolon} is the declared core {coreId} or a descendant of it.")
    | _ =>
        if selectorHolonOk && coreOk then
          if !isCore && !isDescendant then
            fs := pushFinding fs (pmWarning "SelectorOutsideDeclaredCore" pid
              s!"selector {optionText selectorHolon} is neither the declared stability-gradient core {coreId} nor a descendant of it; verify that this is a delegated nested selection rather than a competing selector.")
        else if selectorHolon.isNone then
          fs := pushFinding fs (pmWarning "SelectorScopeUnspecified" pid
            "no selectorHolon and no selectorScope is given; state selectorScope ('core', 'delegated', or 'external') so the selector's relation to the declared core can be checked. An external selector may leave selectorHolon null and set selectorScope='external'.")
  return fs

/-! ## 5. Output and CLI -/

def findingToOJson (f : Finding) : OJson :=
  .obj [
    ("module", .str f.module),
    ("code", .str f.code),
    ("severity", .str f.severity.label),
    ("subject", .str f.subject),
    ("detail", .str f.detail)
  ]

def resultToOJson (findings : List Finding) : OJson :=
  let hard := (findings.filter (fun f => f.severity == .error)).length
  let soft := (findings.filter (fun f => f.severity == .warning)).length
  let status :=
    if hard > 0 then "findings"
    else if soft > 0 then "warnings"
    else "clean"
  .obj [
    ("kernel", .str "EC Kernel (Lean core)"),
    ("version", .str "0.2.0"),
    ("scope", .arr [.str "nested_loop", .str "pin_mu"]),
    ("schemaVersion", .str "0.2"),
    ("findings", .arr (findings.map findingToOJson)),
    ("counts", .obj [("hardErrors", .nat hard), ("softWarnings", .nat soft)]),
    ("structuralStatus", .str status)
  ]

def usageText : String :=
  "Usage:\n" ++
  "  lean --run kernel/ec/ECChecker.lean <payload.json>\n" ++
  "  lean --run kernel/ec/ECChecker.lean check <payload.json>\n" ++
  "\n" ++
  "Scope: nested_loop and pin_mu only. Other EC modules remain Python.\n" ++
  "Exit codes: 0 clean/warnings, 1 hard findings, 2 usage/read/JSON/schema error."

def checkFile (path : String) : IO (Except String (List Finding)) := do
  try
    let raw ← IO.FS.readFile path
    match Json.parse raw with
    | .error err => pure (.error s!"{path}: JSON parse error: {err}")
    | .ok json =>
        match fromJson? (α := Payload) json with
        | .error err => pure (.error s!"{path}: payload schema mismatch: {err}")
        | .ok payload =>
            pure (.ok (checkNestedLoop payload ++ checkPinMu payload))
  catch e =>
    pure (.error s!"{path}: cannot read file: {e}")

def runCli (args : List String) : IO Unit := do
  let path? :=
    match args with
    | [path] => some path
    | ["check", path] => some path
    | _ => none
  match path? with
  | none =>
      IO.eprintln usageText
      IO.Process.exit 2
  | some path =>
      match ← checkFile path with
      | .error msg =>
          IO.eprintln msg
          IO.Process.exit 2
      | .ok findings =>
          IO.println (OJson.render (resultToOJson findings))
          let hard := (findings.filter (fun f => f.severity == .error)).length
          if hard > 0 then
            IO.Process.exit 1

/-! ## 6. Honest scope note

This module implements the nested asynchronous f-cycle and pin-mu findings only.
It deliberately emits no gap-register entries.  The stability-gradient,
core-periphery, De-Yi, macrosystemic-consensus and evidence-discipline checks,
plus schema validation, gaps, briefs, and the ledger, stay in Python. -/

end ECLean

/-- `lean --run kernel/ec/ECChecker.lean ...` entry point. -/
def main (args : List String) : IO Unit :=
  ECLean.runCli args
