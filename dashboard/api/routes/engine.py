"""Engine API routes.

Provides REST endpoints for HsrsEngine operations:
- Query: Pattern-based queries with optional world context
- Compare: Cross-world comparison
- Analyze: Scenario analysis (push mode)
- Explain: Derivation tree generation
- Ask: Boolean queries
- Ontology: Worlds and predicates metadata
"""

import logging
import os
from pathlib import Path
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from dashboard.api.models import (
    AnalyzeRequest,
    AnalyzeResponse,
    AskRequest,
    AskResponse,
    CompareRequest,
    CompareResponse,
    ExplainRequest,
    ExplainResponse,
    HealthResponse,
    Predicate,
    PredicatesResponse,
    QueryRequest,
    QueryResponse,
    Sort,
    World,
    WorldsResponse,
)
from dashboard.api.services.engine_service import EngineService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["engine"])

# Engine service singleton
_engine_service: EngineService | None = None


def get_engine() -> EngineService:
    """Get or create engine service.

    Reads ontology path from MISTABER_ONTOLOGY_PATH environment variable,
    falling back to relative path resolution if not set.

    Raises:
        HTTPException: If engine cannot be initialized
    """
    global _engine_service
    if _engine_service is None:
        # Read from environment variable (set by CLI) or use default
        ontology_env = os.environ.get("MISTABER_ONTOLOGY_PATH")
        if ontology_env:
            ontology_path = Path(ontology_env)
            logger.info(f"Using ontology path from environment: {ontology_path}")
        else:
            # Fallback to relative path resolution
            ontology_path = Path(__file__).parent.parent.parent.parent / "mistaber" / "ontology"
            logger.warning(f"MISTABER_ONTOLOGY_PATH not set, using fallback: {ontology_path}")

        if not ontology_path.exists():
            raise HTTPException(
                status_code=503,
                detail=f"Ontology path does not exist: {ontology_path}"
            )

        try:
            _engine_service = EngineService(ontology_path)
            logger.info(f"Engine service initialized with ontology at {ontology_path}")
        except Exception as e:
            logger.error(f"Failed to initialize engine: {e}")
            raise HTTPException(
                status_code=503,
                detail=f"Failed to initialize engine: {e}"
            )

    return _engine_service


# =============================================================================
# Query Endpoints
# =============================================================================


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest) -> QueryResponse:
    """Execute a query pattern.

    Returns all atoms matching the pattern with variable bindings.
    """
    try:
        engine = get_engine()
        results = engine.query(request.pattern, policy=request.policy)
        return QueryResponse(
            results=results,
            count=len(results),
            world=request.world,
        )
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid query: {e}")
    except Exception as e:
        logger.exception(f"Query failed: {e}")
        raise HTTPException(status_code=500, detail=f"Query failed: {e}")


@router.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest) -> AskResponse:
    """Boolean query - check if an atom holds.

    Returns whether the specified ground atom is true.
    """
    try:
        engine = get_engine()
        holds = engine.ask(request.atom, world=request.world)
        return AskResponse(atom=request.atom, holds=holds)
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid atom: {e}")
    except Exception as e:
        logger.exception(f"Ask failed: {e}")
        raise HTTPException(status_code=500, detail=f"Ask failed: {e}")


@router.post("/compare", response_model=CompareResponse)
async def compare(request: CompareRequest) -> CompareResponse:
    """Compare query results across multiple worlds.

    Returns results grouped by world for easy comparison.
    """
    try:
        engine = get_engine()
        results = engine.compare(request.pattern, worlds=request.worlds)
        return CompareResponse(results=results, pattern=request.pattern)
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid compare request: {e}")
    except Exception as e:
        logger.exception(f"Compare failed: {e}")
        raise HTTPException(status_code=500, detail=f"Compare failed: {e}")


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze a scenario (push mode).

    Executes the scenario ASP code and returns all derived atoms.
    Optionally filters results by pattern.
    """
    try:
        engine = get_engine()
        result = engine.analyze(
            request.scenario,
            world=request.world,
            filter_pattern=request.filter_pattern,
        )
        return AnalyzeResponse(
            world=result["world"],
            atoms=result["atoms"],
            filtered=result.get("filtered"),
            scenario=result["scenario"],
        )
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid scenario: {e}")
    except Exception as e:
        logger.exception(f"Analyze failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analyze failed: {e}")


@router.post("/explain", response_model=ExplainResponse)
async def explain(request: ExplainRequest) -> ExplainResponse:
    """Get derivation explanation for an atom.

    Returns the reasoning chain that led to the atom holding,
    using xclingo2 when available.
    """
    try:
        engine = get_engine()
        result = engine.explain(
            request.atom,
            world=request.world,
            additional_facts=request.additional_facts,
        )
        return ExplainResponse(
            atom=request.atom,
            holds=result.get("holds", False),
            world=result.get("world", request.world),
            tree=result.get("tree"),
            method=result.get("method", "basic"),
        )
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid explain request: {e}")
    except Exception as e:
        logger.exception(f"Explain failed: {e}")
        raise HTTPException(status_code=500, detail=f"Explain failed: {e}")


# =============================================================================
# Ontology Endpoints
# =============================================================================


@router.get("/ontology/worlds", response_model=WorldsResponse)
async def get_worlds() -> WorldsResponse:
    """Get all worlds with relationships and statistics.

    Returns the Kripke world hierarchy with parent/child relationships
    and counts of assertions and overrides per world.
    """
    try:
        engine = get_engine()
        worlds = engine.get_worlds()
        return WorldsResponse(worlds=[World(**w) for w in worlds])
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to get worlds: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get worlds: {e}")


@router.get("/ontology/predicates", response_model=PredicatesResponse)
async def get_predicates() -> PredicatesResponse:
    """Get predicate registry with sorts.

    Returns all known predicates with their signatures and categories,
    plus all sorts with their valid enumeration values.
    """
    try:
        engine = get_engine()
        data = engine.get_predicates()
        return PredicatesResponse(
            predicates=[Predicate(**p) for p in data["predicates"]],
            sorts=[Sort(**s) for s in data["sorts"]],
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to get predicates: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get predicates: {e}")


# =============================================================================
# Health Endpoint
# =============================================================================


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint.

    Returns detailed status including engine load state and atom count.
    """
    try:
        engine = get_engine()
        atom_count = engine.get_atom_count()
        return HealthResponse(
            status="ok",
            service="mistaber-dashboard",
            engine_loaded=engine.is_loaded,
            ontology_path=str(engine.ontology_path),
            atom_count=atom_count,
            error=None,
        )
    except HTTPException as e:
        return HealthResponse(
            status="error",
            service="mistaber-dashboard",
            engine_loaded=False,
            ontology_path=None,
            atom_count=None,
            error=e.detail,
        )
    except Exception as e:
        return HealthResponse(
            status="error",
            service="mistaber-dashboard",
            engine_loaded=False,
            ontology_path=None,
            atom_count=None,
            error=str(e),
        )
