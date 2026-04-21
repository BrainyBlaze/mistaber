# Lean Formalization and Validation Spine: Design

**Status:** Draft for user review (2026-04-21). If approved, the next step is `superpowers:writing-plans`.

**Scope:** Build an executable Lean-based audit spine for Mistaber's formal theory. The spine must ingest normalized artifacts extracted from the real repo, formalize the abstract mathematics in Lean, classify every formalizable claim from the paper/docs/code, prove what is true, and identify false, underspecified, or implementation-divergent claims so the theory can be repaired rather than merely rephrased.

This is not a narrow "prove Section 5" project. It is a merged-theory validation effort spanning the paper, the formal docs, and the implementation invariants that actually exist in the repository today.

---

## 1. Problem

### 1.1 The current theory surface is split across three different semantics

Mistaber's published theory is not currently presented as one clean formal object.
It is split across at least three distinct layers in the implementation:

- **Proposition inheritance** in `mistaber/ontology/worlds/kripke_rules.lp`
- **Rule activation and derivation** in `mistaber/ontology/engine/priorities.lp`
- **Uncertainty and policy resolution** in `mistaber/ontology/engine/safek.lp`

That split already matters:

- `holds/2` in `kripke_rules.lp` models proposition visibility via assertion, endorsement, and inheritance.
- `active_in_world/2` in `priorities.lp` models rule visibility.
- `derives/2` in `priorities.lp` and `safek.lp` models conclusion production, not mere inherited truth.
- `safek/5`, `sfek_sfeika/4`, and policy predicates add a separate uncertainty layer that the paper often treats informally.

The paper compresses these layers into a cleaner story than the repo actually implements. Lean must therefore validate a corrected mathematical model, not just transcribe the paper's current prose.

### 1.2 The paper's formal claims are not uniformly mechanization-ready

`paper/sections/05-formal-properties.tex` states soundness, completeness, termination,
decidability, confluence, and provenance claims. Some of these are plausible, but several
currently depend on hidden assumptions:

- The paper often speaks as if `holds` alone captures the system's semantics.
- The completeness proof assumes an unstated correspondence between the intended Kripke model and the actual ASP program.
- The confluence section talks as if a generic notion of `holds(neg P, W)` exists, while the implementation is proposition-shaped and world-local, not a generic classical negation framework.
- Complexity claims are stated for "Mistaber" as a whole, but the real engine includes aggregates, policy facts, uncertainty propagation, and runtime configuration that need a sharper fragment boundary.

Without a claim inventory and proof boundary, Lean work will either become fabricated abstraction detached from the repo or a pile of local proofs with no theory repair output.

### 1.3 The repo currently has no formal audit spine

Today the repo has:

- a paper and formal explanatory docs,
- generated ontology artifacts,
- a DSL build pipeline,
- and a runnable ASP engine,

but it does **not** have:

- a Lean project,
- a machine-readable claim ledger,
- a normalized bridge from ontology artifacts into Lean,
- or an audit report that says which published claims are true, false, underspecified, or mismatched against implementation.

That missing spine is the actual problem this spec solves.

---

## 2. Goals and non-goals

### Goals

1. **Treat the abstract mathematical model as authoritative.** If the paper and implementation disagree, the goal is to identify the true defended model, then repair paper and code as needed.
2. **Formalize all mathematically formalizable claims** from the paper, `docs/explanation/formal/*`, and all scoped implementation assertions drawn from the semantic modules and build/validation constraints named in this spec.
3. **Build one executable Lean workspace** that supports abstract proofs, reflected artifact evaluation, and bridge checking.
4. **Make the reflected model executable from repo artifacts.** Lean must consume normalized extracted data generated from the real ontology/build pipeline, not hand-copied examples.
5. **Preserve first-class failure modes.** A failed proof, a false theorem, an underspecified claim, and an artifact mismatch must be distinguishable outputs.
6. **Separate semantic layers explicitly.** The formalization must distinguish at minimum:
   - proposition inheritance (`holds`)
   - rule activation (`activeInWorld`)
   - derivation (`derives`)
   - uncertainty/policy (`safek`)
7. **Produce a reusable audit product.** The output must be a durable claim ledger plus generated audit report, not just a set of Lean files that happen to compile once.
8. **Support theory repair.** The system must tell us how to rewrite false or underspecified claims into correct ones.

### Non-goals

- Proving faithfulness of the halachic encoding to the source texts. That remains an interpretive and scholarly question outside Lean's scope.
- Parsing arbitrary ASP syntax inside Lean. The Lean side consumes a normalized snapshot, not raw `.lp`.
- Formalizing every narrative sentence in the paper. Only mathematically formalizable claims are required targets.
- Solving all future extension semantics now. The first spine targets the current repo theory surface, with explicit room for later expansion.
- Replacing Clingo with Lean execution. Lean is the audit referee, not the production inference engine.

---

## 3. Architecture

### 3.1 Core invariants

> **I1 (Ledger completeness).** Every mathematically formalizable claim in scope has a stable ledger entry with source reference, normalized formal target, and current status.
>
> **I2 (Deterministic reflection).** The normalized snapshot consumed by Lean is generated deterministically from repository artifacts and records enough provenance to trace every reflected datum back to its source file and extraction rule.
>
> **I3 (Explicit semantic separation).** The Lean theory never collapses `holds`, `activeInWorld`, `derives`, and `safek` into one judgment. Paper claims that currently blur these layers are rewritten against the corrected abstract model.
>
> **I4 (Bridge failures are first-class results).** If the reflected repo artifacts do not satisfy the abstract model or its derived theorems, the result is a classified audit finding, not silent normalization.
>
> **I5 (Executable audit output).** Every audit run emits a machine-readable and human-readable report showing proved, refuted, underspecified, artifact-mismatch, and blocked-by-bridge claims.

### 3.2 Four-layer design

1. **Claim ledger**
   A stable inventory of theorem-like content from the paper, formal docs, and the scoped implementation assertions named in this spec.

2. **Abstract model**
   The corrected mathematical core formalized directly in Lean.

3. **Executable reflected model**
   Lean data generated from normalized repo artifacts.

4. **Bridge layer**
   Theorems and executable checks relating the reflected model to the abstract one.

### 3.3 Diagram

```text
                    Paper / Docs / Code Invariants
                               |
                               v
                     +-----------------------+
                     |      Claim Ledger     |
                     | id, source, target,   |
                     | status, repair notes  |
                     +-----------+-----------+
                                 |
                  +--------------+--------------+
                  |                             |
                  v                             v
      +-----------------------+       +------------------------+
      |   Abstract Lean Model |       | Reflected Lean Model   |
      | worlds, holds, rules, |       | extracted worlds,      |
      | derives, safek,       |       | scopes, overrides,     |
      | provenance, policies  |       | makor, policies, etc.  |
      +-----------+-----------+       +------------+-----------+
                  |                                |
                  +---------------+----------------+
                                  v
                        +----------------------+
                        |    Bridge Checks     |
                        | theorem or executable|
                        | correspondence tests |
                        +----------+-----------+
                                   |
                                   v
                        +----------------------+
                        |   Audit Report       |
                        | proved / refuted /   |
                        | underspecified /     |
                        | mismatch / blocked   |
                        +----------------------+
```

---

## 4. Claim coverage and taxonomy

### 4.1 Sources included in scope

The initial ledger covers:

- `paper/sections/05-formal-properties.tex`
- `paper/appendices/C-proofs.tex`
- `docs/explanation/formal/modal-logic.md`
- `docs/explanation/formal/multi-world-semantics.md`
- `docs/explanation/formal/source-chain.md`
- `docs/explanation/formal/safek-calculus.md`
- all formalizable implementation assertions encoded in:
  - `mistaber/ontology/worlds/kripke_rules.lp`
  - `mistaber/ontology/engine/priorities.lp`
  - `mistaber/ontology/engine/safek.lp`
  - `mistaber/dsl/build.py`
  - validation-relevant build/type-check constraints as needed

The formal docs are **inputs**, not automatically truths. They are claim sources to be reconciled with the paper and repo.

### 4.2 Claim classes

Each claim gets one or more of the following classes:

- `definition`
- `theorem`
- `lemma`
- `corollary`
- `invariant`
- `bridge-obligation`
- `complexity-claim`
- `implementation-constraint`

### 4.3 Status taxonomy

Each ledger entry is classified as exactly one of:

- `proved`
- `refuted`
- `underspecified`
- `artifact-mismatch`
- `blocked-by-bridge`
- `deferred`

Status meanings:

- `proved`: formal statement exists and Lean proves it in the intended layer.
- `refuted`: Lean or an executable check produces a counterexample.
- `underspecified`: original source claim is too vague to formalize without adding missing assumptions.
- `artifact-mismatch`: the claim may be coherent abstractly, but the extracted repo artifacts do not satisfy it.
- `blocked-by-bridge`: the abstract and reflected models exist, but the correspondence theorem needed to discharge the claim is not yet complete.
- `deferred`: intentionally moved out of the current milestone.

### 4.4 Claim normalization rule

Every source claim is stored twice:

1. `source_form`
   The original wording with source citation.

2. `formal_target`
   The corrected Lean-facing statement, including any repair note if the source wording had to be split or rewritten.

This prevents the project from silently replacing published claims with easier internal ones.

---

## 5. Abstract Lean model

### 5.1 Required semantic split

The abstract model must represent the following as distinct objects:

- `World`
- `PropTerm`
- `RuleId`
- `SourceRef`
- `Conclusion`
- `SafekCase`
- `holds : PropTerm -> World -> Prop`
- `activeInWorld : RuleId -> World -> Prop`
- `derives : World -> Conclusion -> Prop`
- `safek : SafekCase -> Prop`
- provenance relations and policy relations

The corrected theory must reflect the actual repo split:

- `holds` is about asserted, endorsed, and inherited propositions.
- `activeInWorld` is about rule availability under scope and override.
- `derives` is about conclusions yielded by active rules with satisfied conditions.
- `safek` is a separate uncertainty layer that can itself induce derived conclusions or block permissions.

### 5.2 Core theory modules

The Lean workspace should be organized around at least these conceptual modules:

- `Mistaber.Model.WorldGraph`
- `Mistaber.Model.Kripke`
- `Mistaber.Model.Rules`
- `Mistaber.Model.Derivation`
- `Mistaber.Model.Provenance`
- `Mistaber.Model.Safek`
- `Mistaber.Model.Policy`
- `Mistaber.Claims.Ledger`
- `Mistaber.Bridge.*`
- `Mistaber.Report.*`

Module names can change during implementation, but the conceptual split should remain.

### 5.3 Theorem families expected in the abstract layer

The abstract layer should support theorem families such as:

- finiteness and acyclicity of the world graph
- correctness of transitive ancestry
- soundness/completeness of the corrected abstract inheritance semantics
- provenance preservation
- finite decidability for explicitly bounded fragments
- uncertainty integrity properties such as "no permitted conclusion under unresolved safek" for the modeled fragment

Important: the paper's current theorem names are **not** assumed to survive unchanged. For example:

- the current confluence theorem may need to be restated as a non-duplication, non-ambiguity, or world-local consistency theorem over the corrected proposition language;
- complexity claims may need to be restricted to the reflected finite fragment rather than "Mistaber" globally.

---

## 6. Executable reflected model

### 6.1 Reflection boundary

Lean will not parse raw ASP. Instead, the repo will generate a normalized snapshot from:

- generated ontology modules in `mistaber/ontology/`
- selected DSL build metadata from `mistaber/dsl/build.py`
- generated predicate/rule/source facts
- selected runtime-default policy facts as needed

The normalized snapshot is the stable interface between the repo and Lean.

### 6.2 Snapshot contents

The first snapshot format must include at minimum:

- world declarations
- accessibility edges
- transitive ancestry inputs if precomputed, or enough data to recompute them
- rule IDs
- scope facts
- override facts
- override modes / conditions where representable
- rule-to-conclusion mappings
- `makor` facts
- `madrega` facts
- policy defaults and overrides needed for the modeled fragment
- uncertainty rule metadata needed to replay the `safek` layer
- provenance for extracted items: source file, line or generation source, and extraction phase identifier

### 6.3 Supported semantic modules

The initial reflected model must explicitly support the generated semantics in:

- `mistaber/ontology/worlds/kripke_rules.lp`
- `mistaber/ontology/engine/priorities.lp`
- `mistaber/ontology/engine/safek.lp`

The extractor may model these modules via normalized schemas rather than general rule parsing, but it must verify that the generated artifacts still match the supported template. If not, the audit result is `blocked-by-bridge` or `artifact-mismatch`, not silent acceptance.

### 6.4 Determinism and reproducibility

The snapshot generation step must be deterministic:

- same repo state -> same normalized snapshot bytes
- provenance records must be stable
- the audit report must record the exact commit SHA and snapshot hash it was run against

---

## 7. Bridge layer

### 7.1 Bridge obligations

Bridges relate the reflected model to the abstract one. Examples:

- extracted world graph satisfies abstract world-graph assumptions
- reflected `holds` evaluator agrees with abstract inheritance semantics for supported proposition forms
- reflected rule activation agrees with abstract override semantics
- reflected safek/policy behavior agrees with abstract uncertainty semantics for the supported fragment

### 7.2 Bridge outcomes

Each bridge attempt can end in:

- theorem proved
- executable equality / inclusion check passed
- counterexample found
- unsupported artifact shape
- insufficient normalization information

These map directly into ledger statuses.

### 7.3 No hidden trust

Any unproved bridge assumption must be named explicitly as a ledger item.
The system must not hide trust boundaries in comments or implementation folklore.

---

## 8. Audit workflow

### 8.1 End-to-end loop

1. Rebuild or verify generated ontology artifacts.
2. Generate normalized snapshot from repo artifacts.
3. Load snapshot into Lean.
4. Evaluate reflected semantics and bridge checks.
5. Attempt proofs for abstract and reflected claims.
6. Emit updated ledger statuses.
7. Generate machine-readable and human-readable audit reports.
8. Produce a theory-repair backlog from all non-`proved` outcomes.

### 8.2 Theory-repair output

For every non-`proved` claim, the audit output must record one of:

- stronger assumptions required
- corrected theorem statement
- implementation bug or divergence
- paper/doc wording repair required
- bridge work still missing

This makes Lean a theory-repair engine rather than a pass/fail ornament.

---

## 9. Expected early findings

These are not guaranteed outcomes, but they are likely enough to be designed for up front.

### 9.1 `holds` / `derives` mismatch

The paper's Section 5 currently speaks as if one `holds` judgment captures the system's semantic meaning. The implementation distinguishes:

- `holds` / `holds_via` in `kripke_rules.lp`
- `active_in_world` and `derives` in `priorities.lp`
- additional `derives` behavior in `safek.lp`

The first formal repair is therefore expected to split paper claims across these judgments rather than force a false unification.

### 9.2 Confluence likely needs restatement

The paper's confluence theorem currently speaks in terms like `holds(neg P, W)` and "at most one truth value."
The real encoding is not a generic classical negation framework. The mechanically defensible theorem is more likely to be one of:

- path-insensitive inheritance of identical propositions,
- non-duplication / idempotence,
- or world-local consistency for a corrected proposition fragment.

### 9.3 Completeness depends on an explicit bridge

The current completeness argument assumes a semantic correspondence between intended Kripke truth and the ASP program, but does not isolate the bridge theorem. Lean is expected to force this split:

- abstract completeness theorem
- reflected completeness theorem for supported artifacts
- bridge obligation connecting the two

### 9.4 Complexity claims need fragment boundaries

Once uncertainty, aggregates, policy facts, and runtime configuration are included, broad claims like "query answering in P" may need to be scoped to a particular finite reflected fragment or to specific query classes.

### 9.5 Provenance claims may require layer-specific proof

The provenance story in the paper is stronger than a mere "every rule has a makor." The formalized theorem may need to separate:

- source completeness of rules,
- propagation of provenance through inheritance,
- and preservation of source traceability through derived conclusions.

---

## 10. Deliverables

### 10.1 Primary deliverables

- A Lean workspace checked into the repo.
- A normalized extraction pipeline from ontology/build artifacts into Lean-ingestable data.
- A claim ledger covering all in-scope mathematically formalizable claims.
- Abstract Lean definitions and theorem files.
- Reflected Lean model and executable bridge checks.
- Generated audit report(s).
- A theory-repair backlog mapping failed claims to paper/code/model changes.

### 10.2 Report outputs

At minimum the audit output should include:

- repo commit SHA
- snapshot hash
- claim-by-claim status
- theorem / check artifact path
- reason for failure or blocking
- recommended repair action

---

## 11. Testing and verification strategy

### 11.1 Extraction tests

- snapshot generation is deterministic
- extracted worlds/edges/rules/makor facts match known ontology fixtures
- unsupported artifact shapes fail loudly

### 11.2 Lean verification

- abstract model compiles
- reflected model compiles
- bridge checks run on the extracted snapshot
- representative claims from each status class are exercised

### 11.3 Regression protection

The audit spine should become runnable in CI so future theory or ontology changes surface as:

- theorem regressions
- bridge regressions
- or newly changed claim classifications

---

## 12. Success criteria

- We can regenerate a deterministic normalized snapshot from repo artifacts.
- Every in-scope formalizable claim has a ledger entry.
- The Lean workspace proves a nontrivial set of abstract and reflected claims.
- At least one published claim is either formally repaired or formally refuted with a precise counterexample.
- The audit report tells us, in a stable machine-readable way, what the currently defended theory is.
- The system distinguishes proof failure from theory failure from bridge incompleteness.

---

## 13. Rollout shape

This design intentionally sets up a multi-phase implementation:

1. Lean workspace + ledger scaffold
2. normalized extraction pipeline
3. abstract model
4. reflected model
5. bridge layer
6. audit report generation
7. theory-repair pass over paper/docs/code

The implementation plan should preserve that order, because later phases depend on earlier artifacts staying crisp and machine-checkable.
