# Milestone 4: Typed Reflected Semantics Bridge

**Status:** Frozen (2026-04-21). Open decisions F1 and F2 from review are now resolved (F1=b, F2=a). The next step is `superpowers:writing-plans`.

**Scope:** Build the next bridge layer of the Lean audit spine by replacing raw-string scenario atoms with typed reflected structures for the pinned scenario catalog. The milestone covers typed normalization and Lean decoding for `holds`, `holds_via`, `derives`, and `safek` atoms produced by `mistaber analyze`, then proves the first reflected-semantics bridge theorems that become possible once those atoms are typed. The typed upgrade is reflected-side only: abstract `Mistaber.Model.PropTerm` remains the current string-backed wrapper.

This is not a general ASP formalization milestone. It is a narrow, high-leverage bridge milestone: normalize the scenario-grounded semantic atoms into a deterministic typed snapshot, consume that typed snapshot in Lean, and discharge the blocked rows whose only real blocker is "the reflected layer is still strings".

---

## 1. Problem

### 1.1 The remaining bridge blockers are no longer audit-plumbing problems

Milestone 3 finished the audit spine itself:

- the ledger is complete and status-stable,
- the zero-axiom gate is enforced,
- the scenario catalog is pinned and strict-gated,
- the world graph bridge is proved and checked against the concrete snapshot,
- and the final report is mechanically generated.

What remains blocked is now concentrated in one missing layer:

- `bridge.kripke.evaluator_agrees` (retired during milestone 4; split into directional pair —
  see §6.1)
- `paper.sec5.soundness_reflected_scenarios`
- `paper.sec5.soundness.derives_has_active_rule`
- provenance bridge rows
- the reflected safek bridge row
- the paper's completeness / confluence claims that sit beyond simple typed reflection

The common bottleneck is that the scenario snapshot still carries the meaningful semantic atoms as raw strings.

### 1.2 Raw strings are the current load-bearing limitation

Today `lean/Mistaber/Reflected/Snapshot.lean` models scenario atoms as:

- `holds    : List String`
- `holdsVia : List String`
- `derives  : List String`
- `safek    : List String`

That was honest for milestone 3, but it hard-stops theorem work:

- Lean cannot state a correspondence theorem over `List String` without first re-parsing the strings.
- Soundness on reflected scenarios cannot reuse `holds_traces_to_assertion` because the reflected side has no typed proposition/world object to connect to the abstract side.
- `derives` and `safek` rows remain narrative statements instead of proof obligations over typed data.

The next milestone is therefore to make the reflected scenario layer typed enough that these statements become real theorems rather than ledger placeholders.

### 1.3 The supported fragment must be explicit, deterministic, and fail loud

This milestone does **not** attempt to parse arbitrary ASP terms.
It targets the actual atom shapes emitted by the pinned scenario catalog today.

That implies three non-negotiables:

1. The extractor must accept only the grammar we explicitly support.
2. Any scenario atom that does not fit that grammar must be surfaced as a first-class normalization failure, never silently dropped.
3. The strict gate must prove that typed normalization preserved the raw atom population on every pinned scenario row.

The milestone succeeds only if typed reflection becomes a trustworthy artifact boundary, not a prettier best-effort parser.

---

## 2. Goals and non-goals

### Goals

1. Replace raw-string scenario atom lists in the reflected Lean schema with typed structures.
2. Normalize `holds`, `holds_via`, `derives`, and `safek` atoms emitted by the pinned scenario catalog into deterministic JSON.
3. Reuse the normalized typed layer to prove the first reflected-semantics bridge theorems.
4. Preserve the existing "unsupported is a signal, not a drop" contract for scenario atom normalization failures.
5. Keep the zero-axiom contract intact for every newly-proved row.
6. Move at least three ledger rows from `blocked-by-bridge` to `proved`.

### Non-goals

- No ASP solver correctness proofs.
- No abstract-layer completeness theorem.
- No ASP termination or complexity proofs.
- No new session-workflow / container / auth / dashboard changes.
- No general parser for arbitrary `.lp` syntax.
- No new Prop-level reflected `Derives` inductive or full reflected derivation semantics model.
  That is milestone 5.
- No safek bridge theorem that **requires** a full reflected Derives evaluator.
  Such work remains out of scope for this milestone.

---

## 3. Architecture

### 3.1 Core invariants

> **I1 (Typed-or-explicitly-unsupported).** Every raw scenario atom in the four targeted predicate classes is either normalized into exactly one typed row or emitted into an explicit scenario-level unsupported bucket with provenance and parse reason.
>
> **I2 (Count preservation).** For each scenario row and each targeted predicate class, the extractor records counts such that `typed + unsupported = raw`. Under `--strict`, the pinned catalog must converge to `unsupported = 0`, hence `typed = raw`.
>
> **I3 (No dual Lean truth).** Lean consumes one authoritative typed scenario schema, not a long-lived "raw strings plus typed copy" hybrid.
>
> **I4 (Bridge theorem honesty).** A row moves from `blocked-by-bridge` to `proved` only when the theorem ranges over typed reflected data, not narrative strings or `True` placeholders.
>
> **I5 (Zero-axiom preservation).** Every new `proved` row remains axiom-free under `#print axioms` and the audit's `axioms_used == []` gate.

### 3.2 Data flow

```text
mistaber analyze
    |
    v
raw atom strings per scenario
    |
    +--> unsupported bucket (with parse reason, never silent)
    |
    v
typed atom normalizer
    |
    +--> normalization counts (raw / typed / unsupported)
    |
    v
snapshot JSON
    |
    v
Lean Reflected.Atom schema
    |
    v
Bridge theorems over typed holds / holds_via / derives / safek
    |
    v
ledger transitions: blocked-by-bridge -> proved
```

### 3.3 Milestone boundary

This milestone stops at **typed reflected atoms and their first bridge theorems**.

It does **not** claim:

- that clingo grounding is complete,
- that every intended conclusion is present,
- that different solver orders are confluent,
- that reflected derivation has a full Prop-level semantics in Lean,
- or that the abstract `PropTerm` representation changes.

The only abstract-side repair allowed in scope is the smallest honest Kripke adjustment needed to bridge
runtime origins already present in the pinned catalog. As of the milestone-3 snapshot, that specifically means
`holds_via(endorsed, ...)` is real emitted data, and the runtime semantics in
`mistaber/ontology/worlds/kripke_rules.lp` make it a *direct local support* at `W`:

```prolog
holds_via(endorsed, Prop, W) :- endorses(W, Prop), world(W).
holds(Prop, W) :- holds_via(endorsed, Prop, W).
inheritance_source(Prop, W, W) :- holds_via(endorsed, Prop, W).
```

This is distinct from parent-mediated inheritance. The current abstract `holds` judgment in
`Mistaber.Model.KripkeLayer.holds` only models `asserted` and `inherited` (parent-mediated), so collapsing
`endorsed` onto `inherited` at the bridge would be a semantic distortion, not a simplification.

Milestone 4 therefore **must** add a third abstract constructor —

```lean
| endorsed   : ∀ (layer : KripkeLayer) (p : PropTerm) (w : World)
                 (end_ : Endorsement),
               end_ ∈ layer.endorsements →
               end_.world = w → end_.prop = p →
               (end_.mode = "endorse_direct" ∨ end_.mode = "endorsed") →
               holds layer p w
```

(exact field naming and mode-string predicate to be confirmed during implementation against the actual
endorsement-mode tags the DSL emits). This is a bridge repair, not a refactor of the abstract proposition
language.

Consequence for an already-proved milestone-3 row: `paper.sec5.soundness.holds_traces_to_assertion`
currently inducts over only the `asserted` and `inherited` constructors. Adding `endorsed` introduces a
new inductive case whose honest statement depends on what "traces to an assertion" means for a directly-
endorsed hold. Milestone 4 explicitly includes:

1. adding the `endorsed` constructor,
2. revalidating `holds_traces_to_assertion` under the new case,
3. and repairing or splitting that row if the existing theorem statement is too strong once `endorsed`
   is a first-class constructor. A legitimate split is: "`holds` traces either to an `Assertion` (for
   `asserted` / `inherited` chains) or to an `Endorsement` (for the new `endorsed` case)". If the row
   has to split, the ledger repair_note must name the split explicitly; silently re-proving a weaker
   statement under the same name is forbidden.

Those remain later bridge or solver-correctness milestones.

---

## 4. Atom normalization contract

### 4.1 Supported predicate classes

The extractor normalizes exactly four scenario-level predicate classes:

1. `holds/2`
2. `holds_via/3`
3. `derives/2`
4. `safek/5`

Note: planning shorthand sometimes refers to "`safek/3`". The actual runtime predicate in
`mistaber/ontology/engine/safek.lp` is `safek/5`, and this milestone follows the implementation artifact, not the shorthand.

### 4.2 Supported grammar

The parser is deliberately narrow. It accepts only the shapes needed by the pinned catalog.

#### Lexical items

```text
IDENT      ::= [a-z][a-z0-9_]*
WORLD      ::= IDENT
ARG        ::= IDENT
FLAT_TERM  ::= IDENT | IDENT "(" ARG ("," ARG)* ")"
ORIGIN     ::= "asserted" | "endorsed" | "inherited(" WORLD ")"
```

#### Atom shapes

```text
HOLDS_ATOM      ::= "holds(" FLAT_TERM "," WORLD ")"
HOLDS_VIA_ATOM  ::= "holds_via(" ORIGIN "," FLAT_TERM "," WORLD ")"
DERIVES_ATOM    ::= "derives(" WORLD "," FLAT_TERM ")"
SAFEK_ATOM      ::= "safek(" IDENT "," WORLD "," IDENT "," IDENT "," IDENT ")"
```

#### Validation note against the current pinned catalog

This grammar is not inferred from paper prose. It is pinned to the milestone-3 snapshot currently in-tree.
The observed scenario-level evidence today is:

- `holds_via` origins: exactly `asserted`, `endorsed`, `inherited(gra)`, `inherited(mechaber)`, and `inherited(rema)`
- aggregate counts across the pinned catalog: `holds = 565`, `holds_via = 613`, `derives = 0`, `safek = 0`
- integer arguments in these four scenario predicate classes: none observed

Because `endorsed` is present in evidence, milestone 4 must bridge it honestly. That may require a minimal
abstract-side `KripkeLayer.holds` repair. It does **not** justify changing abstract `PropTerm`.

#### Intentional exclusions

For clarity, these exclusions apply only to the four scenario predicate classes in this section. Other reflected
layers such as `RMakor` keep their own contracts and may continue to admit quoted strings where their own schema
already requires them.

The milestone parser rejects:

- quoted strings,
- arbitrary nested terms beyond the dedicated `inherited(W)` origin form,
- list-like or aggregate syntax,
- whitespace-sensitive or comment-bearing fragments that are not actual atoms,
- any predicate outside the four classes above.

These are not "maybe later" inside the milestone. They are explicit unsupported cases.

### 4.3 Python-side normalized shapes

#### `holds/2`

Example:

```text
holds(issur(achiila,m1,d_oraita),mechaber)
```

Normalizes to:

```json
{
  "predicate": "issur",
  "args": ["achiila", "m1", "d_oraita"],
  "world": "mechaber"
}
```

For a bare proposition head:

```text
holds(no_sakana,gra)
```

Normalizes to:

```json
{
  "predicate": "no_sakana",
  "args": [],
  "world": "gra"
}
```

#### `holds_via/3`

Example:

```text
holds_via(inherited(gra),issur(achiila,m1,d_oraita),ashk_ah)
```

Normalizes to:

```json
{
  "origin": { "kind": "inherited", "world": "gra" },
  "predicate": "issur",
  "args": ["achiila", "m1", "d_oraita"],
  "world": "ashk_ah"
}
```

Other origins:

```json
{ "origin": { "kind": "asserted" }, ... }
{ "origin": { "kind": "endorsed" }, ... }
```

#### `derives/2`

Example:

```text
derives(mechaber,forbidden(achiila,m1,bb_ctx))
```

Normalizes to:

```json
{
  "world": "mechaber",
  "predicate": "forbidden",
  "args": ["achiila", "m1", "bb_ctx"],
  "witness_rule": "r_forbidden_example"
}
```

`witness_rule` is mandatory for accepted typed `derives` rows.
The normalizer does not pretend that `derives/2` alone is enough to reconstruct a rule witness.
It must join the scenario atom with reflected rule-layer evidence and reject the atom as unsupported if no
in-snapshot witness rule with scope information can be attached.

#### `safek/5`

Example:

```text
safek(forbidden,mechaber,achiila,m1,bb_ctx)
```

Normalizes to:

```json
{
  "kind": "forbidden",
  "world": "mechaber",
  "action": "achiila",
  "subject": "m1",
  "context": "bb_ctx"
}
```

### 4.4 Failure mode

Any atom in one of the four targeted predicate classes that fails the grammar:

- is appended to a scenario-level unsupported bucket,
- records scenario id, world, raw atom string, predicate class, and parse error reason,
- increments that predicate class's `unsupported_count`,
- for `derives`, also routes to unsupported if no `witness_rule` can be attached or if the attached rule has no
  corresponding reflected scope entry in the same snapshot,
- and causes `--strict` to fail on the pinned catalog.

It is never silently dropped.

### 4.5 Count-preservation metadata

To support the strict gate without keeping long-lived raw string lists in Lean, each scenario row carries
Python-side normalization metadata:

```json
{
  "normalization_counts": {
    "holds":     { "raw": N, "typed": N1, "unsupported": N2 },
    "holds_via": { "raw": M, "typed": M1, "unsupported": M2 },
    "derives":   { "raw": K, "typed": K1, "unsupported": K2 },
    "safek":     { "raw": S, "typed": S1, "unsupported": S2 }
  }
}
```

Invariant:

```text
typed + unsupported = raw
```

Strict success on the pinned catalog requires:

```text
unsupported = 0
typed = raw
```

---

## 5. Lean schema

### 5.1 All-at-once replacement

The Lean reflected schema will move all at once from raw strings to typed rows.
We do **not** keep `List String` scenario atom fields alongside the typed fields in Lean.

Reason:

- the raw-string fields are exactly the ambiguity boundary this milestone is removing,
- dual fields create long-lived drift risk,
- and the strict count-preservation metadata already gives the audit enough visibility into normalization fidelity.

### 5.2 New reflected atom types

Add a dedicated reflected atom module, e.g. `lean/Mistaber/Reflected/Atom.lean`, with structures analogous to:

- `RPropTerm`
  - `predicate : String`
  - `args : List String`

- `RHoldsAtom`
  - `term : RPropTerm`
  - `world : String`

- `RHoldsOrigin`
  - constructors:
    - `asserted`
    - `endorsed`
    - `inherited (world : String)`

- `RHoldsViaAtom`
  - `origin : RHoldsOrigin`
  - `term : RPropTerm`
  - `world : String`

- `RDerivesAtom`
  - `world : String`
  - `term : RPropTerm`
  - `witnessRule : String`

- `RSafekAtom`
  - `kind : String`
  - `world : String`
  - `action : String`
  - `subject : String`
  - `context : String`

### 5.3 Scenario row replacement

Replace the current raw-string `RScenario` fields with a typed scenario row, e.g.:

- `RScenarioTyped`
  - `id`
  - `world`
  - `path`
  - `status`
  - `durationMs`
  - `holds : List RHoldsAtom`
  - `holdsVia : List RHoldsViaAtom`
  - `derives : List RDerivesAtom`
  - `safek : List RSafekAtom`
  - `errorKind`
  - `errorMessage`

The top-level `Snapshot` then becomes:

- `scenarios : List RScenarioTyped`

### 5.4 Loader changes

`lean/Mistaber/Reflected/Loader.lean` adds:

- decoders for `RPropTerm`, `RHoldsOrigin`, `RHoldsAtom`, `RHoldsViaAtom`, `RDerivesAtom`, `RSafekAtom`
- scenario decoder rewired to the typed atom arrays
- no decode path for the old raw `List String` fields

### 5.5 Bridge helpers

This milestone will also need small Lean-side helper functions to convert typed reflected terms into the abstract-layer terms:

- `propTermOf : RPropTerm -> PropTerm`
- `conclusionOf : RPropTerm -> Conclusion` for the supported conclusion fragment
- possibly `holdsOriginWitnessOf : RHoldsOrigin -> ...` depending on theorem shape

These helpers must be structurally recursive and axiom-free.
Crucially, `propTermOf` serializes the reflected typed row back into the existing abstract `PropTerm` string
representation. Milestone 4 does **not** replace `PropTerm` with a structured abstract datatype.

---

## 6. Bridge theorems to prove

### 6.1 `bridge.kripke.holds.reflected_implies_abstract`

**Target:** add as a new `proved` row.

> **Rebaseline 2026-04-22 (Phase D landing reality).** This row landed as
> **blocked-by-bridge, not proved.** A complete reference implementation exists at
> `lean/Mistaber/Bridge/Kripke.lean:reflected_implies_abstract` and compiles, but
> `#print axioms` reports `[propext]` on it and on its two helper lemmas. The
> leak is **structural**: `RPropTerm.canonicalRepr` uses `String.intercalate`;
> Lean 4 core's String operations pull `propext`; the theorem's conclusion
> mentions `propTermOf hv.term`, so the dependency is picked up at the
> *definition* level (not the proof level — no proof-side restructuring
> removes it). Under the repo's present audit contract
> (`lean/Audit.lean:trustedKernelAxioms := []` and the ledger's
> `axioms_used: []` gate on `proved` rows — see §2 I5 and
> `claims/ledger.yaml` header), this theorem is therefore not `proved`.
>
> **Decision taken:** option C (blocked-by-bridge, document the kernel-policy
> blocker, keep the theorem in-tree as reference material). Options A
> (admit `propext` into the trusted set) and B (redesign the bridge off
> String) were considered and deferred — they are policy changes, not Phase
> D implementation work.
>
> **Consequences for the rest of this milestone:**
> - `bridge.kripke.holds.reflected_implies_abstract` stays blocked-by-bridge;
>   the Audit.lean seed carries empty `formalTarget` for this row.
> - §6.2 (`paper.sec5.soundness_reflected_scenarios`) cannot route through
>   this bridge and therefore also stays blocked-by-bridge. See its updated
>   repair_note for the Python-side count-level evidence that M4 Phase A
>   already provides.
> - §6.3 (`paper.sec5.soundness.derives_has_active_rule`) is independent and
>   remains the Phase E target.
> - The `endorsed` abstract constructor (§3.3, Phase C) and the honest
>   soundness split (`holds_traces_to_assertion_or_endorsement`) stay
>   `proved` — they do not depend on `propTermOf`.

**Ledger rename:** the existing row `bridge.kripke.evaluator_agrees` is renamed to
`bridge.kripke.holds.reflected_implies_abstract`. The legacy name is retired because the theorem is
directional (soundness only) and the old "agrees" framing implied an iff the milestone does not prove.
This matches milestone-3's directional bridge-pair naming (e.g.
`bridge.rules.activation_pointwise_implies_reflected` / `..._reflected_implies_pointwise`).

The converse `bridge.kripke.holds.abstract_implies_reflected` is kept as a separately-named row at status
`blocked-by-bridge`; see §8.0.

Statement shape:

For the supported proposition fragment, every typed reflected `holds` atom present in a scenario yields the
corresponding abstract `KripkeLayer.holds` judgment in the abstract layer reconstructed from that same scenario
row. The inductive range spans all three abstract constructors after the `endorsed` constructor is added —
`asserted`, `inherited`, and the new `endorsed`.

This theorem is the main bridge outcome of the milestone.

Dependencies:

- typed `holds` normalization
- typed `holds_via` normalization
- reflected scenario-to-abstract Kripke reconstruction
- proposition-term conversion helper
- the `endorsed` constructor addition in `KripkeLayer.holds` (see §3.3)

### 6.2 `paper.sec5.soundness_reflected_scenarios`

**Target:** move from `blocked-by-bridge` to `proved`.

> **Rebaseline 2026-04-22.** Target reverts to **remains blocked-by-bridge.**
> The planned Phase D routing (via `bridge.kripke.holds.reflected_implies_abstract`
> → `holds_traces_to_assertion_or_endorsement`) is not available because
> §6.1 itself is blocked-by-bridge under the current zero-axiom kernel
> policy (see §6.1 rebaseline note for the structural propext analysis).
>
> What is *not* lost: M4 Phase A already delivers the required scenario-level
> count-preservation and typed correspondence on the Python side. Every
> `holds` atom in a pinned catalog scenario is paired with a matching
> `holds_via` atom under `normalization_counts`, and the strict consolidator
> gate fails if any ok-scenario shows `unsupported != 0`. That evidence is
> real and strictly-audited — it just lives at the reflection boundary, not
> inside Lean's abstract layer.
>
> Resumption conditions (either suffices):
>
> - **A.** Governance change: admit `propext` into
>   `lean/Audit.lean:trustedKernelAxioms` (amend §2 I5 and the ledger
>   header in the same change). §6.1 then proves, this row then proves.
> - **B.** PropTerm redesign: replace the String-backed `PropTerm` with a
>   structured datatype whose construction does not transit through Lean
>   core's String machinery. §6.1 then proves axiom-free, this row then
>   proves without a policy change.

Statement shape (preserved for when the row resumes):

Every reflected typed `holds` atom on the pinned scenario catalog has a traceable witness on the abstract side.

Proof strategy (preserved for reference):

1. use `bridge.kripke.holds.reflected_implies_abstract` to convert the reflected atom into abstract `holds`,
2. apply milestone 3's `holds_traces_to_assertion` **after it has been revalidated under the new
   `endorsed` constructor** (see §3.3). If the row had to split, step 2 uses whichever sub-row of the
   split applies to the atom's origin.
3. transport the witness back into reflected scenario language.

This is intentionally narrower than paper-wide soundness. It proves the reflected scenario fragment, not the entire solver.

### 6.3 `paper.sec5.soundness.derives_has_active_rule`

**Target:** move from `blocked-by-bridge` to `proved`.

Statement shape:

Every reflected typed `derives` atom exposes a rule witness that is active in the reflected rule layer and whose
head matches the derived conclusion.

Extractor precondition:

- every accepted typed `derives` row carries `witness_rule`
- `witness_rule` must name a rule already present in the reflected rule/scope snapshot
- if a raw `derives` atom cannot be paired with such a rule, it is unsupported and `--strict` must fail

**Universal quantification (F3).** The theorem statement must range universally over `RDerivesAtom`,
not existentially over today's catalog. The current pinned catalog emits zero `derives` atoms
(§11.5), so the theorem lands *vacuously true* on today's snapshot. This is acceptable for the
milestone landing, but the repair_note for the row must explicitly record:

- the quantification is universal,
- the current extensional witness set is empty by catalog design,
- and the row remains honest once a future catalog entry emits a `derives` atom — no re-proof will
  be required because the theorem is already universal.

A catalog-widening task to add at least one scenario that emits a `derives` atom is **not** part of
milestone 4 acceptance; it is milestone 5 input. Milestone 4 acceptance requires only that the
theorem be phrased universally and ride the `witness_rule` extractor precondition.

Important boundary:

This milestone proves a **witness theorem over typed reflected atoms and the reflected rule layer**.
It does **not** introduce a full Prop-level reflected `Derives` evaluator in Lean.

That is exactly why this row is in scope while a full reflected derivation semantics is not.

### 6.4 `bridge.safek.no_permission_under_unresolved_reflected` (conditional)

This row is **conditional / stretch**, not required for milestone success.

It is included only if it can be stated and proved using:

- typed reflected `safek` atoms,
- typed reflected `derives` atoms,
- conclusion-shape classification (`permitted(...)` vs other heads),
- and the existing reflected rule-layer bridge,

without introducing a new Prop-level reflected Derives evaluator.

If that reduction is not available cleanly, this row remains `blocked-by-bridge` and becomes milestone 5 input.

Cascade note:

If this reflected safek row lands, the abstract
`model.safek.integrity.no_permission_under_unresolved` row becomes a **cascade candidate**, not a free corollary.
It moves only if milestone 4 also adds an explicit bridge-lift theorem from reflected `RSafekAtom` evidence to
the abstract safek statement. Without that extra lift, both rows stay blocked.

### 6.5 New support lemmas

This milestone will likely need new `proved` support rows such as:

- `bridge.holds.normalization_roundtrip_faithful`
- `bridge.holds_via.normalization_roundtrip_faithful`
- `bridge.derives.normalization_roundtrip_faithful`
- `bridge.safek.normalization_roundtrip_faithful`
- `bridge.scenarios.typed_atom_count_preserved`
- `bridge.derives.witness_rule_scoped_in_snapshot`

Exact naming can adjust during implementation, but the point is the same:
the normalizer and its count-preservation bridge must be named obligations, not incidental code.
Their semantic content is roundtrip faithfulness on accepted raw atoms:

```text
encode (decode raw) = raw
```

for every supported scenario atom row in the pinned catalog.

---

## 7. Ledger deltas expected

### 7.1 Rows expected to move to `proved`

Minimum target set:

1. `bridge.kripke.holds.reflected_implies_abstract` (renamed from the retired `bridge.kripke.evaluator_agrees`)
2. `paper.sec5.soundness_reflected_scenarios`
3. `paper.sec5.soundness.derives_has_active_rule`

> **Rebaseline 2026-04-22 — landing status.** Of the three minimum targets,
> only #3 remains on course for Phase E. Rows #1 and #2 landed as
> **blocked-by-bridge** due to a structural propext leak through
> `propTermOf` / Lean core's String machinery under the current zero-axiom
> kernel policy. See §6.1 and §6.2 rebaseline notes. The retire of
> `bridge.kripke.evaluator_agrees` still happened (its successor rows just
> both land blocked), and the revalidation candidate
> `paper.sec5.soundness.holds_traces_to_assertion` did split into the new
> `paper.sec5.soundness.holds_traces_to_assertion_or_endorsement` as
> anticipated under this section's "Revalidation candidate" clause — that
> row is `proved`.

**Renames / retires:** the existing ledger row `bridge.kripke.evaluator_agrees` is retired as part of this
milestone. Its repair_note must point at `bridge.kripke.holds.reflected_implies_abstract` and
`bridge.kripke.holds.abstract_implies_reflected`, with no Lean target on the retired row.

**Revalidation candidate:** `paper.sec5.soundness.holds_traces_to_assertion` is a milestone-3 `proved` row
whose inductive range must extend to cover the new `endorsed` constructor (§3.3). One of three outcomes
must be recorded in the ledger during milestone 4:

- the existing theorem statement survives unchanged under the new case and is re-verified axiom-free, or
- the statement is split into named sub-rows (e.g.
  `paper.sec5.soundness.holds_traces_to_assertion_or_endorsement`) and the originals are retired with an
  explicit repair_note naming the split, or
- the original statement is refuted under the new constructor with an explicit counterexample.

A silent re-proof under the same name at a weaker meaning is forbidden.

Conditional / stretch:

4. `bridge.safek.no_permission_under_unresolved_reflected`

### 7.2 New rows likely to be added

At minimum, add named rows for typed normalization rather than hiding that work inside extractor prose.

**Default (preferred): collapse the four per-class roundtrip rows into a single ledger row** stated
uniformly over `RScenarioTyped`:

- `bridge.scenarios.typed_atoms_roundtrip_faithful` — one row whose content is "for every accepted
  typed atom across the four predicate classes, `encode (decode raw) = raw` on the pinned catalog"
- `bridge.scenarios.typed_atom_count_preserved`
- `bridge.derives.witness_rule_scoped_in_snapshot`

Expand the roundtrip row back into the per-class variant list only if the uniform proof cannot be
stated (e.g., one predicate class needs a structurally different encoder/decoder pair that breaks the
uniform induction). In that fallback, use:

- `bridge.holds.normalization_roundtrip_faithful`
- `bridge.holds_via.normalization_roundtrip_faithful`
- `bridge.derives.normalization_roundtrip_faithful`
- `bridge.safek.normalization_roundtrip_faithful`

alongside the two non-roundtrip rows above.
- `bridge.kripke.holds.abstract_implies_reflected` (`blocked-by-bridge`, not expected to move here —
  this is the directional-pair mate of row #1 above and replaces the retired
  `bridge.kripke.evaluator_agrees` for the converse direction)

If implementation collapses some of these into fewer declarations, that is acceptable, but the ledger must still name:

- the typed normalization theorem(s),
- and the count-preservation theorem / executable check.

Those normalization rows are not generic decidability claims. Their content is faithful roundtrip back to the
raw accepted atom surface on the pinned catalog.

### 7.3 Rows explicitly not promised to move

Not all currently blocked rows should move in this milestone.
In particular:

- `paper.sec5.completeness`
- `paper.sec5.completeness_reflected_scenarios`
- `paper.sec5.confluence`
- `bridge.kripke.holds.abstract_implies_reflected`
- `bridge.rules.activation_reachable_completeness`
- `bridge.grounded.accessible_agrees_with_edges`
- provenance bridge rows
- `model.safek.integrity.no_permission_under_unresolved` unless the conditional safek bridge closes cleanly

remain blocked for principled reasons, not because the milestone failed.

---

## 8. What stays blocked-by-bridge afterward

### 8.0 `bridge.kripke.holds.abstract_implies_reflected`

Stays blocked because this is the missing completeness direction for the Kripke bridge:
from abstract `holds` on the reconstructed scenario input to membership in the reflected typed `holds` set.
Typed reflection alone cannot prove the solver emitted every intended conclusion. This row is the
explicit mate of the directional-bridge pair introduced in §6.1 and replaces the stale
`bridge.kripke.evaluator_agrees` iff framing.

### 8.1 `paper.sec5.completeness`

Stays blocked because typed reflection is still not a solver-correctness theorem.
Completeness needs a correspondence theorem between the intended model and the ASP program, not just typed atoms.

### 8.2 `paper.sec5.completeness_reflected_scenarios`

Stays blocked for the same reason.
Typed reflected atoms tell us what the solver produced, not that it produced **all** intended conclusions.

### 8.3 `paper.sec5.confluence`

Its remaining sub-claims are still about evaluation order, duplicate elimination, and world-local consistency under solver execution.
Typed atoms are necessary, but not sufficient, to prove solver-order invariance.

### 8.4 `bridge.rules.activation_reachable_completeness`

Still a clingo-correctness claim.
Typed reflected semantics does not prove the grounder enumerated every reachable-closed activation witness.

### 8.5 Provenance bridge rows

- `paper.sec5.provenance.inheritance_preserves_source`
- `paper.sec5.provenance.derivation_preserves_source`

likely remain blocked unless milestone 4 also normalizes provenance-bearing scenario evidence.
That is deliberately out of scope here.

### 8.6 Safek rows depending on a reflected derivation semantics

If `bridge.safek.no_permission_under_unresolved_reflected` cannot be discharged as a local typed-row theorem, it stays blocked and becomes a milestone 5 input.

---

## 9. Zero-axiom contract

Every new `proved` row in this milestone must satisfy the same contract as milestone 3:

1. `#print axioms` returns no axioms.
2. `lake exe MistaberAudit` emits the row with `axioms_used: []`.
3. `tools/lean_audit/generate_report.py --strict` accepts the row.

Implementation guidance:

- prefer direct structural recursion and explicit induction,
- avoid proof patterns that route through simp-heavy `List` lemmas if they leak `propext`,
- inline small list-length / membership helpers when needed, as in milestone 3's `length_map_axfree`,
- avoid `List.all_eq_true`, `Bool.and_eq_true`, or similar lemmas if they bring in quotient/propext infrastructure.

The milestone must preserve the existing audit discipline, not bypass it.

---

## 10. Acceptance criteria

The milestone is complete only if all of the following hold:

1. The typed extractor emits structured atoms for every scenario in `CATALOG`; no scenario silently loses atoms.
2. Every raw atom in the four targeted predicate classes is accounted for as either typed or explicitly unsupported.
3. `--strict` verifies typed atom count matches raw atom count on every scenario row in the success case, and fails on any mismatch or unsupported spill.
4. A regression test in `tools/lean_audit/tests/` pins `typed + unsupported = raw` per scenario and per
   predicate class, and pins `--strict` rejection when those counts do not balance.
5. A regression test in `tools/lean_audit/tests/` pins the `derives` witness-rule contract: accepted typed
   `derives` rows must carry `witness_rule`, and that rule must have a reflected scope entry in the same snapshot.
6. At least three ledger rows transition from `blocked-by-bridge` to `proved`.
7. Every newly-proved theorem is axiom-free.
8. `lake build` is clean.
9. `lake exe MistaberAudit` is clean and reports no non-empty `axioms_used` for new `proved` rows.
10. `pytest tools/lean_audit/tests -q` is green.
11. `ruff check` and `ruff format --check` are clean.
12. Reviewers expect the deterministic `snapshot_hash` to change because the snapshot acquires typed scenario
    atoms and `normalization_counts`; this hash delta is part of the milestone's acceptance surface, not a regression.

Stretch acceptance:

13. `bridge.safek.no_permission_under_unresolved_reflected` transitions to `proved` without introducing a Prop-level reflected Derives evaluator.

---

## 11. Risks and open questions

### 11.1 Parser cost vs term fidelity

The current snapshot note is correct: the atoms carry structured content that is more expensive to parse than to string-match.

Risk:

- a parser broad enough to admit arbitrary nested ASP terms will balloon scope,
- while a parser too narrow will reject legitimate scenario atoms and turn the milestone into unsupported churn.

Decision in this spec:

- stay narrow,
- target only the grammar actually emitted by the pinned catalog,
- and fail loud outside that grammar.

### 11.2 Fallback if parser complexity is still too high

Fallback path, in order:

1. Keep the milestone Python-normalized rather than Lean-parsed.
   Lean consumes typed JSON only; it does not parse raw strings itself.
2. If one predicate class proves materially broader than expected, stage the implementation internally:
   - Phase A: `holds` / `holds_via`
   - Phase B: `derives`
   - Phase C: `safek` if it can be done without pulling in milestone 5 work
3. If `safek` normalization or theorem work requires a reflected Prop-level Derives evaluator, stop and explicitly leave the safek row blocked.

What is **not** an acceptable fallback:

- silently retaining raw strings in Lean "for now",
- silently dropping unsupported atoms,
- or marking bridge rows `proved` on the basis of Python parsing alone without named Lean theorems.

### 11.3 Supported-fragment pressure

The supported fragment must be stated by grammar, not by examples.
If the pinned scenarios begin emitting deeper nested terms during implementation, the milestone must either:

- widen the grammar explicitly and update the spec/ledger, or
- classify those atoms unsupported and fail `--strict`.

### 11.4 Safek scope pressure

The safek row is the most likely scope-creep vector.
If proving it requires a full reflected derivation semantics, that is milestone 5 and must not be smuggled into milestone 4.

### 11.5 Current catalog sparsity

The pinned catalog currently emits zero `derives` atoms and zero `safek` atoms.
That does **not** remove these classes from milestone 4, but it does tighten the honesty requirement:

- the extractor and schema still have to support them,
- the rule-witness / safek bridge statements must be phrased over accepted typed rows in general, not only over
  today's non-empty scenario population,
- and no row should be marked `proved` merely because the current catalog happens to make the quantified set empty.

---

## 12. Recommended implementation shape

Recommended approach for the milestone:

1. Phase A: add Python-side normalizers, `normalization_counts`, and the count-preservation regression tests in
   the same patch. Do not defer the tests until the end.
2. Extend Phase A with the `derives` witness-rule join and the strict-gate test that rejects any accepted
   `derives` row whose `witness_rule` lacks a reflected scope entry.
3. Replace the Lean scenario schema all at once with typed atom structures.
4. Rebuild `Bridge.Scenarios` on typed rows.
5. Add the `endorsed` constructor to `Mistaber.Model.KripkeLayer.holds` (F2 decision —
   `endorsed` is a direct local support at `W`, not parent-mediated inheritance; see §3.3).
   Keep abstract `PropTerm` unchanged.
6. Revalidate milestone-3's `paper.sec5.soundness.holds_traces_to_assertion` under the new constructor.
   Either re-verify axiom-free, split into named sub-rows, or refute with a counterexample — ledger
   must record the outcome per §7.1's "Revalidation candidate" clause. Do this BEFORE step 7 so the
   soundness row is not claimed against a stale statement.
7. Prove `bridge.kripke.holds.reflected_implies_abstract` (F1 decision — directional rename,
   sound direction only).
8. Retire the stale `bridge.kripke.evaluator_agrees` ledger row with a pointer-only repair_note
   to the directional pair.
9. Use the soundness bridge to discharge `paper.sec5.soundness_reflected_scenarios`.
10. Add the reflected `derives` witness theorem.
11. Attempt the conditional safek theorem only if it stays on the typed-row side and does not require milestone 5 semantics.

This sequencing maximizes leverage:

- the typed schema is the prerequisite for everything else,
- `holds` / `holds_via` unlock the highest-value paper row first,
- and `derives` can then be proved without pretending that a full reflected derivation logic already exists.

> **Rebaseline 2026-04-22 — Phase landing reality.** Steps 1–6 and 8 landed
> as specified (Phases A, B, C + ledger retirement of
> `bridge.kripke.evaluator_agrees`). Step 7 landed as a compiling reference
> implementation but **not as a `proved` row** — see §6.1 rebaseline note
> for the structural propext analysis. Step 9 consequently cannot discharge
> `paper.sec5.soundness_reflected_scenarios` as a `proved` row — see §6.2
> rebaseline note. Steps 10 and 11 are independent of the §6.1 blocker and
> remain the Phase E targets. Both blocked rows carry repair_notes that
> name either governance (admit `propext`) or a PropTerm redesign as the
> resumption conditions.
