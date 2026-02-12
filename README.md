# Mistaber (מסתבר)

[![CI](https://github.com/BrainyBlaze/mistraber/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BrainyBlaze/mistraber/actions/workflows/ci.yml)
[![Documentation](https://img.shields.io/badge/docs-online-blue.svg)](https://docs.mistaber.ai/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

**The first formal symbolic reasoning system for computational halacha.**

> *Mistaber* — "It stands to reason" — a symbolic AI research platform
> that applies Kripke semantics and answer set programming to Jewish law.

<div align="center">

https://github.com/user-attachments/assets/c35fcf69-3969-4e08-ad35-f6a663762c65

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

Mistaber makes ten contributions to the fields of computational halacha, formal ontology, and symbolic AI:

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
| 9 | Jurisprudential self-awareness | Methodology | Encoding as interpretive act; formal methods as verification substrate, not replacement for judgment |
| 10 | Elu v'elu formalization | Legal Philosophy | Kripke multi-world model as formal implementation of the tradition's principle of legitimate plurality |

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
from mistaber.engine import MistaberEngine
from pathlib import Path

# Initialize engine
engine = MistaberEngine(Path("mistaber/ontology"))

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

📚 **[Full Documentation](https://docs.mistaber.ai/)**

| Track | Audience | Start Here |
|-------|----------|------------|
| **Getting Started** | Everyone | [What is Mistaber?](https://docs.mistaber.ai/getting-started/what-is-mistaber/) |
| **Tutorials** | Users | [Your First Query](https://docs.mistaber.ai/tutorials/01-first-query/) |
| **Reference** | Developers | [Python API](https://docs.mistaber.ai/reference/api/) |
| **Formal Foundations** | Researchers | [Modal Logic](https://docs.mistaber.ai/explanation/formal/modal-logic/) |
| **Architecture** | Developers | [System Overview](https://docs.mistaber.ai/explanation/architecture/system-overview/) |
| **Dashboard** | Encoders | [Dashboard User Guide](https://docs.mistaber.ai/dashboard/) |
| **Encoding Guide** | Contributors | [Encoding Workflow](https://docs.mistaber.ai/encoding/) |
| **Plugin** | Contributors | [Plugin Documentation](https://docs.mistaber.ai/plugin/) |

---

## Claude Code Plugin

Mistaber includes **mistaber-skills**, a Claude Code plugin that provides AI-assisted encoding of halacha into the formal ontology. The plugin enforces a structured 5-phase workflow with human supervision at every step.

### Installation

```bash
# Install as Claude Code plugin
claude plugins install ./mistaber-skills
```

### Encoding Workflow

The plugin guides you through encoding new halachic rulings:

```
┌─────────────────────────────────────────────────────────────────┐
│  Phase 1: Corpus Prep  →  Fetch & analyze sources from Sefaria │
│  Phase 2: HLL Encode   →  Transform to formal logic rules      │
│  Phase 3: Validate     →  ASP compilation, tests, semantics    │
│  Phase 4: Review       →  Human approval checkpoints           │
│  Phase 5: Commit       →  Archive session, create commit       │
└─────────────────────────────────────────────────────────────────┘
```

### Features

| Component | Description |
|-----------|-------------|
| **5 Skills** | Corpus prep, HLL encoding, validation, review, commit |
| **7 Hooks** | Session init, phase gates, encoding guards, validation handlers |
| **1 Agent** | Encoding orchestrator for multi-seif workflows |
| **Sefaria MCP** | Direct integration with Sefaria API for text corpora |

### Quick Start

```bash
# Start an encoding session
claude "Help me encode YD 87:3 (fish and dairy)"

# The plugin automatically:
# 1. Fetches texts from Sefaria
# 2. Builds derivation chains
# 3. Generates HLL encoding
# 4. Runs validation tests
# 5. Presents for human review
```

📚 **[Plugin Documentation](https://docs.mistaber.ai/plugin/)**

---

## Dashboard IDE

🖥️ **[ide.mistaber.ai](https://ide.mistaber.ai)**

Mistaber includes a browser-based IDE for encoding halacha. The dashboard provides a complete encoding workbench with session management, ontology visualization, coverage tracking, and an integrated terminal — all in one interface.

| Feature | Description |
|---------|-------------|
| **Session Management** | 5-phase workflow tracking with checkpoints and phase timeline |
| **Ontology Graph** | Interactive force-directed visualization of sorts, predicates, and enums |
| **Coverage Heatmap** | Seif-level encoding progress with quality metrics |
| **Code Editor** | Monaco editor with Clingo/LP syntax highlighting |
| **Terminal** | Per-session tmux terminal with Claude Code agent |
| **Query Executor** | Run ASP queries and explore derivation proofs |
| **Validation Views** | Proof trees, narrative explanations, side-by-side source comparison |

### Self-Hosted Deployment

```bash
# Clone and configure
git clone https://github.com/BrainyBlaze/mistraber.git
cd mistaber
cp .env.example .env
# Edit .env with your DATABASE_URL, JWT_SECRET_KEY, CLAUDE_TOKEN

# Build and start
docker compose up -d --build

# Dashboard available at http://localhost:80
```

Deploys two containers: Nginx frontend (port 80) and backend with full encoding toolchain. Requires an external Postgres database (e.g., DigitalOcean Managed DB).

📚 **[Dashboard User Guide](https://docs.mistaber.ai/dashboard/)**

---

## Current Scope

| Element | Status |
|---------|--------|
| **Domain** | Yoreh Deah Kashrut (simanim 87-92, basar bechalav pilot) |
| **Worlds** | 7 authorities in 3-tier Kripke DAG |
| **Commentators** | Shach, Taz interpretation layers |
| **Tests** | 495 tests (493 passing, 2 skipped) |

### World Hierarchy (Kripke DAG)

```mermaid
graph TD
    subgraph tier1["Tier 1: Common Ground"]
        base["base<br/>(Shulchan Aruch)"]
    end

    subgraph tier2["Tier 2: Primary Authorities"]
        mechaber["mechaber<br/>(Sefardi)"]
        rema["rema<br/>(Ashkenazi)"]
        gra["gra<br/>(Vilna)"]
    end

    subgraph tier3["Tier 3: Modern Authorities"]
        sefardi_yo["sefardi_yo<br/>(Yalkut Yosef)"]
        ashk_mb["ashk_mb<br/>(Mishnah Berurah)"]
        ashk_ah["ashk_ah<br/>(Aruch HaShulchan)"]
    end

    base --> mechaber
    base --> rema
    base --> gra
    mechaber --> sefardi_yo
    rema --> ashk_mb
    rema --> ashk_ah
    gra --> ashk_ah
```

---

## Architecture

```mermaid
flowchart TB
    subgraph USER["USER LAYER"]
        cli["CLI Commands"]
        api["Python API"]
        hll["HLL Source Files"]
    end

    subgraph ENGINE["ENGINE LAYER"]
        hsrs["MistaberEngine<br/>query() | compare()<br/>analyze() | explain()"]
        kripke["Kripke WorldManager<br/>holds/2 | override/3"]
        interp["Interpretation Layer<br/>Shach/Taz"]
    end

    subgraph COMPILER["COMPILER PIPELINE"]
        parser["Parser<br/>(Lark)"]
        norm["Normalizer"]
        tc["TypeChecker"]
        emit["Emitter"]
        parser --> norm --> tc --> emit
    end

    subgraph ONTOLOGY["ONTOLOGY LAYER"]
        schema["Schema<br/>sorts.lp<br/>constraints.lp"]
        base_ont["Base Ontology<br/>substance.lp<br/>madrega.lp"]
        worlds["Worlds<br/>base.lp | mechaber.lp<br/>rema.lp | gra.lp"]
    end

    subgraph SOLVER["SOLVER LAYER"]
        clingo["Clingo ASP Engine<br/>Answer Set Computation"]
    end

    USER --> ENGINE
    ENGINE --> COMPILER
    COMPILER --> ONTOLOGY
    ONTOLOGY --> SOLVER
```

---

## Citation

```bibtex
@software{mistaber2026,
  title = {Mistaber: A Formal Symbolic Reasoning System for Computational Halacha},
  author = {Dubrovin, Levi},
  year = {2026},
  url = {https://github.com/BrainyBlaze/mistraber},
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
