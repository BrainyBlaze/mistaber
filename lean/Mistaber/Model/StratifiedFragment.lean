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

end Mistaber.Model.StratifiedFragment
