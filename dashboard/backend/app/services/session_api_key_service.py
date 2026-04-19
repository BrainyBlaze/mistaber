"""Per-session API key service — mint, revoke, lookup."""

from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import SessionApiKey


async def mint(
    db: AsyncSession,
    session_id: str,  # matches sessions.id (String(36))
    ttl: Optional[timedelta] = None,
) -> tuple[str, SessionApiKey]:
    """Mint a new API key for the given session.

    Returns (plaintext, row). Plaintext is never stored; only its SHA-256 hash.
    """
    plaintext = secrets.token_urlsafe(32)
    key_hash = hashlib.sha256(plaintext.encode()).hexdigest()
    expires_at = datetime.now(timezone.utc) + ttl if ttl else None
    row = SessionApiKey(
        session_id=session_id,
        key_hash=key_hash,
        expires_at=expires_at,
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return plaintext, row
