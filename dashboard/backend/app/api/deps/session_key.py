"""Per-session API-key dependency for the /api/v1/session/* tree."""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass
from datetime import datetime, timezone

from fastapi import BackgroundTasks, Depends, HTTPException, Request
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import AsyncSessionLocal, get_db
from app.db.models import SessionApiKey
from app.services import session_api_key_service

logger = logging.getLogger(__name__)


@dataclass
class SessionPrincipal:
    session_id: str   # matches sessions.id (String(36))
    key_id: int


async def require_session_key(
    session_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    background: BackgroundTasks = None,  # type: ignore[assignment]
) -> SessionPrincipal:
    plaintext = request.headers.get("X-API-Key") if request is not None else None
    if not plaintext:
        raise HTTPException(status_code=401, detail="missing X-API-Key")

    key_hash = hashlib.sha256(plaintext.encode()).hexdigest()
    row = await session_api_key_service.get_by_hash(db, key_hash=key_hash)
    if row is None or row.revoked_at is not None:
        raise HTTPException(status_code=401, detail="invalid or revoked key")
    if row.expires_at and row.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="key expired")
    if row.session_id != session_id:
        raise HTTPException(status_code=403, detail="key not for this session")

    if background is not None:
        background.add_task(_touch_last_used, row.id)

    principal = SessionPrincipal(session_id=row.session_id, key_id=row.id)
    request.state.session_principal = principal
    return principal


async def _touch_last_used(key_id: int) -> None:
    """Background helper — best-effort update of last_used_at.

    Opens its own session because the request-scoped one is closed by the
    time BackgroundTasks runs. Failures are swallowed (telemetry only);
    the request has already succeeded.
    """
    try:
        async with AsyncSessionLocal() as s:
            await s.execute(
                update(SessionApiKey)
                .where(SessionApiKey.id == key_id)
                .values(last_used_at=datetime.now(timezone.utc))
            )
            await s.commit()
    except Exception:  # noqa: BLE001 — best-effort telemetry
        logger.warning("failed to touch last_used_at for key %s", key_id, exc_info=True)
