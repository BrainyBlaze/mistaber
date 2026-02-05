# Session DB Refactoring Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Migrate session workflow state from YAML files to the SQLite database, expose via REST API for agent hooks/skills, and extend GraphQL/frontend to display the rich data.

**Architecture:** Extend the existing SQLAlchemy schema with Checkpoint, SourceChainEntry, and SessionNote tables. Add a FastAPI REST router (`/api/session/...`) for agent hooks. Extend GraphQL types and frontend views to show checkpoints, artifacts, test results, and source chain.

**Tech Stack:** FastAPI, SQLAlchemy async, Alembic, Strawberry GraphQL, React 19, React Query, Zustand, TypeScript

**Design doc:** `docs/plans/2026-02-04-session-db-refactoring-design.md`

---

## Phase 1: Database Schema Extension

### Task 1.1: Add New Models (Checkpoint, SourceChainEntry, SessionNote)

**Files:**
- Modify: `dashboard/backend/app/db/models.py`

**Step 1: Add the three new models to models.py**

Add after the `SessionEvent` class:

```python
class Checkpoint(Base):
    __tablename__ = "checkpoints"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    session_id: Mapped[str] = mapped_column(String(36), ForeignKey("sessions.id"), nullable=False, index=True)
    phase: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="not_started")
    approved_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    artifacts: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    test_results: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    compile_results: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    checkpoint_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    session: Mapped["Session"] = relationship("Session", back_populates="checkpoints")

    __table_args__ = (UniqueConstraint("session_id", "phase", name="uq_checkpoint_session_phase"),)

    def __repr__(self) -> str:
        return f"<Checkpoint {self.phase}={self.status}>"


class SourceChainEntry(Base):
    __tablename__ = "source_chain_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    session_id: Mapped[str] = mapped_column(String(36), ForeignKey("sessions.id"), nullable=False, index=True)
    tool: Mapped[str] = mapped_column(String(100), nullable=False)
    reference: Mapped[str] = mapped_column(String(500), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    fetched: Mapped[bool] = mapped_column(default=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    session: Mapped["Session"] = relationship("Session", back_populates="source_chain")

    def __repr__(self) -> str:
        return f"<SourceChainEntry {self.tool}: {self.reference}>"


class SessionNote(Base):
    __tablename__ = "session_notes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    session_id: Mapped[str] = mapped_column(String(36), ForeignKey("sessions.id"), nullable=False, index=True)
    phase: Mapped[str] = mapped_column(String(50), nullable=False)
    note: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    session: Mapped["Session"] = relationship("Session", back_populates="notes")

    def __repr__(self) -> str:
        return f"<SessionNote {self.phase}: {self.note[:30]}>"
```

**Step 2: Add new columns to Session model and relationships**

Add these imports at the top of `models.py`:
```python
from sqlalchemy import UniqueConstraint
```

Add new columns to `Session` class (after `error_message`):
```python
    # Workflow state (replaces YAML)
    target_seif: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    complexity_score: Mapped[int] = mapped_column(Integer, default=0)
    complexity_factors: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    questions_pending: Mapped[int] = mapped_column(Integer, default=0)
    questions_resolved: Mapped[int] = mapped_column(Integer, default=0)
    dependencies: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    metrics: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    started: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    last_activity: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
```

Add new relationships to `Session` class (after the `events` relationship):
```python
    checkpoints: Mapped[List["Checkpoint"]] = relationship("Checkpoint", back_populates="session", cascade="all, delete-orphan")
    source_chain: Mapped[List["SourceChainEntry"]] = relationship("SourceChainEntry", back_populates="session", cascade="all, delete-orphan")
    notes: Mapped[List["SessionNote"]] = relationship("SessionNote", back_populates="session", cascade="all, delete-orphan")
```

**Step 3: Commit**

```bash
git add dashboard/backend/app/db/models.py
git commit -m "feat(db): add Checkpoint, SourceChainEntry, SessionNote models"
```

---

### Task 1.2: Create Alembic Migration

**Files:**
- Create: `dashboard/backend/app/db/migrations/versions/<auto>_add_session_workflow_tables.py`

**Step 1: Generate migration**

```bash
cd dashboard/backend
source .venv/bin/activate
alembic revision --autogenerate -m "add session workflow tables"
```

**Step 2: Review generated migration file**

Open the generated file in `app/db/migrations/versions/` and verify it creates:
- `checkpoints` table with all columns and unique constraint
- `source_chain_entries` table
- `session_notes` table
- New columns on `sessions` table (target_seif, complexity_score, etc.)

**Step 3: Run migration**

```bash
alembic upgrade head
```

Expected: Tables created successfully.

**Step 4: Verify**

```bash
python -c "
import sqlite3
conn = sqlite3.connect('../../.mistaber/dashboard.db')
tables = conn.execute(\"SELECT name FROM sqlite_master WHERE type='table'\").fetchall()
print([t[0] for t in tables])
conn.close()
"
```

Expected: `['users', 'sessions', 'session_events', 'checkpoints', 'source_chain_entries', 'session_notes', ...]`

**Step 5: Commit**

```bash
git add dashboard/backend/app/db/migrations/
git commit -m "feat(db): migration for session workflow tables"
```

---

### Task 1.3: Extend SessionService with Checkpoint CRUD

**Files:**
- Modify: `dashboard/backend/app/services/session_service.py`
- Create: `dashboard/backend/tests/unit/test_session_service.py`

**Step 1: Write tests for new service methods**

Create `tests/unit/test_session_service.py`:

```python
"""Tests for SessionService checkpoint and workflow state methods."""

import pytest
import pytest_asyncio
from app.services.session_service import SessionService
from app.db.models import Session, Checkpoint, SourceChainEntry, SessionNote

pytestmark = pytest.mark.asyncio

PHASES = ["corpus-prep", "hll-encode", "validate", "review", "commit"]


async def test_create_session_creates_checkpoints(test_session, test_user):
    """Creating a session should auto-create 5 checkpoint rows."""
    service = SessionService(test_session)
    session = await service.create_session(
        user_id=test_user.id, name="YD 87:3", seif="YD_87_3"
    )
    checkpoints = await service.get_checkpoints(session.id)
    assert len(checkpoints) == 5
    assert all(cp.status == "not_started" for cp in checkpoints)
    assert [cp.phase for cp in checkpoints] == PHASES


async def test_get_checkpoint(test_session, test_user):
    """Should retrieve a specific checkpoint by phase."""
    service = SessionService(test_session)
    session = await service.create_session(
        user_id=test_user.id, name="test", seif="test"
    )
    cp = await service.get_checkpoint(session.id, "corpus-prep")
    assert cp is not None
    assert cp.phase == "corpus-prep"
    assert cp.status == "not_started"


async def test_update_checkpoint(test_session, test_user):
    """Should update checkpoint status and fields."""
    service = SessionService(test_session)
    session = await service.create_session(
        user_id=test_user.id, name="test", seif="test"
    )
    cp = await service.update_checkpoint(
        session.id, "corpus-prep",
        status="pending_review",
        artifacts=[{"path": "corpus-report.md", "type": "report"}],
    )
    assert cp.status == "pending_review"
    assert len(cp.artifacts) == 1
    assert cp.artifacts[0]["path"] == "corpus-report.md"


async def test_add_source_chain_entry(test_session, test_user):
    """Should log a Sefaria fetch."""
    service = SessionService(test_session)
    session = await service.create_session(
        user_id=test_user.id, name="test", seif="test"
    )
    entry = await service.add_source_chain_entry(
        session.id, tool="get_text", reference="YD 87:3", category="text_fetch"
    )
    assert entry.tool == "get_text"
    assert entry.reference == "YD 87:3"

    entries = await service.get_source_chain(session.id)
    assert len(entries) == 1


async def test_add_note(test_session, test_user):
    """Should add a timestamped note."""
    service = SessionService(test_session)
    session = await service.create_session(
        user_id=test_user.id, name="test", seif="test"
    )
    note = await service.add_note(session.id, "corpus-prep", "Shach unclear on sk 3")
    assert note.phase == "corpus-prep"
    assert note.note == "Shach unclear on sk 3"

    notes = await service.get_notes(session.id)
    assert len(notes) == 1


async def test_get_full_state(test_session, test_user):
    """Should return complete session state dict."""
    service = SessionService(test_session)
    session = await service.create_session(
        user_id=test_user.id, name="YD 87:3", seif="YD_87_3"
    )
    state = await service.get_full_state(session.id)
    assert state["current_phase"] == "corpus_prep"
    assert "checkpoints" in state
    assert len(state["checkpoints"]) == 5
    assert "source_chain" in state
    assert "notes" in state


async def test_update_complexity(test_session, test_user):
    """Should update complexity score and factors."""
    service = SessionService(test_session)
    session = await service.create_session(
        user_id=test_user.id, name="test", seif="test"
    )
    updated = await service.update_session(
        session.id,
        complexity_score=7,
        complexity_factors={"machloket_count": 3, "commentary_depth": 2},
    )
    assert updated.complexity_score == 7
    assert updated.complexity_factors["machloket_count"] == 3
```

**Step 2: Run tests to verify they fail**

```bash
cd dashboard/backend
pytest tests/unit/test_session_service.py -v
```

Expected: FAIL - methods like `get_checkpoints`, `get_checkpoint`, `update_checkpoint`, etc. don't exist yet.

**Step 3: Implement new service methods**

Add to `session_service.py`:

```python
from app.db.models import Session, SessionEvent, User, Checkpoint, SourceChainEntry, SessionNote

CHECKPOINT_PHASES = ["corpus-prep", "hll-encode", "validate", "review", "commit"]
```

Add methods to `SessionService`:

```python
    async def create_session(self, user_id, name, seif, **kwargs) -> Session:
        # ... existing code ...
        # After session is created and committed, create 5 checkpoint rows:
        for phase in CHECKPOINT_PHASES:
            cp = Checkpoint(session_id=session.id, phase=phase, status="not_started")
            self.db.add(cp)
        await self.db.commit()
        await self.db.refresh(session)
        # ... log event ...
        return session

    async def get_checkpoints(self, session_id: str) -> List[Checkpoint]:
        result = await self.db.execute(
            select(Checkpoint)
            .where(Checkpoint.session_id == session_id)
            .order_by(Checkpoint.phase)
        )
        return list(result.scalars().all())

    async def get_checkpoint(self, session_id: str, phase: str) -> Optional[Checkpoint]:
        result = await self.db.execute(
            select(Checkpoint)
            .where(Checkpoint.session_id == session_id, Checkpoint.phase == phase)
        )
        return result.scalar_one_or_none()

    async def update_checkpoint(self, session_id: str, phase: str, **kwargs) -> Optional[Checkpoint]:
        cp = await self.get_checkpoint(session_id, phase)
        if not cp:
            return None
        old_status = cp.status
        for key, value in kwargs.items():
            if hasattr(cp, key):
                setattr(cp, key, value)
        await self.db.commit()
        await self.db.refresh(cp)
        if "status" in kwargs and kwargs["status"] != old_status:
            await self._log_event(
                session_id, "CHECKPOINT_CHANGED",
                old_value={"phase": phase, "status": old_status},
                new_value={"phase": phase, "status": kwargs["status"]},
            )
        return cp

    async def get_source_chain(self, session_id: str) -> List[SourceChainEntry]:
        result = await self.db.execute(
            select(SourceChainEntry)
            .where(SourceChainEntry.session_id == session_id)
            .order_by(SourceChainEntry.timestamp)
        )
        return list(result.scalars().all())

    async def add_source_chain_entry(
        self, session_id: str, tool: str, reference: str, category: str
    ) -> SourceChainEntry:
        entry = SourceChainEntry(
            session_id=session_id, tool=tool, reference=reference, category=category
        )
        self.db.add(entry)
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    async def get_notes(self, session_id: str) -> List[SessionNote]:
        result = await self.db.execute(
            select(SessionNote)
            .where(SessionNote.session_id == session_id)
            .order_by(SessionNote.timestamp)
        )
        return list(result.scalars().all())

    async def add_note(self, session_id: str, phase: str, note: str) -> SessionNote:
        n = SessionNote(session_id=session_id, phase=phase, note=note)
        self.db.add(n)
        await self.db.commit()
        await self.db.refresh(n)
        return n

    async def get_full_state(self, session_id: str) -> Optional[dict]:
        session = await self.get_session(session_id)
        if not session:
            return None
        checkpoints = await self.get_checkpoints(session_id)
        source_chain = await self.get_source_chain(session_id)
        notes = await self.get_notes(session_id)
        return {
            "current_phase": session.phase,
            "target_seif": session.target_seif,
            "status": session.status,
            "started": session.started.isoformat() if session.started else None,
            "last_activity": session.last_activity.isoformat() if session.last_activity else None,
            "complexity_score": session.complexity_score,
            "complexity_factors": session.complexity_factors,
            "questions_pending": session.questions_pending,
            "questions_resolved": session.questions_resolved,
            "dependencies": session.dependencies,
            "metrics": session.metrics,
            "checkpoints": {
                cp.phase: {
                    "status": cp.status,
                    "approved_by": cp.approved_by,
                    "completed_at": cp.completed_at.isoformat() if cp.completed_at else None,
                    "artifacts": cp.artifacts or [],
                    "test_results": cp.test_results,
                    "compile_results": cp.compile_results,
                    "metadata": cp.checkpoint_metadata,
                }
                for cp in checkpoints
            },
            "source_chain": [
                {
                    "tool": e.tool,
                    "reference": e.reference,
                    "category": e.category,
                    "fetched": e.fetched,
                    "timestamp": e.timestamp.isoformat(),
                }
                for e in source_chain
            ],
            "notes": [
                {
                    "phase": n.phase,
                    "note": n.note,
                    "timestamp": n.timestamp.isoformat(),
                }
                for n in notes
            ],
        }
```

**Step 4: Run tests**

```bash
pytest tests/unit/test_session_service.py -v
```

Expected: All PASS.

**Step 5: Commit**

```bash
git add dashboard/backend/app/services/session_service.py dashboard/backend/tests/unit/test_session_service.py
git commit -m "feat(service): extend SessionService with checkpoint, source chain, notes CRUD"
```

---

## Phase 2: REST API for Agent Access

### Task 2.1: Create Session State API Router

**Files:**
- Create: `dashboard/backend/app/api/__init__.py`
- Create: `dashboard/backend/app/api/session_state.py`
- Create: `dashboard/backend/tests/unit/test_session_state_api.py`

**Step 1: Create the API package**

Create `app/api/__init__.py`:
```python
```

**Step 2: Write failing tests for the REST endpoints**

Create `tests/unit/test_session_state_api.py`:

```python
"""Tests for session state REST API."""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.db.models import Session
from app.services.session_service import SessionService

pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture
async def session_with_checkpoints(test_session, test_user):
    """Create a session with checkpoints for testing."""
    service = SessionService(test_session)
    session = await service.create_session(
        user_id=test_user.id, name="YD 87:3", seif="YD_87_3"
    )
    return session


async def test_get_state(mock_async_session_local, test_token, session_with_checkpoints):
    """GET /api/session/{id}/state returns full state."""
    sid = session_with_checkpoints.id
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(
            f"/api/session/{sid}/state",
            headers={"Authorization": f"Bearer {test_token}"},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert "checkpoints" in data
    assert "corpus-prep" in data["checkpoints"]
    assert data["checkpoints"]["corpus-prep"]["status"] == "not_started"


async def test_update_phase(mock_async_session_local, test_token, session_with_checkpoints):
    """PUT /api/session/{id}/phase updates phase."""
    sid = session_with_checkpoints.id
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.put(
            f"/api/session/{sid}/phase",
            json={"phase": "hll_encode"},
            headers={"Authorization": f"Bearer {test_token}"},
        )
    assert resp.status_code == 200
    assert resp.json()["phase"] == "hll_encode"


async def test_update_checkpoint(mock_async_session_local, test_token, session_with_checkpoints):
    """PUT /api/session/{id}/checkpoint/{phase} updates checkpoint."""
    sid = session_with_checkpoints.id
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.put(
            f"/api/session/{sid}/checkpoint/corpus-prep",
            json={"status": "pending_review", "artifacts": [{"path": "report.md", "type": "report"}]},
            headers={"Authorization": f"Bearer {test_token}"},
        )
    assert resp.status_code == 200
    assert resp.json()["status"] == "pending_review"


async def test_add_source_chain(mock_async_session_local, test_token, session_with_checkpoints):
    """POST /api/session/{id}/source-chain logs a fetch."""
    sid = session_with_checkpoints.id
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            f"/api/session/{sid}/source-chain",
            json={"tool": "get_text", "reference": "YD 87:3", "category": "text_fetch"},
            headers={"Authorization": f"Bearer {test_token}"},
        )
    assert resp.status_code == 201


async def test_add_note(mock_async_session_local, test_token, session_with_checkpoints):
    """POST /api/session/{id}/notes adds a note."""
    sid = session_with_checkpoints.id
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            f"/api/session/{sid}/notes",
            json={"phase": "corpus-prep", "note": "Shach unclear"},
            headers={"Authorization": f"Bearer {test_token}"},
        )
    assert resp.status_code == 201


async def test_unauthorized_access(mock_async_session_local, session_with_checkpoints):
    """Endpoints require auth token."""
    sid = session_with_checkpoints.id
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(f"/api/session/{sid}/state")
    assert resp.status_code == 401
```

**Step 3: Run tests to verify they fail**

```bash
pytest tests/unit/test_session_state_api.py -v
```

Expected: FAIL - router doesn't exist.

**Step 4: Implement the REST API router**

Create `app/api/session_state.py`:

```python
"""REST API for session state - used by agent hooks/skills."""

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel

from app.db.database import AsyncSessionLocal
from app.services.session_service import SessionService
from app.utils.security import decode_access_token

router = APIRouter(prefix="/api/session/{session_id}", tags=["session-state"])


async def _get_service_and_validate(session_id: str, authorization: str = Header(None)):
    """Validate token and return (service, session) or raise 401/404."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token required")
    token = authorization[7:]
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user_id = payload.get("sub")
    db = AsyncSessionLocal()
    try:
        service = SessionService(db)
        session = await service.get_session(session_id)
        if not session or session.user_id != user_id:
            raise HTTPException(status_code=404, detail="Session not found")
        return service, session, db
    except HTTPException:
        await db.close()
        raise
    except Exception:
        await db.close()
        raise


# --- Pydantic request models ---

class PhaseUpdate(BaseModel):
    phase: str

class StatusUpdate(BaseModel):
    status: str
    error_message: Optional[str] = None

class CheckpointUpdate(BaseModel):
    status: Optional[str] = None
    approved_by: Optional[str] = None
    artifacts: Optional[list] = None
    test_results: Optional[dict] = None
    compile_results: Optional[dict] = None
    metadata: Optional[dict] = None

class SourceChainCreate(BaseModel):
    tool: str
    reference: str
    category: str

class NoteCreate(BaseModel):
    phase: str
    note: str

class ComplexityUpdate(BaseModel):
    score: int
    factors: Optional[dict] = None

class MetricsUpdate(BaseModel):
    rules_count: Optional[int] = None
    base_rules: Optional[int] = None
    world_specific_rules: Optional[int] = None
    machloket_count: Optional[int] = None
    test_count: Optional[int] = None
    worlds: Optional[list] = None

class DependenciesUpdate(BaseModel):
    required: list = []
    optional: list = []

class QuestionsUpdate(BaseModel):
    pending: int
    resolved: int


# --- Endpoints ---

@router.get("/state")
async def get_state(session_id: str, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        state = await service.get_full_state(session_id)
        return state
    finally:
        await db.close()


@router.put("/phase")
async def update_phase(session_id: str, body: PhaseUpdate, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        updated = await service.update_session(session_id, phase=body.phase)
        return {"phase": updated.phase}
    finally:
        await db.close()


@router.put("/status")
async def update_status(session_id: str, body: StatusUpdate, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        kwargs = {"status": body.status}
        if body.error_message is not None:
            kwargs["error_message"] = body.error_message
        updated = await service.update_session(session_id, **kwargs)
        return {"status": updated.status}
    finally:
        await db.close()


@router.get("/checkpoint/{phase}")
async def get_checkpoint(session_id: str, phase: str, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        cp = await service.get_checkpoint(session_id, phase)
        if not cp:
            raise HTTPException(status_code=404, detail=f"Checkpoint {phase} not found")
        return {
            "phase": cp.phase,
            "status": cp.status,
            "approved_by": cp.approved_by,
            "completed_at": cp.completed_at.isoformat() if cp.completed_at else None,
            "artifacts": cp.artifacts or [],
            "test_results": cp.test_results,
            "compile_results": cp.compile_results,
            "metadata": cp.checkpoint_metadata,
        }
    finally:
        await db.close()


@router.put("/checkpoint/{phase}")
async def update_checkpoint(session_id: str, phase: str, body: CheckpointUpdate, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        kwargs = {}
        if body.status is not None:
            kwargs["status"] = body.status
            if body.status in ("approved", "complete"):
                kwargs["completed_at"] = datetime.now(timezone.utc)
        if body.approved_by is not None:
            kwargs["approved_by"] = body.approved_by
        if body.artifacts is not None:
            kwargs["artifacts"] = body.artifacts
        if body.test_results is not None:
            kwargs["test_results"] = body.test_results
        if body.compile_results is not None:
            kwargs["compile_results"] = body.compile_results
        if body.metadata is not None:
            kwargs["checkpoint_metadata"] = body.metadata
        cp = await service.update_checkpoint(session_id, phase, **kwargs)
        if not cp:
            raise HTTPException(status_code=404, detail=f"Checkpoint {phase} not found")
        return {
            "phase": cp.phase,
            "status": cp.status,
            "approved_by": cp.approved_by,
            "completed_at": cp.completed_at.isoformat() if cp.completed_at else None,
            "artifacts": cp.artifacts or [],
            "test_results": cp.test_results,
            "compile_results": cp.compile_results,
        }
    finally:
        await db.close()


@router.post("/source-chain", status_code=201)
async def add_source_entry(session_id: str, body: SourceChainCreate, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        entry = await service.add_source_chain_entry(
            session_id, tool=body.tool, reference=body.reference, category=body.category
        )
        return {"id": entry.id, "tool": entry.tool, "reference": entry.reference}
    finally:
        await db.close()


@router.get("/source-chain")
async def get_source_chain(session_id: str, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        entries = await service.get_source_chain(session_id)
        return [
            {
                "id": e.id,
                "tool": e.tool,
                "reference": e.reference,
                "category": e.category,
                "fetched": e.fetched,
                "timestamp": e.timestamp.isoformat(),
            }
            for e in entries
        ]
    finally:
        await db.close()


@router.post("/notes", status_code=201)
async def add_note(session_id: str, body: NoteCreate, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        note = await service.add_note(session_id, phase=body.phase, note=body.note)
        return {"id": note.id, "phase": note.phase, "note": note.note, "timestamp": note.timestamp.isoformat()}
    finally:
        await db.close()


@router.get("/notes")
async def get_notes(session_id: str, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        notes = await service.get_notes(session_id)
        return [
            {"id": n.id, "phase": n.phase, "note": n.note, "timestamp": n.timestamp.isoformat()}
            for n in notes
        ]
    finally:
        await db.close()


@router.put("/complexity")
async def update_complexity(session_id: str, body: ComplexityUpdate, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        kwargs = {"complexity_score": body.score}
        if body.factors is not None:
            kwargs["complexity_factors"] = body.factors
        updated = await service.update_session(session_id, **kwargs)
        return {"complexity_score": updated.complexity_score, "complexity_factors": updated.complexity_factors}
    finally:
        await db.close()


@router.put("/metrics")
async def update_metrics(session_id: str, body: MetricsUpdate, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        metrics = session.metrics or {}
        for field in ["rules_count", "base_rules", "world_specific_rules", "machloket_count", "test_count", "worlds"]:
            val = getattr(body, field, None)
            if val is not None:
                metrics[field] = val
        updated = await service.update_session(session_id, metrics=metrics)
        return {"metrics": updated.metrics}
    finally:
        await db.close()


@router.put("/dependencies")
async def update_dependencies(session_id: str, body: DependenciesUpdate, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        updated = await service.update_session(
            session_id, dependencies={"required": body.required, "optional": body.optional}
        )
        return {"dependencies": updated.dependencies}
    finally:
        await db.close()


@router.put("/questions")
async def update_questions(session_id: str, body: QuestionsUpdate, authorization: str = Header(None)):
    service, session, db = await _get_service_and_validate(session_id, authorization)
    try:
        updated = await service.update_session(
            session_id, questions_pending=body.pending, questions_resolved=body.resolved
        )
        return {"questions_pending": updated.questions_pending, "questions_resolved": updated.questions_resolved}
    finally:
        await db.close()
```

**Step 5: Mount the router in main.py**

Add to `app/main.py` after the GraphQL router include:

```python
from app.api.session_state import router as session_state_router
app.include_router(session_state_router)
```

**Step 6: Update conftest.py to patch the new router's imports**

Add to the `mock_async_session_local` fixture in `tests/conftest.py`:

```python
with patch("app.api.session_state.AsyncSessionLocal", TestSessionLocal):
```

**Step 7: Run tests**

```bash
pytest tests/unit/test_session_state_api.py -v
```

Expected: All PASS.

**Step 8: Commit**

```bash
git add dashboard/backend/app/api/ dashboard/backend/app/main.py dashboard/backend/tests/
git commit -m "feat(api): add REST session state API for agent hooks"
```

---

### Task 2.2: Token Injection into tmux Sessions

**Files:**
- Modify: `dashboard/backend/app/main.py`

**Step 1: Inject env vars when creating tmux session**

In `session_terminal_websocket` in `app/main.py`, after the `if created:` block, add token injection:

```python
    if created:
        # Inject session env vars for hook/skill API access
        from app.utils.security import create_access_token
        api_token = create_access_token(user.id, user.username)
        terminal_manager._send_tmux_keys(terminal_id, f"export MISTABER_SESSION_ID={session.id}")
        terminal_manager._send_tmux_keys(terminal_id, f"export MISTABER_API_TOKEN={api_token}")
        terminal_manager._send_tmux_keys(terminal_id, "export MISTABER_API_BASE=http://localhost:8001")
        terminal_manager._send_tmux_keys(terminal_id, "clear")

        # Start Claude CLI
        if claude_session_id:
            cmd = f"claude --dangerously-skip-permissions --resume {claude_session_id}"
        else:
            cmd = "claude --dangerously-skip-permissions"
        terminal_manager._send_tmux_keys(terminal_id, cmd)
```

**Step 2: Commit**

```bash
git add dashboard/backend/app/main.py
git commit -m "feat: inject session API credentials into tmux env"
```

---

## Phase 3: Agent Hook Migration

### Task 3.1: Create Shared Client Library

**Files:**
- Create: `marketplace/plugins/mistaber-skills/lib/mistaber_client.py`

**Step 1: Write the client library**

```python
"""Client for Mistaber session state API.

Used by hooks and skill scripts to read/write session state from the database
via the dashboard backend REST API.

Environment variables (injected into tmux session by backend):
- MISTABER_SESSION_ID: The current session UUID
- MISTABER_API_TOKEN: JWT token for authentication
- MISTABER_API_BASE: Backend URL (default: http://localhost:8001)
"""

import os
from typing import Optional

try:
    import requests
except ImportError:
    import urllib.request
    import urllib.error
    import json as _json
    requests = None


API_BASE = os.environ.get("MISTABER_API_BASE", "http://localhost:8001")


def _session_id() -> Optional[str]:
    return os.environ.get("MISTABER_SESSION_ID")


def _headers() -> dict:
    token = os.environ.get("MISTABER_API_TOKEN")
    h = {"Content-Type": "application/json"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def _get(path: str) -> Optional[dict]:
    """GET request to API."""
    sid = _session_id()
    if not sid:
        return None
    url = f"{API_BASE}/api/session/{sid}{path}"
    try:
        if requests:
            r = requests.get(url, headers=_headers(), timeout=5)
            return r.json() if r.status_code == 200 else None
        else:
            req = urllib.request.Request(url, headers=_headers())
            with urllib.request.urlopen(req, timeout=5) as resp:
                return _json.loads(resp.read()) if resp.status == 200 else None
    except Exception:
        return None


def _put(path: str, data: dict) -> Optional[dict]:
    """PUT request to API."""
    sid = _session_id()
    if not sid:
        return None
    url = f"{API_BASE}/api/session/{sid}{path}"
    try:
        if requests:
            r = requests.put(url, json=data, headers=_headers(), timeout=5)
            return r.json() if r.status_code == 200 else None
        else:
            body = _json.dumps(data).encode()
            req = urllib.request.Request(url, data=body, headers=_headers(), method="PUT")
            with urllib.request.urlopen(req, timeout=5) as resp:
                return _json.loads(resp.read()) if resp.status == 200 else None
    except Exception:
        return None


def _post(path: str, data: dict) -> Optional[dict]:
    """POST request to API."""
    sid = _session_id()
    if not sid:
        return None
    url = f"{API_BASE}/api/session/{sid}{path}"
    try:
        if requests:
            r = requests.post(url, json=data, headers=_headers(), timeout=5)
            return r.json() if r.status_code in (200, 201) else None
        else:
            body = _json.dumps(data).encode()
            req = urllib.request.Request(url, data=body, headers=_headers(), method="POST")
            with urllib.request.urlopen(req, timeout=5) as resp:
                return _json.loads(resp.read()) if resp.status in (200, 201) else None
    except Exception:
        return None


# --- Public API ---

def get_state() -> Optional[dict]:
    """Get full session state (replaces reading .mistaber-session.yaml)."""
    return _get("/state")


def get_checkpoint(phase: str) -> Optional[dict]:
    """Get checkpoint for a specific phase."""
    return _get(f"/checkpoint/{phase}")


def update_checkpoint(phase: str, **kwargs) -> bool:
    """Update checkpoint fields (status, artifacts, test_results, etc.)."""
    return _put(f"/checkpoint/{phase}", kwargs) is not None


def update_phase(phase: str) -> bool:
    """Set current phase."""
    return _put("/phase", {"phase": phase}) is not None


def log_source_fetch(tool: str, reference: str, category: str) -> bool:
    """Log a Sefaria source fetch."""
    return _post("/source-chain", {"tool": tool, "reference": reference, "category": category}) is not None


def add_note(phase: str, note: str) -> bool:
    """Add a session note."""
    return _post("/notes", {"phase": phase, "note": note}) is not None


def update_complexity(score: int, factors: dict = None) -> bool:
    """Update complexity score and factors."""
    data = {"score": score}
    if factors:
        data["factors"] = factors
    return _put("/complexity", data) is not None


def update_metrics(**kwargs) -> bool:
    """Update encoding metrics."""
    return _put("/metrics", kwargs) is not None


def update_dependencies(required: list = None, optional: list = None) -> bool:
    """Update dependencies."""
    return _put("/dependencies", {"required": required or [], "optional": optional or []}) is not None


def update_questions(pending: int, resolved: int) -> bool:
    """Update question counts."""
    return _put("/questions", {"pending": pending, "resolved": resolved}) is not None


def is_connected() -> bool:
    """Check if we have session ID and can reach API."""
    return get_state() is not None
```

**Step 2: Commit**

```bash
git add marketplace/plugins/mistaber-skills/lib/mistaber_client.py
git commit -m "feat(plugin): add mistaber_client.py API client for hooks/skills"
```

---

### Task 3.2: Migrate session-init Hook

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/session-init.py`

**Step 1: Rewrite session-init to use API**

Replace the `load_session_state()` function and update `main()`:

```python
#!/usr/bin/env python3
"""Session Initialization Hook - loads workflow state from dashboard API."""

import json
import sys
import os

# Add lib directory to path for mistaber_client
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

try:
    import mistaber_client
except ImportError:
    mistaber_client = None


def load_session_state() -> dict | None:
    """Load session state from dashboard API."""
    if mistaber_client is None:
        return None
    return mistaber_client.get_state()


def format_checkpoint_status(checkpoints: dict) -> str:
    """Format checkpoint status for display."""
    lines = []
    checkpoint_order = ["corpus-prep", "hll-encode", "validate", "review"]
    for checkpoint in checkpoint_order:
        data = checkpoints.get(checkpoint, {})
        status = data.get("status", "not_started")
        if status == "approved":
            icon = "✅"
        elif status == "pending_review":
            icon = "⏳"
        elif status in ("in_progress",):
            icon = "🔄"
        else:
            icon = "◻️"
        lines.append(f"  {icon} {checkpoint}: {status}")
    return "\n".join(lines)


def main():
    """Main hook execution."""
    session = load_session_state()
    output = {"continue": True, "message": ""}
    messages = []

    if session is None:
        messages.append(
            "📋 **Mistaber Encoding Plugin Active**\n"
            "No active encoding session found.\n"
            'To start encoding: "Prepare corpus for YD {siman}:{seif}"'
        )
    else:
        current_phase = session.get("current_phase", "unknown")
        target_seif = session.get("target_seif", "unknown")
        checkpoints = session.get("checkpoints", {})

        messages.append(
            f"📋 **Resuming Encoding Session**\n"
            f"Target: {target_seif}\n"
            f"Current Phase: {current_phase}\n\n"
            f"**Checkpoint Status:**\n"
            f"{format_checkpoint_status(checkpoints)}"
        )

        for checkpoint, data in checkpoints.items():
            if data.get("status") == "pending_review":
                messages.append(
                    f"\n⏳ **Action Required:** {checkpoint} checkpoint awaiting review"
                )
                break

    messages.append(
        "\n**Workflow Rules:**\n"
        "• Cannot write .lp files until corpus-prep approved\n"
        "• Cannot commit until review approved\n"
        "• All rules require @makor attribution"
    )

    output["message"] = "\n".join(messages)
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

**Step 2: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/scripts/session-init.py
git commit -m "refactor(hook): migrate session-init from YAML to API"
```

---

### Task 3.3: Migrate Remaining Hooks

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/phase-gate.py`
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/sefaria-logger.py`
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/validation-handler.py`
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/checkpoint-enforcement.py`
- Modify: `marketplace/plugins/mistaber-skills/hooks/scripts/git-commit-guard.py`

For each hook, the pattern is the same:
1. Add `sys.path.insert(0, ...)` for the lib directory
2. Import `mistaber_client`
3. Replace `yaml.safe_load(open(".mistaber-session.yaml"))` with `mistaber_client.get_state()`
4. Replace `yaml.dump(session, open(...))` with `mistaber_client.update_checkpoint(...)` or similar API call

**Key changes per hook:**

**phase-gate.py:**
```python
# OLD: session = yaml.safe_load(open(".mistaber-session.yaml"))
# NEW:
cp = mistaber_client.get_checkpoint("corpus-prep")
if cp and cp["status"] != "approved":
    # block .lp file writes
```

**sefaria-logger.py:**
```python
# OLD: append to .mistaber-artifacts/source-chain-log.yaml
# NEW:
mistaber_client.log_source_fetch(tool=tool_name, reference=ref, category=category)
```

**validation-handler.py:**
```python
# OLD: session["checkpoints"]["validate"]["test_results"] = {...}; yaml.dump(...)
# NEW:
mistaber_client.update_checkpoint("validate", test_results={"passed": N, "failed": M}, status="tests_passed")
```

**checkpoint-enforcement.py:**
```python
# OLD: session["last_activity"] = now; yaml.dump(...)
# NEW:
state = mistaber_client.get_state()
# Display checkpoint reminders
# last_activity is updated server-side via session.update_session()
```

**git-commit-guard.py:**
```python
# OLD: session = yaml.safe_load(...); check checkpoints.review.status
# NEW:
cp = mistaber_client.get_checkpoint("review")
if not cp or cp["status"] != "approved":
    # block git commit
```

**Step: Commit after all hooks migrated**

```bash
git add marketplace/plugins/mistaber-skills/hooks/scripts/
git commit -m "refactor(hooks): migrate all hooks from YAML to API client"
```

---

### Task 3.4: Update Skill SKILL.md Files

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/skills/corpus-prep/SKILL.md`
- Modify: `marketplace/plugins/mistaber-skills/skills/hll-encode/SKILL.md`
- Modify: `marketplace/plugins/mistaber-skills/skills/validate/SKILL.md`
- Modify: `marketplace/plugins/mistaber-skills/skills/review/SKILL.md`
- Modify: `marketplace/plugins/mistaber-skills/skills/commit/SKILL.md`

For each skill, replace all references to `.mistaber-session.yaml` with instructions to use the API client. The skills are prompt-based, so these are documentation changes. For each skill:

1. Replace "Read `.mistaber-session.yaml`" with "Call the session state API via `mistaber_client.get_state()`"
2. Replace "Update `.mistaber-session.yaml`" with "Call `mistaber_client.update_checkpoint(phase, status=..., artifacts=[...])`"
3. Replace "Update `current_phase` in YAML" with "Call `mistaber_client.update_phase(phase)`"
4. Add reference to environment variables: `MISTABER_SESSION_ID`, `MISTABER_API_TOKEN`, `MISTABER_API_BASE`

**Commit:**

```bash
git add marketplace/plugins/mistaber-skills/skills/
git commit -m "docs(skills): update SKILL.md files to reference API instead of YAML"
```

---

## Phase 4: GraphQL & Frontend Extensions

### Task 4.1: Extend GraphQL Types

**Files:**
- Modify: `dashboard/backend/app/graphql/types/session.py`

**Step 1: Add new GraphQL types and extend Session**

```python
@strawberry.enum
class CheckpointStatus(Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    TESTS_FAILED = "tests_failed"
    COMPILE_FAILED = "compile_failed"
    TESTS_PASSED = "tests_passed"
    COMPLETE = "complete"


@strawberry.type
class CheckpointDetail:
    """Detailed checkpoint from the database."""
    id: str
    phase: str
    status: CheckpointStatus
    approved_by: Optional[str] = None
    completed_at: Optional[datetime] = None
    artifacts: strawberry.scalars.JSON = strawberry.field(default_factory=list)
    test_results: Optional[strawberry.scalars.JSON] = None
    compile_results: Optional[strawberry.scalars.JSON] = None
    metadata: Optional[strawberry.scalars.JSON] = None


@strawberry.type
class SourceChainEntryType:
    """A Sefaria fetch log entry."""
    id: str
    tool: str
    reference: str
    category: str
    fetched: bool
    timestamp: datetime


@strawberry.type
class SessionNoteType:
    """A timestamped agent note."""
    id: str
    phase: str
    note: str
    timestamp: datetime
```

Add new fields to the existing `Session` type:

```python
@strawberry.type
class Session:
    # ... existing fields ...

    # New workflow fields
    target_seif: Optional[str] = None
    complexity_score: int = 0
    complexity_factors: Optional[strawberry.scalars.JSON] = None
    questions_pending: int = 0
    questions_resolved: int = 0
    dependencies_data: Optional[strawberry.scalars.JSON] = None
    metrics: Optional[strawberry.scalars.JSON] = None
    started: Optional[datetime] = None
    last_activity: Optional[datetime] = None

    # New relationship fields
    checkpoint_details: List[CheckpointDetail] = strawberry.field(default_factory=list)
    source_chain: List[SourceChainEntryType] = strawberry.field(default_factory=list)
    notes: List[SessionNoteType] = strawberry.field(default_factory=list)
```

**Step 2: Commit**

```bash
git add dashboard/backend/app/graphql/types/session.py
git commit -m "feat(graphql): extend Session type with workflow state fields"
```

---

### Task 4.2: Update Session Resolver

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/session.py`

**Step 1: Update `_session_model_to_type` to include new data**

```python
async def _session_model_to_type_full(model: SessionModel, db: AsyncSession) -> Session:
    """Convert SQLAlchemy Session model to GraphQL Session type with full state."""
    from app.graphql.types.session import SessionStatus, CheckpointDetail, CheckpointStatus, SourceChainEntryType, SessionNoteType

    # ... existing phase/status parsing ...

    service = SessionService(db)

    # Load checkpoint details from DB
    db_checkpoints = await service.get_checkpoints(model.id)
    checkpoint_details = []
    for cp in db_checkpoints:
        try:
            cp_status = CheckpointStatus(cp.status)
        except ValueError:
            cp_status = CheckpointStatus.NOT_STARTED
        checkpoint_details.append(CheckpointDetail(
            id=cp.id,
            phase=cp.phase,
            status=cp_status,
            approved_by=cp.approved_by,
            completed_at=cp.completed_at,
            artifacts=cp.artifacts or [],
            test_results=cp.test_results,
            compile_results=cp.compile_results,
            metadata=cp.checkpoint_metadata,
        ))

    # Load source chain
    db_chain = await service.get_source_chain(model.id)
    source_chain = [
        SourceChainEntryType(
            id=e.id, tool=e.tool, reference=e.reference,
            category=e.category, fetched=e.fetched, timestamp=e.timestamp,
        )
        for e in db_chain
    ]

    # Load notes
    db_notes = await service.get_notes(model.id)
    notes = [
        SessionNoteType(id=n.id, phase=n.phase, note=n.note, timestamp=n.timestamp)
        for n in db_notes
    ]

    # Build legacy checkpoints for backward compat
    checkpoints = []
    phase_index = PHASE_ORDER.index(phase) if phase in PHASE_ORDER else 0
    for i, p in enumerate(PHASE_ORDER):
        completed = i < phase_index
        completed_at = model.created_at if completed else None
        checkpoints.append(Checkpoint(phase=p, completed=completed, completed_at=completed_at))

    return Session(
        id=model.id,
        name=model.name,
        seif=model.seif,
        phase=phase,
        status=status,
        checkpoints=checkpoints,
        artifacts=[],
        created_at=model.created_at,
        branch_name=model.branch_name,
        worktree_path=model.worktree_path,
        terminal_id=f"session-{model.id}" if model.terminal_pid else None,
        terminal_active=model.terminal_pid is not None,
        agent_pid=model.terminal_pid,
        agent_active=model.terminal_pid is not None,
        error_message=model.error_message,
        # New fields
        target_seif=model.target_seif,
        complexity_score=model.complexity_score,
        complexity_factors=model.complexity_factors,
        questions_pending=model.questions_pending,
        questions_resolved=model.questions_resolved,
        dependencies_data=model.dependencies,
        metrics=model.metrics,
        started=model.started,
        last_activity=model.last_activity,
        checkpoint_details=checkpoint_details,
        source_chain=source_chain,
        notes=notes,
    )
```

Update the resolver functions (`get_sessions`, `get_session`, etc.) to use the new function. They need to pass the `db` session to the converter.

**Step 2: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/session.py
git commit -m "feat(resolver): include full workflow state in session queries"
```

---

### Task 4.3: Update Frontend GraphQL Types and Queries

**Files:**
- Modify: `dashboard/frontend/src/lib/graphql-operations.ts`

**Step 1: Add new TypeScript interfaces**

```typescript
export type CheckpointStatus =
  | 'NOT_STARTED' | 'IN_PROGRESS' | 'PENDING_REVIEW' | 'APPROVED'
  | 'TESTS_FAILED' | 'COMPILE_FAILED' | 'TESTS_PASSED' | 'COMPLETE'

export interface CheckpointDetail {
  id: string
  phase: string
  status: CheckpointStatus
  approvedBy: string | null
  completedAt: string | null
  artifacts: Array<{ path: string; type: string }>
  testResults: Record<string, number> | null
  compileResults: Record<string, unknown> | null
  metadata: Record<string, unknown> | null
}

export interface SourceChainEntry {
  id: string
  tool: string
  reference: string
  category: string
  fetched: boolean
  timestamp: string
}

export interface SessionNote {
  id: string
  phase: string
  note: string
  timestamp: string
}
```

Add new fields to `GqlSession`:
```typescript
export interface GqlSession {
  // ... existing fields ...
  targetSeif: string | null
  complexityScore: number
  complexityFactors: Record<string, number> | null
  questionsPending: number
  questionsResolved: number
  dependenciesData: { required: string[]; optional: string[] } | null
  metrics: Record<string, unknown> | null
  started: string | null
  lastActivity: string | null
  checkpointDetails: CheckpointDetail[]
  sourceChain: SourceChainEntry[]
  notes: SessionNote[]
}
```

**Step 2: Update SESSIONS_QUERY, SESSION_QUERY, etc.**

Add new fields to the GraphQL query strings:

```graphql
  targetSeif
  complexityScore
  complexityFactors
  questionsPending
  questionsResolved
  dependenciesData
  metrics
  started
  lastActivity
  checkpointDetails {
    id
    phase
    status
    approvedBy
    completedAt
    artifacts
    testResults
    compileResults
    metadata
  }
  sourceChain {
    id
    tool
    reference
    category
    fetched
    timestamp
  }
  notes {
    id
    phase
    note
    timestamp
  }
```

**Step 3: Commit**

```bash
git add dashboard/frontend/src/lib/graphql-operations.ts
git commit -m "feat(frontend): add workflow state types and query fields"
```

---

### Task 4.4: Update SessionDetailView to Show Rich Data

**Files:**
- Modify: `dashboard/frontend/src/components/EditorViews/SessionDetailView.tsx`

**Step 1: Update the component to use `checkpointDetails` instead of `checkpoints`**

Replace the checkpoint mapping to use the new `CheckpointDetail` data:
- Show real statuses (approved/pending_review/not_started) instead of inferring from phase index
- Display artifact lists per phase
- Show test results (passed/failed counts) for validate phase
- Show complexity score
- Populate source chain section
- Populate notes section

This is a frontend-only change. The data is already available via the updated GraphQL query from Task 4.3.

**Step 2: Commit**

```bash
git add dashboard/frontend/src/components/EditorViews/SessionDetailView.tsx
git commit -m "feat(frontend): display rich workflow data in SessionDetailView"
```

---

## Phase 5: Cleanup

### Task 5.1: Remove YAML Template and References

**Files:**
- Delete: `marketplace/plugins/mistaber-skills/templates/session-state.yaml`
- Modify: `marketplace/plugins/mistaber-skills/README.md` (remove YAML references)

**Step 1: Remove the YAML template**

```bash
git rm marketplace/plugins/mistaber-skills/templates/session-state.yaml
```

**Step 2: Update README**

Replace references to `.mistaber-session.yaml` with references to the database API.

**Step 3: Commit**

```bash
git add marketplace/plugins/mistaber-skills/
git commit -m "refactor(plugin): remove YAML session template, update docs for DB-backed state"
```

---

### Task 5.2: Update archive-session.py for DB-backed State

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/skills/commit/scripts/archive-session.py`

**Step 1: Update to read state from API instead of YAML file**

Replace:
```python
session = yaml.safe_load(open(".mistaber-session.yaml"))
```
With:
```python
import mistaber_client
session = mistaber_client.get_state()
```

Also remove the line that copies `.mistaber-session.yaml` to the archive directory (the state is in the database now).

**Step 2: Commit**

```bash
git add marketplace/plugins/mistaber-skills/skills/commit/scripts/archive-session.py
git commit -m "refactor(archive): read session state from API instead of YAML"
```

---

## Summary

| Phase | Tasks | What Changes |
|-------|-------|-------------|
| 1 | 1.1-1.3 | DB models, migration, service methods |
| 2 | 2.1-2.2 | REST API router, token injection |
| 3 | 3.1-3.4 | Client library, all 7 hooks, 5 skill docs |
| 4 | 4.1-4.4 | GraphQL types, resolvers, frontend queries, SessionDetailView |
| 5 | 5.1-5.2 | Remove YAML, update archive script |
