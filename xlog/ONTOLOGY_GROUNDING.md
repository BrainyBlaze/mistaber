# Ontology Grounding Contract

Ontology grounding prevents the encoding agent from inventing new predicates for
concepts already present in the XLOG core. The catalog is the shared vocabulary;
new public predicates are exceptional and must be justified.

## Definitions

Canonical predicate:

- a public predicate approved in `ontology/catalog.yaml`;
- preferred for all new encodings;
- allowed in reviewed XLOG modules and scenarios.

Alias:

- a known alternative surface form recorded in `ontology/aliases.yaml`;
- not preferred for new encodings;
- used to detect drift or to support compatibility migration.

Private helper:

- a local implementation predicate whose name and module visibility prevent
  public reuse;
- must not appear in scenario expectations, public ontology, or cross-module
  contracts unless promoted through review.

Drift:

- creation or use of a predicate, atom shape, or concept split that duplicates
  or conflicts with an existing canonical concept.

## Grounding Inputs

For every candidate law slice, the agent builds these inputs before writing
public XLOG rules:

- source claims extracted from Sefaria MCP evidence;
- intended entities, relations, deontic outcomes, authorities, and conditions;
- proposed predicate names and signatures;
- existing ontology catalog and aliases;
- atom examples from existing `.xlog` programs;
- scenario facts and expected outputs;
- rule dependency neighborhoods;
- explanation and provenance records from previous slices.

## Search Surfaces

### Predicate Catalog Search

Searches canonical names, labels, descriptions, signatures, domains, ranges,
examples, and aliases.

Purpose:

- detect direct semantic matches;
- enforce canonical naming;
- block duplicate public predicates.

### Atom And Fact Search

Searches existing facts and scenario atoms by predicate, argument type, constant
shape, and co-occurring predicates.

Purpose:

- catch cases where a proposed predicate looks novel by name but duplicates an
  existing fact pattern;
- find reusable scenario setup atoms.

### Subgraph Search

Searches rule neighborhoods around related predicates:

- upstream source facts;
- downstream conclusions;
- shared variables;
- authority/world context;
- provenance joins;
- scenario outputs.

Purpose:

- detect semantic equivalence by role in a rule graph;
- identify predicates that should be reused because they occupy the same
  neighborhood even when names differ.

### Explanation Search

Searches previous `xlog explain` evidence and validation reports.

Purpose:

- reuse predicates proven to support the same explanation role;
- prevent changes that make previous explanations ambiguous.

## Candidate Scoring

The grounding agent computes a score for each top-k candidate:

| Signal | Weight | Examples |
| --- | ---: | --- |
| Name and alias similarity | 0.20 | `food_type` vs `food_cat` |
| Signature compatibility | 0.25 | same arity and argument domains |
| Source-domain match | 0.10 | dietary law, damages, Shabbat |
| Atom/example compatibility | 0.15 | same fact pattern in scenarios |
| Rule-subgraph compatibility | 0.20 | same upstream and downstream role |
| Explanation/provenance role | 0.10 | same source-to-conclusion path |

Required confidence classes:

- `auto_reuse`: score >= 0.90, structurally compatible, and at least 0.08 above
  the runner-up.
- `review_reuse`: score >= 0.70 and < 0.90, or close runner-up ambiguity.
- `new_public_proposal`: no candidate >= 0.70, supported by source need and
  no conflicting subgraph.
- `private_helper_only`: concept is implementation-local and not a public legal
  concept.
- `reject_as_drift`: candidate duplicates or conflicts with an existing
  canonical predicate.

## Automatic Reuse

When confidence is high, the agent must reuse the canonical predicate without
asking the user.

Example:

```text
Proposed intent: classify food by legal category.
Proposed name: food_type(food, type).
Top match: food_cat(food, category), score 0.94.
Decision: auto_reuse food_cat/2.
Action: write food_cat(...) in XLOG, record food_type as rejected alias drift.
```

The review artifact still records the auto-reuse decision so the human reviewer
can inspect it, but the agent does not block on confirmation.

## New Public Predicate Gate

A new public predicate requires:

- source claim that cannot be represented by existing predicates;
- top-k predicate search results;
- top-k atom search results;
- top-k subgraph search results;
- proposed signature and domain/range definitions;
- examples and counterexamples;
- scenario proving why existing predicates are insufficient;
- human-visible ontology delta in the PR or discussion.

If any item is missing, the predicate must remain a private helper or the slice
must enter `ontology_review_required`.

## Drift Controls

The validation agent rejects:

- public predicate not present in `ontology/catalog.yaml`;
- public predicate matching a known alias in `ontology/aliases.yaml`;
- new predicate whose name differs but whose signature and subgraph match a
  canonical predicate above the drift threshold;
- helper predicate used across modules without promotion;
- scenario expected output using a private helper;
- evidence manifest missing grounding ledgers for public atoms.

## Comprehensiveness Controls

Grounding must prevent both over-splitting and under-modeling.

Over-splitting examples:

- `food_type/2`, `food_kind/2`, and `food_category/2` all representing the same
  relation.
- `allowed/2` and `permitted/2` with no authority or context distinction.

Under-modeling examples:

- collapsing prohibition, obligation, exemption, and stringency into one
  predicate;
- dropping authority/world context when the source contains a dispute;
- storing source-only metadata as legal conclusions.

The correct response to uncertainty is a grounded review item, not silent
predicate invention.

## Grounding Ledger Requirements

Each encoded slice writes a grounding ledger with:

- proposed predicate intent;
- selected canonical predicate;
- top-k candidates and scores;
- auto-reuse or review decision;
- rejected aliases and why;
- new ontology deltas, if any;
- files and rules using the predicate.

Use [templates/grounding-ledger.yaml](templates/grounding-ledger.yaml).

