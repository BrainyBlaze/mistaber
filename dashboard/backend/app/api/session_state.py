# dashboard/backend/app/api/session_state.py
"""REST API router exposing session workflow state for agent hooks/skills."""

import json
import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel

from app.db.database import AsyncSessionLocal
from app.middleware.idempotency import cache as _idem_cache
from app.services.session_service import SessionService

logger = logging.getLogger(__name__)

# Valid checkpoint status transitions
VALID_TRANSITIONS: dict[str, set[str]] = {
    "not_started": {"in_progress"},
    "in_progress": {"pending_review", "tests_failed", "compile_failed", "tests_passed"},
    "pending_review": {"approved", "in_progress"},
    "tests_failed": {"in_progress"},
    "compile_failed": {"in_progress"},
    "tests_passed": {"pending_review", "in_progress"},
    "approved": set(),
}

router = APIRouter(tags=["session-state"])


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------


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
    category: Optional[str] = None


class NoteCreate(BaseModel):
    phase: str
    note: str


class ComplexityUpdate(BaseModel):
    score: int
    factors: Optional[dict] = None


class DependenciesUpdate(BaseModel):
    required: List[str] = []
    optional: List[str] = []


class QuestionsUpdate(BaseModel):
    pending: int
    resolved: int


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.get("/{session_id}/state")
async def get_state(session_id: str):
    """Return full session state dict."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        state = await service.get_full_state(session_id)
        if state is None:
            raise HTTPException(status_code=404, detail="Session not found")
        return state


@router.put("/{session_id}/phase")
async def update_phase(session_id: str, body: PhaseUpdate):
    """Update session phase."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        await service.update_session(session_id, phase=body.phase)
        return {"phase": body.phase}


@router.put("/{session_id}/status")
async def update_status(session_id: str, body: StatusUpdate):
    """Update session status."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        kwargs = {"status": body.status}
        if body.error_message is not None:
            kwargs["error_message"] = body.error_message
        await service.update_session(session_id, **kwargs)
        return {"status": body.status}


@router.get("/{session_id}/checkpoint/{phase}")
async def get_checkpoint(session_id: str, phase: str):
    """Get a single checkpoint by phase."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        cp = await service.get_checkpoint(session_id, phase)
        if cp is None:
            raise HTTPException(status_code=404, detail=f"Checkpoint '{phase}' not found")
        return {
            "phase": cp.phase,
            "status": cp.status,
            "approved_by": cp.approved_by,
            "completed_at": cp.completed_at.isoformat() if cp.completed_at else None,
            "artifacts": cp.artifacts,
            "test_results": cp.test_results,
            "compile_results": cp.compile_results,
            "checkpoint_metadata": cp.checkpoint_metadata,
        }


@router.put("/{session_id}/checkpoint/{phase}")
async def update_checkpoint(session_id: str, phase: str, body: CheckpointUpdate):
    """Update a checkpoint."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)

        # Validate status transition before building kwargs
        if body.status is not None:
            cp_current = await service.get_checkpoint(session_id, phase)
            current_status = cp_current.status if cp_current else "not_started"
            allowed = VALID_TRANSITIONS.get(current_status, set())
            if body.status not in allowed:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid transition: {current_status} -> {body.status}. "
                    f"Allowed: {allowed or 'none (terminal state)'}",
                )

        kwargs: dict[str, object] = {}
        if body.status is not None:
            kwargs["status"] = body.status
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
        if cp is None:
            raise HTTPException(status_code=404, detail=f"Checkpoint '{phase}' not found")
        return {
            "phase": cp.phase,
            "status": cp.status,
            "approved_by": cp.approved_by,
            "completed_at": cp.completed_at.isoformat() if cp.completed_at else None,
            "artifacts": cp.artifacts,
            "test_results": cp.test_results,
            "compile_results": cp.compile_results,
            "checkpoint_metadata": cp.checkpoint_metadata,
        }


@router.post("/{session_id}/source-chain", status_code=201)
async def create_source_chain_entry(session_id: str, body: SourceChainCreate, request: Request):
    """Add a source chain entry."""
    # Idempotency check — only applies when the caller supplies the header.
    idem_key = request.headers.get("Idempotency-Key")
    if idem_key is not None:
        cached = _idem_cache.get((session_id, idem_key))
        if cached is not None:
            status_code, body_bytes = cached
            return Response(
                content=body_bytes, status_code=status_code, media_type="application/json"
            )

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        entry = await service.add_source_chain_entry(
            session_id,
            tool=body.tool,
            reference=body.reference,
            category=body.category,
        )
        result = {
            "id": entry.id,
            "tool": entry.tool,
            "reference": entry.reference,
            "category": entry.category,
            "fetched": entry.fetched,
            "timestamp": entry.timestamp.isoformat() if entry.timestamp else None,
        }
        if idem_key is not None:
            _idem_cache.set((session_id, idem_key), (201, json.dumps(result).encode()))
        return result


@router.get("/{session_id}/source-chain")
async def get_source_chain(session_id: str):
    """Get all source chain entries."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        entries = await service.get_source_chain(session_id)
        return [
            {
                "id": e.id,
                "tool": e.tool,
                "reference": e.reference,
                "category": e.category,
                "fetched": e.fetched,
                "timestamp": e.timestamp.isoformat() if e.timestamp else None,
            }
            for e in entries
        ]


@router.post("/{session_id}/notes", status_code=201)
async def create_note(session_id: str, body: NoteCreate, request: Request):
    """Add a note to the session."""
    # Idempotency check — only applies when the caller supplies the header.
    idem_key = request.headers.get("Idempotency-Key")
    if idem_key is not None:
        cached = _idem_cache.get((session_id, idem_key))
        if cached is not None:
            status_code, body_bytes = cached
            return Response(
                content=body_bytes, status_code=status_code, media_type="application/json"
            )

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        note = await service.add_note(session_id, phase=body.phase, note=body.note)
        result = {
            "id": note.id,
            "phase": note.phase,
            "note": note.note,
            "timestamp": note.timestamp.isoformat() if note.timestamp else None,
        }
        if idem_key is not None:
            _idem_cache.set((session_id, idem_key), (201, json.dumps(result).encode()))
        return result


@router.get("/{session_id}/notes")
async def get_notes(session_id: str):
    """Get all notes for a session."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        notes = await service.get_notes(session_id)
        return [
            {
                "id": n.id,
                "phase": n.phase,
                "note": n.note,
                "timestamp": n.timestamp.isoformat() if n.timestamp else None,
            }
            for n in notes
        ]


@router.put("/{session_id}/complexity")
async def update_complexity(session_id: str, body: ComplexityUpdate):
    """Update complexity score and factors."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        kwargs: dict[str, object] = {"complexity_score": body.score}
        if body.factors is not None:
            kwargs["complexity_factors"] = body.factors
        await service.update_session(session_id, **kwargs)
        return {"score": body.score, "factors": body.factors}


@router.put("/{session_id}/metrics")
async def update_metrics(session_id: str, request: Request):
    """Merge incoming fields with existing metrics dict (partial update)."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        session = await service.get_session(session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found")

        incoming = await request.json()
        existing = session.metrics or {}
        merged = {**existing, **incoming}
        await service.update_session(session_id, metrics=merged)
        return merged


@router.put("/{session_id}/dependencies")
async def update_dependencies(session_id: str, body: DependenciesUpdate):
    """Update session dependencies."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        deps = {"required": body.required, "optional": body.optional}
        await service.update_session(session_id, dependencies=deps)
        return deps


@router.put("/{session_id}/questions")
async def update_questions(session_id: str, body: QuestionsUpdate):
    """Update question counts."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        await service.update_session(
            session_id,
            questions_pending=body.pending,
            questions_resolved=body.resolved,
        )
        return {"pending": body.pending, "resolved": body.resolved}
