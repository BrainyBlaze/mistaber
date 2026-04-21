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

/-- Ledger target: `model.worldGraph.finite`.

Finiteness of the abstract world graph for any concrete snapshot.
The reflected graph is finite by construction of the snapshot; the
abstract statement lifts that to `List.length` being finite here.

Status in ledger: `blocked-by-bridge` until we state the bridge. -/
theorem worldGraph_finite (g : WorldGraph) :
    ∃ n : Nat, g.worlds.length = n := by
  exact ⟨g.worlds.length, rfl⟩

/-- Ledger target: `model.worldGraph.acyclic`.

For the supported fragment (see reflected snapshot), the world graph is
acyclic. Stated abstractly; proof lives in a later pass once the
fragment boundary is firm. -/
theorem worldGraph_acyclic_for_supported_fragment (g : WorldGraph)
    (_h : True) :
    isAcyclic g := by
  sorry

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
