# Mistaber Documentation Suite Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Create comprehensive 41-document documentation suite for Mistaber, the first formal symbolic reasoning system for computational halacha.

**Architecture:** Layered depth model with five tracks (overview, formal, architecture, reference, guides). Documentation is canonical source of truth. All HSRS references renamed to Mistaber throughout.

**Tech Stack:** Markdown, mathematical notation (LaTeX-style), BibTeX citations

---

## Task Overview

| Phase | Tasks | Documents |
|-------|-------|-----------|
| 1. Infrastructure | 1-2 | Directory structure, root docs |
| 2. Overview | 3-4 | 5 overview documents |
| 3. Architecture | 5-6 | 6 architecture documents (migrate + new) |
| 4. Reference | 7-8 | 6 reference documents (migrate + new) |
| 5. Formal | 9-15 | 8 formal academic documents |
| 6. Guides | 16-18 | 10 guide documents |
| 7. Examples | 19-20 | Examples + final verification |

---

## Phase 1: Infrastructure Setup

### Task 1: Create Directory Structure

**Files:**
- Create: `docs/overview/`
- Create: `docs/formal/`
- Create: `docs/guides/tutorials/`
- Create: `docs/guides/case-studies/`
- Create: `examples/basic-query/`
- Create: `examples/multi-world-comparison/`
- Create: `examples/custom-scenario/`

**Step 1: Create directory structure**

```bash
mkdir -p docs/overview
mkdir -p docs/formal
mkdir -p docs/guides/tutorials
mkdir -p docs/guides/case-studies
mkdir -p examples/basic-query
mkdir -p examples/multi-world-comparison
mkdir -p examples/custom-scenario
```

**Step 2: Verify structure**

```bash
find docs -type d | sort
find examples -type d | sort
```

Expected: All directories created

**Step 3: Commit**

```bash
git add docs/ examples/
git commit -m "chore: create documentation directory structure

- docs/overview/ for entry points
- docs/formal/ for academic foundations
- docs/guides/tutorials/ for progressive learning
- docs/guides/case-studies/ for worked examples
- examples/ for runnable code samples"
```

---

### Task 2: Create Root Documents (README.md, CHANGELOG.md)

**Files:**
- Create: `README.md`
- Create: `CHANGELOG.md`

**Step 1: Create README.md**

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
- **Traces** any halacha to its roots (Shulchan Aruch → Tur → Rambam → Gemara → Torah)
- **Handles** uncertainty (safek) with formal resolution policies
- **Explains** every conclusion with provable derivation trees

**Mistaber does not replace a human posek.** It is a research instrument for
understanding the formal structure of halachic reasoning.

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

```bash
pip install mistaber
mistaber query "forbidden(achiila, M, ctx_normal)" --world rema
```

```python
from mistaber import Engine

engine = Engine()
result = engine.query(
    goal="forbidden(achiila, M, ctx_normal)",
    world="rema",
    facts=["mixture(m1)", "contains(m1, chicken)", "contains(m1, butter)"]
)
print(result.ruling)       # permitted / forbidden / safek
print(result.derivation)   # full proof tree
print(result.sources)      # makor chain
```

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
  ```
  base → mechaber, rema, gra → ashk_mb, ashk_ah, sefardi_yo
  ```
- **Commentators**: Shach, Taz interpretation layers
- **Tests**: 493 passing

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│  HLL Source (Halachic Logic Language)           │
├─────────────────────────────────────────────────┤
│  Compiler: Parse → Normalize → TypeCheck → Emit │
├─────────────────────────────────────────────────┤
│  Ontology: Schema + Worlds + Interpretations    │
├─────────────────────────────────────────────────┤
│  Engine: Clingo ASP + Kripke Semantics          │
├─────────────────────────────────────────────────┤
│  Output: Rulings + Derivations + Sources        │
└─────────────────────────────────────────────────┘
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

## License

[TBD]

---

## Etymology

**Mistaber** (מסתבר) — Aramaic/Hebrew, "it stands to reason" —
the conclusion that logically follows from premises.
A core phrase in Talmudic argumentation.
```

**Step 2: Create CHANGELOG.md**

```markdown
# Changelog

All notable changes to Mistaber are documented here.

Format based on [Keep a Changelog](https://keepachangelog.com/),
with additional **Formal Specification Changes** section tracking
modifications to the formal model.

---

## [Unreleased]

### Added
- Comprehensive documentation suite (41 documents)
- Project renamed from HSRS to Mistaber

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
- **Kripke frame properties**: Non-reflexive ¬(w R w), transitive, antisymmetric
- **Interpretation predicates**: `adds_condition/3`, `removes_condition/3`, `narrows_scope/3`, `expands_scope/3`
- **Precedence semantics**: Higher index in `interpretation_precedence` wins
- **Safek policies**: World-level `safek_policy(W, Level, Resolution)`

### Fixed
- Rule granularity alignment across all world files

---

## [0.1.0] - 2026-01-15

### Added
- HLL compiler pipeline (parser, normalizer, type checker, emitter)
- Predicate registry (73 predicates, 29 sorts)
- Base ontology schema with disjointness constraints
- Initial Mechaber and Rema worlds
- DSL builtins for temporal reasoning

### Formal Specification Changes
- **Initial formal model established**
- **Sort system**: Physical domain (food, vessel, mixture) + Normative domain (world, rule, source)
- **CWA/OWA classification**: Per-predicate closed/open world assumption
- **Madrega ordering**: d_oraita > d_rabanan > minhag > chumra
```

**Step 3: Verify files created**

```bash
head -20 README.md
head -20 CHANGELOG.md
```

**Step 4: Commit**

```bash
git add README.md CHANGELOG.md
git commit -m "docs: add root README and CHANGELOG

- README: hybrid landing page with academic positioning
- CHANGELOG: semantic versioning with formal specification tracking
- Project identity: Mistaber (מסתבר) - 'It stands to reason'"
```

---

## Phase 2: Overview Documents

### Task 3: Create Overview README and what-is-mistaber.md

**Files:**
- Create: `docs/overview/README.md`
- Create: `docs/overview/what-is-mistaber.md`

**Step 1: Create docs/overview/README.md**

```markdown
---
title: Documentation Overview
project: Mistaber
category: overview
version: 0.2.0
last_updated: 2026-01-19
---

# Mistaber Documentation

Welcome to the Mistaber documentation. This guide helps you find the right resources for your needs.

## Documentation Tracks

### For Everyone

| Document | Description |
|----------|-------------|
| [What is Mistaber?](./what-is-mistaber.md) | Conceptual introduction to the system |
| [Quick Start](./quick-start.md) | Get running in 5 minutes |
| [Glossary](./glossary.md) | Hebrew-English-Formal term definitions |

### For Researchers

| Document | Description |
|----------|-------------|
| [Scientific Contributions](./scientific-contributions.md) | The 8 novel contributions |
| [Formal Foundations](../formal/README.md) | Modal logic, deontic logic, ontology |

### For Developers

| Document | Description |
|----------|-------------|
| [System Architecture](../architecture/system-overview.md) | Technical overview |
| [API Reference](../reference/python-api-reference.md) | Python API documentation |
| [CLI Reference](../reference/cli-reference.md) | Command-line interface |

### For Users

| Document | Description |
|----------|-------------|
| [Tutorials](../guides/tutorials/01-installation.md) | Step-by-step learning path |
| [Case Studies](../guides/case-studies/) | Real halachic scenarios |

## Quick Links

- **Source Code**: `mistaber/`
- **Tests**: `tests/`
- **Examples**: `examples/`
- **Ontology**: `mistaber/ontology/`

## Document Conventions

All documents include a YAML header:

```yaml
---
title: Document Title
project: Mistaber
category: overview|formal|architecture|reference|guide
version: 0.2.0
last_updated: YYYY-MM-DD
---
```

## Getting Help

1. Check the [Glossary](./glossary.md) for term definitions
2. Review [Tutorials](../guides/tutorials/) for guided learning
3. Consult [Reference](../reference/) for detailed specifications
```

**Step 2: Create docs/overview/what-is-mistaber.md**

```markdown
---
title: What is Mistaber?
project: Mistaber
category: overview
version: 0.2.0
last_updated: 2026-01-19
---

# What is Mistaber?

**Mistaber** (מסתבר) is the first formal symbolic reasoning system for computational halacha — a research platform that applies Kripke semantics and answer set programming to Jewish law.

The name means "it stands to reason" in Aramaic/Hebrew, a phrase central to Talmudic argumentation. When the Talmud says *"mistaber"*, it signals that a conclusion follows logically from premises. This captures exactly what Mistaber does: given facts about a situation and a specified halachic authority, it derives what *stands to reason* according to that authority.

## What Mistaber Does

### 1. Derives Halachic Rulings

Given a scenario (mixture of foods, cooking method, etc.) and a specified authority (Mechaber, Rema, etc.), Mistaber determines the halachic status:

```
Query: Is eating this chicken-butter mixture forbidden?
World: Rema
Result: forbidden(achiila, mixture_1, ctx_normal)
        [d'rabanan, sources: SA YD 87:3, Rema ad loc.]
```

### 2. Detects and Maps Disputes (Machloket)

Mistaber identifies where authorities disagree and precisely characterizes the boundaries of disputes:

```
Query: Where do Mechaber and Rema disagree on fish + dairy?
Result:
  Mechaber: forbidden (sakana - health danger)
  Rema: permitted (no sakana concern)
  Dispute type: existence of sakana
```

### 3. Traces Source Chains

Every ruling traces back through the chain of authorities:

```
SA YD 87:1 → Tur YD 87 → Rambam Maachalot Asurot 9:1 →
Chulin 115b → Mishna Chulin 8:1 → Shemot 23:19
```

### 4. Handles Uncertainty (Safek)

When facts are incomplete, Mistaber propagates uncertainty and applies appropriate resolution policies:

```
Unknown: Is this meat from a beheima or chaya?
Policy: safek d'oraita l'chumra (stringent on Torah-level doubt)
Result: Treat as potentially beheima → full basar bechalav restrictions
```

### 5. Explains Derivations

Every conclusion comes with a complete proof tree showing how it was derived:

```
forbidden(achiila, m1, ctx_normal)
├── mixture(m1)
├── contains(m1, beef_1) ∧ contains(m1, milk_1)
├── food_type(beef_1, beheima) ∧ food_type(milk_1, chalav)
├── RULE r_bb_beheima_chalav [SA YD 87:1]
└── madrega: d_oraita
```

## What Mistaber Is NOT

### Not a Posek

Mistaber does not replace human halachic decision-making. It is a **research tool** that helps understand the formal structure of halachic reasoning. Real psak requires human judgment, understanding of context, and rabbinic authority that no software can provide.

### Not a Text Search Engine

Mistaber is not searching text for keywords. It performs **formal logical inference** over a structured ontology. The difference:

- Text search: "Find documents mentioning basar bechalav"
- Mistaber: "Given these facts, derive the halachic status according to world W"

### Not Machine Learning

Mistaber is **symbolic AI**, not neural networks or large language models. Every conclusion is:
- Formally provable
- Traceable to explicit sources
- Deterministic given the same inputs
- Explainable with complete derivation trees

## The Seven-World Model

Mistaber models halachic authorities as "possible worlds" in a Kripke frame:

```
                    base
                   /  |  \
            mechaber rema  gra
                |     |     |
           sefardi  ashk   ashk
             _yo    _mb    _ah
```

- **base**: Core Torah-level prohibitions
- **Tier 2**: Major codifiers (Mechaber, Rema, GRA)
- **Tier 3**: Later authorities (Yalkut Yosef, Mishnah Berurah, Aruch HaShulchan)

Each world inherits from its parents but can override specific rulings.

## Core Technologies

| Technology | Role |
|------------|------|
| **Kripke Semantics** | Model different authorities as possible worlds |
| **Answer Set Programming** | Non-monotonic logical inference via Clingo |
| **Deontic Logic** | Obligation/permission/prohibition operators |
| **Formal Ontology** | Structured representation of halachic concepts |

## Next Steps

- **Try it**: [Quick Start Guide](./quick-start.md)
- **Understand the theory**: [Formal Foundations](../formal/README.md)
- **See examples**: [Case Studies](../guides/case-studies/)
```

**Step 3: Verify files**

```bash
wc -l docs/overview/README.md docs/overview/what-is-mistaber.md
```

**Step 4: Commit**

```bash
git add docs/overview/README.md docs/overview/what-is-mistaber.md
git commit -m "docs(overview): add README and what-is-mistaber

- Documentation map with tracks for researchers/developers/users
- Conceptual introduction explaining what Mistaber is and isn't
- Seven-world model overview"
```

---

### Task 4: Create quick-start.md, scientific-contributions.md, glossary.md

**Files:**
- Create: `docs/overview/quick-start.md`
- Create: `docs/overview/scientific-contributions.md`
- Create: `docs/overview/glossary.md`

**Step 1: Create docs/overview/quick-start.md**

```markdown
---
title: Quick Start
project: Mistaber
category: overview
version: 0.2.0
last_updated: 2026-01-19
---

# Quick Start

Get Mistaber running in 5 minutes.

## Prerequisites

- Python 3.10+
- pip

## Installation

```bash
# Clone the repository
git clone https://github.com/.../mistaber.git
cd mistaber

# Install dependencies
pip install -e .

# Verify installation
mistaber --version
```

## Your First Query

### Command Line

```bash
# Query: Is a beef-milk mixture forbidden to eat?
mistaber query "forbidden(achiila, M, ctx_normal)" \
  --world base \
  --facts "mixture(m1). contains(m1, beef). contains(m1, milk). food_type(beef, beheima). food_type(milk, chalav)."
```

Output:
```
World: base
Query: forbidden(achiila, M, ctx_normal)

RESULT: FORBIDDEN (d_oraita)

Derivation:
├── mixture(m1)
├── contains(m1, beef) ∧ contains(m1, milk)
├── food_type(beef, beheima) ∧ food_type(milk, chalav)
└── RULE: r_bb_beheima_chalav [SA YD 87:1]

Sources:
- Shulchan Aruch YD 87:1
- Rambam Hilchot Maachalot Asurot 9:1
- Chulin 115b
```

### Python API

```python
from mistaber import Engine

# Initialize engine
engine = Engine()

# Define scenario
facts = [
    "mixture(m1)",
    "contains(m1, beef)",
    "contains(m1, milk)",
    "food_type(beef, beheima)",
    "food_type(milk, chalav)"
]

# Query
result = engine.query(
    goal="forbidden(achiila, m1, ctx_normal)",
    world="base",
    facts=facts
)

# Examine result
print(f"Status: {result.status}")      # FORBIDDEN
print(f"Madrega: {result.madrega}")    # d_oraita
print(f"Sources: {result.sources}")    # [SA YD 87:1, ...]
```

## Compare Worlds

See how different authorities rule:

```bash
mistaber compare mechaber rema \
  --goal "forbidden(achiila, M, ctx_normal)" \
  --facts "mixture(m1). contains(m1, fish). contains(m1, cheese). food_type(fish, dag). food_type(cheese, chalav)."
```

Output:
```
MACHLOKET DETECTED: fish + dairy

mechaber: FORBIDDEN (sakana)
    Source: SA YD 87:3

rema: PERMITTED
    Source: Rema on SA YD 87:3
    Note: No sakana concern for fish + dairy
```

## Explore a World

List all rules active in a world:

```bash
mistaber analyze rema
```

## Explain a Derivation

Get full proof tree:

```bash
mistaber explain "forbidden(bishul, m1, ctx_normal)" --world base
```

## Next Steps

- [Tutorial 2: Understanding Worlds](../guides/tutorials/03-understanding-worlds.md)
- [HLL Language Reference](../reference/hll-language-reference.md)
- [Case Studies](../guides/case-studies/)
```

**Step 2: Create docs/overview/scientific-contributions.md**

```markdown
---
title: Scientific Contributions
project: Mistaber
category: overview
version: 0.2.0
last_updated: 2026-01-19
---

# Scientific Contributions

Mistaber makes eight primary contributions to computational halacha, formal ontology, and symbolic AI.

---

## 1. Kripke Semantics for Halacha

**Domain**: Modal Logic

**Contribution**: First application of possible-world semantics to model variation between halachic authorities (poskim/shitot).

**Key Insight**: Different halachic authorities can be modeled as different "possible worlds" in a Kripke frame ⟨W, R⟩, where:
- W = set of authorities (mechaber, rema, gra, ...)
- R = accessibility relation encoding inheritance

**Formal Details**: [Modal Logic Foundations](../formal/01-modal-logic-foundations.md)

---

## 2. Deontic Logic Extension

**Domain**: Formal Logic

**Contribution**: Halacha-specific operators extending standard deontic logic (SDL) to handle:
- Madrega levels (d'oraita, d'rabanan, minhag, chumra)
- Lechatchila/bediavad distinctions
- Safek resolution policies

**Key Insight**: Standard deontic operators (O, P, F) are insufficient for halacha. Mistaber introduces level-annotated operators and context-sensitive resolution.

**Formal Details**: [Deontic Logic for Halacha](../formal/02-deontic-logic-halacha.md)

---

## 3. Formal Upper Ontology

**Domain**: Ontology Engineering

**Contribution**: First formal ontology for halachic concepts with:
- Explicit sort system (29 sorts across physical and normative domains)
- Disjointness constraints
- TBox/ABox separation

**Key Insight**: Halachic reasoning requires clear type distinctions (food vs. action vs. rule vs. world) enforced at the formal level.

**Formal Details**: [Upper Ontology Specification](../formal/03-upper-ontology-specification.md)

---

## 4. Multi-World Inheritance

**Domain**: Knowledge Representation

**Contribution**: DAG-based world inheritance with override semantics for modeling halachic authority chains.

**Key Insight**: Halachic authorities form a directed acyclic graph where:
- Child worlds inherit parent rulings by default
- Explicit overrides capture disagreements
- Diamond inheritance (multiple parents) requires priority resolution

**Formal Details**: [Multi-World Semantics](../formal/04-multi-world-semantics.md)

---

## 5. Answer Set Programming for Halacha

**Domain**: Logic Programming

**Contribution**: Encoding normative halachic reasoning in ASP with:
- Non-monotonic inference (negation as failure)
- Integrity constraints for consistency
- Preference rules for psak selection

**Key Insight**: ASP's stable model semantics naturally handles halachic features like:
- Default rules with exceptions
- Multiple valid interpretations (machloket)
- Constraint satisfaction

**Formal Details**: [System Architecture](../architecture/system-overview.md)

---

## 6. Safek Calculus

**Domain**: Uncertainty Reasoning

**Contribution**: Formal treatment of halachic doubt (safek) with:
- Explicit uncertainty propagation
- Level-dependent resolution policies
- Sfek sfeika (compound doubt) handling

**Key Insight**: Halacha has rich built-in uncertainty handling:
- Safek d'oraita l'chumra (Torah-level doubt: stringent)
- Safek d'rabanan l'kula (Rabbinic doubt: lenient)

Mistaber formalizes these as resolution policies over uncertainty predicates.

**Formal Details**: [Safek Calculus](../formal/05-safek-calculus.md)

---

## 7. Provenance-Preserving Inference

**Domain**: Explainable AI

**Contribution**: Every conclusion is traceable to explicit sources through a complete makor (source) chain.

**Key Insight**: Halachic reasoning is inherently source-based. Unlike black-box AI, Mistaber:
- Requires `@makor` annotation on every normative rule
- Builds derivation trees showing rule application
- Links to original texts (Sefaria integration)

**Formal Details**: [Source Chain Formalization](../formal/06-source-chain-formalization.md)

---

## 8. Interpretation Layer Semantics

**Domain**: Formal Semantics

**Contribution**: Formal model for how commentators (Shach, Taz, etc.) modify base rulings through:
- `adds_condition/3` - additional requirements
- `removes_condition/3` - eliminated requirements
- `narrows_scope/3` - restricted applicability
- `expands_scope/3` - broadened applicability

**Key Insight**: Commentators don't create new worlds—they operate *within* worlds, modifying how rules apply. This is formally distinct from world inheritance.

**Formal Details**: [Multi-World Semantics](../formal/04-multi-world-semantics.md)

---

## Summary Table

| # | Contribution | Domain | Novel Aspect |
|---|--------------|--------|--------------|
| 1 | Kripke Semantics for Halacha | Modal Logic | Possible worlds for posek variation |
| 2 | Deontic Logic Extension | Formal Logic | Madrega-annotated operators |
| 3 | Formal Upper Ontology | Ontology Engineering | Halachic sort system |
| 4 | Multi-World Inheritance | Knowledge Representation | DAG with override semantics |
| 5 | ASP for Halacha | Logic Programming | Non-monotonic normative reasoning |
| 6 | Safek Calculus | Uncertainty Reasoning | Doubt propagation and resolution |
| 7 | Provenance-Preserving Inference | Explainable AI | Complete source chains |
| 8 | Interpretation Layer | Formal Semantics | Commentator modification model |

---

## Citation

When referencing these contributions:

```bibtex
@software{mistaber2026,
  title = {Mistaber: A Formal Symbolic Reasoning System for Computational Halacha},
  year = {2026},
  note = {First application of Kripke semantics to multi-posek halachic reasoning}
}
```
```

**Step 3: Create docs/overview/glossary.md**

```markdown
---
title: Glossary
project: Mistaber
category: overview
version: 0.2.0
last_updated: 2026-01-19
---

# Glossary

Hebrew/Aramaic terms, English translations, and formal representations used in Mistaber.

---

## Halachic Terms

| Hebrew | Transliteration | English | Formal | Notes |
|--------|-----------------|---------|--------|-------|
| אסור | assur | forbidden | `forbidden(W, Act, F, Ctx)` | Prohibition |
| מותר | mutar | permitted | `permitted(W, Act, F, Ctx)` | Permission |
| ספק | safek | doubt | `safek(W, Act, F, Ctx)` | Uncertainty |
| לכתחילה | lechatchila | ab initio | `stringency_level(lechatchila)` | Ideal standard |
| בדיעבד | bediavad | post facto | `stringency_level(bediavad)` | After the fact |
| דאורייתא | d'oraita | Torah-level | `madrega(d_oraita)` | Biblical |
| דרבנן | d'rabanan | Rabbinic | `madrega(d_rabanan)` | Rabbinic |
| מנהג | minhag | custom | `madrega(minhag)` | Custom |
| חומרא | chumra | stringency | `madrega(chumra)` | Extra strictness |

## Food Categories

| Hebrew | Transliteration | English | Formal |
|--------|-----------------|---------|--------|
| בשר | basar | meat | `food_type(X, basar)` |
| חלב | chalav | dairy | `food_type(X, chalav)` |
| פרווה | parve | neutral | `food_type(X, parve)` |
| בהמה | beheima | domesticated animal | `food_type(X, beheima)` |
| חיה | chaya | wild animal | `food_type(X, chaya)` |
| עוף | of | poultry | `food_type(X, of)` |
| דג | dag | fish | `food_type(X, dag)` |

## Actions

| Hebrew | Transliteration | English | Formal |
|--------|-----------------|---------|--------|
| אכילה | achiila | eating | `action_type(achiila)` |
| בישול | bishul | cooking | `action_type(bishul)` |
| הנאה | hanaah | benefit | `action_type(hanaah)` |

## Authorities (Worlds)

| Name | Hebrew | Period | Formal |
|------|--------|--------|--------|
| Mechaber | מחבר | 1488-1575 | `world(mechaber)` |
| Rema | רמ"א | 1520-1572 | `world(rema)` |
| GRA | גר"א | 1720-1797 | `world(gra)` |
| Shach | ש"ך | 1621-1662 | `commentator(shach)` |
| Taz | ט"ז | 1586-1667 | `commentator(taz)` |
| Mishnah Berurah | משנה ברורה | 1838-1933 | `world(ashk_mb)` |
| Aruch HaShulchan | ערוך השולחן | 1829-1908 | `world(ashk_ah)` |
| Yalkut Yosef | ילקוט יוסף | 1920-2013 | `world(sefardi_yo)` |

## Technical Terms

| Term | Definition |
|------|------------|
| **World** | A possible world in Kripke semantics representing a halachic authority's rulings |
| **Accessibility** | Relation R between worlds encoding inheritance |
| **Override** | When a child world explicitly differs from a parent |
| **Madrega** | Normative level (strength) of a ruling |
| **Makor** | Source citation for a rule |
| **Bitul** | Nullification of minority component in mixture |
| **Shiur** | Measurement threshold |
| **Ta'arovet** | Mixture |
| **Ben yomo** | Within 24 hours (vessel usage) |
| **Noten ta'am** | Imparts flavor |

## Formal Logic Notation

| Symbol | Meaning |
|--------|---------|
| W | Set of worlds |
| R | Accessibility relation |
| w ⦚ φ | World w satisfies formula φ |
| □φ | Necessarily φ (in all accessible worlds) |
| ◇φ | Possibly φ (in some accessible world) |
| O(φ) | Obligatory that φ |
| P(φ) | Permitted that φ |
| F(φ) | Forbidden that φ |

## ASP Notation

| Syntax | Meaning |
|--------|---------|
| `p(X) :- q(X).` | p(X) holds if q(X) holds |
| `not p(X)` | Negation as failure |
| `:- p(X), q(X).` | Integrity constraint (cannot both hold) |
| `#show p/1.` | Include p/1 in output |
```

**Step 4: Verify files**

```bash
ls -la docs/overview/
```

**Step 5: Commit**

```bash
git add docs/overview/quick-start.md docs/overview/scientific-contributions.md docs/overview/glossary.md
git commit -m "docs(overview): add quick-start, scientific contributions, glossary

- Quick start with CLI and Python examples
- 8 scientific contributions with formal references
- Comprehensive glossary of halachic and technical terms"
```

---

## Phase 3: Architecture Documents

### Task 5: Migrate and Update Architecture README and system-overview.md

**Files:**
- Modify: `docs/architecture/README.md`
- Modify: `docs/architecture/system-overview.md`

**Step 1: Update docs/architecture/README.md**

Replace all "HSRS" with "Mistaber" and update structure:

```markdown
---
title: Architecture Documentation
project: Mistaber
category: architecture
version: 0.2.0
last_updated: 2026-01-19
---

# Mistaber Architecture Documentation

Technical documentation for developers working with or extending Mistaber.

## Documents

| Document | Description |
|----------|-------------|
| [System Overview](./system-overview.md) | High-level architecture and design principles |
| [Compiler Pipeline](./compiler-pipeline.md) | Parser, normalizer, type checker, emitter |
| [Engine Internals](./engine-internals.md) | Reasoning engine implementation |
| [Kripke Implementation](./kripke-implementation.md) | Multi-world semantics in code |
| [Data Flows](./data-flows.md) | How data moves through the system |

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
4. **Canonical Documentation**: Docs are source of truth, code implements spec
5. **Hierarchical Reasoning**: Context, madrega, strength ordering

## Related Documentation

- [Formal Foundations](../formal/README.md) - Theoretical basis
- [Reference](../reference/README.md) - API and language specs
- [Guides](../guides/README.md) - Tutorials and examples
```

**Step 2: Update docs/architecture/system-overview.md**

Add YAML header and replace HSRS → Mistaber throughout. Keep technical content but update framing.

Run:
```bash
sed -i 's/HSRS/Mistaber/g' docs/architecture/system-overview.md
sed -i 's/hsrs/mistaber/g' docs/architecture/system-overview.md
```

Then add header at top of file:
```markdown
---
title: System Overview
project: Mistaber
category: architecture
version: 0.2.0
last_updated: 2026-01-19
---
```

**Step 3: Verify changes**

```bash
grep -c "HSRS" docs/architecture/system-overview.md  # Should be 0
grep -c "Mistaber" docs/architecture/system-overview.md  # Should be > 0
```

**Step 4: Commit**

```bash
git add docs/architecture/README.md docs/architecture/system-overview.md
git commit -m "docs(architecture): update README and system-overview for Mistaber

- Replace HSRS with Mistaber throughout
- Add YAML metadata headers
- Update document index"
```

---

### Task 6: Create engine-internals.md and kripke-implementation.md

**Files:**
- Create: `docs/architecture/engine-internals.md`
- Create: `docs/architecture/kripke-implementation.md`

**Step 1: Create docs/architecture/engine-internals.md**

```markdown
---
title: Engine Internals
project: Mistaber
category: architecture
version: 0.2.0
last_updated: 2026-01-19
---

# Engine Internals

This document describes the internal architecture of the Mistaber reasoning engine.

## Overview

The engine is the core component that:
1. Loads ontology and world definitions
2. Accepts queries with facts
3. Invokes the Clingo ASP solver
4. Processes results into structured output
5. Generates explanations via XClingo

## Class Structure

```
Engine
├── __init__(config: EngineConfig)
├── query(goal, world, facts) → QueryResult
├── compare(worlds, goal) → CompareResult
├── analyze(world) → List[Atom]
├── explain(goal, world) → DerivationTree
├── ask(question, policy) → AskResult
├── configure(**kwargs) → None
│
├── _solver: clingo.Control
├── _config: EngineConfig
├── _explainer: XclingoExplainer
├── _completeness: CompletenessChecker
└── _machloket: MachloketDetector
```

## Initialization

```python
def __init__(self, config: EngineConfig = None):
    self._config = config or EngineConfig()
    self._solver = clingo.Control()

    # Load base ontology
    self._load_ontology()

    # Load worlds
    self._load_worlds()

    # Initialize subsystems
    self._explainer = XclingoExplainer(self._solver)
    self._completeness = CompletenessChecker(self._solver)
    self._machloket = MachloketDetector(self._solver)
```

## Query Processing

```
Input: goal, world, facts
           │
           ▼
┌─────────────────────────┐
│ 1. Parse goal string    │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│ 2. Completeness check   │──→ Missing facts? → Return questions
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│ 3. Ground with facts    │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│ 4. Activate world       │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│ 5. Solve (clingo)       │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│ 6. Extract results      │
└───────────┬─────────────┘
            │
            ▼
Output: QueryResult
```

## World Activation

The engine activates a specific world for each query:

```python
def _activate_world(self, world: str):
    # Assert world selection
    self._solver.assign_external(
        clingo.Function("active_world", [clingo.String(world)]),
        True
    )

    # Propagate inheritance
    # (handled by ASP rules in priorities.lp)
```

## Result Extraction

```python
def _extract_results(self, model, goal) -> QueryResult:
    atoms = [str(a) for a in model.symbols(shown=True)]

    # Check for goal in atoms
    if self._matches_goal(atoms, goal):
        status = "SATISFIED"
        # Extract madrega, sources, etc.
    else:
        status = "NOT_SATISFIED"

    return QueryResult(
        status=status,
        atoms=atoms,
        madrega=madrega,
        sources=sources
    )
```

## Explanation Generation

Uses XClingo for derivation trees:

```python
def explain(self, goal: str, world: str) -> DerivationTree:
    return self._explainer.explain(
        goal=goal,
        world=world,
        program=self._get_program()
    )
```

See [XClingo Integration](#xclingo-integration) for details.

## Configuration

```python
@dataclass
class EngineConfig:
    # World selection
    default_world: str = "base"

    # Interpretation precedence
    interpretation_precedence: List[str] = field(
        default_factory=lambda: ["taz", "shach"]
    )

    # Safek policy
    safek_d_oraita: str = "l_chumra"
    safek_d_rabanan: str = "l_kula"

    # Solver options
    timeout: int = 30
    models: int = 1
```

## Error Handling

```python
class MistaberError(Exception):
    """Base exception for Mistaber"""
    pass

class QueryError(MistaberError):
    """Invalid query"""
    pass

class WorldNotFoundError(MistaberError):
    """Unknown world requested"""
    pass

class IncompleteFactsError(MistaberError):
    """Missing required facts"""
    def __init__(self, missing: List[MissingFact]):
        self.missing = missing
```

## Performance Considerations

- **Multi-shot solving**: Reuse grounded program across queries
- **Incremental grounding**: Add facts without re-grounding base
- **Caching**: Cache world activation state
- **Timeout**: Configurable solver timeout

## Related Documentation

- [Kripke Implementation](./kripke-implementation.md)
- [Data Flows](./data-flows.md)
- [Python API Reference](../reference/python-api-reference.md)
```

**Step 2: Create docs/architecture/kripke-implementation.md**

```markdown
---
title: Kripke Implementation
project: Mistaber
category: architecture
version: 0.2.0
last_updated: 2026-01-19
---

# Kripke Implementation

How Mistaber implements Kripke semantics for multi-world halachic reasoning.

## Theoretical Foundation

Mistaber uses a Kripke frame ⟨W, R⟩ where:
- **W** = Set of possible worlds (halachic authorities)
- **R** = Accessibility relation (inheritance)

See [Modal Logic Foundations](../formal/01-modal-logic-foundations.md) for formal details.

## World Declaration

Each world is declared in ASP:

```prolog
% mistaber/ontology/worlds/mechaber.lp
world(mechaber).
accessible(mechaber, base).
```

### The Seven Worlds

```
Tier 1 (base):     base
                   /  |  \
Tier 2:      mechaber rema  gra
                 |      |     \
Tier 3:    sefardi_yo ashk_mb ashk_ah
```

| World | File | Parents |
|-------|------|---------|
| base | `base.lp` | (none) |
| mechaber | `mechaber.lp` | base |
| rema | `rema.lp` | base |
| gra | `gra.lp` | base |
| ashk_mb | `ashk_mb.lp` | rema |
| ashk_ah | `ashk_ah.lp` | rema, gra |
| sefardi_yo | `sefardi_yo.lp` | mechaber |

## Accessibility Relation

The `accessible/2` predicate encodes R:

```prolog
% Direct accessibility
accessible(mechaber, base).
accessible(rema, base).

% Transitive closure
ancestor(W1, W2) :- accessible(W1, W2).
ancestor(W1, W3) :- accessible(W1, W2), ancestor(W2, W3).
```

### Properties

The relation is:
- **Non-reflexive**: ¬(w R w) — a world doesn't access itself
- **Transitive**: (w₁ R w₂) ∧ (w₂ R w₃) → (w₁ R w₃)
- **Antisymmetric**: (w₁ R w₂) → ¬(w₂ R w₁)

These ensure W forms a DAG (directed acyclic graph).

## Rule Scoping

Rules are scoped to worlds:

```prolog
% Rule declaration
rule(r_bb_beheima_chalav).
scope(r_bb_beheima_chalav, base).
makor(r_bb_beheima_chalav, sa("yd:87:1")).
madrega(r_bb_beheima_chalav, d_oraita).

% Rule is active in a world if:
% 1. Directly scoped to that world, OR
% 2. Scoped to an ancestor and not overridden

active_in_world(R, W) :-
    rule(R), world(W),
    scope(R, W).

active_in_world(R, W) :-
    rule(R), world(W),
    scope(R, W_ancestor),
    ancestor(W, W_ancestor),
    not overridden_in(R, W).
```

## Override Mechanism

Child worlds can override parent rules:

```prolog
% Rema permits fish + dairy (overriding Mechaber's sakana)
rule(r_fish_dairy_rema).
scope(r_fish_dairy_rema, rema).
overrides(r_fish_dairy_rema, r_bb_dag_sakana).

% Override blocks parent rule
overridden_in(R, W) :-
    overrides(R_child, R),
    active_in_world(R_child, W).
```

## Diamond Inheritance

When a world has multiple parents (e.g., ashk_ah inherits from both rema and gra):

```prolog
% ashk_ah has dual inheritance
accessible(ashk_ah, rema).
accessible(ashk_ah, gra).

% Priority resolution for conflicts
priority(gra, rema, ashk_ah).  % GRA wins over plain Rema in ashk_ah
```

### Conflict Detection

```prolog
% Detect unresolved conflicts
conflict(W, Issue) :-
    world(W),
    ancestor(W, W1), ancestor(W, W2), W1 != W2,
    derives(W1, forbidden(Act, F, Ctx)),
    derives(W2, permitted(Act, F, Ctx)),
    issue_for(Act, F, Issue),
    not has_priority(W1, W2, W),
    not has_priority(W2, W1, W).
```

## Interpretation Layer

Commentators (Shach, Taz) operate *within* worlds, not as separate worlds:

```prolog
% Commentator declarations
commentator(shach).
commentator(taz).

% Interpretation types
adds_condition(shach, r_bb_dag_sakana, cooked_together).
removes_condition(taz, r_bb_dag_sakana, sakana).
```

### Precedence

When commentators conflict, precedence determines which applies:

```python
# In EngineConfig
interpretation_precedence = ["taz", "shach"]  # Higher index wins
```

## Query Execution

When querying world W:

1. Activate W: `active_world(W)`
2. Compute active rules via `active_in_world/2`
3. Apply interpretation modifiers
4. Solve for conclusions
5. Extract atoms matching query

```prolog
% World activation
active_world(W) :- query_world(W).

% Conclusions in active world
holds(Conclusion) :-
    active_world(W),
    derives(W, Conclusion).
```

## File Organization

```
mistaber/ontology/worlds/
├── base.lp           # Tier 1: Core Torah prohibitions
├── mechaber.lp       # Tier 2: Shulchan Aruch author
├── rema.lp           # Tier 2: Ashkenazi glosses
├── gra.lp            # Tier 2: Vilna Gaon
├── ashk_mb.lp        # Tier 3: Mishnah Berurah
├── ashk_ah.lp        # Tier 3: Aruch HaShulchan
├── sefardi_yo.lp     # Tier 3: Yalkut Yosef
└── kripke_rules.lp   # Inheritance and activation rules

mistaber/ontology/interpretations/
├── shach.lp          # Sifsei Kohen interpretations
└── taz.lp            # Turei Zahav interpretations
```

## Related Documentation

- [Modal Logic Foundations](../formal/01-modal-logic-foundations.md)
- [Multi-World Semantics](../formal/04-multi-world-semantics.md)
- [Engine Internals](./engine-internals.md)
```

**Step 3: Update remaining architecture docs with HSRS → Mistaber**

```bash
sed -i 's/HSRS/Mistaber/g' docs/architecture/compiler-pipeline.md
sed -i 's/HSRS/Mistaber/g' docs/architecture/data-flows.md
sed -i 's/HSRS/Mistaber/g' docs/architecture/ontology-structure.md
sed -i 's/HSRS/Mistaber/g' docs/architecture/predicate-registry.md
sed -i 's/hsrs/mistaber/g' docs/architecture/compiler-pipeline.md
sed -i 's/hsrs/mistaber/g' docs/architecture/data-flows.md
sed -i 's/hsrs/mistaber/g' docs/architecture/ontology-structure.md
sed -i 's/hsrs/mistaber/g' docs/architecture/predicate-registry.md
```

**Step 4: Remove old phase2-kripke.md (replaced by kripke-implementation.md)**

```bash
git rm docs/architecture/phase2-kripke.md
```

**Step 5: Verify**

```bash
grep -r "HSRS" docs/architecture/ | wc -l  # Should be 0
ls docs/architecture/
```

**Step 6: Commit**

```bash
git add docs/architecture/
git commit -m "docs(architecture): add engine-internals and kripke-implementation

- New engine-internals.md documenting Engine class
- New kripke-implementation.md explaining multi-world semantics
- Renamed HSRS to Mistaber across all architecture docs
- Removed old phase2-kripke.md (superseded)"
```

---

## Phase 4: Reference Documents

### Task 7: Create Reference README and Update Existing Docs

**Files:**
- Create: `docs/reference/README.md`
- Move: `docs/architecture/hll-language-reference.md` → `docs/reference/hll-language-reference.md`
- Move: `docs/architecture/predicate-registry.md` → `docs/reference/predicate-registry.md`

**Step 1: Create docs/reference directory and README**

```bash
mkdir -p docs/reference
```

```markdown
---
title: Reference Documentation
project: Mistaber
category: reference
version: 0.2.0
last_updated: 2026-01-19
---

# Mistaber Reference Documentation

Canonical specifications for the Mistaber system. These documents are the **source of truth** — implementation must conform to these specifications.

## Documents

| Document | Description |
|----------|-------------|
| [HLL Language Reference](./hll-language-reference.md) | Complete HLL syntax and semantics |
| [Predicate Registry](./predicate-registry.md) | All 73 predicates with signatures |
| [ASP Rules Reference](./asp-rules-reference.md) | ASP rule patterns and conventions |
| [Python API Reference](./python-api-reference.md) | Engine class and data structures |
| [CLI Reference](./cli-reference.md) | Command-line interface |

## Canonical Source Principle

These reference documents define correct behavior. If code behaves differently from the specification, the **code is wrong**.

This principle ensures:
- Formal definitions precede implementation
- Changes to semantics require documentation update first
- Academic citations can reference specific versions

## Document Conventions

Each reference document includes:
- Complete formal specification
- Examples for every construct
- Edge cases and error conditions
- Cross-references to formal foundations

## Version Tracking

Reference documents are versioned with the project. Breaking changes require:
1. Documentation update
2. CHANGELOG entry under "Formal Specification Changes"
3. Migration guide if applicable
```

**Step 2: Move and update HLL language reference**

```bash
mv docs/architecture/hll-language-reference.md docs/reference/hll-language-reference.md
sed -i 's/HSRS/Mistaber/g' docs/reference/hll-language-reference.md
```

Add YAML header to top of file.

**Step 3: Move and update predicate registry**

```bash
mv docs/architecture/predicate-registry.md docs/reference/predicate-registry.md
sed -i 's/HSRS/Mistaber/g' docs/reference/predicate-registry.md
```

Add YAML header.

**Step 4: Update architecture README to reflect moved files**

Update `docs/architecture/README.md` document index to remove moved files and link to reference/.

**Step 5: Commit**

```bash
git add docs/reference/ docs/architecture/
git commit -m "docs(reference): create reference section, migrate language docs

- New docs/reference/ for canonical specifications
- Moved hll-language-reference.md from architecture
- Moved predicate-registry.md from architecture
- Updated cross-references"
```

---

### Task 8: Create New Reference Documents

**Files:**
- Create: `docs/reference/asp-rules-reference.md`
- Create: `docs/reference/python-api-reference.md`
- Create: `docs/reference/cli-reference.md`

**Step 1: Create docs/reference/asp-rules-reference.md**

```markdown
---
title: ASP Rules Reference
project: Mistaber
category: reference
version: 0.2.0
last_updated: 2026-01-19
---

# ASP Rules Reference

Reference for Answer Set Programming patterns used in Mistaber.

## Rule Categories

### 1. World Structure Rules

```prolog
% World declaration
world(W).

% Accessibility (inheritance)
accessible(W_child, W_parent).

% Transitive closure
ancestor(W1, W2) :- accessible(W1, W2).
ancestor(W1, W3) :- accessible(W1, W2), ancestor(W2, W3).

% DAG constraint (no cycles)
:- ancestor(W, W).
```

### 2. Rule Activation

```prolog
% Rule metadata
rule(R).
scope(R, W).
makor(R, Source).
madrega(R, Level).

% Active in world
active_in_world(R, W) :- rule(R), world(W), scope(R, W).
active_in_world(R, W) :-
    rule(R), world(W),
    scope(R, W_ancestor),
    ancestor(W, W_ancestor),
    not overridden_in(R, W).

% Override
overridden_in(R, W) :- overrides(R_new, R), active_in_world(R_new, W).
```

### 3. Normative Conclusions

```prolog
% Forbidden
forbidden(W, Action, Food, Context) :-
    active_in_world(R, W),
    rule_concludes(R, forbidden(Action, Food, Context)),
    rule_conditions_met(R, Action, Food, Context).

% Permitted (default if not forbidden)
permitted(W, Action, Food, Context) :-
    world(W),
    not forbidden(W, Action, Food, Context),
    not safek(W, Action, Food, Context).
```

### 4. Safek (Uncertainty)

```prolog
% Unknown fact marker
unknown(Pred, Args) :- requires(Query, Pred, Args), not known(Pred, Args).

% Safek propagation
safek(W, Action, Food, Context) :-
    unknown(food_type, Food),
    potentially_forbidden(W, Action, Food, Context).

% Resolution by policy
resolved_permitted(W, Act, F, Ctx) :-
    safek(W, Act, F, Ctx),
    safek_policy(W, d_rabanan, l_kula),
    safek_level(W, Act, F, Ctx, d_rabanan).
```

### 5. Interpretation Layer

```prolog
% Commentator declarations
commentator(C).
interprets(C, R).

% Modification types
adds_condition(C, R, Condition).
removes_condition(C, R, Condition).
narrows_scope(C, R, Restriction).
expands_scope(C, R, Expansion).

% Apply modifications
effective_conditions(R, W, Conditions) :-
    base_conditions(R, BaseConditions),
    added_conditions(R, W, Added),
    removed_conditions(R, W, Removed),
    Conditions = (BaseConditions + Added) - Removed.
```

### 6. Integrity Constraints

```prolog
% Disjointness
:- food_type(F, basar), food_type(F, chalav).
:- food_type(F, basar), food_type(F, parve).
:- food_type(F, chalav), food_type(F, parve).

% Completeness
:- food(F), not food_type(F, _), not classification_unknown(F).

% Source requirement
:- rule(R), not makor(R, _).
```

## Naming Conventions

| Pattern | Example | Usage |
|---------|---------|-------|
| `r_<topic>_<detail>` | `r_bb_beheima_chalav` | Rule identifiers |
| `<predicate>/N` | `forbidden/4` | Predicate with arity |
| `<world>` | `mechaber`, `rema` | World names (lowercase) |

## Show Directives

```prolog
#show forbidden/4.
#show permitted/4.
#show safek/4.
#show active_in_world/2.
#show machloket/3.
```

## Related Documentation

- [HLL Language Reference](./hll-language-reference.md)
- [Predicate Registry](./predicate-registry.md)
- [Kripke Implementation](../architecture/kripke-implementation.md)
```

**Step 2: Create docs/reference/python-api-reference.md**

```markdown
---
title: Python API Reference
project: Mistaber
category: reference
version: 0.2.0
last_updated: 2026-01-19
---

# Python API Reference

Complete reference for the Mistaber Python API.

## Installation

```bash
pip install mistaber
```

## Quick Start

```python
from mistaber import Engine, EngineConfig

engine = Engine()
result = engine.query(
    goal="forbidden(achiila, m1, ctx_normal)",
    world="rema",
    facts=["mixture(m1)", "contains(m1, chicken)", "contains(m1, butter)"]
)
```

---

## Engine Class

### Constructor

```python
Engine(config: EngineConfig = None)
```

Creates a new Mistaber reasoning engine.

**Parameters:**
- `config` (EngineConfig, optional): Configuration options. Uses defaults if not provided.

**Example:**
```python
from mistaber import Engine, EngineConfig

# Default configuration
engine = Engine()

# Custom configuration
config = EngineConfig(
    default_world="rema",
    interpretation_precedence=["shach", "taz"]
)
engine = Engine(config)
```

---

### query()

```python
Engine.query(
    goal: str,
    world: str = None,
    facts: List[str] = None
) -> QueryResult
```

Query the engine for a specific goal.

**Parameters:**
- `goal` (str): The query goal in ASP syntax (e.g., `"forbidden(achiila, m1, ctx_normal)"`)
- `world` (str, optional): World to query. Uses `default_world` if not provided.
- `facts` (List[str], optional): Additional facts for this query.

**Returns:** `QueryResult`

**Raises:**
- `QueryError`: Invalid query syntax
- `WorldNotFoundError`: Unknown world
- `IncompleteFactsError`: Missing required facts (contains `.missing` list)

**Example:**
```python
result = engine.query(
    goal="forbidden(achiila, M, ctx_normal)",
    world="base",
    facts=[
        "mixture(m1)",
        "contains(m1, beef)",
        "contains(m1, milk)",
        "food_type(beef, beheima)",
        "food_type(milk, chalav)"
    ]
)

if result.status == "SATISFIED":
    print(f"Forbidden at level: {result.madrega}")
```

---

### compare()

```python
Engine.compare(
    worlds: List[str],
    goal: str,
    facts: List[str] = None
) -> CompareResult
```

Compare how different worlds rule on the same query.

**Parameters:**
- `worlds` (List[str]): Worlds to compare
- `goal` (str): Query goal
- `facts` (List[str], optional): Facts for the query

**Returns:** `CompareResult`

**Example:**
```python
result = engine.compare(
    worlds=["mechaber", "rema"],
    goal="forbidden(achiila, m1, ctx_normal)",
    facts=["mixture(m1)", "contains(m1, fish)", "contains(m1, cheese)"]
)

for world, ruling in result.rulings.items():
    print(f"{world}: {ruling.status}")

if result.has_machloket:
    print(f"Dispute on: {result.machloket.issue}")
```

---

### analyze()

```python
Engine.analyze(world: str) -> List[Atom]
```

Get all atoms (facts and derived conclusions) active in a world.

**Parameters:**
- `world` (str): World to analyze

**Returns:** List of `Atom` objects

**Example:**
```python
atoms = engine.analyze("rema")
rules = [a for a in atoms if a.predicate == "active_in_world"]
print(f"Active rules in Rema: {len(rules)}")
```

---

### explain()

```python
Engine.explain(
    goal: str,
    world: str,
    facts: List[str] = None
) -> DerivationTree
```

Get a complete derivation tree for how a conclusion was reached.

**Parameters:**
- `goal` (str): The conclusion to explain
- `world` (str): World context
- `facts` (List[str], optional): Additional facts

**Returns:** `DerivationTree`

**Example:**
```python
tree = engine.explain(
    goal="forbidden(achiila, m1, ctx_normal)",
    world="base",
    facts=[...]
)

print(tree.to_text())  # Human-readable tree
print(tree.to_dict())  # JSON-serializable dict
```

---

### ask()

```python
Engine.ask(
    question: str,
    policy: str = None
) -> AskResult
```

Natural language-style query interface.

**Parameters:**
- `question` (str): Question in semi-natural format
- `policy` (str, optional): Policy identifier

**Returns:** `AskResult`

**Example:**
```python
result = engine.ask(
    question="Can I eat this chicken-cheese mixture?",
    policy="ashkenazi_standard"
)
```

---

### configure()

```python
Engine.configure(**kwargs) -> None
```

Update engine configuration at runtime.

**Parameters:**
- `**kwargs`: Configuration options to update

**Example:**
```python
engine.configure(
    default_world="ashk_mb",
    interpretation_precedence=["taz", "shach"]
)
```

---

## Data Classes

### EngineConfig

```python
@dataclass
class EngineConfig:
    default_world: str = "base"
    interpretation_precedence: List[str] = field(
        default_factory=lambda: ["taz", "shach"]
    )
    safek_d_oraita: str = "l_chumra"
    safek_d_rabanan: str = "l_kula"
    timeout: int = 30
    models: int = 1
```

### QueryResult

```python
@dataclass
class QueryResult:
    status: str          # "SATISFIED", "NOT_SATISFIED", "UNKNOWN"
    goal: str            # Original query
    world: str           # World queried
    atoms: List[Atom]    # All derived atoms
    madrega: str         # Normative level (if applicable)
    sources: List[str]   # Source citations
    derivation: DerivationTree  # Proof tree (if requested)
```

### DerivationNode

```python
@dataclass
class DerivationNode:
    atom: str                      # The derived atom
    rule: str                      # Rule that derived it
    children: List[DerivationNode] # Supporting derivations
    sources: List[str]             # Makor citations

    def to_text(self, indent: int = 0) -> str: ...
    def to_dict(self) -> dict: ...
```

### MissingFact

```python
@dataclass
class MissingFact:
    predicate: str       # e.g., "food_type"
    args: List[str]      # e.g., ["item_1", "?"]
    question: str        # Human-readable question
    options: List[str]   # Possible values (if known)
```

---

## Exceptions

```python
class MistaberError(Exception):
    """Base exception"""
    pass

class QueryError(MistaberError):
    """Invalid query syntax"""
    pass

class WorldNotFoundError(MistaberError):
    """Unknown world"""
    pass

class IncompleteFactsError(MistaberError):
    """Missing required facts"""
    missing: List[MissingFact]
```

---

## Related Documentation

- [CLI Reference](./cli-reference.md)
- [Engine Internals](../architecture/engine-internals.md)
- [Quick Start](../overview/quick-start.md)
```

**Step 3: Create docs/reference/cli-reference.md**

```markdown
---
title: CLI Reference
project: Mistaber
category: reference
version: 0.2.0
last_updated: 2026-01-19
---

# CLI Reference

Command-line interface for Mistaber.

## Installation

```bash
pip install mistaber
```

## Global Options

```
mistaber [OPTIONS] COMMAND [ARGS]

Options:
  --version      Show version and exit
  --config FILE  Configuration file path
  --verbose      Enable verbose output
  --format TEXT  Output format: text, json, table (default: text)
  --help         Show help message
```

---

## Commands

### query

Query for a halachic ruling.

```bash
mistaber query GOAL [OPTIONS]
```

**Arguments:**
- `GOAL`: Query goal in ASP syntax

**Options:**
- `--world, -w TEXT`: World to query (default: base)
- `--facts, -f TEXT`: Facts as string or @filename
- `--explain`: Include derivation tree

**Examples:**

```bash
# Basic query
mistaber query "forbidden(achiila, m1, ctx_normal)" --world base

# With inline facts
mistaber query "forbidden(achiila, m1, ctx_normal)" \
  --world rema \
  --facts "mixture(m1). contains(m1, chicken). contains(m1, butter)."

# With facts file
mistaber query "forbidden(achiila, m1, ctx_normal)" \
  --world rema \
  --facts @scenario.lp

# With explanation
mistaber query "forbidden(achiila, m1, ctx_normal)" \
  --world base \
  --facts @scenario.lp \
  --explain
```

**Output (text):**
```
World: base
Query: forbidden(achiila, m1, ctx_normal)

RESULT: SATISFIED

Status: FORBIDDEN
Madrega: d_oraita

Sources:
- Shulchan Aruch YD 87:1
- Chulin 115b
```

**Output (json):**
```json
{
  "world": "base",
  "query": "forbidden(achiila, m1, ctx_normal)",
  "status": "SATISFIED",
  "madrega": "d_oraita",
  "sources": ["SA YD 87:1", "Chulin 115b"]
}
```

---

### compare

Compare rulings across worlds.

```bash
mistaber compare WORLD1 WORLD2 [WORLD3...] [OPTIONS]
```

**Arguments:**
- `WORLD1, WORLD2, ...`: Worlds to compare

**Options:**
- `--goal, -g TEXT`: Query goal (required)
- `--facts, -f TEXT`: Facts as string or @filename

**Example:**

```bash
mistaber compare mechaber rema \
  --goal "forbidden(achiila, m1, ctx_normal)" \
  --facts "mixture(m1). contains(m1, fish). contains(m1, cheese)."
```

**Output:**
```
COMPARISON: forbidden(achiila, m1, ctx_normal)

mechaber: FORBIDDEN (sakana)
  Source: SA YD 87:3

rema: PERMITTED
  Source: Rema on SA YD 87:3

MACHLOKET DETECTED
Issue: fish_dairy_sakana
Type: Existence of health danger
```

---

### analyze

Analyze a world's active rules and facts.

```bash
mistaber analyze WORLD [OPTIONS]
```

**Arguments:**
- `WORLD`: World to analyze

**Options:**
- `--rules`: Show only active rules
- `--facts`: Show only facts
- `--filter TEXT`: Filter by predicate

**Example:**

```bash
mistaber analyze rema --rules
```

**Output:**
```
WORLD: rema
Inherits from: base

ACTIVE RULES (47):
- r_bb_beheima_chalav (d_oraita) [SA YD 87:1]
- r_bb_of_chalav (d_rabanan) [SA YD 87:3]
- r_fish_dairy_permitted [Rema YD 87:3]
...
```

---

### explain

Get detailed derivation for a conclusion.

```bash
mistaber explain GOAL [OPTIONS]
```

**Arguments:**
- `GOAL`: Conclusion to explain

**Options:**
- `--world, -w TEXT`: World context (required)
- `--facts, -f TEXT`: Facts
- `--depth INT`: Maximum tree depth (default: unlimited)

**Example:**

```bash
mistaber explain "forbidden(achiila, m1, ctx_normal)" \
  --world base \
  --facts @scenario.lp
```

**Output:**
```
DERIVATION TREE

forbidden(achiila, m1, ctx_normal)
├── mixture(m1) [FACT]
├── contains(m1, beef) [FACT]
├── contains(m1, milk) [FACT]
├── food_type(beef, beheima) [FACT]
├── food_type(milk, chalav) [FACT]
└── RULE: r_bb_beheima_chalav
    ├── scope: base
    ├── madrega: d_oraita
    └── makor: SA YD 87:1, Chulin 115b
```

---

### machloket

Find disputes between worlds.

```bash
mistaber machloket [OPTIONS]
```

**Options:**
- `--worlds, -w TEXT`: Comma-separated worlds (default: all)
- `--issue TEXT`: Filter by issue

**Example:**

```bash
mistaber machloket --worlds mechaber,rema,gra
```

**Output:**
```
MACHLOKET ANALYSIS

1. fish_dairy_sakana
   mechaber: forbidden (sakana)
   rema: permitted
   gra: permitted

2. waiting_time_hours
   mechaber: 6 hours
   rema: 6 hours (some say 1)
   gra: 6 hours
...
```

---

## Configuration File

Create `~/.mistaber.yaml` or specify with `--config`:

```yaml
default_world: rema
interpretation_precedence:
  - taz
  - shach
safek_policy:
  d_oraita: l_chumra
  d_rabanan: l_kula
output:
  format: text
  color: true
```

---

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Query error |
| 2 | World not found |
| 3 | Incomplete facts |
| 4 | Configuration error |

---

## Related Documentation

- [Python API Reference](./python-api-reference.md)
- [Quick Start](../overview/quick-start.md)
```

**Step 4: Commit**

```bash
git add docs/reference/
git commit -m "docs(reference): add ASP rules, Python API, and CLI reference

- asp-rules-reference.md: ASP patterns and conventions
- python-api-reference.md: Complete Engine API documentation
- cli-reference.md: All CLI commands with examples"
```

---

## Phase 5: Formal Documents

**Note**: The formal documents are substantial academic content. Each task creates one document with full mathematical rigor.

### Task 9: Create Formal README and Modal Logic Foundations

**Files:**
- Create: `docs/formal/README.md`
- Create: `docs/formal/01-modal-logic-foundations.md`

**Step 1: Create docs/formal/README.md**

```markdown
---
title: Formal Foundations
project: Mistaber
category: formal
version: 0.2.0
last_updated: 2026-01-19
---

# Formal Foundations

Academic documentation of Mistaber's theoretical basis.

## Reading Guide

These documents assume familiarity with:
- First-order logic
- Basic set theory
- Propositional modal logic (helpful but not required)

### Recommended Reading Order

1. **[Modal Logic Foundations](./01-modal-logic-foundations.md)** - Kripke semantics basics
2. **[Deontic Logic for Halacha](./02-deontic-logic-halacha.md)** - Normative reasoning
3. **[Upper Ontology Specification](./03-upper-ontology-specification.md)** - Sort system
4. **[Multi-World Semantics](./04-multi-world-semantics.md)** - Inheritance and override
5. **[Safek Calculus](./05-safek-calculus.md)** - Uncertainty handling
6. **[Source Chain Formalization](./06-source-chain-formalization.md)** - Provenance model
7. **[BFO/DOLCE Mappings](./appendix-bfo-dolce-mappings.md)** - Standard ontology alignment

## Document Structure

Each formal document follows academic paper structure:

1. **Abstract** - Summary of content
2. **Introduction** - Motivation and scope
3. **Preliminaries** - Required background
4. **Main Content** - Definitions, theorems, proofs
5. **Implementation Notes** - Mapping to Mistaber code
6. **References** - Academic citations

## Notation Conventions

| Symbol | Meaning |
|--------|---------|
| W | Set of possible worlds |
| R | Accessibility relation |
| w ⦚ φ | World w satisfies φ |
| □φ | Necessarily φ |
| ◇φ | Possibly φ |
| O(φ) | Obligatory φ |
| P(φ) | Permitted φ |
| F(φ) | Forbidden φ |

## Scientific Contributions

These documents formalize Mistaber's eight contributions:

| Contribution | Primary Document |
|--------------|------------------|
| Kripke semantics | 01-modal-logic-foundations |
| Deontic extensions | 02-deontic-logic-halacha |
| Upper ontology | 03-upper-ontology-specification |
| Multi-world inheritance | 04-multi-world-semantics |
| ASP encoding | (in architecture docs) |
| Safek calculus | 05-safek-calculus |
| Provenance model | 06-source-chain-formalization |
| Interpretation layer | 04-multi-world-semantics |

## Citation

```bibtex
@software{mistaber2026,
  title = {Mistaber: A Formal Symbolic Reasoning System for Computational Halacha},
  year = {2026}
}
```
```

**Step 2: Create docs/formal/01-modal-logic-foundations.md**

This is a substantial academic document. Create with proper LaTeX-style mathematical notation.

```markdown
---
title: Modal Logic Foundations
project: Mistaber
category: formal
version: 0.2.0
last_updated: 2026-01-19
contribution: "1. Kripke Semantics for Halacha"
---

# Modal Logic Foundations

## Abstract

This document presents the modal logic foundations underlying Mistaber's multi-world semantics. We introduce Kripke frames, define the accessibility relation for halachic authority inheritance, and prove key properties of the resulting structure. This formalization enables rigorous reasoning about how different poskim (halachic decisors) relate to each other and how rulings propagate through authority chains.

## 1. Introduction

Halachic reasoning involves multiple authorities who may agree or disagree on specific rulings. The Mechaber (R' Yosef Karo) and Rema (R' Moshe Isserles) represent Sefardi and Ashkenazi traditions respectively, while later authorities like the Mishnah Berurah synthesize and adjudicate between earlier positions.

This structure naturally maps to **possible world semantics**: each authority represents a "possible world" where certain propositions (rulings) hold. The relationships between authorities—who follows whom, who overrides whom—define an accessibility relation.

### 1.1 Contribution

Mistaber provides the first application of Kripke semantics to model multi-posek variation in computational halacha. This enables:

1. Formal representation of authority relationships
2. Precise characterization of disputes (machloket)
3. Automatic propagation of rulings through inheritance
4. Detection of conflicts requiring resolution

## 2. Preliminaries

### 2.1 Propositional Modal Logic

A **modal logic** extends propositional logic with operators for necessity (□) and possibility (◇).

**Syntax**: Given propositional variables P = {p, q, r, ...}, modal formulas are:
- φ ::= p | ¬φ | φ ∧ ψ | φ ∨ ψ | φ → ψ | □φ | ◇φ

**Intuitive Reading**:
- □φ: "necessarily φ" (φ holds in all accessible worlds)
- ◇φ: "possibly φ" (φ holds in some accessible world)

### 2.2 Kripke Semantics

**Definition 2.1 (Kripke Frame)**. A Kripke frame is a pair F = ⟨W, R⟩ where:
- W is a non-empty set of **possible worlds**
- R ⊆ W × W is the **accessibility relation**

**Definition 2.2 (Kripke Model)**. A Kripke model is a triple M = ⟨W, R, V⟩ where:
- ⟨W, R⟩ is a Kripke frame
- V: P → 𝒫(W) is a valuation assigning each proposition to the set of worlds where it holds

**Definition 2.3 (Satisfaction)**. Truth at a world w in model M:
- M, w ⊨ p iff w ∈ V(p)
- M, w ⊨ ¬φ iff M, w ⊭ φ
- M, w ⊨ φ ∧ ψ iff M, w ⊨ φ and M, w ⊨ ψ
- M, w ⊨ □φ iff for all w' such that wRw', M, w' ⊨ φ
- M, w ⊨ ◇φ iff there exists w' such that wRw' and M, w' ⊨ φ

## 3. Halachic Kripke Frames

### 3.1 World Definition

**Definition 3.1 (Halachic World)**. A halachic world w ∈ W represents the complete set of rulings according to a specific authority or tradition.

In Mistaber, W = {base, mechaber, rema, gra, ashk_mb, ashk_ah, sefardi_yo}.

### 3.2 Accessibility as Inheritance

**Definition 3.2 (Halachic Accessibility)**. For worlds w₁, w₂ ∈ W:

w₁ R w₂ iff w₁ **inherits from** w₂

Intuition: If w₁ R w₂, then w₁ accepts all rulings of w₂ unless explicitly overridden.

### 3.3 Frame Properties

**Theorem 3.1**. The Mistaber accessibility relation R is:
1. **Irreflexive**: ¬(w R w) for all w ∈ W
2. **Transitive**: (w₁ R w₂) ∧ (w₂ R w₃) → (w₁ R w₃)
3. **Antisymmetric**: (w₁ R w₂) → ¬(w₂ R w₁)

**Proof**:

(1) Irreflexivity: A world cannot inherit from itself. This is enforced by the DAG constraint.

(2) Transitivity: If w₁ inherits from w₂ and w₂ inherits from w₃, then w₁ inherits (transitively) from w₃. In ASP:
```
ancestor(W1, W3) :- accessible(W1, W2), ancestor(W2, W3).
```

(3) Antisymmetry: Follows from acyclicity. If w₁ R w₂ and w₂ R w₁, we would have a cycle, contradicting the DAG structure. ∎

**Corollary 3.2**. ⟨W, R⟩ forms a directed acyclic graph (DAG).

### 3.4 The Mistaber Frame

```
                    base
                   /  |  \
            mechaber rema  gra
                |      \    \
           sefardi_yo  ashk_mb  ashk_ah
```

Formally:
- R = {(mechaber, base), (rema, base), (gra, base),
       (sefardi_yo, mechaber), (ashk_mb, rema),
       (ashk_ah, rema), (ashk_ah, gra)}

Note: ashk_ah has two parents (rema and gra), creating diamond inheritance.

## 4. Ruling Propagation

### 4.1 Inherited Rulings

**Definition 4.1 (Holds in World)**. A ruling φ holds in world w, written holds(w, φ), iff:
1. φ is explicitly asserted in w, OR
2. φ holds in some w' where w R w', and φ is not overridden in w

**Definition 4.2 (Override)**. World w overrides ruling φ from ancestor w' iff w explicitly asserts ¬φ or an incompatible ruling.

### 4.2 Formal Semantics

Let Γ(w) be the set of explicit rulings in world w.
Let Override(w) be the set of rulings overridden in w.

**holds(w, φ)** iff:
- φ ∈ Γ(w), OR
- ∃w' : w R⁺ w' ∧ φ ∈ Γ(w') ∧ φ ∉ Override(w)

Where R⁺ is the transitive closure of R.

### 4.3 ASP Encoding

```prolog
% Direct assertion
holds(W, Phi) :- world(W), asserts(W, Phi).

% Inherited (transitive)
holds(W, Phi) :-
    world(W), ancestor(W, W_anc),
    asserts(W_anc, Phi),
    not overrides(W, Phi).
```

## 5. Machloket (Dispute) Detection

### 5.1 Definition

**Definition 5.1 (Machloket)**. Worlds w₁ and w₂ are in machloket on issue I iff:
- holds(w₁, forbidden(I)) ∧ holds(w₂, permitted(I)), OR
- holds(w₁, permitted(I)) ∧ holds(w₂, forbidden(I))

### 5.2 Formal Characterization

```prolog
machloket(I, W1, W2) :-
    world(W1), world(W2), W1 @< W2,
    holds(W1, forbidden(I)),
    holds(W2, permitted(I)).
```

## 6. Diamond Inheritance

### 6.1 The Problem

When a world has multiple parents that disagree:

```
        base
       /    \
    rema    gra
       \    /
       ashk_ah
```

If rema and gra disagree on ruling φ, what does ashk_ah hold?

### 6.2 Priority Resolution

**Definition 6.1 (Priority)**. priority(w₁, w₂, w) indicates that in world w, inheritance from w₁ takes precedence over w₂.

```prolog
priority(gra, rema, ashk_ah).  % GRA wins in ashk_ah
```

### 6.3 Conflict Detection

Unresolved conflicts are flagged:

```prolog
conflict(W, Phi) :-
    world(W),
    ancestor(W, W1), ancestor(W, W2), W1 != W2,
    holds(W1, Phi), holds(W2, neg(Phi)),
    not priority(W1, W2, W),
    not priority(W2, W1, W).
```

## 7. Implementation Notes

### 7.1 ASP Realization

The Kripke frame is implemented in:
- `mistaber/ontology/worlds/*.lp` - World declarations
- `mistaber/engine/priorities.lp` - Inheritance rules

### 7.2 Query Processing

When querying world w:
1. Compute transitive closure of R from w
2. Collect all inherited rulings
3. Apply overrides
4. Return final ruling set

## 8. Related Work

### 8.1 Modal Logic

- Kripke, S. (1963). "Semantical Considerations on Modal Logic"
- Hughes, G.E. & Cresswell, M.J. (1996). "A New Introduction to Modal Logic"

### 8.2 Computational Law

- Bench-Capon, T. (1997). "Argument in Artificial Intelligence and Law"
- Governatori, G. (2005). "Representing Business Contracts in RuleML"

## References

[1] Kripke, S. (1963). "Semantical Considerations on Modal Logic." *Acta Philosophica Fennica*, 16:83-94.

[2] Hughes, G.E. & Cresswell, M.J. (1996). *A New Introduction to Modal Logic*. Routledge.

[3] Blackburn, P., de Rijke, M., & Venema, Y. (2001). *Modal Logic*. Cambridge University Press.
```

**Step 3: Commit**

```bash
git add docs/formal/README.md docs/formal/01-modal-logic-foundations.md
git commit -m "docs(formal): add README and modal logic foundations

- Formal reading guide with notation conventions
- 01-modal-logic-foundations.md: Kripke semantics for halacha
- Includes proofs of frame properties (irreflexive, transitive, antisymmetric)
- Formalizes machloket detection and diamond inheritance"
```

---

### Tasks 10-15: Remaining Formal Documents

**Due to length constraints, I'll provide abbreviated specifications for the remaining formal documents. Each follows the same rigorous structure as 01-modal-logic-foundations.md.**

### Task 10: Deontic Logic for Halacha
- **File**: `docs/formal/02-deontic-logic-halacha.md`
- **Content**: Standard Deontic Logic (SDL), limitations for halacha, madrega-annotated operators, lechatchila/bediavad distinction
- **Key formalization**: O_m(φ) = obligation at madrega level m

### Task 11: Upper Ontology Specification
- **File**: `docs/formal/03-upper-ontology-specification.md`
- **Content**: Sort hierarchy, TBox axioms, disjointness constraints, domain/range restrictions
- **Key formalization**: 29 sorts across physical and normative domains

### Task 12: Multi-World Semantics
- **File**: `docs/formal/04-multi-world-semantics.md`
- **Content**: DAG formalization, override semantics, interpretation layer, precedence resolution
- **Key formalization**: Proof of confluence for override application

### Task 13: Safek Calculus
- **File**: `docs/formal/05-safek-calculus.md`
- **Content**: Uncertainty propagation operator ⊗, resolution policies π, sfek sfeika
- **Key formalization**: Safek decision procedure with soundness proof

### Task 14: Source Chain Formalization
- **File**: `docs/formal/06-source-chain-formalization.md`
- **Content**: Provenance graph G, authority ordering ≤, citation semantics ⟦·⟧
- **Key formalization**: Makor chain completeness requirement

### Task 15: BFO/DOLCE Mappings Appendix
- **File**: `docs/formal/appendix-bfo-dolce-mappings.md`
- **Content**: Mapping tables to BFO and DOLCE, gaps analysis, interoperability notes
- **Key content**: Shows how Mistaber sorts align with standard ontology categories

**Each task follows the same commit pattern.**

---

## Phase 6: Guide Documents

### Task 16: Create Guides README and First Three Tutorials

**Files:**
- Create: `docs/guides/README.md`
- Create: `docs/guides/tutorials/01-installation.md`
- Create: `docs/guides/tutorials/02-first-query.md`
- Create: `docs/guides/tutorials/03-understanding-worlds.md`

### Task 17: Create Remaining Tutorials

**Files:**
- Create: `docs/guides/tutorials/04-writing-rules.md`
- Create: `docs/guides/tutorials/05-encoding-machloket.md`
- Create: `docs/guides/tutorials/06-extending-ontology.md`

### Task 18: Create Case Studies

**Files:**
- Create: `docs/guides/case-studies/basar-bechalav-complete.md`
- Create: `docs/guides/case-studies/fish-dairy-machloket.md`
- Create: `docs/guides/case-studies/bitul-shishim.md`

---

## Phase 7: Examples and Finalization

### Task 19: Create Examples Directory

**Files:**
- Create: `examples/README.md`
- Create: `examples/basic-query/scenario.lp`
- Create: `examples/basic-query/query.py`
- Create: `examples/multi-world-comparison/compare.py`
- Create: `examples/custom-scenario/README.md`

### Task 20: Final Verification and Cleanup

**Steps:**
1. Verify all 41 documents exist
2. Verify all cross-references resolve
3. Verify no HSRS references remain
4. Run link checker
5. Final commit

```bash
# Count documents
find docs -name "*.md" | wc -l

# Check for stale HSRS references
grep -r "HSRS" docs/ --include="*.md" | grep -v "plans/"

# Verify structure
tree docs/ -I "plans"
```

**Final commit:**

```bash
git add .
git commit -m "docs: complete Mistaber documentation suite

41 documents across 5 tracks:
- overview/: 5 documents
- formal/: 8 documents
- architecture/: 6 documents
- reference/: 6 documents
- guides/: 10 documents
- examples/: 4 items

All HSRS references migrated to Mistaber.
Documentation is canonical source of truth."
```

---

## Summary

| Phase | Tasks | Documents | Commits |
|-------|-------|-----------|---------|
| 1. Infrastructure | 1-2 | 2 | 2 |
| 2. Overview | 3-4 | 5 | 2 |
| 3. Architecture | 5-6 | 6 | 2 |
| 4. Reference | 7-8 | 6 | 2 |
| 5. Formal | 9-15 | 8 | 7 |
| 6. Guides | 16-18 | 10 | 3 |
| 7. Examples | 19-20 | 4 | 2 |
| **Total** | **20** | **41** | **20** |
