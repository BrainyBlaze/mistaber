# dashboard/backend/app/services/auth_service.py
"""Authentication service for user management."""

import re
from datetime import datetime, timezone
from typing import Optional, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.utils.security import (
    create_access_token,
    decode_access_token,
    hash_password,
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


async def login_user(db: AsyncSession, username: str, password: str) -> Tuple[User, str]:
    """Authenticate a user.

    Returns: (user, token) tuple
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
    await db.commit()

    # Generate token
    token = create_access_token(user.id, user.username)

    return user, token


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
