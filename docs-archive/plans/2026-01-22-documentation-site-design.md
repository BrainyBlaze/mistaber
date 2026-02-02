# Documentation Site Design

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Create a comprehensive MkDocs Material documentation site for Mistaber, deployed to GitHub Pages.

**Architecture:** Diátaxis framework (Tutorials, How-To, Reference, Explanation) with auto-generated API docs via mkdocstrings. Existing 51 markdown files reorganized into new structure.

**Tech Stack:** MkDocs 1.5+, Material theme 9.5+, mkdocstrings, GitHub Pages, GitHub Actions

---

## Decisions Made

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Framework | MkDocs + Material | Python-native, beautiful, reuses existing markdown |
| Hosting | GitHub Pages | Free, same repo, CI already set up |
| Structure | Diátaxis | Industry standard, separates by user intent |
| API Docs | mkdocstrings (auto-generated) | Stays in sync with code |
| Colors | Deep Blue + Orange | Professional, scholarly, accessible |

---

## Project Setup

### File Structure

```
/home/dev/prj/hsrs/
├── docs/                      # Reorganized documentation
│   ├── index.md               # Homepage with grid cards
│   ├── getting-started/
│   ├── tutorials/
│   ├── reference/
│   ├── explanation/
│   └── development/
├── mkdocs.yml                 # MkDocs configuration
├── docs-requirements.txt      # Documentation dependencies
└── .github/workflows/
    └── docs.yml               # Deployment workflow
```

### Dependencies (`docs-requirements.txt`)

```
mkdocs>=1.5.0
mkdocs-material>=9.5.0
mkdocstrings[python]>=0.24.0
mkdocs-gen-files>=0.5.0
mkdocs-literate-nav>=0.6.0
```

---

## MkDocs Configuration (`mkdocs.yml`)

```yaml
site_name: Mistaber Documentation
site_description: Formal symbolic reasoning system for computational halacha
site_url: https://brainyblaze.github.io/mistraber/
repo_url: https://github.com/BrainyBlaze/mistraber
repo_name: BrainyBlaze/mistraber

theme:
  name: material
  palette:
    - media: "(prefers-color-scheme: light)"
      scheme: default
      primary: blue
      accent: orange
      toggle:
        icon: material/brightness-7
        name: Switch to dark mode
    - media: "(prefers-color-scheme: dark)"
      scheme: slate
      primary: blue
      accent: orange
      toggle:
        icon: material/brightness-4
        name: Switch to light mode
  features:
    - navigation.instant
    - navigation.tracking
    - navigation.sections
    - navigation.expand
    - navigation.top
    - search.highlight
    - search.suggest
    - content.code.copy
    - content.tabs.link
  icon:
    repo: fontawesome/brands/github

plugins:
  - search
  - mkdocstrings:
      handlers:
        python:
          paths: [.]
          options:
            show_source: true
            show_root_heading: true
            heading_level: 2
            members_order: source
            docstring_style: google
            show_signature_annotations: true

markdown_extensions:
  - admonition
  - pymdownx.details
  - pymdownx.superfences
  - pymdownx.highlight:
      anchor_linenums: true
  - pymdownx.inlinehilite
  - pymdownx.tabbed:
      alternate_style: true
  - pymdownx.emoji:
      emoji_index: !!python/name:material.extensions.emoji.twemoji
      emoji_generator: !!python/name:material.extensions.emoji.to_svg
  - attr_list
  - md_in_html
  - tables
  - toc:
      permalink: true

nav:
  - Home: index.md

  - Getting Started:
    - getting-started/index.md
    - What is Mistaber?: getting-started/what-is-mistaber.md
    - Installation: getting-started/installation.md
    - Quick Start: getting-started/quick-start.md
    - Scientific Contributions: getting-started/scientific-contributions.md

  - Tutorials:
    - tutorials/index.md
    - Your First Query: tutorials/01-first-query.md
    - Understanding Worlds: tutorials/02-understanding-worlds.md
    - Writing Rules: tutorials/03-writing-rules.md
    - Encoding Machloket: tutorials/04-encoding-machloket.md
    - Extending Ontology: tutorials/05-extending-ontology.md
    - Case Studies:
      - Basar Bechalav: tutorials/case-studies/basar-bechalav.md
      - Fish & Dairy Dispute: tutorials/case-studies/fish-dairy-machloket.md
      - Bitul Shishim: tutorials/case-studies/bitul-shishim.md

  - Reference:
    - reference/index.md
    - CLI Reference: reference/cli.md
    - Python API: reference/api.md
    - HLL Language: reference/hll-language.md
    - Predicate Registry: reference/predicates.md
    - ASP Rules: reference/asp-rules.md

  - Explanation:
    - explanation/index.md
    - Architecture:
      - System Overview: explanation/architecture/system-overview.md
      - Engine Internals: explanation/architecture/engine-internals.md
      - Compiler Pipeline: explanation/architecture/compiler-pipeline.md
      - Kripke Implementation: explanation/architecture/kripke-implementation.md
      - Ontology Structure: explanation/architecture/ontology-structure.md
      - Data Flows: explanation/architecture/data-flows.md
    - Formal Foundations:
      - Modal Logic: explanation/formal/modal-logic.md
      - Deontic Logic: explanation/formal/deontic-logic.md
      - Upper Ontology: explanation/formal/upper-ontology.md
      - Multi-World Semantics: explanation/formal/multi-world-semantics.md
      - Safek Calculus: explanation/formal/safek-calculus.md
      - Source Chain: explanation/formal/source-chain.md
    - Glossary: explanation/glossary.md

  - Development:
    - development/index.md
    - Contributing: development/contributing.md
    - Code of Conduct: development/code-of-conduct.md
    - Changelog: development/changelog.md
```

---

## Navigation Structure Mapping

### Existing → New File Locations

| Existing Path | New Path |
|---------------|----------|
| `docs/overview/what-is-mistaber.md` | `docs/getting-started/what-is-mistaber.md` |
| `docs/overview/quick-start.md` | `docs/getting-started/quick-start.md` |
| `docs/overview/scientific-contributions.md` | `docs/getting-started/scientific-contributions.md` |
| `docs/overview/glossary.md` | `docs/explanation/glossary.md` |
| `docs/guides/tutorials/01-installation.md` | `docs/getting-started/installation.md` |
| `docs/guides/tutorials/02-first-query.md` | `docs/tutorials/01-first-query.md` |
| `docs/guides/tutorials/03-understanding-worlds.md` | `docs/tutorials/02-understanding-worlds.md` |
| `docs/guides/tutorials/04-writing-rules.md` | `docs/tutorials/03-writing-rules.md` |
| `docs/guides/tutorials/05-encoding-machloket.md` | `docs/tutorials/04-encoding-machloket.md` |
| `docs/guides/tutorials/06-extending-ontology.md` | `docs/tutorials/05-extending-ontology.md` |
| `docs/guides/case-studies/basar-bechalav-complete.md` | `docs/tutorials/case-studies/basar-bechalav.md` |
| `docs/guides/case-studies/fish-dairy-machloket.md` | `docs/tutorials/case-studies/fish-dairy-machloket.md` |
| `docs/guides/case-studies/bitul-shishim.md` | `docs/tutorials/case-studies/bitul-shishim.md` |
| `docs/reference/cli-reference.md` | `docs/reference/cli.md` |
| `docs/reference/python-api-reference.md` | `docs/reference/api.md` (replaced with auto-gen) |
| `docs/reference/hll-language-reference.md` | `docs/reference/hll-language.md` |
| `docs/reference/predicate-registry.md` | `docs/reference/predicates.md` |
| `docs/reference/asp-rules-reference.md` | `docs/reference/asp-rules.md` |
| `docs/architecture/system-overview.md` | `docs/explanation/architecture/system-overview.md` |
| `docs/architecture/engine-internals.md` | `docs/explanation/architecture/engine-internals.md` |
| `docs/architecture/compiler-pipeline.md` | `docs/explanation/architecture/compiler-pipeline.md` |
| `docs/architecture/kripke-implementation.md` | `docs/explanation/architecture/kripke-implementation.md` |
| `docs/architecture/ontology-structure.md` | `docs/explanation/architecture/ontology-structure.md` |
| `docs/architecture/data-flows.md` | `docs/explanation/architecture/data-flows.md` |
| `docs/formal/01-modal-logic-foundations.md` | `docs/explanation/formal/modal-logic.md` |
| `docs/formal/02-deontic-logic-halacha.md` | `docs/explanation/formal/deontic-logic.md` |
| `docs/formal/03-upper-ontology-specification.md` | `docs/explanation/formal/upper-ontology.md` |
| `docs/formal/04-multi-world-semantics.md` | `docs/explanation/formal/multi-world-semantics.md` |
| `docs/formal/05-safek-calculus.md` | `docs/explanation/formal/safek-calculus.md` |
| `docs/formal/06-source-chain-formalization.md` | `docs/explanation/formal/source-chain.md` |
| `CONTRIBUTING.md` | `docs/development/contributing.md` (copy) |
| `CODE_OF_CONDUCT.md` | `docs/development/code-of-conduct.md` (copy) |
| `CHANGELOG.md` | `docs/development/changelog.md` (copy) |

---

## New Files to Create

### Homepage (`docs/index.md`)

```markdown
---
hide:
  - navigation
  - toc
---

# Mistaber (מסתבר)

**The first formal symbolic reasoning system for computational halacha.**

> *Mistaber* — "It stands to reason" — a symbolic AI research platform
> that applies Kripke semantics and answer set programming to Jewish law.

<div class="grid cards" markdown>

-   :material-rocket-launch:{ .lg .middle } **Getting Started**

    ---

    New to Mistaber? Learn what it is and get up and running.

    [:octicons-arrow-right-24: Quick Start](getting-started/quick-start.md)

-   :material-school:{ .lg .middle } **Tutorials**

    ---

    Step-by-step guides to learn Mistaber's features.

    [:octicons-arrow-right-24: Your First Query](tutorials/01-first-query.md)

-   :material-book-open-variant:{ .lg .middle } **Reference**

    ---

    CLI commands, Python API, and language specifications.

    [:octicons-arrow-right-24: Python API](reference/api.md)

-   :material-brain:{ .lg .middle } **Explanation**

    ---

    Deep dives into architecture and formal foundations.

    [:octicons-arrow-right-24: Architecture](explanation/architecture/system-overview.md)

</div>

## What Does Mistaber Do?

- **Derives** halachic rulings with full source chains under specified authorities
- **Detects** disputes (machloket) between poskim and maps their boundaries
- **Traces** any halacha to its roots (SA → Tur → Rambam → Gemara → Torah)
- **Handles** uncertainty (safek) with formal resolution policies
- **Explains** every conclusion with provable derivation trees

!!! warning "Not a Posek"
    Mistaber is a research tool for analyzing the formal structure of halachic
    reasoning. It is **not** a substitute for consulting a qualified rabbi.

## Quick Example

=== "CLI"

    ```bash
    mistaber query "holds(issur(achiila, M, D), W)" --worlds mechaber,rema
    ```

=== "Python"

    ```python
    from mistaber.engine import HsrsEngine

    engine = HsrsEngine("./mistaber/ontology")
    results = engine.compare(
        "holds(issur(achiila, M, D), W)",
        worlds=["mechaber", "rema"]
    )
    ```

[Get Started :material-arrow-right:](getting-started/installation.md){ .md-button .md-button--primary }
[View on GitHub :material-github:](https://github.com/BrainyBlaze/mistraber){ .md-button }
```

### Section Index Pages

Each section needs a brief index page (`index.md`) introducing that section and linking to key pages within it.

### API Reference (`docs/reference/api.md`)

```markdown
# Python API Reference

This reference is auto-generated from source code docstrings.

## Core Engine

### HsrsEngine

::: mistaber.engine.engine.HsrsEngine
    options:
      members:
        - __init__
        - query
        - ask
        - compare
        - analyze
        - explain
        - detect_machloket
        - configure
        - is_loaded
        - default_world

## DSL Compiler

### compile_hll

::: mistaber.dsl.compiler.compile_hll

## Data Classes

### Derivation

::: mistaber.engine.explain.derivation.Derivation

### Machloket

::: mistaber.engine.machloket.detection.Machloket
```

---

## GitHub Actions Workflow (`.github/workflows/docs.yml`)

```yaml
name: Documentation

on:
  push:
    branches: [main]
    paths:
      - 'docs/**'
      - 'mkdocs.yml'
      - 'docs-requirements.txt'
      - 'mistaber/**'
  workflow_dispatch:

permissions:
  contents: write

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -e .
          pip install -r docs-requirements.txt

      - name: Configure git
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"

      - name: Build and deploy
        run: mkdocs gh-deploy --force
```

---

## Implementation Tasks

| # | Task | Files |
|---|------|-------|
| 1 | Create `mkdocs.yml` | `mkdocs.yml` |
| 2 | Create `docs-requirements.txt` | `docs-requirements.txt` |
| 3 | Create new directory structure | `docs/getting-started/`, `docs/tutorials/`, etc. |
| 4 | Move and rename existing docs | ~30 files |
| 5 | Create homepage | `docs/index.md` |
| 6 | Create section index pages | 5 `index.md` files |
| 7 | Create API reference page | `docs/reference/api.md` |
| 8 | Copy root docs to development section | `CONTRIBUTING.md`, etc. |
| 9 | Create deployment workflow | `.github/workflows/docs.yml` |
| 10 | Test locally with `mkdocs serve` | - |
| 11 | Commit and push | - |
| 12 | Enable GitHub Pages in repo settings | - |

---

## Out of Scope (Future Enhancements)

- Versioned documentation (mike plugin)
- Custom domain setup
- Search analytics integration
- PDF export
- Internationalization (Hebrew translation)
- API changelog automation
