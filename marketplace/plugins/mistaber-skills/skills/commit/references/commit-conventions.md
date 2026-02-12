# Git Commit Conventions for Mistaber Ontology

This document defines the commit message conventions for encoding commits to the Mistaber ontology.

## Conventional Commits Format

All encoding commits follow the [Conventional Commits](https://www.conventionalcommits.org/) specification with Mistaber-specific extensions.

### Basic Structure

```
<type>(<scope>): <subject>

<body>

<footer>
```

## Types

### Primary Types for Ontology

| Type | Usage |
|------|-------|
| `feat` | New encoding (seif, section, or rule) |
| `fix` | Corrections to existing encoding |
| `refactor` | Restructuring without changing meaning |
| `docs` | Documentation changes only |
| `test` | Test additions/modifications |
| `chore` | Maintenance tasks |

### Type Selection Guide

```
Is this adding new halachic content?
├── YES → feat(ontology)
└── NO → Is this fixing an error?
    ├── YES → fix(ontology)
    └── NO → Is this restructuring code?
        ├── YES → refactor(ontology)
        └── NO → Is this documentation?
            ├── YES → docs
            └── NO → chore
```

## Scopes

### Primary Scopes

| Scope | Usage |
|-------|-------|
| `ontology` | Changes to mistaber/dsl/ (source) and mistaber/ontology/ (generated) |
| `corpus` | Changes to corpus files specifically |
| `engine` | Changes to the Mistaber engine |
| `tests` | Test file changes |
| `docs` | Documentation changes |
| `session` | Encoding session archives |

### Scope Examples

```
feat(ontology): encode YD 87:3 - Dag Bechalav
fix(ontology): correct madrega for r_bb_bishul
refactor(ontology): reorganize yd_87 structure
docs(session): archive YD 87:3 encoding session
test(corpus): add machloket verification tests
```

## Subject Line

### Format Rules

1. **Imperative mood**: "encode", not "encodes" or "encoded"
2. **Lowercase start**: "encode", not "Encode"
3. **No period at end**: "encode YD 87:3", not "encode YD 87:3."
4. **Max 72 characters**: Keep concise
5. **Include reference**: Always include the YD/OC reference

### Subject Patterns

| Pattern | Example |
|---------|---------|
| New seif | `encode YD {siman}:{seif} - {topic}` |
| Fix rule | `fix {rule_id} madrega classification` |
| Fix predicate | `correct predicate usage in YD {siman}:{seif}` |
| Add tests | `add machloket tests for YD {siman}:{seif}` |

### Good Examples

```
feat(ontology): encode YD 87:3 - Dag Bechalav machloket
feat(ontology): encode YD 88:1 - Bitul Shishim
fix(ontology): correct sakana scope in r_bb_dag_sakana
refactor(ontology): restructure yd_87 with base.lp
```

### Bad Examples

```
❌ feat(ontology): Added encoding for fish and milk
   (Past tense, vague, no reference)

❌ feat: YD 87:3
   (Missing scope, incomplete subject)

❌ Encode the dag bechalav rules from siman 87 seif 3.
   (Not imperative, too long, has period)
```

## Body

### Required Sections

For encoding commits, the body MUST include:

```
Encode Shulchan Aruch Yoreh Deah {siman}:{seif} ({topic_name}).

Encoding Summary:
- {N} rules encoded
- Worlds: {world_list}
- Machloket: {machloket_summary}
- Tests: {N} scenarios

Sources:
- Primary: SA YD {siman}:{seif}
- Commentaries: {list}
```

### Section Details

#### Encoding Summary

| Field | Description |
|-------|-------------|
| Rules encoded | Total `rule/1` declarations |
| Worlds | List of worlds with rules (base, mechaber, rema, etc.) |
| Machloket | Brief description if present, "None" otherwise |
| Tests | Number of test scenarios |

#### Sources

| Field | Description |
|-------|-------------|
| Primary | The SA reference being encoded |
| Commentaries | Poskim cited in makor chains |

### Body Example

```
Encode Shulchan Aruch Yoreh Deah 87:3 (Fish and Dairy dispute).

Encoding Summary:
- 8 rules encoded
- Worlds: base, mechaber, rema
- Machloket: Mechaber (sakana) vs Rema (mutar)
- Tests: 18 scenarios

Sources:
- Primary: SA YD 87:3
- Commentaries: Shach, Taz, Pri Megadim
```

## Footer

### Required Trailers

| Trailer | Format | Required |
|---------|--------|----------|
| `Reviewed-by` | Name or identifier | Yes |
| `Corpus-artifact` | Filename | Yes |

### Optional Trailers

| Trailer | Format | When Used |
|---------|--------|-----------|
| `Fixes` | Issue reference | Bug fixes |
| `Refs` | Issue/discussion reference | Related issues |
| `Breaking-Change` | Description | Incompatible changes |
| `Depends-on` | Commit hash | Dependencies |

### Footer Example

```
Reviewed-by: Rabbi David Cohen
Corpus-artifact: corpus-sources-YD-87-3.yaml
Refs: #42 (dag bechalav encoding request)
```

## Complete Example

### New Seif Encoding

```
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

Reviewed-by: Rabbi David Cohen
Corpus-artifact: corpus-sources-YD-87-3.yaml
```

### Bug Fix

```
fix(ontology): correct sakana scope in YD 87:3

The sakana predicate was incorrectly scoped to base world,
causing it to assert in all worlds including rema.

Changed scope(r_bb_dag_sakana, base) to
scope(r_bb_dag_sakana, mechaber).

Tests updated to verify sakana only holds in mechaber world.

Fixes: #47
Reviewed-by: Claude (automated)
```

### Refactoring

```
refactor(ontology): restructure yd_87 with shared base.lp

Extract common food type definitions and mixture predicates
into base.lp for reuse across all seifim in siman 87.

Changes:
- Create corpus/yd_87/base.lp with shared definitions
- Move world-specific rules to worlds/mechaber.lp and worlds/rema.lp
- Update #include directives to reference new base.lp location
- Verify all tests pass

No functional changes to derived atoms.

Reviewed-by: Claude (automated)
```

## Verification Script

Use this command to verify commit message format:

```bash
#!/bin/bash
# verify-commit-msg.sh

COMMIT_MSG="$1"

# Check type
if ! echo "$COMMIT_MSG" | head -1 | grep -qE '^(feat|fix|refactor|docs|test|chore)\('; then
    echo "ERROR: Missing or invalid type"
    exit 1
fi

# Check scope
if ! echo "$COMMIT_MSG" | head -1 | grep -qE '\((ontology|corpus|engine|tests|docs|session)\)'; then
    echo "ERROR: Missing or invalid scope"
    exit 1
fi

# Check for YD reference in feat/fix
if echo "$COMMIT_MSG" | head -1 | grep -qE '^(feat|fix)'; then
    if ! echo "$COMMIT_MSG" | head -1 | grep -qiE 'YD [0-9]+:[0-9]+'; then
        echo "WARNING: feat/fix commits should include YD reference"
    fi
fi

# Check for Reviewed-by
if ! echo "$COMMIT_MSG" | grep -q '^Reviewed-by:'; then
    echo "ERROR: Missing Reviewed-by trailer"
    exit 1
fi

# Check for Corpus-artifact in feat commits
if echo "$COMMIT_MSG" | head -1 | grep -q '^feat'; then
    if ! echo "$COMMIT_MSG" | grep -q '^Corpus-artifact:'; then
        echo "ERROR: feat commits require Corpus-artifact trailer"
        exit 1
    fi
fi

echo "Commit message format valid"
exit 0
```

## Commit Message Templates

### Template 1: New Encoding

```
feat(ontology): encode YD {SIMAN}:{SEIF} - {TOPIC}

Encode Shulchan Aruch Yoreh Deah {SIMAN}:{SEIF} ({FULL_TOPIC_NAME}).

Encoding Summary:
- {RULE_COUNT} rules encoded
- Worlds: {WORLD_LIST}
- Machloket: {MACHLOKET_SUMMARY}
- Tests: {TEST_COUNT} scenarios

Sources:
- Primary: SA YD {SIMAN}:{SEIF}
- Commentaries: {COMMENTARY_LIST}

Reviewed-by: {REVIEWER_NAME}
Corpus-artifact: corpus-sources-YD-{SIMAN}-{SEIF}.yaml
```

### Template 2: Bug Fix

```
fix(ontology): {BRIEF_DESCRIPTION} in YD {SIMAN}:{SEIF}

{DETAILED_DESCRIPTION_OF_BUG}

{DESCRIPTION_OF_FIX}

Fixes: #{ISSUE_NUMBER}
Reviewed-by: {REVIEWER_NAME}
```

### Template 3: Documentation

```
docs(session): archive YD {SIMAN}:{SEIF} encoding session

Archive encoding session artifacts for YD {SIMAN}:{SEIF}.

Archived files:
- corpus-report.md
- corpus-sources.yaml
- encoding-report.md
- validation-report.md
- review-package.md
- session-state.yaml (exported from API)

Reviewed-by: {REVIEWER_NAME}
```

## Automation Integration

The `finalize-commit.py` script generates commit messages following these conventions:

```python
def generate_commit_message(session_state: dict) -> str:
    """Generate commit message from session state."""
    ref = session_state['target_seif']
    metrics = session_state['metrics']

    message = f"""feat(ontology): encode {ref} - {session_state['topic']}

Encode Shulchan Aruch {ref.replace(':', ' ')} ({session_state['topic_full']}).

Encoding Summary:
- {metrics['rules_count']} rules encoded
- Worlds: {', '.join(metrics['worlds'])}
- Machloket: {metrics.get('machloket_summary', 'None')}
- Tests: {metrics['test_count']} scenarios

Sources:
- Primary: SA {ref}
- Commentaries: {', '.join(session_state['commentaries'])}

Reviewed-by: {session_state['reviewer']}
Corpus-artifact: corpus-sources-{ref.replace(':', '-')}.yaml
"""
    return message
```

## Pre-Commit Hook

The git-commit-guard hook enforces these conventions:

```bash
#!/bin/bash
# .git/hooks/commit-msg

MSG_FILE="$1"
COMMIT_MSG=$(cat "$MSG_FILE")

# Run verification
./scripts/verify-commit-msg.sh "$COMMIT_MSG"
if [ $? -ne 0 ]; then
    echo "Commit message does not meet Mistaber conventions."
    echo "See: mistaber-skills/skills/commit/references/commit-conventions.md"
    exit 1
fi
```

## Reference

### Semantic Versioning for Rules

When breaking changes affect rule behavior:

```
MAJOR: Incompatible changes (different derived atoms)
MINOR: New rules, backward compatible
PATCH: Bug fixes, no behavioral change
```

### Branch Naming

For feature branches:

```
encode/yd-{siman}-{seif}
fix/yd-{siman}-{seif}-{issue}
refactor/yd-{siman}
```

Example:
```
encode/yd-87-3
fix/yd-87-3-sakana-scope
refactor/yd-87-structure
```
