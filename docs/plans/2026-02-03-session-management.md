# Session Management System Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Implement persistent, multi-user session management with SQLite database, JWT authentication, and Claude Code session reconnection.

**Architecture:** GraphQL-first auth (register/login mutations) with JWT tokens injected via Strawberry context. SQLAlchemy async ORM with SQLite (swappable to Postgres). User-isolated worktrees at `.worktrees/sessions/{user_id}/{session_name}/`. Terminal reconnection via stored Claude session ID with `--resume` flag.

**Tech Stack:** SQLAlchemy 2.0 (async), aiosqlite, Alembic, bcrypt, PyJWT, Strawberry GraphQL

---

## Phase 1: Database Foundation

### Task 1.1: Add Database Dependencies

**Files:**
- Modify: `dashboard/backend/requirements.txt`

**Step 1: Add SQLAlchemy and related dependencies**

Add to `requirements.txt`:
```
sqlalchemy[asyncio]>=2.0.0
aiosqlite>=0.19.0
alembic>=1.13.0
bcrypt>=4.1.0
pyjwt>=2.8.0
```

**Step 2: Install dependencies**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && pip install -r requirements.txt`

**Step 3: Commit**

```bash
git add dashboard/backend/requirements.txt
git commit -m "deps: add SQLAlchemy, Alembic, bcrypt, PyJWT for session management"
```

---

### Task 1.2: Create Database Engine and Session Factory

**Files:**
- Create: `dashboard/backend/app/db/__init__.py`
- Create: `dashboard/backend/app/db/database.py`

**Step 1: Create db package init**

```python
# dashboard/backend/app/db/__init__.py
from .database import engine, AsyncSessionLocal, Base, get_db, init_db

__all__ = ["engine", "AsyncSessionLocal", "Base", "get_db", "init_db"]
```

**Step 2: Create database module**

```python
# dashboard/backend/app/db/database.py
"""Database configuration and session management."""

import os
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.services.git_service import get_repo_root


def get_database_url() -> str:
    """Get database URL, creating .mistaber directory if needed."""
    repo_root = get_repo_root()
    db_dir = Path(repo_root) / ".mistaber"
    db_dir.mkdir(exist_ok=True)
    db_path = db_dir / "dashboard.db"
    return f"sqlite+aiosqlite:///{db_path}"


DATABASE_URL = get_database_url()

engine = create_async_engine(
    DATABASE_URL,
    echo=os.getenv("DB_ECHO", "").lower() == "true",
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

Base = declarative_base()


async def get_db() -> AsyncSession:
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
```

**Step 3: Verify module imports**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.db import engine, Base; print('OK')"`
Expected: `OK`

**Step 4: Commit**

```bash
git add dashboard/backend/app/db/
git commit -m "feat(db): add SQLAlchemy async engine and session factory"
```

---

### Task 1.3: Create Database Models

**Files:**
- Create: `dashboard/backend/app/db/models.py`

**Step 1: Create models**

```python
# dashboard/backend/app/db/models.py
"""SQLAlchemy models for session management."""

import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship, Mapped, mapped_column

from .database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    sessions: Mapped[List["Session"]] = relationship("Session", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User {self.username}>"


class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    seif: Mapped[str] = mapped_column(String(255), nullable=False)
    phase: Mapped[str] = mapped_column(String(50), default="corpus_prep")
    status: Mapped[str] = mapped_column(String(50), default="initializing")
    branch_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    worktree_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    terminal_pid: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    claude_session_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, onupdate=datetime.utcnow, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="sessions")
    events: Mapped[List["SessionEvent"]] = relationship("SessionEvent", back_populates="session", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Session {self.name} ({self.status})>"


class SessionEvent(Base):
    __tablename__ = "session_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    session_id: Mapped[str] = mapped_column(String(36), ForeignKey("sessions.id"), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    old_value: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    new_value: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    session: Mapped["Session"] = relationship("Session", back_populates="events")

    def __repr__(self) -> str:
        return f"<SessionEvent {self.event_type} at {self.timestamp}>"
```

**Step 2: Verify models import**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.db.models import User, Session, SessionEvent; print('OK')"`
Expected: `OK`

**Step 3: Commit**

```bash
git add dashboard/backend/app/db/models.py
git commit -m "feat(db): add User, Session, SessionEvent models"
```

---

### Task 1.4: Setup Alembic Migrations

**Files:**
- Create: `dashboard/backend/alembic.ini`
- Create: `dashboard/backend/app/db/migrations/env.py`
- Create: `dashboard/backend/app/db/migrations/script.py.mako`

**Step 1: Initialize Alembic**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && alembic init app/db/migrations`

**Step 2: Update alembic.ini**

Modify `dashboard/backend/alembic.ini` - update script_location:
```ini
script_location = app/db/migrations
```

**Step 3: Update migrations/env.py**

Replace `dashboard/backend/app/db/migrations/env.py`:

```python
# dashboard/backend/app/db/migrations/env.py
import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# Import models to register them with Base
from app.db.database import Base, DATABASE_URL
from app.db import models  # noqa: F401 - imports models to register with Base

config = context.config
config.set_main_option("sqlalchemy.url", DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Run migrations in 'online' mode with async engine."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

**Step 4: Generate initial migration**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && alembic revision --autogenerate -m "initial schema"`
Expected: Creates migration file in `app/db/migrations/versions/`

**Step 5: Apply migration**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && alembic upgrade head`
Expected: `INFO  [alembic.runtime.migration] Running upgrade  -> xxx, initial schema`

**Step 6: Verify tables created**

Run: `sqlite3 /home/dev/projects/mistaber/.worktrees/dashboard-finalization/.mistaber/dashboard.db ".tables"`
Expected: `alembic_version  session_events   sessions         users`

**Step 7: Commit**

```bash
git add dashboard/backend/alembic.ini dashboard/backend/app/db/migrations/
git commit -m "feat(db): setup Alembic migrations with initial schema"
```

---

## Phase 2: Authentication System

### Task 2.1: Create Security Utilities

**Files:**
- Create: `dashboard/backend/app/utils/__init__.py`
- Create: `dashboard/backend/app/utils/security.py`

**Step 1: Create utils package**

```python
# dashboard/backend/app/utils/__init__.py
from .security import hash_password, verify_password, create_access_token, decode_access_token

__all__ = ["hash_password", "verify_password", "create_access_token", "decode_access_token"]
```

**Step 2: Create security module**

```python
# dashboard/backend/app/utils/security.py
"""Security utilities for password hashing and JWT tokens."""

import os
from datetime import datetime, timedelta
from typing import Optional

import bcrypt
import jwt

# Secret key - in production, use environment variable
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "mistaber-dev-secret-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 7


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


def create_access_token(user_id: str, username: str, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    if expires_delta is None:
        expires_delta = timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)

    expire = datetime.utcnow() + expires_delta
    payload = {
        "sub": user_id,
        "username": username,
        "exp": expire,
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT access token.

    Returns payload dict with 'sub' (user_id) and 'username' if valid.
    Returns None if token is invalid or expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
```

**Step 3: Test security functions**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "
from app.utils.security import hash_password, verify_password, create_access_token, decode_access_token
h = hash_password('test123')
assert verify_password('test123', h)
assert not verify_password('wrong', h)
t = create_access_token('user-1', 'testuser')
d = decode_access_token(t)
assert d['sub'] == 'user-1'
assert d['username'] == 'testuser'
print('OK')
"`
Expected: `OK`

**Step 4: Commit**

```bash
git add dashboard/backend/app/utils/
git commit -m "feat(auth): add password hashing and JWT utilities"
```

---

### Task 2.2: Create Auth Service

**Files:**
- Create: `dashboard/backend/app/services/auth_service.py`

**Step 1: Create auth service**

```python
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
```

**Step 2: Verify import**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.services.auth_service import register_user, login_user, get_user_from_token; print('OK')"`
Expected: `OK`

**Step 3: Commit**

```bash
git add dashboard/backend/app/services/auth_service.py
git commit -m "feat(auth): add auth service with register, login, token verification"
```

---

### Task 2.3: Create GraphQL Auth Types

**Files:**
- Create: `dashboard/backend/app/graphql/types/auth.py`
- Modify: `dashboard/backend/app/graphql/types/__init__.py`

**Step 1: Create auth types**

```python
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
```

**Step 2: Update types __init__.py**

Add to `dashboard/backend/app/graphql/types/__init__.py`:
```python
from .auth import User, AuthPayload, RegisterInput, LoginInput
```

**Step 3: Commit**

```bash
git add dashboard/backend/app/graphql/types/
git commit -m "feat(auth): add GraphQL auth types (User, AuthPayload)"
```

---

### Task 2.4: Create GraphQL Auth Resolver

**Files:**
- Create: `dashboard/backend/app/graphql/resolvers/auth.py`

**Step 1: Create auth resolver**

```python
# dashboard/backend/app/graphql/resolvers/auth.py
"""GraphQL resolvers for authentication."""

from typing import Optional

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
            raise Exception(str(e))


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
            raise Exception(str(e))


async def resolve_me(token: Optional[str]) -> Optional[User]:
    """Get current user from token."""
    if not token:
        return None

    async with AsyncSessionLocal() as db:
        user = await get_user_from_token(db, token)
        if user:
            return _user_model_to_type(user)
        return None
```

**Step 2: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/auth.py
git commit -m "feat(auth): add GraphQL auth resolvers"
```

---

### Task 2.5: Update GraphQL Schema with Auth

**Files:**
- Modify: `dashboard/backend/app/graphql/schema.py`

**Step 1: Add auth imports and context**

Add at top of `dashboard/backend/app/graphql/schema.py`:
```python
from typing import Optional
from strawberry.types import Info
from app.graphql.types.auth import User, AuthPayload
from app.graphql.resolvers.auth import resolve_register, resolve_login, resolve_me
```

**Step 2: Add auth query**

Add to `Query` class:
```python
@strawberry.field
def me(self, info: Info) -> Optional[User]:
    """Get current authenticated user."""
    token = info.context.get("token")
    import asyncio
    return asyncio.get_event_loop().run_until_complete(resolve_me(token))
```

**Step 3: Add auth mutations**

Add to `Mutation` class:
```python
@strawberry.mutation
async def register(self, username: str, email: str, password: str) -> AuthPayload:
    """Register a new user account."""
    return await resolve_register(username, email, password)

@strawberry.mutation
async def login(self, username: str, password: str) -> AuthPayload:
    """Login and get access token."""
    return await resolve_login(username, password)
```

**Step 4: Commit**

```bash
git add dashboard/backend/app/graphql/schema.py
git commit -m "feat(auth): add auth mutations to GraphQL schema"
```

---

### Task 2.6: Add Auth Context to FastAPI

**Files:**
- Modify: `dashboard/backend/app/main.py`

**Step 1: Add context getter function**

Add after imports in `dashboard/backend/app/main.py`:
```python
from starlette.requests import Request
from starlette.websockets import WebSocket


async def get_context(request: Request = None, websocket: WebSocket = None) -> dict:
    """Extract authentication token from request headers."""
    context = {"token": None, "current_user": None}

    # Get token from HTTP request
    if request:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            context["token"] = auth_header[7:]

    # Get token from WebSocket query params
    if websocket:
        token = websocket.query_params.get("token")
        if token:
            context["token"] = token

    return context
```

**Step 2: Update GraphQL router**

Replace the GraphQL router setup:
```python
graphql_app = GraphQLRouter(schema, context_getter=get_context)
```

**Step 3: Verify server starts**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && timeout 5 uvicorn app.main:app --port 8002 2>&1 || true`
Expected: Server starts without errors

**Step 4: Test auth mutations**

Run: `curl -X POST http://localhost:8001/graphql -H "Content-Type: application/json" -d '{"query": "mutation { register(username: \"testuser\", email: \"test@test.com\", password: \"test123\") { token user { username } } }"}'`
Expected: Returns token and user object

**Step 5: Commit**

```bash
git add dashboard/backend/app/main.py
git commit -m "feat(auth): add auth context getter to GraphQL router"
```

---

## Phase 3: Session Persistence

### Task 3.1: Create Session Service

**Files:**
- Create: `dashboard/backend/app/services/session_service.py`

**Step 1: Create session service**

```python
# dashboard/backend/app/services/session_service.py
"""Session management service with SQLAlchemy persistence."""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Session, SessionEvent, User


class SessionService:
    """Service for managing encoding sessions."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(
        self,
        user_id: str,
        name: str,
        seif: str,
        branch_name: Optional[str] = None,
        worktree_path: Optional[str] = None,
    ) -> Session:
        """Create a new session."""
        session = Session(
            user_id=user_id,
            name=name,
            seif=seif,
            branch_name=branch_name,
            worktree_path=worktree_path,
            status="initializing",
        )
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)

        # Log creation event
        await self._log_event(session.id, "CREATED", new_value={"name": name, "seif": seif})

        return session

    async def get_session(self, session_id: str) -> Optional[Session]:
        """Get session by ID."""
        result = await self.db.execute(
            select(Session)
            .where(Session.id == session_id)
            .options(selectinload(Session.events))
        )
        return result.scalar_one_or_none()

    async def get_user_sessions(self, user_id: str) -> List[Session]:
        """Get all sessions for a user."""
        result = await self.db.execute(
            select(Session)
            .where(Session.user_id == user_id)
            .order_by(Session.created_at.desc())
        )
        return list(result.scalars().all())

    async def update_session(
        self,
        session_id: str,
        **kwargs
    ) -> Optional[Session]:
        """Update session fields."""
        session = await self.get_session(session_id)
        if not session:
            return None

        old_values = {}
        new_values = {}

        for key, value in kwargs.items():
            if hasattr(session, key):
                old_values[key] = getattr(session, key)
                setattr(session, key, value)
                new_values[key] = value

        session.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(session)

        # Log update event
        if new_values:
            event_type = "STATUS_CHANGED" if "status" in new_values else "UPDATED"
            if "phase" in new_values:
                event_type = "PHASE_CHANGED"
            await self._log_event(session_id, event_type, old_value=old_values, new_value=new_values)

        return session

    async def update_terminal_info(
        self,
        session_id: str,
        terminal_pid: Optional[int] = None,
        claude_session_id: Optional[str] = None,
    ) -> Optional[Session]:
        """Update terminal-related fields."""
        return await self.update_session(
            session_id,
            terminal_pid=terminal_pid,
            claude_session_id=claude_session_id,
        )

    async def set_session_ready(self, session_id: str) -> Optional[Session]:
        """Mark session as ready."""
        return await self.update_session(session_id, status="ready")

    async def set_session_error(self, session_id: str, error_message: str) -> Optional[Session]:
        """Mark session as error with message."""
        return await self.update_session(session_id, status="error", error_message=error_message)

    async def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        session = await self.get_session(session_id)
        if not session:
            return False

        await self.db.delete(session)
        await self.db.commit()
        return True

    async def _log_event(
        self,
        session_id: str,
        event_type: str,
        old_value: Optional[dict] = None,
        new_value: Optional[dict] = None,
        metadata: Optional[dict] = None,
    ) -> SessionEvent:
        """Log a session event."""
        event = SessionEvent(
            session_id=session_id,
            event_type=event_type,
            old_value=old_value,
            new_value=new_value,
            metadata=metadata,
        )
        self.db.add(event)
        await self.db.commit()
        return event

    async def log_terminal_event(
        self,
        session_id: str,
        event_type: str,
        metadata: Optional[dict] = None,
    ) -> SessionEvent:
        """Log terminal-related event (STARTED, CRASHED, RESTARTED, etc.)."""
        return await self._log_event(session_id, f"TERMINAL_{event_type}", metadata=metadata)
```

**Step 2: Verify import**

Run: `cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.services.session_service import SessionService; print('OK')"`
Expected: `OK`

**Step 3: Commit**

```bash
git add dashboard/backend/app/services/session_service.py
git commit -m "feat(session): add SessionService with SQLAlchemy persistence"
```

---

### Task 3.2: Update Git Service for User Isolation

**Files:**
- Modify: `dashboard/backend/app/services/git_service.py`

**Step 1: Update create_session_worktree function**

Update `create_session_worktree` to accept `user_id` parameter and create path at `.worktrees/sessions/{user_id}/{session_name}`:

```python
def create_session_worktree(session_name: str, user_id: str) -> WorktreeInfo:
    """Create a git worktree for an encoding session.

    Args:
        session_name: Human-readable session name (e.g., "YD 87:3")
        user_id: User ID for isolation

    Creates:
        - Git branch: session/{user_id}/{sanitized_name}
        - Worktree at: .worktrees/sessions/{user_id}/{sanitized_name}/
    """
    repo_root = get_repo_root()

    # Sanitize session name for git branch
    sanitized = re.sub(r'[^a-zA-Z0-9_-]', '_', session_name)

    branch_name = f"session/{user_id}/{sanitized}"
    worktree_path = os.path.join(repo_root, ".worktrees", "sessions", user_id, sanitized)

    # ... rest of function unchanged, just use updated branch_name and worktree_path
```

**Step 2: Update remove_session_worktree similarly**

Add `user_id` parameter to construct correct path.

**Step 3: Commit**

```bash
git add dashboard/backend/app/services/git_service.py
git commit -m "feat(git): add user_id isolation to worktree paths"
```

---

### Task 3.3: Update Session Resolver to Use Database

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/session.py`

**Step 1: Refactor to use SessionService**

Replace in-memory `_session_store` with SQLAlchemy calls via `SessionService`. Add user context checks to ensure users only see their own sessions.

Key changes:
- Remove `_session_store` dict
- Add `get_current_user_id(info: Info)` helper
- Update `get_sessions()` to filter by user_id
- Update `create_session()` to use `SessionService` and pass user_id to git_service
- Add user ownership validation to `get_session()`, `delete_session()`, etc.

**Step 2: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/session.py
git commit -m "refactor(session): use SQLAlchemy via SessionService"
```

---

### Task 3.4: Add Claude Session ID Capture

**Files:**
- Modify: `dashboard/backend/app/services/terminal_manager.py`

**Step 1: Add session ID capture method**

Add to `TerminalManager` class:

```python
import re
import asyncio

async def capture_claude_session_id(self, session_id: str, timeout: float = 15.0) -> Optional[str]:
    """Read terminal output looking for Claude session ID.

    Claude outputs session info on startup. Look for pattern like:
    "Session: abc123-def456-..."
    """
    pattern = re.compile(r'(?:Session|session):\s*([a-f0-9-]{36})', re.IGNORECASE)
    start_time = asyncio.get_event_loop().time()
    buffer = b""

    while (asyncio.get_event_loop().time() - start_time) < timeout:
        data = await self.read_async(session_id)
        if data:
            buffer += data
            text = buffer.decode("utf-8", errors="ignore")
            match = pattern.search(text)
            if match:
                return match.group(1)
        await asyncio.sleep(0.1)

    return None
```

**Step 2: Commit**

```bash
git add dashboard/backend/app/services/terminal_manager.py
git commit -m "feat(terminal): add Claude session ID capture"
```

---

### Task 3.5: Add Terminal Reconnection to WebSocket Handler

**Files:**
- Modify: `dashboard/backend/app/main.py`

**Step 1: Update session terminal WebSocket handler**

Add logic to:
1. Verify user owns the session
2. Check if terminal PID is alive
3. If dead and claude_session_id exists, respawn with `--resume`
4. Log TERMINAL_RESTARTED event

```python
@app.websocket("/ws/terminal/{session_id}")
async def session_terminal_websocket(websocket: WebSocket, session_id: str, token: str = None):
    """WebSocket endpoint for a specific session's terminal."""
    # Verify auth
    if not token:
        await websocket.close(code=4001, reason="Token required")
        return

    async with AsyncSessionLocal() as db:
        user = await get_user_from_token(db, token)
        if not user:
            await websocket.close(code=4001, reason="Invalid token")
            return

        # Get session and verify ownership
        service = SessionService(db)
        session = await service.get_session(session_id)
        if not session or session.user_id != user.id:
            await websocket.close(code=4004, reason="Session not found")
            return

        terminal_id = f"session-{session_id}"

        # Check if terminal is alive, respawn if needed
        if not terminal_manager.is_alive(terminal_id):
            # Respawn terminal
            terminal_manager.spawn_shell(
                session_id=terminal_id,
                command="bash",
                cwd=session.worktree_path,
            )

            # Start Claude with --resume if we have session ID
            if session.claude_session_id:
                cmd = f"claude --dangerously-skip-permissions --resume {session.claude_session_id}\n"
            else:
                cmd = "claude --dangerously-skip-permissions\n"

            terminal_manager.write(terminal_id, cmd.encode())
            await service.log_terminal_event(session_id, "RESTARTED")

        # ... rest of WebSocket handling
```

**Step 2: Commit**

```bash
git add dashboard/backend/app/main.py
git commit -m "feat(ws): add terminal reconnection with Claude --resume"
```

---

## Phase 4: Frontend Auth

### Task 4.1: Create Auth Store

**Files:**
- Create: `dashboard/frontend/src/stores/authStore.ts`

**Step 1: Create Zustand auth store**

```typescript
// dashboard/frontend/src/stores/authStore.ts
import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface User {
  id: string
  username: string
  email: string
}

interface AuthState {
  token: string | null
  user: User | null
  isAuthenticated: boolean
  setAuth: (token: string, user: User) => void
  clearAuth: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      user: null,
      isAuthenticated: false,
      setAuth: (token, user) => set({ token, user, isAuthenticated: true }),
      clearAuth: () => set({ token: null, user: null, isAuthenticated: false }),
    }),
    {
      name: 'auth-storage',
    }
  )
)
```

**Step 2: Commit**

```bash
git add dashboard/frontend/src/stores/authStore.ts
git commit -m "feat(auth): add Zustand auth store with persistence"
```

---

### Task 4.2: Update GraphQL Client with Auth Header

**Files:**
- Modify: `dashboard/frontend/src/lib/graphql-client.ts`

**Step 1: Add auth header injection**

```typescript
// Update executeQuery to include Authorization header
import { useAuthStore } from '@/stores/authStore'

export async function executeQuery<T>(
  query: string,
  variables?: Record<string, unknown>
): Promise<T> {
  const token = useAuthStore.getState().token
  const headers: Record<string, string> = {}

  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  return await graphqlClient.request<T>(query, variables, headers)
}
```

**Step 2: Commit**

```bash
git add dashboard/frontend/src/lib/graphql-client.ts
git commit -m "feat(auth): inject Authorization header in GraphQL client"
```

---

### Task 4.3: Create Auth Page

**Files:**
- Create: `dashboard/frontend/src/pages/AuthPage.tsx`

**Step 1: Create login/register page**

```typescript
// dashboard/frontend/src/pages/AuthPage.tsx
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { executeQuery } from '@/lib/graphql-client'

const LOGIN_MUTATION = `
  mutation Login($username: String!, $password: String!) {
    login(username: $username, password: $password) {
      token
      user { id username email }
    }
  }
`

const REGISTER_MUTATION = `
  mutation Register($username: String!, $email: String!, $password: String!) {
    register(username: $username, email: $email, password: $password) {
      token
      user { id username email }
    }
  }
`

export function AuthPage() {
  const [isLogin, setIsLogin] = useState(true)
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const { setAuth } = useAuthStore()
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      if (isLogin) {
        const result = await executeQuery<{ login: { token: string; user: any } }>(
          LOGIN_MUTATION,
          { username, password }
        )
        setAuth(result.login.token, result.login.user)
      } else {
        const result = await executeQuery<{ register: { token: string; user: any } }>(
          REGISTER_MUTATION,
          { username, email, password }
        )
        setAuth(result.register.token, result.register.user)
      }
      navigate('/')
    } catch (err: any) {
      setError(err.message || 'Authentication failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-background">
      <div className="w-full max-w-md p-8 space-y-6 bg-card rounded-lg border">
        <h1 className="text-2xl font-bold text-center">
          {isLogin ? 'Login' : 'Register'}
        </h1>

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />

          {!isLogin && (
            <Input
              type="email"
              placeholder="Email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          )}

          <Input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />

          {error && <p className="text-red-500 text-sm">{error}</p>}

          <Button type="submit" className="w-full" disabled={loading}>
            {loading ? 'Loading...' : isLogin ? 'Login' : 'Register'}
          </Button>
        </form>

        <p className="text-center text-sm text-muted-foreground">
          {isLogin ? "Don't have an account? " : "Already have an account? "}
          <button
            type="button"
            className="text-primary hover:underline"
            onClick={() => setIsLogin(!isLogin)}
          >
            {isLogin ? 'Register' : 'Login'}
          </button>
        </p>
      </div>
    </div>
  )
}
```

**Step 2: Commit**

```bash
git add dashboard/frontend/src/pages/AuthPage.tsx
git commit -m "feat(auth): add login/register page"
```

---

### Task 4.4: Create Auth Guard Component

**Files:**
- Create: `dashboard/frontend/src/components/AuthGuard.tsx`

**Step 1: Create auth guard**

```typescript
// dashboard/frontend/src/components/AuthGuard.tsx
import { ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'

interface AuthGuardProps {
  children: ReactNode
}

export function AuthGuard({ children }: AuthGuardProps) {
  const { isAuthenticated } = useAuthStore()
  const location = useLocation()

  if (!isAuthenticated) {
    return <Navigate to="/auth" state={{ from: location }} replace />
  }

  return <>{children}</>
}
```

**Step 2: Commit**

```bash
git add dashboard/frontend/src/components/AuthGuard.tsx
git commit -m "feat(auth): add AuthGuard component for protected routes"
```

---

### Task 4.5: Update App Router with Auth

**Files:**
- Modify: `dashboard/frontend/src/App.tsx` or router config

**Step 1: Add auth routes**

Wrap main app with `AuthGuard`, add `/auth` route for `AuthPage`.

**Step 2: Commit**

```bash
git add dashboard/frontend/src/
git commit -m "feat(auth): integrate auth routes and guards"
```

---

## Phase 5: Frontend Session Updates

### Task 5.1: Update Terminal Component for Reconnection

**Files:**
- Modify: `dashboard/frontend/src/components/Terminal/Terminal.tsx`

**Step 1: Add token to WebSocket URL**

```typescript
// Get token from auth store
const token = useAuthStore.getState().token

// Include token in WebSocket URL
const wsUrl = `ws://${apiUrl.hostname}:${apiUrl.port}${wsPath}?token=${token}`
```

**Step 2: Commit**

```bash
git add dashboard/frontend/src/components/Terminal/Terminal.tsx
git commit -m "feat(terminal): add auth token to WebSocket connection"
```

---

### Task 5.2: Update Sessions Panel for Auto-Connect

**Files:**
- Modify: `dashboard/frontend/src/components/Sidebar/SessionsPanel.tsx`

**Step 1: Make session click trigger terminal connection**

The Terminal component already receives `sessionId` prop and auto-connects. Ensure clicking a session in the panel updates the active session store, which propagates to Terminal.

**Step 2: Commit**

```bash
git add dashboard/frontend/src/components/Sidebar/SessionsPanel.tsx
git commit -m "feat(session): auto-connect terminal on session select"
```

---

## Verification Checklist

After all phases complete:

1. **Database tables exist:**
   ```bash
   sqlite3 .mistaber/dashboard.db ".tables"
   # → alembic_version session_events sessions users
   ```

2. **User registration works:**
   ```bash
   curl -X POST http://localhost:8001/graphql \
     -H "Content-Type: application/json" \
     -d '{"query": "mutation { register(username: \"test\", email: \"t@t.com\", password: \"p\") { token } }"}'
   ```

3. **Session creation with auth:**
   ```bash
   curl -X POST http://localhost:8001/graphql \
     -H "Authorization: Bearer <token>" \
     -H "Content-Type: application/json" \
     -d '{"query": "mutation { createSession(name: \"Test\") { id worktreePath } }"}'
   ```

4. **Multi-user isolation:**
   - User A's sessions at `.worktrees/sessions/{user_a_id}/`
   - User B's sessions at `.worktrees/sessions/{user_b_id}/`
   - Each user only sees their own sessions

5. **Terminal reconnection:**
   - Create session, Claude starts
   - Refresh page, click session → reconnects
   - Kill Claude process, click session → restarts with `--resume`

---

**End of Plan**
