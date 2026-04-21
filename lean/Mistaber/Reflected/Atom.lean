/-
Typed reflected scenario atoms — milestone 4.

This module defines the typed Lean-side schema for the four scenario-
level predicate classes (`holds/2`, `holds_via/3`, `derives/2`,
`safek/5`) that `mistaber analyze` grounds against the pinned catalog.
The Python side (`tools/lean_audit/atom_normalize.py`) already parses
raw clingo atoms into structured records. The Lean loader consumes
those structured records via these types; Lean never re-parses raw
strings.

Design (spec §3.3 / §5.2):

* Reflected-side only. The abstract `Mistaber.Model.PropTerm` stays
  a one-field string wrapper; milestone 4 does not refactor the
  abstract proposition language.
* `propTermOf` injects a typed reflected term into the abstract
  `PropTerm` via a *canonical serializer* so two structurally
  different typed terms cannot collide into the same abstract
  `PropTerm` — that would be the silent-weakening shape the ledger
  contract forbids.
* The canonical serializer exactly matches the §4.2 grammar on the
  Python side: bare head `"predicate"` (no parens) for zero args,
  `"predicate(arg1,...,argN)"` otherwise. Round-trips to the raw
  ASP form the extractor reads, which lets the count-preservation
  gate and the roundtrip-faithful bridge theorem share one shape.
-/

import Mistaber.Model.Kripke

namespace Mistaber.Reflected

open Mistaber.Model (PropTerm)

/-- Reflected proposition term. `predicate` is the head identifier
(e.g. `issur`, `no_sakana`); `args` is the flat arg list. No nested
terms — the §4.2 grammar only accepts `IDENT(ARG,...,ARG)` or bare
`IDENT`, so a `List String` is enough. -/
structure RPropTerm where
  predicate : String
  args      : List String
deriving Repr, BEq

/-- The three origin tags the ASP program emits in `holds_via/3`.
`asserted` and `endorsed` are both direct local supports at the
proposition's world; `inherited` carries the source world the atom
was inherited from. -/
inductive RHoldsOrigin
  | asserted                : RHoldsOrigin
  | endorsed                : RHoldsOrigin
  | inherited (sourceWorld : String) : RHoldsOrigin
deriving Repr

/-- Reflected `holds/2` atom. -/
structure RHoldsAtom where
  term  : RPropTerm
  world : String
deriving Repr

/-- Reflected `holds_via/3` atom. -/
structure RHoldsViaAtom where
  origin : RHoldsOrigin
  term   : RPropTerm
  world  : String
deriving Repr

/-- Reflected `derives/2` atom. `witnessRule` is mandatory: the Python
normalizer rejects any `derives` atom for which no rule with a
matching scope entry is present in the snapshot (spec F3 / §6.3). -/
structure RDerivesAtom where
  world       : String
  term        : RPropTerm
  witnessRule : String
deriving Repr

/-- Reflected `safek/5` atom. The runtime predicate in
`mistaber/ontology/engine/safek.lp` is 5-ary; earlier planning
shorthand used `safek/3`, which this module deliberately does not
honor (§4.1 footnote). -/
structure RSafekAtom where
  kind    : String
  world   : String
  action  : String
  subject : String
  context : String
deriving Repr

/-- Canonical string serializer for `RPropTerm`. Bare head when
`args = []`, `head(arg1,...,argN)` otherwise. This shape matches the
§4.2 FLAT_TERM grammar so the roundtrip to the raw ASP form is
literal.

Injectivity rationale: if two distinct typed terms
`{predicate = "issur", args = ["a"]}` and
`{predicate = "issur", args = ["b"]}` both serialized to `"issur"`,
an abstract-layer `Assertion` carrying one could satisfy string
equality against the other and trace a `holds` fact to the wrong
witness — the exact silent-weakening shape the ledger contract
forbids. Including the full arg list preserves injectivity. -/
def RPropTerm.canonicalRepr (t : RPropTerm) : String :=
  match t.args with
  | []      => t.predicate
  | _ :: _  => t.predicate ++ "(" ++ String.intercalate "," t.args ++ ")"

/-- Inject a typed reflected term into the abstract `PropTerm` string
wrapper. Defined via `canonicalRepr`; pure data, axiom-free. -/
def propTermOf (t : RPropTerm) : PropTerm :=
  { repr := t.canonicalRepr }

/-- Degenerate sanity check kept close to the definition:
`propTermOf` of a bare head produces `PropTerm{repr = "head"}`;
`propTermOf` of a head with args produces `PropTerm{repr =
"head(a,b,c)"}`. These are single-line `rfl`s — they exist only to
fail the build early if `canonicalRepr` ever drifts away from the
grammar. -/
example : propTermOf ⟨"no_sakana", []⟩ = { repr := "no_sakana" } := rfl
example :
    propTermOf ⟨"issur", ["achiila", "m1", "d_oraita"]⟩ =
      { repr := "issur(achiila,m1,d_oraita)" } := rfl

end Mistaber.Reflected
