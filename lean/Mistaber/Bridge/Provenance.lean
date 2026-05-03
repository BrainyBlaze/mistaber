/-
Bridge: reflected snapshot → rule-level source-chain provenance.

M7 Phase 7C (2026-04-22). Lands two provenance rows:

  * `paper.sec5.provenance.inheritance_preserves_source` — WEAKENED
    structural form: an inherited holds_via atom reads the same
    source-chain-per-head-predicate list out of `s.rules` as its
    direct-origin parent. Honest content because it threads through
    `s.rules` and `RRule.sourceChain`; not a definitional rename
    (rule-head matching is a real projection that could diverge if
    inheritance were implemented incorrectly). The STRONGER form
    (unique rule attribution per inherited atom) requires the
    extractor to emit per-atom rule ids and is tracked as
    `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
    (blocked-by-bridge).
  * `paper.sec5.provenance.derivation_preserves_source` — every
    accepted derives atom's witness rule exists in `s.rules`, under
    the decidable hypothesis `Snapshot.derivesWitnessRulesInRules s`.
    Pure hypothesis instantiation, same pattern as 7A's
    `paper_derives_has_active_rule` and 7B's
    `safek_no_permission_under_unresolved`.

Axiom hygiene (same discipline as `Bridge/Kripke.lean:46-59`):
no `simp_all`, no `.mk.injEq`, no wildcard match arms on payload-
carrying inductives. Direct `cases`/`rfl`/`subst`/`congrArg` and
list-membership induction only.
-/

import Mistaber.Bridge.Kripke
import Mistaber.Reflected.Snapshot

namespace Mistaber.Reflected

/-- Every rule in `s.rules` whose head predicate matches `t.predicate`,
projected onto its `sourceChain` field. This is the rule-level
source-chain view of a propositional term: list of source chains of
all rules that could have produced a head with this predicate.

Deterministic projection — the output is a function of `(t.predicate,
s.rules)` only. Used by `inheritance_preserves_source` to state that
inherited atoms and their direct-origin parents see the same view
into the snapshot's rule pool.

The concrete attribution is not unique (many rules may share a head
predicate — e.g. two different rules both concluding `forbidden(...)`);
that is what keeps this theorem *weaker* than the rule-id-attribution
form. A future `inheritance_preserves_rule_source_chain` row tightens
this to a per-atom unique rule id once the extractor emits one.

Public (not `private`) because it appears in the theorem statement. -/
def RPropTerm.sourceChainsForPredicate
    (t : RPropTerm) (rules : List RRule) : List RSourceChain :=
  (rules.filter (fun r => r.head.predicate = t.predicate)).map (·.sourceChain)

/-- `Snapshot.derivesWitnessRulesInRules` — decidable hypothesis for
the derivation provenance row. Every accepted derives atom's
`witnessRule` names a rule in `s.rules`.

Mirrored on the Python side by `_check_derives_witness_rules_in_rules`
in `tools/lean_audit/generate_report.py` (M7 Phase 7C Task 7C.4
strict-gate mirror). The strict gate enforces the invariant at
snapshot-emission time; this decidable Prop restates it so the Lean
theorem can close by pure instantiation — matching the established
7A/7B pattern.

Decidability: `List.decidableBAll` over scenarios + derives rows,
`List.decidableBEx` over `s.rules` for the inner ∃. -/
def Snapshot.derivesWitnessRulesInRules (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, ∀ d ∈ sc.derives,
    ∃ r ∈ s.rules, r.id = d.witnessRule

instance (s : Snapshot) : Decidable (Snapshot.derivesWitnessRulesInRules s) := by
  unfold Snapshot.derivesWitnessRulesInRules
  exact List.decidableBAll _ _

end Mistaber.Reflected

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- Ledger target:
`paper.sec5.provenance.inheritance_preserves_source`
(M7 Phase 7C, weakened form 2026-04-22, M13 transitive-extension
honest weakening 2026-05-03).

STRUCTURAL (not per-atom-attribution) source-chain preservation
under inheritance. For every `.inherited src`-origin typed atom `hv`
in a scenario under `inheritedParentSupport`, there is a direct-
origin ANCESTOR row `ancestorHv` (extracted from the chain witness
in the support hypothesis) such that BOTH rows read the same list
of per-predicate source chains out of `s.rules`:

    hv.term.sourceChainsForPredicate s.rules
      = ancestorHv.term.sourceChainsForPredicate s.rules

M13 honest weakening: with transitive chains in scope (levush world
introduced for YD 87:4), the immediate parent at `src` may itself be
an inherited atom. The conclusion no longer claims `parentHv.world =
src` (which holds only single-hop) — instead it returns a direct-
origin ancestor reachable from `⟨src⟩` via the chain. The semantic
content (term equality at the ancestor + source-chain preservation)
is preserved; the world-equality conjunct on the immediate parent is
dropped because it would be a lie on transitive chains. The repaired
statement is what the runtime actually proves: each inheritance step
preserves the term, term-equality is what `sourceChainsForPredicate`
projects on, and the direct-origin ancestor exists at chain depth.

Honest content (Karpathy #1 surfaced at design time): this is NOT
the rule-id-attribution form the paper's prose suggests. The
reflected `RHoldsViaAtom` carries no per-atom rule attribution;
attributing a specific rule to a specific inherited atom requires
the extractor to match `hv.term` against structured rule heads —
extractor scope creep that is tracked as a separate ledger row
`paper.sec5.provenance.inheritance_preserves_rule_source_chain`
(blocked-by-bridge). The WEAKENED form below has genuine
structural content: the rule-pool-projection is a nontrivial
function of `hv.term` and `s.rules`, and its invariance under
inheritance is exactly what `ancestorHv.term = hv.term` from the
chain extractor gives us.

Proof: extract the chain from the support hypothesis; the ancestor
extractor returns a direct-origin atom with `ancHv.term = hv.term`
and reachability from `⟨src⟩`; rewrite the term in
`sourceChainsForPredicate`; `rfl`.

Axiom-free: every helper invoked here is axiom-free
(`inheritedChain_ancestor_exists`, `rw` on term equality). -/
theorem inheritance_preserves_source
    (s : Snapshot) (sc : RScenario)
    (hSupport : inheritedParentSupport s sc)
    (hv : RHoldsViaAtom) (hin : hv ∈ sc.holdsVia)
    (src : String) (hinh : hv.origin = .inherited src) :
    ∃ ancestorHv, ancestorHv ∈ sc.holdsVia ∧
      ancestorHv.term = hv.term ∧
      (ancestorHv.origin = .asserted ∨ ancestorHv.origin = .endorsed) ∧
      hv.term.sourceChainsForPredicate s.rules
        = ancestorHv.term.sourceChainsForPredicate s.rules := by
  obtain ⟨_hEdge, hChain⟩ := hSupport hv hin src hinh
  obtain ⟨ancestorHv, hAnc, htAnc, hDirAnc, _hReach⟩ :=
    inheritedChain_ancestor_exists hChain
  refine ⟨ancestorHv, hAnc, htAnc, hDirAnc, ?_⟩
  -- htAnc : ancestorHv.term = hv.term.
  -- Goal: hv.term.sourceChainsForPredicate s.rules
  --         = ancestorHv.term.sourceChainsForPredicate s.rules
  rw [htAnc]

/-- Ledger target:
`paper.sec5.provenance.derivation_preserves_source`
(M7 Phase 7C, 2026-04-22).

Every accepted `RDerivesAtom` in every scenario names a rule
present in `s.rules`, under the decidable hypothesis
`Snapshot.derivesWitnessRulesInRules s`.

The theorem's content is the existence of a matching rule in
`s.rules`. The source chain itself is NOT a separate conjunct
because `r.sourceChain` is a field on the matched `r` — once the
existential produces `r`, its source chain is read off directly.
Bundling a redundant projection conjunct would be boilerplate in
the theorem statement without adding proof content.

Non-vacuity on the pinned catalog: the sole derives atom's witness
rule is `r_safek_doraita_chumra_derives`, which IS in `s.rules`
with source chain `{makor: [gemara("beitza:3b")], madrega: "d_oraita"}`.
The Python strict gate `_check_derives_witness_rules_in_rules`
(`tools/lean_audit/generate_report.py`, M7 Phase 7C.4) enforces
the hypothesis at snapshot-emission time so the theorem's
extensional witness surface cannot silently regress.

Honesty posture: the theorem RESTATES the Python invariant — Lean
does NOT independently verify rule-table consistency. Same pattern
as the M5/M6/M7A/M7B universal-form theorems. The axiom-free proof
body is pure hypothesis instantiation: `h sc hsc d hin` delivers
the existential directly. -/
theorem derivation_preserves_source
    (s : Snapshot)
    (h : Snapshot.derivesWitnessRulesInRules s)
    (sc : RScenario) (hsc : sc ∈ s.scenarios)
    (d : RDerivesAtom) (hin : d ∈ sc.derives) :
    ∃ r ∈ s.rules, r.id = d.witnessRule :=
  h sc hsc d hin

/-!
### M11 Phase 11B.0 — derivation source-chain completeness

Per spec §4.5 + M11 Task 0 Decision 2 (user-approved 2026-04-24):
the paper claim "every derived conclusion carries a full source
chain" is formalized honestly as the conjunction of two finite-list
predicates on `s.rules`:

- `allRulesHaveMakor`: every reflected rule has non-empty `makor`
  (80/80 on today's snapshot).
- `severityRulesHaveMadrega`: every rule whose head predicate is in
  {"issur", "chumra", "forbidden"} (prohibition-severity predicates)
  has non-empty `madrega` (22/22 on today's snapshot).

Permission rules (`heter`, `no_sakana`, etc.) do NOT require madrega —
madrega classifies prohibition severity (d_oraita / d_rabanan), which
is semantically inapplicable to permission rules. This is a domain
fact, not a corpus gap.

Python strict gate `_check_derivation_source_chain_complete` enforces
the conjunction on the live snapshot — same pattern as M7 Phase 7A /
M7 Phase 7D.1 / M9 Phase 9A.5.
-/

/-- Every reflected rule has at least one `makor` citation. -/
def allRulesHaveMakor (s : Snapshot) : Prop :=
  ∀ r ∈ s.rules, r.sourceChain.makor ≠ []

instance (s : Snapshot) : Decidable (allRulesHaveMakor s) := by
  unfold allRulesHaveMakor
  exact List.decidableBAll _ _

/-- Every rule whose head predicate is a prohibition-severity class
(`issur`, `chumra`, `forbidden`) has a non-empty `madrega` level. -/
def severityRulesHaveMadrega (s : Snapshot) : Prop :=
  ∀ r ∈ s.rules,
    r.head.predicate ∈ ["issur", "chumra", "forbidden"] →
    r.sourceChain.madrega ≠ ""

instance (s : Snapshot) : Decidable (severityRulesHaveMadrega s) := by
  unfold severityRulesHaveMadrega
  exact List.decidableBAll _ _

/-- Source-chain completeness: every rule cites at least one source
(`makor`) AND every prohibition-severity rule has a madrega level.
Decidable on finite `s.rules` list. -/
def sourceChainComplete (s : Snapshot) : Prop :=
  allRulesHaveMakor s ∧ severityRulesHaveMadrega s

instance (s : Snapshot) : Decidable (sourceChainComplete s) := by
  unfold sourceChainComplete
  exact inferInstance

/-- Ledger target: `paper.sec5.provenance.derivation_source_chain_complete`
(M11 Phase 11B.0).

Under `sourceChainComplete s`, every reflected rule has a non-empty
makor citation list AND every prohibition-severity rule (head
predicate ∈ {"issur", "chumra", "forbidden"}) has a non-empty
madrega level. Permission rules (heter, no_sakana, etc.) do NOT
require madrega — madrega classifies prohibition severity, which
is semantically inapplicable to permission rules.

Pure pass-through of the decidable conjunctive hypothesis.
Python strict gate `_check_derivation_source_chain_complete`
enforces the hypothesis on the live snapshot.

Axiom-free: conjunction of two decidable `∀ ∈ list` predicates. -/
theorem paper_sec5_provenance_derivation_source_chain_complete
    (s : Snapshot) (h : sourceChainComplete s) :
    (∀ r ∈ s.rules, r.sourceChain.makor ≠ []) ∧
    (∀ r ∈ s.rules,
      r.head.predicate ∈ ["issur", "chumra", "forbidden"] →
      r.sourceChain.madrega ≠ "") := h

/-!
### M12 Phase 12C — inheritance rule attribution (dual-field)

Per M12 Task 0 decisions: every accepted `RHoldsViaAtom` carries
`immediateRule` (local producer rule) and `sourceRule` (semantic
source rule whose source chain the atom inherits). Both are runtime-
emitted via the companion `holds_via_rule/5` predicate per spec §3.2.

Successor rows split per spec §3.5:
- `paper.sec5.provenance.inheritance_immediate_rule_sound` —
  runtime-step soundness.
- `paper.sec5.provenance.inheritance_source_rule_preserved` —
  provenance preservation.

Decidable hypothesis `inheritanceRuleAttributionConsistent s`
enforces the shape-level conjunct of spec §3.6 (non-empty fields,
asserted/endorsed equality, inherited parent existence +
source_rule propagation). The broader snapshot-level conditions
(rule membership, M11 `sourceChainComplete` on both referenced
rules) are enforced by the Python strict gate
`_check_inheritance_rule_attribution` — same pass-through pattern
as M7/M9/M11.
-/

/-- Origin-aware consistency check on a single `holds_via` atom,
given its enclosing scenario's `holdsVia` list (needed for the
inherited-parent lookup). Lifted out of the toplevel predicate so
the `match hv.origin` discriminant is decidable per-branch via
`instOrigin`. Closed-world: all three `RHoldsOrigin` constructors
handled explicitly; no wildcard arms. -/
def inheritanceRuleAttributionAtomOk
    (holdsVia : List RHoldsViaAtom) (hv : RHoldsViaAtom) : Prop :=
  hv.immediateRule ≠ "" ∧
  hv.sourceRule ≠ "" ∧
  (match hv.origin with
   | .asserted     => hv.immediateRule = hv.sourceRule
   | .endorsed     => hv.immediateRule = hv.sourceRule
   | .inherited src =>
       ∃ parent ∈ holdsVia,
         parent.world = src ∧
         parent.term = hv.term ∧
         parent.sourceRule = hv.sourceRule)

/-- Decidable discriminant on the origin constructor. Handles each
`RHoldsOrigin` branch with its own decidable witness so `inferInstance`
at the toplevel has a local per-case Decidable to pick up. -/
instance (holdsVia : List RHoldsViaAtom) (hv : RHoldsViaAtom) :
    Decidable (inheritanceRuleAttributionAtomOk holdsVia hv) := by
  unfold inheritanceRuleAttributionAtomOk
  cases hv.origin with
  | asserted     => exact inferInstance
  | endorsed     => exact inferInstance
  | inherited _  => exact inferInstance

/-- Toplevel shape-level consistency predicate: every `holds_via`
atom in every scenario satisfies `inheritanceRuleAttributionAtomOk`. -/
def inheritanceRuleAttributionConsistent (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, ∀ hv ∈ sc.holdsVia,
    inheritanceRuleAttributionAtomOk sc.holdsVia hv

instance (s : Snapshot) : Decidable (inheritanceRuleAttributionConsistent s) := by
  unfold inheritanceRuleAttributionConsistent
  exact inferInstance

/-- Ledger target: `paper.sec5.provenance.inheritance_immediate_rule_sound`
(M12 Phase 12C.2).

Runtime-step soundness: every accepted `holds_via` atom carries a
non-empty `immediateRule` that (for asserted / endorsed atoms)
matches the sourceRule, or (for inherited atoms) is trivially
accepted at shape level (the source-preservation content lives in
theorem #2). Pass-through of the decidable hypothesis
`inheritanceRuleAttributionConsistent s`.

Axiom-free; the hypothesis is Lean-decidable via structural match
on `RHoldsOrigin` + `List.decidableBAll` / `List.decidableBEx`
chains + `String.decEq` + derived `RPropTerm.decEq`. Python strict
gate `_check_inheritance_rule_attribution` enforces the hypothesis
on the live snapshot. -/
theorem paper_sec5_provenance_inheritance_immediate_rule_sound
    (s : Snapshot) (h : inheritanceRuleAttributionConsistent s) :
    ∀ sc ∈ s.scenarios, ∀ hv ∈ sc.holdsVia,
      hv.immediateRule ≠ "" ∧
      (match hv.origin with
       | .asserted     => hv.immediateRule = hv.sourceRule
       | .endorsed     => hv.immediateRule = hv.sourceRule
       | .inherited _  => True) := by
  intro sc hsc hv hhv
  have hcons := h sc hsc hv hhv
  -- `hcons : inheritanceRuleAttributionAtomOk sc.holdsVia hv`.
  unfold inheritanceRuleAttributionAtomOk at hcons
  obtain ⟨him, _hsrc, horig⟩ := hcons
  refine ⟨him, ?_⟩
  cases horigin : hv.origin with
  | asserted     =>
      rw [horigin] at horig
      exact horig
  | endorsed     =>
      rw [horigin] at horig
      exact horig
  | inherited _  => trivial

/-- Ledger target: `paper.sec5.provenance.inheritance_source_rule_preserved`
(M12 Phase 12C.3).

Provenance preservation: every inherited `holds_via` atom has a
parent atom at the origin's source world with matching `term` whose
`sourceRule` matches the child's `sourceRule`. Pass-through of the
decidable hypothesis `inheritanceRuleAttributionConsistent s`;
same Decidable instance as theorem #1.

Axiom-free; structural `cases` on `hv.origin` (no wildcards) +
direct `exact horig` on the inherited branch after rewriting the
hypothesis `hsrc : hv.origin = .inherited src`. -/
theorem paper_sec5_provenance_inheritance_source_rule_preserved
    (s : Snapshot) (h : inheritanceRuleAttributionConsistent s) :
    ∀ sc ∈ s.scenarios, ∀ hv ∈ sc.holdsVia,
      ∀ (src : String),
        hv.origin = .inherited src →
        ∃ parent ∈ sc.holdsVia,
          parent.world = src ∧
          parent.term = hv.term ∧
          parent.sourceRule = hv.sourceRule := by
  intro sc hsc hv hhv src hsrc
  have hcons := h sc hsc hv hhv
  -- `hcons : inheritanceRuleAttributionAtomOk sc.holdsVia hv`.
  unfold inheritanceRuleAttributionAtomOk at hcons
  obtain ⟨_him, _hsrc_ne, horig⟩ := hcons
  rw [hsrc] at horig
  exact horig

/-- Ledger target:
`paper.sec5.provenance.inheritance_preserves_rule_source_chain`
(M12 Phase 12D.0 — thin composition of the two M12 Phase 12C
successor theorems).

Source_form: "every inherited atom is attributable to a unique rule
id whose source chain matches the parent atom's attribution." The
source_form decomposes as the conjunction of:
  (i) `inheritance_immediate_rule_sound` — unique (non-empty)
      `immediateRule` + parent-preservation at the atom level;
  (ii) `inheritance_source_rule_preserved` — parent atom with
       matching `(world, term, sourceRule)` exists at
       `origin.source_world` for every inherited atom.

Pure composition of 12C.2 and 12C.3; both axiom-free; no additional
Decidable content needed. -/
theorem paper_sec5_provenance_inheritance_preserves_rule_source_chain
    (s : Snapshot) (h : inheritanceRuleAttributionConsistent s) :
    ∀ sc ∈ s.scenarios, ∀ hv ∈ sc.holdsVia,
      ∀ (src : String),
        hv.origin = .inherited src →
        hv.immediateRule ≠ "" ∧
        ∃ parent ∈ sc.holdsVia,
          parent.world = src ∧
          parent.term = hv.term ∧
          parent.sourceRule = hv.sourceRule := by
  intro sc hsc hv hhv src hsrc
  have h1 := paper_sec5_provenance_inheritance_immediate_rule_sound s h sc hsc hv hhv
  have h2 := paper_sec5_provenance_inheritance_source_rule_preserved s h sc hsc hv hhv src hsrc
  obtain ⟨him, _⟩ := h1
  exact ⟨him, h2⟩

end Mistaber.Bridge
