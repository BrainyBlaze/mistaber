# dashboard/backend/app/services/auth_service.py
"""Authentication service for user management."""

import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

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


class AuthError(Exception):
    """Authentication error."""

    pass


def _validate_registration(username: str, email: str, password: str) -> None:
    """Validate registration input."""
    if not username or len(username) < 3:
        raise AuthError("Username must be at least 3 characters")
    if len(username) > 50:
        raise AuthError("Username must be 50 characters or less")
    if not re.match(r"^[\w.-]+$", username):
        raise AuthError(
            "Username can only contain letters, numbers, underscores, dots, and hyphens"
        )
    if not email or "@" not in email:
        raise AuthError("Invalid email address")
    if len(email) > 255:
        raise AuthError("Email must be 255 characters or less")
    if not password or len(password) < 8:
        raise AuthError("Password must be at least 8 characters")
    if not re.search(r"[a-zA-Z]", password):
        raise AuthError("Password must contain at least one letter")
    if not re.search(r"[0-9]", password):
        raise AuthError("Password must contain at least one digit")


async def register_user(db: AsyncSession, username: str, email: str, password: str) -> User:
    """Register a new user.

    Returns: User (status='new', admin must activate)
    Raises: AuthError if username or email already exists
    """
    _validate_registration(username, email, password)

    # Check if username exists
    result = await db.execute(select(User).where(User.username == username))
    if result.scalar_one_or_none():
        raise AuthError("Username already exists")

    # Check if email exists
    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        raise AuthError("Email already exists")

    # Create user
    user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # Send notification emails (fire-and-forget)
    from app.services.email_service import send_admin_new_user, send_welcome_email

    send_welcome_email(user.username, user.email)
    send_admin_new_user(user.username, user.email)

    return user


async def login_user(db: AsyncSession, username: str, password: str) -> Tuple[User, str, str]:
    """Authenticate a user.

    Returns: (user, access_token, refresh_token) tuple
    Raises: AuthError if credentials are invalid
    """
    # Find user
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.password_hash):
        raise AuthError("Invalid username or password")

    if user.status != "active":
        raise AuthError(
            "Your account is pending approval. An administrator will activate it shortly."
        )

    # Update last login
    user.last_login_at = datetime.now(timezone.utc)

    # Generate access token
    access_token = create_access_token(user.id, user.username)

    # Generate refresh token and store in DB
    raw_refresh, token_hash = create_refresh_token()
    family_id = str(uuid.uuid4())
    refresh_record = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        family=family_id,
        expires_at=datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
        revoked=False,
    )
    db.add(refresh_record)
    await db.commit()

    return user, access_token, raw_refresh


async def refresh_access_token(db: AsyncSession, raw_refresh_token: str) -> Tuple[str, str]:
    """Exchange a refresh token for a new access token + refresh token (rotation).

    Implements family-based replay detection: if a revoked token is reused,
    the entire token family is revoked (theft response).

    Returns: (new_access_token, new_refresh_token)
    Raises: AuthError if token is invalid, revoked, or expired
    """
    token_hash = hash_refresh_token(raw_refresh_token)

    # Look up token in DB
    result = await db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
    token_record = result.scalar_one_or_none()

    if token_record is None:
        raise AuthError("Invalid refresh token")

    if token_record.revoked:
        # Replay detected — revoke entire family (theft response)
        await db.execute(
            update(RefreshToken)
            .where(RefreshToken.family == token_record.family)
            .values(revoked=True)
        )
        await db.commit()
        raise AuthError("Refresh token has been revoked")

    now = datetime.now(timezone.utc)
    expires_at = token_record.expires_at
    # Normalize to UTC-aware if needed
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at < now:
        raise AuthError("Refresh token has expired")

    # Fetch the user. Assign to a fresh local so mypy narrows `user` to
    # `User | None` instead of inheriting the earlier `RefreshToken` row
    # type from the reused `result` variable.
    user_result = await db.execute(select(User).where(User.id == token_record.user_id))
    user = user_result.scalar_one_or_none()
    if not user or user.status != "active":
        raise AuthError("Invalid refresh token")

    # Revoke old token
    token_record.revoked = True

    # Issue new access token
    new_access = create_access_token(user.id, user.username)

    # Issue new refresh token in same family
    raw_new_refresh, new_hash = create_refresh_token()
    new_record = RefreshToken(
        user_id=user.id,
        token_hash=new_hash,
        family=token_record.family,
        expires_at=datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
        revoked=False,
    )
    db.add(new_record)
    await db.commit()

    return new_access, raw_new_refresh


async def revoke_user_tokens(db: AsyncSession, user_id: str) -> int:
    """Revoke all non-revoked refresh tokens for a user (e.g., on logout or account lock).

    Returns: count of tokens revoked
    """
    # Count active tokens before revoking
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.revoked == False,  # noqa: E712
        )
    )
    active_tokens = result.scalars().all()
    count = len(active_tokens)

    if count > 0:
        await db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked == False,  # noqa: E712
            )
            .values(revoked=True)
        )
        await db.commit()

    return count


async def get_user_from_token(db: AsyncSession, token: str) -> Optional[User]:
    """Get user from JWT token.

    Returns: User if token is valid and user is active, None otherwise.
    Blocked or pending users are rejected even with a valid JWT.
    """
    payload = decode_access_token(token)
    if not payload:
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user and user.status != "active":
        return None
    return user


async def get_user_by_id(db: AsyncSession, user_id: str) -> Optional[User]:
    """Get user by ID."""
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()
