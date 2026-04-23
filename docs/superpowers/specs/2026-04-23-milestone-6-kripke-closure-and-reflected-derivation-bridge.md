# Milestone 6: Kripke Closure and Reflected Derivation/Safek Bridge

**Status:** Landed on `main` (2026-04-23). All 12 acceptance criteria met; zero-axiom contract preserved; three close-review reconciliations landed inline. Evidence: [2026-04-23-milestone-6-evidence.md](./2026-04-23-milestone-6-evidence.md). Implementation plan: [docs/superpowers/plans/2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md](../plans/2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md).

**Scope:** Close the remaining Kripke bridge gap under the hard zero-axiom audit contract, then advance the derives/safek side from partial support rows to a supported reflected derivation bridge over the pinned scenario catalog. This is one umbrella milestone with two gated phases:

- **Phase A:** finish the Kripke bridge honestly
- **Phase B:** finish the derives soundness composite on a supported reflected fragment, and advance safek only if the reflected witness surface is strong enough

**Out of scope:** solver-correctness for global completeness/confluence, provenance closure, termination/decidability, admission of kernel axioms, and any unrelated product/backend/frontend work.

---

## 1. Problem

### 1.1 The Kripke bridge is still asymmetric

Milestone 5 landed the direct-origin soundness direction:

- `bridge.kripke.holds.reflected_implies_abstract` — `proved`
- `paper.sec5.soundness_reflected_scenarios` — `proved`

But both landed with an explicit boundary:

- direct-origin only (`asserted` / `endorsed`)
- inherited-origin closure deferred
- completeness-direction converse still blocked

The current blocked row says exactly what is missing:

- `bridge.kripke.holds.abstract_implies_reflected`

And the proved soundness row explicitly points at the missing sibling:

- `bridge.kripke.holds.reflected_implies_abstract_inherited` (not yet created as a ledger row, but already named in repair notes and module comments)

Milestone 6 Phase A is therefore not optional cleanup. It is the missing half of the post-milestone-5 Kripke story.

### 1.2 The derives composite is still only half-bridged

Today the paper-level row

- `paper.sec5.soundness.derives_has_active_rule`

remains `blocked-by-bridge`, correctly. Two conjuncts are only partially discharged:

1. **Head match**
   Landed in milestone 5:
   - `bridge.derives.witness_rule_head_matches_snapshot` — `proved`

2. **Activation**
   Only a narrow slice landed:
   - `bridge.derives.witness_rule_scoped_in_snapshot` — pointwise scope lift only

The repair note is explicit that pointwise scope membership is **not** full `RuleLayer.activeInWorld`. The missing content is:

- reachable-scope / pointwise-to-active closure where needed
- no-override-at-world
- a witness surface that connects the reflected derives atom to the active rule at that world

3. **Body satisfaction**
   Not bridged at all yet.

So the paper composite is still blocked for the right reason: the theorem would be dishonest if we promoted it on head-match alone.

### 1.3 The safek bridge is still placeholder-level

`lean/Mistaber/Bridge/Safek.lean` still contains a deliberately trivial reflected derivation layer:

- `headOf := fun _ => ⟨""⟩`
- `body := []`
- `no_permitted_under_unresolved_reflected : True := trivial`

That means the current safek row remains correctly blocked:

- `bridge.safek.no_permission_under_unresolved_reflected`
- `model.safek.integrity.no_permission_under_unresolved`

Milestone 6 should not pretend this is merely documentation debt. The reflected derivation/safek bridge is still structurally absent.

### 1.4 One umbrella milestone is the right shape, but the phases must be gated

The user requested one umbrella spec rather than split milestone-6a / milestone-6b docs. That is the right organizational choice, but only if the milestone keeps two explicit gates:

- **Phase A may not overclaim completeness before inherited support is formalized.**
- **Phase B may not promote composite derives or safek rows on partial conjuncts or on Python-only behavior that Lean does not model.**

The milestone succeeds only if both phases remain honest independently.

---

## 2. Goals and non-goals

### Goals

1. Prove the inherited-origin soundness bridge on the pinned scenario fragment without admitting any kernel axioms.
2. Prove the completeness-direction Kripke converse in the honest existential form: abstract `holds` on the reconstructed scenario yields a reflected `holds_via` witness in that scenario.
3. Replace the current partial derives bridge with a supported reflected derivation witness layer strong enough to justify:
   - witness-rule head match
   - witness-rule active-in-world
   - witness-rule body satisfaction
4. Resolve the paper derives-soundness claim honestly: promote the existing row only if all three conjuncts land with full reflected coverage, otherwise split it into a supported-fragment proved successor plus an explicit blocked/refuted legacy row.
5. Advance the safek bridge if and only if the reflected witness surface can honestly support it.
6. Preserve `trustedKernelAxioms := []`.
7. Keep Python/Lean semantics aligned at every new reflection boundary.

### Non-goals

- No solver-correctness theorem for:
  - `paper.sec5.completeness`
  - `paper.sec5.completeness_reflected_scenarios`
  - `paper.sec5.confluence`
  - `bridge.rules.activation_reachable_completeness`
- No provenance closure:
  - `paper.sec5.provenance.inheritance_preserves_source`
  - `paper.sec5.provenance.derivation_preserves_source`
- No termination/decidability work
- No policy change to admit `propext`, `Classical.choice`, or `Quot.sound`
- No generic ASP parser in Lean
- No unrelated session/auth/frontend/backend work

---

## 3. Baseline On `main`

Current shipped state on `main` after milestone 5:

- audit tally: `proved 26 / refuted 6 / blocked-by-bridge 12 / artifact-mismatch 4 / deferred 2 / underspecified 0`
- `lake exe MistaberAudit`: `proved rows: 25, with non-empty axiomsUsed: 0`
- scenario catalog: 8 scenarios
- snapshot surface:
  - `worlds = 9`
  - `edges = 9`
  - `rules = 80`
  - `scopes = 89`
  - `heads populated = 69`
  - `total derives raw atoms = 1`
  - `total safek raw atoms = 1`

Relevant rows at milestone-6 start:

### Already proved and load-bearing

- `bridge.kripke.holds.reflected_implies_abstract`
- `paper.sec5.soundness_reflected_scenarios`
- `bridge.derives.witness_rule_scoped_in_snapshot`
- `bridge.derives.witness_rule_head_matches_snapshot`
- `bridge.rules.activation_pointwise_implies_reflected`
- `bridge.rules.activation_reflected_implies_pointwise`
- `model.rules.pointwise_implies_reachable_activation`

### Still blocked and directly in milestone-6 scope

- `bridge.kripke.holds.abstract_implies_reflected`
- `paper.sec5.soundness.derives_has_active_rule`
- `bridge.rules.activation_decidable`
- `bridge.safek.no_permission_under_unresolved_reflected`
- `model.safek.integrity.no_permission_under_unresolved`

### Still blocked but explicitly out of milestone-6 scope

- `paper.sec5.completeness`
- `paper.sec5.completeness_reflected_scenarios`
- `paper.sec5.confluence`
- `paper.sec5.provenance.inheritance_preserves_source`
- `paper.sec5.provenance.derivation_preserves_source`
- `bridge.rules.activation_reachable_completeness`
- `bridge.grounded.accessible_agrees_with_edges`

---

## 4. Phase A: Kripke Closure

### 4.1 Scope

Phase A closes the remaining Kripke bridge gap by landing two pieces:

1. a new inherited-origin soundness row
2. the converse direction in whichever shape the current abstract model actually supports

Expected rows:

- `bridge.kripke.holds.reflected_implies_abstract_inherited` — new
- `bridge.kripke.holds.abstract_implies_reflected` — attempt to promote to `proved`; if the
  original exact-world converse turns out unprovable under the current abstract model, ship an
  honestly weakened sibling row instead and leave the exact-world row blocked under a precise
  refined diagnosis.

> **Reconciliation note (2026-04-23, post-Phase-A landing).** Phase A surfaced a real
> abstract-model blocker for the exact-world converse: `Mistaber.Model.KripkeLayer.holds.inherited`
> takes `(end_ : Endorsement)` with `e ∈ layer.graph.edges` as the only membership hypothesis on the
> step arguments — the endorsement record is free-floating, NOT required to be in
> `layer.endorsements`. So an induction on `holds` cannot invert an inherited witness back to a
> reflected `holds_via` atom at the EXACT witness world. The landed shape is therefore an honest
> row split:
>
> - `bridge.kripke.holds.abstract_implies_reflected` stays `blocked-by-bridge` with a refined
>   repair_note pinpointing the `holds.inherited` model gap. No silent weakening — the strong form
>   survives as a distinct obligation.
> - `bridge.kripke.holds.abstract_implies_reflected_ancestor` landed `proved` — the honest weaker
>   variant: existential witness at a reachable ancestor under direct-origin constraint, threaded
>   under the Python-enforced single-hop `inheritedParentSupport` hypothesis.
>
> Strengthening `holds.inherited` to require `end_ ∈ layer.endorsements` is a cascading model
> change (touches every downstream consumer of `holds`) and is deliberately **out of milestone 6
> scope**. It is tracked as the trigger for a dedicated future milestone on the abstract Kripke
> model; reopening the exact-world converse depends on that milestone landing first.

`paper.sec5.soundness_reflected_scenarios` is already `proved`; Phase A may tighten its repair note if needed, but it must not silently weaken or silently re-prove the row under a different statement.

### 4.2 Reflected-side support invariant for inherited atoms

The inherited bridge must not assume magic reconstruction from the abstract proof term. It needs an explicit reflected invariant:

> For every typed `holds_via(.inherited sourceWorld, term, world)` atom in a scenario row, the same scenario row must carry at least one supporting `holds_via(origin, term, sourceWorld)` atom.

Important honesty points:

- **Existence, not uniqueness.** The bridge only needs a witness parent atom; it must not claim a unique origin unless the extractor enforces uniqueness.
- **Same scenario row.** Cross-scenario reconstruction is not allowed.
- **Same typed term.** No string-canonicalization shortcuts.

This invariant must be enforced at the Python strict-gate boundary. If it fails for any inherited atom in the pinned catalog, extraction must fail loudly; the theorem must not repair the data silently.

### 4.3 Target theorem shapes

#### A. New inherited soundness row

`bridge.kripke.holds.reflected_implies_abstract_inherited`

Intended content:

- if a scenario row contains an inherited-origin `holds_via` atom
- and the strict-gate invariant provides a supporting parent atom at the inherited source world
- then the reconstructed abstract `KripkeLayer` holds the proposition at the child world

The proof should be by well-founded recursion on the inherited-support chain, not by an opaque axiom or by case-splitting on a hand-picked scenario.

#### B. Completeness-direction converse

`bridge.kripke.holds.abstract_implies_reflected`

This row was originally stated in the honest existential form:

> if `kripkeOfScenario s sc` satisfies `holds p w`, then there exists `hv ∈ sc.holdsVia` such that `propTermOf hv.term = p` and `hv.world = w.name`.

> **Post-Phase-A reconciliation:** this EXACT-world form is not provable under the current
> abstract model because `holds.inherited` takes a free-floating endorsement (not required to be
> in `layer.endorsements`). See §4.1 reconciliation note. The weaker landed shape drops the exact
> `hv.world = w.name` equality to a `WorldGraph.reachable` relation and restricts the origin
> conjunct to `asserted ∨ endorsed`, under a threaded
> `inheritedParentSupport` hypothesis. That weaker shape landed as the proved sibling row
> `bridge.kripke.holds.abstract_implies_reflected_ancestor`. The exact-world row stays blocked.

What the theorem must **not** claim:

- exact recovery of the original origin tag
- uniqueness of the reflected witness
- solver-level completeness outside the reconstructed scenario row

This is a reconstruction theorem over the reflected scenario fragment, not a global claim about all intended models.

### 4.4 Rows not targeted by Phase A

Phase A does **not** target:

- `paper.sec5.completeness`
- `paper.sec5.completeness_reflected_scenarios`
- any solver-correctness theorem

The reason is simple: Phase A proves correspondence between the reconstructed abstract scenario object and the reflected scenario row, not correctness of the ASP engine in the large.

---

## 5. Phase B: Reflected Derivation And Safek Bridge

### 5.1 Supported fragment

Phase B does **not** attempt a generic Lean parser for arbitrary rule bodies.

Instead, it introduces a **supported reflected derivation fragment** keyed to the actual extensional data on `main`:

- the derives-positive pinned scenario `yd-87-4-pos-safek-mechaber`
- the reflected witness rule `r_safek_doraita_chumra_derives`
- future rules only if they can be emitted in the same typed witness schema

This is the same honesty pattern used earlier in the audit:

- prove the bounded fragment that the snapshot actually carries
- name the unsupported generalization explicitly
- do not label a fragment theorem as a theorem about the whole engine

### 5.2 Reflected witness boundary

Phase B must add a typed reflected witness surface strong enough to justify the derives composite without falling back to raw-string matching or opaque Python-only side conditions.

The recommended shape is:

- a new reflected witness record keyed by scenario / world / witness rule / conclusion
- structured antecedent fields for the currently supported derives family

For the current non-vacuous safek-derived rule, the minimal reflected witness content is:

- `safek(forbidden, W, Act, F, Ctx)` present
- `policy(W, safek_issur, strict)` present
- `madrega_of_safek(W, Act, F, Ctx, d_oraita)` present

The bridge may encode this either as:

- one structured witness record with named fields, or
- a small typed family of reflected antecedent rows

But it must not reduce the body-satisfaction theorem to a `True` placeholder.

### 5.3 Activation bridge requirement

Phase B must discharge full witness-rule activation, not just pointwise scope lift.

Accepted routes:

1. **Grounded activation route**
   Use reflected `active_in_world/2` membership for the witness rule/world pair plus the already-proved pointwise/reflected activation bridge.

2. **Pointwise-to-active route**
   Use exact scope at the witness world plus explicit no-override-at-world, then compose with `model.rules.pointwise_implies_reachable_activation`.

Either route is valid, but the final theorem must conclude abstract `RuleLayer.activeInWorld`, not merely scope membership.

### 5.4 Body-satisfaction bridge requirement

Phase B must add a real bridge for the third conjunct of the paper composite:

- not "the rule exists"
- not "the head matches"
- not "the rule is in scope"
- but: the reflected witness surface justifies membership in the abstract `DerivLayer.body`

The abstract layer already gives a bounded target:

- `Mistaber.Model.DerivLayer.derives`
  requires `∃ b : BodySatisfied, b ∈ layer.body ∧ b.rule = r ∧ b.world = w`

But Phase B must first check whether the current abstract shape is strong enough. Today `DerivLayer.headOf : RuleId → Conclusion` assumes one conclusion per rule id. That is too narrow for variable-headed rules like `derives(W, forbidden(Act, F, Ctx))`: the same rule id can produce many concrete conclusions under different substitutions. If implementation confirms this mismatch, the milestone must repair `DerivLayer` to use a relation/list of concrete head instances rather than a function before any composite derives row can be promoted.

So the milestone does **not** need a generic Prop-level parser for arbitrary rule-body syntax.
It needs a reflected witness that can be lifted into that `BodySatisfied` membership judgment on the supported fragment.

### 5.5 Composite derives resolution rule

`paper.sec5.soundness.derives_has_active_rule` is a paper-level universal claim. Phase B must therefore choose one honest route:

1. **Full promotion route**
   Promote the existing row only if the milestone lands all three conjuncts with coverage for every derives atom class the reflected extractor now supports:
   - head-match
   - active-in-world
   - body satisfaction

2. **Split route**
   If the new witness layer remains intentionally fragment-bounded (for example, only the current safek-driven derives family is supported), then:
   - add a new supported-fragment successor row and prove that row
   - keep the legacy paper row blocked or retire it with an explicit successor pointer

What is forbidden:

- partial promotion on two conjuncts out of three
- proving a supported-fragment theorem while silently leaving the global paper row green
- a repair note that narrows the scope without changing the row structure

### 5.6 Conditional safek closure

Safek is a conditional target for milestone 6.

If the reflected witness surface becomes strong enough to express:

- unresolved safek at `(W, Act, F, Ctx)`
- a derived `permitted(Act, F, Ctx)` conclusion at the same world
- the bridge between those reflected witnesses and the abstract `SafekLayer`

then the milestone may target:

- `bridge.safek.no_permission_under_unresolved_reflected`
- `model.safek.integrity.no_permission_under_unresolved`

If that witness surface does **not** land cleanly, both rows stay blocked with updated repair notes. The milestone must not promote them from absence-on-current-catalog alone.

---

## 6. Ledger Delta Expected

### 6.1 Rows expected to move to `proved`

Required:

1. `bridge.kripke.holds.reflected_implies_abstract_inherited` — new row
2. Kripke converse: either
   - (a) `bridge.kripke.holds.abstract_implies_reflected` promoted to `proved`
     (exact-world form, only if `holds.inherited` is strengthened — out of scope per §4.1), OR
   - (b) `bridge.kripke.holds.abstract_implies_reflected_ancestor` — new proved sibling row
     with a reachable-ancestor / direct-origin shape; the exact-world row stays blocked under
     a refined diagnosis.
   Phase A landed outcome (b).
3. `bridge.derives.witness_rule_active_in_world` — new row
4. `bridge.derives.witness_rule_body_satisfied_supported` — new row
5. honest resolution of `paper.sec5.soundness.derives_has_active_rule`
   - either direct promotion of the existing row
   - or a split into a supported-fragment proved row plus a legacy blocked/refuted row

Conditional:

6. `bridge.safek.no_permission_under_unresolved_reflected`
7. `model.safek.integrity.no_permission_under_unresolved`

### 6.2 Rows expected to be retired or rebaselined

`bridge.rules.activation_decidable` is currently a legacy placeholder with target
`Mistaber.Bridge.activation_decidable_on_reflected` and body `True`.

Milestone 6 must not leave that row in its current ambiguous state.
It must do one of:

- **Retire** the row in favor of the concrete activation support rows above, or
- **Replace** it with a real decidability target over the supported reflected activation predicate

The milestone plan must pick one path explicitly. Default recommendation: retire/split, because the real content already lives in the more precise activation rows.

### 6.3 Rows expected to remain blocked after milestone 6

- `paper.sec5.completeness`
- `paper.sec5.completeness_reflected_scenarios`
- `paper.sec5.confluence`
- `paper.sec5.provenance.inheritance_preserves_source`
- `paper.sec5.provenance.derivation_preserves_source`
- `bridge.rules.activation_reachable_completeness`
- `bridge.grounded.accessible_agrees_with_edges`

If the safek conditional in §5.6 does not land, the two safek rows also remain here.

---

## 7. Zero-Axiom Contract And Proof Discipline

Milestone 6 reaffirms the current hard policy:

> `trustedKernelAxioms := []`

Every newly proved row must satisfy:

- `#print axioms <decl>` returns no axioms
- `lake exe MistaberAudit` reports zero proved rows with non-empty `axiomsUsed`

Proof-discipline requirements carried forward from milestone 5:

1. Do not use `simp_all` on structure equalities.
2. Do not use auto-generated `.mk.injEq`.
3. Do not use wildcard `| _ => ...` match arms on payload-carrying inductives.
4. Prefer direct `cases` / `rfl` / `subst` / structural induction.
5. Do not reintroduce `canonicalRepr` or raw-string serializers into theorem statements intended for `proved` rows.

Phase B adds one more discipline rule:

6. If a Python witness relation has nontrivial matching semantics, Lean must model that relation explicitly at the type boundary, as milestone 5 did with `RTaggedArg` / `headUnifies`. No "same enough" string equality shortcuts.

---

## 8. Acceptance Criteria

Milestone 6 is accepted only if all of the following hold:

1. `bridge.kripke.holds.reflected_implies_abstract_inherited` exists and is `proved`.
2. The Kripke converse direction is landed honestly. Either:
   - (a) the exact-world `bridge.kripke.holds.abstract_implies_reflected` is promoted to `proved`
     (only possible if the abstract `holds.inherited` model is strengthened to require
     `end_ ∈ layer.endorsements`, which is out of milestone-6 scope); OR
   - (b) a weaker sibling row `bridge.kripke.holds.abstract_implies_reflected_ancestor` is
     `proved` with a reachable-ancestor / direct-origin shape, and the exact-world row stays
     `blocked-by-bridge` under a refined diagnosis naming the `holds.inherited` model gap.
   Phase A landed outcome (b) — documented at §4.1 reconciliation note.
3. The inherited-support invariant for scenario rows is enforced by the strict gate; missing parent support fails extraction loudly.
4. `bridge.derives.witness_rule_active_in_world` exists and is `proved`.
5. `bridge.derives.witness_rule_body_satisfied_supported` exists and is `proved`.
6. The derives soundness claim is resolved honestly:
   - either the existing paper row is promoted with all three conjuncts discharged under full reflected coverage, or
   - the row is split and only the supported-fragment successor is promoted.
7. `bridge.rules.activation_decidable` is no longer left as the current placeholder row; it is either retired or replaced by a real target.
8. Every newly proved row is axiom-free.
9. `lake build` is clean.
10. `lake exe MistaberAudit` is clean and reports zero proved rows with non-empty `axiomsUsed`.
11. `python3 -m tools.lean_audit.generate_report --strict` is clean.
12. `python3 -m pytest tools/lean_audit/tests/ -q` is green.

Conditional acceptance:

13. If the safek witness surface in §5.6 lands, both safek rows are promoted honestly and axiom-free.
14. If the safek witness surface does not land, both safek rows remain blocked with explicit repair notes naming the missing reflected witness boundary.

---

## 9. Risks And Open Questions

### 9.1 Inherited support may be non-unique

An inherited `holds_via` atom may have multiple candidate parent witnesses in the same scenario row. The bridge should target existence, not canonical parent reconstruction.

### 9.2 The current derives-positive catalog is narrow

Today the catalog has exactly one derives-positive scenario and one safek-positive scenario, and they are the same scenario. That is enough to make the rows non-vacuous, but it also means the first supported derivation fragment is intentionally narrow.

### 9.3 Safek closure may require additional reflected facts

If the current scenario extraction surface does not already expose everything needed for the unresolved/permitted invariant, milestone 6 must either:

- extend the reflected witness boundary honestly, or
- leave safek blocked

What it must not do is infer the invariant from the current absence of a bad atom pair in one scenario.

### 9.4 Phase B must not smuggle solver correctness back in

The moment a theorem starts claiming that the grounded engine produced *all* intended derivations or *all* intended inherited witnesses, it has crossed into solver correctness and left milestone 6 scope.

### 9.5 `DerivLayer.headOf` may need theory repair

The current abstract derivation model maps `RuleId` to a single `Conclusion`. That may be a genuine theory bug for reflected variable-headed rules, because a single rule can derive multiple ground conclusions in different scenarios or even in one scenario under different substitutions. Milestone 6 should treat this as expected Phase B repair work, not as an implementation surprise.

---

## 10. Recommended Execution Order

1. **Phase A first**
   Land inherited support invariant, inherited soundness, then the completeness-direction converse.
2. **Phase B support rows second**
   Add reflected derivation witness schema, activation row, body-satisfaction row.
3. **Phase B composite promotion third**
   Promote `paper.sec5.soundness.derives_has_active_rule` only after the support rows are green.
4. **Safek last and conditional**
   Only promote safek if the reflected witness surface is genuinely there.

If Phase B discovers that the reflected witness boundary needs a larger redesign than expected, the fallback is:

- ship Phase A,
- keep derives/safek composite rows blocked,
- and write the blocker precisely.

That fallback is acceptable. Silent overclaim is not.
