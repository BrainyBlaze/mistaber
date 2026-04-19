# dashboard/backend/app/main.py
"""FastAPI application entry point."""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.websockets import WebSocket
from strawberry.fastapi import GraphQLRouter

from app.api.auth_routes import router as auth_router
from app.api.session_state import router as session_state_router
from app.db.database import AsyncSessionLocal
from app.graphql.schema import schema
from app.middleware.rate_limit import GraphQLRateLimitMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.middleware.session_rate_limit import require_rate_limit
from app.services.auth_service import get_user_from_token
from app.services.session_service import SessionService
from app.services.terminal_manager import terminal_manager

logger = logging.getLogger(__name__)

# Validate JWT secret in production
_db_url = os.environ.get("DATABASE_URL", "")
_jwt_secret = os.environ.get("JWT_SECRET_KEY", "")
if "postgresql" in _db_url:
    if _jwt_secret in ("changeme", "") or len(_jwt_secret) < 32:
        print(
            "FATAL: JWT_SECRET_KEY must be at least 32 characters in production. "
            "Generate one with: openssl rand -hex 32",
            file=sys.stderr,
        )
        sys.exit(1)


async def get_context(
    request: Request = None,  # type: ignore[assignment]
    websocket: WebSocket = None,  # type: ignore[assignment]
) -> dict:
    """Extract and validate authentication token from request headers.

    Only sets context["token"] if the JWT signature and expiry are valid.
    """
    from app.utils.security import decode_access_token

    context: dict[str, object] = {"token": None, "current_user": None}
    raw_token: Optional[str] = None

    # Get token from HTTP request
    if request:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            raw_token = auth_header[7:]

    # Get token from WebSocket query params
    if websocket:
        token = websocket.query_params.get("token")
        if token:
            raw_token = token

    # Validate JWT before exposing to resolvers
    if raw_token:
        payload = decode_access_token(raw_token)
        if payload:
            context["token"] = raw_token
            context["current_user"] = payload

    return context


app = FastAPI(
    title="Mistaber Dashboard API",
    description="GraphQL API for the Mistaber validation dashboard",
    version="1.0.0",
)

# Security headers middleware (outermost — runs on every response)
app.add_middleware(SecurityHeadersMiddleware)

# Rate limiting middleware (added before CORS so it runs first)
app.add_middleware(GraphQLRateLimitMiddleware)

# CORS middleware for frontend access
_default_origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://localhost:5176",
    "http://localhost:5177",
    "http://localhost:5178",
    "http://localhost:5179",
    "http://localhost:3000",
]
_cors_origins = os.environ.get("CORS_ORIGINS")
cors_origins = [o.strip() for o in _cors_origins.split(",")] if _cors_origins else _default_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=3600,
)

# Mount REST API router for agent hooks/skills
app.include_router(session_state_router, prefix="/api/session")

# v1 API-key mount for agents (same router, API-key auth enforced per-mount)
app.include_router(
    session_state_router,
    prefix="/api/v1/session",
    dependencies=[Depends(require_rate_limit())],
)

# Mount auth router (refresh, revoke)
app.include_router(auth_router)

# Mount GraphQL router
graphql_app = GraphQLRouter(schema, context_getter=get_context)  # type: ignore[arg-type]
app.include_router(graphql_app, prefix="/graphql")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "version": "1.0.0"}


# Track the active WebSocket per terminal so that when a second tab connects
# to the same session, the first tab gets a clean close ("last writer wins").
_active_websockets: dict[str, WebSocket] = {}


async def _handle_terminal_websocket(
    websocket: WebSocket, terminal_id: str, *, persist: bool = False, reattach: bool = False
):
    """WebSocket read/write loop piping between browser and PTY handle.

    Args:
        persist: If True, keep the PTY alive on disconnect (for session
                 terminals that survive browser refreshes). If False,
                 kill the process on disconnect (for shared terminals).
    """
    # Evict previous WebSocket for this terminal (second-tab guard).
    old_ws = _active_websockets.pop(terminal_id, None)
    if old_ws is not None:
        logger.info(f"Evicting previous WebSocket for {terminal_id}")
        try:
            await old_ws.close(code=4009, reason="Session opened in another tab")
        except Exception:
            pass  # already closed

    _active_websockets[terminal_id] = websocket

    # On reattach, the frontend sends resize with the same dimensions the PTY
    # already has.  Claude's ink renderer receives SIGWINCH, sees no actual
    # size change, and skips the redraw — leaving the new xterm blank.
    # Fix: on the first resize after reattach, briefly shrink by 1 row so
    # the subsequent real resize is an actual change that forces a repaint.
    needs_jiggle = reattach

    running = True

    async def read_output():
        while running:
            data = await terminal_manager.read_async(terminal_id)
            if data:
                try:
                    await websocket.send_bytes(data)
                except Exception:
                    break
            else:
                await asyncio.sleep(0.01)

    read_task = asyncio.create_task(read_output())

    try:
        while True:
            message = await websocket.receive()
            if message["type"] == "websocket.disconnect":
                break

            if "text" in message:
                text = message["text"]
                # Try to parse as JSON for control messages (resize)
                try:
                    data = json.loads(text)
                    if isinstance(data, dict) and data.get("type") == "resize":
                        rows, cols = data["rows"], data["cols"]
                        if needs_jiggle:
                            # Shrink by 1 row so the real resize is a change
                            terminal_manager.resize(terminal_id, max(rows - 1, 1), cols)
                            await asyncio.sleep(0.05)
                            needs_jiggle = False
                        terminal_manager.resize(terminal_id, rows, cols)
                        continue
                except (json.JSONDecodeError, TypeError):
                    pass
                # Raw terminal input
                terminal_manager.write(terminal_id, text.encode())
            elif "bytes" in message:
                terminal_manager.write(terminal_id, message["bytes"])
    except Exception as e:
        logger.exception(f"WebSocket error for terminal {terminal_id}: {e}")
    finally:
        running = False
        read_task.cancel()
        try:
            await read_task
        except asyncio.CancelledError:
            pass
        # Only remove from tracking if we are still the active WebSocket
        # (avoid clearing a newer connection's entry).
        if _active_websockets.get(terminal_id) is websocket:
            _active_websockets.pop(terminal_id, None)
        if persist:
            logger.info(f"WebSocket disconnected for {terminal_id}, PTY kept alive")
        else:
            terminal_manager.detach(terminal_id)


@app.websocket("/ws/terminal")
async def terminal_websocket(websocket: WebSocket, token: Optional[str] = None):
    """WebSocket endpoint for shared terminal (requires authentication)."""
    if not token:
        await websocket.close(code=4001, reason="Token required")
        return

    async with AsyncSessionLocal() as db:
        user = await get_user_from_token(db, token)
        if not user:
            await websocket.close(code=4001, reason="Invalid token")
            return

    await websocket.accept()

    terminal_id = "shared-terminal"

    # Ensure session exists, create attach handle
    terminal_manager.ensure_session(terminal_id)
    terminal_manager.create_attach(terminal_id)

    await _handle_terminal_websocket(websocket, terminal_id)


async def _persist_claude_session_id(session_id: str, claude_session_id: str):
    """Persist the assigned Claude session ID to the database."""
    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        await service.update_terminal_info(session_id, claude_session_id=claude_session_id)
    logger.info(f"Persisted Claude session ID {claude_session_id} for session {session_id}")


async def build_session_env(
    user,
    session_id: str,
    worktree_path: str,
) -> dict[str, str]:
    """Build the env dict injected into a spawned session's Claude process.

    Auth mode is controlled by MISTABER_AUTH_MODE:
    - api_key (default): mint a per-session API key, inject as MISTABER_API_KEY.
    - jwt: legacy — mint JWT + refresh token, inject as MISTABER_API_TOKEN +
      MISTABER_REFRESH_TOKEN. Used as rollback path through PRs #1-#3.
    """
    import uuid as _uuid

    base = {
        "MISTABER_SESSION_ID": session_id,
        "MISTABER_API_BASE": os.environ.get("MISTABER_API_BASE", "http://localhost:8001"),
        "WORKTREE_PATH": worktree_path or "",
    }

    mode = os.environ.get("MISTABER_AUTH_MODE", "api_key").strip().lower()

    if mode == "jwt":
        # Legacy rollback path — mint JWT + refresh token pair.
        from app.db.models import RefreshToken
        from app.utils.security import (
            REFRESH_TOKEN_EXPIRE_DAYS,
            create_access_token,
            create_refresh_token,
        )

        api_token = create_access_token(user.id, user.username)
        raw_refresh, hashed_refresh = create_refresh_token()
        family_id = str(_uuid.uuid4())
        async with AsyncSessionLocal() as db:
            db.add(
                RefreshToken(
                    user_id=user.id,
                    token_hash=hashed_refresh,
                    family=family_id,
                    expires_at=datetime.now(timezone.utc)
                    + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
                )
            )
            await db.commit()

        base["MISTABER_API_TOKEN"] = api_token
        base["MISTABER_REFRESH_TOKEN"] = raw_refresh
        return base

    # Default: API-key mint.
    from app.services import session_api_key_service

    async with AsyncSessionLocal() as db:
        plaintext, _ = await session_api_key_service.mint(
            db, session_id=session_id, ttl=None
        )
    base["MISTABER_API_KEY"] = plaintext
    return base


@app.websocket("/ws/terminal/{session_id}")
async def session_terminal_websocket(
    websocket: WebSocket, session_id: str, token: Optional[str] = None
):
    """WebSocket endpoint for a session's terminal."""
    # Verify auth
    if not token:
        await websocket.close(code=4001, reason="Token required")
        return

    terminal_id = f"session-{session_id}"
    worktree_path = None
    claude_session_id = None

    async with AsyncSessionLocal() as db:
        user = await get_user_from_token(db, token)
        if not user:
            await websocket.close(code=4001, reason="Invalid token")
            return

        service = SessionService(db)
        session = await service.get_session(session_id)
        if not session or session.user_id != user.id:
            await websocket.close(code=4004, reason="Session not found")
            return

        worktree_path = session.worktree_path
        claude_session_id = session.claude_session_id

    await websocket.accept()

    # Try to reattach to an existing live PTY (survives browser refresh).
    # The PTY persists across WebSocket disconnects so the Claude process
    # keeps running and no --resume is needed.
    existing = terminal_manager.get_active_handle(terminal_id)
    if existing:
        logger.info(f"Reattaching to existing PTY for session {session_id} (pid={existing.pid})")
    else:
        # No live PTY — spawn a new Claude process.
        # SECURITY NOTE: --dangerously-skip-permissions is intentional.
        # Claude agents require unrestricted filesystem access within their
        # isolated git worktree. Security boundary: Docker container +
        # worktree isolation + per-user auth on WebSocket endpoint.
        import uuid as _uuid

        claude_cmd = ["claude", "--dangerously-skip-permissions"]
        if claude_session_id:
            # Returning to a session whose PTY has exited: try --resume
            claude_cmd.extend(["--resume", claude_session_id])
        else:
            # First connect ever: assign a deterministic session ID
            claude_session_id = str(_uuid.uuid4())
            claude_cmd.extend(["--session-id", claude_session_id])
            asyncio.create_task(_persist_claude_session_id(session_id, claude_session_id))

        logger.info(
            f"Launching Claude for session {session_id}: cmd={claude_cmd}, "
            f"claude_sid={claude_session_id}, cwd={worktree_path}"
        )

        # Build environment variables for the spawned agent process.
        session_env = await build_session_env(user, session_id, worktree_path)

        try:
            terminal_manager.create_attach(
                terminal_id, cwd=worktree_path, command=claude_cmd, extra_env=session_env
            )
        except Exception as e:
            logger.error(f"Failed to spawn terminal for session {session_id}: {e}")
            await websocket.close(code=4010, reason=f"Terminal spawn failed: {e}")
            return

    is_reattach = existing is not None
    await _handle_terminal_websocket(websocket, terminal_id, persist=True, reattach=is_reattach)


@app.on_event("startup")
async def startup_event():
    """Clean up orphaned sessions on startup."""
    await cleanup_orphaned_sessions()


@app.on_event("shutdown")
async def shutdown_event():
    """Detach all handles on shutdown."""
    await terminal_manager.cleanup()


async def cleanup_orphaned_sessions():
    """Restore or mark sessions whose worktree_path no longer exists on disk.

    Instead of deleting orphaned sessions immediately, first try to restore
    their worktrees from remote branches. Only delete completed sessions
    that can't be restored. Active sessions are marked as error to preserve
    their DB records for manual recovery.
    """
    from sqlalchemy import select

    from app.db.models import Session
    from app.services.git_service import restore_worktree_from_remote

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Session))
        sessions = result.scalars().all()

        restored_count = 0
        error_count = 0
        deleted_count = 0

        for session in sessions:
            if session.worktree_path and not os.path.isdir(session.worktree_path):
                # Try to restore from remote branch first
                restored = restore_worktree_from_remote(session)
                if restored:
                    logger.info(
                        f"Restored worktree for session {session.id} ({session.name}) "
                        f"from branch {session.branch_name}"
                    )
                    restored_count += 1
                elif session.status == "completed":
                    # Completed sessions with no worktree can be safely deleted
                    logger.warning(
                        f"Deleting completed orphaned session {session.id} ({session.name})"
                    )
                    await db.delete(session)
                    deleted_count += 1
                else:
                    # Active sessions: preserve DB record, mark as error
                    logger.warning(
                        f"Marking session {session.id} ({session.name}) as error: "
                        f"worktree lost, branch {session.branch_name} not on remote"
                    )
                    session.status = "error"
                    error_count += 1

        if restored_count + error_count + deleted_count > 0:
            await db.commit()
            logger.info(
                f"Orphan cleanup: {restored_count} restored, "
                f"{error_count} marked error, {deleted_count} deleted"
            )
        else:
            logger.info("No orphaned sessions found")
