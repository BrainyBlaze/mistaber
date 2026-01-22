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
