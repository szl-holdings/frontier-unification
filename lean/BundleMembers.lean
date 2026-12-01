import Lean.Data.Json

namespace Frontier.Bundle

/-- A member of an already measured and canonically ordered inventory. -/
structure Member where
  path : String
  bytes : Nat
  sha256 : String
  deriving DecidableEq, Lean.FromJson

/-- Compare each whole entry and require the lists to end together. -/
def compareMembers : List Member → List Member → Bool
  | [], [] => true
  | e :: es, a :: as => decide (e = a) && compareMembers es as
  | _, _ => false

/-- Soundness and completeness for these finite input lists. -/
theorem compareMembers_iff (expected observed : List Member) :
    compareMembers expected observed = true ↔ expected = observed := by
  induction expected generalizing observed with
  | nil => cases observed <;> simp [compareMembers]
  | cons e es ih => cases observed <;> simp [compareMembers, ih]

structure Comparison where
  expected : List Member
  observed : List Member
  deriving Lean.FromJson

end Frontier.Bundle

/-- Print the Boolean verdict for a JSON file containing expected and observed arrays. -/
def main (args : List String) : IO UInt32 := do
  let [path] := args | IO.eprintln "usage: BundleMembers INPUT.json"; return 2
  let contents ← try IO.FS.readFile path catch err =>
    IO.eprintln (toString err)
    return 2
  match (Lean.Json.parse contents).bind (Lean.fromJson? (α := Frontier.Bundle.Comparison)) with
  | .error err =>
    IO.eprintln err
    return 2
  | .ok input =>
    let accepted := Frontier.Bundle.compareMembers input.expected input.observed
    IO.println (if accepted then "true" else "false")
    return if accepted then 0 else 1
