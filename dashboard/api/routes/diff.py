"""World comparison diff endpoint.

Computes semantic diff between two worlds: atoms that hold in one but not
the other, shared atoms, and machloket annotations.
"""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from dashboard.api.routes.engine import get_engine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/diff", tags=["diff"])


class WorldDiffRequest(BaseModel):
    """Request body for world diff."""
    world_a: str
    world_b: str
    pattern: str = "holds(X, W)"


class AtomDiff(BaseModel):
    """Diff result for a single atom."""
    atom: str
    in_a: bool
    in_b: bool
    status: str  # "only_a", "only_b", "both"


class WorldDiffResponse(BaseModel):
    """Full diff between two worlds."""
    world_a: str
    world_b: str
    pattern: str
    only_in_a: list[str]
    only_in_b: list[str]
    shared: list[str]
    total_a: int
    total_b: int
    shared_count: int
    similarity_pct: float
    machloket_related: list[str]


@router.post("/worlds", response_model=WorldDiffResponse)
async def diff_worlds(request: WorldDiffRequest):
    """Compute diff between two worlds.

    Queries both worlds with the given pattern and computes set differences.
    Also identifies machloket-related atoms.
    """
    try:
        engine = get_engine()

        # Build world-specific patterns by substituting W with the world name
        pattern_a = request.pattern.replace("W", request.world_a)
        pattern_b = request.pattern.replace("W", request.world_b)

        # Query each world
        results_a = engine.query(pattern_a)
        results_b = engine.query(pattern_b)

        # Convert to atom strings for comparison
        def result_to_atom(r):
            if isinstance(r, dict):
                vals = [str(v) for v in r.values()]
                return ", ".join(vals)
            return str(r)

        atoms_a = set(result_to_atom(r) for r in results_a)
        atoms_b = set(result_to_atom(r) for r in results_b)

        only_a = sorted(atoms_a - atoms_b)
        only_b = sorted(atoms_b - atoms_a)
        shared = sorted(atoms_a & atoms_b)

        # Calculate similarity
        total_unique = len(atoms_a | atoms_b)
        similarity = (len(shared) / total_unique * 100) if total_unique > 0 else 100.0

        # Find machloket-related atoms
        machloket_related = []
        try:
            machloket_results = engine.query(
                f"machloket(T, {request.world_a}, {request.world_b}, E)"
            )
            machloket_related = [result_to_atom(r) for r in machloket_results]
        except Exception:
            pass

        return WorldDiffResponse(
            world_a=request.world_a,
            world_b=request.world_b,
            pattern=request.pattern,
            only_in_a=only_a,
            only_in_b=only_b,
            shared=shared,
            total_a=len(atoms_a),
            total_b=len(atoms_b),
            shared_count=len(shared),
            similarity_pct=round(similarity, 1),
            machloket_related=machloket_related,
        )

    except Exception as e:
        logger.exception(f"World diff failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
