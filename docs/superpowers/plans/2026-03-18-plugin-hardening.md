# Plugin Hardening Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close bypass vectors, fix broken guards, and harden DoD enforcement in the Mistaber plugin hook system.

**Architecture:** All changes are targeted fixes to existing hook scripts and hooks.json — no new files, no architectural changes. Each task is independent and can be verified in isolation.

**Tech Stack:** Python 3 (hook scripts), JSON (hooks.json)

---

## File Structure

### Modified Files

| File | Changes |
|------|---------|
| `marketplace/plugins/mistaber-skills/hooks/hooks.json` | Fix sefaria-guard timeout, add Edit to encoding-guard matcher, add SubagentStop event |
| `marketplace/plugins/mistaber-skills/hooks/scripts/phase-gate.py` | Fail closed when API unreachable |
| `marketplace/plugins/mistaber-skills/hooks/scripts/checkpoint-enforcement.py` | Fix exit codes, validate test content not just existence, enforce per-phase note minimums |
| `marketplace/plugins/mistaber-skills/hooks/scripts/encoding-guard.py` | Fix hardcoded path, handle Edit tool input format |

---

## Task 1: Fix sefaria-guard timeout (5ms → 5000ms)

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/hooks.json`

- [ ] **Step 1: Fix the timeout value**

In `hooks.json`, find the WebFetch matcher (around line 103):
```json
{"matcher": "WebFetch", "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PLUGIN_ROOT/hooks/scripts/sefaria-guard.py\"", "timeout": 5}]}
```

Change `"timeout": 5` to `"timeout": 5000`.

- [ ] **Step 2: Verify JSON is valid**

Run: `python3 -c "import json; json.load(open('marketplace/plugins/mistaber-skills/hooks/hooks.json'))"`
Expected: No output (valid JSON)

- [ ] **Step 3: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/hooks.json
git commit -m "fix(hooks): sefaria-guard timeout was 5ms, should be 5000ms"
```

---

## Task 2: Add Edit matcher to encoding-guard + handle Edit input format

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/hooks.json`
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/encoding-guard.py`

- [ ] **Step 1: Update hooks.json matcher**

Change the encoding-guard entry from:
```json
{"matcher": "Write", "hooks": [{"type": "command", "command": "python3 ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/encoding-guard.py \"$TOOL_INPUT\"", "timeout": 5000}]}
```
To:
```json
{"matcher": "Write|Edit", "hooks": [{"type": "command", "command": "python3 ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/encoding-guard.py \"$TOOL_INPUT\"", "timeout": 5000}]}
```

- [ ] **Step 2: Update encoding-guard.py to handle Edit tool input**

The Edit tool sends `{"file_path": "...", "old_string": "...", "new_string": "..."}` instead of `{"file_path": "...", "content": "..."}`.

In `encoding-guard.py`, update the `main()` function. After extracting `file_path` and `content`, add a fallback for Edit input:

```python
    file_path = data.get("file_path", "")
    content = data.get("content", "")

    # Handle Edit tool input: reconstruct content by applying the edit
    if not content and "new_string" in data:
        # For Edit, we only validate the new content being added
        content = data.get("new_string", "")
```

- [ ] **Step 3: Verify JSON is valid**

Run: `python3 -c "import json; json.load(open('marketplace/plugins/mistaber-skills/hooks/hooks.json'))"`

- [ ] **Step 4: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/hooks.json marketplace/plugins/mistaber-skills/hooks/scripts/encoding-guard.py
git commit -m "fix(hooks): encoding-guard now validates Edit tool calls, not just Write"
```

---

## Task 3: Fix encoding-guard hardcoded path

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/encoding-guard.py`

- [ ] **Step 1: Replace hardcoded path with dynamic resolution**

In `encoding-guard.py`, replace the `_BASE_YAML_CANDIDATES` block (around line 94-100):

```python
_SCRIPT_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRIPT_DIR.parents[2]  # hooks/scripts/ → marketplace/plugins/mistaber-skills
# Try multiple paths to find base.yaml
_BASE_YAML_CANDIDATES = [
    Path("/home/dev/projects/mistaber/mistaber/dsl/vocabulary/base.yaml"),
    _PROJECT_ROOT.parents[2] / "mistaber" / "dsl" / "vocabulary" / "base.yaml",
]
```

With:

```python
_SCRIPT_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRIPT_DIR.parents[2]  # hooks/scripts/ → marketplace/plugins/mistaber-skills

def _base_yaml_candidates() -> list[Path]:
    """Build candidate paths for base.yaml, preferring worktree if set."""
    candidates = []
    # 1. Worktree path (set during encoding sessions)
    wt = os.environ.get("WORKTREE_PATH")
    if wt:
        candidates.append(Path(wt) / "mistaber" / "dsl" / "vocabulary" / "base.yaml")
    # 2. Derive from plugin root (works in any install location)
    candidates.append(_PROJECT_ROOT.parents[2] / "mistaber" / "dsl" / "vocabulary" / "base.yaml")
    # 3. CWD-relative fallback
    candidates.append(Path("mistaber/dsl/vocabulary/base.yaml"))
    return candidates
```

Then update `load_registry_predicates()` to call `_base_yaml_candidates()` instead of using `_BASE_YAML_CANDIDATES`:

```python
def load_registry_predicates() -> set[str]:
    for candidate in _base_yaml_candidates():
        if candidate.exists():
            ...
```

Also add `import os` at the top if not already present.

- [ ] **Step 2: Verify the script loads without errors**

Run: `python3 -c "import marketplace.plugins.mistaber_skills.hooks.scripts.encoding_guard" 2>&1 || python3 marketplace/plugins/mistaber-skills/hooks/scripts/encoding-guard.py "{}"`
Expected: No import errors, outputs JSON with `continue: true`

- [ ] **Step 3: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/scripts/encoding-guard.py
git commit -m "fix(hooks): encoding-guard uses dynamic path resolution instead of hardcoded /home/dev"
```

---

## Task 4: Phase-gate fails closed when API unreachable

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/phase-gate.py`

- [ ] **Step 1: Change fail-open to fail-closed**

In `phase-gate.py`, find the block around line 103 where `approved is None`:

```python
    if approved is None:
        # API unreachable - allow the action (don't block on API failure)
        output["message"] = (
            f"Phase gate: Could not verify {required_checkpoint} status "
            "(API unreachable), allowing write"
        )
        print(json.dumps(output))
        return 0
```

Replace with:

```python
    if approved is None:
        # API unreachable — fail closed (same policy as git-commit-guard)
        output["continue"] = False
        output["message"] = (
            f"BLOCKED: Cannot Verify Phase Gate\n\n"
            f"Cannot write to: {file_path}\n\n"
            f"Required checkpoint: **{required_checkpoint}**\n"
            f"The Mistaber dashboard API is unreachable.\n\n"
            "Ensure the dashboard is running and MISTABER_SESSION_ID is set,\n"
            "then try again."
        )
        print(json.dumps(output))
        return 2
```

- [ ] **Step 2: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/scripts/phase-gate.py
git commit -m "fix(hooks): phase-gate fails closed when API unreachable (was fail-open)"
```

---

## Task 5: Fix checkpoint-enforcement exit codes

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/checkpoint-enforcement.py`

- [ ] **Step 1: Fix exit code from 1 to 2 for blocking**

In `checkpoint-enforcement.py`, find the last line of `main()` (around line 267):

```python
    return 1 if blockers else 0
```

Change to:

```python
    return 2 if blockers else 0
```

Exit code 2 = blocking error in the hook system. Exit code 1 = non-blocking warning.

- [ ] **Step 2: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/scripts/checkpoint-enforcement.py
git commit -m "fix(hooks): checkpoint-enforcement uses exit code 2 (blocking) not 1 (warning)"
```

---

## Task 6: Checkpoint-enforcement validates test content, not just existence

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/checkpoint-enforcement.py`

- [ ] **Step 1: Add test content validation**

In `checkpoint-enforcement.py`, find the validate phase check (around line 116-133). Replace the simple glob check with content validation:

Replace:
```python
    if current_phase == "validate":
        cp_status = get_checkpoint_status(session, "validate")
        if cp_status == "in_progress":
            artifacts_dir = Path(".mistaber-artifacts")
            tests_dir = artifacts_dir / "tests"
            has_lp = any(tests_dir.glob("*.lp")) if tests_dir.exists() else False
            has_py = any(tests_dir.glob("test_*.py")) if tests_dir.exists() else False
            if not has_lp or not has_py:
                missing = []
                if not has_lp:
                    missing.append(".lp scenario file")
                if not has_py:
                    missing.append("test_*.py pytest file")
                blockers.append(
                    f"MISSING TEST FILES: {', '.join(missing)}\n"
                    "   Create test files in .mistaber-artifacts/tests/ before stopping.\n"
                    "   This is a MANDATORY Definition of Done requirement."
                )
```

With:
```python
    if current_phase == "validate":
        cp_status = get_checkpoint_status(session, "validate")
        if cp_status == "in_progress":
            artifacts_dir = Path(".mistaber-artifacts")
            tests_dir = artifacts_dir / "tests"

            # Check .lp scenario files exist and have substance
            lp_files = list(tests_dir.glob("*.lp")) if tests_dir.exists() else []
            lp_valid = False
            for lp in lp_files:
                content = lp.read_text()
                # Must contain scenario facts (food items or mixtures)
                if "is_food(" in content or "mixture(" in content or "food_cat(" in content:
                    lp_valid = True
                    break

            # Check test_*.py files exist and have substance
            py_files = list(tests_dir.glob("test_*.py")) if tests_dir.exists() else []
            py_valid = False
            for py in py_files:
                content = py.read_text()
                # Must contain test functions that use the engine
                if "def test_" in content and ("analyze(" in content or "engine" in content):
                    py_valid = True
                    break

            if not lp_valid or not py_valid:
                missing = []
                if not lp_valid:
                    if not lp_files:
                        missing.append(".lp scenario file")
                    else:
                        missing.append(".lp file with actual scenario facts (is_food, mixture, food_cat)")
                if not py_valid:
                    if not py_files:
                        missing.append("test_*.py pytest file")
                    else:
                        missing.append("test_*.py with actual test functions using engine.analyze()")
                blockers.append(
                    f"INVALID TEST FILES: {', '.join(missing)}\n"
                    "   Test files must contain real scenario data and assertions.\n"
                    "   .lp files need: is_food(), mixture(), or food_cat() facts\n"
                    "   .py files need: def test_*() with engine.analyze() calls\n"
                    "   This is a MANDATORY Definition of Done requirement."
                )
```

- [ ] **Step 2: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/scripts/checkpoint-enforcement.py
git commit -m "fix(hooks): checkpoint-enforcement validates test content, not just file existence"
```

---

## Task 7: Enforce per-phase note minimums in checkpoint-enforcement

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/checkpoint-enforcement.py`

- [ ] **Step 1: Add per-phase minimum note counts**

After the existing "0 notes" check (around line 136-145), add per-phase minimum enforcement. Add this constant near the top of the file:

```python
# Minimum notes required per phase (from CLAUDE.md Dashboard State Calls table)
PHASE_MIN_NOTES = {
    "corpus-prep": 5,
    "hll-encode": 5,
    "validate": 4,
    "review": 5,
    "commit": 4,
}
```

Then replace the existing notes check:

```python
    # 2. In-progress phase with insufficient notes
    if current_phase and current_phase not in ["complete", "not_started"]:
        phase_key = current_phase.replace("_", "-")
        cp_status = get_checkpoint_status(session, phase_key)
        if cp_status in ("in_progress", "pending_review"):
            notes_count = get_notes_count(session)
            min_notes = PHASE_MIN_NOTES.get(phase_key, 1)
            if notes_count == 0:
                blockers.append(
                    f"NO NOTES LOGGED for phase '{current_phase}'\n"
                    "   You must call mistaber_client.add_note() at each milestone.\n"
                    f"   Minimum required: {min_notes} notes. Currently: 0."
                )
            elif notes_count < min_notes:
                warnings.append(
                    f"INSUFFICIENT NOTES for phase '{current_phase}': "
                    f"{notes_count}/{min_notes}\n"
                    f"   CLAUDE.md requires at least {min_notes} add_note() calls for this phase."
                )
```

- [ ] **Step 2: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/scripts/checkpoint-enforcement.py
git commit -m "fix(hooks): enforce per-phase minimum note counts from CLAUDE.md DoD table"
```

---

## Task 8: Add SubagentStop enforcement to hooks.json

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/hooks.json`

- [ ] **Step 1: Add SubagentStop event**

In `hooks.json`, after the `"Stop"` entry, add:

```json
    "SubagentStop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/checkpoint-enforcement.py",
            "timeout": 10000
          }
        ]
      }
    ]
```

- [ ] **Step 2: Verify JSON is valid**

Run: `python3 -c "import json; json.load(open('marketplace/plugins/mistaber-skills/hooks/hooks.json'))"`

- [ ] **Step 3: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/hooks.json
git commit -m "fix(hooks): add SubagentStop enforcement — subagents can no longer bypass DoD"
```

---

## Task 9: Clean up memory + add encoding workflow memories

**Files:**
- Modify: `/home/dev/.claude/projects/-home-dev-projects-mistaber/memory/MEMORY.md`
- Create: `/home/dev/.claude/projects/-home-dev-projects-mistaber/memory/feedback_hook_failures.md`

- [ ] **Step 1: Clean MEMORY.md**

Remove the D3 bug fix recipes and Chrome DevTools debugging notes (these are debugging solutions that belong in code/commits, not memory). Keep the Mistaber Project Structure entry as a project-type memory.

Replace MEMORY.md contents with:
```markdown
# Project Memory

## Project

- [Mistaber Project Structure](project_structure.md) — Frontend/backend/ontology architecture

## Feedback

- [Hook Failure Patterns](feedback_hook_failures.md) — Common hook blocks and how to resolve them
```

- [ ] **Step 2: Create project_structure.md**

Create `/home/dev/.claude/projects/-home-dev-projects-mistaber/memory/project_structure.md`:

```markdown
---
name: Mistaber Project Structure
description: Core architecture — frontend, backend, ontology pipeline, plugin system
type: project
---

- Frontend: `dashboard/frontend/` (Vite + React + shadcn)
- Backend: `dashboard/backend/` (FastAPI + Strawberry GraphQL + SQLAlchemy)
- Ontology pipeline: `dsl/*.hll` → `python -m mistaber.dsl.build` → `ontology/*.lp`
- Plugin: `marketplace/plugins/mistaber-skills/` (hooks, skills, lib)
- Agent client: `marketplace/plugins/mistaber-skills/lib/mistaber_client.py`

**Why:** Understanding the architecture is essential for any modification.
**How to apply:** Always write to `dsl/`, never to `ontology/`. Use `mistaber_client` for dashboard communication. Frontend changes go in `dashboard/frontend/src/`.
```

- [ ] **Step 3: Create feedback_hook_failures.md**

Create `/home/dev/.claude/projects/-home-dev-projects-mistaber/memory/feedback_hook_failures.md`:

```markdown
---
name: Hook Failure Patterns
description: Common hook blocks during encoding sessions and how to resolve them
type: feedback
---

Common blocks and resolutions:

1. **ontology-guard blocks Write** — You tried to write to `ontology/`. Write `.hll` to `dsl/` instead, then run `python -m mistaber.dsl.build`.
2. **encoding-guard blocks Write** — Missing `@declare`, `@encoding_note`, `@makor`, or `@madrega`. Read the error message for the specific missing directive.
3. **phase-gate blocks Write** — The required checkpoint isn't approved yet. Complete the current phase and get human approval first.
4. **git-commit-guard blocks commit** — Review checkpoint not approved, or API unreachable. Ensure dashboard is running.
5. **checkpoint-enforcement blocks Stop** — DoD incomplete: missing test files, no notes logged, or unarchived artifacts.

**Why:** These blocks are intentional safety gates. Don't try to work around them — fix the underlying issue.
**How to apply:** When blocked, read the error message carefully. It tells you exactly what's missing and how to fix it.
```

- [ ] **Step 4: Commit**

```bash
git add -A /home/dev/.claude/projects/-home-dev-projects-mistaber/memory/
git commit -m "fix(memory): clean up debugging recipes, add workflow-relevant memories"
```

---

## Task 10: Final verification

- [ ] **Step 1: Validate all hook JSON**

Run: `python3 -c "import json; json.load(open('marketplace/plugins/mistaber-skills/hooks/hooks.json')); print('hooks.json: valid')"`

- [ ] **Step 2: Verify all hook scripts parse**

Run: `python3 -c "import py_compile; [py_compile.compile(f'marketplace/plugins/mistaber-skills/hooks/scripts/{s}.py', doraise=True) for s in ['phase-gate', 'checkpoint-enforcement', 'encoding-guard', 'ontology-guard', 'sefaria-guard']]" && echo "All scripts compile"`

- [ ] **Step 3: Run ruff**

Run: `ruff check marketplace/plugins/mistaber-skills/hooks/scripts/ && ruff format --check marketplace/plugins/mistaber-skills/hooks/scripts/`

- [ ] **Step 4: Fix any ruff issues**

Run: `ruff check --fix marketplace/plugins/mistaber-skills/hooks/scripts/ && ruff format marketplace/plugins/mistaber-skills/hooks/scripts/`

- [ ] **Step 5: Commit if needed**

```bash
git add marketplace/plugins/mistaber-skills/hooks/
git commit -m "style: apply ruff formatting to hook scripts"
```
