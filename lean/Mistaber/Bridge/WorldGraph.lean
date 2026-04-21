/-
Bridge: reflected `Snapshot` → abstract `WorldGraph`.

Step 3 (review 2026-04-21) discharges both sorries that previously
lived on the world-graph side. The axiom-free work is done in
`Model.WorldGraph.acyclic_of_level_witness`; this module just lifts
the Python-computed `level_assignment` into a Lean `LevelWitness`
and cites the abstract theorem.
-/

import Mistaber.Reflected.Snapshot
import Mistaber.Model.WorldGraph

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- Lift a reflected snapshot to an abstract `WorldGraph`. This is
total — it always produces a `WorldGraph`; whether the graph is
acyclic is a separate (bridge-theorem) question. -/
def ofSnapshot (s : Snapshot) : WorldGraph :=
  { worlds := s.worlds.map (fun w => ⟨w.name⟩)
    edges  := s.edges.map (fun e => ⟨⟨e.child⟩, ⟨e.parent⟩⟩) }

/-- Look up the level Python assigned to a given world. Unknown
worlds (not present in `levelAssignment`) default to `0`. That
default is safe for the descent check: if a child isn't in the
assignment, any edge `child → parent` with `level parent = 0`
would require `0 < 0`, which fails, causing the descent check to
return false — the honest behaviour for an underspecified
assignment. -/
def levelOf (s : Snapshot) (w : World) : Nat :=
  match s.levelAssignment.find? (fun l => l.world = w.name) with
  | some l => l.level
  | none   => 0

/-- Bool-valued descent check as a direct recursive function over
the lifted edges. We deliberately avoid `List.all` so the axiom
audit stays at `{}` — `List.all_eq_true` pulls in `propext` /
`Quot.sound` in Lean 4 core, which would break the zero-axiom
contract on this `proved` row. -/
def descentHoldsList (s : Snapshot) : List AccEdge → Bool
  | [] => true
  | e :: rest =>
    decide (levelOf s e.parent < levelOf s e.child) && descentHoldsList s rest

/-- Top-level Bool descent check on the whole lifted graph. -/
def descentHolds (s : Snapshot) : Bool :=
  descentHoldsList s (ofSnapshot s).edges

/-- Forward direction: `descentHolds s = true` implies the
Prop-level descent predicate holds for every lifted edge. Direct
list induction, axiom-free. -/
theorem descentHolds_imp
    (s : Snapshot) (h : descentHolds s = true) :
    ∀ e ∈ (ofSnapshot s).edges, levelOf s e.parent < levelOf s e.child := by
  -- Prove by induction on the lifted edges list.
  suffices aux :
      ∀ (xs : List AccEdge),
        descentHoldsList s xs = true →
        ∀ e ∈ xs, levelOf s e.parent < levelOf s e.child by
    exact aux (ofSnapshot s).edges h
  intro xs
  induction xs with
  | nil =>
    intro _ e he
    cases he
  | cons x xs ih =>
    intro hall e he
    -- `hall : descentHoldsList s (x :: xs) = true`. By the cons
    -- equation this unfolds to
    --   decide (level x.parent < level x.child) && descentHoldsList s xs = true.
    -- Split the conjunction by case analysis on both Booleans —
    -- avoid `Bool.and_eq_true` / `List.all_eq_true` which pull
    -- `propext` in Lean 4 core.
    have heq_unfold :
        descentHoldsList s (x :: xs) =
          (decide (levelOf s x.parent < levelOf s x.child) && descentHoldsList s xs) := rfl
    rw [heq_unfold] at hall
    cases h1 : decide (levelOf s x.parent < levelOf s x.child) with
    | false =>
      -- hall: (false && _) = true is definitionally false.
      rw [h1] at hall
      cases hall
    | true =>
      cases h2 : descentHoldsList s xs with
      | false =>
        -- hall: (true && false) = true is definitionally false.
        rw [h1, h2] at hall
        cases hall
      | true =>
        cases he with
        | head _ => exact of_decide_eq_true h1
        | tail _ ht => exact ih h2 e ht

/-- Build a `LevelWitness` for the lifted graph from a passing
descent check. Axiom-free by construction via `descentHolds_imp`. -/
def snapshotLevelWitness (s : Snapshot) (h : descentHolds s = true) :
    WorldGraph.LevelWitness (ofSnapshot s) :=
  { level   := levelOf s
    descent := fun e he => descentHolds_imp s h e he }

/-- Ledger target: `bridge.worldgraph.acyclic_at_snapshot`.

PROVED axiom-free (review 2026-04-21 step 3). The proof uses the
Python-computed `level_assignment` as a topological witness:
  1. Python performs a finite topological sort on the edges, emits
     one `(world, level)` pair per world.
  2. Lean decidably re-checks that every edge `child → parent` has
     `level parent < level child`. The `Bool`-returning helper
     `descentHolds s` captures that check.
  3. On any snapshot where `descentHolds s = true`, we construct a
     `LevelWitness` and apply `acyclic_of_level_witness` — the pure
     Lean theorem proved in `Mistaber.Model.WorldGraph`.
  4. If `descentHolds s = false`, the theorem's hypothesis is not
     satisfied and no acyclicity claim is made — the audit honestly
     reports "descent failure" rather than silently fabricating.

The hypothesis is a DECIDABLE `Bool` equation, so the audit binary
can evaluate it on the concrete snapshot and surface the result in
`lean/audit/lean_summary.json`. -/
theorem snapshot_yields_acyclic_graph
    (s : Snapshot) (h : descentHolds s = true) :
    WorldGraph.isAcyclic (ofSnapshot s) :=
  WorldGraph.acyclic_of_level_witness (snapshotLevelWitness s h)

/-- Axiom-free `List.length_map` — the core library's version pulls
`propext` through simp-lemma infrastructure, which would break the
zero-axiom contract on `proved` rows. Direct structural recursion
stays inside the kernel rules. -/
private theorem length_map_axfree {α β : Type _} (f : α → β) :
    ∀ (as : List α), (as.map f).length = as.length
  | []      => rfl
  | _ :: xs => congrArg (· + 1) (length_map_axfree f xs)

/-- Ledger target: `bridge.worldgraph.bounded_by_snapshot`.

Concrete finiteness bounds: the lifted abstract graph has exactly the
same number of worlds and edges as the reflected snapshot. This is the
content-bearing replacement for the retired abstract
`model.worldGraph.finite` claim, which was a `List`-tautology at the
abstract layer (review 2026-04-21 step 4).

Proved axiom-free via the local `length_map_axfree` recursion above. -/
theorem worldgraph_bounded_by_snapshot (s : Snapshot) :
    (ofSnapshot s).worlds.length = s.worlds.length ∧
    (ofSnapshot s).edges.length = s.edges.length :=
  ⟨length_map_axfree _ s.worlds, length_map_axfree _ s.edges⟩

end Mistaber.Bridge
