---
title: Formal Documentation Reading Guide
project: Mistaber
category: formal
version: 0.2.0
last_updated: 2026-01-19
---

# Mistaber Formal Documentation

## Overview

This directory contains the formal academic documentation for **Mistaber** (Hebrew: מסתבר, "it stands to reason"), the first formal symbolic reasoning system for computational halacha. These documents provide rigorous mathematical foundations for the system's logical architecture, drawing from modal logic, deontic logic, formal ontology, and provenance theory.

## Reading Order

The documents are numbered to indicate the recommended reading sequence. Each builds upon concepts introduced in earlier documents.

### Foundational Theory

| Document | Title | Prerequisites | Key Contribution |
|----------|-------|---------------|------------------|
| 01 | [Modal Logic Foundations](01-modal-logic-foundations.md) | Basic set theory | Kripke frames for halachic worlds |
| 02 | [Deontic Logic for Halacha](02-deontic-logic-halacha.md) | Document 01 | Madrega-annotated deontic operators |
| 03 | [Upper Ontology Specification](03-upper-ontology-specification.md) | Documents 01-02 | Sort system and TBox axioms |

### System Semantics

| Document | Title | Prerequisites | Key Contribution |
|----------|-------|---------------|------------------|
| 04 | [Multi-World Semantics](04-multi-world-semantics.md) | Documents 01-03 | DAG inheritance with confluence proofs |
| 05 | [Safek Calculus](05-safek-calculus.md) | Documents 01-04 | Novel uncertainty propagation formalism |
| 06 | [Source Chain Formalization](06-source-chain-formalization.md) | Documents 01-05 | Provenance model with completeness theorem |

### Reference Material

| Document | Title | Purpose |
|----------|-------|---------|
| A | [BFO/DOLCE Mappings](appendix-bfo-dolce-mappings.md) | Alignment with standard upper ontologies |

## Notation Conventions

Throughout these documents, we employ the following notational conventions:

### Sets and Elements

- Sets are denoted by uppercase italic letters: 𝑊 (worlds), 𝑅 (accessibility relation), 𝐷 (domain)
- Elements are denoted by lowercase letters: 𝑤, 𝑤', 𝑤₁ (worlds), 𝑟 (rules), 𝑑 (domain elements)
- Functions use lowercase italic: 𝑓, 𝑔, 𝑣 (valuation)

### Modal and Deontic Operators

| Symbol | Name | Meaning |
|--------|------|---------|
| □ | Necessity | True in all accessible worlds |
| ◇ | Possibility | True in some accessible world |
| O | Obligation | Ought to be the case |
| P | Permission | May be the case |
| F | Forbidden | Ought not be the case |

### Mistaber-Specific Notation

| Symbol | Name | Definition |
|--------|------|------------|
| O_m(φ) | Madrega-Annotated Obligation | Obligation at normative level m |
| □_w | World-Relativized Necessity | Necessity in world w |
| ⊩ | Satisfaction | Frame satisfaction relation |
| ⊢ | Derivation | Syntactic derivability |

### Hebrew Terms

| Term | Transliteration | Meaning |
|------|-----------------|---------|
| מדרגה | Madrega | Normative level (d'oraita, d'rabanan, etc.) |
| ספק | Safek | Doubt/uncertainty |
| מקור | Makor | Source/provenance |
| לכתחילה | Lechatchila | Ab initio (ideally) |
| בדיעבד | Bediavad | Post facto (after the fact) |
| מחלוקת | Machloket | Dispute between authorities |

## Document Structure

Each formal document follows academic paper conventions:

1. **Abstract** - 100-150 word summary
2. **Introduction** - Motivation and contribution statement
3. **Preliminaries** - Background definitions and notation
4. **Main Content** - Definitions, theorems, and proofs
5. **Implementation Notes** - Mapping to Mistaber code
6. **References** - Academic citations

## Relationship to Implementation

The formal documentation describes the theoretical foundations. The implementation resides in:

```
mistaber/
├── engine/
│   ├── priorities.lp      # Multi-world semantics (Doc 04)
│   ├── safek.lp           # Uncertainty handling (Doc 05)
│   ├── interpretations.lp # Commentary layer (Doc 04)
│   └── policy.lp          # Policy configuration
├── ontology/
│   ├── schema/            # Sort system (Doc 03)
│   │   ├── sorts.lp
│   │   ├── disjointness.lp
│   │   └── constraints.lp
│   ├── worlds/            # Kripke structure (Docs 01, 04)
│   │   ├── base.lp
│   │   ├── kripke_rules.lp
│   │   ├── mechaber.lp
│   │   └── rema.lp
│   └── interpretations/   # Commentary layer (Doc 04)
│       ├── shach.lp
│       └── taz.lp
└── dsl/
    └── vocabulary/
        └── base.yaml      # Predicate registry (Doc 03)
```

## Citation

When citing these formal specifications:

```bibtex
@techreport{mistaber2026formal,
  title     = {Mistaber: Formal Foundations for Computational Halacha},
  author    = {{Mistaber Project}},
  year      = {2026},
  institution = {Mistaber Project},
  type      = {Technical Specification},
  version   = {0.2.0}
}
```

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 0.2.0 | 2026-01-19 | Initial formal documentation suite |
| 0.1.0 | 2026-01-17 | Kripke semantics design document |

## Contributing

Formal documentation contributions should:

1. Follow the established notation conventions
2. Include complete proofs for all theorems
3. Provide implementation mappings where applicable
4. Include appropriate academic citations
5. Be reviewed for mathematical correctness

---

*Mistaber: Bringing formal methods to the study of halacha.*
