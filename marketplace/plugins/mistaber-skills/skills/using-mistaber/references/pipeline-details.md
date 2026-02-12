# Mistaber Encoding Pipeline - Detailed Documentation

This document provides comprehensive technical details about each phase of the Mistaber encoding pipeline.

## Pipeline Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         MISTABER ENCODING PIPELINE                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────┐   ┌─────────────┐   ┌─────────────┐   ┌─────────────┐     │
│  │   SEFARIA   │   │   CLAUDE    │   │   CLINGO    │   │    GIT      │     │
│  │   MCP API   │   │   AGENT     │   │   SOLVER    │   │  REPOSITORY │     │
│  └──────┬──────┘   └──────┬──────┘   └──────┬──────┘   └──────┬──────┘     │
│         │                 │                 │                 │             │
│         ▼                 ▼                 ▼                 ▼             │
│  ┌──────────────────────────────────────────────────────────────────┐      │
│  │                      SKILL ORCHESTRATION LAYER                    │      │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────┐│      │
│  │  │ corpus-  │─▶│hll-encode│─▶│ validate │─▶│  review  │─▶│commi││      │
│  │  │   prep   │  │          │  │          │  │          │  │  t  ││      │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──┬──┘│      │
│  │       │CP1          │CP2          │CP3          │CP4        │    │      │
│  └───────┼─────────────┼─────────────┼─────────────┼───────────┼────┘      │
│          │             │             │             │           │            │
│          ▼             ▼             ▼             ▼           ▼            │
│  ┌──────────────────────────────────────────────────────────────────┐      │
│  │                         ARTIFACT LAYER                            │      │
│  │  .mistaber-artifacts/  │  mistaber/ontology/  │  docs/sessions/  │      │
│  └──────────────────────────────────────────────────────────────────┘      │
│                                                                             │
│  ┌──────────────────────────────────────────────────────────────────┐      │
│  │                           HOOK LAYER                              │      │
│  │  phase-gate │ encoding-guard │ git-commit-guard │ checkpoint     │      │
│  └──────────────────────────────────────────────────────────────────┘      │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
                                    ENCODING DATA FLOW

Sefaria API ─────────────────────────────────────────────────────────────────▶
     │
     │  get_text()
     │  get_links()
     │  text_search()
     ▼
┌─────────────┐
│   Hebrew    │
│   Text +    │
│ Commentaries│
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   CORPUS    │────▶│   HLL/ASP   │────▶│  VALIDATED  │────▶│  COMMITTED  │
│   SOURCES   │     │    RULES    │     │   RULES     │     │   ONTOLOGY  │
│   (YAML)    │     │   (.hll)    │     │   (tested)  │     │   (git)     │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
  corpus-sources      seif_N.hll         test-scenarios      git commit
  corpus-report       encoding-report    validation-report   manifest
  corpus-chain        encoding-mapping   validation-results  metadata
```

## Phase 1: Corpus Preparation

### Purpose

Transform raw Sefaria texts into a structured, machine-processable corpus with complete derivation chains and human-answerable questions.

### Input Requirements

| Input | Source | Format |
|-------|--------|--------|
| Target Reference | User | String: "YD {siman}:{seif}" |
| Sefaria Access | MCP Server | API Connection |

### Process Steps

#### Step 1.1: Reference Validation

```python
def validate_reference(ref: str) -> bool:
    """
    Validate halachic reference format.

    Valid formats:
    - "YD 87:3" or "YD:87:3" - Yoreh Deah
    - "OC 242:1" or "OC:242:1" - Orach Chaim
    - "EH 21:5" or "EH:21:5" - Even HaEzer
    - "CM 359:1" or "CM:359:1" - Choshen Mishpat
    """
    pattern = r'^(YD|OC|EH|CM)[:\s](\d+):(\d+)$'
    match = re.match(pattern, ref.strip().upper())
    if not match:
        return False

    chelek, siman, seif = match.groups()

    # Validate ranges (basic sanity checks)
    siman_int = int(siman)
    seif_int = int(seif)

    if chelek == "YD" and (siman_int < 1 or siman_int > 403):
        return False
    if seif_int < 1 or seif_int > 100:
        return False

    return True
```

#### Step 1.2: Primary Text Fetch

```python
def fetch_primary_text(siman: int, seif: int) -> dict:
    """
    Fetch primary Shulchan Aruch text with multiple versions.

    Uses Sefaria MCP tools:
    - mcp__sefaria-texts__get_text
    - mcp__sefaria-texts__get_english_translations
    """
    # Build reference
    ref = f"Shulchan Arukh, Yoreh De'ah {siman}:{seif}"

    # Fetch Hebrew + English
    text_result = sefaria.get_text(ref, version_language="both")

    # Get all available translations
    translations = sefaria.get_english_translations(ref)

    return {
        "reference": ref,
        "hebrew": text_result["he"],
        "english": text_result["text"],
        "translations": translations,
        "metadata": {
            "fetched_at": datetime.now().isoformat(),
            "sefaria_ref": text_result["ref"]
        }
    }
```

#### Step 1.3: Commentary Fetch

```python
REQUIRED_COMMENTARIES = [
    "Shakh on Shulchan Arukh, Yoreh De'ah",  # שך
    "Turei Zahav on Shulchan Arukh, Yoreh De'ah",  # ט"ז
    "Be'er HaGolah on Shulchan Arukh, Yoreh De'ah",
    "Pri Megadim on Shulchan Arukh, Yoreh De'ah",
    "Pitchei Teshuva on Shulchan Arukh, Yoreh De'ah",
    "Kaf HaChaim on Shulchan Arukh, Yoreh De'ah"
]

def fetch_commentaries(siman: int, seif: int) -> list[dict]:
    """
    Fetch all commentaries on the seif.

    Uses: mcp__sefaria-texts__get_links_between_texts
    """
    ref = f"Shulchan Arukh, Yoreh De'ah {siman}:{seif}"

    # Get all links
    links = sefaria.get_links_between_texts(ref, with_text="1")

    commentaries = []
    for link in links:
        if link.get("category") == "Commentary":
            commentaries.append({
                "source": link["ref"],
                "text": link["he"],
                "english": link.get("text", ""),
                "type": link.get("type", "commentary"),
                "index_title": link.get("index_title", "")
            })

    return commentaries
```

#### Step 1.4: Derivation Chain Building

```python
def build_derivation_chain(siman: int, seif: int) -> dict:
    """
    Build complete derivation chain from SA back to Torah.

    Chain structure:
    SA → Beit Yosef → Tur → Rambam → Gemara → Mishnah → Torah
    """
    chain = {
        "levels": [],
        "terminus": None,
        "depth": 0
    }

    # Level 1: Shulchan Aruch
    sa_ref = f"Shulchan Arukh, Yoreh De'ah {siman}:{seif}"
    chain["levels"].append({
        "level": 1,
        "source": "Shulchan Aruch",
        "reference": sa_ref,
        "category": "Halacha"
    })

    # Level 2: Beit Yosef (via links)
    by_ref = f"Beit Yosef, Yoreh De'ah {siman}"
    by_links = sefaria.get_links_between_texts(by_ref)
    chain["levels"].append({
        "level": 2,
        "source": "Beit Yosef",
        "reference": by_ref,
        "category": "Commentary"
    })

    # Level 3: Tur
    tur_ref = f"Tur, Yoreh De'ah {siman}"
    chain["levels"].append({
        "level": 3,
        "source": "Tur",
        "reference": tur_ref,
        "category": "Halacha"
    })

    # Level 4: Rambam (search in Mishneh Torah)
    # Use semantic search to find relevant Rambam
    rambam_results = sefaria.english_semantic_search(
        query=f"milk and meat prohibition",
        filters={"document_categories": ["Mishneh Torah"]}
    )
    if rambam_results:
        chain["levels"].append({
            "level": 4,
            "source": "Rambam",
            "reference": rambam_results[0]["ref"],
            "category": "Halacha"
        })

    # Level 5: Gemara
    gemara_links = [l for l in by_links if "Talmud" in l.get("category", "")]
    if gemara_links:
        chain["levels"].append({
            "level": 5,
            "source": "Gemara",
            "reference": gemara_links[0]["ref"],
            "category": "Talmud"
        })

    # Level 6: Mishnah (from Gemara links)
    # Level 7: Torah (from Mishnah/Gemara links)

    # Determine terminus
    torah_links = [l for l in by_links if l.get("category") == "Tanakh"]
    if torah_links:
        chain["terminus"] = "Torah"
        chain["levels"].append({
            "level": len(chain["levels"]) + 1,
            "source": "Torah",
            "reference": torah_links[0]["ref"],
            "category": "Tanakh"
        })
    else:
        chain["terminus"] = "Rabbinic"

    chain["depth"] = len(chain["levels"])

    return chain
```

#### Step 1.5: Machloket Identification

```python
MACHLOKET_INDICATORS = [
    "ויש אומרים",      # "And some say"
    "יש מי שאומר",     # "There are those who say"
    "ויש חולקים",      # "And some disagree"
    "והרמ\"א",         # "And the Rema"
    "הגה",             # Rema gloss marker
    "יש נוהגים",       # "Some have the custom"
    "ויש להחמיר",      # "One should be stringent"
    "ויש מקילים",      # "Some are lenient"
]

def identify_machloket(text: str, commentaries: list) -> list[dict]:
    """
    Identify disputes in the text and commentaries.
    """
    disputes = []

    # Check main text for indicators
    for indicator in MACHLOKET_INDICATORS:
        if indicator in text:
            disputes.append({
                "type": "textual",
                "indicator": indicator,
                "location": "primary_text",
                "requires_encoding": True
            })

    # Check for Rema glosses (marked with הגה)
    if "הגה" in text:
        disputes.append({
            "type": "mechaber_rema",
            "indicator": "הגה",
            "authorities": ["mechaber", "rema"],
            "requires_encoding": True
        })

    # Check commentaries for dispute markers
    for comm in commentaries:
        comm_text = comm.get("text", "")
        for indicator in MACHLOKET_INDICATORS:
            if indicator in comm_text:
                disputes.append({
                    "type": "commentary",
                    "indicator": indicator,
                    "source": comm["source"],
                    "requires_encoding": True
                })

    return disputes
```

#### Step 1.6: Question Generation

```python
def generate_questions(corpus: dict) -> list[dict]:
    """
    Generate questions for human reviewer based on corpus analysis.
    """
    questions = []

    # Question about scope
    questions.append({
        "id": "q_scope",
        "category": "scope",
        "question": "What is the exact scope of this ruling?",
        "options": [
            "Applies to all cases",
            "Applies only with specific conditions",
            "Has exceptions"
        ],
        "context": corpus["primary"]["hebrew"][:200]
    })

    # Question about madrega
    questions.append({
        "id": "q_madrega",
        "category": "madrega",
        "question": "What is the halachic level of this ruling?",
        "options": [
            "D'oraita (Torah law)",
            "D'rabanan (Rabbinic law)",
            "Minhag (Custom)",
            "Chumra (Stringency)"
        ],
        "context": f"Derivation chain depth: {corpus['chain']['depth']}"
    })

    # Questions for each machloket
    for i, dispute in enumerate(corpus.get("machloket", [])):
        questions.append({
            "id": f"q_machloket_{i}",
            "category": "machloket",
            "question": f"How should we encode the dispute marked by '{dispute['indicator']}'?",
            "options": [
                "Mechaber vs Rema (world split)",
                "Minority vs Majority (note only)",
                "Historical vs Current practice"
            ],
            "context": dispute
        })

    return questions
```

### Output Artifacts

| Artifact | Format | Content |
|----------|--------|---------|
| `corpus-report-YD-{siman}-{seif}.md` | Markdown | Human-readable report |
| `corpus-sources-YD-{siman}-{seif}.yaml` | YAML | Structured source data |
| `corpus-chain-YD-{siman}-{seif}.mermaid` | Mermaid | Derivation chain diagram |
| `corpus-questions-YD-{siman}-{seif}.yaml` | YAML | Questions for human |

### Checkpoint 1 Criteria

The checkpoint requires human verification of:

1. **Source Accuracy**
   - Hebrew text is complete and untruncated
   - English translation is accurate
   - No missing sections

2. **Chain Completeness**
   - Derivation reaches appropriate terminus
   - All intermediary sources cited
   - Links are accurate

3. **Machloket Identification**
   - All disputes identified
   - Authorities correctly attributed
   - Positions clearly stated

4. **Question Answers**
   - All questions answered
   - Ambiguities resolved
   - Edge cases noted

## Phase 2: HLL Encoding

### Purpose

Transform the approved corpus into formal HLL/ASP rules with proper world scoping, predicate usage, and makor chains.

### Input Requirements

| Input | Source | Format |
|-------|--------|--------|
| Approved Corpus | Phase 1 | corpus-sources.yaml |
| Human Answers | Checkpoint 1 | corpus-questions.yaml (answered) |
| Predicate Registry | System | predicate-registry.md |
| World Definitions | System | dsl/worlds/*.hll (compiled to ontology/ by `python -m mistaber.dsl.build`) |

### Process Steps

#### Step 2.1: Statement Extraction

```python
def extract_statements(corpus: dict) -> list[dict]:
    """
    Extract atomic statements from corpus text.

    Each statement represents a single halachic assertion.
    """
    statements = []

    # Parse primary text
    text = corpus["primary"]["hebrew"]
    english = corpus["primary"]["english"]

    # Split by sentence boundaries
    sentence_pattern = r'[.:](?=\s|$)'
    hebrew_sentences = re.split(sentence_pattern, text)
    english_sentences = re.split(sentence_pattern, english)

    for i, (he, en) in enumerate(zip(hebrew_sentences, english_sentences)):
        he = he.strip()
        en = en.strip()
        if not he:
            continue

        statement = {
            "id": f"s{i+1}",
            "hebrew": he,
            "english": en,
            "type": classify_statement(he),
            "authority": determine_authority(he),
            "negation": "אסור" in he or "לא" in he,
            "permission": "מותר" in he or "פטור" in he,
            "obligation": "חייב" in he or "צריך" in he
        }
        statements.append(statement)

    return statements

def classify_statement(text: str) -> str:
    """Classify statement type."""
    if "אסור" in text:
        return "prohibition"
    elif "מותר" in text:
        return "permission"
    elif "חייב" in text:
        return "obligation"
    elif "יש אומרים" in text or "ויש" in text:
        return "dispute"
    elif "מנהג" in text:
        return "custom"
    else:
        return "declarative"

def determine_authority(text: str) -> str:
    """Determine which authority makes this statement."""
    if "הגה" in text:
        return "rema"
    else:
        return "mechaber"
```

#### Step 2.2: Predicate Mapping

```python
PREDICATE_MAP = {
    # Prohibitions
    "prohibition": {
        "pattern": r'אסור\s+(לאכול|לבשל|להנות)',
        "predicate": "issur",
        "arity": 3,
        "template": "issur({action}, {subject}, {level})"
    },

    # Permissions
    "permission": {
        "pattern": r'מותר\s+(לאכול|לבשל|להנות)',
        "predicate": "heter",
        "arity": 2,
        "template": "heter({action}, {subject})"
    },

    # Obligations
    "obligation": {
        "pattern": r'חייב\s+(להפריש|להמתין|לברך)',
        "predicate": "chiyuv",
        "arity": 3,
        "template": "chiyuv({action}, {subject}, {level})"
    },

    # Danger
    "danger": {
        "pattern": r'מפני\s+הסכנה|סכנה',
        "predicate": "sakana",
        "arity": 1,
        "template": "sakana({subject})"
    },

    # Nullification
    "nullification": {
        "pattern": r'בטל\s+בשישים|בטל',
        "predicate": "batel",
        "arity": 2,
        "template": "batel({subject}, {ratio})"
    }
}

def map_to_predicates(statement: dict) -> list[dict]:
    """
    Map a statement to one or more predicates.
    """
    predicates = []
    text = statement["hebrew"]

    for ptype, config in PREDICATE_MAP.items():
        if re.search(config["pattern"], text):
            predicates.append({
                "statement_id": statement["id"],
                "predicate": config["predicate"],
                "arity": config["arity"],
                "template": config["template"],
                "matched_text": re.search(config["pattern"], text).group(0)
            })

    return predicates
```

#### Step 2.3: Rule Generation

```python
def generate_rule(statement: dict, predicates: list, corpus: dict) -> str:
    """
    Generate HLL/ASP rule from statement and predicates.
    """
    siman = corpus["reference"]["siman"]
    seif = corpus["reference"]["seif"]
    stmt_id = statement["id"]

    # Generate rule ID
    topic = statement.get("topic", "rule")
    rule_id = f"r_{siman}_{seif}_{topic}"

    # Determine world scope
    if statement["authority"] == "rema":
        world = "rema"
    elif statement.get("is_disputed"):
        world = "mechaber"
    else:
        world = "base"

    # Build rule
    lines = []

    # Rule declaration
    lines.append(f"rule({rule_id}).")

    # Makor chain
    lines.append(f'makor({rule_id}, sa("yd:{siman}:{seif}")).')
    for source in corpus.get("chain", {}).get("levels", []):
        if source["level"] > 1:
            src_type = source["source"].lower().replace(" ", "_")
            lines.append(f'makor({rule_id}, {src_type}("{source["reference"]}")).')

    # Madrega
    madrega = corpus.get("answers", {}).get("q_madrega", "d_rabanan")
    lines.append(f"madrega({rule_id}, {madrega}).")

    # Scope
    lines.append(f"scope({rule_id}, {world}).")

    # Rule body
    for pred in predicates:
        body = generate_rule_body(pred, statement)
        lines.append(f"asserts({world}, {body}).")

    return "\n".join(lines)

def generate_rule_body(predicate: dict, statement: dict) -> str:
    """Generate the rule body with conditions."""
    pred_name = predicate["predicate"]

    if pred_name == "issur":
        action = extract_action(statement["hebrew"])
        return f"issur({action}, M, {statement.get('level', 'd_rabanan')})) :-\n    condition(M)"

    elif pred_name == "heter":
        action = extract_action(statement["hebrew"])
        return f"heter({action}, M)) :-\n    condition(M)"

    elif pred_name == "sakana":
        return f"sakana(M)) :-\n    condition(M)"

    return f"{pred_name}(M)) :-\n    condition(M)"
```

#### Step 2.4: Machloket Encoding

```python
def encode_machloket(dispute: dict, corpus: dict) -> str:
    """
    Encode a machloket with proper world scoping.
    """
    siman = corpus["reference"]["siman"]
    seif = corpus["reference"]["seif"]
    topic = dispute.get("topic", "dispute")

    lines = []

    # Position A (typically Mechaber)
    if dispute.get("mechaber_position"):
        lines.append(f"% === MECHABER POSITION ===")
        lines.append(f"rule(r_{siman}_{seif}_{topic}_mechaber).")
        lines.append(f'makor(r_{siman}_{seif}_{topic}_mechaber, sa("yd:{siman}:{seif}")).')
        lines.append(f"scope(r_{siman}_{seif}_{topic}_mechaber, mechaber).")
        lines.append("")
        lines.append(f"asserts(mechaber, {dispute['mechaber_predicate']}) :-")
        lines.append(f"    {dispute['condition']}.")

    # Position B (typically Rema)
    if dispute.get("rema_position"):
        lines.append("")
        lines.append(f"% === REMA POSITION ===")
        # Topic-based rule naming: r_rema_{topic}
        lines.append(f"rule(r_rema_{topic}).")
        lines.append(f'makor(r_rema_{topic}, rema("yd:{siman}:{seif}")).')
        lines.append(f"scope(r_rema_{topic}, rema).")
        lines.append("")

        # Override if needed - NEW VALUE is descriptive, not 'invalid'
        if dispute.get("override_mechaber"):
            new_value = dispute.get("new_value", "negated_value")  # e.g., no_sakana
            lines.append(f"override(rema, {dispute['mechaber_predicate']}, {new_value}) :-")
            lines.append(f"    {dispute['condition']}.")
            lines.append("")

        lines.append(f"asserts(rema, {dispute['rema_predicate']}) :-")
        lines.append(f"    {dispute['condition']}.")

    # Machloket marker
    lines.append("")
    lines.append(f"% Machloket marker")
    lines.append(f"machloket({topic}, mechaber, rema, M) :-")
    lines.append(f"    {dispute['condition']}.")

    return "\n".join(lines)
```

#### Step 2.5: Pre-Compilation Validation

```python
def pre_compile_validation(encoding: str) -> dict:
    """
    Validate encoding before checkpoint.
    """
    results = {
        "syntax_valid": True,
        "predicates_valid": True,
        "rules_complete": True,
        "warnings": [],
        "errors": []
    }

    # Check for required elements
    if "rule(" not in encoding:
        results["errors"].append("No rule declarations found")
        results["rules_complete"] = False

    if "makor(" not in encoding:
        results["errors"].append("No makor chains found")
        results["rules_complete"] = False

    if "scope(" not in encoding:
        results["errors"].append("No scope declarations found")
        results["rules_complete"] = False

    # Check for unknown predicates
    known_predicates = load_predicate_registry()
    for match in re.finditer(r'(\w+)\([^)]+\)', encoding):
        pred = match.group(1)
        if pred not in known_predicates and pred not in ["rule", "makor", "madrega", "scope"]:
            results["warnings"].append(f"Unknown predicate: {pred}")

    # Check for unsafe variables
    for line in encoding.split("\n"):
        if ":-" in line:
            head_vars = set(re.findall(r'\b([A-Z]\w*)\b', line.split(":-")[0]))
            body_vars = set(re.findall(r'\b([A-Z]\w*)\b', line.split(":-")[1]))
            unsafe = head_vars - body_vars
            if unsafe:
                results["errors"].append(f"Unsafe variables: {unsafe} in {line[:50]}")
                results["syntax_valid"] = False

    return results
```

### Output Artifacts

| Artifact | Format | Content |
|----------|--------|---------|
| `seif_{seif}.lp` | ASP/Prolog | The actual encoding |
| `encoding-report-YD-{siman}-{seif}.md` | Markdown | Encoding decisions report |
| `encoding-mapping-YD-{siman}-{seif}.yaml` | YAML | Statement-to-rule mapping |
| `encoding-validation-YD-{siman}-{seif}.yaml` | YAML | Pre-validation results |

### Checkpoint 2 Criteria

1. **Predicate Correctness**
   - All predicates used correctly per registry
   - Arity matches specification
   - Arguments properly typed

2. **World Scoping**
   - Base rules truly universal
   - Mechaber/Rema splits correct
   - Overrides properly implemented

3. **Makor Completeness**
   - Every rule has makor chain
   - Chain reaches appropriate terminus
   - All sources accurate

4. **Statement Coverage**
   - Every statement mapped to rule(s)
   - No orphan statements
   - No invented rules

## Phase 3: Validation

### Purpose

Verify the encoding compiles, passes semantic checks, and behaves correctly through comprehensive testing.

### Validation Stages

#### Stage A: Compilation

```python
def validate_compilation(encoding_path: Path) -> dict:
    """
    Validate HLL compilation and ASP grounding.
    """
    results = {
        "hll_valid": False,
        "asp_grounds": False,
        "satisfiable": False,
        "errors": []
    }

    # HLL syntax check
    try:
        hll_parser = HLLParser()
        ast = hll_parser.parse(encoding_path.read_text())
        results["hll_valid"] = True
    except ParseError as e:
        results["errors"].append(f"HLL parse error: {e}")
        return results

    # ASP grounding
    try:
        ctl = clingo.Control()
        ctl.load(str(encoding_path))
        ctl.load("mistaber/ontology/core/worlds.lp")
        ctl.ground([("base", [])])
        results["asp_grounds"] = True
    except RuntimeError as e:
        results["errors"].append(f"Grounding error: {e}")
        return results

    # Satisfiability
    def on_model(model):
        results["satisfiable"] = True

    ctl.solve(on_model=on_model)

    if not results["satisfiable"]:
        results["errors"].append("UNSAT: No valid answer sets")

    return results
```

#### Stage B: Semantic Validation

```python
def validate_semantics(encoding_path: Path) -> dict:
    """
    Run semantic validation checks.
    """
    results = {
        "disjointness": True,
        "madrega_consistency": True,
        "world_inheritance": True,
        "makor_integrity": True,
        "warnings": [],
        "errors": []
    }

    encoding = encoding_path.read_text()

    # Disjointness: issur and heter should not both hold for same subject
    # (This is checked by running test queries)

    # Madrega consistency
    for rule_id in re.findall(r'rule\((\w+)\)', encoding):
        madrega_matches = re.findall(f'madrega\\({rule_id},\\s*(\\w+)\\)', encoding)
        makor_matches = re.findall(f'makor\\({rule_id},\\s*torah\\(', encoding)

        if madrega_matches:
            madrega = madrega_matches[0]
            if madrega == "d_oraita" and not makor_matches:
                results["madrega_consistency"] = False
                results["errors"].append(f"Rule {rule_id} is d_oraita but has no Torah source")

    # World inheritance
    # Verify base rules don't accidentally scope to specific worlds
    for match in re.finditer(r'scope\((\w+),\s*(\w+)\)', encoding):
        rule_id, world = match.groups()
        if world == "base":
            # Check that base rules are truly universal
            specific_world_usage = re.search(f'asserts\\((mechaber|rema|gra),.*{rule_id}', encoding)
            if specific_world_usage:
                results["warnings"].append(f"Base-scoped rule {rule_id} may not be universal")

    # Makor integrity
    for rule_id in re.findall(r'rule\((\w+)\)', encoding):
        if not re.search(f'makor\\({rule_id},', encoding):
            results["makor_integrity"] = False
            results["errors"].append(f"Rule {rule_id} has no makor")

    return results
```

#### Stage C: Behavioral Testing

```python
def run_behavioral_tests(encoding_path: Path, test_scenarios: list) -> dict:
    """
    Execute test scenarios against the encoding.
    """
    results = {
        "total": len(test_scenarios),
        "passed": 0,
        "failed": 0,
        "errors": [],
        "details": []
    }

    # Initialize engine
    engine = MistaberEngine(Path("mistaber/ontology"))

    for scenario in test_scenarios:
        try:
            # Setup facts
            facts = "\n".join(scenario["setup"])

            # Run query
            query_result = engine.query(
                scenario["query"],
                world=scenario["world"],
                additional_facts=facts
            )

            # Check expectation
            actual = bool(query_result)
            expected = scenario["expected"]

            if actual == expected:
                results["passed"] += 1
                status = "PASS"
            else:
                results["failed"] += 1
                status = "FAIL"
                results["errors"].append({
                    "test": scenario["id"],
                    "expected": expected,
                    "actual": actual,
                    "query": scenario["query"]
                })

            results["details"].append({
                "id": scenario["id"],
                "status": status,
                "expected": expected,
                "actual": actual
            })

        except Exception as e:
            results["failed"] += 1
            results["errors"].append({
                "test": scenario["id"],
                "error": str(e)
            })

    return results
```

#### Stage D: Machloket Verification

```python
def verify_machloket(encoding_path: Path, disputes: list) -> dict:
    """
    Verify machloket encodings work correctly.
    """
    results = {
        "verified": [],
        "failed": [],
        "missing": []
    }

    engine = MistaberEngine(Path("mistaber/ontology"))

    for dispute in disputes:
        topic = dispute["topic"]

        # Check machloket marker exists
        marker_query = f"machloket({topic}, A, B, M)"
        marker_result = engine.query(marker_query)

        if not marker_result:
            results["missing"].append(topic)
            continue

        # Check each position is derivable in correct world
        mechaber_holds = engine.query(
            dispute["mechaber_test"],
            world="mechaber"
        )

        rema_holds = engine.query(
            dispute["rema_test"],
            world="rema"
        )

        # Check positions don't cross-contaminate
        mechaber_in_rema = engine.query(
            dispute["mechaber_test"],
            world="rema"
        )

        if mechaber_holds and rema_holds and not mechaber_in_rema:
            results["verified"].append({
                "topic": topic,
                "mechaber": "correct",
                "rema": "correct",
                "isolation": "correct"
            })
        else:
            results["failed"].append({
                "topic": topic,
                "mechaber_holds": mechaber_holds,
                "rema_holds": rema_holds,
                "cross_contamination": mechaber_in_rema
            })

    return results
```

### Output Artifacts

| Artifact | Format | Content |
|----------|--------|---------|
| `validation-report-YD-{siman}-{seif}.md` | Markdown | Validation summary |
| `validation-results-YD-{siman}-{seif}.yaml` | YAML | Detailed results |
| `test-scenarios-YD-{siman}-{seif}.yaml` | YAML | Test definitions |
| `performance-metrics-YD-{siman}-{seif}.yaml` | YAML | Performance data |

### Checkpoint 3 Criteria

1. **All Tests Pass**
   - Positive tests: 100%
   - Negative tests: 100%
   - Edge cases: 100%
   - Machloket: 100%

2. **No Regressions**
   - Existing tests still pass
   - No unexpected behavior changes

3. **Performance Acceptable**
   - Query time < 1s
   - Memory usage reasonable

## Phase 4: Review

### Purpose

Assemble comprehensive review package for final human approval before commit.

### Review Package Components

1. **Executive Summary**
   - Quick overview of encoding
   - Key metrics
   - Checkpoint status

2. **Source Verification**
   - Original Hebrew text
   - English translation
   - Multiple translation comparison
   - Derivation chain diagram

3. **Encoding Review**
   - Complete HLL code
   - Rule-by-rule analysis
   - Statement-to-rule mapping
   - World inheritance diagram

4. **Validation Evidence**
   - Test results summary
   - Sample query results
   - Performance metrics

5. **Checklists**
   - Halachic accuracy (H1-H8)
   - Technical accuracy (T1-T8)
   - Quality (Q1-Q6)

### Checkpoint 4 Criteria

1. **Halachic Checklist Complete**
   - All H1-H8 items verified
   - No outstanding concerns

2. **Technical Checklist Complete**
   - All T1-T8 items verified
   - No code quality issues

3. **Interactive Testing Done**
   - Sample queries tested
   - Results match expectations

4. **Final Approval Given**
   - Human explicitly approves
   - Or provides revision feedback

## Phase 5: Commit

### Purpose

Finalize and commit the approved encoding to the repository.

### Commit Process

1. **Pre-Commit Verification**
   - All checkpoints cleared
   - Final validation pass

2. **File Organization**
   - Encoding in correct location
   - Manifest updated
   - Metadata created

3. **Session Archive**
   - All artifacts preserved
   - README generated
   - Checksums recorded

4. **Git Operations**
   - Files staged
   - Commit message generated
   - Commit created

5. **Post-Commit**
   - Progress updated
   - Session cleaned up
   - Next steps suggested

### No Checkpoint

The commit phase has no checkpoint - it executes only after all prior checkpoints are approved.

## Hook System

### Hook Types

| Hook | Event | Purpose |
|------|-------|---------|
| phase-gate | PreToolUse(Write) | Block premature file writes |
| encoding-guard | PreToolUse(Write) | Validate HLL before save |
| git-commit-guard | PreToolUse(Bash) | Block commits without approval |
| checkpoint-enforcement | Stop | Remind about pending checkpoints |
| sefaria-logger | PostToolUse(MCP) | Log all Sefaria fetches |

### Hook Implementation

```json
{
  "hooks": [
    {
      "matcher": "Write",
      "event": "PreToolUse",
      "type": "prompt",
      "prompt": "Check session state. Block if writing .lp without corpus approval.",
      "timeout": 30
    },
    {
      "matcher": "Bash.*git commit",
      "event": "PreToolUse",
      "type": "prompt",
      "prompt": "Check all checkpoints approved before allowing commit.",
      "timeout": 30
    }
  ]
}
```

## Error Handling

### Common Errors and Recovery

| Error | Cause | Recovery |
|-------|-------|----------|
| Sefaria fetch failed | Network/API | Retry with backoff |
| Parse error in HLL | Syntax mistake | Show line/column, suggest fix |
| UNSAT encoding | Logical contradiction | Analyze minimal UNSAT core |
| Test failure | Encoding bug | Show expected vs actual |
| Checkpoint timeout | Human delay | Session resumption |

### Session Recovery

Sessions can be resumed from any point:

```python
def resume_session(session_file: Path) -> str:
    """Resume encoding session from last checkpoint."""
    session = yaml.safe_load(session_file.read_text())

    current_phase = session["current_phase"]
    checkpoints = session["checkpoints"]

    # Find last completed checkpoint
    for phase in ["commit", "review", "validate", "hll-encode", "corpus-prep"]:
        if checkpoints.get(phase, {}).get("status") == "approved":
            return f"Resume from {phase} checkpoint"

    return "Start from beginning"
```

## Performance Considerations

### Optimization Strategies

1. **Incremental Validation**
   - Only revalidate changed rules
   - Cache grounding results

2. **Parallel Testing**
   - Run independent tests in parallel
   - Use test batching

3. **Lazy Loading**
   - Load ontology modules on demand
   - Cache Sefaria responses

### Resource Limits

| Resource | Limit | Action if Exceeded |
|----------|-------|-------------------|
| Query time | 5s | Timeout + warning |
| Memory | 512MB | Fail + suggest optimization |
| Test count | 1000 | Batch execution |
| Session duration | 24h | Auto-checkpoint |
