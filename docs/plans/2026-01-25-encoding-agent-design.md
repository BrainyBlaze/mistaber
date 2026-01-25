# Mistaber Encoding Agent Design

**Date:** 2026-01-25
**Status:** Approved
**Author:** Claude (with human collaboration)

## Executive Summary

This document specifies a comprehensive AI agent skill set for systematically encoding halacha into the Mistaber formal reasoning system. The design emphasizes:

- **Human supervision at every step** via checkpoint-based workflow
- **Single seif granularity** for tractable validation
- **Complete source attribution** with full derivation chains
- **Multi-world dispute modeling** using Kripke semantics
- **Workflow violation prevention** through comprehensive hooks

## 1. Overview

### 1.1 Goals

1. Encode entire halacha into Mistaber's HLL (Halachic Logic Language)
2. Ensure human expert validates every encoding decision
3. Maintain complete source traceability (makor chains)
4. Represent all machloket (disputes) across halachic authorities
5. Prevent workflow violations through automated enforcement

### 1.2 Design Principles

| Principle | Implementation |
|-----------|----------------|
| Human supervision | 4 mandatory checkpoints requiring explicit approval |
| Single seif granularity | One seif per encoding cycle |
| Complete source attribution | Every rule traced via makor chain |
| Multi-world disputes | All opinions encoded with Kripke semantics |
| Violation prevention | 7 hooks enforce phase ordering |
| Comprehensive artifacts | Structured reports at each checkpoint |
| Resumable sessions | State persisted in `.mistaber-session.yaml` |

### 1.3 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    ENCODING PIPELINE                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │   SKILL 1    │───▶│   SKILL 2    │───▶│   SKILL 3    │       │
│  │ corpus-prep  │    │ hll-encode   │    │  validate    │       │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘       │
│         │                   │                   │                │
│    [CHECKPOINT]        [CHECKPOINT]        [CHECKPOINT]          │
│    Human reviews       Human reviews       Human reviews         │
│    source chain        encoded rules       test results          │
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐                           │
│  │   SKILL 4    │───▶│   SKILL 5    │                           │
│  │   review     │    │   commit     │                           │
│  └──────┬───────┘    └──────────────┘                           │
│         │                                                        │
│    [CHECKPOINT]                                                  │
│    Final approval                                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Skills Specification

### 2.1 Skill 1: Corpus Preparation (`mistaber:corpus-prep`)

**Purpose:** Fetch and organize source texts from Sefaria, build complete derivation chain for a single seif.

#### Phases

**Phase A: Reference Resolution & Validation**
- Validate reference format via `clarify_name_argument()`
- Get structural context via `get_text_or_category_shape()`
- Check prior encoding state (what's already encoded)
- Identify dependencies on other seifim

**Phase B: Primary Source Extraction**
- Fetch primary text (Hebrew + all English translations)
- Linguistic analysis (key terms, ambiguous phrases)
- Semantic decomposition (atomic statements)
- Cross-reference detection

**Phase C: Commentary Layer (Adaptive Depth)**
- Discover all commentaries via `get_links_between_texts()`
- Tier-based fetching:
  - TIER 1 (Always): Shach, Taz, Rema
  - TIER 2 (Standard): Pri Megadim, Chochmat Adam
  - TIER 3 (Extended): Pitchei Teshuva, Darchei Teshuva
  - TIER 4 (Modern): Yalkut Yosef, Mishnah Berurah
- Classify commentary type (clarification, qualification, dispute, etc.)
- Machloket detection and mapping

**Phase D: Derivation Chain (Recursive)**
- Build chain: SA → Tur → Rambam → Gemara → Mishnah → Torah
- Loop detection and cycle handling
- Chain completeness verification
- Makor chain assembly in ASP format

**Phase E: Semantic Enrichment**
- Concept extraction and topic lookup
- Semantic search for related material
- Dictionary lookups for technical terms
- Cross-siman dependency mapping
- Shiur and measurement extraction
- Temporal and contextual condition identification

**Phase F: Gap Analysis**
- Ontology coverage check (predicates exist?)
- World coverage check (worlds exist for opinions?)
- Prerequisite verification
- Complexity scoring (LOW/MEDIUM/HIGH)

**Phase G: Report Generation**
- `corpus-report-YD-XX-Y.md` (Human review document)
- `corpus-sources-YD-XX-Y.yaml` (Machine-readable)
- `corpus-chain-YD-XX-Y.mermaid` (Visual derivation)
- `corpus-questions-YD-XX-Y.yaml` (Questions for human)

#### Checkpoint Criteria
- [ ] Primary source text accurate and complete
- [ ] Commentary layer sufficient for all opinions
- [ ] Derivation chain reaches authoritative sources
- [ ] All machloket properly identified
- [ ] No blocking dependencies unresolved
- [ ] Questions answered or deferred with reason

---

### 2.2 Skill 2: HLL Encoding (`mistaber:hll-encode`)

**Purpose:** Transform approved corpus into HLL/ASP rules with proper world scoping and source attribution.

#### Phases

**Phase A: Encoding Context Initialization**
- Load approved corpus (sources, statements, makor chain)
- Load ontology context (predicates, sorts, worlds)
- Load encoding templates
- Initialize rule ID generator (`r_{siman}_{seif}_{topic}_{seq}`)

**Phase B: Statement-to-Rule Transformation**
For each atomic statement:
1. Statement classification (ISSUR, HETER, CHIYUV, DEFINITION, etc.)
2. Predicate selection (match to base.yaml)
3. Argument mapping (entities → variables/constants)
4. Condition extraction (IF/WHEN → rule body)
5. Madrega assignment (d_oraita, d_rabanan, minhag, chumra)

**Phase C: World-Scoped Rule Generation**
- Scope decision tree:
  - Universal ruling → `base` world
  - Mechaber/Rema split → respective worlds
  - Commentary dispute → interpretation layer
- Generate base world rules (shared ground)
- Generate Mechaber world rules (Sefardi)
- Generate Rema world rules (Ashkenazi + overrides)
- Generate commentary-level interpretations
- Generate Tier 3 world rules (modern authorities)

**Phase D: Machloket Encoding**
For each identified machloket:
1. Structure: topic, positions, reasoning, practical difference
2. Generate opposing rules per world
3. Generate `machloket/4` marker
4. Documentation with source links

**Phase E: Context & Exception Handling**
- Context-sensitive rules (normal, bedieved, hefsed, shaat hadchak)
- Exception encoding (NAF for "unless" clauses)
- Safek handling (d_oraita l'chumra, d_rabanan l'kula)

**Phase F: Makor Chain Attachment**
- Attach primary makor to each rule
- Attach chain makor (derivation path)
- Verify completeness

**Phase G: Static Validation (Pre-Compile)**
- Syntax validation
- Predicate validation (exists, arity, sorts)
- Directive validation (@world, @rule, @makor, @madrega)
- World consistency
- Cross-reference validation

**Phase H: Output Generation**
- `mistaber/ontology/corpus/yd_XX/seif_Y.lp` (HLL rules)
- `encoding-report-YD-XX-Y.md` (Human review)
- `encoding-mapping-YD-XX-Y.yaml` (Statement→Rule traceability)
- `encoding-validation-YD-XX-Y.yaml` (Pre-compile results)

#### Checkpoint Criteria
- [ ] All atomic statements have corresponding rules
- [ ] Predicates correctly chosen and applied
- [ ] World scoping accurate
- [ ] Machloket properly encoded
- [ ] Makor chain complete
- [ ] Madrega levels correct
- [ ] Pre-compile validation passes

---

### 2.3 Skill 3: Validation (`mistaber:validate`)

**Purpose:** Compile rules, run semantic checks, generate and execute test scenarios.

#### Phases

**Phase A: Compilation Validation**
- HLL compilation via `compile_hll()`
- ASP grounding test with Clingo
- Satisfiability check (UNSAT → contradictory rules)

**Phase B: Semantic Validation**
- Disjointness verification (no basar+chalav food)
- Madrega consistency (d_oraita has Torah source)
- World inheritance verification
- Makor chain integrity

**Phase C: Behavioral Testing**
- Generate test scenarios from corpus
- Positive tests (should trigger rule)
- Negative tests (should not trigger)
- Edge cases
- Machloket verification (both positions derivable)
- Regression testing (all existing tests pass)
- Context sensitivity testing

**Phase D: Query Verification**
- Engine API testing (ask, query, compare, explain)
- Derivation chain testing
- Performance testing

**Phase E: Validation Report**
- `validation-report-YD-XX-Y.md`
- `validation-results-YD-XX-Y.yaml`
- `test-scenarios-YD-XX-Y.yaml`
- `performance-metrics-YD-XX-Y.yaml`

#### Checkpoint Criteria
- [ ] Compilation successful
- [ ] All semantic checks pass
- [ ] Generated tests pass
- [ ] Machloket verification correct
- [ ] No regression failures
- [ ] Performance acceptable

---

### 2.4 Skill 4: Review (`mistaber:review`)

**Purpose:** Assemble comprehensive review package for final human approval.

#### Review Package Contents

1. **Executive Summary**
   - Seif reference and topic
   - Rules encoded (count, worlds, complexity)
   - Machloket summary
   - Validation status

2. **Source Verification**
   - Original Hebrew text
   - English translation
   - Derivation chain visualization
   - Commentary excerpts

3. **Encoding Review**
   - Full HLL code with highlighting
   - Statement→Rule traceability
   - World inheritance diagram
   - Machloket encoding details

4. **Validation Evidence**
   - Test results
   - Query examples with outputs
   - Derivation tree samples

5. **Questions & Concerns**
   - Open questions from all phases
   - Agent uncertainty flags
   - Recommended follow-up

#### Checklists

**Halachic Accuracy:**
- [ ] Encoding accurately represents SA's ruling
- [ ] All conditions captured
- [ ] Exceptions properly encoded
- [ ] Madrega correct
- [ ] Machloket positions accurate
- [ ] Makor chain accurate
- [ ] Context-sensitive rules correct
- [ ] Aligns with practical psak

**Technical Accuracy:**
- [ ] Predicates used correctly
- [ ] Variables scoped properly
- [ ] NAF used appropriately
- [ ] World inheritance leveraged
- [ ] Override mechanism correct
- [ ] Style conventions followed
- [ ] Comments explain logic
- [ ] Rule IDs follow convention

#### Interactive Query Testing
Provide interface for human to test queries and verify behavior.

#### Checkpoint Criteria
- [ ] Halachic accuracy checklist complete
- [ ] Technical accuracy checklist complete
- [ ] Interactive queries behave as expected
- [ ] All questions answered or documented
- [ ] Ready for permanent inclusion

---

### 2.5 Skill 5: Commit (`mistaber:commit`)

**Purpose:** Finalize and commit approved encoding to repository.

#### Phases

**Phase A: Pre-Commit Verification**
- Verify all checkpoints cleared
- Final validation run
- Metadata finalization (timestamp, reviewer, version)

**Phase B: File Organization**
```
mistaber/ontology/corpus/
└── yd_XX/
    ├── manifest.yaml
    ├── seif_Y.lp
    ├── seif_Y_test.yaml
    └── seif_Y_metadata.yaml
```
- Update index files
- Archive session artifacts to `docs/encoding-sessions/`

**Phase C: Git Operations**
- Stage files
- Generate commit message (conventional commits format)
- Commit

**Phase D: Post-Commit**
- Update progress tracking
- Clean up session state
- Generate next steps (suggest next seif)
- Summary report with corpus coverage

---

## 3. Hooks Specification

### 3.1 Hook Summary

| # | Hook Name | Event | Purpose | Action |
|---|-----------|-------|---------|--------|
| 1 | session-init | SessionStart | Load workflow state | Inform |
| 2 | phase-gate | PreToolUse (Write/Edit) | Enforce phase ordering | BLOCK |
| 3 | encoding-guard | PreToolUse (Write *.lp) | Validate HLL content | BLOCK |
| 4 | sefaria-logger | PreToolUse (Sefaria MCP) | Log source chain | Log |
| 5 | validation-handler | PostToolUse (pytest) | Parse results | Update |
| 6 | checkpoint-enforcement | Stop | Ensure approvals | Warn |
| 7 | git-commit-guard | PreToolUse (git commit) | Require review | BLOCK |

### 3.2 Hook 1: Session Initialization

**Event:** SessionStart
**Purpose:** Load workflow state, inject context about current phase and pending checkpoints.

Reads `.mistaber-session.yaml` and injects:
- Current phase
- Target seif
- Pending checkpoints
- Workflow rules reminder

### 3.3 Hook 2: Phase Gate Enforcement

**Event:** PreToolUse (Write, Edit)
**Purpose:** Prevent out-of-order writes to ontology files.

Blocks:
- Writing `.lp` files before corpus-prep approved
- Writing to `corpus/` before validation approved

### 3.4 Hook 3: HLL Encoding Guard

**Event:** PreToolUse (Write *.lp)
**Purpose:** Validate HLL content before writing.

Checks:
- @world directive valid
- @makor present for normative predicates
- @madrega present for issur/heter
- All predicates registered in base.yaml

### 3.5 Hook 4: Sefaria Source Chain Logger

**Event:** PreToolUse (Sefaria MCP tools)
**Purpose:** Log all source fetches to corpus-sources.yaml.

Tracks:
- Tool name
- Reference
- Timestamp
- Chain depth

### 3.6 Hook 5: Validation Result Handler

**Event:** PostToolUse (Bash pytest/compile)
**Purpose:** Parse test results, update session state.

Actions:
- Parse pytest output (passed/failed counts)
- Update checkpoint status
- Block progression on failure

### 3.7 Hook 6: Checkpoint Enforcement

**Event:** Stop
**Purpose:** Ensure checkpoints addressed before session end.

Checks:
- Pending review checkpoints → generate report reminder
- In-progress work → document for resumption

### 3.8 Hook 7: Git Commit Guard

**Event:** PreToolUse (git commit)
**Purpose:** Require review approval before committing ontology changes.

Blocks commits to ontology if review checkpoint not approved.

---

## 4. Session State

### 4.1 State File: `.mistaber-session.yaml`

```yaml
current_phase: hll-encode
target_seif: "YD:88:1"
started: 2026-01-25T10:00:00Z
checkpoints:
  corpus-prep:
    status: approved
    approved_by: human
    timestamp: 2026-01-25T10:30:00Z
    artifacts:
      - corpus-report-YD-88-1.md
      - corpus-sources-YD-88-1.yaml
  hll-encode:
    status: pending_review
    artifacts:
      - path: corpus/yd_88/seif_1.lp
        rules_count: 12
        worlds: [base, mechaber, rema, ashk_mb]
  validate:
    status: not_started
  review:
    status: not_started
source_chain:
  - ref: "Shulchan Arukh, Yoreh De'ah 88:1"
    fetched: true
    timestamp: 2026-01-25T10:05:00Z
  - ref: "Shach on Shulchan Arukh, Yoreh De'ah 88:1"
    fetched: true
    timestamp: 2026-01-25T10:07:00Z
complexity_score: 6
questions_pending: 2
```

---

## 5. Plugin Structure

```
mistaber-encoding-plugin/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   ├── corpus-prep/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   ├── examples/
│   │   └── scripts/
│   ├── hll-encode/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   ├── examples/
│   │   └── scripts/
│   ├── validate/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   ├── examples/
│   │   └── scripts/
│   ├── review/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   └── scripts/
│   ├── commit/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   └── scripts/
│   └── workflow-guide/
│       ├── SKILL.md
│       └── references/
├── hooks/
│   ├── session-init.yaml
│   ├── phase-gate.yaml
│   ├── encoding-guard.yaml
│   ├── sefaria-logger.yaml
│   ├── validation-handler.yaml
│   ├── checkpoint-enforcement.yaml
│   ├── git-commit-guard.yaml
│   └── scripts/
├── agents/
│   └── encoding-orchestrator.md
└── templates/
    ├── session-state.yaml
    ├── corpus-report.md
    ├── encoding-report.md
    ├── validation-report.md
    └── review-package.md
```

---

## 6. Artifact Flow Summary

```
INPUT                    SKILL                   OUTPUT (for Human Review)
─────                    ─────                   ─────────────────────────
Seif reference    ──▶    corpus-prep     ──▶    corpus-report.md
                                                 corpus-sources.yaml
                                                 corpus-chain.mermaid

Approved corpus   ──▶    hll-encode      ──▶    seif_N.lp (draft)
                                                 encoding-report.md
                                                 encoding-mapping.yaml

Encoded rules     ──▶    validate        ──▶    validation-report.md
                                                 test-scenarios.yaml

Validated rules   ──▶    review          ──▶    review-package.md
                                                 (interactive queries)

Approved package  ──▶    commit          ──▶    git commit
                                                 progress update
```

---

## 7. Violation Prevention Matrix

| Violation | Hook | Detection | Action |
|-----------|------|-----------|--------|
| Write HLL without corpus prep | phase-gate | Check session state | BLOCK |
| Missing @makor | encoding-guard | Parse content | BLOCK |
| Unknown predicate | encoding-guard | Check base.yaml | BLOCK |
| Wrong world scope | encoding-guard | Validate @world | BLOCK |
| Commit without validation | git-commit-guard | Check session state | BLOCK |
| Commit without review | git-commit-guard | Check session state | BLOCK |
| Skip checkpoint | checkpoint-enforcement | Check on Stop | WARN |
| Unfetched source | sefaria-logger | Track fetches | LOG |
| Test failure | validation-handler | Parse pytest | Update state |
| Session abandon | checkpoint-enforcement | Check pending work | WARN |

---

## 8. Implementation Roadmap

### Phase 1: Core Skills
1. Create plugin structure
2. Implement corpus-prep skill
3. Implement hll-encode skill
4. Implement validate skill

### Phase 2: Review & Commit
5. Implement review skill
6. Implement commit skill
7. Create workflow-guide overview skill

### Phase 3: Hooks
8. Implement all 7 hooks
9. Create hook scripts
10. Test hook interactions

### Phase 4: Templates & Polish
11. Create report templates
12. Create example artifacts
13. Write reference documentation
14. End-to-end testing

---

## 9. Success Criteria

1. **Functional:** Complete encoding of one siman (e.g., YD 88) using the workflow
2. **Safety:** No workflow violations possible (all blocked by hooks)
3. **Traceability:** Every rule traceable to sources
4. **Validation:** All encoded rules pass automated tests
5. **Usability:** Human can efficiently review and approve at each checkpoint
6. **Resumability:** Sessions can be paused and resumed without data loss

---

## Appendix A: Sefaria MCP Tools Reference

| Tool | Purpose | Usage |
|------|---------|-------|
| `get_text` | Fetch text by reference | Primary source retrieval |
| `get_english_translations` | Get all translations | Multi-version comparison |
| `get_links_between_texts` | Find cross-references | Derivation chain, commentaries |
| `text_search` | Full-text search | Find related passages |
| `english_semantic_search` | Conceptual similarity | Edge case discovery |
| `search_in_book` | Search within text | Focused lookup |
| `search_in_dictionaries` | Term lookup | Technical vocabulary |
| `get_topic_details` | Topic information | Concept mapping |
| `clarify_name_argument` | Reference validation | Input validation |
| `get_text_or_category_shape` | Structure info | Navigation context |

---

## Appendix B: HLL Quick Reference

### Directives
```
@world(world_name)     - Specify target world
@rule(rule_id)         - Unique rule identifier
@makor([sources])      - Source citations (REQUIRED for normative)
@madrega(level)        - Obligation level
```

### Source Types
```
sa("yd:88:1")          - Shulchan Aruch
rambam("...")          - Mishneh Torah
tur("...")             - Arba'ah Turim
gemara("...")          - Talmud Bavli
mishnah("...")         - Mishnah
torah("...")           - Chumash
shach("...")           - Siftei Kohen
taz("...")             - Turei Zahav
```

### Madrega Levels
```
d_oraita    - Biblical (strongest)
d_rabanan   - Rabbinic
minhag      - Custom
chumra      - Stringency (weakest)
```

### World Hierarchy
```
base
├── mechaber → sefardi_yo
├── rema → ashk_mb, ashk_ah
└── gra → ashk_ah
```
