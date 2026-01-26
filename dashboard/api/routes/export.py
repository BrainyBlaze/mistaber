"""Export API routes.

Provides REST endpoints for:
- Session JSON export
- Session ZIP archive export (encoding + tests + metadata)
- Coverage data JSON export
"""

import logging
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from dashboard.api.services.artifact_service import ArtifactService
from dashboard.api.services.coverage_service import CoverageService
from dashboard.api.services.export_service import ExportService
from dashboard.api.services.test_service import TestService
from dashboard.api.routes.engine import get_engine
from dashboard.api.routes.sessions import get_session_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/export", tags=["export"])

# Service singleton
_export_service: Optional[ExportService] = None


def get_export_service() -> ExportService:
    """Get or create export service with all dependencies."""
    global _export_service
    if _export_service is None:
        engine = get_engine()
        session_service = get_session_service()
        artifact_service = ArtifactService(engine.ontology_path)

        # Resolve test path from project root
        project_root = Path(__file__).parent.parent.parent.parent
        test_path = project_root / "tests" / "integration" / "gold_scenarios"

        coverage_service = CoverageService(
            artifact_service=artifact_service,
            session_service=session_service,
            test_path=test_path,
        )
        test_service = TestService(
            engine=engine._engine,
            test_path=test_path,
        )

        _export_service = ExportService(
            session_service=session_service,
            artifact_service=artifact_service,
            coverage_service=coverage_service,
            test_service=test_service,
        )
    return _export_service


# =============================================================================
# Export Endpoints
# =============================================================================


@router.get("/session/{session_id}/json")
async def export_session_json(session_id: str):
    """Export session data as JSON.

    Returns a complete session export with progress summary
    and metadata suitable for archiving or sharing.

    Args:
        session_id: Session identifier
    """
    try:
        service = get_export_service()
        result = service.export_session_json(session_id)
        if result is None:
            raise HTTPException(
                status_code=404, detail=f"Session not found: {session_id}"
            )
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to export session JSON: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}/zip")
async def export_session_zip(session_id: str):
    """Export session data as a ZIP archive.

    Returns a ZIP file containing session data, encoding LP files,
    test results, and export manifest.

    The Content-Disposition header includes a descriptive filename
    based on the session reference and ID.

    Args:
        session_id: Session identifier
    """
    try:
        service = get_export_service()

        # Get session first to build filename
        session_service = get_session_service()
        session = session_service.get_session(session_id)
        if session is None:
            raise HTTPException(
                status_code=404, detail=f"Session not found: {session_id}"
            )

        buf = service.export_session_zip(session_id)
        if buf is None:
            raise HTTPException(
                status_code=404, detail=f"Session not found: {session_id}"
            )

        # Build a descriptive filename
        reference = session["reference"].replace(" ", "_").replace(":", "-")
        short_id = session_id[:8]
        filename = f"session_{reference}_{short_id}.zip"

        return StreamingResponse(
            buf,
            media_type="application/zip",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to export session ZIP: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/coverage/json")
async def export_coverage_json():
    """Export coverage data as JSON.

    Returns a complete coverage export with progress, sections,
    quality metrics, and heatmap data.
    """
    try:
        service = get_export_service()
        return service.export_coverage_json()
    except Exception as e:
        logger.exception(f"Failed to export coverage JSON: {e}")
        raise HTTPException(status_code=500, detail=str(e))
