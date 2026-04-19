"""Per-session API key service — mint, revoke, lookup."""

from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select, update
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


async def revoke(db: AsyncSession, key_id: int) -> None:
    """Mark the key revoked by setting revoked_at to now (UTC, tz-aware)."""
    await db.execute(
        update(SessionApiKey)
        .where(SessionApiKey.id == key_id)
        .values(revoked_at=datetime.now(timezone.utc))
    )
    await db.commit()


async def get_by_hash(
    db: AsyncSession, key_hash: str
) -> Optional[SessionApiKey]:
    """Return the row with matching SHA-256 hash, or None."""
    result = await db.execute(
        select(SessionApiKey).where(SessionApiKey.key_hash == key_hash)
    )
    return result.scalar_one_or_none()
