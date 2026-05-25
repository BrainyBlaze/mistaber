# XLOG System Model

This file defines the target shape of Mistaber as an XLOG-native system. Exact
predicate names are governed by `ontology/catalog.yaml`; examples here show the
intended architecture, not permission to bypass the catalog.

## Program Layers

### Core Ontology Layer

Defines stable public predicates, domains, category relations, authority models,
source references, and provenance hooks.

Expected location:

```text
xlog/programs/core/
```

### Corpus Layer

Contains source-specific encodings. Each source slice gets a small module with
source facts, local helper predicates, and derived law rules.

Expected location:

```text
xlog/programs/corpus/<work>/<chapter-or-section>/<slice>.xlog
```

### World And Authority Layer

Represents disputes, accepted authorities, uncertainty, and authority contexts
when needed by the source.

Expected location:

```text
xlog/programs/worlds/
```

### Provenance Layer

Connects facts and rules to source references, reviewer decisions, and evidence
manifests.

Expected location:

```text
xlog/programs/provenance/
```

### Scenario Layer

Contains executable validation cases. Scenarios import program modules and
emit queried outputs. Expected answers live in QA evidence files and are compared
by the validation runner.

Expected location:

```text
xlog/scenarios/<slice-id>/
```

## Predicate Categories

Entity predicates:

- people, authorities, objects, foods, vessels, times, places, actions.

Taxonomy predicates:

- legal categories, food categories, action categories, impurity categories,
  source categories.

Normative predicates:

- prohibition, permission, obligation, exemption, stringency, leniency,
  invalidation, validity.

Condition predicates:

- context facts, thresholds, mixtures, intent, sequence, dependency, exception.

Authority-context predicates:

- who holds a view, which authority context is active, which authority is
  accepted, and how disputes are represented.

Provenance predicates:

- source references, rule ids, evidence artifact ids, explanation links, human
  verdict links.

## Encoding Rules

- Encode source facts separately from derived law conclusions.
- Use provenance facts for every source-backed rule.
- Keep commentary and inferred assumptions distinguishable.
- Represent disputes explicitly; do not collapse them into one conclusion unless
  the source itself resolves the dispute.
- Prefer reusable canonical predicates for legal concepts.
- Introduce helper predicates only for local computation.
- Promote helpers only through ontology review.

## Scenario Rules

Each source slice should include:

- positive scenario;
- negative scenario;
- boundary scenario;
- dispute or authority scenario when applicable;
- provenance/explanation scenario.

Scenarios must query user-visible conclusions with `?-` and must not expose
private helper internals as expected outputs.

## XLOG Language Constraints

Generated `.xlog` must stay inside documented XLOG source forms:

- declare predicates with `pred`;
- map ontology domain names to scalar XLOG types with `domain`;
- use `private pred` for module-local helpers;
- import modules with `use`;
- use `?-` queries for scenario outputs;
- use stratified deterministic `not` only after variables are positively bound
  earlier in the rule body.

The ontology catalog is metadata. It does not by itself make a type legal in
XLOG; every emitted domain must lower to `u32`, `u64`, `i32`, `i64`, `f32`,
`f64`, `bool`, or `symbol`.

## Epistemic And Authority Contexts

Do not conflate Mistaber authority contexts with XLOG epistemic world views.

Ordinary halachic dispute modeling should use ordinary relational predicates
unless the slice explicitly requires XLOG epistemic literals. If epistemic
literals are used, the slice must declare the epistemic mode, stay inside the
accepted bounded source forms, and satisfy the epistemic boundary gate in
[VALIDATION_CONTRACT.md](VALIDATION_CONTRACT.md).

## Provenance Shape

Every encoded law should support this trace:

```text
Sefaria MCP reference
  -> source claim
  -> ontology grounding decision
  -> XLOG fact or rule
  -> scenario output
  -> explain/provenance evidence
  -> human verdict
  -> merged slice
```

If this trace cannot be reconstructed from files and GitHub state, the slice is
not complete.

## Migration From Old Mistaber

The old Mistaber HLL/ASP system may be used for conceptual comparison and test
ideas, but it is not the target runtime. Do not introduce a compatibility DSL as
the encoding substrate. When old concepts map to XLOG, record the mapping in the
ontology catalog or alias registry.
