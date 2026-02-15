---
name: corpus-prep
description: This skill should be used when the user asks to "prepare corpus", "fetch sources", "start encoding seif", "begin encoding", "prepare sources for encoding", "build derivation chain", "get source texts from Sefaria", "prepare halachic sources", or mentions starting work on a new seif/siman. Provides comprehensive guidance for Phase 1 of the encoding pipeline - fetching and organizing source texts from Sefaria with complete derivation chains.
---

# Corpus Preparation Skill

## Purpose

Fetch and organize source texts from Sefaria, build complete derivation chains, identify machloket (disputes), and prepare structured artifacts for human review before HLL encoding.

## Prerequisites

> **MANDATORY: You MUST use Sefaria MCP tools for ALL text fetching.** Never fall back to WebFetch or direct API calls. If ToolSearch doesn't find Sefaria tools, ask the user to check MCP configuration — do NOT proceed without MCP tools. Raw HTTP calls to sefaria.org are BLOCKED.

Before invoking this skill:
1. **Load Sefaria tools** — run `ToolSearch` with query `"sefaria"` to make all Sefaria MCP tools available. **Verify** the tools are loaded by checking the ToolSearch result includes `mcp__sefaria_texts__get_text`. If tools are NOT available, STOP and tell the user.
2. Confirm target seif reference is valid
3. Check session state for prior encoding work

## MANDATORY: Session State — Mark Phase Active

> **Agent execution note:** All `mistaber_client` calls below are shown as `python3 -c "..."` bash commands. Run these directly in your terminal — do NOT write standalone Python scripts.

**FIRST THING you must do before any other work in this skill:**

```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_checkpoint
update_checkpoint('corpus-prep', status='in_progress')
"
```

This updates the dashboard to show this phase is active. Failure to call this will leave the session dashboard showing stale phase data.

## MANDATORY: Dashboard State Updates

Throughout this phase, you MUST call the following `mistaber_client` API functions to keep the session dashboard populated in real-time. **Failure to make these calls leaves the dashboard empty and useless for monitoring.**

### Source Chain — Log EVERY Sefaria Fetch
After **every** Sefaria MCP tool call, immediately log it:
```bash
# After get_text:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import log_source_fetch
log_source_fetch('get_text', 'Shulchan Arukh, Yoreh De\'ah {siman}:{seif}', 'primary')
"

# After get_links_between_texts:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import log_source_fetch
log_source_fetch('get_links', '{source_ref} → {target_ref}', 'commentary')
"

# After text_search or english_semantic_search:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import log_source_fetch
log_source_fetch('search', '{search_query}', 'search')
"
```

### Notes — Log Key Milestones
```bash
# At start:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('corpus-prep', 'Starting corpus preparation for {seif_reference}')
"

# After primary text fetched:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('corpus-prep', 'Fetched primary text: {ref} ({word_count} words)')
"

# After commentaries complete:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('corpus-prep', 'Fetched {N} commentaries: {names}')
"

# After derivation chain built:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('corpus-prep', 'Built derivation chain: {chain_depth} levels, {total_sources} sources')
"

# After gap analysis:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('corpus-prep', 'Gap analysis: {gaps_found} gaps identified, {gaps_resolved} resolved')
"

# After artifacts generated:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('corpus-prep', 'Generated artifacts: corpus-report, corpus-sources, corpus-chain, encoding-decisions')
"
```

### Complexity — After Analysis
```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_complexity
update_complexity(
    score=N,  # 1-10 overall complexity
    factors={
        'machloket': N,        # 0-10: Number and complexity of disputes
        'depth': N,            # 0-10: Derivation chain depth
        'chain': N,            # 0-10: Length of source chain
        'crossRefs': N,        # 0-10: Cross-references to other simanim
        'novelPredicates': N,  # 0-10: New predicates needed
    }
)
"
```

### Dependencies — After Identifying Cross-References
```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_dependencies
update_dependencies(
    required=['YD:{siman}:{seif}'],   # Seifim this encoding depends on
    optional=['YD:{other}:{seif}'],   # Related but not required
)
"
```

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

Generate three artifacts in `.mistaber-artifacts/` (a fourth, `encoding-decisions-YD-{siman}-{seif}.yaml`, is generated in Phase H):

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
encoding_decisions_file: "encoding-decisions-YD-{siman}-{seif}.yaml"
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

### Questions: Ask the User Directly

> **MANDATORY: Research BEFORE asking.** Before using `AskUserQuestion`, you MUST:
> 1. Research the topic using Sefaria MCP tools and/or codebase search
> 2. Form your own recommendation based on evidence
> 3. Present the recommended option FIRST in the options list with "(Recommended)" suffix
> 4. Include 1-2 alternative options with brief rationale
>
> Example of a GOOD question:
> ```
> AskUserQuestion: "The Shach (sk 5) suggests 'beheima' here means all domesticated animals based on Chullin 103b context. Should we encode it that way?"
> Options: ["All domesticated kosher animals (cow, sheep, goat) (Recommended)", "Only cattle specifically", "Broader: all kosher land animals"]
> ```
>
> Example of a BAD question:
> ```
> AskUserQuestion: "What does 'beheima' mean here?"
> Options: ["All animals", "Only cattle"]
> ```

**Do NOT generate a YAML file with questions.** Instead, use `AskUserQuestion` to ask the user directly during the workflow. Ask questions as they arise during each phase — not all at the end.

For example, during Phase B (semantic decomposition):
```
AskUserQuestion: "Does 'beheima' in statement s1 include all domesticated animals or only cattle?"
Options: ["All domesticated kosher animals (cow, sheep, goat)", "Only cattle specifically"]
```

During Phase C (machloket detection):
```
AskUserQuestion: "Should we encode the Taz's lenient opinion on bedieved cases?"
Options: ["Yes, encode as interpretation layer", "No, follow strict Mechaber"]
```

Document the user's answers in the structured encoding decisions file (see Phase H below). In the corpus-sources YAML, include a cross-reference:
```yaml
# In corpus-sources-YD-{siman}-{seif}.yaml:
encoding_decisions_file: "encoding-decisions-YD-{siman}-{seif}.yaml"
```

> **Note:** The `decisions` key previously documented here is superseded by the dedicated `encoding-decisions-YD-{siman}-{seif}.yaml` artifact generated in Phase H. All encoding decisions are now recorded in that structured file with full provenance, rationale, and alternative tracking.

## Phase H: Encoding Decision Elicitation

**Purpose:** Systematically surface and document the four interpretive decisions required for every encoding (per Paper Section 4.7).

Before submitting for checkpoint review, you MUST walk through all four decision types using `AskUserQuestion`. Record each answer in `encoding-decisions-YD-{siman}-{seif}.yaml`.

**Decision Types (ALL FOUR MANDATORY):**

### H.1 Event Identification
Ask: "What is the legally salient event in this seif?"
- Present candidate events extracted from the semantic decomposition (Phase B)
- Options should reflect different ways to model the event (e.g., mixture vs. consumption, status vs. action)
- Record: choice, rationale, at least one alternative with rationale for not choosing

### H.2 Feature Selection
Ask: "Which physical features are relevant to the formal representation?"
- Present all candidate features from the text (temperature, species, quantity, vessel type, time)
- Ask which enter the formal model and which are excluded
- Record: included features, excluded features with rationale

### H.3 Category Assignment
Ask: "How should this be classified normatively?"
- Present classification options from commentary analysis (issur vs. sakana, d_oraita vs. d_rabanan)
- If authorities disagree, document BOTH positions as separate decisions
- Record: classification per authority, rationale, alternatives

### H.4 Boundary Cases
Ask: "What boundary cases exist for the sorts involved?"
- Present edge cases from commentary analysis (e.g., does "fish" include shellfish? does "dairy" include plant milk?)
- Record: inclusion/exclusion decisions for each boundary case

**For each decision, record:**
- `id`: Format `ED-{siman}-{seif}-{NNN}` (e.g., `ED-87-3-001`)
- `type`: One of `event_identification`, `feature_selection`, `category_assignment`, `boundary_case`
- `confidence`: `definitive` | `probable` | `debatable`
- `practical_impact`: What practical halachic difference this decision makes
- `question`: The question asked
- `choice`: The chosen approach
- `rationale`: Why this choice was made
- `alternatives`: At least one alternative approach with `not_chosen_because`
- `sources`: Sefaria references supporting the choice

**YAML Schema:**
```yaml
reference: "YD {siman}:{seif}"
session_id: "{from env}"
encoder: "agent"
reviewer: "pending"
date: "{today}"

decisions:
  - id: "ED-{siman}-{seif}-001"
    type: event_identification
    confidence: probable
    practical_impact: "..."
    question: "..."
    choice: "..."
    rationale: "..."
    alternatives:
      - approach: "..."
        not_chosen_because: "..."
    sources: ["sa:yd:{siman}:{seif}"]
    hll_refs: []  # Populated in Phase 2
```

**Dashboard calls:**
- `add_note("corpus-prep", "Encoding decision ED-{id}: {type} — {choice}")` for each decision
- `update_checkpoint()` metadata must include `decisionsCount`

## Checkpoint Criteria

Before requesting human approval, verify:

- [ ] Primary source text accurately fetched (Hebrew + English)
- [ ] All TIER 1 commentaries fetched and classified
- [ ] Derivation chain reaches authoritative source (Torah or explicit rabbinic)
- [ ] All machloket identified with both positions documented
- [ ] No unresolved blocking dependencies on other seifim
- [ ] All ambiguities resolved by asking the user via `AskUserQuestion` tool (NEVER generate question YAML files)
- [ ] All four encoding decision types elicited via Phase H (event identification, feature selection, category assignment, boundary cases)
- [ ] `encoding-decisions-YD-{siman}-{seif}.yaml` generated with at least 4 decisions covering all 4 types
- [ ] All four artifacts generated (report, sources, chain, encoding-decisions)

## MANDATORY: Definition of Done — Self-Validation Checklist

**You MUST verify ALL items below BEFORE calling `update_checkpoint` with `pending_review`.** Do NOT skip any item. If any item fails, fix it before proceeding.

### Protocol Compliance
- [ ] Called `update_checkpoint("corpus-prep", status="in_progress")` at the very start
- [ ] Logged EVERY Sefaria fetch via `log_source_fetch()` — check your source chain count matches your actual fetches
- [ ] Added notes at each milestone via `add_note()`
- [ ] Called `update_complexity()` with accurate scores
- [ ] Called `update_dependencies()` if cross-references were identified
- [ ] Did NOT skip any phase (A through H)
- [ ] Did NOT bypass Sefaria MCP tools (no raw HTTP calls)

### Artifacts
- [ ] `corpus-report-YD-{siman}-{seif}.md` exists in `.mistaber-artifacts/`
- [ ] `corpus-sources-YD-{siman}-{seif}.yaml` exists in `.mistaber-artifacts/`
- [ ] `corpus-chain-YD-{siman}-{seif}.mermaid` exists in `.mistaber-artifacts/`
- [ ] `encoding-decisions-YD-{siman}-{seif}.yaml` exists in `.mistaber-artifacts/`
- [ ] Encoding decisions file contains at least 4 decisions covering all 4 types (`event_identification`, `feature_selection`, `category_assignment`, `boundary_case`)
- [ ] All four artifacts contain valid, non-empty content

### Content Quality
- [ ] Primary text is accurate (Hebrew + English)
- [ ] At least 2 commentaries fetched
- [ ] Derivation chain traces back to Torah/Gemara source
- [ ] Machloket positions identified (if applicable)
- [ ] All ambiguities resolved via `AskUserQuestion` (never generated question YAML files)
- [ ] All four encoding decision types completed in Phase H (event_identification, feature_selection, category_assignment, boundary_case)

### Dashboard Verification
- [ ] Source chain has entries (run `mistaber_client.get_state()` and check `source_chain` is non-empty)
- [ ] Notes have entries (check `notes` is non-empty)
- [ ] Complexity score is set (check `complexity_score > 0`)

## Session State Update

After verifying ALL items above, update state:

```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_phase, update_checkpoint
update_phase('corpus-prep')
update_checkpoint('corpus-prep',
    status='pending_review',
    artifacts=[
        {'path': '.mistaber-artifacts/corpus-report-YD-{siman}-{seif}.md', 'type': 'markdown', 'size': 0},
        {'path': '.mistaber-artifacts/corpus-sources-YD-{siman}-{seif}.yaml', 'type': 'yaml', 'size': 0},
        {'path': '.mistaber-artifacts/corpus-chain-YD-{siman}-{seif}.mermaid', 'type': 'mermaid', 'size': 0},
        {'path': '.mistaber-artifacts/encoding-decisions-YD-{siman}-{seif}.yaml', 'type': 'yaml', 'size': 0},
    ],
    metadata={'decisionsCount': N},  # N = number of encoding decisions recorded
)
"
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
| [HLL Language Reference](https://docs.mistaber.ai/reference/hll-language/) | Complete HLL syntax and directives |
| [Predicate Registry](https://docs.mistaber.ai/reference/predicates/) | All available predicates |
| [World Hierarchy](https://docs.mistaber.ai/explanation/architecture/kripke-implementation/) | Kripke world implementation |
| [Encoding Guidelines](https://docs.mistaber.ai/guidelines/) | Best practices for encoding |
| [Glossary](https://docs.mistaber.ai/explanation/glossary/) | Terms and definitions |
| [Troubleshooting](https://docs.mistaber.ai/getting-started/troubleshooting/) | Common issues and solutions |
| [Detailed Corpus-Prep Docs](https://docs.mistaber.ai/plugin/skills/corpus-prep/) | In-depth skill documentation |
