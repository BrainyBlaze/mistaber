---
hide:
  - navigation
  - toc
---

# Mistaber (מסתבר)

<p class="subtitle"><strong>The first formal symbolic reasoning system for computational halacha</strong></p>

> *"It stands to reason"* — A symbolic AI platform that models **encoded** halachic
> authority using Kripke semantics, providing a **verification substrate** for
> analyzing how rulings propagate and diverge across different poskim. Mistaber
> formalizes the *product* of halachic reasoning — the positions authorities hold —
> while acknowledging that the *process* of reaching those positions remains an
> irreducibly human, jurisprudential enterprise.

<div class="video-container" style="margin: 2rem 0;">
<video controls width="100%" style="display: block; margin: 0 auto; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
  <source src="assets/videos/demo.mp4" type="video/mp4">
  Your browser does not support the video tag.
</video>
</div>

## The World Hierarchy

Different halachic authorities (poskim) form an inheritance hierarchy.
Child worlds inherit rulings from parents but can override them:

```mermaid
graph TD
    base["base<br/><small>Shulchan Aruch</small>"]

    base --> mechaber["Mechaber<br/><small>Sefardi</small>"]
    base --> rema["Rema<br/><small>Ashkenazi</small>"]
    base --> gra["GRA<br/><small>Vilna Gaon</small>"]

    mechaber --> sefardi_yo["Yalkut Yosef<br/><small>Modern Sefardi</small>"]
    rema --> ashk_mb["Mishnah Berurah<br/><small>Modern Ashkenazi</small>"]
    rema --> ashk_ah["Aruch HaShulchan"]
    gra --> ashk_ah

    style base fill:#4a5568,stroke:#718096,color:#fff
    style mechaber fill:#2d3748,stroke:#4a5568,color:#fff
    style rema fill:#2d3748,stroke:#4a5568,color:#fff
    style gra fill:#2d3748,stroke:#4a5568,color:#fff
    style sefardi_yo fill:#1a202c,stroke:#2d3748,color:#fff
    style ashk_mb fill:#1a202c,stroke:#2d3748,color:#fff
    style ashk_ah fill:#1a202c,stroke:#2d3748,color:#fff
```

When you query Mistaber, it traverses this graph to derive rulings
with full source chains — and detects where authorities **disagree**.

---

## See It In Action: The Fish & Dairy Dispute

A classic machloket (dispute): **Can you eat fish with dairy?**

The Mechaber (Shulchan Aruch YD 87:3) forbids it due to health concerns (sakana).
The Rema permits it, rejecting the health argument. Let's query both:

=== "CLI"

    ```bash
    mistaber compare "holds(status(fish_dairy, X), W)" --worlds mechaber,rema
    ```

=== "Python"

    ```python
    from mistaber.engine import MistaberEngine

    engine = MistaberEngine("./mistaber/ontology")
    dispute = engine.detect_machloket("status(fish_dairy, X)")

    for world, ruling in dispute.items():
        print(f"{world}: {ruling}")
    ```

=== "Output"

    ```
    mechaber: forbidden (sakana)
    rema:     permitted
    gra:      permitted (follows Rema)
    ashk_mb:  permitted (follows Rema)
    sefardi:  forbidden (follows Mechaber)
    ```

**What just happened?**

1. Mistaber loaded rulings from 7 halachic authorities
2. It detected a **machloket** between Mechaber and Rema
3. It traced how modern poskim (M.B., Yalkut Yosef) inherit their positions
4. Every ruling links back to sources in Shulchan Aruch

---

## Scientific Contributions

Mistaber introduces ten contributions to computational law and symbolic AI:

<div class="grid cards" markdown>

-   :material-graph: **Kripke Semantics for Halacha**

    First application of possible-world semantics to model halachic authority variation

-   :material-scale-balance: **Deontic Logic Extensions**

    Halacha-specific operators: madrega levels, safek resolution, context modifiers

-   :material-file-tree: **Formal Upper Ontology**

    69 predicates, 29 sorts — rigorous type system for halachic concepts

-   :material-source-branch: **Multi-World Inheritance**

    DAG-based authority chains with override semantics

-   :material-head-question: **Safek Calculus**

    Formal doubt propagation: ספק דאורייתא לחומרא, ספק דרבנן לקולא

-   :material-link-variant: **Provenance Chains**

    Every ruling traceable to Shulchan Aruch → Tur → Rambam → Gemara

-   :material-gavel: **Jurisprudential Self-Awareness**

    Explicit framework distinguishing formalized halacha from the living tradition, positioning formal methods as verification substrate

-   :material-account-group: **Elu V'Elu Formalization**

    Kripke multi-world model as formal implementation of the tradition's principle that multiple conflicting opinions are simultaneously valid

</div>

[:material-file-document: Read the Paper](https://github.com/BrainyBlaze/mistraber/blob/main/paper/main.pdf){ .md-button }
[:material-flask: Scientific Details](getting-started/scientific-contributions.md){ .md-button }

---

## Explore the Documentation

<div class="grid cards" markdown>

-   :material-rocket-launch:{ .lg .middle } **Getting Started**

    ---

    Install Mistaber and run your first query in 5 minutes.

    Perfect for: **Developers**, **Researchers**

    [:octicons-arrow-right-24: Installation Guide](getting-started/installation.md)

-   :material-school:{ .lg .middle } **Tutorials**

    ---

    Learn to encode halachic rules, model disputes, and extend the ontology.

    Perfect for: **All users**

    [:octicons-arrow-right-24: Start Learning](tutorials/index.md)

-   :material-book-open-variant:{ .lg .middle } **Reference**

    ---

    CLI commands, Python API, HLL syntax, and predicate registry.

    Perfect for: **Developers**

    [:octicons-arrow-right-24: API Reference](reference/api.md)

-   :material-brain:{ .lg .middle } **Formal Foundations**

    ---

    Modal logic, deontic operators, Kripke frames, and formal proofs.

    Perfect for: **Researchers**, **Scholars**

    [:octicons-arrow-right-24: Deep Dive](explanation/index.md)

-   :material-pencil:{ .lg .middle } **Encode Halacha**

    ---

    Contribute to the ontology using our AI-assisted encoding workflow with the mistaber-skills plugin.

    Perfect for: **Contributors**, **Scholars**

    [:octicons-arrow-right-24: Start Encoding](encoding/index.md)

-   :material-puzzle:{ .lg .middle } **Plugin Documentation**

    ---

    Complete guide to the mistaber-skills Claude Code plugin: skills, hooks, and agents.

    Perfect for: **Contributors**, **Developers**

    [:octicons-arrow-right-24: Plugin Guide](plugin/index.md)

</div>

---

!!! warning "Important: Not a Posek"
    Mistaber is a **research tool** for analyzing the formal structure of halachic
    reasoning. It is not a substitute for consulting a qualified rabbi. Always seek
    proper halachic guidance for practical questions.

---

<div class="grid" markdown>

<div markdown>
## Ready to Start?

```bash
pip install mistaber
mistaber --help
```

[:material-download: Installation Guide](getting-started/installation.md){ .md-button .md-button--primary }
[:material-github: View on GitHub](https://github.com/BrainyBlaze/mistraber){ .md-button }

</div>

<div markdown>
## Get Involved

- :material-star: Star us on GitHub
- :material-bug: Report issues or request features
- :material-account-group: Contribute to the ontology
- :material-email: Contact: [levi@brainyblaze.com](mailto:levi@brainyblaze.com)

[:material-heart: Contributing Guide](development/contributing.md){ .md-button }

</div>

</div>
