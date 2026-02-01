# Mistaber Roadmap

> **Living Document** — Last updated: 2026-02-01
> This roadmap evolves with the project. Version milestones are targets, not commitments.

---

## Vision

Mistaber aims to be the **definitive formal reasoning system for computational halacha**, combining:
- Rigorous formal semantics (Kripke, deontic logic, ASP)
- Comprehensive ontological coverage (all major halachic domains)
- Practical tooling (IDE, encoding workflows, explanation systems)
- Academic credibility (peer-reviewed foundations)

---

## Current State: v0.3.x (Beta)

### Completed (v0.3.1)
- [x] HLL compiler pipeline (parser, normalizer, type checker, emitter)
- [x] 7-world Kripke DAG with 3-tier inheritance
- [x] Safek calculus with OWA handling
- [x] Machloket detection and comparison
- [x] XClingo-based explanation engine
- [x] CLI with query, compare, analyze, explain commands
- [x] mistaber-skills Claude Code plugin (5-phase encoding workflow)
- [x] MkDocs documentation site
- [x] Sefaria MCP integration
- [x] Apache 2.0 open source release

### In Progress (v0.3.2)
- [ ] Dashboard IDE layout completion
- [ ] Browser-based validation of all UI components
- [ ] Monaco editor with full ASP syntax highlighting
- [ ] Terminal integration with WebSocket backend

---

## Short-Term: v0.4.x (Stability & Polish)

**Target: Q1 2026**

### v0.4.0 — Dashboard MVP
- [ ] Complete IDE layout with resizable panels
- [ ] World selector with visual Kripke DAG
- [ ] Query builder with autocomplete
- [ ] Results viewer with explanation trees
- [ ] Session management (save/load scenarios)

### v0.4.1 — Testing & Quality
- [ ] 95%+ test coverage for engine core
- [ ] Integration test suite for all CLI commands
- [ ] End-to-end tests for encoding workflow
- [ ] Performance benchmarks for query operations
- [ ] Fuzz testing for HLL parser

### v0.4.2 — Developer Experience
- [ ] LSP (Language Server Protocol) for HLL
- [ ] VS Code extension with syntax highlighting
- [ ] Improved error messages with source locations
- [ ] Debug mode with step-through reasoning

---

## Medium-Term: v0.5.x — v0.7.x (Formal Foundations)

**Target: Q2-Q3 2026**

### v0.5.0 — Formal Ontology Layer (OWL Integration)

#### TBox/ABox Formalization
- [ ] OWL TBox for upper ontology (`hsrs-upper.owl`)
  - Core classes: Food, Mixture, Vessel, World, Rule, Source
  - Property definitions with domain/range
  - DisjointClasses axioms
- [ ] OWL-to-ASP translator (`owl2asp.py`)
  - SubClassOf → subcategory_of/2
  - DisjointClasses → integrity constraints
  - Domain/Range → type checking constraints
- [ ] ABox import/export for scenarios
- [ ] Consistency checking via OWL reasoner (HermiT/Pellet)

#### Interoperability
- [ ] BFO (Basic Formal Ontology) alignment
  - Map Physical domain to BFO:material_entity
  - Map Normative domain to BFO:generically_dependent_continuant
- [ ] DOLCE alignment for event/process modeling
- [ ] FoodOn integration for food taxonomy
- [ ] LKIF-Core alignment for legal concepts

### v0.5.1 — Monotonic/Non-Monotonic Separation
- [ ] Dedicated monotonic reasoning layer
  - Taxonomic classification
  - Property inheritance
  - Consistency checking
- [ ] Clear interface between monotonic and non-monotonic layers
- [ ] Materialized view caching for performance

### v0.6.0 — Meta-Ontology Foundation

#### Meta-Level Predicates
```prolog
% M1: Meta-ontology predicates
sort(food).
sort(world).
predicate(holds, 2, [proposition, world]).
axiom(disjoint, [basar, chalav]).
constraint(integrity, food_classification).
```

- [ ] Sort/predicate/axiom reification
- [ ] Rule metadata as first-class entities
- [ ] Inference provenance tracking
- [ ] Ontology versioning predicates

#### Meta-Reasoning Capabilities
- [ ] Introspection: query what rules exist, their structure
- [ ] Rule priority reasoning at meta-level
- [ ] Dynamic rule activation/deactivation
- [ ] Reasoning about reasoning (why did X derive?)

### v0.6.1 — Datalog Optimization Layer

#### Stratified Datalog Core
- [ ] Identify Datalog-safe fragment of current rules
- [ ] Stratification analysis for negation
- [ ] Semi-naive evaluation optimization
- [ ] Magic sets transformation for goal-directed queries

#### Datalog± Extensions
- [ ] Tuple-generating dependencies (existential rules)
- [ ] Equality-generating dependencies
- [ ] Negative constraints
- [ ] Chase termination guarantees

### v0.7.0 — Advanced Reasoning Features

#### Defeasible Reasoning
- [ ] Explicit defeasibility markers on rules
- [ ] Specificity-based conflict resolution
- [ ] Team defeat semantics
- [ ] Ambiguity propagation

#### Temporal Reasoning
- [ ] Allen's interval algebra integration
- [ ] Time-indexed propositions: `holds(P, W, T)`
- [ ] Temporal operators: always, sometimes, until
- [ ] Historical reasoning (what was the halacha in year X?)

#### Deontic Extensions
- [ ] Contrary-to-duty obligations
- [ ] Permission/obligation interaction
- [ ] Normative conflicts with priorities
- [ ] Conditional obligations

---

## Long-Term: v0.8.x — v1.0 (Domain Expansion)

**Target: Q4 2026 — Q1 2027**

### v0.8.0 — Domain: Shabbat (OC 242-344)

#### Melacha Ontology
- [ ] 39 melachot taxonomy
- [ ] Av/toladah relationships
- [ ] Shinui (deviation) modeling
- [ ] Grama (indirect causation)

#### Shabbat-Specific Reasoning
- [ ] Pikuach nefesh override semantics
- [ ] Muktze categories and rules
- [ ] Techum Shabbat (boundary) calculations
- [ ] Eruv modeling

### v0.8.1 — Domain: Monetary Law (CM)

#### Choshen Mishpat Ontology
- [ ] Property ownership predicates
- [ ] Contract/kinyan modeling
- [ ] Damage categories (nezikin)
- [ ] Evidence/witness rules

### v0.9.0 — Domain: Family Law (EH)

#### Even HaEzer Ontology
- [ ] Personal status categories
- [ ] Relationship predicates
- [ ] Gittin (divorce) procedures
- [ ] Yibbum/chalitzah rules

### v0.9.1 — Cross-Domain Integration
- [ ] Unified world hierarchy across domains
- [ ] Cross-domain rule interactions
- [ ] Shared entity resolution
- [ ] Comprehensive test scenarios

### v1.0.0 — Production Release

#### Stability & Completeness
- [ ] All four Shulchan Aruch sections represented
- [ ] Complete API stability guarantee
- [ ] Comprehensive documentation
- [ ] Academic paper publication

#### Performance
- [ ] Sub-second query response for typical scenarios
- [ ] Scalable to 10,000+ rules
- [ ] Incremental reasoning for scenario updates

#### Ecosystem
- [ ] PyPI package with stable API
- [ ] npm package for dashboard
- [ ] Docker images for deployment
- [ ] Cloud-hosted demo instance

---

## Research Track (Parallel)

### Formal Verification
- [ ] Coq/Lean formalization of core semantics
- [ ] Verified HLL-to-ASP compiler
- [ ] Proof-carrying explanations

### Machine Learning Integration
- [ ] Source text → HLL translation assistance
- [ ] Machloket prediction from text patterns
- [ ] Ontology completion suggestions

### Collaborative Features
- [ ] Multi-user encoding sessions
- [ ] Review/approval workflows
- [ ] Change tracking and audit logs
- [ ] Conflict resolution for parallel edits

---

## Architecture Evolution

### Current (v0.3.x)
```
User → CLI/API → HsrsEngine → Clingo ASP
                     ↓
              Ontology (ASP only)
```

### Target (v0.6.x)
```
User → CLI/API/Dashboard → HsrsEngine
                               ↓
              ┌────────────────┴────────────────┐
              ↓                                 ↓
    Monotonic Layer (OWL)           Non-Monotonic Layer (ASP)
    • Classification                • Kripke worlds
    • Consistency                   • Safek handling
    • Subsumption                   • Override/priority
              ↓                                 ↓
              └────────────────┬────────────────┘
                               ↓
                    Meta-Ontology Layer
                    • Rule introspection
                    • Reasoning traces
                    • Ontology versioning
```

### Target (v1.0)
```
User → Multiple Interfaces
       ├── CLI
       ├── Dashboard IDE
       ├── REST API
       └── SPARQL Endpoint
              ↓
       Unified Query Layer
              ↓
    ┌─────────┼─────────┐
    ↓         ↓         ↓
  OWL      Datalog     ASP
 (TBox)   (Optimized) (Full)
    └─────────┼─────────┘
              ↓
    Multi-Domain Ontology
    ├── Kashrut (YD)
    ├── Shabbat (OC)
    ├── Monetary (CM)
    └── Family (EH)
```

---

## Version Numbering Policy

| Component | Meaning |
|-----------|---------|
| **Major (X.0.0)** | Breaking API changes, major architectural shifts |
| **Minor (0.X.0)** | New features, new domains, backward-compatible |
| **Patch (0.0.X)** | Bug fixes, documentation, minor improvements |

---

## Contributing to the Roadmap

This roadmap is open for discussion. To propose changes:

1. Open an issue with the `roadmap` label
2. Describe the feature/milestone and rationale
3. Indicate suggested version placement
4. Community discussion before incorporation

---

## Changelog Reference

See [CHANGELOG.md](CHANGELOG.md) for detailed release history.

---

## Milestones Summary

| Version | Target | Theme |
|---------|--------|-------|
| **0.3.x** | Current | Beta stability, Dashboard MVP |
| **0.4.x** | Q1 2026 | Testing, DX, Polish |
| **0.5.x** | Q2 2026 | OWL integration, Interoperability |
| **0.6.x** | Q2-Q3 2026 | Meta-ontology, Datalog optimization |
| **0.7.x** | Q3 2026 | Advanced reasoning (temporal, deontic) |
| **0.8.x** | Q4 2026 | Domain expansion (Shabbat, CM) |
| **0.9.x** | Q4 2026 | Domain expansion (EH), Integration |
| **1.0.0** | Q1 2027 | Production release |

---

*"Mistaber" — מסתבר — "It stands to reason"*
