# dashboard/backend/app/main.py
"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.websockets import WebSocket
from strawberry.fastapi import GraphQLRouter

from app.graphql.schema import schema
from app.services.terminal_manager import terminal_manager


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
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],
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


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    await terminal_manager.cleanup()
