# dashboard/backend/app/db/database.py
"""Database configuration and session management."""

import os
from collections.abc import AsyncGenerator
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.services.git_service import get_repo_root


def get_database_url() -> str:
    """Get database URL from environment, falling back to local SQLite."""
    url = os.environ.get("DATABASE_URL")
    if url:
        # Normalize scheme: DigitalOcean provides postgresql:// but we need asyncpg
        if url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        # asyncpg uses ssl= instead of sslmode=
        url = url.replace("sslmode=require", "ssl=require")
        return url
    # Local dev fallback: SQLite in .mistaber/
    try:
        repo_root = get_repo_root()
        db_dir = Path(repo_root) / ".mistaber"
    except RuntimeError:
        # No git repo (e.g. Docker container) — use home dir
        db_dir = Path.home() / ".mistaber"
    db_dir.mkdir(exist_ok=True)
    db_path = db_dir / "dashboard.db"
    return f"sqlite+aiosqlite:///{db_path}"


DATABASE_URL = get_database_url()

db_echo = os.getenv("DB_ECHO", "").lower() == "true"
if db_echo and "postgresql" in DATABASE_URL:
    import logging as _logging

    _logging.getLogger(__name__).warning("DB_ECHO disabled for PostgreSQL (production safety)")
    db_echo = False

engine = create_async_engine(
    DATABASE_URL,
    echo=db_echo,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Project-wide SQLAlchemy 2.0 declarative base.

    Defined as a concrete class (rather than the legacy
    `declarative_base()` helper) so mypy treats it as a type and
    every model can subclass `Base` without triggering
    `[valid-type]` / `[misc]` errors.
    """

    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
