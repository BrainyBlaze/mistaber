---
title: Documentation Overview
project: Mistaber
category: overview
version: 0.2.0
last_updated: 2026-01-19
---

# Mistaber Documentation

**Mistaber** (Hebrew: מסתבר, "it stands to reason") is the first formal symbolic reasoning system for computational halacha.

## Documentation Map

### Getting Started

| Document | Description | Audience |
|----------|-------------|----------|
| [What is Mistaber?](what-is-mistaber.md) | Conceptual introduction to the system | Everyone |
| [Quick Start Guide](quick-start.md) | 5-minute getting started tutorial | Developers |
| [Glossary](glossary.md) | Hebrew-English-Formal term definitions | Everyone |

### Scientific Foundation

| Document | Description | Audience |
|----------|-------------|----------|
| [Scientific Contributions](scientific-contributions.md) | Detailed explanation of 8 contributions | Researchers |

### Architecture (Coming Soon)

| Document | Description | Audience |
|----------|-------------|----------|
| World Model | Seven-world Kripke structure | Developers |
| Ontology Schema | Sort and predicate definitions | Developers |
| DSL Reference | Domain-specific language specification | Developers |
| Engine Internals | ASP solver integration | Advanced |

### Development Guides (Coming Soon)

| Document | Description | Audience |
|----------|-------------|----------|
| Adding New Simanim | How to encode new halachic sections | Contributors |
| Creating Custom Worlds | Defining new halachic traditions | Contributors |
| Interpretation Layer | Adding commentator interpretations | Contributors |

## Quick Navigation

### For Researchers

1. Start with [What is Mistaber?](what-is-mistaber.md) to understand the system's goals
2. Read [Scientific Contributions](scientific-contributions.md) for technical details
3. Review the [Glossary](glossary.md) for terminology

### For Developers

1. Follow the [Quick Start Guide](quick-start.md) to install and run
2. Explore [What is Mistaber?](what-is-mistaber.md) for system concepts
3. Keep the [Glossary](glossary.md) handy for reference

### For Halachic Scholars

1. Begin with [What is Mistaber?](what-is-mistaber.md) to understand the approach
2. Study the [Glossary](glossary.md) for formal terminology
3. Review [Scientific Contributions](scientific-contributions.md) for methodology

## Project Structure

```
mistaber/
├── core/
│   ├── cli/                 # Command-line interface
│   │   └── main.py         # CLI entry point
│   ├── engine/             # Reasoning engine
│   │   ├── engine.py       # Main HsrsEngine class
│   │   ├── safek.lp        # Uncertainty handling
│   │   ├── interpretations.lp  # Commentator layer
│   │   └── kripke_rules.lp # World semantics
│   ├── ontology/           # Knowledge base
│   │   ├── schema/         # Sort and constraint definitions
│   │   ├── base/           # Core ontology files
│   │   ├── worlds/         # World definitions (mechaber, rema, etc.)
│   │   ├── interpretations/ # Shach, Taz, etc.
│   │   └── corpus/         # Encoded halachic content
│   └── dsl/                # Domain-specific language
│       ├── vocabulary/     # Predicate registry
│       └── builtins/       # Built-in predicates
├── docs/
│   └── overview/           # This documentation
└── tests/                  # Test suite
```

## Key Concepts at a Glance

| Concept | Description |
|---------|-------------|
| **World** | A possible world representing a halachic authority's rulings |
| **Accessible** | Inheritance relationship between worlds |
| **Holds** | Truth of a proposition in a specific world |
| **Asserts** | A world's direct assertion of a proposition |
| **Override** | Child world's explicit disagreement with parent |
| **Safek** | Doubt/uncertainty in halachic status |
| **Madrega** | Normative level (d'oraita, d'rabanan, minhag, chumra) |
| **Makor** | Source citation for a rule |

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 0.2.0 | 2026-01-19 | Initial documentation release |
| 0.1.0 | 2026-01-15 | Core system implementation |

## Contributing

See the main project README for contribution guidelines.

## License

This documentation is part of the Mistaber project. See LICENSE for details.
