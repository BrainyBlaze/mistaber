---
name: using-mistaber
description: You MUST use this skill when working with the Mistaber halachic encoding system. Use when the user asks "how does encoding work", "what is the workflow", "explain the pipeline", "encoding overview", "how to encode halacha", "what are the steps", "start encoding", "encode seif", "prepare corpus", or when starting any encoding project. Provides the complete Mistaber encoding pipeline with checkpoint requirements.
---

# Mistaber Encoding Pipeline

## Architecture

**YOU (the main agent) drive the pipeline directly.** Do NOT spawn sub-agents for the encoding workflow. Execute each phase yourself, pausing for human approval at every checkpoint.

Only spawn Task sub-agents for:
- Heavy Sefaria research (fetching many commentaries, building derivation chains)
- Codebase exploration (finding predicate definitions, existing encodings)

## DSL-First Architecture

**`dsl/` is the sole source of truth. `ontology/` is 100% generated output.**

- Write `.hll` (Halachic Logic Language) source files in `mistaber/dsl/`
- Run `python -m mistaber.dsl.build` to compile `.hll` → `.lp` in `ontology/`
- NEVER write directly to `ontology/` — the `ontology-guard` hook will block it
- NEVER edit `base.yaml` manually — it is auto-generated from `@declare`/`@sort`/`@enum` directives

### File Organization

| What | Where to Write | Compiles To |
|------|---------------|-------------|
| Sort definitions | `dsl/schema/sorts.hll` | `ontology/schema/sorts.lp` |
| Predicate declarations | `dsl/base/*.hll` or `dsl/schema/*.hll` | `ontology/base/*.lp` |
| World-specific rules | `dsl/worlds/{world}.hll` | `ontology/worlds/{world}.lp` |
| Corpus encodings | `dsl/corpus/yd_{siman}/base.hll` | `ontology/corpus/yd_{siman}/base.lp` |
| Interpretations | `dsl/interpretations/{commentator}.hll` | `ontology/interpretations/{commentator}.lp` |
| Engine rules | `dsl/engine/*.hll` | `ontology/engine/*.lp` |

### HLL Directives

HLL extends ASP with halacha-specific directives. Key directives include:
- `@sort`, `@subsort`, `@declare`, `@enum` — Define vocabulary (auto-registered in base.yaml)
- `@world_def` — Define a world and its parent(s)
- `@endorses` — Mark a world's independent affirmation of an inherited position
- `@interpretation` — Encode commentator modifications to rules
- `@show` — Control ASP output visibility (replaces `#show`)
- `@encoding_note` — Attach rationale notes for documentation

See `hll-encode` skill for the complete directive reference.

## Sefaria MCP Tools

Before starting corpus preparation, load Sefaria tools:

```
ToolSearch query: "sefaria"
```

This makes all Sefaria MCP tools available: `get_text`, `get_links_between_texts`, `text_search`, `english_semantic_search`, `clarify_name_argument`, etc.

## Encoding Decision Framework (Paper Section 4.7)

Encoding halachic rules requires interpretive decisions at every step. The system treats these decisions as scholarly contributions: documented, reviewed, and versioned.

**Four mandatory decision types per seif:**
1. Event identification — What is the legally salient event?
2. Feature selection — Which physical features enter the formal representation?
3. Category assignment — How is the prohibition classified normatively?
4. Boundary cases — What does each sort include/exclude?

**Each decision records:** choice, rationale, alternatives considered, confidence level, practical impact, and cross-references to HLL rules.

**Enforcement:** corpus-prep elicits decisions → hll-encode cross-references them → validate checks completeness → review audits each one → commit archives everything.

## Protocol Enforcement — MANDATORY

### Before Every Phase
1. **Read the skill** for the upcoming phase — do NOT rely on memory
2. **Read session state** via `mistaber_client.get_state()` to verify preconditions are met
3. **Verify previous phase DoD** — if the previous phase's checkpoint is not `approved`, STOP
4. **Mark phase active** immediately via `update_checkpoint(phase, status="in_progress")`

### During Every Phase
1. **Log every Sefaria fetch** via `mistaber_client.log_source_fetch(tool, reference, category)`
2. **Log milestone notes** via `mistaber_client.add_note(phase, note)` — at least 3-5 notes per phase
3. **Follow the skill exactly** — do not skip steps, reorder phases, or omit API calls
4. **Do NOT bypass hooks** — if a hook blocks you, fix the root cause, don't work around it

### Before Every Checkpoint
1. **Run the DoD checklist** from the phase's skill — verify every item is checked
2. **Include artifacts list** in `update_checkpoint()` — paths, types, sizes
3. **Include phase-specific metadata** (test_results, compile_results, rulesCount, worlds, checklistProgress)
4. **Verify dashboard data** — call `get_state()` and confirm source_chain/notes/complexity are populated
5. **Present to user** via `AskUserQuestion` — never auto-approve

### Self-Validation Protocol
Before ANY operation, ask yourself:
- "Does this operation match what the skill specifies?"
- "Am I calling all required `mistaber_client` functions?"
- "Am I skipping any steps?"

If the answer to any of these is uncertain, RE-READ the skill and follow it literally.

## The Five Phases

### Phase 1: Corpus Preparation

```python
# MANDATORY: Mark phase as in_progress IMMEDIATELY
mistaber_client.update_checkpoint("corpus-prep", status="in_progress")
```

**Invoke skill:** `mistaber:corpus-prep`

You execute this skill directly. It guides you through:
1. Validate seif reference with Sefaria
2. Fetch primary text (Hebrew + English)
3. Fetch commentaries (Shach, Taz, etc.)
4. Build derivation chain
5. Identify machloket
6. Generate artifacts

> **At every checkpoint:** Research your artifacts, form a recommendation, and present it as the first option marked "(Recommended)". Never ask without context.

**CHECKPOINT 1 — Update state, then STOP and ask the user:**

```python
# MANDATORY: Verify DoD before checkpoint
# - Source chain has entries? Check.
# - Notes logged at each milestone? Check.
# - Complexity score set? Check.
# - Dependencies identified? Check.
# - All artifacts exist? Check.

mistaber_client.update_phase("corpus-prep")
mistaber_client.update_checkpoint("corpus-prep",
    status="pending_review",
    artifacts=[
        {"path": ".mistaber-artifacts/corpus-report-YD-{siman}-{seif}.md", "type": "markdown", "size": 0},
        {"path": ".mistaber-artifacts/corpus-sources-YD-{siman}-{seif}.yaml", "type": "yaml", "size": 0},
        {"path": ".mistaber-artifacts/corpus-chain-YD-{siman}-{seif}.mermaid", "type": "mermaid", "size": 0},
        {"path": ".mistaber-artifacts/encoding-decisions-YD-{siman}-{seif}.yaml", "type": "yaml", "size": 0},
    ],
    metadata={"decisionsCount": N},
)
```

**Research first:** Before presenting the checkpoint question, review all artifacts generated in this phase and summarize key findings. Present recommended action as the first option.

Use `AskUserQuestion` to ask:
> "I've prepared the corpus for {seif}. Please review:
> - Source accuracy
> - Commentary completeness
> - Derivation chain validity
>
> Do you approve this corpus for encoding?"

**DO NOT proceed until the user explicitly approves.**

```python
# After user approves:
mistaber_client.update_checkpoint("corpus-prep", status="approved")
```

---

### Phase 2: HLL Encoding

```python
# MANDATORY: Mark phase as in_progress IMMEDIATELY
mistaber_client.update_checkpoint("hll-encode", status="in_progress")
```

**Invoke skill:** `mistaber:hll-encode`

1. Map statements to predicates
2. Write `.hll` source files in `dsl/corpus/` and `dsl/worlds/`
3. Use HLL directives (`@sort`, `@declare`, `@world_def`, etc.) for vocabulary
4. Encode machloket with overrides
5. Attach makor chains
6. Run `python -m mistaber.dsl.build` to compile to `ontology/`

**CHECKPOINT 2 — Update state, then STOP and ask the user:**

```python
# MANDATORY: Verify DoD before checkpoint
# - Notes logged? Check. Metadata includes rulesCount + worlds? Check.

mistaber_client.update_phase("hll-encode")
mistaber_client.update_checkpoint("hll-encode",
    status="pending_review",
    artifacts=[...],
    metadata={"rulesCount": N, "worlds": [...]},
)
```

**Research first:** Before presenting the checkpoint question, review all artifacts generated in this phase and summarize key findings. Present recommended action as the first option.

Use `AskUserQuestion` to ask:
> "I've encoded the rules for {seif}. Please review:
> - Predicate correctness
> - World scoping accuracy
> - Machloket representation
>
> Do you approve this encoding for validation?"

**DO NOT proceed until the user explicitly approves.**

```python
# After user approves:
mistaber_client.update_checkpoint("hll-encode", status="approved")
```

---

### Phase 3: Validation

```python
# MANDATORY: Mark phase as in_progress IMMEDIATELY
mistaber_client.update_checkpoint("validate", status="in_progress")
```

**Invoke skill:** `mistaber:validate`

1. Run `python -m mistaber.dsl.build` (if not already done in Phase 2)
2. Verify compilation succeeds (dsl/ → ontology/)
3. Run `mistaber analyze` tests
4. Check satisfiability
5. Verify machloket detection

**CHECKPOINT 3 — Update state, then STOP and ask the user:**

```python
# MANDATORY: Verify DoD before checkpoint
# - test_results and compile_results included? Check.

mistaber_client.update_phase("validate")
mistaber_client.update_checkpoint("validate",
    status="pending_review",
    artifacts=[...],
    test_results={"passed": N, "failed": M, "skipped": S},
    compile_results={"status": "SAT"},
)
```

**Research first:** Before presenting the checkpoint question, review all artifacts generated in this phase and summarize key findings. Present recommended action as the first option.

Use `AskUserQuestion` to ask:
> "Validation complete:
> - Compilation: {status}
> - Tests: {passed}/{total}
>
> Do you approve for review?"

**DO NOT proceed until the user explicitly approves.**

```python
# After user approves:
mistaber_client.update_checkpoint("validate", status="approved")
```

---

### Phase 4: Review

```python
# MANDATORY: Mark phase as in_progress IMMEDIATELY
mistaber_client.update_checkpoint("review", status="in_progress")
```

**Invoke skill:** `mistaber:review`

1. Assemble review package
2. Present checklists

**CHECKPOINT 4 — Update state, then STOP and ask the user:**

```python
# MANDATORY: Verify DoD before checkpoint
# - Checklist progress in metadata? Check.

mistaber_client.update_phase("review")
mistaber_client.update_checkpoint("review",
    status="pending_review",
    artifacts=[...],
    metadata={"checklistProgress": {"completed": N, "total": M}},
)
```

**Research first:** Before presenting the checkpoint question, review all artifacts generated in this phase and summarize key findings. Present recommended action as the first option.

Use `AskUserQuestion` to ask:
> "Final review ready. Do you give approval to commit?"

**DO NOT proceed until the user explicitly approves.**

```python
# After user approves:
mistaber_client.update_checkpoint("review", status="approved")
```

---

### Phase 5: Commit

```python
# MANDATORY: Mark phase as in_progress IMMEDIATELY
mistaber_client.update_checkpoint("commit", status="in_progress")
```

**Invoke skill:** `mistaber:commit`

Only after all 4 checkpoints are approved.

> **CRITICAL — Worktree Paths:** The commit skill archives artifacts and stages files for git. All file operations (copying artifacts, `git add`, `git commit`) MUST target the session worktree, not the main repo root. The commit skill explains how to resolve the worktree path from session state. Read it carefully before proceeding.

## Critical Rules

1. **YOU drive the pipeline** — do not spawn an encoding agent or orchestrator
2. **STOP at every checkpoint** — wait for explicit human "yes" / "approved"
3. **One seif at a time** — small, reviewable units
4. **Use ToolSearch for Sefaria** — load tools before corpus prep
5. **Sub-agents for research only** — heavy Sefaria fetches, codebase searches
6. **Populate the dashboard** — log source fetches, add notes, set complexity, update dependencies
7. **Verify DoD before checkpoints** — run the self-validation checklist from the phase skill
8. **Never auto-approve** — always use `AskUserQuestion` at checkpoints
9. **Read the skill before each phase** — do not rely on memory or prior context
10. **Write `.hll` to `dsl/`, never `.lp` to `ontology/`** — the build pipeline compiles HLL source to ASP output
11. **Use ALL applicable HLL directives** — `@declare` for new predicates, `@sort`/`@enum` for new types, `@encoding_note` for rationale, `@constraint` for integrity rules, `@show` in test files. See the Directive Selection Guide in hll-encode skill.

## Skill Invocation Triggers

| Phrase | Skill |
|--------|-------|
| "prepare corpus", "fetch sources" | corpus-prep |
| "encode rules", "write HLL" | hll-encode |
| "validate", "run tests" | validate |
| "review", "prepare review" | review |
| "commit", "finalize" | commit |
| "build", "compile HLL" | (run `python -m mistaber.dsl.build`) |

## Session State

The workflow maintains state via the API client (`mistaber_client`). Read state with `mistaber_client.get_state()`. Update with `mistaber_client.update_phase()` and `mistaber_client.update_checkpoint()`.

Environment variables are pre-configured: `MISTABER_SESSION_ID`, `MISTABER_API_TOKEN`, `MISTABER_API_BASE`.

## Main Documentation Links

| Resource | Description |
|----------|-------------|
| [HLL Language Reference](https://docs.mistaber.ai/reference/hll-language/) | Complete HLL syntax |
| [Predicate Registry](https://docs.mistaber.ai/reference/predicates/) | All available predicates |
| [Encoding Guidelines](https://docs.mistaber.ai/guidelines/) | Best practices |
| [Glossary](https://docs.mistaber.ai/explanation/glossary/) | Terms and definitions |
