/-
Reflected snapshot — the Lean-side schema of the normalized artifact
produced by `tools/lean_audit/extract_snapshot.py`.

This module only defines the *types*. Loading from JSON is in
`Mistaber.Reflected.Loader`. Keeping the two apart means the schema can
be referenced from bridge theorems without pulling in JSON machinery.
-/

import Mistaber.Model.WorldGraph
import Mistaber.Model.Rules
import Mistaber.Model.Kripke
import Mistaber.Model.Safek
import Mistaber.Reflected.Atom

namespace Mistaber.Reflected

open Mistaber.Model

/-- Provenance for a single reflected datum — records which source file
and extraction phase produced it. -/
structure Prov where
  sourceFile  : String
  sourceLine  : Nat
  phase       : String
deriving Repr

/-- A reflected world declaration. -/
structure RWorld where
  name : String
  prov : Prov
deriving Repr

/-- A reflected accessibility edge. -/
structure REdge where
  child  : String
  parent : String
  prov   : Prov
deriving Repr

/-- A reflected rule — id + structured head recovered from the
generated `%!trace_rule` pairing primitive (milestone 5 §3.4).
`head.predicate = ""` means no trace_rule comment was paired with
this rule_id in the extractor scan; downstream theorems should
treat such rules as head-unknown rather than head-empty.

Milestone 5 Phase 5 reconciliation (2026-04-22): `head` is now
`RRuleHead` (not `RPropTerm`). The two types differ in arg shape:
`RRuleHead.args : List RTaggedArg` carries per-arg uppercase-
variable tags emitted by the Python extractor; `RPropTerm.args :
List String` remains the concrete-terms shape for derives-atom
terms. See `lean/Mistaber/Bridge/Rules.lean:argsMatch` for why
the two shapes intentionally diverge at the type level.

M7 Phase 7C (2026-04-22): `sourceChain` projects the snapshot's
top-level `makor` + `madrega` tables into a per-rule
`RSourceChain` at extraction time. Consumed by
`bridge.provenance.derivation_preserves_source` — the witness-rule
lookup yields a rule whose `sourceChain` is the same chain the
Python extractor attached. -/
structure RRule where
  id          : String
  head        : RRuleHead
  sourceChain : RSourceChain
  prov        : Prov
deriving Repr

/-- A reflected scope fact. -/
structure RScope where
  rule  : String
  world : String
  prov  : Prov
deriving Repr

/-- A reflected override fact. -/
structure ROverride where
  loser  : String
  winner : String
  world  : String
  mode   : String   -- exact reflect of priorities.lp's override-mode tag
  prov   : Prov
deriving Repr

/-- A reflected makor fact. `kind` + `ref` are the structured
components of the source term (e.g. `sa("yd:87:1")` becomes
`kind = "sa"`, `ref = "yd:87:1"`). `source` is the canonical round-
trippable string `kind("ref")`, kept for convenience. `rule` may be
either a flat rule id or a compound `interpretation(agent, rule_id)`
— the extractor preserves it verbatim. -/
structure RMakor where
  rule   : String
  kind   : String
  ref    : String
  source : String
  prov   : Prov
deriving Repr

/-- A reflected madrega fact. -/
structure RMadrega where
  rule  : String
  level : String
  prov  : Prov
deriving Repr

/-- A reflected safek case. -/
structure RSafek where
  rule       : String
  world      : String
  resolution : String
  prov       : Prov
deriving Repr

/-- A grounded-accessibility row from the ``mistaber query`` reflection. -/
structure RGroundAccessible where
  child  : String
  parent : String
deriving Repr

/-- A grounded ``active_in_world/2`` row. Represents "rule R is active
in world W" after scope propagation and override resolution have been
evaluated by the engine — a fact the abstract `RuleLayer.activeInWorld`
relation corresponds to. -/
structure RGroundActive where
  rule  : String
  world : String
deriving Repr

/-- A grounded ``scope/2`` row — where the reasoner thinks each rule
is in scope. -/
structure RGroundScope where
  rule  : String
  world : String
deriving Repr

/-- A grounded ``override/3`` row. -/
structure RGroundOverride where
  loser  : String
  winner : String
  world  : String
deriving Repr

/-- A grounded ``overridden/2`` row — proposition blocked in world. -/
structure RGroundOverridden where
  prop  : String
  world : String
deriving Repr

/-- Base-grounded reflection layer. Produced by invoking
``mistaber query`` (which routes through ``MistaberEngine``, never raw
``clingo``) on a fixed list of scenario-independent predicates. When
the CLI is unavailable, ``available = false`` and all lists are empty;
downstream bridges then classify honestly instead of pretending to
verify emptiness. -/
structure RGrounded where
  available     : Bool
  cliVersion    : String
  unavailReason : String
  accessible    : List RGroundAccessible
  activeInWorld : List RGroundActive
  scope         : List RGroundScope
  override_     : List RGroundOverride
  overridden    : List RGroundOverridden
  errors        : List String
deriving Repr

/-- Per-world topological level emitted by the Python extractor.
Level 0 = no outgoing accessibility edges; level `n` = one more than
the max level of any parent. The Lean bridge re-checks the descent
invariant decidably before invoking the abstract acyclicity theorem. -/
structure RLevel where
  world : String
  level : Nat
deriving Repr

/-- Per-predicate-class normalization counts mirrored from the
Python extractor's `normalization_counts` JSON object. The
invariant `typed + unsupported = raw` is enforced at snapshot-
emit time by `tools/lean_audit/generate_report.py:222-270`; the
Lean theorem `typed_atom_count_preserved` restates that
invariant under the hypothesis that the snapshot's counts are
balanced (see `Snapshot.countsBalanced`). Lean does NOT
independently recount raw atoms — it models the extractor's
emitted integers and proves the balance relation structurally. -/
structure RClassCounts where
  raw         : Nat
  typed       : Nat
  unsupported : Nat
deriving Repr

/-- Aggregated per-scenario counts across the four predicate
classes. Field names mirror the JSON keys (note: `holds_via`
becomes `holdsVia` per Lean naming convention). -/
structure RNormalizationCounts where
  holds    : RClassCounts
  holdsVia : RClassCounts
  derives  : RClassCounts
  safek    : RClassCounts
deriving Repr

/-- A reflected scenario-grounded row — the per-scenario output of
`mistaber analyze` on the pinned catalog.

Milestone 4: atom lists are typed, not raw strings (spec §5.1 all-
at-once replacement; no dual Lean truth). Each of the four scenario-
level predicate classes carries its own structured shape defined in
`Mistaber.Reflected.Atom`. The raw string forms still exist in the
JSON for the Python-side count-preservation strict gate, but they
are not decoded on the Lean side — this is the load-bearing
ambiguity boundary the milestone is removing.

Milestone 5 Phase 7 (2026-04-22): `normalizationCounts` ingests the
extractor's `normalization_counts` per-class triples so the Lean
theorem `typed_atom_count_preserved` can restate the balance
invariant structurally. Python remains the source of truth for the
raw values (strict gate at
`tools/lean_audit/generate_report.py:222-270`). -/
structure RScenario where
  id           : String
  world        : String
  path         : String
  status       : String    -- "ok" | "failed"
  durationMs   : Nat
  holds        : List RHoldsAtom
  holdsVia     : List RHoldsViaAtom
  derives      : List RDerivesAtom
  safek        : List RSafekAtom
  /-- M7 Phase 7B: typed `unresolved_safek/4` atoms (the per-scenario
  set of `(world, action, subject, context)` tuples for which the
  engine's safek-resolution policy did not fire). Parsed once on
  the Python side in `atom_normalize.py`; consumed by the decidable
  `Snapshot.noPermittedUnderUnresolvedAll` hypothesis in the
  universal safek bridge theorem at
  `lean/Mistaber/Bridge/Safek.lean`. Keeping the parsing Python-side
  is what lets the Lean theorem's hypothesis be decidable via
  `List.decidableBAll` + String equality without pulling
  `String.split` (and therefore `propext`) through Lean core. -/
  unresolvedSafek : List RUnresolvedSafek
  normalizationCounts : RNormalizationCounts
  errorKind    : String
  errorMessage : String
deriving Repr

/-- The normalized snapshot — one-to-one with the JSON produced by the
extractor. Unsupported artifacts surface as `unsupported` entries so the
audit can classify them as `artifact-mismatch` rather than silently drop. -/
structure Snapshot where
  commitSha        : String
  snapshotHash     : String
  worlds           : List RWorld
  edges            : List REdge
  rules            : List RRule
  scopes           : List RScope
  overrides        : List ROverride
  makor            : List RMakor
  madrega          : List RMadrega
  safekCases       : List RSafek
  grounded         : RGrounded
  levelAssignment  : List RLevel
  scenarios        : List RScenario
  /-- Raw normalized records that the extractor couldn't classify
  against the supported schema. Non-empty means at least one ledger
  entry will flip to `artifact-mismatch`. -/
  unsupported      : List String
deriving Repr

namespace Snapshot

/-- A "well-formed" snapshot is one with no `unsupported` entries. This
is a necessary-but-not-sufficient condition for the bridge theorems to
discharge. -/
def isFullySupported (s : Snapshot) : Prop := s.unsupported = []

instance (s : Snapshot) : Decidable (isFullySupported s) := by
  unfold isFullySupported
  exact inferInstance

end Snapshot

/-- Per-class count-balance predicate: `typed + unsupported = raw`. -/
def RClassCounts.isBalanced (c : RClassCounts) : Prop :=
  c.typed + c.unsupported = c.raw

instance (c : RClassCounts) : Decidable c.isBalanced :=
  inferInstanceAs (Decidable (_ = _))

/-- Per-scenario count balance over all four predicate classes. -/
def RScenario.countsBalanced (sc : RScenario) : Prop :=
  sc.normalizationCounts.holds.isBalanced ∧
  sc.normalizationCounts.holdsVia.isBalanced ∧
  sc.normalizationCounts.derives.isBalanced ∧
  sc.normalizationCounts.safek.isBalanced

instance (sc : RScenario) : Decidable sc.countsBalanced :=
  inferInstanceAs (Decidable (_ ∧ _ ∧ _ ∧ _))

/-- Snapshot-wide count balance — every scenario is balanced. -/
def Snapshot.countsBalanced (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, sc.countsBalanced

instance (s : Snapshot) : Decidable (Snapshot.countsBalanced s) := by
  unfold Snapshot.countsBalanced
  exact List.decidableBAll _ _

/-- Ledger target: `bridge.scenarios.typed_atom_count_preserved`
(milestone 5 Phase 7, closes the milestone-4 deferred row).

For every scenario and every predicate class, if the snapshot-wide
balance predicate holds, then `typed + unsupported = raw` on that
scenario's counts. The theorem RESTATES what the Python extractor
emits — Lean does NOT independently reconstruct raw atom counts.
The Python strict-gate at
`tools/lean_audit/generate_report.py:222-270` enforces the balance
at emit time; this theorem gives the audit report a named
zero-axiom Lean anchor for the invariant rather than hiding the
check entirely in Python prose.

Proof: structural field extraction from the conjunctive
`countsBalanced` hypothesis. Axiom-free — no `simp_all`, no
auto-generated `.mk.injEq`. -/
theorem typed_atom_count_preserved
    (s : Snapshot) (h : Snapshot.countsBalanced s)
    (sc : RScenario) (hsc : sc ∈ s.scenarios) :
    sc.normalizationCounts.holds.typed +
        sc.normalizationCounts.holds.unsupported =
      sc.normalizationCounts.holds.raw
    ∧ sc.normalizationCounts.holdsVia.typed +
        sc.normalizationCounts.holdsVia.unsupported =
      sc.normalizationCounts.holdsVia.raw
    ∧ sc.normalizationCounts.derives.typed +
        sc.normalizationCounts.derives.unsupported =
      sc.normalizationCounts.derives.raw
    ∧ sc.normalizationCounts.safek.typed +
        sc.normalizationCounts.safek.unsupported =
      sc.normalizationCounts.safek.raw :=
  h sc hsc

end Mistaber.Reflected
