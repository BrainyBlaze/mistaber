# dashboard/backend/app/graphql/resolvers/auth.py
"""GraphQL resolvers for authentication."""

from typing import Optional

from strawberry.exceptions import GraphQLError

from app.db.database import AsyncSessionLocal
from app.db.models import User as UserModel
from app.graphql.types.auth import AuthPayload, RegisterResult, User
from app.services.auth_service import AuthError, get_user_from_token, login_user, register_user
from app.services.recaptcha_service import verify_recaptcha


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


async def resolve_register(
    username: str, email: str, password: str, captcha_token: str
) -> RegisterResult:
    """Register a new user (admin must activate before login)."""
    if not await verify_recaptcha(captcha_token):
        raise GraphQLError("CAPTCHA verification failed. Please try again.")

    async with AsyncSessionLocal() as db:
        try:
            await register_user(db, username, email, password)
            return RegisterResult(
                message="Thank you for registering! An administrator will review your account and contact you.",
            )
        except AuthError as e:
            raise GraphQLError(str(e))


async def resolve_login(username: str, password: str, captcha_token: str) -> AuthPayload:
    """Login user and return token."""
    if not await verify_recaptcha(captcha_token):
        raise GraphQLError("CAPTCHA verification failed. Please try again.")

    async with AsyncSessionLocal() as db:
        try:
            user, access_token, refresh_token = await login_user(db, username, password)
            return AuthPayload(
                token=access_token,
                refresh_token=refresh_token,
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
