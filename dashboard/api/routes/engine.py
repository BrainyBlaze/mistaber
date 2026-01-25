"""Engine API routes."""

from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException

from dashboard.api.models import (
    AnalyzeRequest,
    CompareRequest,
    CompareResponse,
    ExplainRequest,
    Predicate,
    PredicatesResponse,
    QueryRequest,
    QueryResponse,
    Sort,
    World,
    WorldsResponse,
)
from dashboard.api.services.engine_service import EngineService

router = APIRouter(prefix="/api", tags=["engine"])

# Initialize engine service (singleton)
_engine_service: Optional[EngineService] = None


def get_engine() -> EngineService:
    """Get or create engine service."""
    global _engine_service
    if _engine_service is None:
        ontology_path = Path(__file__).parent.parent.parent.parent / "mistaber" / "ontology"
        _engine_service = EngineService(ontology_path)
    return _engine_service


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest) -> QueryResponse:
    """Execute a query pattern."""
    try:
        engine = get_engine()
        results = engine.query(request.pattern)
        return QueryResponse(results=results, count=len(results))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/compare", response_model=CompareResponse)
async def compare(request: CompareRequest) -> CompareResponse:
    """Compare query across worlds."""
    try:
        engine = get_engine()
        results = engine.compare(request.pattern, request.worlds)
        return CompareResponse(results=results)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze")
async def analyze(request: AnalyzeRequest) -> Dict[str, Any]:
    """Analyze a scenario."""
    try:
        engine = get_engine()
        results = engine.analyze(request.scenario, request.world)
        return results
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/explain")
async def explain(request: ExplainRequest) -> Dict[str, Any]:
    """Get derivation explanation."""
    try:
        engine = get_engine()
        results = engine.explain(request.atom, request.world, request.additional_facts)
        return results
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/ontology/worlds", response_model=WorldsResponse)
async def get_worlds() -> WorldsResponse:
    """Get all worlds with relationships."""
    try:
        engine = get_engine()
        worlds = engine.get_worlds()
        return WorldsResponse(worlds=[World(**w) for w in worlds])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ontology/predicates", response_model=PredicatesResponse)
async def get_predicates() -> PredicatesResponse:
    """Get predicate registry."""
    try:
        engine = get_engine()
        data = engine.get_predicates()
        return PredicatesResponse(
            predicates=[Predicate(**p) for p in data["predicates"]],
            sorts=[Sort(**s) for s in data["sorts"]]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
