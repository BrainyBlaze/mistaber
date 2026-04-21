/-
Abstract world graph — §5 of the Lean formalization spec.

A world graph is a finite directed graph whose nodes are Kripke worlds
and whose edges are accessibility relations. This module defines the
graph abstractly. The reflected model in `Mistaber.Reflected.Snapshot`
loads a concrete instance from the normalized repo snapshot, and
`Mistaber.Bridge.WorldGraph` connects the two.

Scope: mirrors the accessibility semantics in
`mistaber/ontology/worlds/kripke_rules.lp` without committing yet to the
specific edge set. The theorems below are statements of intent; each is
linked to a ledger entry with status `blocked-by-bridge` until discharged.
-/

namespace Mistaber.Model

/-- A world identifier — abstract. Concrete worlds such as `mechaber`,
`rema`, `base` are introduced via the reflected snapshot, not fixed here. -/
structure World where
  name : String
deriving BEq, Hashable, Repr, DecidableEq

/-- An accessibility edge between two worlds. Direction reflects "child
inherits from parent" in the Kripke sense. -/
structure AccEdge where
  child  : World
  parent : World
deriving BEq, Hashable, Repr, DecidableEq

/-- A finite world graph: finitely many worlds and finitely many edges.
We carry the vertex set explicitly so membership checks are decidable
without needing a global world universe. -/
structure WorldGraph where
  worlds : List World
  edges  : List AccEdge
deriving Repr

namespace WorldGraph

/-- `reachable g c a` = there is a (possibly empty) chain of `edges` from
`c` to `a`. Defined via step + reflexive closure. -/
inductive reachable (g : WorldGraph) : World → World → Prop
  | refl  : ∀ w, reachable g w w
  | step  : ∀ {c m a}, {e : AccEdge // e ∈ g.edges ∧ e.child = c ∧ e.parent = m} →
            reachable g m a → reachable g c a

/-- A world graph is *acyclic* if the reachable relation is antisymmetric.
This is the statement side; proof is deferred to a specific ledger
target that quantifies the exact fragment. -/
def isAcyclic (g : WorldGraph) : Prop :=
  ∀ a b : World, reachable g a b → reachable g b a → a = b

/-!
### Theorem families expected at the abstract layer (spec §5.3)

These are intentionally stated as `sorry`-carrying declarations. Each
must be cross-referenced by a ledger entry whose status is NOT `proved`.
Turning a `sorry` into a real proof is the signal that the ledger entry
is ready to move to `proved` and undergo the axiom audit.
-/

/-!
### On abstract finiteness

The paper's "worlds and accessibility edges form a finite directed
graph" claim is *witnessed by construction*: both `worlds : List World`
and `edges : List AccEdge` are `List`s, hence finite by Lean's type
discipline. A separate abstract theorem
  `∃ n, g.worlds.length = n`
is a tautology that adds no content beyond unfolding the projection.
The ledger therefore retires `model.worldGraph.finite` as an abstract
row, and relocates the real content to the Bridge layer where we can
pin concrete bounds against the actual snapshot —
`Mistaber.Bridge.worldgraph_bounded_by_snapshot`. That bridge theorem
proves `|worlds|` / `|edges|` for the lifted graph equal the lengths
on the reflected `Snapshot`, which is a content-bearing statement
provable axiom-free via `List.length_map`.
-/

/-- A *level witness* assigns each world a natural number such that
every edge strictly decreases the level (i.e. `level parent <
level child` for every edge `child → parent`). This is the classical
topological-order structure: a graph that admits such a witness is
acyclic. The bridge layer constructs a witness from the snapshot's
Python-side topological sort; the theorem below does the pure
structural work. -/
structure LevelWitness (g : WorldGraph) where
  /-- Level assignment — any finite function `World → Nat` suffices;
  no uniqueness required. -/
  level : World → Nat
  /-- Strict-descent guarantee: for every edge, the parent's level
  is strictly below the child's. -/
  descent : ∀ e ∈ g.edges, level e.parent < level e.child

/-- Lemma: along `reachable`, the level is monotone non-increasing.
Proved by structural recursion on the `reachable` constructor via
explicit `match` so the constructor-local `c` and the outer `a`
are definitionally the same (the `step` constructor in `reachable`
has a shadowed `a`, which confuses `induction` but not `match`).
Axiom-free. -/
theorem reachable_level_monotone
    {g : WorldGraph} (wit : LevelWitness g) {a b : World}
    (h : reachable g a b) : wit.level a ≥ wit.level b := by
  induction h with
  | refl _ => exact Nat.le_refl _
  | @step source mid target e r ih =>
    -- Explicit constructor-implicit naming `@step source mid target`
    -- avoids the default shadowing where the step's `a` collides with
    -- the theorem's outer `a`. `source = outer a` and
    -- `target = outer b` after the induction motive fires.
    obtain ⟨edge, hin, hc, hm⟩ := e
    have hdesc := wit.descent edge hin
    -- ih : wit.level mid ≥ wit.level target
    -- hc : edge.child = source, hm : edge.parent = mid
    -- Goal: wit.level source ≥ wit.level target.
    have h_edge_ge_target : wit.level edge.parent ≥ wit.level target := by
      rw [hm]; exact ih
    have h_child_ge_target : wit.level edge.child ≥ wit.level target :=
      Nat.le_trans h_edge_ge_target (Nat.le_of_lt hdesc)
    rw [← hc]
    exact h_child_ge_target

/-- Lemma: if two worlds reach each other, their levels are equal.
Axiom-free consequence of the monotonicity lemma applied both ways. -/
theorem reachable_both_ways_level_eq
    {g : WorldGraph} (wit : LevelWitness g) {a b : World}
    (hab : reachable g a b) (hba : reachable g b a) :
    wit.level a = wit.level b :=
  Nat.le_antisymm (reachable_level_monotone wit hba)
                  (reachable_level_monotone wit hab)

/-- Lemma: `reachable g a b` with `a ≠ b` forces `level b < level a`.
This rules out non-trivial cycles: a reachable-both-ways pair would
yield strictly smaller levels in both directions, contradicting
antisymmetry. -/
theorem reachable_neq_level_strict
    {g : WorldGraph} (wit : LevelWitness g) {a b : World}
    (h : reachable g a b) (hne : a ≠ b) :
    wit.level b < wit.level a := by
  cases h with
  | refl _ =>
    -- refl case: `a = b`, contradicts `a ≠ b`.
    exact absurd rfl hne
  | step e r =>
    -- step case: `e : {edge ∈ edges ∧ edge.child = a ∧ edge.parent = m}`,
    -- `r : reachable g m b`. We have `level m ≥ level b` from the
    -- monotonicity lemma, and `level edge.parent < level edge.child`
    -- from descent. Chain them.
    obtain ⟨edge, hin, hc, hm⟩ := e
    have hdesc : wit.level edge.parent < wit.level edge.child := wit.descent edge hin
    have hmon  : wit.level edge.parent ≥ wit.level b := by
      rw [hm]; exact reachable_level_monotone wit r
    calc wit.level b
        ≤ wit.level edge.parent := hmon
      _ < wit.level edge.child  := hdesc
      _ = wit.level a            := by rw [hc]

/-- Ledger target: `model.worldGraph.acyclic`.

A level witness discharges abstract acyclicity. Axiom-free proof by
the "strict-descent under non-equal reachable" lemma above. -/
theorem acyclic_of_level_witness {g : WorldGraph} (wit : LevelWitness g) :
    isAcyclic g := by
  intro a b hab hba
  by_cases h : a = b
  · exact h
  -- a ≠ b: derive a contradiction from strict levels both ways.
  exact absurd (reachable_neq_level_strict wit hab h)
               (Nat.not_lt_of_ge
                 (Nat.le_of_lt (reachable_neq_level_strict wit hba (fun heq => h heq.symm))))

/-- Ledger target: `model.worldGraph.acyclic_for_supported_fragment`.

Historical name: kept for ledger continuity. The "supported fragment"
is exactly "graphs that admit a `LevelWitness`" — which, via the
bridge layer, covers every snapshot the extractor produces. -/
theorem worldGraph_acyclic_for_supported_fragment (g : WorldGraph)
    (wit : LevelWitness g) :
    isAcyclic g :=
  acyclic_of_level_witness wit

/-- Ledger target: `model.worldGraph.reachable.transitive`.

Transitivity of `reachable`. This *is* provable directly from the
definition and will graduate to ledger status `proved` once the axiom
audit confirms no downstream `sorry` leaks through. -/
theorem reachable_trans {g : WorldGraph} {a b c : World}
    (hab : reachable g a b) (hbc : reachable g b c) : reachable g a c := by
  induction hab with
  | refl _ => exact hbc
  | step e r ih => exact reachable.step e (ih hbc)

end WorldGraph

end Mistaber.Model
