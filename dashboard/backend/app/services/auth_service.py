# dashboard/backend/app/services/auth_service.py
"""Authentication service for user management."""

from datetime import datetime
from typing import Optional, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.utils.security import hash_password, verify_password, create_access_token, decode_access_token


class AuthError(Exception):
    """Authentication error."""
    pass


async def register_user(
    db: AsyncSession,
    username: str,
    email: str,
    password: str
) -> Tuple[User, str]:
    """Register a new user.

    Returns: (user, token) tuple
    Raises: AuthError if username or email already exists
    """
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

    # Generate token
    token = create_access_token(user.id, user.username)

    return user, token


async def login_user(
    db: AsyncSession,
    username: str,
    password: str
) -> Tuple[User, str]:
    """Authenticate a user.

    Returns: (user, token) tuple
    Raises: AuthError if credentials are invalid
    """
    # Find user
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.password_hash):
        raise AuthError("Invalid username or password")

    # Update last login
    user.last_login_at = datetime.utcnow()
    await db.commit()

    # Generate token
    token = create_access_token(user.id, user.username)

    return user, token


async def get_user_from_token(db: AsyncSession, token: str) -> Optional[User]:
    """Get user from JWT token.

    Returns: User if token is valid, None otherwise
    """
    payload = decode_access_token(token)
    if not payload:
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None

    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: str) -> Optional[User]:
    """Get user by ID."""
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()
