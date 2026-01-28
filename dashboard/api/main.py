"""Mistaber Validator Dashboard API."""

from typing import Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from dashboard.api.routes import engine, artifacts, sessions, coverage, export, sse, regression, diff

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


@app.get("/api/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "mistaber-dashboard"}
