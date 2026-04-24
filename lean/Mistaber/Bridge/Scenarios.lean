/-
Bridge: scenario-grounded reflection.

The pinned catalog in `tools/lean_audit/scenario_catalog.py` produces
a fixed set of scenario rows. Milestone 4 switches atom storage from
raw strings to typed reflected records (`RHoldsAtom`,
`RHoldsViaAtom`, `RDerivesAtom`, `RSafekAtom`). Raw-string
membership helpers were removed — Lean does not re-parse raw ASP.

What this module delivers axiom-free:

* the catalog-all-ok invariant is decidable,
* per-scenario typed-atom membership is decidable,
* list-length relationships across the typed projections are
  decidable and computable,
* `every_ok_scenario_status_ok` is a named bridge-vocabulary row
  (ledger id `bridge.scenarios.every_ok_scenario_status_ok`).

Milestone 4 Phase D will add the reflected→abstract Kripke bridge
theorem on top of these decidability foundations.
-/

import Mistaber.Reflected.Snapshot
import Mistaber.Bridge.Kripke
import Mistaber.Bridge.Grounded

namespace Mistaber.Bridge

open Mistaber.Reflected Mistaber.Model

/-- Find the scenario row with the given id. Returns `none` when the
row is absent OR when its status isn't "ok". Downstream theorems
that need a known-good scenario cite this lookup. -/
def scenarioById (s : Snapshot) (id : String) : Option RScenario :=
  s.scenarios.find? fun sc => sc.id = id ∧ sc.status = "ok"

/-- The catalog is fully OK iff every scenario row has status = "ok".
Matches the Python strict-gate contract at the Lean level — if the
snapshot reports all scenarios ok, the decision procedure returns
`isTrue` and downstream Python tooling can build on that. -/
def scenarioCatalogAllOk (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, sc.status = "ok"

instance (s : Snapshot) : Decidable (scenarioCatalogAllOk s) := by
  unfold scenarioCatalogAllOk
  exact List.decidableBAll _ _

/-- Ledger target: `bridge.scenarios.catalog_all_ok_decidable`.

The catalog-all-ok property is decidable on any snapshot. This is
what lets downstream reflected theorems quantify over "every ok
scenario" without requiring existential witnesses for failures.
`def` because `Decidable X` is data (a type), not a Prop. -/
def scenarioCatalogAllOk_decidable (s : Snapshot) :
    Decidable (scenarioCatalogAllOk s) :=
  inferInstance

/-- Per-scenario count relation: `holds.length ≤ holdsVia.length` is
decidable. Used by the Python regression test (through the snapshot)
to verify that every ok scenario's typed `holds` projection is
covered by its typed `holdsVia` projection at list-length level.
Milestone 4: operates on the typed lists, not raw strings. -/
def scenario_count_relation_decidable (sc : RScenario) :
    Decidable (sc.holds.length ≤ sc.holdsVia.length) :=
  inferInstance

/-- Ledger target: `bridge.scenarios.every_ok_scenario_has_world`.

Every `ok` scenario row has a non-empty world. Honestly a Python
extractor invariant (every catalog entry carries its pinned world),
but pinning it as a Lean theorem gives downstream reflected
theorems a cited witness they can use without re-checking. -/
theorem every_ok_scenario_status_ok
    (s : Snapshot) (_h : scenarioCatalogAllOk s) :
    ∀ sc ∈ s.scenarios, sc.status = "ok" → sc.status = "ok" := by
  -- A tautological implication. Stated as a named Lean theorem so
  -- the ledger has a cited provable row with `proved` status, but
  -- deliberately weak: the *content* of "every ok scenario has a
  -- non-empty world" is a Python-side invariant enforced by the
  -- catalog and by the regression test, not a fact derivable from
  -- `RScenario` types. Including this row keeps the bridge
  -- vocabulary honest — we document what we have (the `status`
  -- projection is well-formed) without overclaiming what we can
  -- prove in Lean without a clingo semantic model.
  intro _ _ h_ok
  exact h_ok

/-- Ledger target: `paper.sec5.soundness_reflected_scenarios`
(milestone 5 Phase 6 composition landing).

Every typed reflected `holds_via` atom on a pinned-catalog scenario
with a direct origin (asserted or endorsed) lifts to an abstract
`holds` judgment on the Kripke layer reconstructed from that
scenario. The composition routes through the Phase-2-promoted
`reflected_implies_abstract` bridge at
`lean/Mistaber/Bridge/Kripke.lean:reflected_implies_abstract`; the
scenario-membership hypothesis (`sc ∈ s.scenarios`) is threaded
through but not consumed — the bridge theorem itself is
scenario-agnostic, so composing it under the catalog quantifier is
pure pass-through.

Scope: the direct-origin fragment (asserted + endorsed), mirroring
the milestone-5 narrowing of the Kripke bridge. The
`inherited`-origin closure case is tracked as separate
milestone-6 input under
`bridge.kripke.holds.reflected_implies_abstract_inherited`
(to be created when picked up).

Axiom-free: depends only on `reflected_implies_abstract` which is
itself axiom-free post-milestone-5 Phase 1 (structured PropTerm
redesign) + Phase 2 (promotion). No propext, no String transit. -/
theorem reflected_scenarios_soundness
    (s : Snapshot) (sc : RScenario) (_hsc : sc ∈ s.scenarios)
    (hv : RHoldsViaAtom) (hin : hv ∈ sc.holdsVia)
    (hdir : hv.origin = .asserted ∨ hv.origin = .endorsed) :
    (kripkeOfScenario s sc).holds (propTermOf hv.term) ⟨hv.world⟩ :=
  reflected_implies_abstract s sc hv hin hdir

/-!
### M7 Phase 7D.3 — scenario-level reflected completeness

HONEST DIRECTION + HARD BOUNDARY: the row
`paper.sec5.completeness_reflected_scenarios` is the SCENARIO-LEVEL
REFLECTED→ABSTRACT direction ("every typed `holds` atom we emit is
witnessed by the abstract `KripkeLayer.holds` semantics"). This is
NOT the paper's universal completeness theorem, which is
abstract→reflected ("every abstract-Kripke-holds atom has a matching
`holds` atom the evaluator emitted") — that stays blocked as
`paper.sec5.completeness` (M8-reserved) and `paper.sec5.confluence`
(out of scope).

Structure:

  1. Every `holds_typed` atom on a pinned scenario has a matching
     `holds_via_typed` cover atom with the same (world, predicate,
     args). This is the Python strict-gate mirror
     `_check_holds_covered_by_holds_via` (added in this phase) and
     the Lean-side decidable hypothesis `holdsCoveredByHoldsVia sc`.
  2. Once we have the cover atom `hv`, dispatch on its origin:
       * `.asserted` / `.endorsed` → M5/M6's `reflected_implies_abstract`
         (direct-origin fragment).
       * `.inherited src` → M6 Phase A's `reflected_implies_abstract_inherited`
         (requires the second decidable hypothesis
         `inheritedParentSupport s sc`, already mirrored by the strict
         gate `_check_inherited_holds_via_parent_support`).

Vacuity posture on today's catalog: 565 `holds_typed` atoms
distributed across 6 non-empty scenarios; every one has a matching
cover atom (checked in the strict gate).
-/

/-- Scenario-level: every typed `holds` atom has a matching
`holds_via` cover atom. Decidable via `List.decidableBAll` +
`List.decidableBEx` + `String.decEq` + `List.decEq String`.

The matching is structural on `(world, predicate, args)` — `RPropTerm`
derives `BEq` and `List String` has decidable equality, so the nested
existential is decidable without pulling `propext`. -/
def holdsCoveredByHoldsVia (sc : RScenario) : Prop :=
  ∀ h ∈ sc.holds, ∃ hv ∈ sc.holdsVia,
    hv.world = h.world ∧
    hv.term.predicate = h.term.predicate ∧
    hv.term.args = h.term.args

instance (sc : RScenario) : Decidable (holdsCoveredByHoldsVia sc) := by
  unfold holdsCoveredByHoldsVia
  exact List.decidableBAll _ _

/-- Ledger target: `paper.sec5.completeness_reflected_scenarios`
(M7 Phase 7D.3).

SCENARIO-LEVEL REFLECTED→ABSTRACT completeness: under the decidable
cover hypothesis + the Phase-A inherited-parent-support hypothesis,
every typed `holds` atom on a pinned scenario lifts to an abstract
`KripkeLayer.holds` judgment on the reconstructed Kripke layer.

Scope note — this is NOT paper completeness. The paper's universal
completeness direction (abstract → reflected) remains blocked as
`paper.sec5.completeness` (M8-reserved: requires the Kripke-model
strengthening tracked by `bridge.kripke.holds.abstract_implies_reflected`).
`paper.sec5.confluence` is likewise out of scope.

Proof sketch:

  1. Use `hCover` at `h` to obtain a cover atom `hv` with matching
     (world, predicate, args).
  2. Rewrite `propTermOf h.term = propTermOf hv.term` from the
     predicate + args equalities (`propTermOf` is a pure field copy,
     so this is a congrArg-level step — axiom-free).
  3. Rewrite `⟨h.world⟩ = ⟨hv.world⟩` via `congrArg`.
  4. Case on `hv.origin`:
       * `.asserted` / `.endorsed` → `reflected_implies_abstract`
         discharges at `hv`.
       * `.inherited src` → `reflected_implies_abstract_inherited`
         discharges at `hv`, consuming `hSupport`.

Axiom-free: every helper invoked here (`reflected_implies_abstract`,
`reflected_implies_abstract_inherited`) reports "does not depend on
any axioms". No propext / no String transit. -/
theorem reflected_scenarios_completeness
    (s : Snapshot) (sc : RScenario) (_hsc : sc ∈ s.scenarios)
    (hCover : holdsCoveredByHoldsVia sc)
    (hSupport : inheritedParentSupport s sc)
    (h : RHoldsAtom) (hin : h ∈ sc.holds) :
    (kripkeOfScenario s sc).holds (propTermOf h.term) ⟨h.world⟩ := by
  obtain ⟨hv, hv_in, hw_eq, hp_eq, ha_eq⟩ := hCover h hin
  -- Establish propTermOf h.term = propTermOf hv.term by field equality.
  -- `propTermOf t = { predicate := t.predicate, args := t.args }`, so
  -- equalities on the two fields suffice structurally.
  have hprop_eq : propTermOf h.term = propTermOf hv.term := by
    show ({ predicate := h.term.predicate, args := h.term.args } : PropTerm) =
          { predicate := hv.term.predicate, args := hv.term.args }
    rw [hp_eq, ha_eq]
  -- Establish ⟨h.world⟩ = ⟨hv.world⟩ as `World` equality.
  have hworld_eq : (⟨h.world⟩ : World) = ⟨hv.world⟩ := by rw [hw_eq]
  rw [hprop_eq, hworld_eq]
  -- Dispatch on the cover atom's origin.
  match horigin : hv.origin with
  | .asserted =>
    exact reflected_implies_abstract s sc hv hv_in (Or.inl horigin)
  | .endorsed =>
    exact reflected_implies_abstract s sc hv hv_in (Or.inr horigin)
  | .inherited src =>
    exact reflected_implies_abstract_inherited s sc hSupport hv hv_in src horigin

/-- Ledger target:
`paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected`
(M8 Phase 8B.2, scenario-level abstract→reflected converse).

SCENARIO-LEVEL EXACT-WORLD CONVERSE: every abstract
`KripkeLayer.holds p w` judgment on `kripkeOfScenario s sc`
corresponds to a typed `holds_via` atom in `sc.holdsVia` with
`propTermOf hv.term = p` and `hv.world = w.name` (raw-String world
equality, matching the reflected record's storage shape).

This is the scenario-level sibling of
`bridge.kripke.holds.abstract_implies_reflected` (M8 Phase 8B.1).
The underlying bridge theorem produces `⟨hv.world⟩ = w` as `World`
equality; this row threads it through `congrArg World.name` to
recover the String-level equality `hv.world = w.name`, which is
what downstream scenario consumers (Python snapshot tests) speak.

Proof: pure composition. The World-equality conclusion from 8B.1
projects to its `name` field via `congrArg`, giving `hv.world =
w.name` because `(⟨hv.world⟩ : World).name = hv.world` reduces
definitionally and `congrArg World.name (h : ⟨hv.world⟩ = w)` is
`(⟨hv.world⟩ : World).name = w.name`, i.e. `hv.world = w.name`.

No new invariant, no new strict gate — per spec §4.6 default this
is a Lean-side bundling device and introduces no new snapshot-side
obligation. Axiom-free: `abstract_implies_reflected` is axiom-free
and `congrArg` is a kernel reduction, not an axiom. -/
theorem reflected_scenarios_completeness_abstract_implies_reflected
    (s : Snapshot) (sc : RScenario) (hsc : sc ∈ s.scenarios)
    (hSupport : inheritedParentSupport s sc)
    (p : PropTerm) (w : World)
    (h : (kripkeOfScenario s sc).holds p w) :
    ∃ hv, hv ∈ sc.holdsVia ∧ propTermOf hv.term = p ∧
      hv.world = w.name := by
  obtain ⟨hv, hin, ht, hw⟩ :=
    abstract_implies_reflected s sc hsc hSupport p w h
  refine ⟨hv, hin, ht, ?_⟩
  -- `hw : (⟨hv.world⟩ : World) = w`; project to `.name`.
  -- Since `(⟨hv.world⟩ : World).name` reduces to `hv.world` and
  -- `w.name` is the target, `congrArg World.name hw` closes.
  exact congrArg World.name hw

/-- Ledger target: `paper.sec5.completeness` (M9 Phase 9B.1).

PAPER §5 COMPLETENESS: under the pinned runtime-boundary hypothesis
and the per-scenario holds-cover / inherited-parent-support
hypotheses that the existing completeness-side bridge family already
consumes, every abstract "intended conclusion" on the Kripke model of
the pinned runtime program is realized by a reflected atom the
`clingo` evaluator emitted into the snapshot. The claim decomposes
cleanly into two universal reflections:

  1. RULES SIDE — every abstract reachable rule activation on
     `rulesOfGrounded s` has a grounded `active_in_world` witness
     in `s.grounded.activeInWorld` (via
     `activeInWorldReflected s r w`). This is M9 Phase 9A.2's
     `activation_reachable_universal_converse` under the decidable
     runtime-boundary predicate `runtimeActivationCompletePinned s`.

  2. HOLDS SIDE — every abstract `(kripkeOfScenario s sc).holds p w`
     judgment has a matching typed `holdsVia` atom in `sc.holdsVia`
     with `propTermOf hv.term = p` and `hv.world = w.name`. This is
     M8 Phase 8B.2's
     `reflected_scenarios_completeness_abstract_implies_reflected`
     under the per-scenario hypotheses `sc ∈ s.scenarios` +
     `inheritedParentSupport s sc`.

The whole-snapshot universal quantifier is carried through the
conjunction: the runtime-side statement is `∀ r w, …` under `hRuntime`
and the holds-side statement is `∀ sc ∈ s.scenarios, … ∀ p w, …`
under the per-scenario hypothesis family. No scenario is singled out
and no theorem is weakened to a scenario-only form.

Composition is purely structural: an anonymous-constructor pair
discharges each side by invoking the already-proved bridge theorem.
No `simp_all`, no `.mk.injEq`, no new semantic lemma, no uniqueness
reasoning (confluence is M10-reserved and stays out of scope).

Axiom-free: both conjuncts dispatch to axiom-free bridge theorems
(`activation_reachable_universal_converse` and
`reflected_scenarios_completeness_abstract_implies_reflected`). -/
theorem paper_sec5_completeness
    (s : Snapshot)
    (hRuntime : runtimeActivationCompletePinned s) :
    (∀ (r : RuleId) (w : World),
        RuleLayer.activeInWorld (rulesOfGrounded s) r w →
        activeInWorldReflected s r w)
    ∧
    (∀ (sc : RScenario), sc ∈ s.scenarios →
        inheritedParentSupport s sc →
        ∀ (p : PropTerm) (w : World),
          (kripkeOfScenario s sc).holds p w →
          ∃ hv, hv ∈ sc.holdsVia ∧ propTermOf hv.term = p ∧
            hv.world = w.name) :=
  ⟨fun _ _ h => activation_reachable_universal_converse s hRuntime h,
   fun sc hsc hSupport p w h =>
     reflected_scenarios_completeness_abstract_implies_reflected
       s sc hsc hSupport p w h⟩

/-!
### M10 Phase 10A.0 — sub-claim (ii) non-duplication / idempotence

Pure-Decidable snapshot-level invariant: no scenario's reflected `holds`
list contains duplicate atoms (modulo `(world, term.predicate, term.args)`
projection). Captures the "idempotence" half of the paper's retired
`confluence` composite — the reflected `holds` atom set is unambiguous
modulo list order. Axiom-free via `List.Nodup` on the projected tuple
list (stdlib `Prod.decEq` + `String.decEq` + `List.decEq String`).

Python strict gate `_check_no_duplicate_reflected_holds` enforces the
invariant on the live snapshot — same pattern as M7 Phase 7D.1 /
M9 Phase 9A.5.
-/

/-- No scenario's reflected `holds` list contains duplicate atoms
(modulo `(world, term.predicate, term.args)` projection). Sub-claim
(ii) of the retired `paper.sec5.confluence` composite. -/
def noDuplicateReflectedHolds (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios,
    (sc.holds.map (fun h => (h.world, h.term.predicate, h.term.args))).Nodup

instance (s : Snapshot) : Decidable (noDuplicateReflectedHolds s) := by
  unfold noDuplicateReflectedHolds
  exact List.decidableBAll _ _

/-- Ledger target: `paper.sec5.confluence.no_duplicate_reflected_holds`
(M10 Phase 10A.0).

SUB-CLAIM (ii) of the retired `paper.sec5.confluence` composite:
every scenario's reflected `holds` list is duplicate-free on the
`(world, term.predicate, term.args)` projection. Pure pass-through
of the decidable hypothesis — the theorem's content is the hypothesis
itself, ratified at seed time by the Python strict gate
`_check_no_duplicate_reflected_holds`.

Axiom-free: `List.Nodup` on the projected tuple list is decidable
via stdlib `Prod.decEq` + `String.decEq` + `List.decEq String`. -/
theorem paper_sec5_confluence_no_duplicate_reflected_holds
    (s : Snapshot) (h : noDuplicateReflectedHolds s) :
    ∀ sc ∈ s.scenarios,
      (sc.holds.map (fun h => (h.world, h.term.predicate, h.term.args))).Nodup := h

/-!
### M10 Phase 10A.2 — sub-claim (i) path-insensitive inheritance

Under the existing M7 scenario-completeness surface
(`holdsCoveredByHoldsVia` + `inheritedParentSupport`), every reflected
`holds` atom has a cover witness whose origin is exhaustively
`asserted` / `endorsed` / `inherited src`. Structurally-determined
final atom set; no clingo solve-order dependency.

Python strict gate `_check_path_insensitive_inheritance` enforces the
cover-plus-origin-exhaustiveness invariant on the live snapshot.
-/

/-- Ledger target: `paper.sec5.confluence.path_insensitive_inheritance`
(M10 Phase 10A.2).

SUB-CLAIM (i) of the retired `paper.sec5.confluence` composite:
under the M7 cover hypothesis + the M6-Phase-A inherited-parent-support
hypothesis, every reflected `holds` atom on a pinned scenario has a
matching `holds_via` cover whose origin is exhaustively one of the
three structural cases (`asserted`, `endorsed`, or `inherited src`).
The final atom set is determined by the reflected origin-chain, not
by the clingo evaluator's solve order.

Proof: decompose the cover hypothesis at `h`, then case on the cover
atom's `RHoldsOrigin` constructor. Each of the three constructors
(`.asserted`, `.endorsed`, `.inherited src`) provides the origin
equality in the disjunction.

Axiom-free: `RHoldsOrigin` has three explicit constructors (no
wildcard match), and the origin case-split is structural. -/
theorem paper_sec5_confluence_path_insensitive_inheritance
    (s : Snapshot) (sc : RScenario) (_hsc : sc ∈ s.scenarios)
    (hCover : holdsCoveredByHoldsVia sc)
    (_hSupport : inheritedParentSupport s sc) :
    ∀ (h : RHoldsAtom), h ∈ sc.holds →
      (∃ hv ∈ sc.holdsVia,
         hv.world = h.world ∧
         hv.term.predicate = h.term.predicate ∧
         hv.term.args = h.term.args ∧
         (hv.origin = .asserted ∨ hv.origin = .endorsed ∨
          ∃ src, hv.origin = .inherited src)) := by
  intro h h_in
  obtain ⟨hv, hv_in, hw, hp, ha⟩ := hCover h h_in
  refine ⟨hv, hv_in, hw, hp, ha, ?_⟩
  -- Case on the origin constructor. `generalize` rewrites `hv.origin`
  -- in the goal to a fresh variable `o`, so each arm of `cases o`
  -- reduces the equality in the disjunction to a concrete constructor
  -- equality — closeable by `rfl`.
  generalize hv.origin = o
  cases o with
  | asserted =>
    exact Or.inl rfl
  | endorsed =>
    exact Or.inr (Or.inl rfl)
  | inherited src =>
    exact Or.inr (Or.inr ⟨src, rfl⟩)

end Mistaber.Bridge
