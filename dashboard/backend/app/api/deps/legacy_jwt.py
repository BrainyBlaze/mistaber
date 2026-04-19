"""Legacy JWT dependency — mirrors today's inline auth code in session_state.py.

Currently **not wired** to any mount. The legacy /api/session/* mount
continues to rely on the inline _extract_token / _get_user_id /
_verify_ownership calls inside each handler (which run only when
`request.state.session_principal` is absent, i.e. on non-v1 requests).
Wiring this dep in addition would cause double-auth on every legacy
request for no benefit.

Reserved as a future refactor target: when the inline helpers are
removed from handlers, this dep takes over. Task 4.1 will delete both
this module and the legacy mount together.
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
        if session is None or str(session.user_id) != user_id:
            raise HTTPException(status_code=404, detail="Session not found")
    finally:
        if close_after:
            await owned_by.close()

    return {"session_id": session_id, "user_id": user_id}
