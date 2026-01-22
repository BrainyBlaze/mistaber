---
title: Frequently Asked Questions
---

# Frequently Asked Questions

## General

### What is Mistaber?

Mistaber is a **formal symbolic reasoning system** for computational halacha (Jewish law). It uses Kripke semantics and Answer Set Programming to model how different halachic authorities (poskim) rule on various questions, enabling automated reasoning about disputes, inheritance of rulings, and source traceability.

### Is Mistaber a posek (halachic decisor)?

**No.** Mistaber is a research and analysis tool, not a substitute for consulting a qualified rabbi. It shows what different authorities hold according to encoded rules, but does not issue practical halachic rulings.

### What domains does Mistaber currently cover?

Currently, Mistaber covers **Yoreh Deah simanim 87-92** (Basar Bechalav / Meat and Milk laws) as a pilot implementation. This includes:

- 7 halachic authorities (worlds)
- Core commentators (Shach, Taz)
- Prohibition types, normative levels, and safek handling

### What makes Mistaber different from existing halacha databases?

| Feature | Traditional Databases | Mistaber |
|---------|----------------------|----------|
| Data model | Text search / keywords | Formal logic propositions |
| Reasoning | Manual lookup | Automated inference |
| Disputes | Listed separately | Detected automatically via world comparison |
| Sources | References only | Full derivation chains |
| Uncertainty | Not formalized | Safek calculus with resolution policies |

---

## Technical

### What is Kripke semantics?

Kripke semantics is a framework from modal logic where propositions can be true in some "possible worlds" but false in others. In Mistaber, each halachic authority (posek) is modeled as a world. A proposition like "fish with dairy is forbidden" can be true in the Mechaber's world but false in the Rema's world.

### What is Answer Set Programming (ASP)?

ASP is a form of declarative programming suited for knowledge representation and reasoning. Mistaber uses [Clingo](https://potassco.org/clingo/), the leading ASP solver, because ASP excels at:

- **Non-monotonic reasoning** (rules with exceptions)
- **Default reasoning** (what holds unless overridden)
- **Multiple stable models** (different valid conclusions)

### Why not use a Large Language Model (LLM)?

LLMs are powerful for text processing but have limitations for halachic reasoning:

| Aspect | LLM | Mistaber |
|--------|-----|----------|
| Explainability | "Black box" | Full derivation trees |
| Consistency | May contradict itself | Formally consistent |
| Source fidelity | May hallucinate | Every rule has makor |
| Authority modeling | Single voice | Multi-world semantics |
| Verifiability | Hard to audit | Rules are inspectable |

Mistaber and LLMs could complement each other - an LLM could help translate natural language queries into Mistaber's formal language.

### What are the system requirements?

- **Python 3.10+**
- **Clingo 5.6.0+** (ASP solver)
- Optional: **asprin** (for preference optimization)
- Optional: **xclingo** (for explanations)

---

## Usage

### How do I query for a specific ruling?

```bash
# Check if something holds in a world
mistaber -o ./mistaber/ontology query "holds(issur(achiila, M, D), mechaber)"

# Compare across worlds
mistaber -o ./mistaber/ontology compare "holds(issur(achiila, M, D), W)" --worlds "mechaber,rema"
```

### How do I add my own rules?

1. Create a `.lp` file in `mistaber/ontology/extensions/`
2. Use the HLL syntax with `@world`, `@rule`, `@makor`, `@madrega` directives
3. Rules will be loaded automatically

See the [Extension Protocol](../reference/extension-protocol.md) for details.

### Can I add new halachic authorities (worlds)?

Yes! Create a new `.lp` file in `mistaber/ontology/worlds/` with:

```prolog
world(my_posek).
accessible(my_posek, parent_world).  % Inherit from parent

% Override specific rulings
override(my_posek, some_proposition, reason).

% Assert new rulings
asserts(my_posek, new_ruling).
```

### How do I handle uncertainty (safek)?

Mistaber uses safek policies that vary by world:

```python
engine.configure(
    world="ashk_mb",
    safek_resolution="chumra"  # or "kula", "madrega"
)
```

The system applies:
- **Safek d'oraita l'chumra** (biblical doubt → stringent)
- **Safek d'rabanan l'kula** (rabbinic doubt → lenient)

---

## Contributing

### How can I contribute?

See the [Contributing Guide](../development/contributing.md) for:

- Setting up the development environment
- Running tests
- Code style guidelines
- Pull request process

### I'm not a halacha expert. Can I still contribute?

Absolutely! Many contributions don't require domain expertise:

- **Tests** - Add edge cases, improve coverage
- **Documentation** - Fix typos, add examples
- **Tooling** - CLI improvements, performance
- **Bug fixes** - General software issues

### Where do I report bugs or request features?

Open an issue on [GitHub](https://github.com/BrainyBlaze/mistraber/issues).

---

## Troubleshooting

### "Clingo not found" error

Install Clingo:

```bash
# Ubuntu/Debian
sudo apt install gringo

# macOS
brew install clingo

# pip (cross-platform)
pip install clingo
```

### "Unsatisfiable" result

This usually means contradictory facts were asserted. Common causes:

- A food item classified as both `basar` and `chalav` (violates disjointness)
- Conflicting assertions without proper override

Check your facts for logical consistency.

### Slow query performance

Large ontologies with many variables can slow grounding. Tips:

- Use concrete values instead of variables where possible
- Add constraints early to prune the search space
- Use `#show` directives to limit output

---

*Have a question not answered here? [Open an issue](https://github.com/BrainyBlaze/mistraber/issues) with the "question" label.*
