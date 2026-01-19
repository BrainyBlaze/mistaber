# Mistaber Documentation Suite Design

> **For Claude:** Use superpowers:writing-plans to create implementation plan for this design.

**Date:** 2026-01-19
**Status:** Approved

---

## 1. Project Identity

| Element | Value |
|---------|-------|
| **Name** | Mistaber (מסתבר) |
| **Meaning** | "It stands to reason" — the conclusion that logically follows from premises |
| **Etymology** | Aramaic/Hebrew, core phrase in Talmudic argumentation |
| **Positioning** | The first formal symbolic reasoning system for computational halacha |
| **Type** | Symbolic AI research platform |

### Tagline

> *Mistaber* — Formal Reasoning for Halacha

### One-Line Description

> A symbolic AI research platform that applies Kripke semantics and answer set programming to Jewish law.

---

## 2. Scientific Contributions

Mistaber makes eight primary contributions to the fields of computational halacha, formal ontology, and symbolic AI:

| # | Contribution | Domain | Novel Aspect |
|---|--------------|--------|--------------|
| 1 | **Kripke Semantics for Halacha** | Modal Logic | First application of possible-world semantics to model posek/shita variation |
| 2 | **Deontic Logic Extension** | Formal Logic | Halacha-specific operators (madrega levels, safek resolution) beyond standard deontic logic |
| 3 | **Formal Upper Ontology** | Ontology Engineering | First formal ontology for halachic concepts (sorts, constraints, disjointness) |
| 4 | **Multi-World Inheritance** | Knowledge Representation | DAG-based world inheritance with override semantics for halachic authority chains |
| 5 | **Answer Set Programming for Halacha** | Logic Programming | Encoding normative reasoning in ASP with non-monotonic features |
| 6 | **Safek Calculus** | Uncertainty Reasoning | Formal treatment of halachic doubt with propagation and resolution policies |
| 7 | **Provenance-Preserving Inference** | Explainable AI | Every conclusion traceable to sources (makor chain) |
| 8 | **Interpretation Layer Semantics** | Formal Semantics | Formal model for how commentators modify base rulings |

---

## 3. Documentation Philosophy

### 3.1 Audience

The documentation serves three audiences equally:

1. **Academic/Research** — Scholars studying computational halacha, formal ontology, modal logic
2. **Developer** — Engineers extending or integrating Mistaber
3. **Domain Expert** — Rabbis/poskim understanding the formalization

### 3.2 Style

**Formal academic style** with:
- Full mathematical notation
- Proofs where applicable
- Citations to foundational literature (Kripke 1963, von Wright 1951, etc.)
- Suitable for publication or academic review

### 3.3 Structure

**Layered depth model** — readers self-select depth:

```
overview/     → Entry points for all audiences
architecture/ → Mid-level technical documentation
formal/       → Deep formal specifications with proofs
reference/    → Canonical API/language specifications
guides/       → Progressive tutorials and case studies
```

### 3.4 Canonical Source Principle

Documentation is the **source of truth**. Code implements the specification, not vice versa. This matches academic practice where formal definitions precede implementation.

---

## 4. Directory Structure

```
mistaber/
├── README.md                          # Hybrid landing page
├── CHANGELOG.md                       # Semantic + formal annotations
│
├── docs/
│   ├── overview/                      # Entry points (all audiences)
│   │   ├── README.md                  # Documentation map
│   │   ├── what-is-mistaber.md        # Conceptual introduction
│   │   ├── quick-start.md             # 5-minute first query
│   │   ├── scientific-contributions.md # The 8 contributions detailed
│   │   └── glossary.md                # Hebrew-English-Formal terms
│   │
│   ├── formal/                        # Academic foundations
│   │   ├── README.md                  # Reading guide for formal docs
│   │   ├── 01-modal-logic-foundations.md
│   │   ├── 02-deontic-logic-halacha.md
│   │   ├── 03-upper-ontology-specification.md
│   │   ├── 04-multi-world-semantics.md
│   │   ├── 05-safek-calculus.md
│   │   ├── 06-source-chain-formalization.md
│   │   └── appendix-bfo-dolce-mappings.md
│   │
│   ├── architecture/                  # Technical documentation
│   │   ├── README.md
│   │   ├── system-overview.md         # (migrated, refactored)
│   │   ├── compiler-pipeline.md       # (migrated)
│   │   ├── engine-internals.md        # New
│   │   ├── kripke-implementation.md   # (from phase2-kripke.md)
│   │   └── data-flows.md              # (migrated)
│   │
│   ├── reference/                     # Canonical specifications
│   │   ├── README.md
│   │   ├── hll-language-reference.md  # (migrated, expanded)
│   │   ├── predicate-registry.md      # (migrated)
│   │   ├── asp-rules-reference.md     # New
│   │   ├── python-api-reference.md    # New
│   │   └── cli-reference.md           # New
│   │
│   ├── guides/                        # Tutorials and how-tos
│   │   ├── README.md
│   │   ├── tutorials/
│   │   │   ├── 01-installation.md
│   │   │   ├── 02-first-query.md
│   │   │   ├── 03-understanding-worlds.md
│   │   │   ├── 04-writing-rules.md
│   │   │   ├── 05-encoding-machloket.md
│   │   │   └── 06-extending-ontology.md
│   │   └── case-studies/
│   │       ├── basar-bechalav-complete.md
│   │       ├── fish-dairy-machloket.md
│   │       └── bitul-shishim.md
│   │
│   └── plans/                         # Historical (preserved)
│       └── (existing files unchanged)
│
└── examples/                          # Runnable examples (new)
    ├── README.md
    ├── basic-query/
    ├── multi-world-comparison/
    └── custom-scenario/
```

---

## 5. Document Specifications

### 5.1 Formal Documents (`docs/formal/`)

Each document follows academic paper structure:

```markdown
# [Title]

---
title: [Document Title]
project: Mistaber
category: formal
version: 0.2.0
last_updated: YYYY-MM-DD
contribution: [Which of the 8 scientific contributions]
---

## Abstract
[100-150 word summary]

## 1. Introduction
[Motivation, scope, relationship to Mistaber]

## 2. Preliminaries
[Required background, notation conventions]

## 3-N. Main Content
[Definitions, theorems, proofs]

## N+1. Implementation Notes
[How formal model maps to Mistaber code]

## References
[Academic citations]
```

#### Document Details

| Document | Key Content | Primary Citations |
|----------|-------------|-------------------|
| **01-modal-logic-foundations.md** | Kripke frames ⟨W,R⟩, accessibility relations, validity | Kripke (1963), Hughes & Cresswell (1996) |
| **02-deontic-logic-halacha.md** | Obligation/permission operators, normative reasoning | von Wright (1951), McNamara (2019) |
| **03-upper-ontology-specification.md** | Sort hierarchy, axioms, disjointness; TBox structure | Guarino (1998), Smith (2003) |
| **04-multi-world-semantics.md** | World DAG, inheritance, override; proofs of properties | Custom formalization |
| **05-safek-calculus.md** | Uncertainty propagation, resolution policies | Novel contribution |
| **06-source-chain-formalization.md** | Provenance graph, citation semantics | Buneman et al. (2001) |
| **appendix-bfo-dolce-mappings.md** | Cross-reference to standard ontologies | Arp et al. (2015), Masolo et al. (2003) |

#### Mathematical Notation Conventions

- Sets: uppercase italic (𝑊, 𝑅, 𝒫)
- Elements: lowercase italic (𝑤, 𝑟, 𝑝)
- Functions: lowercase roman (holds, derives, active)
- Operators: standard logic (∧, ∨, ¬, →, ◇, □, O, P, F)
- Hebrew terms: transliterated in definitions, Hebrew in parentheses

### 5.2 Reference Documents (`docs/reference/`)

#### HLL Language Reference

```markdown
# HLL Language Reference

## 1. Lexical Structure
   - Tokens, keywords, identifiers
   - Hebrew term conventions
   - Comments

## 2. Directives
   - @world(W) — world scoping
   - @rule(R) — rule declaration
   - @makor([...]) — source attribution (mandatory)
   - @madrega(M) — normative level

## 3. Facts
   - Ground atoms
   - Sort constraints

## 4. Rules
   - Head :- Body syntax
   - Negation (NAF) restrictions
   - Aggregates

## 5. Surface Syntax Expansions
   - basar(X) → food_type(X, basar)
   - [Full expansion table]

## 6. Formal Grammar (EBNF)
   [Complete grammar specification]
```

#### Predicate Registry

- 73 predicates with formal signatures
- Each entry: name, arity, sort signature, CWA/OWA, Hebrew, formal semantics, examples

#### Python API Reference

```markdown
# Python API Reference

## Engine Class
   - __init__(config: EngineConfig)
   - query(goal, world, facts) → QueryResult
   - compare(worlds, goal) → CompareResult
   - analyze(world) → List[Atom]
   - explain(goal, world) → DerivationTree
   - ask(question, policy) → AskResult
   - configure(**kwargs) → None

## Data Classes
   - EngineConfig, QueryResult, DerivationNode, MissingFact, Machloket

## Exceptions
   - MistaberError hierarchy
```

#### CLI Reference

```markdown
# CLI Reference

## Commands
   mistaber query <goal> --world <W> [--facts <file>]
   mistaber compare <world1> <world2> --goal <goal>
   mistaber analyze <world>
   mistaber explain <goal> --world <W>
   mistaber machloket [--worlds <W1,W2,...>]

## Options
   --format json|text|table
   --verbose
   --config <file>
```

### 5.3 Tutorial Documents (`docs/guides/tutorials/`)

| Tutorial | Audience | Prerequisites | Outcome |
|----------|----------|---------------|---------|
| 01-installation | All | None | Working Mistaber environment |
| 02-first-query | All | 01 | Run query, understand output |
| 03-understanding-worlds | All | 02 | Grasp multi-world semantics |
| 04-writing-rules | Developer | 03 | Write HLL rules, compile, test |
| 05-encoding-machloket | Developer + Domain | 04 | Model halachic disputes |
| 06-extending-ontology | Developer | 05 | Add sorts, predicates, worlds |

#### Tutorial Template

```markdown
# Tutorial N: [Title]

## Learning Objectives
- [Concrete outcomes]

## Prerequisites
- [Required prior tutorials]

## Estimated Time
- [X minutes]

## Steps
### Step 1: [Action]
[Explanation + code/commands]

## Exercises
[Hands-on practice]

## Next Steps
[Link to next tutorial]
```

### 5.4 Case Studies (`docs/guides/case-studies/`)

| Case Study | Content | Length |
|------------|---------|--------|
| basar-bechalav-complete.md | Full YD 87 encoding, all categories, all worlds | ~2000 words |
| fish-dairy-machloket.md | Mechaber vs Rema, Taz/Shach interpretations | ~1500 words |
| bitul-shishim.md | 60:1 nullification, ratio calculations, policies | ~1500 words |

---

## 6. Root Documents

### 6.1 README.md

```markdown
# Mistaber (מסתבר)

**The first formal symbolic reasoning system for computational halacha.**

> *Mistaber* — "It stands to reason" — a symbolic AI research platform
> that applies Kripke semantics and answer set programming to Jewish law.

---

## What is Mistaber?

Mistaber is a decision-support and scholarly research tool that:

- **Derives** halachic rulings with full source chains under specified authorities
- **Detects** disputes (machloket) between poskim and maps their boundaries
- **Traces** any halacha to its roots (SA → Tur → Rambam → Gemara → Torah)
- **Handles** uncertainty (safek) with formal resolution policies
- **Explains** every conclusion with provable derivation trees

**Mistaber does not replace a human posek.**

---

## Scientific Contributions

| Contribution | Domain |
|--------------|--------|
| Kripke semantics for posek/shita modeling | Modal Logic |
| Deontic logic extensions for halacha | Formal Logic |
| Formal upper ontology for halachic concepts | Ontology Engineering |
| Multi-world inheritance with override semantics | Knowledge Representation |
| Answer set programming for normative reasoning | Logic Programming |
| Safek calculus with propagation and resolution | Uncertainty Reasoning |
| Provenance-preserving inference chains | Explainable AI |
| Interpretation layer for commentary modeling | Formal Semantics |

---

## Quick Start

\`\`\`bash
pip install mistaber
mistaber query "forbidden(achiila, M, ctx_normal)" --world rema
\`\`\`

---

## Documentation

| Track | Audience | Start Here |
|-------|----------|------------|
| **Overview** | Everyone | [What is Mistaber?](docs/overview/what-is-mistaber.md) |
| **Formal** | Researchers | [Modal Logic Foundations](docs/formal/01-modal-logic-foundations.md) |
| **Technical** | Developers | [System Architecture](docs/architecture/system-overview.md) |
| **Guides** | Users | [Installation](docs/guides/tutorials/01-installation.md) |
| **Reference** | All | [HLL Language Reference](docs/reference/hll-language-reference.md) |

---

## Current Scope

- **Domain**: Yoreh Deah Kashrut (simanim 87–92 pilot)
- **Worlds**: 7 authorities in 3-tier DAG
- **Commentators**: Shach, Taz interpretation layers
- **Tests**: 493 passing

---

## Citation

\`\`\`bibtex
@software{mistaber2026,
  title = {Mistaber: A Formal Symbolic Reasoning System for Computational Halacha},
  year = {2026},
  url = {https://github.com/...},
  note = {First application of Kripke semantics to multi-posek halachic reasoning}
}
\`\`\`

---

## Etymology

**Mistaber** (מסתבר) — Aramaic/Hebrew, "it stands to reason" —
the conclusion that logically follows from premises.
```

### 6.2 CHANGELOG.md

```markdown
# Changelog

All notable changes to Mistaber are documented here.

Format based on [Keep a Changelog](https://keepachangelog.com/),
with **Formal Specification Changes** section tracking modifications
to the formal model.

---

## [Unreleased]

### Added
### Changed
### Formal Specification Changes
### Deprecated
### Removed
### Fixed

---

## [0.2.0] - 2026-01-19

### Added
- Complete 7-world Kripke DAG with 3-tier inheritance
- Shach and Taz interpretation layers
- `configure()` and `ask()` API methods
- CLI: query, compare, analyze, explain, machloket commands
- Completeness checking with missing fact detection
- XClingo-based explanation engine

### Formal Specification Changes
- **Kripke frame**: Non-reflexive ¬(w R w), transitive, antisymmetric
- **Interpretation predicates**: adds_condition/3, removes_condition/3, narrows_scope/3, expands_scope/3
- **Precedence**: Higher index in interpretation_precedence wins
- **Safek policies**: World-level safek_policy(W, Level, Resolution)

---

## [0.1.0] - 2026-01-15

### Added
- HLL compiler pipeline
- Predicate registry (73 predicates, 29 sorts)
- Base ontology schema
- Initial Mechaber and Rema worlds

### Formal Specification Changes
- Initial formal model established
- Sort system: Physical + Normative domains
- CWA/OWA per-predicate classification
- Madrega ordering: d_oraita > d_rabanan > minhag > chumra
```

---

## 7. Migration Plan

### Existing Documents

| Current Location | Action | New Location |
|------------------|--------|--------------|
| docs/architecture/system-overview.md | Migrate + refactor | docs/architecture/system-overview.md |
| docs/architecture/hll-language-reference.md | Migrate + expand | docs/reference/hll-language-reference.md |
| docs/architecture/compiler-pipeline.md | Migrate | docs/architecture/compiler-pipeline.md |
| docs/architecture/ontology-structure.md | Split | docs/formal/03-upper-ontology-specification.md + docs/architecture/ |
| docs/architecture/predicate-registry.md | Migrate | docs/reference/predicate-registry.md |
| docs/architecture/data-flows.md | Migrate | docs/architecture/data-flows.md |
| docs/architecture/phase2-kripke.md | Refactor | docs/architecture/kripke-implementation.md |
| docs/plans/* | Preserve | docs/plans/* (unchanged) |

### Naming Updates

All documents must replace:
- "HSRS" → "Mistaber"
- "Halachic Symbolic Reasoning System" → "Mistaber"
- "hsrs" (package) → "mistaber"
- "HsrsEngine" → "Engine"

---

## 8. Document Inventory

| Category | Count | Documents |
|----------|-------|-----------|
| Root | 2 | README.md, CHANGELOG.md |
| Overview | 5 | README, what-is-mistaber, quick-start, scientific-contributions, glossary |
| Formal | 8 | README + 7 formal documents |
| Architecture | 6 | README + 5 technical documents |
| Reference | 6 | README + 5 reference documents |
| Guides | 10 | README + 6 tutorials + 3 case studies |
| Examples | 4 | README + 3 example directories |
| **Total** | **41** | |

---

## 9. Cross-Document Standards

### Header Block

Every document includes:

```markdown
---
title: [Document Title]
project: Mistaber
category: [overview|formal|architecture|reference|guide]
version: 0.2.0
last_updated: YYYY-MM-DD
---
```

### Positioning Statement

Where appropriate:
> Mistaber is the first formal symbolic reasoning system for computational halacha.

### Scientific Contribution Context

Formal documents indicate which of the 8 contributions they address.

### Cross-References

Use relative links: `[Multi-World Semantics](../formal/04-multi-world-semantics.md)`

---

## 10. Success Criteria

The documentation suite is complete when:

1. ✅ All 41 documents exist with full content
2. ✅ All documents follow the specified templates
3. ✅ All HSRS references replaced with Mistaber
4. ✅ All cross-references resolve correctly
5. ✅ Formal documents have proper citations
6. ✅ Tutorials are runnable end-to-end
7. ✅ Case studies include complete working code
8. ✅ README Quick Start works on clean install
