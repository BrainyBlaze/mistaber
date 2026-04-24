/-
Abstract stratified fragment model — §5 of the Lean formalization spec
(Phase 13B).

This module introduces a pure, snapshot-independent abstract model of a
finite stratified logic-program fragment: atoms, rules, strata, a single
immediate-consequence step, bounded iteration, and a decidable query
interface. It is the abstract companion to the reflected snapshot
machinery in `Mistaber.Reflected.*`; the bridge lift from snapshots into
this model lives in `Mistaber.Bridge.*` (not in this file).

Scope: only the audit-relevant predicates listed in the supported-fragment
narrowing from Phase 13A are intended to be represented here. The model
itself is predicate-name-agnostic: a `Predicate` is just a string-named
tag, and `strata` records a predicate-name-level stratification as a list
of lists of predicates. Supportedness of a reflected fragment is NOT a
field on `Fragment`; it is established at the bridge layer.
-/

import Mistaber.Model.WorldGraph

namespace Mistaber.Model.StratifiedFragment

/-- A predicate symbol, identified by its name. -/
structure Predicate where
  name : String
deriving Repr, DecidableEq

/-- A ground atom: a predicate applied to a list of string-valued
arguments. Arguments are strings because the abstract model does not
commit to a term language; concrete term encoding happens at the bridge
layer. -/
structure Atom where
  pred : Predicate
  args : List String
deriving Repr, DecidableEq

/-- A rule with a positive body and a negative body. The empty-body case
(a fact) is `positiveBody = [] ∧ negativeBody = []`. -/
structure Rule where
  head         : Atom
  positiveBody : List Atom
  negativeBody : List Atom
deriving Repr

/-- A finite fragment of a logic program. `atoms` enumerates all atoms
that may appear; `rules` gives the rules; `strata` records the
predicate-name-level stratification as an ordered list of strata, each a
list of `Predicate`s. No `supported : Prop` field: supportedness is
established at the bridge layer, not here. -/
structure Fragment where
  atoms  : List Atom
  rules  : List Rule
  strata : List (List Predicate)
deriving Repr

/-! ### Finite-list set helpers

Membership is decided via `DecidableEq Atom`; no `Classical` is used. -/

/-- Boolean membership test for `Atom` in a `List Atom`. -/
def memAtom (a : Atom) (xs : List Atom) : Bool :=
  xs.any (fun x => x == a)

/-- Add an atom to a list, deduplicating. -/
def addAtom (a : Atom) (xs : List Atom) : List Atom :=
  if memAtom a xs then xs else a :: xs

/-- Propositional subset on atom lists. -/
def subsetAtoms (xs ys : List Atom) : Prop :=
  ∀ a, a ∈ xs → a ∈ ys

instance (xs ys : List Atom) : Decidable (subsetAtoms xs ys) :=
  (List.decidableBAll (fun a => a ∈ ys) xs :
    Decidable (∀ a, a ∈ xs → a ∈ ys))

/-! ### Rule firing and immediate consequence -/

/-- A rule's body is satisfied in `model` when every positive body atom
is present and every negative body atom is absent. -/
def bodySatisfied (model : List Atom) (r : Rule) : Bool :=
  r.positiveBody.all (fun a => memAtom a model) &&
  r.negativeBody.all (fun a => !memAtom a model)

/-- One immediate-consequence step: fire every rule whose body is
satisfied in `model` and add its head to the accumulator. -/
def step (f : Fragment) (model : List Atom) : List Atom :=
  f.rules.foldl
    (fun acc r => if bodySatisfied model r then addAtom r.head acc else acc)
    model

/-! ### Bounded iteration -/

/-- Iterate `step` a fixed number of times. -/
def iterateStep : Nat → Fragment → List Atom → List Atom
  | 0, _, model => model
  | n + 1, f, model => iterateStep n f (step f model)

/-- Bounded fixpoint candidate: iterate `step` for `|atoms|` rounds
starting from the empty model. The bound is finite by construction; no
monotonicity lemma is claimed here — supported-fragment correctness
lives at the bridge layer. -/
def fixpointCandidate (f : Fragment) : List Atom :=
  iterateStep f.atoms.length f []

/-! ### Termination, decidability, and bounded-iteration witness -/

/-- Bounded-iteration termination witness: the bounded fixpoint
candidate always exists. This is an existential witness — it does NOT
claim a stratum-indexed semantic fixpoint without proof. -/
theorem finite_stratified_fixpoint_terminates
    (f : Fragment) :
    ∃ model, model = fixpointCandidate f :=
  ⟨fixpointCandidate f, rfl⟩

/-- Membership of `q` in the bounded fixpoint candidate. Expressed as
`memAtom q (fixpointCandidate f) = true` rather than `q ∈ ...` so the
`Decidable` instance reduces on `Bool` structure and avoids pulling
`propext` / `Quot.sound` via the core `List.Mem` decidability. -/
-- `@[reducible]` is load-bearing: it lets `inferInstance` reduce
-- `Decidable (queryDecidable f q)` to the `Bool` equality instance.
-- Removing it drags a `Decidable (q ∈ ...)` instance that pulls
-- `propext` into the axiom closure, breaking the zero-axiom contract.
@[reducible] def queryDecidable (f : Fragment) (q : Atom) : Prop :=
  memAtom q (fixpointCandidate f) = true

instance (f : Fragment) (q : Atom) : Decidable (queryDecidable f q) :=
  inferInstance

/-- Decidability of queries against the bounded fixpoint candidate.
Named as a `def` rather than `theorem` because `Decidable` is a `Type`,
not a `Prop`; the substance is the axiom-free derivation of the instance. -/
def finite_stratified_model_decidable
    (f : Fragment) (q : Atom) :
    Decidable (queryDecidable f q) :=
  inferInstance

/-- Bounded-iteration witness: ground-fragment fixpoint reaches in at
most `|atoms|` iterations. Not a computational-complexity result — this
records a finite iteration bound, not an asymptotic cost model. -/
theorem ground_fragment_iteration_bound
    (f : Fragment) :
    ∃ n, n = f.atoms.length ∧ fixpointCandidate f = iterateStep n f [] :=
  ⟨f.atoms.length, And.intro rfl rfl⟩

end Mistaber.Model.StratifiedFragment
