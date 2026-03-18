# dashboard/backend/app/graphql/types/auth.py
"""GraphQL types for authentication."""

from datetime import datetime
from typing import Optional

import strawberry


@strawberry.type
class User:
    """Authenticated user."""

    id: str
    username: str
    email: str
    status: str
    created_at: datetime
    last_login_at: Optional[datetime] = None


@strawberry.type
class AuthPayload:
    """Response from auth mutations."""

    token: str
    refresh_token: str
    user: User


@strawberry.type
class RegisterResult:
    """Response from register mutation (no token — admin must activate)."""

    message: str


@strawberry.input
class RegisterInput:
    """Input for user registration."""

    username: str
    email: str
    password: str


@strawberry.input
class LoginInput:
    """Input for user login."""

    username: str
    password: str
