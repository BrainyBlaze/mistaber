"""Coverage API routes.

Provides REST endpoints for:
- Overall encoding progress
- Section-level breakdown
- Siman detail and heatmap data
- Quality metrics and timeline
"""

import logging
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException

from dashboard.api.services.coverage_service import CoverageService
from dashboard.api.services.artifact_service import ArtifactService
from dashboard.api.routes.engine import get_engine
from dashboard.api.routes.sessions import get_session_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/coverage", tags=["coverage"])

# Service singleton
_coverage_service: Optional[CoverageService] = None


def get_coverage_service() -> CoverageService:
    """Get or create coverage service."""
    global _coverage_service
    if _coverage_service is None:
        engine = get_engine()
        artifact_service = ArtifactService(engine.ontology_path)
        session_service = get_session_service()

        # Resolve test path from project root
        project_root = Path(__file__).parent.parent.parent.parent
        test_path = project_root / "tests" / "integration" / "gold_scenarios"

        _coverage_service = CoverageService(
            artifact_service=artifact_service,
            session_service=session_service,
            test_path=test_path,
        )
    return _coverage_service


# =============================================================================
# Coverage Endpoints
# =============================================================================


@router.get("/progress")
async def get_overall_progress():
    """Get overall encoding progress.

    Returns:
        Progress dict with counts and percentages
    """
    try:
        service = get_coverage_service()
        return service.get_overall_progress()
    except Exception as e:
        logger.exception(f"Failed to get progress: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sections")
async def get_section_progress():
    """Get progress by section.

    Returns:
        List of section progress dicts
    """
    try:
        service = get_coverage_service()
        return service.get_section_progress()
    except Exception as e:
        logger.exception(f"Failed to get section progress: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/siman/{siman}")
async def get_siman_details(siman: int):
    """Get detailed status for a specific siman.

    Args:
        siman: Siman number (e.g., 87)

    Returns:
        Siman detail dict with seif statuses
    """
    try:
        service = get_coverage_service()
        return service.get_siman_details(siman)
    except Exception as e:
        logger.exception(f"Failed to get siman details: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/heatmap")
async def get_heatmap_data(section: Optional[str] = None):
    """Get heatmap data for visualization.

    Args:
        section: Optional section filter (e.g., 'basar_bechalav')

    Returns:
        List of siman heatmap data
    """
    try:
        service = get_coverage_service()
        return service.get_heatmap_data(section)
    except Exception as e:
        logger.exception(f"Failed to get heatmap: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_quality_metrics():
    """Get quality metrics across all encodings.

    Returns:
        Quality metrics dict
    """
    try:
        service = get_coverage_service()
        return service.get_quality_metrics()
    except Exception as e:
        logger.exception(f"Failed to get metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/timeline")
async def get_activity_timeline(days: int = 30):
    """Get activity timeline.

    Args:
        days: Number of days to look back (default: 30)

    Returns:
        List of daily activity dicts
    """
    try:
        service = get_coverage_service()
        return service.get_activity_timeline(days)
    except Exception as e:
        logger.exception(f"Failed to get timeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))
