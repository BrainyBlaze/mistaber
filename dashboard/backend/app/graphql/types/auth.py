# dashboard/backend/app/graphql/types/auth.py
"""GraphQL types for authentication."""

import strawberry
from datetime import datetime
from typing import Optional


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
    user: User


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
