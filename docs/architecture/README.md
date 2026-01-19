---
title: Architecture Documentation Index
project: Mistaber
category: architecture
version: 0.2.0
last_updated: 2026-01-19
---

# Mistaber Architecture Documentation

This directory contains comprehensive documentation for **Mistaber** (מסתבר - "It stands to reason"), the first formal symbolic reasoning system for computational halacha.

## Documentation Index

| Document | Description |
|----------|-------------|
| [System Overview](./system-overview.md) | High-level architecture and design principles |
| [Compiler Pipeline](./compiler-pipeline.md) | Parser, normalizer, type checker, emitter |
| [Data Flows](./data-flows.md) | How data moves through the system |
| [Engine Internals](./engine-internals.md) | MistaberEngine class structure and methods |
| [Kripke Implementation](./kripke-implementation.md) | Multi-world semantics implementation |
| [Ontology Structure](./ontology-structure.md) | Schema, base files, and builtins |

## Reference Documentation

See [`docs/reference/`](../reference/) for detailed reference materials:
- [HLL Language Reference](../reference/hll-language-reference.md) - Complete HLL syntax and semantics
- [Predicate Registry](../reference/predicate-registry.md) - Vocabulary specification (base.yaml)

## Quick Start

```python
from core.engine import MistaberEngine
from pathlib import Path

# Initialize engine with ontology
engine = MistaberEngine(
    ontology_path=Path("core/ontology"),
    default_world="base"
)

# Query across worlds
results = engine.compare(
    pattern="holds(issur(achiila, M, Madrega), W)",
    worlds=["mechaber", "rema"]
)

# Analyze a scenario
analysis = engine.analyze("""
    mixture(m1).
    contains(m1, salmon).
    contains(m1, cream).
    food_type(salmon, dag).
    food_type(cream, chalav).
""", world="rema")
```

## Architecture Layers

```
┌─────────────────────────────────────┐
│  User Layer: HLL Source Code        │
├─────────────────────────────────────┤
│  Compiler: Parse → Normalize →      │
│            TypeCheck → Emit         │
├─────────────────────────────────────┤
│  Engine: MistaberEngine             │
│          query, compare, analyze    │
├─────────────────────────────────────┤
│  Logic Layer: Ontology + ASP        │
│  Kripke Worlds + Interpretations    │
├─────────────────────────────────────┤
│  Solver: Clingo ASP Engine          │
│  Optional: asprin for preferences   │
└─────────────────────────────────────┘
```

## Key Design Principles

1. **Multi-World Reasoning**: Kripke semantics for representing halachic authorities
2. **Dual World Assumptions**: CWA for data, OWA for conclusions
3. **Mandatory Source Attribution**: Every normative rule requires @makor
4. **Inheritance with Override**: Child worlds inherit and can override parent rulings
5. **Diamond Inheritance**: Support for multiple parent worlds with conflict resolution
6. **Interpretation Layer**: Commentators modify rules within worlds, not as separate worlds
