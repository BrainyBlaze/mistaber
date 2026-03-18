# dashboard/backend/app/api/auth_routes.py
"""REST API router for authentication (refresh, revoke)."""

import logging
import time
from collections import defaultdict

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.db.database import AsyncSessionLocal
from app.services.auth_service import AuthError, refresh_access_token, revoke_user_tokens
from app.utils.security import decode_access_token, hash_refresh_token

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Simple in-memory rate limiter
_refresh_attempts: dict[str, list[float]] = defaultdict(list)
_RATE_LIMIT = 10
_RATE_WINDOW = 60


def _check_rate_limit(token_prefix: str) -> None:
    now = time.monotonic()
    attempts = _refresh_attempts[token_prefix]
    _refresh_attempts[token_prefix] = [t for t in attempts if now - t < _RATE_WINDOW]
    if len(_refresh_attempts[token_prefix]) >= _RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Too many refresh attempts")
    _refresh_attempts[token_prefix].append(now)


class RefreshRequest(BaseModel):
    refresh_token: str


class RefreshResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int = 86400


@router.post("/refresh", response_model=RefreshResponse)
async def refresh(body: RefreshRequest):
    token_prefix = hash_refresh_token(body.refresh_token)[:16]
    _check_rate_limit(token_prefix)
    async with AsyncSessionLocal() as db:
        try:
            new_access, new_refresh = await refresh_access_token(db, body.refresh_token)
            return RefreshResponse(access_token=new_access, refresh_token=new_refresh)
        except AuthError as e:
            raise HTTPException(status_code=401, detail=str(e))


@router.delete("/refresh")
async def revoke(request: Request):
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    payload = decode_access_token(auth[7:])
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Token missing subject")
    async with AsyncSessionLocal() as db:
        count = await revoke_user_tokens(db, str(user_id))
    return {"revoked": count}
