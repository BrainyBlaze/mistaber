# Mistaber Lean Audit Report

**Commit:** `4b8c0674bb0d08002c367681fe2b596c78c7c32a`
**Snapshot hash:** `435a2208bfe079192c06022f179196276784516dc32ef9eedb67f3cf2cb2da54`
**Snapshot counts:** worlds=9, edges=0, rules=0, scopes=0, overrides=0, makor=0, madrega=31, safek=0, unsupported=60

## Status tally

| Status | Count |
|---|---|
| `proved` | 7 |
| `refuted` | 0 |
| `underspecified` | 3 |
| `artifact-mismatch` | 3 |
| `blocked-by-bridge` | 7 |
| `deferred` | 2 |
| **Total** | **22** |

## proved (7)

### `model.worldGraph.finite`

- **Source:** `docs/explanation/formal/multi-world-semantics.md`
- **Lean target:** `Mistaber.Model.WorldGraph.worldGraph_finite`
- **Classes:** definition, invariant

**Source form:**

> "Worlds and accessibility edges form a finite directed graph"

### `model.worldGraph.reachable.transitive`

- **Source:** `docs/explanation/formal/multi-world-semantics.md`
- **Lean target:** `Mistaber.Model.WorldGraph.reachable_trans`
- **Classes:** lemma

**Source form:**

> "Accessibility is reflexive–transitive"

### `model.kripke.holds.reflexivity_at_asserting_world`

- **Source:** `mistaber/ontology/worlds/kripke_rules.lp`
- **Lean target:** `Mistaber.Model.KripkeLayer.holds_of_asserted`
- **Classes:** lemma, invariant

**Source form:**

> "If world W asserts proposition P, then P holds at W"

### `model.kripke.holds.inheritance_monotone`

- **Source:** `mistaber/ontology/worlds/kripke_rules.lp`
- **Lean target:** `Mistaber.Model.KripkeLayer.holds_inherited_mono`
- **Classes:** lemma, invariant

**Source form:**

> "holds propagates along accessibility under inherit-mode endorsement"

### `model.rules.activation.disjoint_from_holds`

- **Source:** `mistaber/ontology/engine/priorities.lp`
- **Lean target:** `Mistaber.Model.RuleLayer.activation_is_not_holds`
- **Classes:** invariant

**Source form:**

> "active_in_world/2 is defined over (rule, world), distinct from holds/2 which is defined over (prop, world)"

**Repair note:**

> Delivered by module structure: `activeInWorld` and `holds` have disjoint signatures. The theorem is a non-statement whose content is the type separation itself (spec §5.1 non-negotiable).

### `model.derives.distinct_from_holds`

- **Source:** `mistaber/ontology/engine/priorities.lp`
- **Lean target:** `Mistaber.Model.DerivLayer.derives_codomain_differs`
- **Classes:** invariant

**Source form:**

> "derives/2 produces `Conclusion`, which is a different type from `PropTerm` handled by holds/2"

### `artifact.worlds.madrega_facts_extracted`

- **Source:** `mistaber/ontology/worlds/*.lp`
- **Lean target:** *(none — not yet formalised)*
- **Classes:** implementation-constraint

**Source form:**

> "Every world file that declares normative rules carries a `madrega/2` fact pinning the halakhic level."

**Repair note:**

> Verified at snapshot time: the current pass extracts 31 madrega entries across mechaber.lp, bach.lp, and the interpretation files. The ledger target is the extractor output itself, which carries full provenance (file + line) for each fact.

## underspecified (3)

### `paper.sec5.soundness`

- **Source:** `paper/sections/05-formal-properties.tex`
- **Lean target:** `Mistaber.Model.KripkeLayer.kripke_soundness_abstract`
- **Classes:** theorem

**Source form:**

> "Every conclusion produced by Mistaber is derivable from the asserted base facts via the rule system (soundness of inheritance + derivation)."

**Repair note:**

> Paper's statement blurs `holds` and `derives`. The repair splits it into (a) abstract Kripke soundness for `holds`, (b) abstract derivation soundness for `derives`, (c) a bridge lemma connecting the reflected ASP evaluator to (a) and (b). Only (a) has a concrete Lean target in this milestone; (b) and (c) ship as separate blocked entries.

### `paper.sec5.confluence`

- **Source:** `paper/sections/05-formal-properties.tex`
- **Lean target:** *(none — not yet formalised)*
- **Classes:** theorem

**Source form:**

> "The system is confluent: any two derivation orders reach the same holds-set, with at most one truth value per proposition per world."

**Repair note:**

> Paper speaks in terms of classical negation (`holds(neg P, W)`) that the repo does not implement. Defensible restatements per spec §9.2: (i) path-insensitive inheritance of identical propositions, (ii) non-duplication / idempotence, (iii) world- local consistency for a corrected proposition fragment. No single Lean target — this claim must be split.

### `paper.sec5.provenance`

- **Source:** `paper/sections/05-formal-properties.tex`
- **Lean target:** `Mistaber.Model.ProvLayer.provenance_three_layers`
- **Classes:** theorem

**Source form:**

> "Every rule carries a makor citation, and every derived conclusion carries a full source chain back to a Torah or Rabbinic axiom."

**Repair note:**

> Spec §9.5 repair: provenance needs three distinct layers — (a) rule source completeness, (b) propagation of provenance through inheritance, (c) preservation of source traceability through derived conclusions. This ledger entry covers only the statement of the split; (a)/(b)/(c) land as separate follow-on entries.

## artifact-mismatch (3)

### `artifact.kripke_rules.rule_shape_not_fact`

- **Source:** `mistaber/ontology/worlds/kripke_rules.lp`
- **Lean target:** *(none — not yet formalised)*
- **Classes:** implementation-constraint

**Source form:**

> "`mistaber/ontology/worlds/kripke_rules.lp` emits `holds/2`, `holds_via/3`, `holding_strength/3`, `inheritance_source/3`, and `overridden/2` via ASP RULES (with `:-` bodies), not facts."

**Repair note:**

> The first extraction pass (strict flat-fact regexes) records every line in kripke_rules.lp in the `unsupported` bucket. This is the honest `artifact-mismatch` signal — the extractor's supported template doesn't cover rule-shaped semantics. The follow-on milestone must either (a) evaluate kripke_rules.lp under clingo and reflect the grounded facts, or (b) introduce a structured HLL rule AST and reflect it directly.

### `artifact.priorities.scope_override_not_ground`

- **Source:** `mistaber/ontology/engine/priorities.lp`
- **Lean target:** *(none — not yet formalised)*
- **Classes:** implementation-constraint

**Source form:**

> "`mistaber/ontology/engine/priorities.lp` defines `active_in_world/2`, `derives/2`, and override resolution via ASP rules rather than ground facts."

**Repair note:**

> Same pattern as kripke_rules: the first spine's extractor surfaces every priorities.lp line as `unsupported`. Reflection needs evaluator output, not source text.

### `artifact.safek.rule_shape_not_fact`

- **Source:** `mistaber/ontology/engine/safek.lp`
- **Lean target:** *(none — not yet formalised)*
- **Classes:** implementation-constraint

**Source form:**

> "`mistaber/ontology/engine/safek.lp` defines safek propagation and sfek_sfeika via ASP rules."

**Repair note:**

> Same pattern.

## blocked-by-bridge (7)

### `model.worldGraph.acyclic_for_supported_fragment`

- **Source:** `docs/explanation/formal/multi-world-semantics.md`
- **Lean target:** `Mistaber.Model.WorldGraph.worldGraph_acyclic_for_supported_fragment`
- **Classes:** theorem

**Source form:**

> "The world graph is acyclic"

**Repair note:**

> Restricted to the reflected fragment — the abstract statement does not quantify over all possible `WorldGraph` values in Lean since nothing prevents an adversarially-constructed cyclic graph. The real claim is "for every snapshot this extractor produces, the resulting graph is acyclic". Bridge is `Mistaber.Bridge.snapshot_yields_acyclic_graph`.

### `paper.sec5.completeness`

- **Source:** `paper/sections/05-formal-properties.tex`
- **Lean target:** *(none — not yet formalised)*
- **Classes:** theorem

**Source form:**

> "For every intended conclusion, there exists a derivation in the system (completeness)."

**Repair note:**

> Completeness requires an explicit correspondence between the intended Kripke model and the ASP program. No Lean target exists yet because the correspondence theorem has not been stated. Spec §9.3 flags this explicitly as expected friction.

### `model.safek.integrity.no_permission_under_unresolved`

- **Source:** `docs/explanation/formal/safek-calculus.md`
- **Lean target:** `Mistaber.Model.SafekLayer.no_permitted_conclusion_under_unresolved_safek`
- **Classes:** theorem, invariant

**Source form:**

> "No permitted conclusion may be derived in a world carrying an unresolved safek case over the generating rule."

**Repair note:**

> Spec §9 restricted this to the *modeled fragment* — specifically conclusions whose head shape is `heter(action, object)`. Abstract statement is currently `True` in Lean (placeholder) until the reflected derivation evaluator is built; bridge entry lives at `bridge.safek.no_permission_under_unresolved_reflected`.

### `bridge.worldgraph.acyclic_at_snapshot`

- **Source:** `tools/lean_audit/extract_snapshot.py`
- **Lean target:** `Mistaber.Bridge.snapshot_yields_acyclic_graph`
- **Classes:** bridge-obligation

**Source form:**

> "The extracted world graph is acyclic for every snapshot produced by `tools/lean_audit/extract_snapshot.py`."

**Repair note:**

> Statement exists as a theorem with `sorry`. The proof depends on the extractor emitting only facts from `kripke_rules.lp`'s `accessible/2` and world files' `world/1`, never synthesising edges from rule bodies. Proof is straightforward once the extractor's supported-shape claim is itself formalized.

### `bridge.kripke.evaluator_agrees`

- **Source:** `docs/superpowers/specs/2026-04-21-lean-formalization-and-validation-design.md`
- **Lean target:** `Mistaber.Bridge.reflected_holds_agrees_with_abstract`
- **Classes:** bridge-obligation

**Source form:**

> "The reflected `holds` evaluator agrees with the abstract `KripkeLayer.holds` relation for the supported proposition fragment."

**Repair note:**

> Reflected evaluator not yet written — the first spine's reflected KripkeLayer is empty (no assertions/endorsements). Ledger entry is blocked until the reflected evaluator exists.

### `bridge.rules.activation_decidable`

- **Source:** `mistaber/ontology/engine/priorities.lp`
- **Lean target:** `Mistaber.Bridge.activation_decidable_on_reflected`
- **Classes:** bridge-obligation

**Source form:**

> "Rule activation is decidable on every reflected snapshot."

**Repair note:**

> Requires a decidable Boolean evaluator for `activeInWorld` plus a theorem that it agrees with the Prop-level definition.

### `bridge.safek.no_permission_under_unresolved_reflected`

- **Source:** `mistaber/ontology/engine/safek.lp`
- **Lean target:** `Mistaber.Bridge.no_permitted_under_unresolved_reflected`
- **Classes:** bridge-obligation, invariant

**Source form:**

> "No `heter` conclusion is `derives` in any world with an unresolved safek case over the same rule."

**Repair note:**

> Requires (a) a reflected `Derives` evaluator, (b) a notion of "permitted" at the reflected level, (c) a theorem over the reflected SafekLayer.

## deferred (2)

### `paper.sec5.termination`

- **Source:** `paper/sections/05-formal-properties.tex`
- **Lean target:** *(none — not yet formalised)*
- **Classes:** theorem, complexity-claim

**Source form:**

> "Clingo terminates on every Mistaber ontology."

**Repair note:**

> Deferred — termination is inherited from the ASP program's stratification, which requires analysing the current ontology rule shape. This is a follow-on milestone once a fragment boundary is fixed (spec §9.4).

### `paper.sec5.decidability`

- **Source:** `paper/sections/05-formal-properties.tex`
- **Lean target:** *(none — not yet formalised)*
- **Classes:** theorem, complexity-claim

**Source form:**

> "Query answering in Mistaber is decidable (and in P for the ground-fact fragment)."

**Repair note:**

> Spec §9.4: "broad claims like 'query answering in P' may need to be scoped to a particular finite reflected fragment." Deferred until the fragment boundary is stated.
