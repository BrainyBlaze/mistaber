# Session Management DB Refactoring Design

Date: 2026-02-04
Status: Draft

## Problem

Session workflow state lives in two places:

1. `.mistaber-session.yaml` (in worktree) - Rich workflow data: checkpoints, artifacts, test results, complexity scores, source chain, notes. Read/written by 6 skills and 7 hooks.
2. SQLite database - Basic metadata: name, seif, phase, status, git info. Read by dashboard frontend via GraphQL.

The dashboard cannot display checkpoint details, artifacts, test results, or complexity scores because that data exists only in YAML files. The two systems are not synchronized.

## Design Decisions

- **DB as single source of truth** - Eliminate YAML entirely. All session state lives in the database.
- **REST API for agent access** - Agent hooks/skills call `http://localhost:8001/api/session/...` endpoints. Backend already has DB access.
- **Separate tables** - Checkpoint, SourceChainEntry, SessionNote as normalized tables with FK to Session.
- **No YAML fallback** - Clean break. If backend is down, hooks fail gracefully.

## Database Schema

### Extended Session Table

Add workflow-specific columns to the existing `sessions` table:

```python
class Session(Base):
    __tablename__ = "sessions"

    # --- Existing columns (unchanged) ---
    id: str                     # UUID PK
    user_id: str                # FK → users
    name: str                   # Display name
    seif: str                   # Seif reference
    phase: str                  # Current phase
    status: str                 # initializing|ready|active|paused|completed|error
    branch_name: str | None     # Git branch
    worktree_path: str | None   # Worktree filesystem path
    terminal_pid: int | None    # Active terminal PID
    claude_session_id: str | None  # Claude --resume ID
    created_at: datetime
    updated_at: datetime | None
    error_message: str | None

    # --- New columns ---
    target_seif: str | None         # "YD:87:3" format (structured reference)
    complexity_score: int            # 1-10 scale, default 0
    complexity_factors: dict | None  # JSON: {machloket_count, commentary_depth, chain_length, cross_references, novel_predicates}
    questions_pending: int           # Default 0
    questions_resolved: int          # Default 0
    dependencies: dict | None        # JSON: {required: [], optional: []}
    metrics: dict | None             # JSON: {rules_count, base_rules, world_specific_rules, machloket_count, test_count, worlds: []}
    started: datetime | None         # Encoding workflow start time (distinct from created_at)
    last_activity: datetime | None   # Last agent activity

    # --- Relationships ---
    checkpoints: list[Checkpoint]
    source_chain: list[SourceChainEntry]
    notes: list[SessionNote]
```

### Checkpoint Table (new)

One row per phase per session. Created when session is created (5 rows, all `not_started`).

```python
class Checkpoint(Base):
    __tablename__ = "checkpoints"

    id: str                         # UUID PK
    session_id: str                 # FK → sessions (indexed)
    phase: str                      # corpus-prep | hll-encode | validate | review | commit
    status: str                     # not_started | in_progress | pending_review | approved | tests_failed | compile_failed | tests_passed | complete
    approved_by: str | None         # Human identifier when approved
    completed_at: datetime | None   # When status changed to approved/complete
    artifacts: list[dict] | None    # JSON: [{path, type, size?}]
    test_results: dict | None       # JSON: {passed, failed, skipped, errors} (validate phase)
    compile_results: dict | None    # JSON: {success, status, error_type} (validate phase)
    metadata: dict | None           # JSON: phase-specific extra data (rules_count, worlds, checklist_complete, etc.)

    # Unique constraint: one checkpoint per phase per session
    __table_args__ = (UniqueConstraint('session_id', 'phase'),)
```

### SourceChainEntry Table (new)

Audit trail of Sefaria fetches during corpus preparation.

```python
class SourceChainEntry(Base):
    __tablename__ = "source_chain_entries"

    id: str                     # UUID PK
    session_id: str             # FK → sessions (indexed)
    tool: str                   # get_text | text_search | get_links | english_semantic_search | etc.
    reference: str              # What was queried (ref, query string, topic slug)
    category: str               # text_fetch | links_fetch | search | topic_lookup | dictionary | semantic
    fetched: bool               # Whether fetch succeeded (default True)
    timestamp: datetime         # When the fetch occurred
```

### SessionNote Table (new)

Timestamped observations from the agent during encoding.

```python
class SessionNote(Base):
    __tablename__ = "session_notes"

    id: str                     # UUID PK
    session_id: str             # FK → sessions (indexed)
    phase: str                  # Which phase the note was made during
    note: str                   # Free-text observation
    timestamp: datetime         # When the note was recorded
```

## REST API Endpoints

All endpoints are on the existing FastAPI backend at `http://localhost:8001`.

### Authentication

When the backend spawns a tmux session for a dashboard session, it sets environment variables:
- `MISTABER_SESSION_ID` - The session UUID
- `MISTABER_API_TOKEN` - A scoped JWT token valid only for this session's state endpoints

Hooks/skills read these from the environment and pass them in API calls.

### Endpoint Table

| Endpoint | Method | Body | Response | Used By |
|----------|--------|------|----------|---------|
| `/api/session/{id}/state` | GET | - | Full session state (phase, checkpoints, metrics, etc.) | session-init hook, all skills |
| `/api/session/{id}/phase` | PUT | `{phase: str}` | Updated session | Each skill at phase start |
| `/api/session/{id}/status` | PUT | `{status: str, error_message?: str}` | Updated session | Skills on completion/error |
| `/api/session/{id}/checkpoint/{phase}` | GET | - | Single checkpoint | Phase-gate hook, skills |
| `/api/session/{id}/checkpoint/{phase}` | PUT | `{status, approved_by?, artifacts?, test_results?, compile_results?, metadata?}` | Updated checkpoint | Skills, validation-handler hook |
| `/api/session/{id}/source-chain` | POST | `{tool, reference, category}` | Created entry | sefaria-logger hook |
| `/api/session/{id}/notes` | POST | `{phase, note}` | Created note | Skills |
| `/api/session/{id}/notes` | GET | - | List of notes | Review skill, dashboard |
| `/api/session/{id}/complexity` | PUT | `{score: int, factors: dict}` | Updated session | corpus-prep skill |
| `/api/session/{id}/metrics` | PUT | `{rules_count?, base_rules?, ...}` | Updated session | hll-encode, validate skills |
| `/api/session/{id}/dependencies` | PUT | `{required: [], optional: []}` | Updated session | corpus-prep skill |
| `/api/session/{id}/questions` | PUT | `{pending: int, resolved: int}` | Updated session | Skills |

### Example Hook Migration

**Before (YAML):**
```python
# session-init.py
def load_session_state():
    session_path = Path(".mistaber-session.yaml")
    if not session_path.exists():
        return None
    with open(session_path) as f:
        return yaml.safe_load(f)
```

**After (REST API):**
```python
# session-init.py
import os, requests

def load_session_state():
    session_id = os.environ.get("MISTABER_SESSION_ID")
    token = os.environ.get("MISTABER_API_TOKEN")
    if not session_id or not token:
        return None
    try:
        resp = requests.get(
            f"http://localhost:8001/api/session/{session_id}/state",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return resp.json()
    except requests.RequestException:
        pass
    return None
```

**Before (phase-gate hook writing):**
```python
# validation-handler.py
session["checkpoints"]["validate"]["test_results"] = {"passed": 5, "failed": 0}
with open(".mistaber-session.yaml", "w") as f:
    yaml.dump(session, f)
```

**After (REST API):**
```python
# validation-handler.py
requests.put(
    f"http://localhost:8001/api/session/{session_id}/checkpoint/validate",
    json={"test_results": {"passed": 5, "failed": 0}},
    headers={"Authorization": f"Bearer {token}"},
)
```

## GraphQL Schema Extensions

Extend the existing GraphQL types to expose the new data:

```graphql
type Session {
  # existing fields...
  id: ID!
  name: String!
  seif: String!
  phase: Phase!
  status: SessionStatus!
  createdAt: DateTime!

  # new fields
  targetSeif: String
  complexityScore: Int!
  complexityFactors: JSON
  questionsPending: Int!
  questionsResolved: Int!
  dependencies: JSON
  metrics: JSON
  started: DateTime
  lastActivity: DateTime

  # new relationships
  checkpoints: [Checkpoint!]!
  sourceChain: [SourceChainEntry!]!
  notes: [SessionNote!]!
}

type Checkpoint {
  id: ID!
  phase: String!
  status: CheckpointStatus!
  approvedBy: String
  completedAt: DateTime
  artifacts: [Artifact!]!
  testResults: JSON
  compileResults: JSON
  metadata: JSON
}

type SourceChainEntry {
  id: ID!
  tool: String!
  reference: String!
  category: String!
  fetched: Boolean!
  timestamp: DateTime!
}

type SessionNote {
  id: ID!
  phase: String!
  note: String!
  timestamp: DateTime!
}

enum CheckpointStatus {
  NOT_STARTED
  IN_PROGRESS
  PENDING_REVIEW
  APPROVED
  TESTS_FAILED
  COMPILE_FAILED
  TESTS_PASSED
  COMPLETE
}
```

## Hook and Skill Modifications

### Shared Client Library

Create `mistaber_client.py` as a shared utility for all hooks/skills:

```python
# marketplace/plugins/mistaber-skills/lib/mistaber_client.py
"""Client for Mistaber session state API."""

import os
import requests
from typing import Optional

API_BASE = os.environ.get("MISTABER_API_BASE", "http://localhost:8001")

def _session_id() -> Optional[str]:
    return os.environ.get("MISTABER_SESSION_ID")

def _headers() -> dict:
    token = os.environ.get("MISTABER_API_TOKEN")
    return {"Authorization": f"Bearer {token}"} if token else {}

def get_state() -> Optional[dict]:
    """Get full session state."""
    sid = _session_id()
    if not sid:
        return None
    try:
        r = requests.get(f"{API_BASE}/api/session/{sid}/state", headers=_headers(), timeout=5)
        return r.json() if r.status_code == 200 else None
    except requests.RequestException:
        return None

def get_checkpoint(phase: str) -> Optional[dict]:
    """Get checkpoint for a specific phase."""
    sid = _session_id()
    if not sid:
        return None
    try:
        r = requests.get(f"{API_BASE}/api/session/{sid}/checkpoint/{phase}", headers=_headers(), timeout=5)
        return r.json() if r.status_code == 200 else None
    except requests.RequestException:
        return None

def update_checkpoint(phase: str, **kwargs) -> bool:
    """Update checkpoint fields (status, artifacts, test_results, etc.)."""
    sid = _session_id()
    if not sid:
        return False
    try:
        r = requests.put(f"{API_BASE}/api/session/{sid}/checkpoint/{phase}", json=kwargs, headers=_headers(), timeout=5)
        return r.status_code == 200
    except requests.RequestException:
        return False

def update_phase(phase: str) -> bool:
    """Set current phase."""
    sid = _session_id()
    if not sid:
        return False
    try:
        r = requests.put(f"{API_BASE}/api/session/{sid}/phase", json={"phase": phase}, headers=_headers(), timeout=5)
        return r.status_code == 200
    except requests.RequestException:
        return False

def log_source_fetch(tool: str, reference: str, category: str) -> bool:
    """Log a Sefaria source fetch."""
    sid = _session_id()
    if not sid:
        return False
    try:
        r = requests.post(
            f"{API_BASE}/api/session/{sid}/source-chain",
            json={"tool": tool, "reference": reference, "category": category},
            headers=_headers(), timeout=5,
        )
        return r.status_code in (200, 201)
    except requests.RequestException:
        return False

def add_note(phase: str, note: str) -> bool:
    """Add a session note."""
    sid = _session_id()
    if not sid:
        return False
    try:
        r = requests.post(
            f"{API_BASE}/api/session/{sid}/notes",
            json={"phase": phase, "note": note},
            headers=_headers(), timeout=5,
        )
        return r.status_code in (200, 201)
    except requests.RequestException:
        return False

def update_complexity(score: int, factors: dict) -> bool:
    """Update complexity score and factors."""
    sid = _session_id()
    if not sid:
        return False
    try:
        r = requests.put(
            f"{API_BASE}/api/session/{sid}/complexity",
            json={"score": score, "factors": factors},
            headers=_headers(), timeout=5,
        )
        return r.status_code == 200
    except requests.RequestException:
        return False

def update_metrics(**kwargs) -> bool:
    """Update encoding metrics."""
    sid = _session_id()
    if not sid:
        return False
    try:
        r = requests.put(f"{API_BASE}/api/session/{sid}/metrics", json=kwargs, headers=_headers(), timeout=5)
        return r.status_code == 200
    except requests.RequestException:
        return False
```

### Hook Modifications Summary

| Hook | Current Behavior | New Behavior |
|------|-----------------|--------------|
| **session-init** | Reads `.mistaber-session.yaml` | Calls `client.get_state()` |
| **phase-gate** | Reads YAML checkpoint status | Calls `client.get_checkpoint(phase)` |
| **encoding-guard** | No YAML interaction (checks file content) | No change needed (validates .lp syntax) |
| **sefaria-logger** | Writes to `.mistaber-artifacts/source-chain-log.yaml` | Calls `client.log_source_fetch()` |
| **validation-handler** | Reads/writes YAML test_results | Calls `client.update_checkpoint("validate", ...)` |
| **checkpoint-enforcement** | Reads YAML, updates `last_activity` | Calls `client.get_state()` for display, API for `last_activity` |
| **git-commit-guard** | Reads YAML checkpoint status | Calls `client.get_checkpoint("review")` |

### Skill Modifications Summary

| Skill | YAML Reads to Replace | YAML Writes to Replace |
|-------|----------------------|----------------------|
| **corpus-prep** | target_seif, current_phase | phase, checkpoint status/artifacts, complexity |
| **hll-encode** | corpus-prep checkpoint, target_seif | phase, checkpoint status/artifacts |
| **validate** | hll-encode checkpoint, target_seif | phase, checkpoint status/results |
| **review** | validate checkpoint, all artifacts | phase, checkpoint status/artifacts |
| **commit** | all checkpoints, metrics | phase, checkpoint status, commit_hash |

Skills are prompt-based (SKILL.md files) not executable scripts, so the modifications are in their instructions - telling Claude to use the API client instead of reading/writing YAML.

## Backend Implementation

### Session State Service

Extend `SessionService` with methods for the new endpoints:

```python
class SessionService:
    # ... existing methods ...

    async def get_full_state(self, session_id: str) -> dict:
        """Return complete session state as a dict (replaces YAML read)."""
        session = await self.get_session(session_id)
        checkpoints = await self._get_checkpoints(session_id)
        source_chain = await self._get_source_chain(session_id)
        notes = await self._get_notes(session_id)
        return {
            "current_phase": session.phase,
            "target_seif": session.target_seif,
            "status": session.status,
            "started": session.started,
            "last_activity": session.last_activity,
            "complexity_score": session.complexity_score,
            "complexity_factors": session.complexity_factors,
            "questions_pending": session.questions_pending,
            "questions_resolved": session.questions_resolved,
            "dependencies": session.dependencies,
            "metrics": session.metrics,
            "checkpoints": {cp.phase: _checkpoint_to_dict(cp) for cp in checkpoints},
            "source_chain": [_source_entry_to_dict(e) for e in source_chain],
            "notes": [_note_to_dict(n) for n in notes],
        }

    async def update_checkpoint(self, session_id: str, phase: str, **kwargs) -> Checkpoint:
        """Update a checkpoint for a given phase."""
        ...

    async def add_source_chain_entry(self, session_id: str, tool: str, reference: str, category: str) -> SourceChainEntry:
        """Log a Sefaria fetch."""
        ...

    async def add_note(self, session_id: str, phase: str, note: str) -> SessionNote:
        """Add a session note."""
        ...
```

### FastAPI Router

```python
# app/api/session_state.py
from fastapi import APIRouter, Depends, HTTPException
router = APIRouter(prefix="/api/session/{session_id}", tags=["session-state"])

@router.get("/state")
async def get_state(session_id: str, ...): ...

@router.put("/phase")
async def update_phase(session_id: str, body: PhaseUpdate, ...): ...

@router.get("/checkpoint/{phase}")
async def get_checkpoint(session_id: str, phase: str, ...): ...

@router.put("/checkpoint/{phase}")
async def update_checkpoint(session_id: str, phase: str, body: CheckpointUpdate, ...): ...

@router.post("/source-chain")
async def add_source_entry(session_id: str, body: SourceChainCreate, ...): ...

@router.post("/notes")
async def add_note(session_id: str, body: NoteCreate, ...): ...

@router.get("/notes")
async def get_notes(session_id: str, ...): ...

@router.put("/complexity")
async def update_complexity(session_id: str, body: ComplexityUpdate, ...): ...

@router.put("/metrics")
async def update_metrics(session_id: str, body: MetricsUpdate, ...): ...

@router.put("/dependencies")
async def update_dependencies(session_id: str, body: DependenciesUpdate, ...): ...

@router.put("/questions")
async def update_questions(session_id: str, body: QuestionsUpdate, ...): ...
```

### Token Injection

When the backend creates a tmux session (in `main.py`), inject the auth environment:

```python
# In session_terminal_websocket, after ensure_session:
env_vars = {
    "MISTABER_SESSION_ID": session_id,
    "MISTABER_API_TOKEN": generate_session_scoped_token(session.id, user.id),
    "MISTABER_API_BASE": "http://localhost:8001",
}
for key, val in env_vars.items():
    terminal_manager._send_tmux_keys(terminal_id, f"export {key}={val}")
```

## Frontend Integration

### Updated GraphQL Queries

```graphql
query GetSession($id: ID!) {
  session(id: $id) {
    id
    name
    targetSeif
    phase
    status
    complexityScore
    complexityFactors
    metrics
    lastActivity
    checkpoints {
      phase
      status
      approvedBy
      completedAt
      artifacts { path type }
      testResults
      compileResults
    }
    sourceChain {
      tool
      reference
      category
      timestamp
    }
    notes {
      phase
      note
      timestamp
    }
  }
}
```

### SessionDetailView Enhancement

The existing `SessionDetailView` component can now display:
- Phase timeline with real checkpoint statuses (not inferred from phase index)
- Artifact lists per phase
- Test/compile results from validate phase
- Complexity radar chart
- Source chain audit log
- Agent notes timeline

These views are already designed in `docs/plans/2026-02-02-session-view-redesign.md` but lacked the data source. This refactoring provides it.

## Migration Strategy

### Phase 1: Schema & API
1. Create Alembic migration for new tables and columns
2. Implement `SessionService` extensions
3. Implement REST API router
4. Add token generation for session-scoped auth
5. Wire router into FastAPI app

### Phase 2: Hook/Skill Migration
6. Create `mistaber_client.py` shared library
7. Migrate `session-init` hook (read-only, lowest risk)
8. Migrate `phase-gate` hook
9. Migrate `sefaria-logger` hook
10. Migrate `validation-handler` hook
11. Migrate `checkpoint-enforcement` hook
12. Migrate `git-commit-guard` hook
13. Update skill SKILL.md files to reference API client

### Phase 3: Frontend & GraphQL
14. Extend GraphQL types with new fields
15. Update resolvers to use extended data
16. Update `SessionDetailView` to display checkpoints, artifacts, metrics
17. Add source chain and notes views

### Phase 4: Cleanup
18. Remove `.mistaber-session.yaml` template
19. Remove YAML read/write from hooks
20. Update plugin README and documentation
21. Delete `source-chain-log.yaml` artifact creation

## Token Scoping

Session-scoped tokens limit what the agent can access:

```python
def generate_session_scoped_token(session_id: str, user_id: str) -> str:
    """Generate a JWT token scoped to a specific session."""
    payload = {
        "sub": user_id,
        "session_id": session_id,
        "scope": "session_state",
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")
```

The API endpoints validate that the token's `session_id` matches the requested resource.

## Error Handling

If the backend is unreachable (e.g., backend restarted):
- Hooks return `{"continue": true}` with a warning message
- No workflow blocking occurs - the agent can continue working
- State writes are lost but the agent can retry on next operation
- The `checkpoint-enforcement` Stop hook logs a warning about unsaved state

This is acceptable because:
- The backend restarts in seconds
- Hooks retry on next invocation
- The tmux session (and Claude Code) continues running regardless
