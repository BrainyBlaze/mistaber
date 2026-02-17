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

## MANDATORY: Session State — Mark Phase Active

> **Agent execution note:** All `mistaber_client` calls below are shown as `python3 -c "..."` bash commands. Run these directly in your terminal — do NOT write standalone Python scripts.

**FIRST THING you must do before any other work in this skill:**

```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_checkpoint
update_checkpoint('commit', status='in_progress')
"
```

This updates the dashboard to show this phase is active. Failure to call this will leave the session dashboard showing stale phase data.

## MANDATORY: Dashboard State Updates

Throughout this phase, you MUST call the following `mistaber_client` API functions to keep the session dashboard populated. **Failure to make these calls leaves the dashboard empty.**

### Notes — Log Key Milestones
```bash
# At start:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('commit', 'Starting commit process for {seif_reference}')
"

# After pre-commit verification:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('commit', 'Pre-commit verification passed: all 4 checkpoints approved, final validation clean')
"

# After file organization:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('commit', 'Files organized: {N} files staged for commit')
"

# After artifact archival:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('commit', 'Artifacts archived to mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/')
"

# After manifest update:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('commit', 'Corpus manifest updated with new entry')
"

# After git commit:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('commit', 'Git commit created: {commit_hash[:8]} — {N} files committed to {branch}')
"

# After session finalization:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('commit', 'Session complete. Encoding permanently archived.')
"
```

## Phase A: Pre-Commit Verification

### Step 1: Verify All Checkpoints Cleared

```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import get_state
session = get_state()
required_checkpoints = ['corpus-prep', 'hll-encode', 'validate', 'review']
for checkpoint in required_checkpoints:
    status = session['checkpoints'][checkpoint]['status']
    assert status == 'approved', f'Checkpoint {checkpoint} not approved: {status}'
print('All checkpoints approved.')
"
```

### Step 2: Final Validation Run

Run one final validation to ensure nothing changed:

```bash
# Run full test suite
pytest tests/ontology/ -v --tb=short

# Verify encoding compiles
python -c "from mistaber.engine import MistaberEngine; e = MistaberEngine(Path('mistaber/ontology'))"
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

> **CRITICAL:** All file operations in this phase MUST use the session worktree path, not the main repo root. The worktree path is where the agent's isolated copy of the codebase lives. Files written to the main repo root will NOT be visible in the session's file explorer.

Resolve the worktree path **once** at the start of this phase and reuse it throughout:

```bash
# Get the worktree path from session state
WORKTREE=$(python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import get_state
state = get_state()
print(state.get('worktree_path', '.') if state else '.')
")
echo "Worktree path: $WORKTREE"
```

### Step 1: DSL Source & Generated Ontology File Placement

Ensure files are in correct locations:

**IMPORTANT: DSL-first architecture — `dsl/` is the source of truth, `ontology/` is 100% generated.**
- **HLL source files** → `mistaber/dsl/` (you write here)
- **Compiled LP files** → `mistaber/ontology/` (auto-generated by build pipeline)
- **NEVER edit `ontology/` directly** — the `ontology-guard` hook will block it

```
mistaber/dsl/                              # SOURCE — edit these
├── corpus/
│   └── yd_{siman}/
│       ├── manifest.yaml                  # Siman manifest (create/update)
│       ├── base.hll                       # Shared definitions
│       └── seif_{seif}.hll                # Seif-specific rules
├── worlds/
│   ├── mechaber.hll                       # Mechaber-specific rules (updated)
│   ├── rema.hll                           # Rema-specific rules (updated)
│   └── ...
└── tests/
    └── yd_{siman}/
        ├── seif_{seif}_test.yaml          # NEW: Test scenarios
        └── seif_{seif}_metadata.yaml      # NEW: Encoding metadata

mistaber/ontology/                         # GENERATED — do NOT edit
├── corpus/yd_{siman}/base.lp              # Compiled from dsl/corpus/
├── worlds/mechaber.lp                     # Compiled from dsl/worlds/
└── ...                                    # All .lp files auto-generated
```

### Step 2: Update Siman Manifest

Create or update `yd_{siman}/manifest.yaml` in the DSL source directory:

```yaml
# mistaber/dsl/corpus/yd_{siman}/manifest.yaml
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

**MANDATORY:** You MUST copy ALL session artifacts from `.mistaber-artifacts/` to the permanent corpus archive location below. This is NOT optional — artifacts left only in `.mistaber-artifacts/` will be lost when the session is cleaned up.

**IMPORTANT:** Use the `$WORKTREE` variable resolved at the start of Phase B. Do NOT use bare relative paths — they resolve against the terminal's CWD, which may be the main repo root (`/app/`) instead of the session worktree.

Archive artifacts to the worktree:

```bash
# Create the archive directory inside the worktree
mkdir -p "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/tests/"

# Copy all session artifacts to the permanent archive location
cp .mistaber-artifacts/corpus-report*.md       "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"
cp .mistaber-artifacts/corpus-sources*.yaml    "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"
cp .mistaber-artifacts/corpus-chain*.mermaid   "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"
cp .mistaber-artifacts/encoding-report*.md     "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"
cp .mistaber-artifacts/encoding-mapping*.yaml  "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"
cp .mistaber-artifacts/validation-report*.md   "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"
cp .mistaber-artifacts/validation-results*.yaml "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"
cp .mistaber-artifacts/review-package*.md      "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"
cp .mistaber-artifacts/session-state*.yaml     "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"
cp .mistaber-artifacts/encoding-decisions*.yaml "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/"

# Copy test files
cp .mistaber-artifacts/scenario_pos_*.lp       "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/tests/" 2>/dev/null || true
cp .mistaber-artifacts/test_yd_*.py            "$WORKTREE/mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/tests/" 2>/dev/null || true
```

Expected archive layout:

```
$WORKTREE/mistaber/corpus/
└── yoreh_deah/
    └── siman_{siman}/
        └── seif_{seif}/
            ├── corpus-report.md
            ├── corpus-sources.yaml
            ├── corpus-chain.mermaid
            ├── encoding-report.md
            ├── encoding-mapping.yaml
            ├── validation-report.md
            ├── validation-results.yaml
            ├── review-package.md
            ├── session-state.yaml
            ├── encoding-decisions.yaml
            └── tests/
                ├── scenario_pos_{siman}_{seif}.lp
                └── test_yd_{siman}_{seif}.py
```

**Note:** Add `.mistaber-artifacts` to `.gitignore` — working artifacts are transient; only the committed copies in `mistaber/corpus/` are permanent.

### Step 5: Update Index Files

If project has index files, update them:

```python
# Update any corpus index (in dsl/ source directory)
index_path = Path("mistaber/dsl/corpus/index.yaml")
if index_path.exists():
    index = yaml.safe_load(index_path.read_text())
    index['simanim'][f'yd_{siman}']['seifim'].append({
        'number': seif,
        'file': f'seif_{seif}.hll',
        'encoded': timestamp
    })
    index_path.write_text(yaml.dump(index))
```

### Step 6: Update Corpus Manifest

**MANDATORY:** Update `mistaber/corpus/corpus-manifest.yaml` with the new encoding entry. This file drives the Coverage View dashboard — without this update, the encoding will not appear in the coverage heatmap.

```bash
python3 -c "
import sys, yaml
from pathlib import Path
from datetime import datetime

sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import get_state

state = get_state()
metrics = state.get('metrics', {})
siman = state.get('siman', '')
seif = state.get('seif', '')
topic = state.get('topic', f'YD {siman}:{seif}')
session_id = state.get('session_id', '')
worlds = metrics.get('worlds', ['base'])

WORKTREE = '$WORKTREE'
manifest_path = Path(WORKTREE) / 'mistaber' / 'corpus' / 'corpus-manifest.yaml'

manifest = yaml.safe_load(manifest_path.read_text()) if manifest_path.exists() else {
    'version': '1.0', 'last_updated': '', 'encoded_seifim': {}, 'progress': {}
}

siman_key = f'yd_{siman}'

if siman_key not in manifest['encoded_seifim']:
    manifest['encoded_seifim'][siman_key] = {
        'siman': int(siman),
        'topic': topic,
        'status': 'partial',
        'seifim': {},
    }

manifest['encoded_seifim'][siman_key]['seifim'][f'seif_{seif}'] = {
    'file': f'yd_{siman}/seif_{seif}.lp',
    'base_file': f'yd_{siman}/base.lp',
    'description': topic,
    'rules_count': metrics.get('rules_count', 0),
    'makor_count': metrics.get('makor_count', 0),
    'worlds': worlds,
    'validation_status': 'passed',
    'tests_passed': metrics.get('tests_passed', 0),
    'tests_total': metrics.get('test_count', 0),
    'encoded_date': datetime.now().strftime('%Y-%m-%d'),
    'session_id': session_id,
}

# Update progress
all_seifim = []
for entry in manifest['encoded_seifim'].values():
    all_seifim.extend(entry.get('seifim', {}).values())

manifest['progress'] = {
    'total_simanim_started': len(manifest['encoded_seifim']),
    'total_seifim_encoded': len(all_seifim),
    'total_rules': sum(s.get('rules_count', 0) for s in all_seifim),
    'total_makor': sum(s.get('makor_count', 0) for s in all_seifim),
}
manifest['last_updated'] = datetime.now().strftime('%Y-%m-%d')

manifest_path.write_text(yaml.dump(manifest, default_flow_style=False, allow_unicode=True, sort_keys=False))
print(f'Updated corpus manifest: {len(all_seifim)} seifim')
"
```

## Phase C: Git Operations

### Step 1: Build Before Staging

**MANDATORY:** Run the DSL build pipeline to compile all `.hll` source files into `.lp` output before staging. This ensures the generated `ontology/` files are up to date with the `dsl/` source.

```bash
cd "$WORKTREE"
python -m mistaber.dsl.build
```

Verify the build succeeded (no errors) before proceeding.

### Step 2: Stage Files

Stage both the DSL source files AND the generated ontology files. **You MUST `cd` into the worktree** so that `git add` operates on the correct repository:

```bash
# Change into the worktree so git commands target the session's repo
cd "$WORKTREE"

# Stage DSL source files (SOURCE OF TRUTH)
git add mistaber/dsl/corpus/yd_{siman}/base.hll              # Shared definitions (source)
git add mistaber/dsl/corpus/yd_{siman}/seif_{seif}.hll       # Seif-specific rules (source)
git add mistaber/dsl/corpus/yd_{siman}/manifest.yaml         # Siman manifest
git add mistaber/dsl/worlds/mechaber.hll                     # Mechaber-specific rules (source)
git add mistaber/dsl/worlds/rema.hll                         # Rema-specific rules (source)
git add mistaber/dsl/tests/yd_{siman}/seif_{seif}_test.yaml  # Test scenarios
git add mistaber/dsl/tests/yd_{siman}/seif_{seif}_metadata.yaml  # Encoding metadata

# Stage generated ontology files (compiled output — committed for runtime use)
git add mistaber/ontology/corpus/yd_{siman}/base.lp          # Compiled from dsl/
git add mistaber/ontology/worlds/mechaber.lp                 # Compiled from dsl/
git add mistaber/ontology/worlds/rema.lp                     # Compiled from dsl/

# Stage archived session artifacts and corpus manifest
git add mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/
git add mistaber/corpus/corpus-manifest.yaml
```

### Step 3: Generate Commit Message

Use conventional commits format:

```
feat(ontology): encode YD {siman}:{seif} - {topic}

Encode Shulchan Aruch Yoreh Deah {siman}:{seif} ({topic_name}).

Encoding Summary:
- {N} rules encoded
- Worlds: {world_list}
- Machloket: {machloket_summary}
- Tests: {N} scenarios
- Encoding Decisions: {N} total ({definitive}/{probable}/{debatable})

Sources:
- Primary: SA YD {siman}:{seif}
- Commentaries: Shach, Taz{, additional}

Reviewed-by: {human_name}
Corpus-artifact: corpus-sources-YD-{siman}-{seif}.yaml
```

### Step 4: Create Commit

```bash
git commit -m "$(cat <<'EOF'
feat(ontology): encode YD 87:3 - Dag Bechalav machloket

Encode Shulchan Aruch Yoreh Deah 87:3 (Fish and Dairy dispute).

Encoding Summary:
- 8 rules encoded
- Worlds: base, mechaber, rema
- Machloket: Mechaber (sakana) vs Rema (mutar)
- Tests: 18 scenarios
- Encoding Decisions: 5 total (3/1/1)

Sources:
- Primary: SA YD 87:3
- Commentaries: Shach, Taz, Pri Megadim

Reviewed-by: [Human Reviewer]
Corpus-artifact: corpus-sources-YD-87-3.yaml
EOF
)"
```

### Step 5: Verify Commit

```bash
# Show commit
git show --stat HEAD

# Verify committed files
git diff-tree --no-commit-id --name-only -r HEAD
```

### Step 6: Push Branch to Remote

Push the session branch to GitHub so the encoding work is backed up and available for PR:

```bash
# Push session branch (set upstream tracking)
cd "$WORKTREE"
BRANCH=$(git rev-parse --abbrev-ref HEAD)
echo "Pushing branch: $BRANCH"

# Push with force-with-lease (safe for session branches — only agent writes here)
git push --force-with-lease -u origin "$BRANCH"
```

Log the push:

```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('commit', 'Branch pushed to remote: $(git rev-parse --abbrev-ref HEAD)')
"
```

### Step 7: Create Pull Request

Create a PR from the session branch to main:

```bash
cd "$WORKTREE"

# Check if PR already exists for this branch
EXISTING_PR=$(gh pr list --head "$(git rev-parse --abbrev-ref HEAD)" --json number --jq '.[0].number' 2>/dev/null)

if [ -n "$EXISTING_PR" ] && [ "$EXISTING_PR" != "null" ]; then
    echo "PR #$EXISTING_PR already exists, updating..."
    PR_URL=$(gh pr view "$EXISTING_PR" --json url --jq '.url')
else
    PR_URL=$(gh pr create \
      --base main \
      --title "feat(ontology): encode YD {siman}:{seif} - {topic}" \
      --body "$(cat <<'PRBODY'
## Encoding Summary
- **Reference:** SA YD {siman}:{seif}
- **Rules:** {N} encoded
- **Worlds:** {world_list}
- **Tests:** {N} scenarios passing
- **Encoding Decisions:** {N} total ({definitive}/{probable}/{debatable})

## Source References
- Primary: SA YD {siman}:{seif}
- Commentaries: {commentary_list}

## Review
Full review completed in dashboard session.
Reviewed-by: {human_name}

## Artifacts
Archived to `mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/`

---
*Generated by [Mistaber Code](https://mistaber.ai) — Computational Halacha Encoding Agent*
PRBODY
)")
    echo "PR created: $PR_URL"
fi
```

Store PR metadata in the checkpoint:

```bash
python3 -c "
import sys, subprocess, json
sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note, update_checkpoint

# Get PR info
pr_info = subprocess.run(['gh', 'pr', 'view', '--json', 'number,url'],
                        capture_output=True, text=True, cwd='$WORKTREE')
if pr_info.returncode == 0:
    pr = json.loads(pr_info.stdout)
    add_note('commit', f'PR created: {pr[\"url\"]}')
    update_checkpoint('commit', metadata={
        'pr_url': pr['url'],
        'pr_number': pr['number'],
        'branch_pushed': True,
    })
"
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

```bash
# Archive session state
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import archive_session
archive_session(archive_path='mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/')
"

# Reset for next encoding (clears API session state and local artifacts)
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import reset_session
reset_session()
"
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

### DSL Source (source of truth)
- `mistaber/dsl/corpus/yd_{siman}/base.hll` (shared definitions)
- `mistaber/dsl/corpus/yd_{siman}/seif_{seif}.hll` (seif-specific rules)
- `mistaber/dsl/corpus/yd_{siman}/manifest.yaml` (siman manifest)
- `mistaber/dsl/worlds/mechaber.hll` (world-specific rules)
- `mistaber/dsl/worlds/rema.hll` (world-specific rules)
- `mistaber/dsl/tests/yd_{siman}/seif_{seif}_test.yaml`
- `mistaber/dsl/tests/yd_{siman}/seif_{seif}_metadata.yaml`

### Generated Ontology (compiled output)
- `mistaber/ontology/corpus/yd_{siman}/base.lp`
- `mistaber/ontology/worlds/mechaber.lp`
- `mistaber/ontology/worlds/rema.lp`

### Session Archive
- `mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/`

## Metrics
- Rules encoded: {N}
- Tests created: {N}
- Coverage increase: {old}% → {new}%

## Session Archived
All artifacts archived to:
`mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/`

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

## MANDATORY: Definition of Done — Self-Validation Checklist

**You MUST verify ALL items below BEFORE marking the session as complete.** Do NOT skip any item.

### Protocol Compliance
- [ ] Called `update_checkpoint("commit", status="in_progress")` at the very start
- [ ] Added notes at each milestone via `add_note()`
- [ ] Did NOT skip any phase (A through D)
- [ ] All 4 prior checkpoints verified as `approved`
- [ ] Final validation run passed

### Artifacts & Archival
- [ ] ALL artifacts from `.mistaber-artifacts/` copied to `mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/`
- [ ] Archive directory contains: corpus-report, corpus-sources, corpus-chain, encoding-report, validation-report, review-package, encoding-decisions, and tests/
- [ ] `.mistaber-artifacts` added to `.gitignore`
- [ ] Corpus manifest updated

### Git Operations
- [ ] DSL build (`python -m mistaber.dsl.build`) ran successfully before staging
- [ ] Both `dsl/` source files AND `ontology/` generated files staged with `git add`
- [ ] Commit created with proper message format
- [ ] Branch is clean (no uncommitted changes)
- [ ] Session branch pushed to remote via `git push`
- [ ] Pull request created via `gh pr create`
- [ ] PR URL stored in checkpoint metadata

### Dashboard Verification
- [ ] Notes have entries covering each commit sub-phase
- [ ] At least 4 notes logged during this phase

## Session State (Final)

After verifying ALL items above, finalize the session:

```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_phase, update_checkpoint
update_phase('complete')
update_checkpoint('commit',
    status='complete',
    artifacts=[
        {'path': 'mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/corpus-report.md', 'type': 'markdown', 'size': 0},
        {'path': 'mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/encoding-report.md', 'type': 'markdown', 'size': 0},
        {'path': 'mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/validation-report.md', 'type': 'markdown', 'size': 0},
        {'path': 'mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/review-package.md', 'type': 'markdown', 'size': 0},
    ],
    metadata={
        'commit_hash': '{hash}',
        'files_committed': N,
        'decisionsCount': N,
        'confidenceBreakdown': {'definitive': X, 'probable': Y, 'debatable': Z},
    },
)
"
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
| [HLL Language Reference](https://docs.mistaber.ai/reference/hll-language/) | Complete HLL syntax and directives |
| [Predicate Registry](https://docs.mistaber.ai/reference/predicates/) | All available predicates |
| [World Hierarchy](https://docs.mistaber.ai/explanation/architecture/kripke-implementation/) | Kripke world implementation |
| [Encoding Guidelines](https://docs.mistaber.ai/guidelines/) | Best practices for encoding |
| [Glossary](https://docs.mistaber.ai/explanation/glossary/) | Terms and definitions |
| [Troubleshooting](https://docs.mistaber.ai/getting-started/troubleshooting/) | Common issues and solutions |
| [Detailed Commit Docs](https://docs.mistaber.ai/plugin/skills/commit/) | In-depth skill documentation |
