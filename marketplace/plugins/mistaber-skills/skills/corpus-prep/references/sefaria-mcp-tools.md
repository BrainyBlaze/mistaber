# Sefaria MCP Tools Reference

Complete reference for all Sefaria MCP tools used in corpus preparation.

## Text Retrieval Tools

### get_text

Retrieves the actual text content from a specific reference.

**Parameters:**
- `reference` (required): Specific text reference (e.g., "Genesis 1:1", "Berakhot 2a", "Shulchan Arukh, Yoreh De'ah 88:1")
- `version_language` (optional): Which language version to retrieve
  - `"source"` - Hebrew/Aramaic only
  - `"english"` - English translation only
  - `"both"` - Both source and English
  - omit for all available versions

**Usage Example:**
```python
# Get SA text with both Hebrew and English
text = mcp__sefaria_texts__get_text(
    reference="Shulchan Arukh, Yoreh De'ah 88:1",
    version_language="both"
)
```

**Response Structure:**
```json
{
  "ref": "Shulchan Arukh, Yoreh De'ah 88:1",
  "heRef": "שולחן ערוך יורה דעה פח:א",
  "text": "English text...",
  "he": "Hebrew text...",
  "versions": [...]
}
```

### get_english_translations

Retrieves all available English translations for a specific reference.

**Parameters:**
- `reference` (required): Specific text reference

**Usage Example:**
```python
translations = mcp__sefaria_texts__get_english_translations(
    reference="Shulchan Arukh, Yoreh De'ah 88:1"
)
```

**When to Use:**
- Comparing translation quality for ambiguous passages
- Finding the clearest rendering of technical terms
- Verifying translation accuracy against Hebrew

### get_links_between_texts

Finds all cross-references and connections to a specific text passage.

**Parameters:**
- `reference` (required): Specific text reference
- `with_text` (optional): Whether to include actual text content
  - `"0"` - Links only (faster)
  - `"1"` - Links with text content (slower but more useful)

**Usage Example:**
```python
# Get all links with text content
links = mcp__sefaria_texts__get_links_between_texts(
    reference="Shulchan Arukh, Yoreh De'ah 88:1",
    with_text="1"
)
```

**Response Categories:**
- `Commentary` - Commentaries on this text
- `Quotation` - Texts quoting this passage
- `Reference` - Cross-references
- `Tanakh`, `Talmud`, `Midrash` - Source categories

**Critical for:**
- Building derivation chains
- Discovering commentaries
- Finding related passages

## Search Tools

### text_search

Full-text search across the entire Jewish library.

**Parameters:**
- `query` (required): Search terms (Hebrew/Aramaic preferred for better results)
- `filters` (optional): Category paths to limit scope
- `size` (optional): Maximum results (default: 10)

**Usage Example:**
```python
# Search for basar bechalav in Yoreh Deah
results = mcp__sefaria_texts__text_search(
    query="בשר בחלב",
    filters=["Halakhah/Shulchan Arukh/Yoreh Deah"],
    size=20
)
```

**Search Tips:**
- Hebrew/Aramaic searches are more reliable than English
- If no results, try fewer words
- Use category filters to narrow scope

### search_in_book

Search within a specific book or work.

**Parameters:**
- `query` (required): Search terms
- `book_name` (required): Exact name of the book
- `size` (optional): Maximum results (default: 10)

**Usage Example:**
```python
# Search within Shulchan Arukh Yoreh Deah
results = mcp__sefaria_texts__search_in_book(
    query="נותן טעם לפגם",
    book_name="Shulchan Arukh, Yoreh De'ah",
    size=15
)
```

### english_semantic_search

Semantic similarity search on English text embeddings.

**Parameters:**
- `query` (required): English search query (phrases work best)
- `filters` (optional): Metadata filters
  - `document_categories`: e.g., ["Mishnah", "Talmud"]
  - `authors`: e.g., ["Rashi", "Rambam"]
  - `eras`: "Tannaim", "Amoraim", "Geonim", "Rishonim", "Acharonim", "Contemporary"
  - `topics`: e.g., ["halakhah", "aggadah"]

**Usage Example:**
```python
# Find conceptually related passages
related = mcp__sefaria_texts__english_semantic_search(
    query="prohibition of cooking meat and milk Torah commandment repeated three times",
    filters={
        "document_categories": ["Halakhah", "Talmud"],
        "eras": ["Rishonim", "Acharonim"]
    }
)
```

**When to Use:**
- Finding related concepts across different texts
- Discovering edge cases not found by keyword search
- Exploring thematic connections

### search_in_dictionaries

Search within Jewish reference dictionaries.

**Parameters:**
- `query` (required): Term to look up (Hebrew/Aramaic preferred)

**Usage Example:**
```python
# Look up technical term
definition = mcp__sefaria_texts__search_in_dictionaries(
    query="נותן טעם"
)
```

**Dictionaries Searched:**
- Jastrow
- Klein Dictionary
- BDB (Brown-Driver-Briggs)
- Comprehensive Aramaic Lexicon

## Metadata Tools

### get_topic_details

Retrieves detailed information about a topic in Jewish thought.

**Parameters:**
- `topic_slug` (required): Topic identifier (e.g., "moses", "sabbath", "meat-and-milk")
- `with_links` (optional): Include related topics
- `with_refs` (optional): Include text references tagged with this topic

**Usage Example:**
```python
topic = mcp__sefaria_texts__get_topic_details(
    topic_slug="meat-and-milk",
    with_links=True,
    with_refs=True
)
```

**Returns:**
- Topic description
- Related topics
- Tagged text passages
- Category hierarchy

### clarify_name_argument

Validates and autocompletes text names, references, topics, and authors.

**Parameters:**
- `name` (required): Partial or complete name to validate
- `limit` (optional): Maximum suggestions
- `type_filter` (optional): Filter by type ("ref", "Topic", "Collection")

**Usage Example:**
```python
# Validate a seif reference
validation = mcp__sefaria_texts__clarify_name_argument(
    name="Yoreh De'ah 88:1",
    type_filter="ref"
)
```

**Critical for:**
- Validating user-provided references
- Finding canonical reference format
- Autocompleting partial references

### get_text_or_category_shape

Retrieves hierarchical structure of texts or categories.

**Parameters:**
- `name` (required): Text title or category name

**Usage Example:**
```python
# Get structure of a siman
structure = mcp__sefaria_texts__get_text_or_category_shape(
    name="Shulchan Arukh, Yoreh De'ah 88"
)
```

**Returns:**
- Number of sections/seifim
- Chapter structure
- Book organization

### get_text_catalogue_info

Retrieves bibliographic and structural information for a text.

**Parameters:**
- `title` (required): Title of the text or work

**Usage Example:**
```python
info = mcp__sefaria_texts__get_text_catalogue_info(
    title="Shulchan Arukh, Yoreh De'ah"
)
```

**Returns:**
- Author information
- Era/period
- Categories
- Commentary list
- Structure metadata

### clarify_search_path_filter

Converts a book name into a proper search filter path.

**Parameters:**
- `book_name` (required): Name of the book

**Usage Example:**
```python
filter_path = mcp__sefaria_texts__clarify_search_path_filter(
    book_name="Shulchan Arukh, Yoreh De'ah"
)
# Returns: "Halakhah/Shulchan Arukh/Yoreh Deah"
```

## Calendar Tool

### get_current_calendar

Provides current Jewish calendar information.

**Parameters:** None

**Usage Example:**
```python
calendar = mcp__sefaria_texts__get_current_calendar()
```

**Returns:**
- Hebrew date
- Parasha of the week
- Holidays
- Daily learning schedule

## Manuscript Tools

### get_available_manuscripts

Retrieves manuscript metadata for a text reference.

**Parameters:**
- `reference` (required): Text reference

**Usage Example:**
```python
manuscripts = mcp__sefaria_texts__get_available_manuscripts(
    reference="Mishnah Berakhot 1:1"
)
```

### get_manuscript_image

Downloads a manuscript image.

**Parameters:**
- `image_url` (required): URL of the manuscript image
- `manuscript_title` (optional): Title for the manuscript

## Tool Usage Patterns for Corpus Preparation

### Pattern 1: Initial Reference Validation

```python
# 1. Validate reference format
validation = mcp__sefaria_texts__clarify_name_argument(
    name="YD 88:1", type_filter="ref"
)

# 2. Get canonical reference
canonical_ref = validation["completions"][0]["text"]

# 3. Get structural context
structure = mcp__sefaria_texts__get_text_or_category_shape(
    name="Shulchan Arukh, Yoreh De'ah 88"
)
```

### Pattern 2: Complete Source Fetch

```python
# 1. Get primary text with translations
text = mcp__sefaria_texts__get_text(
    reference=canonical_ref,
    version_language="both"
)

# 2. Get all available English translations
translations = mcp__sefaria_texts__get_english_translations(
    reference=canonical_ref
)

# 3. Get all links (commentaries, sources)
links = mcp__sefaria_texts__get_links_between_texts(
    reference=canonical_ref,
    with_text="1"
)
```

### Pattern 3: Commentary Tier Fetching

```python
# TIER 1: Always fetch
for commentary in ["Shakh", "Taz"]:
    comm_text = mcp__sefaria_texts__get_text(
        reference=f"{commentary} on Shulchan Arukh, Yoreh De'ah 88:1",
        version_language="both"
    )

# TIER 2: If needed
for commentary in ["Pri Megadim", "Chochmat Adam"]:
    # Check if link exists first
    if commentary_exists_in_links(links, commentary):
        comm_text = mcp__sefaria_texts__get_text(...)
```

### Pattern 4: Derivation Chain Building

```python
def build_chain(ref, visited=set()):
    if ref in visited:
        return {"loop_detected": True}
    visited.add(ref)

    links = mcp__sefaria_texts__get_links_between_texts(
        reference=ref, with_text="1"
    )

    # Filter for source links (Talmud, Mishnah, Torah)
    sources = filter_source_links(links)

    chain = []
    for source in sources:
        chain.append({
            "ref": source["ref"],
            "text": source["text"],
            "children": build_chain(source["ref"], visited)
        })

    return chain
```

### Pattern 5: Technical Term Lookup

```python
# For each technical term in the text
terms = ["נותן טעם", "שישים", "בטל"]
definitions = {}

for term in terms:
    result = mcp__sefaria_texts__search_in_dictionaries(query=term)
    definitions[term] = result
```

## Error Handling

### Common Errors

**Reference Not Found:**
```python
# Handle gracefully
try:
    text = mcp__sefaria_texts__get_text(reference=ref)
except Exception as e:
    if "not found" in str(e).lower():
        # Try alternative reference format
        validation = mcp__sefaria_texts__clarify_name_argument(name=ref)
```

**No Results in Search:**
```python
results = mcp__sefaria_texts__text_search(query=query)
if not results or len(results) == 0:
    # Try Hebrew term
    # Try fewer words
    # Try broader filter
```

**Rate Limiting:**
- Add delays between requests if fetching many texts
- Batch related requests where possible
- Cache responses for reuse

## Logging Requirements

All Sefaria tool calls must be logged to `corpus-sources.yaml`:

```yaml
source_chain:
  - tool: get_text
    ref: "Shulchan Arukh, Yoreh De'ah 88:1"
    timestamp: "2026-01-25T10:05:00Z"
    success: true

  - tool: get_links_between_texts
    ref: "Shulchan Arukh, Yoreh De'ah 88:1"
    timestamp: "2026-01-25T10:05:30Z"
    success: true
    links_found: 47
```

This logging is enforced by the `sefaria-logger` hook.
