/-
Typed reflected scenario atoms — milestone 4.

This module defines the typed Lean-side schema for the four scenario-
level predicate classes (`holds/2`, `holds_via/3`, `derives/2`,
`safek/5`) that `mistaber analyze` grounds against the pinned catalog.
The Python side (`tools/lean_audit/atom_normalize.py`) already parses
raw clingo atoms into structured records. The Lean loader consumes
those structured records via these types; Lean never re-parses raw
strings.

Design (spec §3.3 / §5.2, revised milestone 5 §3.2):

* Milestone 5 aligned `Mistaber.Model.PropTerm` with this module's
  `RPropTerm` shape: the abstract PropTerm is now
  `{ predicate : String, args : List String }`, mirroring the
  reflected record exactly. Before milestone 5 the abstract side
  was a one-field string wrapper and `propTermOf` routed through
  `canonicalRepr` / `String.intercalate`, which pulled `propext`
  through Lean core and blocked the Kripke bridge under the
  zero-axiom contract.
* `propTermOf` is now a pure structural field-copy — no String
  transit, no `propext` pulled at the definition level. Injectivity
  is automatic: distinct typed terms produce distinct abstract
  PropTerms by the constructor's structural shape.
* `RPropTerm.canonicalRepr` (below) survives only as
  PRESENTATION-ONLY output for debug printing and audit reports.
  It is NOT on the path into any `proved`-row theorem statement;
  moving it back into one would reintroduce the propext blocker.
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
deriving Repr, BEq, DecidableEq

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

/-- Reflected `holds_via/3` atom.

    M12 Phase 12B.2 extends the schema with runtime-emitted provenance
    attribution: `immediateRule` is the local rule producing this
    `holds_via` step (for `asserted`/`endorsed` origins this is the
    first-hop source rule itself; for `inherited` origins this is the
    symbolic meta-rule identifier `r_kripke_inherit`). `sourceRule` is
    the semantic source rule whose source chain this atom inherits —
    first-hop atoms have `immediateRule = sourceRule`; inherited atoms
    propagate `sourceRule` from the parent world's companion
    `holds_via_rule/5` atom.

    Empty strings are reserved for the unreachable case where the
    kripke_rules producer failed to emit a pairing; consumers treat
    empty as absent. -/
structure RHoldsViaAtom where
  origin        : RHoldsOrigin
  term          : RPropTerm
  world         : String
  immediateRule : String
  sourceRule    : String
deriving Repr

/-- A typed body-witness record for the sole derives producer in
today's pinned catalog — `r_safek_doraita_chumra_derives`, reflected
from `mistaber/ontology/engine/safek.lp:23`. The five fields are the
(world, action, subject, context, madrega) tuple the Python side
joins across three rule-body antecedents (`safek/5`, `policy/3`,
`madrega_of_safek/5`). Milestone 6 Phase B (Task 7). -/
structure RSafekDoraitaBodyWitness where
  world   : String
  action  : String
  subject : String
  context : String
  madrega : String
deriving Repr

/-- Reflected derive body witness — the Lean-side mirror of the
Python schema's `body_witness` field on accepted `derives_typed`
rows.

Milestone 7 Phase 7A (2026-04-23): two content-bearing constructors.
The M6 `.absent` placeholder is RETIRED — every accepted derives row
now carries semantically-meaningful evidence.
  * `safekDoraitaChumra` — the five-field ground witness for rows
    backed by `r_safek_doraita_chumra_derives` (reflected from
    `engine/safek.lp:23`). NON-VACUOUS on the pinned catalog today
    (yd-87-4-pos-safek-mechaber).
  * `activeRuleConditions` — the universal-producer witness for
    rows backed by any other rule in the `priorities.lp:18`
    producer family. Carries `(rule, world, conditionsMetFlag)`
    where the Boolean flag is TRUE when the scenario carries both
    `active_in_world(rule, world)` and `rule_conditions_met(rule)`
    atoms. The extractor refuses to emit this constructor with a
    FALSE flag — see `atom_normalize.py::_normalize_derives`, which
    routes the false-flag case to `normalization_unsupported` with
    reason `"no-active-rule-witness"`.

Vacuity posture on the pinned catalog: `.activeRuleConditions` is
structurally reachable but DORMANT today — `rule_conditions_met/1`
is a consumer-only predicate in the current ontology, so no scenario
emits an atom that fires this arm. The structural invariant is
enforced by the Python strict gate for any future catalog that
exercises the `priorities.lp:18` path.

No wildcard match arms over this inductive: per the axiom-hygiene
convention documented in `lean/Mistaber/Bridge/Kripke.lean:46-59`,
wildcard matches over payload-carrying inductives pull `propext`.
Downstream consumers enumerate both arms explicitly. -/
inductive RDeriveBodyWitness
  | safekDoraitaChumra (w : RSafekDoraitaBodyWitness) : RDeriveBodyWitness
  | activeRuleConditions (rule : String) (world : String)
      (conditionsMetFlag : Bool) : RDeriveBodyWitness
deriving Repr

/-- Reflected `derives/2` atom. `witnessRule` is mandatory: the Python
normalizer rejects any `derives` atom for which no rule with a
matching scope entry and structured head-match is present in the
snapshot (spec F3 / §6.3).

Milestone 6 Phase B (Task 7): `bodyWitness` is mandatory on every
accepted row.

Milestone 7 Phase 7A (2026-04-23): the `.absent` fallback was
RETIRED. Every accepted derives row now carries one of two
content-bearing witnesses — `.safekDoraitaChumra` (for atoms from
`r_safek_doraita_chumra_derives`) or `.activeRuleConditions`
(for atoms from the universal `priorities.lp:18` producer whose
scenario supplies `active_in_world/2` + `rule_conditions_met/1`
antecedents). Rows whose producer can't be typed with either
constructor route to `normalization_unsupported` with reason
`"no-active-rule-witness"` at `atom_normalize.py:_normalize_derives`
and are rejected by the strict-gate `_check_derives_witness_honest`
(`tools/lean_audit/generate_report.py`). This tightening is what
the Lean theorem `paper.sec5.soundness.derives_has_active_rule`
anchors via its `Snapshot.derivesHonestAll` hypothesis. -/
structure RDerivesAtom where
  world       : String
  term        : RPropTerm
  witnessRule : String
  bodyWitness : RDeriveBodyWitness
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

/-- Reflected `unresolved_safek/4` atom. Emitted per scenario by
`mistaber analyze` when the engine's safek-resolution policy (meikil,
machmir, sfek-sfeika, or explicit `safek_resolved/4`) does NOT
discharge a particular `(world, action, subject, context)` tuple
covered by a `safek/5` atom with `kind = forbidden`. M7 Phase 7B:
typed on the Python side in `tools/lean_audit/atom_normalize.py`
(one structured record per raw `unresolved_safek(W,A,F,C)` atom)
so the Lean bridge theorem `safek_no_permission_under_unresolved`
can range over it decidably without pulling `String.split` through
Lean core. -/
structure RUnresolvedSafek where
  world   : String
  action  : String
  subject : String
  context : String
deriving Repr, DecidableEq

/-- Tagged arg for rule heads (milestone 5 Phase 5 reconciliation
2026-04-22): `value` is the raw token; `isVariable` is a boolean
tag set by the Python extractor at reflection time (see
`tools/lean_audit/rule_head_extract.py:_tag_arg`) based on the
token's first character (uppercase ASCII = variable). Modeling
the tag structurally in Lean (rather than re-deriving it via
`String.data` / `Char.isUpper`, which pull
`[propext, Classical.choice, Quot.sound]` through Lean core) is
what keeps the `headUnifies` bridge theorem axiom-free.

Used ONLY by `RRuleHead`. Derives-atom terms (`RDerivesAtom.term`)
keep `RPropTerm` because they carry concrete ground arguments at
reflection time — there is no meaningful `isVariable` tag to
attach. -/
structure RTaggedArg where
  value      : String
  isVariable : Bool
deriving Repr, DecidableEq

/-- A reflected rule head — structured mirror of the generated
`asserts(W, HEAD) :- BODY.` (or `derives(W, HEAD) :- BODY.`)
clause as ingested by the Python extractor. Unlike `RPropTerm`
(which models concrete derives-atom terms with no variables),
rule heads carry per-arg uppercase-variable tags so the
`headUnifies` bridge relation can reason structurally over them.

`RRuleHead.empty` (below) is the sentinel used when a rule is
declared via `rule(r_id).` but the extractor couldn't pair it
with an asserts/derives clause — downstream theorems should treat
such rules as head-unknown rather than head-equal-to-empty. -/
structure RRuleHead where
  predicate : String
  args      : List RTaggedArg
deriving Repr

/-- Empty / missing-head sentinel. The Python extractor emits
`{ "predicate": "", "args": [] }` when no trace_rule / rule-fact
pairing resolved for a rule id. -/
def RRuleHead.empty : RRuleHead := { predicate := "", args := [] }

/-- Reflected source chain for a rule (M7 Phase 7C).
`makor` is the sorted list of canonical `kind("ref")` serializations
drawn from the snapshot-level flat-form makor table; `madrega` is the
level string for this rule, or `""` when no madrega row attaches.

Emitted on every rule by the Python extractor
(`tools/lean_audit/extract_snapshot.py:_attach_source_chains`).
Consumed by `bridge.provenance.derivation_preserves_source` via
`RRule.sourceChain`. `DecidableEq` is required so the Lean bridge's
decidable hypotheses can range over equality of `RSourceChain`s
without pulling `propext`.

Note: compound-rule (`interpretation(agent, rule_id)`) makor entries
are NOT merged into flat-rule source chains — they index against a
different rule form. If future Lean bridge work needs compound
attribution, a separate field on `RRule` (not `sourceChain`) is the
right place. -/
structure RSourceChain where
  makor   : List String
  madrega : String
deriving Repr, BEq, DecidableEq

/-- Canonical string serializer for `RPropTerm` — PRESENTATION-ONLY
(milestone 5 §3.2). Bare `predicate` for `args = []`,
`"predicate(arg1,...,argN)"` otherwise.

NOT used in any proved-row theorem statement. Before milestone 5,
`propTermOf` routed through this serializer, which pulled `propext`
through Lean core's `String.intercalate`. Milestone 5 removed
`canonicalRepr` from `propTermOf`'s definition; this function
survives only for debug printing, audit reporting, and optional
roundtrip executable checks. Any future use that puts it in a
`proved` row's theorem statement reintroduces the propext blocker
and must be rejected at audit. -/
def RPropTerm.canonicalRepr (t : RPropTerm) : String :=
  match t.args with
  | []      => t.predicate
  | _ :: _  => t.predicate ++ "(" ++ String.intercalate "," t.args ++ ")"

/-- Inject a typed reflected term into the abstract `PropTerm`
structured record (milestone 5 §3.3). This is now a pure
field-copy — no `canonicalRepr` / String transit — so every
theorem statement mentioning `propTermOf` stays axiom-free. -/
def propTermOf (t : RPropTerm) : PropTerm :=
  { predicate := t.predicate, args := t.args }

/-- Structural sanity: `propTermOf` exposes the reflected term's
fields verbatim. Kept as rfl-examples near the definition so any
drift in the structured PropTerm shape fails the build
immediately. -/
example (p : String) (a : List String) :
    (propTermOf { predicate := p, args := a }).predicate = p := rfl
example (p : String) (a : List String) :
    (propTermOf { predicate := p, args := a }).args = a := rfl

end Mistaber.Reflected
