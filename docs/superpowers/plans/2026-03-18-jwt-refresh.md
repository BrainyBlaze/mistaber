# JWT Token Refresh Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement standard refresh-token flow so JWT expiry no longer silently breaks agent and browser clients.

**Architecture:** Login returns an access token (24h) and a refresh token (30d, stored as SHA-256 hash in DB). On 401/auth failure, both clients (Python agent, browser) exchange the refresh token for a new pair and retry. Tokens rotate on every refresh; a reused revoked token triggers family-wide revocation.

**Tech Stack:** FastAPI, SQLAlchemy (async), PyJWT, Strawberry GraphQL, React Query, Zustand, graphql-request

**Spec:** `docs/superpowers/specs/2026-03-18-jwt-refresh-design.md`

---

## File Structure

### New Files

| File | Responsibility |
|------|---------------|
| `dashboard/backend/app/api/auth_routes.py` | REST endpoints: `POST /api/auth/refresh`, `DELETE /api/auth/refresh` |
| `dashboard/backend/tests/unit/test_auth_routes.py` | Tests for refresh/revocation endpoints |
| `dashboard/backend/tests/unit/test_refresh_service.py` | Tests for refresh token service functions |
| `marketplace/plugins/mistaber-skills/tests/test_mistaber_client.py` | Tests for agent client refresh logic |

### Modified Files

| File | Change |
|------|--------|
| `dashboard/backend/app/utils/security.py` | Add `create_refresh_token()`, `hash_refresh_token()`, `REFRESH_TOKEN_EXPIRE_DAYS` |
| `dashboard/backend/app/db/models.py` | Add `RefreshToken` model |
| `dashboard/backend/app/services/auth_service.py` | Update `login_user()` return; add `refresh_access_token()`, `revoke_user_tokens()` |
| `dashboard/backend/app/main.py` | Register auth router; inject refresh token into agent env vars (lines 310-319) |
| `dashboard/backend/app/graphql/types/auth.py` | Add `refresh_token` field to `AuthPayload` |
| `dashboard/backend/app/graphql/resolvers/auth.py` | Update `resolve_login()` to return refresh token |
| `dashboard/backend/app/graphql/schema.py` | Update `logout` mutation to revoke tokens |
| `dashboard/backend/app/graphql/resolvers/session.py` | Revoke refresh tokens on session deletion |
| `dashboard/backend/tests/conftest.py` | Add refresh token fixtures, patch auth_routes + schema modules |
| `dashboard/frontend/src/stores/authStore.ts` | Add `refreshToken` field |
| `dashboard/frontend/src/lib/graphql-client.ts` | Add auth error → refresh → retry logic |
| `dashboard/frontend/src/pages/AuthPage.tsx` | Store refresh token from login response |
| `marketplace/plugins/mistaber-skills/lib/mistaber_client.py` | 401 detection, auto-refresh, WARNING logging |

---

## Task 1: Security Utilities — Refresh Token Functions

**Files:**
- Modify: `dashboard/backend/app/utils/security.py`
- Modify: `dashboard/backend/tests/unit/test_security.py`

- [ ] **Step 1: Write failing tests for refresh token creation and hashing**

Add to `dashboard/backend/tests/unit/test_security.py`:

```python
def test_create_refresh_token_returns_raw_and_hash():
    from app.utils.security import create_refresh_token

    raw, hashed = create_refresh_token()
    assert isinstance(raw, str)
    assert isinstance(hashed, str)
    assert len(raw) >= 32  # url-safe base64
    assert len(hashed) == 64  # SHA-256 hex digest
    assert raw != hashed


def test_hash_refresh_token_deterministic():
    from app.utils.security import create_refresh_token, hash_refresh_token

    raw, hashed = create_refresh_token()
    assert hash_refresh_token(raw) == hashed


def test_hash_refresh_token_different_inputs():
    from app.utils.security import hash_refresh_token

    h1 = hash_refresh_token("token-a")
    h2 = hash_refresh_token("token-b")
    assert h1 != h2


def test_refresh_token_expire_days():
    from app.utils.security import REFRESH_TOKEN_EXPIRE_DAYS

    assert REFRESH_TOKEN_EXPIRE_DAYS == 30
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_security.py -v -k "refresh"`
Expected: FAIL — `ImportError: cannot import name 'create_refresh_token'`

- [ ] **Step 3: Implement refresh token utilities**

Add to `dashboard/backend/app/utils/security.py` after the existing constants:

```python
import hashlib
import secrets

REFRESH_TOKEN_EXPIRE_DAYS = 30


def create_refresh_token() -> tuple[str, str]:
    """Generate a refresh token and its SHA-256 hash.

    Returns:
        (raw_token, hashed_token) — raw for the client, hash for DB storage.
    """
    raw = secrets.token_urlsafe(32)
    hashed = hashlib.sha256(raw.encode()).hexdigest()
    return raw, hashed


def hash_refresh_token(raw_token: str) -> str:
    """Hash a raw refresh token with SHA-256 for DB lookup."""
    return hashlib.sha256(raw_token.encode()).hexdigest()
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_security.py -v`
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/utils/security.py dashboard/backend/tests/unit/test_security.py
git commit -m "feat(auth): add refresh token creation and SHA-256 hashing utilities"
```

---

## Task 2: RefreshToken Database Model

**Files:**
- Modify: `dashboard/backend/app/db/models.py`

- [ ] **Step 1: Add RefreshToken model**

Add to `dashboard/backend/app/db/models.py` after the `User` class:

```python
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False, index=True
    )
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    family: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self) -> str:
        return f"<RefreshToken user={self.user_id} revoked={self.revoked}>"
```

- [ ] **Step 2: Verify model loads without errors**

Run: `cd dashboard/backend && python -c "from app.db.models import RefreshToken; print(RefreshToken.__tablename__)"`
Expected: `refresh_tokens`

- [ ] **Step 3: Verify existing tests still pass**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_security.py tests/unit/test_session_state_api.py -v --timeout=30`
Expected: ALL PASS (the in-memory SQLite test DB auto-creates tables from `Base.metadata`)

- [ ] **Step 4: Commit**

```bash
git add dashboard/backend/app/db/models.py
git commit -m "feat(auth): add RefreshToken database model with family-based rotation"
```

---

## Task 3: Auth Service — Refresh Token Logic

**Files:**
- Modify: `dashboard/backend/app/services/auth_service.py`
- Create: `dashboard/backend/tests/unit/test_refresh_service.py`

- [ ] **Step 1: Write failing tests for the refresh service**

Create `dashboard/backend/tests/unit/test_refresh_service.py`:

```python
"""Tests for refresh token service functions."""

import pytest
import pytest_asyncio
from datetime import datetime, timedelta, timezone

from app.db.models import RefreshToken, User
from app.services.auth_service import (
    login_user,
    refresh_access_token,
    revoke_user_tokens,
    AuthError,
)
from app.utils.security import hash_password, hash_refresh_token


@pytest_asyncio.fixture
async def active_user(test_session):
    user = User(
        username="refreshuser",
        email="refresh@test.com",
        password_hash=hash_password("password123"),
        status="active",
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest.mark.asyncio
async def test_login_returns_refresh_token(test_session, active_user):
    user, access_token, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    assert access_token is not None
    assert refresh_token is not None
    assert len(refresh_token) >= 32


@pytest.mark.asyncio
async def test_refresh_returns_new_tokens(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    new_access, new_refresh = await refresh_access_token(test_session, refresh_token)
    assert new_access is not None
    assert new_refresh is not None
    assert new_refresh != refresh_token  # rotated


@pytest.mark.asyncio
async def test_refresh_revokes_old_token(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    await refresh_access_token(test_session, refresh_token)

    # Old token should now be revoked — using it again should fail
    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, refresh_token)


@pytest.mark.asyncio
async def test_refresh_replay_revokes_family(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    # Legitimate refresh
    _, new_refresh = await refresh_access_token(test_session, refresh_token)

    # Attacker replays old token — should revoke entire family
    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, refresh_token)

    # Even the legitimate new token should now be revoked
    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, new_refresh)


@pytest.mark.asyncio
async def test_refresh_expired_token_fails(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    # Manually expire the token in DB
    token_hash = hash_refresh_token(refresh_token)
    from sqlalchemy import select, update
    await test_session.execute(
        update(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .values(expires_at=datetime.now(timezone.utc) - timedelta(hours=1))
    )
    await test_session.commit()

    with pytest.raises(AuthError, match="expired"):
        await refresh_access_token(test_session, refresh_token)


@pytest.mark.asyncio
async def test_refresh_invalid_token_fails(test_session):
    with pytest.raises(AuthError, match="Invalid"):
        await refresh_access_token(test_session, "bogus-token")


@pytest.mark.asyncio
async def test_revoke_user_tokens(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    count = await revoke_user_tokens(test_session, active_user.id)
    assert count >= 1

    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, refresh_token)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_refresh_service.py -v`
Expected: FAIL — `ImportError: cannot import name 'refresh_access_token'`

- [ ] **Step 3: Update `login_user()` to return refresh token**

Modify `dashboard/backend/app/services/auth_service.py`. Change the `login_user` function to create and return a refresh token alongside the access token:

```python
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, update

from app.db.models import RefreshToken, User
from app.utils.security import (
    REFRESH_TOKEN_EXPIRE_DAYS,
    create_access_token,
    create_refresh_token,
    decode_access_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
```

Update `login_user` return type from `Tuple[User, str]` to `Tuple[User, str, str]`:

```python
async def login_user(db: AsyncSession, username: str, password: str) -> Tuple[User, str, str]:
    """Authenticate a user.

    Returns: (user, access_token, refresh_token) tuple
    Raises: AuthError if credentials are invalid
    """
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.password_hash):
        raise AuthError("Invalid username or password")

    if user.status != "active":
        raise AuthError(
            "Your account is pending approval. An administrator will activate it shortly."
        )

    user.last_login_at = datetime.now(timezone.utc)

    # Generate tokens
    access_token = create_access_token(user.id, user.username)
    raw_refresh, hashed_refresh = create_refresh_token()

    # Store refresh token in DB
    family_id = str(uuid.uuid4())
    db.add(RefreshToken(
        user_id=user.id,
        token_hash=hashed_refresh,
        family=family_id,
        expires_at=datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    ))
    await db.commit()

    return user, access_token, raw_refresh
```

- [ ] **Step 4: Implement `refresh_access_token()`**

Add to `dashboard/backend/app/services/auth_service.py`:

```python
async def refresh_access_token(db: AsyncSession, raw_refresh_token: str) -> Tuple[str, str]:
    """Exchange a refresh token for new access + refresh tokens.

    Returns: (new_access_token, new_refresh_token)
    Raises: AuthError if token is invalid, expired, or revoked
    """
    token_hash = hash_refresh_token(raw_refresh_token)

    # Look up token
    result = await db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    token_row = result.scalar_one_or_none()

    if token_row is None:
        raise AuthError("Invalid refresh token")

    if token_row.revoked:
        # Replay detected — revoke entire family
        await db.execute(
            update(RefreshToken)
            .where(RefreshToken.family == token_row.family)
            .values(revoked=True)
        )
        await db.commit()
        raise AuthError("Refresh token revoked — possible replay attack")

    if token_row.expires_at < datetime.now(timezone.utc):
        raise AuthError("Refresh token expired")

    # Revoke old token
    token_row.revoked = True

    # Look up user
    user_result = await db.execute(select(User).where(User.id == token_row.user_id))
    user = user_result.scalar_one_or_none()
    if not user or user.status != "active":
        raise AuthError("User account is not active")

    # Issue new tokens
    new_access = create_access_token(user.id, user.username)
    new_raw_refresh, new_hashed_refresh = create_refresh_token()

    db.add(RefreshToken(
        user_id=user.id,
        token_hash=new_hashed_refresh,
        family=token_row.family,  # same family for replay detection
        expires_at=datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    ))
    await db.commit()

    return new_access, new_raw_refresh
```

- [ ] **Step 5: Implement `revoke_user_tokens()`**

Add to `dashboard/backend/app/services/auth_service.py`:

```python
async def revoke_user_tokens(db: AsyncSession, user_id: str) -> int:
    """Revoke all refresh tokens for a user. Returns count of revoked tokens."""
    result = await db.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id, RefreshToken.revoked == False)
        .values(revoked=True)
    )
    await db.commit()
    return result.rowcount
```

- [ ] **Step 6: Run tests to verify they pass**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_refresh_service.py -v`
Expected: ALL PASS

- [ ] **Step 7: Run full test suite to check for regressions**

Run: `cd dashboard/backend && python -m pytest tests/ -v --timeout=30`
Expected: Some tests may fail because `login_user` now returns 3 values instead of 2. Note which ones fail — they'll be fixed in Task 4.

- [ ] **Step 8: Commit**

```bash
git add dashboard/backend/app/services/auth_service.py dashboard/backend/tests/unit/test_refresh_service.py
git commit -m "feat(auth): implement refresh token creation, rotation, and family-based replay detection"
```

---

## Task 4: Fix Callers of `login_user()` (3-value return)

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/auth.py`
- Modify: `dashboard/backend/app/graphql/types/auth.py`
- Modify: `dashboard/backend/app/graphql/schema.py`
- Modify: `dashboard/backend/tests/conftest.py`

- [ ] **Step 1: Update GraphQL `AuthPayload` type**

In `dashboard/backend/app/graphql/types/auth.py`, add `refresh_token` to `AuthPayload`:

```python
@strawberry.type
class AuthPayload:
    """Response from auth mutations."""

    token: str
    refresh_token: str
    user: User
```

- [ ] **Step 2: Update `resolve_login()` to unpack 3 values**

In `dashboard/backend/app/graphql/resolvers/auth.py`, line 51:

Change:
```python
user, token = await login_user(db, username, password)
return AuthPayload(
    token=token,
    user=_user_model_to_type(user),
)
```

To:
```python
user, access_token, refresh_token = await login_user(db, username, password)
return AuthPayload(
    token=access_token,
    refresh_token=refresh_token,
    user=_user_model_to_type(user),
)
```

- [ ] **Step 3: Update `logout` mutation to revoke tokens**

In `dashboard/backend/app/graphql/schema.py`, replace the no-op logout (lines 543-547):

```python
@strawberry.mutation
async def logout(self, info: Info) -> bool:
    """Logout current user — revokes all refresh tokens."""
    user_data = info.context.get("current_user")
    if not user_data:
        return False
    user_id = user_data.get("sub")
    if not user_id:
        return False

    from app.db.database import AsyncSessionLocal
    from app.services.auth_service import revoke_user_tokens

    async with AsyncSessionLocal() as db:
        await revoke_user_tokens(db, user_id)
    return True
```

- [ ] **Step 4: Add test for logout mutation revoking tokens**

Add to `dashboard/backend/tests/unit/test_refresh_service.py`:

```python
@pytest.mark.asyncio
async def test_logout_revokes_tokens_via_service(test_session, active_user):
    """Verify that revoke_user_tokens (used by logout) invalidates refresh tokens."""
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    # Revoke all tokens (what the logout mutation does)
    count = await revoke_user_tokens(test_session, active_user.id)
    assert count >= 1

    # Refresh should now fail with "revoked"
    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, refresh_token)
```

- [ ] **Step 5: Update test fixtures for 3-value login**

In `dashboard/backend/tests/conftest.py`, if any fixture calls `login_user`, update the unpacking. Check `create_test_user_with_token` — it uses `create_access_token` directly, not `login_user`, so it should be fine.

- [ ] **Step 6: Run full test suite**

Run: `cd dashboard/backend && python -m pytest tests/ -v --timeout=30`
Expected: ALL PASS

- [ ] **Step 7: Commit**

```bash
git add dashboard/backend/app/graphql/types/auth.py dashboard/backend/app/graphql/resolvers/auth.py dashboard/backend/app/graphql/schema.py dashboard/backend/tests/conftest.py dashboard/backend/tests/unit/test_refresh_service.py
git commit -m "feat(auth): update login flow to return refresh token alongside access token"
```

---

## Task 5: REST Refresh Endpoint

**Files:**
- Create: `dashboard/backend/app/api/auth_routes.py`
- Modify: `dashboard/backend/app/main.py`
- Create: `dashboard/backend/tests/unit/test_auth_routes.py`

- [ ] **Step 1: Write failing tests for the refresh endpoint**

Create `dashboard/backend/tests/unit/test_auth_routes.py`:

```python
"""Tests for auth REST endpoints (refresh, revoke)."""

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.db.models import User
from app.services.auth_service import login_user
from app.utils.security import hash_password


@pytest.fixture
def app_client(mock_async_session_local):
    """Provide the FastAPI app with patched DB.

    IMPORTANT: mock_async_session_local patches ALL AsyncSessionLocal imports
    (db.database, session resolver, session_state, auth_routes, schema) to
    share the same in-memory SQLite engine. This ensures tokens created by
    login_tokens are visible to the refresh endpoint.
    """
    from app.main import app
    return app


@pytest_asyncio.fixture
async def login_tokens(test_session, mock_async_session_local):
    """Create a user and login, returning (user, access_token, refresh_token).

    Uses mock_async_session_local to ensure this fixture's DB session shares
    the same engine as the app_client (both use the patched AsyncSessionLocal).
    """
    user = User(
        username="authtest",
        email="auth@test.com",
        password_hash=hash_password("password123"),
        status="active",
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)

    user, access, refresh = await login_user(test_session, "authtest", "password123")
    return user, access, refresh


@pytest.mark.asyncio
async def test_refresh_returns_new_tokens(app_client, login_tokens):
    user, access, refresh = login_tokens
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        resp = await client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["refresh_token"] != refresh


@pytest.mark.asyncio
async def test_refresh_invalid_token_returns_401(app_client, mock_async_session_local):
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        resp = await client.post(
            "/api/auth/refresh",
            json={"refresh_token": "invalid-token"},
        )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_replay_returns_401(app_client, login_tokens):
    user, access, refresh = login_tokens
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        # First refresh — should succeed
        resp1 = await client.post(
            "/api/auth/refresh", json={"refresh_token": refresh}
        )
        assert resp1.status_code == 200

        # Replay old token — should fail and revoke family
        resp2 = await client.post(
            "/api/auth/refresh", json={"refresh_token": refresh}
        )
        assert resp2.status_code == 401


@pytest.mark.asyncio
async def test_revoke_requires_auth(app_client, mock_async_session_local):
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        resp = await client.delete("/api/auth/refresh")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_revoke_clears_all_tokens(app_client, login_tokens):
    user, access, refresh = login_tokens
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        # Revoke all tokens
        resp = await client.delete(
            "/api/auth/refresh",
            headers={"Authorization": f"Bearer {access}"},
        )
        assert resp.status_code == 200

        # Refresh should now fail
        resp2 = await client.post(
            "/api/auth/refresh", json={"refresh_token": refresh}
        )
        assert resp2.status_code == 401


@pytest.mark.asyncio
async def test_rate_limit_returns_429(app_client, mock_async_session_local):
    """Verify rate limiting on the refresh endpoint."""
    from app.api.auth_routes import _refresh_attempts
    _refresh_attempts.clear()

    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        # Send 11 requests — 11th should be rate limited
        for i in range(11):
            resp = await client.post(
                "/api/auth/refresh",
                json={"refresh_token": "same-token-for-rate-test"},
            )
            if i < 10:
                # These will return 401 (invalid token) but NOT 429
                assert resp.status_code == 401
            else:
                assert resp.status_code == 429
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_auth_routes.py -v`
Expected: FAIL — import errors or 404 (endpoint doesn't exist yet)

- [ ] **Step 3: Create the auth routes module**

Create `dashboard/backend/app/api/auth_routes.py`:

```python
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

# Simple in-memory rate limiter: maps token_hash_prefix -> list of timestamps
_refresh_attempts: dict[str, list[float]] = defaultdict(list)
_RATE_LIMIT = 10  # max attempts per window
_RATE_WINDOW = 60  # seconds


def _check_rate_limit(token_prefix: str) -> None:
    """Raise 429 if token prefix exceeds 10 requests/minute."""
    now = time.monotonic()
    attempts = _refresh_attempts[token_prefix]
    # Prune old entries
    _refresh_attempts[token_prefix] = [t for t in attempts if now - t < _RATE_WINDOW]
    if len(_refresh_attempts[token_prefix]) >= _RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Too many refresh attempts")
    _refresh_attempts[token_prefix].append(now)


class RefreshRequest(BaseModel):
    refresh_token: str


class RefreshResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int = 86400  # 24 hours in seconds


@router.post("/refresh", response_model=RefreshResponse)
async def refresh(body: RefreshRequest):
    """Exchange a refresh token for new access + refresh tokens."""
    # Rate limit by first 16 chars of token hash (groups by family without storing raw token)
    token_prefix = hash_refresh_token(body.refresh_token)[:16]
    _check_rate_limit(token_prefix)

    async with AsyncSessionLocal() as db:
        try:
            new_access, new_refresh = await refresh_access_token(
                db, body.refresh_token
            )
            return RefreshResponse(
                access_token=new_access,
                refresh_token=new_refresh,
            )
        except AuthError as e:
            raise HTTPException(status_code=401, detail=str(e))


@router.delete("/refresh")
async def revoke(request: Request):
    """Revoke all refresh tokens for the authenticated user."""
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
```

- [ ] **Step 4: Register the router in main.py**

In `dashboard/backend/app/main.py`, add the import and registration near the existing `session_state_router`:

After the line `from app.api.session_state import router as session_state_router` add:
```python
from app.api.auth_routes import router as auth_router
```

After the line `app.include_router(session_state_router)` add:
```python
app.include_router(auth_router)
```

- [ ] **Step 5: Update conftest mock to include auth_routes**

In `dashboard/backend/tests/conftest.py`, replace the existing `mock_async_session_local` fixture with a version that patches all modules that import `AsyncSessionLocal` (including the new `auth_routes` and the `schema` module's inline logout import):

```python
@pytest.fixture
def mock_async_session_local(test_engine):
    """Mock AsyncSessionLocal to use test database.

    Patches ALL modules that import AsyncSessionLocal so they share the
    same in-memory SQLite engine during tests.
    """
    TestSessionLocal = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    targets = [
        "app.db.database.AsyncSessionLocal",
        "app.graphql.resolvers.session.AsyncSessionLocal",
        "app.api.session_state.AsyncSessionLocal",
        "app.api.auth_routes.AsyncSessionLocal",
    ]
    patches = [patch(t, TestSessionLocal) for t in targets]
    for p in patches:
        p.start()
    yield TestSessionLocal
    for p in patches:
        p.stop()
```

Note: The `logout` mutation in `schema.py` uses an inline `from app.db.database import AsyncSessionLocal` — since we patch `app.db.database.AsyncSessionLocal`, the inline import will pick up the patched version automatically.

- [ ] **Step 6: Run tests to verify they pass**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_auth_routes.py -v`
Expected: ALL PASS

- [ ] **Step 7: Run full test suite**

Run: `cd dashboard/backend && python -m pytest tests/ -v --timeout=30`
Expected: ALL PASS

- [ ] **Step 8: Commit**

```bash
git add dashboard/backend/app/api/auth_routes.py dashboard/backend/app/main.py dashboard/backend/tests/unit/test_auth_routes.py dashboard/backend/tests/conftest.py
git commit -m "feat(auth): add POST/DELETE /api/auth/refresh REST endpoints"
```

---

## Task 6: Inject Refresh Token into Agent Container

**Files:**
- Modify: `dashboard/backend/app/main.py` (lines 310-319)

- [ ] **Step 1: Update session env var injection**

In `dashboard/backend/app/main.py`, find the block around line 310 where `session_env` is built. Change it to also create and inject a refresh token:

```python
        # Build environment variables for session
        from app.utils.security import create_access_token as _create_token
        from app.utils.security import create_refresh_token as _create_refresh
        from app.utils.security import REFRESH_TOKEN_EXPIRE_DAYS

        api_token = _create_token(user.id, user.username)
        raw_refresh, hashed_refresh = _create_refresh()

        # Store refresh token in DB for the agent
        import uuid as _uuid
        from datetime import timedelta
        from app.db.models import RefreshToken as _RefreshToken

        family_id = str(_uuid.uuid4())
        db.add(_RefreshToken(
            user_id=user.id,
            token_hash=hashed_refresh,
            family=family_id,
            expires_at=datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
        ))
        await db.commit()

        session_env = {
            "MISTABER_SESSION_ID": session_id,
            "MISTABER_API_TOKEN": api_token,
            "MISTABER_REFRESH_TOKEN": raw_refresh,
            "MISTABER_API_BASE": "http://localhost:8001",
            "WORKTREE_PATH": worktree_path or "",
        }
```

Note: The exact location and context of this code in `main.py` needs care — you're inside an async function with a DB session. Read the surrounding code (lines 280-330) to understand the context before editing.

- [ ] **Step 2: Run tests**

Run: `cd dashboard/backend && python -m pytest tests/ -v --timeout=30`
Expected: ALL PASS (this code path is only hit during real session creation, not unit tests)

- [ ] **Step 3: Commit**

```bash
git add dashboard/backend/app/main.py
git commit -m "feat(auth): inject MISTABER_REFRESH_TOKEN into agent container env vars"
```

---

## Task 7: Agent Client — 401 Detection and Auto-Refresh

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/lib/mistaber_client.py`
- Create: `marketplace/plugins/mistaber-skills/tests/test_mistaber_client.py`

- [ ] **Step 1: Write failing tests for the agent client refresh**

Create `marketplace/plugins/mistaber-skills/tests/test_mistaber_client.py`:

```python
"""Tests for mistaber_client refresh logic."""

import json
import os
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture(autouse=True)
def reset_module():
    """Reset module-level state between tests."""
    import importlib
    # Set required env vars before import
    with patch.dict(os.environ, {
        "MISTABER_SESSION_ID": "test-session-id",
        "MISTABER_API_TOKEN": "test-access-token",
        "MISTABER_REFRESH_TOKEN": "test-refresh-token",
        "MISTABER_API_BASE": "http://localhost:8001",
    }):
        import lib.mistaber_client as mc
        mc._access_token_override = None
        mc._refresh_token_override = None
        yield mc


def test_headers_uses_env_token(reset_module):
    mc = reset_module
    headers = mc._headers()
    assert headers["Authorization"] == "Bearer test-access-token"


def test_headers_prefers_override(reset_module):
    mc = reset_module
    mc._access_token_override = "refreshed-token"
    headers = mc._headers()
    assert headers["Authorization"] == "Bearer refreshed-token"


def test_is_connected_returns_true_on_success(reset_module):
    mc = reset_module
    with patch.object(mc, "get_state", return_value={"phase": "corpus-prep"}):
        assert mc.is_connected() is True


def test_is_connected_logs_warning_on_missing_session_id(reset_module):
    mc = reset_module
    with patch.dict(os.environ, {"MISTABER_SESSION_ID": ""}):
        assert mc.is_connected() is False


def test_request_retries_on_401_after_refresh(reset_module):
    """Core test: 401 → refresh → retry succeeds."""
    mc = reset_module

    call_count = 0

    def mock_raw_request(method, url, data=None):
        nonlocal call_count
        call_count += 1
        resp = MagicMock()
        if call_count == 1:
            resp.status_code = 401  # First call fails
        else:
            resp.status_code = 200  # Retry succeeds
            resp.json.return_value = {"phase": "corpus-prep"}
        return resp

    with patch.object(mc, "_raw_request", side_effect=mock_raw_request):
        with patch.object(mc, "_refresh_access_token", return_value=True):
            result = mc._request("GET", "/state")

    assert result == {"phase": "corpus-prep"}
    assert call_count == 2  # original + retry


def test_request_fails_when_refresh_fails(reset_module):
    mc = reset_module

    resp_401 = MagicMock()
    resp_401.status_code = 401

    with patch.object(mc, "_raw_request", return_value=resp_401):
        with patch.object(mc, "_refresh_access_token", return_value=False):
            result = mc._request("GET", "/state")

    assert result is None


def test_refresh_stores_both_tokens(reset_module):
    mc = reset_module

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "access_token": "new-access",
        "refresh_token": "new-refresh",
    }

    with patch.object(mc._requests_lib, "post", return_value=mock_resp) if mc._HAS_REQUESTS else patch("urllib.request.urlopen"):
        result = mc._refresh_access_token()

    assert result is True
    assert mc._access_token_override == "new-access"
    assert mc._refresh_token_override == "new-refresh"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd marketplace/plugins/mistaber-skills && python -m pytest tests/test_mistaber_client.py -v`
Expected: FAIL — `_access_token_override` doesn't exist yet

- [ ] **Step 3: Refactor `mistaber_client.py` with 401 handling**

Replace the entire HTTP internals section (from `_TIMEOUT` through `_post`) in `marketplace/plugins/mistaber-skills/lib/mistaber_client.py` with:

```python
_TIMEOUT = 5  # seconds

# ---------------------------------------------------------------------------
# Token override state (updated on successful refresh)
# ---------------------------------------------------------------------------

_access_token_override: Optional[str] = None
_refresh_token_override: Optional[str] = None

# ---------------------------------------------------------------------------
# Configuration helpers
# ---------------------------------------------------------------------------

def _session_id() -> Optional[str]:
    return os.environ.get("MISTABER_SESSION_ID")

def _api_base() -> str:
    return os.environ.get("MISTABER_API_BASE", "http://localhost:8001").rstrip("/")

def _api_token() -> Optional[str]:
    return _access_token_override or os.environ.get("MISTABER_API_TOKEN")

def _refresh_token() -> Optional[str]:
    return _refresh_token_override or os.environ.get("MISTABER_REFRESH_TOKEN")

# ---------------------------------------------------------------------------
# Internal HTTP helpers
# ---------------------------------------------------------------------------

def _headers() -> Dict[str, str]:
    """Build common request headers including Authorization."""
    token = _api_token()
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _url(path: str) -> Optional[str]:
    """Build the full endpoint URL. Returns None if session ID is not set."""
    sid = _session_id()
    if not sid:
        logger.warning("MISTABER_SESSION_ID not set; skipping API call")
        return None
    return f"{_api_base()}/api/session/{sid}{path}"


def _raw_request(method: str, url: str, data: Any = None) -> Optional[Any]:
    """Perform an HTTP request, returning the raw response object.

    Returns None on network/transport errors. Does NOT parse JSON.
    For the requests library, returns the Response object.
    For urllib, returns an HTTPResponse-like wrapper or raises on error.
    """
    body = json.dumps(data).encode("utf-8") if data is not None else b"{}"
    headers = _headers()

    try:
        if _HAS_REQUESTS:
            resp = _requests_lib.request(
                method, url, headers=headers, data=body, timeout=_TIMEOUT
            )
            return resp  # Return raw Response — caller checks .status_code
        else:
            req = urllib.request.Request(url, data=body, headers=headers, method=method)
            return urllib.request.urlopen(req, timeout=_TIMEOUT)
    except Exception as exc:
        if _HAS_REQUESTS:
            # requests raises on connection errors but NOT on 4xx/5xx
            logger.warning("%s %s failed: %s", method, url, exc)
        else:
            # urllib raises HTTPError for 4xx/5xx — extract status code
            if isinstance(exc, urllib.error.HTTPError):
                return exc  # Treat HTTPError as a response (has .code)
            logger.warning("%s %s failed: %s", method, url, exc)
        return None


def _is_401(response: Any) -> bool:
    """Check if a response indicates 401 Unauthorized."""
    if response is None:
        return False
    if _HAS_REQUESTS:
        return getattr(response, "status_code", 0) == 401
    else:
        # urllib.error.HTTPError or http.client.HTTPResponse
        return getattr(response, "code", getattr(response, "status", 0)) == 401


def _is_error(response: Any) -> bool:
    """Check if a response indicates any HTTP error (4xx/5xx)."""
    if response is None:
        return True
    if _HAS_REQUESTS:
        return getattr(response, "status_code", 0) >= 400
    else:
        code = getattr(response, "code", getattr(response, "status", 200))
        return code >= 400


def _parse_response(response: Any) -> Optional[Any]:
    """Parse JSON from a raw response object."""
    if response is None or _is_error(response):
        return None
    try:
        if _HAS_REQUESTS:
            return response.json()
        else:
            return json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        logger.warning("Failed to parse response: %s", exc)
        return None


def _refresh_access_token() -> bool:
    """Exchange refresh token for new access + refresh tokens.

    POSTs directly to /api/auth/refresh (not through _request, to avoid recursion).
    Updates module-level overrides on success.
    """
    global _access_token_override, _refresh_token_override

    rt = _refresh_token()
    if not rt:
        logger.warning("MISTABER_REFRESH_TOKEN not set — cannot refresh")
        return False

    url = f"{_api_base()}/api/auth/refresh"
    body = json.dumps({"refresh_token": rt}).encode("utf-8")

    try:
        if _HAS_REQUESTS:
            resp = _requests_lib.post(
                url,
                headers={"Content-Type": "application/json"},
                data=body,
                timeout=_TIMEOUT,
            )
            if resp.status_code != 200:
                return False
            data = resp.json()
        else:
            req = urllib.request.Request(
                url, data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
                data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        logger.warning("Token refresh failed: %s", exc)
        return False

    _access_token_override = data.get("access_token")
    _refresh_token_override = data.get("refresh_token")
    logger.info("JWT token refreshed successfully")
    return bool(_access_token_override)


def _request(method: str, path: str, data: Any = None) -> Optional[Any]:
    """Perform an HTTP request with automatic token refresh on 401."""
    url = _url(path)
    if url is None:
        return None

    response = _raw_request(method, url, data)

    if _is_401(response):
        if _refresh_access_token():
            # Retry with new token
            response = _raw_request(method, url, data)
        else:
            logger.warning(
                "JWT token expired and refresh failed — "
                "dashboard updates will not be recorded. "
                "Create a new session to get fresh tokens."
            )
            return None

    result = _parse_response(response)
    if result is None and response is not None and not _is_401(response):
        logger.warning("%s %s returned error", method, url)
    return result


def _get(path: str) -> Optional[Any]:
    """Perform a GET request and return parsed JSON, or None on error."""
    return _request("GET", path)


def _put(path: str, data: Any = None) -> Optional[Any]:
    """Perform a PUT request and return parsed JSON, or None on error."""
    return _request("PUT", path, data)


def _post(path: str, data: Any = None) -> Optional[Any]:
    """Perform a POST request and return parsed JSON, or None on error."""
    return _request("POST", path, data)
```

Also update `is_connected()` at the bottom of the file:

```python
def is_connected() -> bool:
    """Check whether the client is configured and the API is reachable.

    Logs specific failure reason at WARNING level.
    """
    if not _session_id():
        logger.warning("MISTABER_SESSION_ID not set")
        return False
    if not _api_token():
        logger.warning("MISTABER_API_TOKEN not set")
        return False
    return get_state() is not None
```

The public API functions (`get_state`, `update_checkpoint`, etc.) remain unchanged — they all call `_get`/`_put`/`_post` which now route through `_request` with auto-refresh

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd marketplace/plugins/mistaber-skills && python -m pytest tests/test_mistaber_client.py -v`
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
git add marketplace/plugins/mistaber-skills/lib/mistaber_client.py marketplace/plugins/mistaber-skills/tests/test_mistaber_client.py
git commit -m "feat(client): add 401 detection and auto-refresh to mistaber_client"
```

---

## Task 8: Frontend — Auth Store and Login

**Files:**
- Modify: `dashboard/frontend/src/stores/authStore.ts`
- Modify: `dashboard/frontend/src/pages/AuthPage.tsx`

- [ ] **Step 1: Add `refreshToken` to auth store**

In `dashboard/frontend/src/stores/authStore.ts`:

Update the `AuthState` interface:
```typescript
interface AuthState {
  token: string | null;
  refreshToken: string | null;
  user: User | null;
  isAuthenticated: boolean;
  setAuth: (token: string, refreshToken: string, user: User) => void;
  clearAuth: () => void;
  checkAndClearExpiredToken: () => void;
}
```

Update the store implementation:
```typescript
export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      token: null,
      refreshToken: null,
      user: null,
      isAuthenticated: false,
      setAuth: (token, refreshToken, user) =>
        set({ token, refreshToken, user, isAuthenticated: true }),
      clearAuth: () =>
        set({ token: null, refreshToken: null, user: null, isAuthenticated: false }),
      checkAndClearExpiredToken: () => {
        const token = get().token;
        if (token && !isTokenValid(token)) {
          set({ token: null, refreshToken: null, user: null, isAuthenticated: false });
        }
      },
    }),
    {
      name: "auth-storage",
      onRehydrateStorage: () => (state) => {
        if (state && state.token && !isTokenValid(state.token)) {
          state.clearAuth();
        }
      },
    },
  ),
);
```

- [ ] **Step 2: Update login mutation to fetch and store refresh token**

In `dashboard/frontend/src/pages/AuthPage.tsx`, update the LOGIN_MUTATION:

```typescript
const LOGIN_MUTATION = `
  mutation Login($username: String!, $password: String!, $captchaToken: String!) {
    login(username: $username, password: $password, captchaToken: $captchaToken) {
      token
      refreshToken
      user { id username email status }
    }
  }
`;
```

Update the type and `setAuth` call:
```typescript
const result = await executeQuery<{
  login: {
    token: string;
    refreshToken: string;
    user: { id: string; username: string };
  };
}>(LOGIN_MUTATION, { username, password, captchaToken: captchaToken || "" });
setAuth(result.login.token, result.login.refreshToken, result.login.user);
```

- [ ] **Step 3: Verify TypeScript compiles**

Run: `cd dashboard/frontend && npx tsc --noEmit`
Expected: No errors (or only pre-existing ones unrelated to auth)

- [ ] **Step 4: Commit**

```bash
git add dashboard/frontend/src/stores/authStore.ts dashboard/frontend/src/pages/AuthPage.tsx
git commit -m "feat(frontend): store refresh token from login response"
```

---

## Task 9: Frontend — 401 Interception and Auto-Refresh

**Files:**
- Modify: `dashboard/frontend/src/lib/graphql-client.ts`

- [ ] **Step 1: Add refresh logic to `executeQuery`**

Replace `dashboard/frontend/src/lib/graphql-client.ts` with:

```typescript
/**
 * GraphQL client with automatic token refresh on auth errors.
 */

import { GraphQLClient } from "graphql-request";
import { useAuthStore } from "@/stores/authStore";

const raw = import.meta.env.VITE_GRAPHQL_ENDPOINT || "/graphql";
const GRAPHQL_ENDPOINT = raw.startsWith("/")
  ? `${window.location.origin}${raw}`
  : raw;

export const graphqlClient = new GraphQLClient(GRAPHQL_ENDPOINT, {
  headers: {
    "Content-Type": "application/json",
  },
});

// Shared refresh promise — prevents concurrent refresh attempts
let refreshPromise: Promise<boolean> | null = null;

async function tryRefreshToken(): Promise<boolean> {
  const { refreshToken, clearAuth } = useAuthStore.getState();
  if (!refreshToken) {
    clearAuth();
    return false;
  }

  try {
    const resp = await fetch(
      `${window.location.origin}/api/auth/refresh`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: refreshToken }),
      },
    );

    if (!resp.ok) {
      clearAuth();
      return false;
    }

    const data = await resp.json();
    const { user } = useAuthStore.getState();
    if (user) {
      useAuthStore.getState().setAuth(data.access_token, data.refresh_token, user);
    }
    return true;
  } catch {
    clearAuth();
    return false;
  }
}

function isAuthError(error: unknown): boolean {
  if (!(error instanceof Error)) return false;

  // graphql-request throws ClientError with response.status for HTTP errors
  if ("response" in error) {
    const resp = error as { response?: { status?: number; errors?: Array<{ message: string }> } };
    if (resp.response?.status === 401) return true;
    // Strawberry GraphQL returns errors with "Authentication required" message
    const msg = resp.response?.errors?.[0]?.message || "";
    if (msg.includes("Authentication required")) return true;
  }

  return false;
}

/**
 * Execute a GraphQL query with automatic token refresh on auth errors.
 */
export async function executeQuery<T>(
  query: string,
  variables?: Record<string, unknown>,
): Promise<T> {
  const doRequest = () => {
    const token = useAuthStore.getState().token;
    const headers: Record<string, string> = {};
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
    return graphqlClient.request<T>(query, variables, headers);
  };

  try {
    return await doRequest();
  } catch (error) {
    if (!isAuthError(error)) {
      // Non-auth error — extract meaningful message and rethrow
      if (error instanceof Error && "response" in error) {
        const gqlError = error as {
          response?: { errors?: Array<{ message: string }> };
        };
        const message =
          gqlError.response?.errors?.[0]?.message || error.message;
        throw new Error(`GraphQL Error: ${message}`);
      }
      throw error;
    }

    // Auth error — attempt refresh (share promise across concurrent failures)
    if (!refreshPromise) {
      refreshPromise = tryRefreshToken().finally(() => {
        refreshPromise = null;
      });
    }

    const refreshed = await refreshPromise;
    if (!refreshed) {
      throw new Error("Session expired. Please log in again.");
    }

    // Retry with fresh token
    try {
      return await doRequest();
    } catch (retryError) {
      if (retryError instanceof Error && "response" in retryError) {
        const gqlError = retryError as {
          response?: { errors?: Array<{ message: string }> };
        };
        const message =
          gqlError.response?.errors?.[0]?.message || retryError.message;
        throw new Error(`GraphQL Error: ${message}`);
      }
      throw retryError;
    }
  }
}
```

- [ ] **Step 2: Verify TypeScript compiles**

Run: `cd dashboard/frontend && npx tsc --noEmit`
Expected: No errors

- [ ] **Step 3: Commit**

```bash
git add dashboard/frontend/src/lib/graphql-client.ts
git commit -m "feat(frontend): add 401 interception with automatic token refresh"
```

---

## Task 10: Session Deletion — Revoke Agent Refresh Tokens

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/session.py`

When a session is deleted from the dashboard, its agent's refresh tokens should be revoked so they can't be used after the session is gone.

- [ ] **Step 1: Add token revocation to `delete_session` resolver**

In `dashboard/backend/app/graphql/resolvers/session.py`, find the `delete_session` function. Add a call to revoke the user's tokens after the session is cleaned up. Since we don't currently track which specific refresh token family belongs to which session, revoke by user_id (same as logout). If the user has multiple sessions, this is conservative but safe.

At the top of the file, add the import:
```python
from app.services.auth_service import revoke_user_tokens
```

Inside `delete_session`, after the worktree/terminal cleanup and before the final return, add:
```python
        # Revoke refresh tokens for the session's agent
        await revoke_user_tokens(db, user.id)
```

Note: Read the full `delete_session` function to understand the async DB session context before editing. The `db` variable and `user` should already be in scope.

- [ ] **Step 2: Run tests**

Run: `cd dashboard/backend && python -m pytest tests/ -v --timeout=30`
Expected: ALL PASS

- [ ] **Step 3: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/session.py
git commit -m "feat(auth): revoke refresh tokens on session deletion"
```

---

## Task 11: Alembic Migration

**Files:**
- Create: Alembic migration file (auto-generated)

- [ ] **Step 1: Check if Alembic is configured**

Run: `ls dashboard/backend/alembic.ini dashboard/backend/alembic/ 2>/dev/null`

If Alembic is NOT configured (no `alembic.ini`), this task is skipped — the project may use `Base.metadata.create_all` directly. In that case, the `RefreshToken` model added in Task 2 will be picked up automatically when the app starts.

If Alembic IS configured:

- [ ] **Step 2: Generate migration**

Run: `cd dashboard/backend && alembic revision --autogenerate -m "add refresh_tokens table"`

- [ ] **Step 3: Review and apply migration**

Run: `cd dashboard/backend && alembic upgrade head`

- [ ] **Step 4: Commit**

```bash
git add dashboard/backend/alembic/
git commit -m "feat(auth): add alembic migration for refresh_tokens table"
```

---

## Task 12: End-to-End Verification

- [ ] **Step 1: Run all backend tests**

Run: `cd dashboard/backend && python -m pytest tests/ -v --timeout=30`
Expected: ALL PASS

- [ ] **Step 2: Run frontend type check**

Run: `cd dashboard/frontend && npx tsc --noEmit`
Expected: No errors

- [ ] **Step 3: Run frontend build**

Run: `cd dashboard/frontend && npm run build`
Expected: Build succeeds

- [ ] **Step 4: Run agent client tests**

Run: `cd marketplace/plugins/mistaber-skills && python -m pytest tests/ -v`
Expected: ALL PASS

- [ ] **Step 5: Final commit (if any fixups needed)**

```bash
git add -A
git commit -m "fix(auth): address test/build issues from JWT refresh implementation"
```
