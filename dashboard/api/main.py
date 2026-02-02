"""Mistaber Validator Dashboard API."""

import json
import os
import sys
from pathlib import Path
from typing import Dict
import asyncio
import uuid

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from strawberry.fastapi import GraphQLRouter

from dashboard.api.routes import engine, artifacts, sessions, coverage, export, sse, regression, diff

# Derive paths from this file's location
# main.py is at: <repo>/dashboard/api/main.py
_THIS_DIR = Path(__file__).resolve().parent  # dashboard/api
_DASHBOARD_DIR = _THIS_DIR.parent            # dashboard
REPO_ROOT = _DASHBOARD_DIR.parent            # repo root

# Add backend to path for GraphQL schema imports
sys.path.insert(0, str(_DASHBOARD_DIR / "backend"))
from app.graphql.schema import schema
from app.services.terminal_manager import TerminalManager

app = FastAPI(
    title="Mistaber Validator Dashboard",
    description="API for validating halacha encodings",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(engine.router)
app.include_router(artifacts.router)
app.include_router(sessions.router)
app.include_router(coverage.router)
app.include_router(export.router)
app.include_router(sse.router)
app.include_router(regression.router)
app.include_router(diff.router)

# Mount GraphQL endpoint
graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")


@app.get("/api/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "mistaber-dashboard"}


# Terminal WebSocket endpoint
terminal_manager = TerminalManager()


@app.websocket("/ws/terminal")
async def terminal_websocket(websocket: WebSocket):
    """WebSocket endpoint for interactive terminal sessions."""
    await websocket.accept()
    session_id = str(uuid.uuid4())

    try:
        # Spawn interactive login shell in repo root
        terminal_manager.spawn_shell(
            session_id,
            "bash",
            args=["--login", "-i"],
            cwd=str(REPO_ROOT)
        )
        # Small delay for shell to initialize, then launch claude
        await asyncio.sleep(0.2)
        terminal_manager.write(session_id, b"claude\n")

        async def read_loop():
            """Read from terminal and send to websocket."""
            while terminal_manager.is_alive(session_id):
                try:
                    data = await terminal_manager.read_async(session_id)
                    if data:
                        await websocket.send_bytes(data)
                    else:
                        await asyncio.sleep(0.01)
                except Exception as e:
                    print(f"Terminal read error: {e}")
                    await asyncio.sleep(0.1)
            # Notify client that process has exited
            try:
                await websocket.send_text("\r\n[Process exited]\r\n")
            except Exception:
                pass

        read_task = asyncio.create_task(read_loop())

        try:
            while True:
                message = await websocket.receive()
                if "bytes" in message:
                    terminal_manager.write(session_id, message["bytes"])
                elif "text" in message:
                    text = message["text"]
                    # Check if it's a JSON control message
                    try:
                        ctrl = json.loads(text)
                        if isinstance(ctrl, dict) and ctrl.get("type") == "resize":
                            terminal_manager.resize(
                                session_id,
                                ctrl.get("rows", 24),
                                ctrl.get("cols", 80)
                            )
                            continue
                    except json.JSONDecodeError:
                        pass
                    # Regular terminal input
                    terminal_manager.write(session_id, text.encode())
                elif message.get("type") == "websocket.disconnect":
                    break
        except WebSocketDisconnect:
            pass
        finally:
            read_task.cancel()
            try:
                await read_task
            except asyncio.CancelledError:
                pass
    finally:
        terminal_manager.kill(session_id)
