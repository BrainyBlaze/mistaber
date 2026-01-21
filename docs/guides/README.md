---
title: Mistaber Guides
project: Mistaber
category: guide
version: 0.2.0
---

# Mistaber Guides

Welcome to the Mistaber learning resources. These guides will help you understand and use the first formal symbolic reasoning system for computational halacha.

## Getting Started

New to Mistaber? Start here:

| Tutorial | Description | Time |
|----------|-------------|------|
| [01 - Installation](tutorials/01-installation.md) | Set up Mistaber on your system | 10 min |
| [02 - First Query](tutorials/02-first-query.md) | Run your first halachic query | 15 min |
| [03 - Understanding Worlds](tutorials/03-understanding-worlds.md) | Learn multi-world Kripke semantics | 20 min |
| [04 - Writing Rules](tutorials/04-writing-rules.md) | Author halachic rules in HLL | 25 min |
| [05 - Encoding Machloket](tutorials/05-encoding-machloket.md) | Model halachic disputes | 20 min |
| [06 - Extending Ontology](tutorials/06-extending-ontology.md) | Add new foods and rules | 25 min |

## Case Studies

In-depth analysis of real halachic topics:

| Case Study | Description | Complexity |
|------------|-------------|------------|
| [Basar Bechalav Complete](case-studies/basar-bechalav-complete.md) | Full YD 87 walkthrough | Advanced |
| [Fish and Dairy Machloket](case-studies/fish-dairy-machloket.md) | Mechaber vs Rema dispute | Intermediate |
| [Bitul Shishim](case-studies/bitul-shishim.md) | 60:1 nullification rules | Intermediate |

## Quick Reference

### Common CLI Commands

```bash
# Query for atoms matching a pattern
mistaber query "world(X)"
mistaber query "holds(issur(achiila, M, D), W)" --world mechaber

# Compare rulings across worlds
mistaber compare "holds(issur(achiila, M, D), W)" --worlds "mechaber,rema"

# Analyze a scenario file
mistaber analyze scenario.lp --world base

# Find disputes between authorities
mistaber machloket "status(fish_dairy, X)"

# Explain why a conclusion holds
mistaber explain "holds(issur(achiila, beef_milk, d_oraita), mechaber)"
```

### Python API Quick Start

```python
from mistaber.engine import HsrsEngine

# Initialize engine
engine = HsrsEngine(Path("mistaber/ontology"))

# Boolean query
engine.ask("world(base)")  # True

# Pattern query
results = engine.query("world(X)")
# [{"X": "base"}, {"X": "mechaber"}, {"X": "rema"}, ...]

# Compare across worlds
comparison = engine.compare("holds(issur(achiila, M, D), W)")

# Analyze a scenario
result = engine.analyze("""
    food(salmon).
    food(butter).
    food_type(salmon, dag).
    food_type(butter, chalav).
    mixture(fish_butter).
    contains(fish_butter, salmon).
    contains(fish_butter, butter).
""", world="mechaber")
```

## Core Concepts

### The Seven Worlds

Mistaber models halachic authority as a directed acyclic graph (DAG) of "worlds":

```
                    base
                   /    \
            mechaber    rema ---- gra
                |        |    \   /
           sefardi_yo  ashk_mb  ashk_ah
```

- **base**: Common halachic foundations (Shulchan Aruch core)
- **mechaber**: R' Yosef Karo's rulings (Sefardi tradition)
- **rema**: R' Moshe Isserles's glosses (Ashkenazi tradition)
- **gra**: Vilna Gaon's independent analysis
- **sefardi_yo**: Yalkut Yosef (contemporary Sefardi)
- **ashk_mb**: Mishnah Berurah (Litvish Ashkenazi)
- **ashk_ah**: Aruch Hashulchan (Russian Ashkenazi)

### Key Predicates

| Predicate | Arity | Description |
|-----------|-------|-------------|
| `world(W)` | 1 | Declares a halachic world |
| `accessible(W1, W2)` | 2 | W1 inherits from W2 |
| `holds(Prop, W)` | 2 | Property holds in world W |
| `asserts(W, Prop)` | 2 | W directly asserts Prop |
| `override(W, Prop, Reason)` | 3 | W overrides inherited Prop |
| `issur(Act, Item, Level)` | 3 | Prohibition on Act for Item at Level |
| `heter(Act, Item)` | 2 | Permission for Act on Item |
| `makor(Rule, Source)` | 2 | Source citation for rule |
| `madrega(Rule, Level)` | 2 | Normative level (d_oraita/d_rabanan) |

### Normative Levels (Madrega)

From strongest to weakest:

1. **d_oraita** - Torah-level prohibition
2. **d_rabanan** - Rabbinic prohibition
3. **minhag** - Custom
4. **chumra** - Stringency

## Learning Path

### Beginner Path (2 hours)
1. Complete tutorials 1-3
2. Run the basic-query example
3. Read the fish-dairy case study

### Intermediate Path (4 hours)
1. Complete all tutorials
2. Run all examples
3. Read all case studies
4. Modify an existing rule

### Advanced Path (8+ hours)
1. Study the architecture documentation
2. Implement a new siman (chapter)
3. Add a new commentator world
4. Contribute to the project

## Related Documentation

- [Architecture Overview](../architecture/system-overview.md)
- [Ontology Structure](../architecture/ontology-structure.md)
- [HLL Language Reference](../architecture/hll-language-reference.md)
- [Predicate Registry](../architecture/predicate-registry.md)

## Getting Help

- **Issues**: Report bugs or request features on GitHub
- **Discussions**: Ask questions in the project discussions
- **Contributing**: See CONTRIBUTING.md for development guidelines
