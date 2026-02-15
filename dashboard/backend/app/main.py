# dashboard/backend/app/main.py
"""FastAPI application entry point."""

import asyncio
import json
import logging
import os
import sys
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.websockets import WebSocket
from strawberry.fastapi import GraphQLRouter

from app.api.session_state import router as session_state_router
from app.db.database import AsyncSessionLocal
from app.graphql.schema import schema
from app.middleware.rate_limit import GraphQLRateLimitMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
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
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=3600,
)

# Mount REST API router for agent hooks/skills
app.include_router(session_state_router)

# Mount GraphQL router
graphql_app = GraphQLRouter(schema, context_getter=get_context)  # type: ignore[arg-type]
app.include_router(graphql_app, prefix="/graphql")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "version": "1.0.0"}


async def _handle_terminal_websocket(websocket: WebSocket, terminal_id: str):
    """WebSocket read/write loop piping between browser and PTY handle."""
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
                        terminal_manager.resize(terminal_id, data["rows"], data["cols"])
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
        # Detach (kills the process in direct shell mode)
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


async def _capture_claude_session_id(session_id: str, worktree_path: str):
    """Background task: find Claude's session ID from the worktree and persist it.

    Claude Code can take 30-60s to fully initialize (loading plugins, MCP
    servers, etc.) so we poll aggressively: 12 attempts x 10s = 2 minutes.
    We also track the session start time to only capture NEW session files.
    """
    import pathlib
    import time

    start_time = time.time()
    claude_projects = pathlib.Path("/home/app/.claude/projects")

    # Claude Code slugifies the project path by replacing / and . with -
    # e.g. /app/.worktrees/sessions/uuid/name → -app--worktrees-sessions-uuid-name
    worktree_slug = worktree_path.replace("/", "-").replace(".", "-")
    logger.info(f"Session capture started for {session_id}, slug={worktree_slug}")

    for attempt in range(12):
        await asyncio.sleep(10)

        if not claude_projects.exists():
            logger.info(f"Capture attempt {attempt + 1}/12: No .claude/projects dir yet")
            continue

        # Try exact match first
        project_dir = claude_projects / worktree_slug
        if not project_dir.exists():
            # Fallback: search all project dirs for a suffix match
            found_dir: Optional[pathlib.Path] = None
            try:
                for d in claude_projects.iterdir():
                    if d.is_dir() and d.name.endswith(worktree_slug[-40:]):
                        found_dir = d
                        break
            except OSError:
                pass
            if not found_dir:
                logger.info(
                    f"Capture attempt {attempt + 1}/12: No project dir (slug={worktree_slug})"
                )
                continue
            project_dir = found_dir

        # Find .jsonl files created AFTER the session started
        session_files = sorted(
            project_dir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True
        )
        if not session_files:
            logger.info(
                f"Capture attempt {attempt + 1}/12: Dir exists but no .jsonl files in {project_dir.name}"
            )
            continue

        newest = session_files[0]
        file_mtime = newest.stat().st_mtime

        # Only capture files created after we started looking (new sessions)
        if file_mtime < start_time - 5:
            logger.info(
                f"Capture attempt {attempt + 1}/12: Only old session files (newest mtime={file_mtime:.0f}, start={start_time:.0f})"
            )
            continue

        claude_sid = newest.stem
        logger.info(
            f"Captured Claude session ID: {claude_sid} for session {session_id} (attempt {attempt + 1}/12)"
        )

        async with AsyncSessionLocal() as db:
            service = SessionService(db)
            await service.update_terminal_info(session_id, claude_session_id=claude_sid)
            await db.commit()
        return

    logger.warning(
        f"Failed to capture Claude session ID for {session_id} after 12 attempts (2 minutes)"
    )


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

    # Build Claude command as list to prevent shell injection.
    # SECURITY NOTE: --dangerously-skip-permissions is intentional.
    # Claude agents require unrestricted filesystem access within their
    # isolated git worktree. Security boundary: Docker container +
    # worktree isolation + per-user auth on WebSocket endpoint.
    claude_cmd = ["claude", "--dangerously-skip-permissions"]
    if claude_session_id:
        claude_cmd.extend(["--resume", claude_session_id])

    # Build environment variables for session
    from app.utils.security import create_access_token as _create_token

    api_token = _create_token(user.id, user.username)
    session_env = {
        "MISTABER_SESSION_ID": session_id,
        "MISTABER_API_TOKEN": api_token,
        "MISTABER_API_BASE": "http://localhost:8001",
        "WORKTREE_PATH": worktree_path or "",
    }

    # Spawn Claude CLI directly via PTY
    terminal_manager.create_attach(
        terminal_id, cwd=worktree_path, command=claude_cmd, extra_env=session_env
    )

    # Capture Claude's session ID in background (for --resume on reconnect)
    if not claude_session_id and worktree_path:
        asyncio.create_task(_capture_claude_session_id(session_id, worktree_path))

    await _handle_terminal_websocket(websocket, terminal_id)


@app.on_event("startup")
async def startup_event():
    """Clean up orphaned sessions on startup."""
    await cleanup_orphaned_sessions()


@app.on_event("shutdown")
async def shutdown_event():
    """Detach all handles on shutdown."""
    await terminal_manager.cleanup()


async def cleanup_orphaned_sessions():
    """Delete sessions whose worktree_path no longer exists on disk."""
    from sqlalchemy import select

    from app.db.models import Session

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Session))
        sessions = result.scalars().all()

        orphaned_count = 0
        for session in sessions:
            if session.worktree_path and not os.path.isdir(session.worktree_path):
                logger.warning(
                    f"Deleting orphaned session {session.id} ({session.name}): worktree {session.worktree_path} not found"
                )
                await db.delete(session)
                orphaned_count += 1

        if orphaned_count > 0:
            await db.commit()
            logger.info(f"Cleaned up {orphaned_count} orphaned sessions")
        else:
            logger.info("No orphaned sessions found")
