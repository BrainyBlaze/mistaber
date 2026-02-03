# dashboard/backend/app/main.py
"""FastAPI application entry point."""

import asyncio
import json
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.websockets import WebSocket
from strawberry.fastapi import GraphQLRouter

from app.db.database import AsyncSessionLocal
from app.graphql.schema import schema
from app.services.auth_service import get_user_from_token
from app.services.session_service import SessionService
from app.services.terminal_manager import terminal_manager

logger = logging.getLogger(__name__)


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

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:5176",
        "http://localhost:5177",
        "http://localhost:5178",
        "http://localhost:5179",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount GraphQL router
graphql_app = GraphQLRouter(schema, context_getter=get_context)
app.include_router(graphql_app, prefix="/graphql")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "version": "1.0.0"}


async def _handle_terminal_websocket(websocket: WebSocket, terminal_id: str):
    """Common WebSocket read/write loop for terminal connections."""
    async def read_output():
        while True:
            data = await terminal_manager.read_async(terminal_id)
            if data:
                await websocket.send_bytes(data)
            await asyncio.sleep(0.01)

    read_task = asyncio.create_task(read_output())

    try:
        while True:
            message = await websocket.receive()
            if message["type"] == "websocket.disconnect":
                break

            if "text" in message:
                data = json.loads(message["text"])
                if data.get("type") == "resize":
                    terminal_manager.resize(terminal_id, data["rows"], data["cols"])
                else:
                    terminal_manager.write(terminal_id, message["text"].encode())
            elif "bytes" in message:
                terminal_manager.write(terminal_id, message["bytes"])
    except Exception as e:
        logger.exception(f"WebSocket error for terminal {terminal_id}: {e}")
    finally:
        read_task.cancel()
        try:
            await read_task
        except asyncio.CancelledError:
            pass


@app.websocket("/ws/terminal")
async def terminal_websocket(websocket: WebSocket):
    """WebSocket endpoint for shared terminal."""
    await websocket.accept()

    terminal_id = "shared-terminal"

    # Spawn shell if not exists
    if not terminal_manager.is_alive(terminal_id):
        terminal_manager.spawn_shell(
            session_id=terminal_id,
            command="bash",
        )

    await _handle_terminal_websocket(websocket, terminal_id)


@app.websocket("/ws/terminal/{session_id}")
async def session_terminal_websocket(websocket: WebSocket, session_id: str, token: str = None):
    """WebSocket endpoint for a specific session's terminal."""
    # Verify auth
    if not token:
        await websocket.close(code=4001, reason="Token required")
        return

    # Do auth and setup with db session
    terminal_id = f"session-{session_id}"
    worktree_path = None
    claude_session_id = None
    needs_spawn = False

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

        # Extract needed data before closing db
        worktree_path = session.worktree_path
        claude_session_id = session.claude_session_id
        needs_spawn = not terminal_manager.is_alive(terminal_id)

        if needs_spawn:
            await service.log_terminal_event(session_id, "RESTARTED")
    # db closes here

    await websocket.accept()

    # Check if terminal is alive, respawn if needed
    if needs_spawn:
        # Respawn terminal
        terminal_manager.spawn_shell(
            session_id=terminal_id,
            command="bash",
            cwd=worktree_path,
        )

        await asyncio.sleep(0.1)  # Give bash time to initialize

        # Start Claude with --resume if we have session ID
        if claude_session_id:
            cmd = f"claude --dangerously-skip-permissions --resume {claude_session_id}\n"
        else:
            cmd = "claude --dangerously-skip-permissions\n"

        terminal_manager.write(terminal_id, cmd.encode())

    await _handle_terminal_websocket(websocket, terminal_id)


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    await terminal_manager.cleanup()
