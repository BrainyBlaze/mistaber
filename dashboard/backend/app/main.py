# dashboard/backend/app/main.py
"""FastAPI application entry point."""

import asyncio
import json
import logging
import os
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.requests import Request
from starlette.websockets import WebSocket
from strawberry.fastapi import GraphQLRouter

from app.api.session_state import router as session_state_router
from app.db.database import AsyncSessionLocal
from app.graphql.schema import schema
from app.middleware.rate_limit import GraphQLRateLimitMiddleware
from app.services.auth_service import get_user_from_token
from app.services.session_service import SessionService
from app.services.terminal_manager import terminal_manager

logger = logging.getLogger(__name__)

# Validate JWT secret in production
_db_url = os.environ.get("DATABASE_URL", "")
_jwt_secret = os.environ.get("JWT_SECRET_KEY", "")
if "postgresql" in _db_url:
    if _jwt_secret in ("changeme", "") or len(_jwt_secret) < 32:
        print("FATAL: JWT_SECRET_KEY must be at least 32 characters in production. "
              "Generate one with: openssl rand -hex 32", file=sys.stderr)
        sys.exit(1)

limiter = Limiter(key_func=get_remote_address)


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


app = FastAPI(
    title="Mistaber Dashboard API",
    description="GraphQL API for the Mistaber validation dashboard",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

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
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount REST API router for agent hooks/skills
app.include_router(session_state_router)

# Mount GraphQL router
graphql_app = GraphQLRouter(schema, context_getter=get_context)
app.include_router(graphql_app, prefix="/graphql")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "version": "1.0.0"}


async def _handle_terminal_websocket(websocket: WebSocket, terminal_id: str):
    """WebSocket read/write loop piping between browser and tmux attach handle."""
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
        # Detach from tmux (session stays alive for reconnect)
        terminal_manager.detach(terminal_id)


@app.websocket("/ws/terminal")
async def terminal_websocket(websocket: WebSocket):
    """WebSocket endpoint for shared terminal."""
    await websocket.accept()

    terminal_id = "shared-terminal"

    # Ensure tmux session exists, create attach handle
    terminal_manager.ensure_session(terminal_id)
    terminal_manager.create_attach(terminal_id)

    await _handle_terminal_websocket(websocket, terminal_id)


@app.websocket("/ws/terminal/{session_id}")
async def session_terminal_websocket(websocket: WebSocket, session_id: str, token: str = None):
    """WebSocket endpoint for a session's terminal (tmux-backed)."""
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

    # Ensure tmux session exists (survives page refreshes + backend restarts)
    # If session already exists, this is a no-op - we just reattach
    created = terminal_manager.ensure_session(
        terminal_id,
        cwd=worktree_path,
    )

    if created:
        # Inject session API credentials for hooks/skills
        from app.utils.security import create_access_token as _create_token
        api_token = _create_token(user.id, user.username)
        terminal_manager._send_tmux_keys(terminal_id, f"export MISTABER_SESSION_ID={session_id}")
        terminal_manager._send_tmux_keys(terminal_id, f"export MISTABER_API_TOKEN={api_token}")
        terminal_manager._send_tmux_keys(terminal_id, "export MISTABER_API_BASE=http://localhost:8001")
        terminal_manager._send_tmux_keys(terminal_id, "clear")

        # Start Claude CLI inside the tmux session
        if claude_session_id:
            cmd = f"claude --dangerously-skip-permissions --resume {claude_session_id}"
        else:
            cmd = "claude --dangerously-skip-permissions"
        terminal_manager._send_tmux_keys(terminal_id, cmd)

    # Create attach handle for this WebSocket connection
    terminal_manager.create_attach(terminal_id)

    await _handle_terminal_websocket(websocket, terminal_id)


@app.on_event("shutdown")
async def shutdown_event():
    """Detach all handles on shutdown. tmux sessions stay alive."""
    await terminal_manager.cleanup()
