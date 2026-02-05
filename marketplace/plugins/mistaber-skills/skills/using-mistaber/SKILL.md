---
name: using-mistaber
description: You MUST use this skill when working with the Mistaber halachic encoding system. Use when the user asks "how does encoding work", "what is the workflow", "explain the pipeline", "encoding overview", "how to encode halacha", "what are the steps", "start encoding", or when starting any encoding project. Provides the complete Mistaber encoding pipeline with checkpoint requirements and skill invocation guidance.
---

# Mistaber Encoding Workflow Guide

## Overview

The Mistaber encoding pipeline transforms halachic source texts into formal logical rules through a supervised, checkpoint-based workflow. This guide explains the complete process.

## Pipeline Architecture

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
│    [CHECKPOINT 1]      [CHECKPOINT 2]      [CHECKPOINT 3]        │
│    Human reviews       Human reviews       Human reviews         │
│    source chain        encoded rules       test results          │
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐                           │
│  │   SKILL 4    │───▶│   SKILL 5    │                           │
│  │   review     │    │   commit     │                           │
│  └──────┬───────┘    └──────────────┘                           │
│         │                                                        │
│    [CHECKPOINT 4]                                                │
│    Final approval                                                │
└─────────────────────────────────────────────────────────────────┘
```

## The Five Skills

### Skill 1: Corpus Preparation (`mistaber:corpus-prep`)

**Purpose:** Fetch and organize source texts from Sefaria, build complete derivation chain.

**Key Activities:**
- Validate seif reference
- Fetch primary text (Hebrew + English)
- Fetch commentaries (Shach, Taz, etc.)
- Build derivation chain (SA → Tur → Rambam → Gemara → Torah)
- Identify machloket (disputes)
- Generate questions for human

**Artifacts Produced:**
- `corpus-report-YD-{siman}-{seif}.md`
- `corpus-sources-YD-{siman}-{seif}.yaml`
- `corpus-chain-YD-{siman}-{seif}.mermaid`
- `corpus-questions-YD-{siman}-{seif}.yaml`

**Checkpoint 1:** Human reviews source chain, answers questions, approves corpus.

---

### Skill 2: HLL Encoding (`mistaber:hll-encode`)

**Purpose:** Transform approved corpus into HLL/ASP rules with proper world scoping.

**Key Activities:**
- Map statements to predicates
- Generate base world rules (universal)
- Generate world-specific rules (Mechaber, Rema)
- Encode machloket with override mechanism
- Attach makor chains to all rules
- Pre-compile validation

**Artifacts Produced:**
- Updates to `mistaber/ontology/corpus/yd_{siman}/base.lp` (shared definitions)
- Updates to `mistaber/ontology/worlds/*.lp` (world-specific rules)
- `encoding-report-YD-{siman}-{seif}.md`
- `encoding-mapping-YD-{siman}-{seif}.yaml`
- `encoding-validation-YD-{siman}-{seif}.yaml`

**Checkpoint 2:** Human reviews encoded rules, verifies world scoping, approves encoding.

---

### Skill 3: Validation (`mistaber:validate`)

**Purpose:** Compile rules, run semantic checks, execute test scenarios.

**Key Activities:**
- HLL compilation
- ASP grounding test
- Satisfiability check (SAT/UNSAT)
- Semantic validation (disjointness, inheritance)
- Generated test execution
- Machloket verification
- Regression testing

**Artifacts Produced:**
- `validation-report-YD-{siman}-{seif}.md`
- `validation-results-YD-{siman}-{seif}.yaml`
- `test-scenarios-YD-{siman}-{seif}.yaml`
- `performance-metrics-YD-{siman}-{seif}.yaml`

**Checkpoint 3:** Human reviews test results, verifies all tests pass, approves validation.

---

### Skill 4: Review (`mistaber:review`)

**Purpose:** Assemble comprehensive review package for final human approval.

**Key Activities:**
- Assemble executive summary
- Present source verification
- Display encoded rules with highlighting
- Show validation evidence
- Present halachic accuracy checklist
- Present technical accuracy checklist
- Enable interactive query testing

**Artifacts Produced:**
- `review-package-YD-{siman}-{seif}.md`

**Checkpoint 4:** Human completes both checklists, tests queries, gives final approval.

---

### Skill 5: Commit (`mistaber:commit`)

**Purpose:** Finalize and commit approved encoding to repository.

**Key Activities:**
- Verify all checkpoints cleared
- Final validation run
- Organize files
- Update manifest
- Archive session artifacts
- Create git commit
- Update progress tracking
- Suggest next steps

**Artifacts Produced:**
- Git commit
- Updated manifest
- Archived session
- Progress update

**No checkpoint:** Commit is the final action after all approvals.

## Checkpoint Requirements

### What Checkpoints Enforce

| Checkpoint | Blocks Until |
|------------|--------------|
| 1 (Corpus) | Human approves source chain and answers questions |
| 2 (Encode) | Human approves rule encoding and world scoping |
| 3 (Validate) | Human approves test results (all pass) |
| 4 (Review) | Human completes both checklists |

### Checkpoint Flow

```
corpus-prep ─── CHECKPOINT 1 ──► hll-encode ─── CHECKPOINT 2 ──►
                    │                                │
                    ▼                                ▼
           "Approve corpus?"              "Approve encoding?"
                    │                                │
                   YES                              YES
                    │                                │
                    ▼                                ▼
              Continue                          Continue

validate ─── CHECKPOINT 3 ──► review ─── CHECKPOINT 4 ──► commit
                 │                            │
                 ▼                            ▼
        "Approve tests?"          "Final approval?"
                 │                            │
                YES                          YES
                 │                            │
                 ▼                            ▼
            Continue                     COMMIT!
```

## Starting an Encoding Session

### Step 1: Invoke Corpus Preparation

```
User: "Prepare corpus for YD 88:1"
```

This invokes the `corpus-prep` skill, which will:
1. Validate the reference
2. Fetch texts from Sefaria
3. Build derivation chain
4. Generate artifacts
5. Request checkpoint approval

### Step 2: Review and Approve Corpus

Review the generated artifacts:
- Check source accuracy
- Answer questions
- Verify derivation chain

```
User: "Approved - corpus looks correct"
```

### Step 3: Continue Through Pipeline

Each subsequent skill is invoked after approval:

```
User: "Encode the rules"         → hll-encode skill
User: "Run validation"           → validate skill
User: "Prepare review"           → review skill
User: "Commit the encoding"      → commit skill
```

## Session State

The workflow maintains state via the API client (`mistaber_client`). The client is
configured through environment variables: `MISTABER_SESSION_ID`, `MISTABER_API_TOKEN`,
`MISTABER_API_BASE`.

Read current state with `mistaber_client.get_state()`, which returns:

```python
{
    "current_phase": "hll-encode",
    "target_seif": "YD:88:1",
    "started": "2026-01-25T10:00:00Z",
    "checkpoints": {
        "corpus-prep": {
            "status": "approved",
            "approved_by": "human",
            "timestamp": "2026-01-25T10:30:00Z",
        },
        "hll-encode": {"status": "pending_review"},
        "validate":   {"status": "not_started"},
        "review":     {"status": "not_started"},
    },
}
```

Update state with `mistaber_client.update_phase(phase_name)` and
`mistaber_client.update_checkpoint(checkpoint_name, data)`.

### Session Resumption

If a session is interrupted:

```
User: "Resume encoding YD 88:1"
```

The system reads session state via `mistaber_client.get_state()` and continues from the current phase.

## Workflow Violations

The hook system prevents workflow violations:

| Violation | Prevention |
|-----------|------------|
| Writing .lp without corpus approval | phase-gate hook BLOCKS |
| Missing @makor in rules | encoding-guard hook BLOCKS |
| Unknown predicate | encoding-guard hook BLOCKS |
| Commit without validation | git-commit-guard hook BLOCKS |
| Commit without review | git-commit-guard hook BLOCKS |
| Skip checkpoint | checkpoint-enforcement hook WARNS |

## Work Unit: Single Seif

The encoding pipeline works on **one seif at a time**:

- Small enough for thorough review
- Large enough to be meaningful
- Natural halachic unit
- Clear boundaries

**Example Work Units:**
- YD 87:1 (Beheima + Chalav)
- YD 87:3 (Dag Bechalav)
- YD 88:1 (Bitul Shishim)

## Handling Machloket

When encoding disputes:

1. **Corpus-prep** identifies all positions
2. **HLL-encode** creates:
   - World-specific rules for each position
   - Override mechanism for disagreements
   - `machloket/4` marker predicate
3. **Validate** verifies both positions are derivable
4. **Review** presents side-by-side comparison

## Artifacts Summary

| Phase | Human Review Artifacts | Machine Artifacts |
|-------|----------------------|-------------------|
| Corpus | corpus-report.md | corpus-sources.yaml |
| Encode | encoding-report.md | seif_N.lp |
| Validate | validation-report.md | test-scenarios.yaml |
| Review | review-package.md | - |
| Commit | - | git commit |

## Quick Reference

### Skill Invocation Triggers

| Phrase | Skill |
|--------|-------|
| "prepare corpus", "fetch sources" | corpus-prep |
| "encode rules", "write HLL" | hll-encode |
| "validate", "run tests" | validate |
| "review", "prepare review" | review |
| "commit", "finalize" | commit |

### Checkpoint Approval Phrases

| Phrase | Effect |
|--------|--------|
| "approved", "looks good", "correct" | Approve checkpoint |
| "needs changes", "incorrect" | Request revision |
| "question about X" | Discussion before approval |

## Additional Resources

### Reference Files

- **`references/pipeline-details.md`** - Detailed pipeline documentation
- **`references/artifact-formats.md`** - Artifact format specifications

### Related Skills

- **corpus-prep** - Detailed corpus preparation
- **hll-encode** - Detailed encoding guidance
- **validate** - Detailed validation guidance
- **review** - Detailed review guidance
- **commit** - Detailed commit guidance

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
| [Detailed Workflow Guide](https://brainyblaze.github.io/mistraber/plugin/skills/workflow-guide/) | In-depth skill documentation |
