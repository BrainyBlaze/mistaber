# dashboard/backend/app/graphql/resolvers/auth.py
"""GraphQL resolvers for authentication."""

from typing import Optional

from strawberry.exceptions import GraphQLError

from app.db.database import AsyncSessionLocal
from app.db.models import User as UserModel
from app.services.auth_service import register_user, login_user, get_user_from_token, AuthError
from app.graphql.types.auth import User, AuthPayload


def _user_model_to_type(user: UserModel) -> User:
    """Convert SQLAlchemy User model to GraphQL User type."""
    return User(
        id=user.id,
        username=user.username,
        email=user.email,
        status=user.status,
        created_at=user.created_at,
        last_login_at=user.last_login_at,
    )


async def resolve_register(username: str, email: str, password: str) -> AuthPayload:
    """Register a new user."""
    async with AsyncSessionLocal() as db:
        try:
            user, token = await register_user(db, username, email, password)
            return AuthPayload(
                token=token,
                user=_user_model_to_type(user),
            )
        except AuthError as e:
            raise GraphQLError(str(e))


async def resolve_login(username: str, password: str) -> AuthPayload:
    """Login user and return token."""
    async with AsyncSessionLocal() as db:
        try:
            user, token = await login_user(db, username, password)
            return AuthPayload(
                token=token,
                user=_user_model_to_type(user),
            )
        except AuthError as e:
            raise GraphQLError(str(e))


async def resolve_me(token: Optional[str]) -> Optional[User]:
    """Get current user from token."""
    if not token:
        return None

    async with AsyncSessionLocal() as db:
        user = await get_user_from_token(db, token)
        if user:
            return _user_model_to_type(user)
        return None
