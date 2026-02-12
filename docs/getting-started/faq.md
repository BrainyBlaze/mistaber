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

### Is Mistaber deterministic?

Mistaber is **reproducible**: given the same encoded knowledge base and the same query, it produces the same answer every time. This is a property of the *computational system*, not a claim about halacha itself — halachic answers can and do change over time as circumstances evolve, new authorities weigh in, or exceptional situations (hora'at sha'ah) demand temporary rulings. The system must not introduce variance of its own; that's the guarantee.

### What is "elu v'elu" and how does Mistaber implement it?

*Elu v'elu divrei Elokim chayim* — "these and those are the words of the Living God" (Eruvin 13b) — is the Talmudic principle that multiple conflicting halachic opinions can be simultaneously valid. Unlike secular courts that eliminate disagreement through appeals, halacha preserves plurality as a structural feature.

Mistaber's Kripke multi-world architecture directly formalizes this: each authority occupies its own world where its rulings hold. The system presents **all** authoritative positions and detects where they disagree (machloket) rather than selecting a single "correct" answer. This makes Mistaber a tool for exploring the full topology of halachic disagreement, not for collapsing it.

### Does Mistaber's encoding faithfully represent the halachic tradition?

Mistaber encodes *formalized halacha* — a particular scholarly interpretation of the sources. Every encoding involves interpretive decisions: which features of a situation are legally decisive, how ambiguities are resolved, which readings of contested texts are adopted. These decisions are documented via `makor/2` provenance chains and reviewed by domain experts at mandatory checkpoints.

The formal guarantees (soundness, completeness, termination) apply to derivations from the *encoded* representation. The encoding itself is subject to scholarly review and may legitimately differ between encoders — just as the same Talmudic passage may support multiple valid readings.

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

## Encoding & Plugin

### What is the mistaber-skills plugin?

**mistaber-skills** is a Claude Code plugin that provides an AI-assisted workflow for encoding halachic content into Mistaber. It includes 6 skills, 7 enforcement hooks, and 1 orchestrating agent to guide you through the encoding pipeline with human checkpoints at each phase.

### How do I start encoding halacha?

1. Install the plugin: `claude plugins add ./mistaber-skills`
2. Start a session: `claude "I want to encode YD 87:3"`
3. Follow the guided workflow through 4 checkpoints
4. Each phase requires human approval before proceeding

See the [Encoding Workflow Guide](../encoding/index.md) for detailed instructions.

### What are checkpoints?

Checkpoints are mandatory human approval points in the encoding workflow:

| Checkpoint | Phase | What You Review |
|------------|-------|-----------------|
| Checkpoint 1 | corpus-prep | Source texts, derivation chains |
| Checkpoint 2 | hll-encode | Generated HLL rules |
| Checkpoint 3 | validate | Test results, compilation |
| Checkpoint 4 | review | Full encoding package |

You must type "approved" at each checkpoint to proceed.

### What's the difference between override and asserts?

**`asserts/2`** creates a positive assertion in a world:
```prolog
asserts(mechaber, issur(achiila, fish_dairy, sakana)).
```

**`override/3`** blocks inheritance of a rule from parent worlds with a descriptive reason:
```prolog
override(dag_bechalav_is_sakana, rema, no_sakana).
```

Key rule: Override's third argument must be a **descriptive value** (like `no_sakana`), never `invalid`.

### Why can't I write .lp files directly?

The phase-gate hook prevents writing `.lp` files until you've completed the corpus-prep checkpoint. This ensures:

1. You've reviewed the source texts
2. The derivation chain is complete
3. You understand what you're encoding

To bypass (not recommended), you'd need to modify the hook configuration.

### How do I handle a machloket (dispute)?

1. Encode the **base position** in the `base` world
2. Use **`override/3`** in disagreeing worlds with descriptive reasons
3. Test **both positions** with multi-world queries
4. Document the machloket in your encoding report

Example (fish & dairy):
```prolog
% Base: fish with dairy is dangerous
asserts(base, sakana(fish_dairy)).

% Rema: no danger
override(dag_bechalav_is_sakana, rema, no_sakana).
```

See the [Machloket Handling Tutorial](../tutorials/encoding/02-handling-machloket.md).

### What test coverage is required?

Minimum test requirements for each encoding:

| Test Type | Minimum Count | Purpose |
|-----------|---------------|---------|
| Positive tests | 5 | Verify expected rulings |
| Negative tests | 3 | Verify boundaries |
| Edge case tests | 2 | Cover unusual scenarios |
| Multi-world tests | 2 (if applicable) | Verify inheritance |

See the [Testing Requirements](../guidelines/testing-requirements.md) guide.

### What sources can I use for encoding?

The plugin integrates with **Sefaria MCP** for fetching sources. Supported sources include:

- Shulchan Aruch (primary)
- Major commentators (Shach, Taz, Pri Megadim)
- Later authorities (Mishnah Berurah, Aruch HaShulchan, Yalkut Yosef)
- Talmudic sources for derivation chains

The corpus-prep skill helps you gather and organize all relevant sources.

### How are rules named?

Rules use **topic-based naming**, not siman-seif references:

| Correct | Incorrect |
|---------|-----------|
| `r_bb_dag_sakana` | `r_87_3` |
| `r_bb_beheima_achiila` | `r_yd_87_1` |
| `r_bb_of_bishul` | `r_siman87_seif1` |

This makes rules more readable and maintainable.

### What are the 7 Kripke worlds?

| World | Authority | Tradition | Inherits From |
|-------|-----------|-----------|---------------|
| `base` | Shulchan Aruch | Universal | — |
| `mechaber` | R' Yosef Karo | Sefardi | base |
| `rema` | R' Moshe Isserles | Ashkenazi | base |
| `gra` | Vilna Gaon | Litvish | base |
| `sefardi_yo` | Yalkut Yosef | Modern Sefardi | mechaber |
| `ashk_mb` | Mishnah Berurah | Litvish | rema |
| `ashk_ah` | Aruch HaShulchan | Russian | rema, gra |

### Where can I learn more about encoding?

| Resource | Description |
|----------|-------------|
| [Encoding Guide](../encoding/index.md) | Overview of the encoding workflow |
| [Encoding Tutorials](../tutorials/encoding/index.md) | Hands-on tutorials |
| [Encoding Guidelines](../guidelines/index.md) | Best practices and standards |
| [Plugin Documentation](../plugin/index.md) | Detailed plugin docs |
| [Glossary](../explanation/glossary.md) | Terms and definitions |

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
