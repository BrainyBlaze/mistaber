# Mistaber Roadmap

> **Living Document** — Last updated: 2026-04-26
> This roadmap evolves with the project. Version milestones are targets, not commitments.

---

## Vision

Mistaber aims to be the **definitive formal reasoning system for computational halacha**, combining:
- Rigorous formal semantics (Kripke, deontic logic, ASP)
- Comprehensive ontological coverage (all major halachic domains)
- Practical tooling (IDE, encoding workflows, explanation systems)
- Academic credibility (peer-reviewed foundations)

---

## Current State: v0.5.0-dev (DSL-First Architecture)

### Completed
- [x] HLL compiler pipeline (parser, normalizer, type checker, emitter)
- [x] 9-world Kripke DAG with 3-tier inheritance
- [x] Safek calculus with OWA handling
- [x] Machloket detection and comparison
- [x] XClingo-based explanation engine
- [x] CLI with query, compare, analyze, explain commands
- [x] mistaber-skills Claude Code plugin (5-phase encoding workflow)
- [x] Sefaria MCP integration
- [x] Apache 2.0 open source release
- [x] **Dashboard IDE** at [ide.mistaber.ai](https://ide.mistaber.ai)
  - VS Code-like layout with Activity Bar, resizable panels, tabbed editor
  - Session management with 5-phase workflow tracking
  - Ontology visualizer (D3.js force-directed graph)
  - Coverage dashboard with seif-level heatmap
  - Integrated terminal with Claude Code agent (direct PTY)
  - Query executor with results display
  - Four validation views (Proof, Narrative, Side-by-Side, Diff)
  - Monaco editor with Clingo/LP + HLL syntax highlighting
  - GraphQL API (Strawberry/FastAPI) with real-time subscriptions
  - JWT authentication with reCAPTCHA v2
- [x] **Docker deployment** on DigitalOcean
  - Multi-stage Dockerfiles (frontend Nginx + backend Python)
  - Docker Compose orchestration with managed Postgres
  - Host nginx reverse proxy with SSL (Let's Encrypt)
- [x] **CI/CD pipeline** (GitHub Actions)
  - Lint, type-check, tests on push/PR
  - Auto-deploy to droplet on push to main
  - Docs auto-deploy to [docs.mistaber.ai](https://docs.mistaber.ai)
- [x] **DSL-first architecture** (`dsl/` is sole source of truth)
  - 4-stage HLL compiler: parse → normalize → type-check → emit
  - 15 halacha-specific directives (`@sort`, `@declare`, `@enum`, `@world_def`, `@endorses`, etc.)
  - Build pipeline compiles `.hll` → `.lp`, regenerates `base.yaml` and `meta.lp`
  - Full ontology migration: 27 `.hll` files + 1 `.lp` passthrough
  - `ontology/` is 100% generated output (enforced by `ontology-guard` hook)
- [x] **Enriched Kripke semantics**
  - `holds_via/3` provenance tracking (asserted/endorsed/inherited)
  - `@endorses` directive for independent affirmation vs inheritance
  - World metadata: era, endorsement mode, epistemic accessibility
- [x] **World visualization in dashboard**
  - Purple hexagon world nodes in force graph
  - Directed accessible edges between worlds
  - Tooltips with encoding notes and Hebrew labels
  - World detail sidebar panel
- [x] **HLL syntax highlighting** in Monaco editor
  - Custom Monarch tokenizer with `@directive` annotation tokens
  - `vs-dark-hll` theme with bold magenta directives
- [x] **Lean 4 audit spine** (`lean/` + `tools/lean_audit/`, M1–M13
  shipped; M14 audit-freeze in flight)
  - Abstract Lean model of Kripke / rules / derivation / safek /
    provenance with semantic-layer separation
  - Reflected snapshot via deterministic JSON extractor
    (`tools/lean_audit/extract_snapshot.py`)
  - Bridge theorems closed axiom-free: `paper.sec5.soundness.*`,
    `paper.sec5.completeness`, `paper.sec5.confluence` successors
    (M10), `paper.sec5.provenance.*` strong-form (M12),
    `paper.sec5.termination` / `paper.sec5.decidability` (M13)
  - Strict-gate Python mirror (`generate_report.py --strict`)
    enforces ten-conjunct supported-fragment hypothesis on every
    live snapshot
  - Zero-axiom contract `trustedKernelAxioms := []` mechanically
    enforced: `#print axioms` returns `[]` for every proved row
  - Stale-status freeze gate
    (`tools/lean_audit/tests/test_stale_status_freeze.py`,
    activated M14 Phase 14C) blocks drift in user-facing prose

---

## Short-Term: v0.5.x (Stability & Polish)

**Target: Q1 2026**

### v0.5.0 — DSL-First Architecture & Dashboard Polish
- [x] DSL-first architecture (`dsl/` sole source of truth, build pipeline)
- [x] World visualization (hexagon nodes, accessible edges, tooltips)
- [x] HLL syntax highlighting in Monaco editor
- [ ] World selector with visual Kripke DAG (standalone interaction mode)
- [ ] Query builder with autocomplete
- [ ] Multi-user encoding sessions
- [ ] Review/approval workflows

### v0.5.1 — Testing & Quality
- [ ] 95%+ test coverage for engine core
- [ ] Integration test suite for all CLI commands
- [ ] End-to-end tests for encoding workflow
- [ ] Performance benchmarks for query operations
- [ ] Fuzz testing for HLL parser
- [ ] Build pipeline regression tests (`.hll` → `.lp` round-trip)

### v0.5.2 — Developer Experience
- [ ] LSP (Language Server Protocol) for HLL
- [x] HLL syntax highlighting in Monaco editor (dashboard)
- [ ] VS Code extension with HLL syntax highlighting (standalone)
- [ ] Improved error messages with source locations
- [ ] Debug mode with step-through reasoning
- [ ] HLL auto-completion in Monaco (directive arguments, predicate names)

---

## Medium-Term: v0.6.x — v0.8.x (Formal Foundations)

**Target: Q2-Q3 2026**

### v0.6.0 — Formal Ontology Layer (OWL Integration)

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

### v0.6.1 — Monotonic/Non-Monotonic Separation
- [ ] Dedicated monotonic reasoning layer
  - Taxonomic classification
  - Property inheritance
  - Consistency checking
- [ ] Clear interface between monotonic and non-monotonic layers
- [ ] Materialized view caching for performance

### v0.7.0 — Meta-Ontology Foundation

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

### v0.7.1 — Datalog Optimization Layer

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

### v0.8.0 — Advanced Reasoning Features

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

## Long-Term: v0.9.x — v1.0 (Domain Expansion)

**Target: Q4 2026 — Q1 2027**

### v0.9.0 — Domain: Shabbat (OC 242-344)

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

### v0.9.1 — Domain: Monetary Law (CM)

#### Choshen Mishpat Ontology
- [ ] Property ownership predicates
- [ ] Contract/kinyan modeling
- [ ] Damage categories (nezikin)
- [ ] Evidence/witness rules

### v0.9.2 — Domain: Family Law (EH)

#### Even HaEzer Ontology
- [ ] Personal status categories
- [ ] Relationship predicates
- [ ] Gittin (divorce) procedures
- [ ] Yibbum/chalitzah rules

### v0.9.3 — Cross-Domain Integration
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
- [x] Docker images for deployment *(done in v0.4.0)*
- [x] Cloud-hosted instance at ide.mistaber.ai *(done in v0.4.0)*
- [ ] PyPI package with stable API
- [ ] npm package for dashboard

---

## Research Track (Parallel)

### Formal Verification
- [x] Lean 4 formalization of core semantics (M1–M13 shipped; audit
  spine at `lean/`; ledger 59 proved / 8 refuted / 0 blocked / 0
  artifact / 0 deferred / 0 underspecified post-M13; zero-axiom
  contract `trustedKernelAxioms := []` preserved). M14 finalizes
  the paper/codebase reconciliation and freezes the audit.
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

### Current (v0.5.x)
```
User → CLI / Dashboard IDE / API → MistaberEngine → Clingo ASP
              ↓                         ↓
    ide.mistaber.ai              dsl/*.hll (source of truth)
    (React + GraphQL)                  ↓  build pipeline
                                 ontology/*.lp (generated)
```

### Target (v0.7.x)
```
User → CLI/API/Dashboard → MistaberEngine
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
| **0.4.x** | Complete | Dashboard MVP, Docker deployment, CI/CD |
| **0.5.x** | **Current** | **DSL-first architecture, world viz, HLL highlighting** |
| **0.6.x** | Q2 2026 | OWL integration, Interoperability |
| **0.7.x** | Q2-Q3 2026 | Meta-ontology, Datalog optimization |
| **0.8.x** | Q3 2026 | Advanced reasoning (temporal, deontic) |
| **0.9.x** | Q4 2026 | Domain expansion (Shabbat, CM, EH) |
| **1.0.0** | Q1 2027 | Production release |

---

*"Mistaber" — מסתבר — "It stands to reason"*
