# Mistaber (מסתבר)

[![CI](https://github.com/BrainyBlaze/mistraber/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BrainyBlaze/mistraber/actions/workflows/ci.yml)
[![Documentation](https://img.shields.io/badge/docs-online-blue.svg)](https://brainyblaze.github.io/mistraber/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

**The first formal symbolic reasoning system for computational halacha.**

> *Mistaber* — "It stands to reason" — a symbolic AI research platform
> that applies Kripke semantics and answer set programming to Jewish law.

<div align="center">

https://github.com/user-attachments/assets/c609ec3d-fd4d-4f13-b21a-014ae39ebc26

</div>

---

## What is Mistaber?

Mistaber is a decision-support and scholarly research tool that:

- **Derives** halachic rulings with full source chains under specified authorities
- **Detects** disputes (machloket) between poskim and maps their boundaries
- **Traces** any halacha to its roots (SA -> Tur -> Rambam -> Gemara -> Torah)
- **Handles** uncertainty (safek) with formal resolution policies
- **Explains** every conclusion with provable derivation trees

**Mistaber does not replace a human posek.** It is a research tool for analyzing the formal structure of halachic reasoning, not a substitute for rabbinic guidance.

---

## Scientific Contributions

Mistaber makes eight primary contributions to the fields of computational halacha, formal ontology, and symbolic AI:

| # | Contribution | Domain | Novel Aspect |
|---|--------------|--------|--------------|
| 1 | Kripke semantics for posek/shita modeling | Modal Logic | First application of possible-world semantics to model halachic authority variation |
| 2 | Deontic logic extensions for halacha | Formal Logic | Halacha-specific operators (madrega levels, safek resolution) beyond standard deontic logic |
| 3 | Formal upper ontology for halachic concepts | Ontology Engineering | First formal ontology for halachic concepts (sorts, constraints, disjointness) |
| 4 | Multi-world inheritance with override semantics | Knowledge Representation | DAG-based world inheritance with override semantics for halachic authority chains |
| 5 | Answer set programming for normative reasoning | Logic Programming | Encoding normative reasoning in ASP with non-monotonic features |
| 6 | Safek calculus with propagation and resolution | Uncertainty Reasoning | Formal treatment of halachic doubt with propagation and resolution policies |
| 7 | Provenance-preserving inference chains | Explainable AI | Every conclusion traceable to sources (makor chain) |
| 8 | Interpretation layer for commentary modeling | Formal Semantics | Formal model for how commentators (Shach/Taz) modify base rulings |

---

## Quick Start

### CLI

```bash
# Clone and install
git clone https://github.com/BrainyBlaze/mistraber.git
cd mistaber
pip install -e .

# Query for worlds
mistaber -o ./mistaber/ontology query "world(X)"

# Compare rulings across authorities
mistaber -o ./mistaber/ontology compare "holds(issur(achiila, M, Level), W)" --worlds "mechaber,rema"

# Detect disputes
mistaber -o ./mistaber/ontology machloket "status(dag_chalav, X)"

# Explain a derivation
mistaber -o ./mistaber/ontology explain "holds(heter(achiila, M), rema)" --world rema
```

### Python API

```python
from mistaber.engine import HsrsEngine
from pathlib import Path

# Initialize engine
engine = HsrsEngine(Path("mistaber/ontology"))

# Query for all worlds
worlds = engine.query("world(W)")
print([w["W"] for w in worlds])
# ['base', 'mechaber', 'rema', 'gra', 'ashk_mb', 'ashk_ah', 'sefardi_yo']

# Configure for a specific tradition
engine.configure(
    world="ashk_mb",
    safek_resolution="chumra",
    interpretation_precedence=["shach", "taz"]
)

# Compare rulings across worlds
comparison = engine.compare(
    "holds(issur(achiila, M, D), W)",
    worlds=["mechaber", "rema"]
)

# Analyze a scenario
result = engine.analyze("""
    food(salmon). food_type(salmon, dag).
    food(cream). food_type(cream, chalav).
    mixture(m1). contains(m1, salmon). contains(m1, cream).
""", world="mechaber")

# Get explanation with derivation tree
explanation = engine.explain("holds(sakana(m1), mechaber)", world="mechaber")
print(explanation["tree"])
```

---

## Documentation

📚 **[Full Documentation](https://brainyblaze.github.io/mistraber/)**

| Track | Audience | Start Here |
|-------|----------|------------|
| **Getting Started** | Everyone | [What is Mistaber?](https://brainyblaze.github.io/mistraber/getting-started/what-is-mistaber/) |
| **Tutorials** | Users | [Your First Query](https://brainyblaze.github.io/mistraber/tutorials/01-first-query/) |
| **Reference** | Developers | [Python API](https://brainyblaze.github.io/mistraber/reference/api/) |
| **Formal Foundations** | Researchers | [Modal Logic](https://brainyblaze.github.io/mistraber/explanation/formal/modal-logic/) |
| **Architecture** | Developers | [System Overview](https://brainyblaze.github.io/mistraber/explanation/architecture/system-overview/) |

---

## Current Scope

| Element | Status |
|---------|--------|
| **Domain** | Yoreh Deah Kashrut (simanim 87-92, basar bechalav pilot) |
| **Worlds** | 7 authorities in 3-tier Kripke DAG |
| **Commentators** | Shach, Taz interpretation layers |
| **Tests** | 495 tests (493 passing, 2 skipped) |

### World Hierarchy (Kripke DAG)

```
                    ┌─────────┐
                    │  base   │  Tier 1: Common ground
                    └────┬────┘
           ┌─────────────┼─────────────┐
           │             │             │
     ┌─────▼─────┐ ┌─────▼─────┐ ┌─────▼─────┐
     │ mechaber  │ │   rema    │ │    gra    │  Tier 2: Primary authorities
     │ (Sefardi) │ │(Ashkenazi)│ │  (Vilna)  │
     └─────┬─────┘ └─────┬─────┘ └─────┬─────┘
           │       ┌─────┴─────┐       │
           │       │           │       │
     ┌─────▼─────┐ │     ┌─────▼───────▼─────┐
     │sefardi_yo │ │     │     ashk_ah       │  Tier 3: Modern authorities
     │ (Yalkut   │ │     │  (Aruch HaShulchan│
     │  Yosef)   │ │     │   - inherits from │
     └───────────┘ │     │   both rema & gra)│
                   │     └───────────────────┘
             ┌─────▼─────┐
             │  ashk_mb  │
             │ (Mishnah  │
             │  Berurah) │
             └───────────┘
```

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER LAYER                              │
│   CLI Commands / Python API / HLL Source Files                  │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                       ENGINE LAYER                              │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────────┐ │
│  │  HsrsEngine  │  │   Kripke     │  │  Interpretation       │ │
│  │  • query()   │  │  WorldManager│  │  Layer (Shach/Taz)    │ │
│  │  • compare() │  │  • holds/2   │  │  • adds_condition/3   │ │
│  │  • analyze() │  │  • override/3│  │  • removes_condition/3│ │
│  │  • explain() │  │  • accessible│  │  • expands_scope/3    │ │
│  │  • ask()     │  │              │  │                       │ │
│  └──────────────┘  └──────────────┘  └───────────────────────┘ │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                      COMPILER PIPELINE                          │
│  ┌──────────┐  ┌────────────┐  ┌────────────┐  ┌─────────────┐ │
│  │  Parser  │─▶│ Normalizer │─▶│TypeChecker │─▶│   Emitter   │ │
│  │  (Lark)  │  │ (Surface─▶ │  │ (Registry  │  │ (ASP Code   │ │
│  │          │  │  Canonical)│  │  Validation│  │  Generation)│ │
│  └──────────┘  └────────────┘  └────────────┘  └─────────────┘ │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                        ONTOLOGY LAYER                           │
│  ┌─────────────────┐  ┌──────────────────┐  ┌────────────────┐ │
│  │ Schema          │  │  Base Ontology   │  │    Worlds      │ │
│  │ • sorts.lp      │  │ • substance.lp   │  │ • base.lp      │ │
│  │ • constraints.lp│  │ • madrega.lp     │  │ • mechaber.lp  │ │
│  │ • disjointness  │  │ • issur_types.lp │  │ • rema.lp      │ │
│  └─────────────────┘  │ • status.lp      │  │ • gra.lp       │ │
│                       │ • shiur.lp       │  │ • ashk_mb.lp   │ │
│                       │ • temporal.lp    │  │ • ashk_ah.lp   │ │
│                       └──────────────────┘  │ • sefardi_yo.lp│ │
│                                             └────────────────┘ │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                       SOLVER LAYER                              │
│                    Clingo ASP Engine                            │
│              Answer Set / Stable Model Computation              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Citation

```bibtex
@software{mistaber2026,
  title = {Mistaber: A Formal Symbolic Reasoning System for Computational Halacha},
  year = {2026},
  url = {https://github.com/...},
  note = {First application of Kripke semantics to multi-posek halachic reasoning}
}
```

---

## Etymology

**Mistaber** (מסתבר) — Aramaic/Hebrew, meaning "it stands to reason" — the conclusion that logically follows from premises. This phrase is ubiquitous in Talmudic and halachic discourse, used when a logical inference is drawn from established principles. It captures the essence of formal reasoning applied to Jewish law: deriving conclusions that logically follow from the corpus of halachic sources.

---

## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

---

## Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details on:

- Setting up the development environment
- Running tests and quality checks
- Submitting pull requests
- Code style guidelines

Please read our [Code of Conduct](CODE_OF_CONDUCT.md) before contributing.
