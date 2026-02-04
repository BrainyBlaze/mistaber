---
name: commit
description: This skill should be used when the user asks to "commit encoding", "finalize encoding", "save encoding", "complete encoding", "commit rules", or when the review checkpoint has been approved. Provides comprehensive guidance for Phase 5 of the encoding pipeline - finalizing and committing approved encoding to the repository.
---

# Commit Skill

## Purpose

Finalize approved encoding by organizing files, updating indices, creating git commit, and preparing for the next encoding cycle.

## Prerequisites

Before invoking this skill:
1. Review checkpoint MUST be approved
2. Human has verified both checklists
3. Verify via `mistaber_client.get_state()` that `review` status is `approved`
4. All validation tests passing

> **Environment:** The API client is configured via environment variables:
> `MISTABER_SESSION_ID`, `MISTABER_API_TOKEN`, `MISTABER_API_BASE`

## Phase A: Pre-Commit Verification

### Step 1: Verify All Checkpoints Cleared

```python
session = mistaber_client.get_state()

required_checkpoints = ['corpus-prep', 'hll-encode', 'validate', 'review']
for checkpoint in required_checkpoints:
    status = session['checkpoints'][checkpoint]['status']
    assert status == 'approved', f"Checkpoint {checkpoint} not approved: {status}"
```

### Step 2: Final Validation Run

Run one final validation to ensure nothing changed:

```bash
# Run full test suite
pytest tests/ontology/ -v --tb=short

# Verify encoding compiles
python -c "from mistaber.engine import HsrsEngine; e = HsrsEngine(Path('mistaber/ontology'))"
```

### Step 3: Metadata Finalization

Prepare commit metadata:

```yaml
encoding_metadata:
  reference: "YD:{siman}:{seif}"
  encoded_at: "{timestamp}"
  reviewer: "{human_name}"
  version: "1.0.0"
  checkpoints:
    corpus_prep: "{timestamp}"
    hll_encode: "{timestamp}"
    validate: "{timestamp}"
    review: "{timestamp}"
  metrics:
    rules_count: {N}
    worlds: [base, mechaber, rema, ...]
    machloket_count: {N}
    test_count: {N}
```

## Phase B: File Organization

### Step 1: Ontology File Placement

Ensure files are in correct locations:

**IMPORTANT: File organization follows actual codebase pattern:**
- **Shared definitions** → `corpus/yd_{siman}/base.lp`
- **World-specific rules** → `worlds/{world}.lp` (with `#include`)

```
mistaber/ontology/
├── corpus/
│   └── yd_{siman}/
│       ├── manifest.yaml        # Siman manifest (create/update)
│       └── base.lp              # Shared definitions (updated if needed)
├── worlds/
│   ├── mechaber.lp              # Mechaber-specific rules (updated)
│   ├── rema.lp                  # Rema-specific rules (updated)
│   └── ...
└── tests/
    └── yd_{siman}/
        ├── seif_{seif}_test.yaml # NEW: Test scenarios
        └── seif_{seif}_metadata.yaml # NEW: Encoding metadata
```

### Step 2: Update Siman Manifest

Create or update `yd_{siman}/manifest.yaml`:

```yaml
# mistaber/ontology/corpus/yd_{siman}/manifest.yaml
siman: 87
title: "Basar Bechalav (Meat and Milk)"
source: "Shulchan Aruch Yoreh Deah Siman 87"

seifim:
  - number: 1
    title: "Beheima + Chalav: D'oraita"
    encoded_at: "2026-01-20T10:00:00Z"
    rules_count: 6
    status: complete

  - number: 3
    title: "Dag Bechalav: Machloket"
    encoded_at: "2026-01-25T14:00:00Z"
    rules_count: 8
    status: complete  # NEW ENTRY

coverage:
  total_seifim: 11
  encoded_seifim: 2
  percentage: 18.2
```

### Step 3: Create Metadata File

`seif_{seif}_metadata.yaml`:

```yaml
# Encoding metadata for YD {siman}:{seif}
reference: "YD:{siman}:{seif}"
title: "{seif_title}"

encoding:
  date: "{timestamp}"
  reviewer: "{human_name}"
  corpus_artifact: "corpus-sources-YD-{siman}-{seif}.yaml"

metrics:
  rules_count: {N}
  base_rules: {N}
  world_specific_rules: {N}
  machloket_markers: {N}
  worlds_covered:
    - base
    - mechaber
    - rema

sources:
  primary: "SA YD {siman}:{seif}"
  commentaries:
    - shach
    - taz
  chain_depth: {N}
  chain_terminus: "Torah" | "Mishnah" | "Takana"

validation:
  tests_total: {N}
  tests_passed: {N}
  regression_passed: true
```

### Step 4: Archive Session Artifacts

Move working artifacts to archive:

```
docs/encoding-sessions/
└── yd_{siman}_{seif}_{date}/
    ├── corpus-report.md
    ├── corpus-sources.yaml
    ├── corpus-chain.mermaid
    ├── encoding-report.md
    ├── encoding-mapping.yaml
    ├── validation-report.md
    ├── validation-results.yaml
    ├── review-package.md
    └── session-state.yaml
```

### Step 5: Update Index Files

If project has index files, update them:

```python
# Update any corpus index
index_path = Path("mistaber/ontology/corpus/index.yaml")
if index_path.exists():
    index = yaml.safe_load(index_path.read_text())
    index['simanim'][f'yd_{siman}']['seifim'].append({
        'number': seif,
        'file': f'seif_{seif}.lp',
        'encoded': timestamp
    })
    index_path.write_text(yaml.dump(index))
```

## Phase C: Git Operations

### Step 1: Stage Files

Stage only the relevant files:

```bash
# Stage ontology files (following actual codebase organization)
git add mistaber/ontology/corpus/yd_{siman}/base.lp         # Shared definitions
git add mistaber/ontology/corpus/yd_{siman}/manifest.yaml   # Siman manifest
git add mistaber/ontology/worlds/mechaber.lp                # World-specific rules
git add mistaber/ontology/worlds/rema.lp                    # World-specific rules

# Stage test files
git add mistaber/ontology/tests/yd_{siman}/seif_{seif}_test.yaml
git add mistaber/ontology/tests/yd_{siman}/seif_{seif}_metadata.yaml

# Stage archived session
git add docs/encoding-sessions/yd_{siman}_{seif}_{date}/
```

### Step 2: Generate Commit Message

Use conventional commits format:

```
feat(ontology): encode YD {siman}:{seif} - {topic}

Encode Shulchan Aruch Yoreh Deah {siman}:{seif} ({topic_name}).

Encoding Summary:
- {N} rules encoded
- Worlds: {world_list}
- Machloket: {machloket_summary}
- Tests: {N} scenarios

Sources:
- Primary: SA YD {siman}:{seif}
- Commentaries: Shach, Taz{, additional}

Reviewed-by: {human_name}
Corpus-artifact: corpus-sources-YD-{siman}-{seif}.yaml
```

### Step 3: Create Commit

```bash
git commit -m "$(cat <<'EOF'
feat(ontology): encode YD 87:3 - Dag Bechalav machloket

Encode Shulchan Aruch Yoreh Deah 87:3 (Fish and Dairy dispute).

Encoding Summary:
- 8 rules encoded
- Worlds: base, mechaber, rema
- Machloket: Mechaber (sakana) vs Rema (mutar)
- Tests: 18 scenarios

Sources:
- Primary: SA YD 87:3
- Commentaries: Shach, Taz, Pri Megadim

Reviewed-by: [Human Reviewer]
Corpus-artifact: corpus-sources-YD-87-3.yaml
EOF
)"
```

### Step 4: Verify Commit

```bash
# Show commit
git show --stat HEAD

# Verify committed files
git diff-tree --no-commit-id --name-only -r HEAD
```

## Phase D: Post-Commit

### Step 1: Update Progress Tracking

Update encoding progress tracker:

```yaml
# docs/encoding-progress.yaml
yoreh_deah:
  siman_87:
    title: "Basar Bechalav"
    total_seifim: 11
    encoded:
      - seif: 1
        date: "2026-01-20"
        commit: "abc123"
      - seif: 3
        date: "2026-01-25"
        commit: "def456"  # NEW
    remaining: [2, 4, 5, 6, 7, 8, 9, 10, 11]
    coverage: 18.2%
```

### Step 2: Clean Up Session State

Archive and reset session via the API client:

```python
# Archive session state
mistaber_client.archive_session(
    archive_path=f"docs/encoding-sessions/yd_{siman}_{seif}_{date}/"
)

# Reset for next encoding (clears API session state and local artifacts)
mistaber_client.reset_session()
```

```bash
# Clean up local artifacts
rm -rf .mistaber-artifacts/
```

### Step 3: Suggest Next Steps

Analyze what should be encoded next:

```markdown
## Next Steps

### Suggested Next Seif

Based on dependency analysis and encoding order:

**Recommended:** YD 87:4 (Treifa in Basar Bechalav)
- Dependencies: YD 87:1 ✅, YD 87:3 ✅
- Complexity: Low (4/10)
- Estimated effort: 1-2 hours

**Alternative:** YD 87:5 (Bitul in Basar Bechalav)
- Dependencies: YD 87:1 ✅
- Complexity: Medium (6/10)
- Estimated effort: 2-3 hours

### Siman 87 Progress

```
[██████░░░░░░░░░░░░░░] 18% (2/11 seifim)

✅ Seif 1: Beheima + Chalav (d'oraita)
◻️ Seif 2: Species clarification
✅ Seif 3: Dag Bechalav (machloket)
◻️ Seif 4: Treifa exception
◻️ Seif 5: Bitul rules
...
```

### To Start Next Encoding

```bash
# Invoke corpus-prep skill for next seif
# User: "Prepare corpus for YD 87:4"
```
```

### Step 4: Generate Summary Report

Final summary for human:

```markdown
# Encoding Complete: YD {siman}:{seif}

## Commit Details
- **Commit:** {commit_hash}
- **Date:** {timestamp}
- **Branch:** {branch}

## Files Committed
- `mistaber/ontology/corpus/yd_{siman}/base.lp` (shared definitions)
- `mistaber/ontology/worlds/mechaber.lp` (world-specific rules)
- `mistaber/ontology/worlds/rema.lp` (world-specific rules)
- `mistaber/ontology/corpus/yd_{siman}/manifest.yaml`
- `mistaber/ontology/tests/yd_{siman}/seif_{seif}_test.yaml`
- `mistaber/ontology/tests/yd_{siman}/seif_{seif}_metadata.yaml`
- `docs/encoding-sessions/yd_{siman}_{seif}_{date}/`

## Metrics
- Rules encoded: {N}
- Tests created: {N}
- Coverage increase: {old}% → {new}%

## Session Archived
All artifacts archived to:
`docs/encoding-sessions/yd_{siman}_{seif}_{date}/`

---

**Ready for next encoding cycle.**
```

## Checkpoint Criteria

The commit skill completes the encoding cycle:

- [ ] All four prior checkpoints approved
- [ ] Final validation passes
- [ ] Files organized correctly
- [ ] Manifest updated
- [ ] Git commit created
- [ ] Session archived
- [ ] Progress updated
- [ ] Next steps suggested

## Session State (Final)

After commit, update state via the API client:

```python
mistaber_client.update_phase("complete")
mistaber_client.update_checkpoint("commit", {
    "status": "complete",
    "commit_hash": "{hash}",
    "files_committed": N,
})
```

The final session state (as returned by `mistaber_client.get_state()`) will be:

```python
{
    "current_phase": "complete",
    "target_seif": "YD:{siman}:{seif}",
    "completed_at": "{timestamp}",
    "commit_hash": "{hash}",
    "checkpoints": {
        "corpus-prep":  {"status": "approved"},
        "hll-encode":   {"status": "approved"},
        "validate":     {"status": "approved"},
        "review":       {"status": "approved"},
        "commit":       {"status": "complete", "commit_hash": "{hash}", "files_committed": N},
    },
}
```

## Additional Resources

### Reference Files

- **`references/commit-conventions.md`** - Git commit message conventions

### Utility Scripts

- **`scripts/finalize-commit.py`** - Automate commit process
- **`scripts/archive-session.py`** - Archive session artifacts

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
| [Detailed Commit Docs](https://brainyblaze.github.io/mistraber/plugin/skills/commit/) | In-depth skill documentation |
