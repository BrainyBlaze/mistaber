# dashboard/backend/tests/conftest.py
"""Pytest fixtures for dashboard backend tests."""

import os

os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-minimum-32-characters-long")

import asyncio
from typing import AsyncGenerator, Tuple
from unittest.mock import MagicMock, patch

import pytest
import pytest_asyncio
from app.db.database import Base
from app.db.models import User
from app.utils.security import create_access_token, hash_password
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

# Use in-memory SQLite for tests with StaticPool to share the same
# connection across all async sessions (in-memory SQLite is per-connection).
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def test_engine():
    """Create a test database engine with in-memory SQLite."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def test_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    TestSessionLocal = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def test_user(test_session: AsyncSession) -> User:
    """Create a test user."""
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash=hash_password("password123"),
        status="active",
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest.fixture
def test_token(test_user: User) -> str:
    """Create a JWT token for the test user."""
    return create_access_token(test_user.id, test_user.username)


@pytest_asyncio.fixture
async def auth_context(test_token: str) -> dict:
    """Create a GraphQL context with authentication."""
    return {"token": test_token}


@pytest.fixture
def mock_async_session_local(test_engine):
    """Mock AsyncSessionLocal to use test database.

    This patches the database module to use our test engine.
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
        "app.api.deps.session_key.AsyncSessionLocal",
        "app.main.AsyncSessionLocal",
        "app.services.session_cleanup.AsyncSessionLocal",
        "app.services.branch_reaper.AsyncSessionLocal",
    ]
    patches = [patch(t, TestSessionLocal) for t in targets]
    for p in patches:
        p.start()
    yield TestSessionLocal
    for p in patches:
        p.stop()


@pytest.fixture
def mock_git_service():
    """Mock git service to avoid actual git operations during tests."""
    mock_result = MagicMock()
    mock_result.success = True
    mock_result.branch_name = "test-branch"
    mock_result.worktree_path = "/tmp/test-worktree"
    mock_result.error = None

    with patch("app.graphql.resolvers.session.create_session_worktree", return_value=mock_result):
        yield mock_result


async def create_test_user_with_token(
    session: AsyncSession,
    username: str = "testuser",
    email: str = "test@example.com",
    password: str = "password123",
) -> Tuple[User, str]:
    """Helper to create a user and return (user, token)."""
    user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
        status="active",
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    token = create_access_token(user.id, user.username)
    return user, token


@pytest.fixture
def user_token_factory():
    """Expose create_test_user_with_token as a fixture for test files.

    Usage: user, token = await user_token_factory(db_session)
    """
    return create_test_user_with_token
