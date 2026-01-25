"""Session and checklist API routes.

Provides REST endpoints for:
- Session creation and management
- Checklist sign-off tracking
- Approval/rejection workflow
"""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException

from dashboard.api.models import (
    Session,
    ChecklistItem,
    SessionCreateRequest,
    ChecklistUpdateRequest,
)
from dashboard.api.services.session_service import SessionService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["sessions"])

# Session service singleton
_session_service: Optional[SessionService] = None


def get_session_service() -> SessionService:
    """Get or create session service."""
    global _session_service
    if _session_service is None:
        _session_service = SessionService()
    return _session_service


# =============================================================================
# Session Endpoints
# =============================================================================


@router.post("/session", response_model=Session)
async def create_session(request: SessionCreateRequest) -> Session:
    """Create a new validation session.

    Creates a session with the default checklist structure.

    Args:
        request: Session creation request with reference
    """
    try:
        service = get_session_service()
        session = service.create_session(request.reference)
        return Session(**session)
    except Exception as e:
        logger.exception(f"Failed to create session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session", response_model=list[Session])
async def list_sessions(reference: Optional[str] = None) -> list[Session]:
    """List all sessions.

    Args:
        reference: Optional reference filter
    """
    try:
        service = get_session_service()
        sessions = service.list_sessions(reference)
        return [Session(**s) for s in sessions]
    except Exception as e:
        logger.exception(f"Failed to list sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}", response_model=Session)
async def get_session(session_id: str) -> Session:
    """Get session by ID.

    Args:
        session_id: Session identifier
    """
    service = get_session_service()
    session = service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    return Session(**session)


@router.get("/session/{session_id}/progress")
async def get_session_progress(session_id: str):
    """Get session progress statistics.

    Returns overall progress percentage and breakdown by category.

    Args:
        session_id: Session identifier
    """
    service = get_session_service()
    progress = service.get_progress(session_id)
    if not progress:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    return progress


@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a session.

    Args:
        session_id: Session identifier
    """
    service = get_session_service()
    deleted = service.delete_session(session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    return {"deleted": True, "session_id": session_id}


# =============================================================================
# Checklist Endpoints
# =============================================================================


@router.put("/session/{session_id}/checklist/{item_id}", response_model=Session)
async def update_checklist_item(
    session_id: str,
    item_id: str,
    request: ChecklistUpdateRequest,
) -> Session:
    """Update a checklist item.

    Signs off or un-signs a checklist item, optionally with evidence.

    Args:
        session_id: Session identifier
        item_id: Checklist item ID (e.g., 'H1')
        request: Update request with signed flag and optional evidence
    """
    service = get_session_service()
    session = service.update_checklist_item(
        session_id, item_id, request.signed, request.evidence
    )
    if not session:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    return Session(**session)


# =============================================================================
# Approval Endpoints
# =============================================================================


@router.post("/session/{session_id}/approve", response_model=Session)
async def approve_session(session_id: str, notes: Optional[str] = None) -> Session:
    """Approve a session.

    Requires all checklist items to be signed off.

    Args:
        session_id: Session identifier
        notes: Optional approval notes
    """
    try:
        service = get_session_service()
        session = service.approve_session(session_id, notes)
        if not session:
            raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
        return Session(**session)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Failed to approve session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/session/{session_id}/reject", response_model=Session)
async def reject_session(session_id: str, notes: Optional[str] = None) -> Session:
    """Reject a session.

    Args:
        session_id: Session identifier
        notes: Optional rejection notes
    """
    try:
        service = get_session_service()
        session = service.reject_session(session_id, notes)
        if not session:
            raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
        return Session(**session)
    except Exception as e:
        logger.exception(f"Failed to reject session: {e}")
        raise HTTPException(status_code=500, detail=str(e))
