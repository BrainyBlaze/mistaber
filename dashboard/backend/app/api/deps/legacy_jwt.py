"""Legacy JWT dependency — mirrors today's inline auth code in session_state.py.

Removed in PR #4 when the /api/session/* mount is deleted.
"""

from __future__ import annotations

from fastapi import HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import AsyncSessionLocal
from app.services.session_service import SessionService
from app.utils.security import decode_access_token


def _extract_token(request: Request) -> str:
    """Extract bearer token from Authorization header. Raises 401 on failure."""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    return auth[7:]


def _get_user_id(token: str) -> str:
    """Decode token and return user_id. Raises 401 on failure."""
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Token missing subject")
    return str(user_id)


async def legacy_require_jwt(
    session_id: str,
    request: Request,
    db: AsyncSession | None = None,
) -> dict:
    """Validate JWT and session ownership; return {session_id, user_id}."""
    token = _extract_token(request)
    user_id = _get_user_id(token)

    owned_by = db or AsyncSessionLocal()
    close_after = db is None
    try:
        service = SessionService(owned_by)
        session = await service.get_session(session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found")
        if str(session.user_id) != user_id:
            raise HTTPException(status_code=403, detail="Not your session")
    finally:
        if close_after:
            await owned_by.close()

    return {"session_id": session_id, "user_id": user_id}
