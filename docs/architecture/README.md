# HSRS Architecture Documentation

This directory contains comprehensive documentation for the Halachic Symbolic Reasoning System (HSRS).

## Documentation Index

| Document | Description |
|----------|-------------|
| [System Overview](./system-overview.md) | High-level architecture and design principles |
| [HLL Language Reference](./hll-language-reference.md) | Complete HLL syntax and semantics |
| [Compiler Pipeline](./compiler-pipeline.md) | Parser, normalizer, type checker, emitter |
| [Ontology Structure](./ontology-structure.md) | Schema, base files, and builtins |
| [Predicate Registry](./predicate-registry.md) | Vocabulary specification (base.yaml) |
| [Data Flows](./data-flows.md) | How data moves through the system |

## Quick Start

```python
from core.dsl.compiler import compile_hll

# Write HLL source
hll_source = """
@world(base)
@rule(r_example)
@makor([sa("YD:87:1")])
@madrega(d_oraita)

is_food(chicken).
food_type(chicken, basar).

forbidden(W, achiila, M, ctx_normal) :-
    mixture(M),
    mixture_is_basar_bechalav(M).
"""

# Compile to ASP
asp_code = compile_hll(hll_source)
print(asp_code)
```

## Architecture Layers

```
┌─────────────────────────────────────┐
│  User Layer: HLL Source Code        │
├─────────────────────────────────────┤
│  Compiler: Parse → Normalize →      │
│            TypeCheck → Emit         │
├─────────────────────────────────────┤
│  Logic Layer: Ontology + ASP        │
├─────────────────────────────────────┤
│  Solver: Clingo ASP Engine          │
└─────────────────────────────────────┘
```

## Key Design Principles

1. **Separation of Concerns**: DSL layer, type layer, logic layer
2. **Dual World Assumptions**: CWA for data, OWA for conclusions
3. **Mandatory Source Attribution**: Every normative rule requires @makor
4. **Security via Sanitization**: Prevent ASP code injection
5. **Hierarchical Reasoning**: Context, madrega, strength ordering
