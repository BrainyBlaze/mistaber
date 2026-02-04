---
name: corpus-prep
description: This skill should be used when the user asks to "prepare corpus", "fetch sources", "start encoding seif", "begin encoding", "prepare sources for encoding", "build derivation chain", "get source texts from Sefaria", "prepare halachic sources", or mentions starting work on a new seif/siman. Provides comprehensive guidance for Phase 1 of the encoding pipeline - fetching and organizing source texts from Sefaria with complete derivation chains.
---

# Corpus Preparation Skill

## Purpose

Fetch and organize source texts from Sefaria, build complete derivation chains, identify machloket (disputes), and prepare structured artifacts for human review before HLL encoding.

## Prerequisites

Before invoking this skill:
1. Verify Sefaria MCP tools are available
2. Confirm target seif reference is valid
3. Check session state for prior encoding work

## Phase A: Reference Resolution & Validation

### Step 1: Validate Reference Format

Use `clarify_name_argument()` to validate the seif reference:

```python
# Example: Validate "Yoreh Deah 88:1"
result = mcp__sefaria_texts__clarify_name_argument(
    name="Shulchan Arukh, Yoreh De'ah 88:1",
    type_filter="ref"
)
```

Extract the canonical reference format from the result.

### Step 2: Get Structural Context

Use `get_text_or_category_shape()` to understand the seif's position:

```python
# Get structure of the siman
shape = mcp__sefaria_texts__get_text_or_category_shape(
    name="Shulchan Arukh, Yoreh De'ah 88"
)
```

Document:
- Total seifim in siman
- Position of target seif
- Related seifim that may have dependencies

### Step 3: Check Prior Encoding State

Read session state via `mistaber_client.get_state()` to determine:
- Previously encoded seifim
- Pending dependencies
- Active encoding session

> **Environment:** The API client is configured via environment variables:
> `MISTABER_SESSION_ID`, `MISTABER_API_TOKEN`, `MISTABER_API_BASE`

### Step 4: Identify Dependencies

Search for cross-references to other seifim:
- References like "k'mo she'yitbaer l'kaman" (as will be explained below)
- Dependencies on prior seifim ("k'mo she'katavnu l'eil")

## Phase B: Primary Source Extraction

### Step 1: Fetch Primary Text

Retrieve both Hebrew and English versions:

```python
# Fetch with all translations
text = mcp__sefaria_texts__get_text(
    reference="Shulchan Arukh, Yoreh De'ah 88:1",
    version_language="both"
)

# Get all English translations for comparison
translations = mcp__sefaria_texts__get_english_translations(
    reference="Shulchan Arukh, Yoreh De'ah 88:1"
)
```

### Step 2: Linguistic Analysis

For the Hebrew text, identify and document:
- **Key terms**: Technical halachic vocabulary
- **Ambiguous phrases**: Terms requiring commentary
- **Cross-references**: Internal references to other sources

Use dictionary lookups for technical terms:

```python
definitions = mcp__sefaria_texts__search_in_dictionaries(
    query="נותן טעם"  # Example: "noten taam"
)
```

### Step 3: Semantic Decomposition

Break the seif into atomic statements. Each statement should be:
- A single normative claim OR
- A single definitional claim OR
- A single conditional relationship

Document in structured format:
```yaml
statements:
  - id: s1
    type: ISSUR
    text_he: "בשר בהמה טהורה בחלב בהמה טהורה אסור לבשל"
    text_en: "Meat of a kosher domesticated animal with milk of a kosher domesticated animal is forbidden to cook"
    conditions: []

  - id: s2
    type: ISSUR
    text_he: "ואסור לאכול"
    text_en: "and forbidden to eat"
    conditions: []
```

## Phase C: Commentary Layer (Adaptive Depth)

### Step 1: Discover All Commentaries

```python
links = mcp__sefaria_texts__get_links_between_texts(
    reference="Shulchan Arukh, Yoreh De'ah 88:1",
    with_text="1"
)
```

### Step 2: Tier-Based Fetching

**TIER 1 (Always fetch):**
- Shach (Siftei Kohen)
- Taz (Turei Zahav)
- Rema (if Mechaber text)

**TIER 2 (Standard - fetch if TIER 1 is insufficient):**
- Pri Megadim
- Chochmat Adam
- Aruch HaShulchan

**TIER 3 (Extended - fetch for complex machloket):**
- Pitchei Teshuva
- Darchei Teshuva
- Be'er Heitev

**TIER 4 (Modern - fetch for practical application):**
- Yalkut Yosef
- Mishnah Berurah (for YD, as cross-reference)

For each commentary, fetch and classify:

```python
# Fetch Shach
shach = mcp__sefaria_texts__get_text(
    reference="Shakh on Shulchan Arukh, Yoreh De'ah 88:1",
    version_language="both"
)
```

### Step 3: Classify Commentary Type

For each commentary passage, determine:
- **CLARIFICATION**: Explains the base ruling without changing it
- **QUALIFICATION**: Adds conditions or exceptions
- **EXTENSION**: Applies the ruling to additional cases
- **DISPUTE**: Disagrees with the base ruling
- **PRACTICAL**: Provides practical guidance

### Step 4: Machloket Detection and Mapping

Identify disputes between:
- Mechaber vs. Rema (primary)
- Shach vs. Taz (interpretation layer)
- Ashkenazi vs. Sefardi practice
- Earlier vs. later authorities

Document each machloket:
```yaml
machloket:
  - id: m1
    topic: "dag_bechalav"
    position_a:
      authority: mechaber
      ruling: sakana
      source: "BY YD 87"
    position_b:
      authority: rema
      ruling: mutar
      source: "Rema gloss YD 87:3"
    practical_difference: "Fish cooked in dairy"
```

## Phase D: Derivation Chain (Recursive)

### Step 1: Build Chain Backward

For each normative statement, trace sources:

```
SA YD 88:1 → Tur YD 88 → Rambam Maachalot Asurot 9 →
Gemara Chullin 104b → Mishnah Chullin 8:1 → Torah (Shemot 23:19)
```

Use `get_links_between_texts()` recursively:

```python
# Get SA links
sa_links = mcp__sefaria_texts__get_links_between_texts(
    reference="Shulchan Arukh, Yoreh De'ah 88:1",
    with_text="1"
)

# Find Tur reference and get its links
tur_links = mcp__sefaria_texts__get_links_between_texts(
    reference="Tur, Yoreh Deah 88",
    with_text="1"
)
```

### Step 2: Loop Detection

Track visited references to detect circular chains. If a loop is detected:
- Document the loop
- Mark as "requires manual review"

### Step 3: Chain Completeness Verification

A complete chain should reach one of:
- Torah verse
- Rabbinic institution (takana)
- Minhag source

If chain is incomplete, flag for human review.

### Step 4: Assemble Makor Chain

Format for ASP (using topic-based rule naming):
```prolog
% Rule naming: r_{topic}_{specific} (NOT siman-seif based)
% Example: r_bb_achiila for basar bechalav eating rule
makor(r_bb_achiila, sa("yd:88:1")).
makor(r_bb_achiila, tur("yd:88")).
makor(r_bb_achiila, rambam("maachalot:9:1")).
makor(r_bb_achiila, gemara("chullin:104b")).
makor(r_bb_achiila, torah("shemot:23:19")).
```

## Phase E: Semantic Enrichment

### Step 1: Topic Lookup

```python
topics = mcp__sefaria_texts__get_topic_details(
    topic_slug="meat-and-milk",
    with_links=True,
    with_refs=True
)
```

### Step 2: Semantic Search for Related Material

```python
related = mcp__sefaria_texts__english_semantic_search(
    query="prohibition of cooking meat and milk together Biblical commandment",
    filters={"document_categories": ["Halakhah"]}
)
```

### Step 3: Cross-Siman Dependencies

Document references to other simanim:
- "See siman 89 for waiting times"
- "As explained in siman 87:3"

### Step 4: Shiur and Measurement Extraction

Identify quantities mentioned:
- k'zayit (olive-size)
- k'beitza (egg-size)
- shishim (60:1 ratio)
- noten taam (taste transfer)

### Step 5: Temporal and Contextual Conditions

Identify context modifiers:
- Time-based: "on Shabbat", "during Pesach"
- Situation-based: "bedieved", "hefsed merubeh", "shaat hadchak"
- Location-based: "in Eretz Yisrael"

## Phase F: Gap Analysis

### Step 1: Ontology Coverage Check

Verify predicates exist in `base.yaml`:
- All referenced actions (achiila, bishul, hanaah)
- All entity types (basar, chalav, beheima, etc.)
- All status types (assur, mutar, sakana)

If predicate missing, document:
```yaml
missing_predicates:
  - name: "hachshara"
    expected_arity: 2
    context: "vessel preparation"
```

### Step 2: World Coverage Check

Verify worlds exist for all authorities mentioned:
- mechaber, rema, shach, taz (existing)
- New authorities requiring world creation

### Step 3: Prerequisite Verification

Check that dependent seifim are already encoded:
- If seif 2 depends on seif 1, seif 1 must be encoded first

### Step 4: Complexity Scoring

Assign complexity score (1-10):
```yaml
complexity:
  score: 6
  factors:
    machloket_count: 2
    commentary_depth: 3  # tiers needed
    chain_length: 5
    cross_references: 3
    novel_predicates: 1
```

**Scoring rubric:**
- 1-3: Simple, no machloket, straightforward chain
- 4-6: Moderate, some machloket, complete chain
- 7-10: Complex, multiple machloket, incomplete chain or novel concepts

## Phase G: Report Generation

Generate four artifacts in `.mistaber-artifacts/`:

### Artifact 1: Human Review Report

`corpus-report-YD-{siman}-{seif}.md`

See `${CLAUDE_PLUGIN_ROOT}/templates/corpus-report.md` for template.

### Artifact 2: Machine-Readable Sources

`corpus-sources-YD-{siman}-{seif}.yaml`

```yaml
reference: "YD:88:1"
fetched_at: "2026-01-25T10:00:00Z"
primary:
  hebrew: "..."
  english: "..."
  translations:
    - version: "Sefaria Community Translation"
      text: "..."
statements:
  - id: s1
    type: ISSUR
    ...
commentaries:
  shach:
    - location: "sk 1"
      type: CLARIFICATION
      text: "..."
  taz:
    - location: "sk 1"
      type: QUALIFICATION
      ...
derivation_chain:
  - level: 0
    source: "SA YD 88:1"
    ref: "..."
  - level: 1
    source: "Tur YD 88"
    ...
machloket:
  - id: m1
    ...
```

### Artifact 3: Visual Derivation Chain

`corpus-chain-YD-{siman}-{seif}.mermaid`

```mermaid
graph TD
    SA["SA YD 88:1"] --> TUR["Tur YD 88"]
    TUR --> RAMBAM["Rambam MA 9:1"]
    RAMBAM --> GEM["Chullin 104b"]
    GEM --> MISH["Chullin 8:1"]
    MISH --> TORAH["Shemot 23:19"]
```

### Artifact 4: Questions for Human

`corpus-questions-YD-{siman}-{seif}.yaml`

```yaml
questions:
  - id: q1
    phase: B
    type: CLARIFICATION
    question: "Does 'beheima' include all domesticated animals or only cattle?"
    context: "Statement s1 mentions 'beheima tehora'"
    options:
      - "All domesticated kosher animals (cow, sheep, goat)"
      - "Only cattle specifically"
    default: 0

  - id: q2
    phase: C
    type: MACHLOKET
    question: "Should we encode the Taz's lenient opinion on bedieved cases?"
    context: "Taz sk 3 permits bedieved"
    options:
      - "Yes, encode as interpretation layer"
      - "No, follow strict Mechaber"
```

## Checkpoint Criteria

Before requesting human approval, verify:

- [ ] Primary source text accurately fetched (Hebrew + English)
- [ ] All TIER 1 commentaries fetched and classified
- [ ] Derivation chain reaches authoritative source (Torah or explicit rabbinic)
- [ ] All machloket identified with both positions documented
- [ ] No unresolved blocking dependencies on other seifim
- [ ] Questions formulated for any ambiguities
- [ ] All four artifacts generated

## Session State Update

After completing corpus preparation, update state via the API client:

```python
mistaber_client.update_phase("corpus-prep")
mistaber_client.update_checkpoint("corpus-prep", {
    "status": "pending_review",
    "artifacts": [
        ".mistaber-artifacts/corpus-report-YD-88-1.md",
        ".mistaber-artifacts/corpus-sources-YD-88-1.yaml",
        ".mistaber-artifacts/corpus-chain-YD-88-1.mermaid",
        ".mistaber-artifacts/corpus-questions-YD-88-1.yaml",
    ],
    "complexity_score": 6,
})
```

## Additional Resources

### Reference Files

For detailed guidance, consult:
- **`references/sefaria-mcp-tools.md`** - Complete Sefaria MCP tool reference
- **`references/derivation-patterns.md`** - Common derivation chain patterns
- **`references/commentary-classification.md`** - Commentary type classification guide

### Example Files

Working examples in `examples/`:
- **`examples/corpus-yd-87-1.yaml`** - Complete corpus for YD 87:1
- **`examples/corpus-yd-87-3.yaml`** - Complex machloket example (fish+dairy)

### Utility Scripts

Scripts in `scripts/`:
- **`scripts/validate-corpus.py`** - Validate corpus YAML structure
- **`scripts/generate-mermaid.py`** - Generate derivation chain diagram

## Main Documentation Links

For comprehensive documentation, see the main Mistaber documentation site:

| Resource | Description |
|----------|-------------|
| [HLL Language Reference](https://brainyblaze.github.io/mistraber/reference/hll-language/) | Complete HLL syntax and directives |
| [Predicate Registry](https://brainyblaze.github.io/mistraber/reference/predicates/) | All available predicates |
| [World Hierarchy](https://brainyblaze.github.io/mistraber/explanation/architecture/kripke-implementation/) | Kripke world implementation |
| [Encoding Guidelines](https://brainyblaze.github.io/mistraber/guidelines/) | Best practices for encoding |
| [Glossary](https://brainyblaze.github.io/mistraber/explanation/glossary/) | Terms and definitions |
| [Troubleshooting](https://brainyblaze.github.io/mistraber/getting-started/troubleshooting/) | Common issues and solutions |
| [Detailed Corpus-Prep Docs](https://brainyblaze.github.io/mistraber/plugin/skills/corpus-prep/) | In-depth skill documentation |
