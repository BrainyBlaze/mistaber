"""Export service for assembling downloadable data packages.

This service provides:
- JSON export of session data with progress summaries
- ZIP archive export with all session artifacts (encoding, tests, metadata)
- Coverage data JSON export
- Query results JSON export

All exports include version metadata and timestamps for traceability.
"""

import io
import json
import logging
import zipfile
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from dashboard.api.services.artifact_service import ArtifactService
from dashboard.api.services.coverage_service import CoverageService
from dashboard.api.services.session_service import SessionService
from dashboard.api.services.test_service import TestService

logger = logging.getLogger(__name__)

EXPORT_VERSION = "1.0"


class ExportService:
    """Service for assembling downloadable data packages."""

    def __init__(
        self,
        session_service: SessionService,
        artifact_service: ArtifactService,
        coverage_service: CoverageService,
        test_service: TestService,
    ):
        """Initialize export service.

        Args:
            session_service: Service for session data
            artifact_service: Service for artifact/encoding data
            coverage_service: Service for coverage data
            test_service: Service for test discovery and execution
        """
        self._session_service = session_service
        self._artifact_service = artifact_service
        self._coverage_service = coverage_service
        self._test_service = test_service

    def export_session_json(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Export session data as a JSON-serializable dict.

        Returns a complete session export with progress summary and metadata.

        Args:
            session_id: Session identifier

        Returns:
            Export dict with session data, progress, and metadata.
            None if session not found.
        """
        session = self._session_service.get_session(session_id)
        if not session:
            return None

        progress = self._session_service.get_progress(session_id)

        return {
            "export_type": "session",
            "export_version": EXPORT_VERSION,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "session": session,
            "progress": progress,
        }

    def export_session_zip(self, session_id: str) -> Optional[io.BytesIO]:
        """Export session data as a ZIP archive.

        Creates a ZIP file containing:
        - session.json: Full session data
        - progress.json: Session progress summary
        - encoding/*.lp: LP files for the session's reference
        - tests.json: Test results for the reference
        - manifest.json: Export metadata

        If encoding or test retrieval fails, an error description file
        is included in the archive instead.

        Args:
            session_id: Session identifier

        Returns:
            BytesIO containing the ZIP archive, or None if session not found.
        """
        session = self._session_service.get_session(session_id)
        if not session:
            return None

        progress = self._session_service.get_progress(session_id)
        reference = session["reference"]

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            # Session data
            zf.writestr(
                "session.json",
                json.dumps(session, indent=2, ensure_ascii=False, default=str),
            )

            # Progress summary
            if progress:
                zf.writestr(
                    "progress.json",
                    json.dumps(progress, indent=2, ensure_ascii=False, default=str),
                )

            # Encoding LP files
            try:
                encoding = self._artifact_service.get_encoding(reference)
                if encoding.get("exists") and encoding.get("files"):
                    for lp_file in encoding["files"]:
                        filename = lp_file.get("name", "unknown.lp")
                        content = lp_file.get("content", "")
                        zf.writestr(f"encoding/{filename}", content)
                elif not encoding.get("exists"):
                    zf.writestr(
                        "encoding/_no_encoding.txt",
                        f"No encoding found for reference: {reference}\n",
                    )
            except Exception as e:
                logger.warning(f"Failed to get encoding for {reference}: {e}")
                zf.writestr(
                    "encoding/_error.txt",
                    f"Failed to retrieve encoding for {reference}:\n{e}\n",
                )

            # Test results
            try:
                test_results = self._test_service.run_suite(reference=reference)
                zf.writestr(
                    "tests.json",
                    json.dumps(
                        test_results, indent=2, ensure_ascii=False, default=str
                    ),
                )
            except Exception as e:
                logger.warning(f"Failed to run tests for {reference}: {e}")
                zf.writestr(
                    "tests_error.txt",
                    f"Failed to run tests for {reference}:\n{e}\n",
                )

            # Manifest
            manifest = {
                "export_type": "session_archive",
                "export_version": EXPORT_VERSION,
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "session_id": session_id,
                "reference": reference,
                "contents": [name for name in zf.namelist()],
            }
            zf.writestr(
                "manifest.json",
                json.dumps(manifest, indent=2, ensure_ascii=False, default=str),
            )

        buf.seek(0)
        return buf

    def export_coverage_json(self) -> Dict[str, Any]:
        """Export full coverage data as a JSON-serializable dict.

        Returns progress, sections, quality metrics, and heatmap data.

        Returns:
            Export dict with all coverage data.
        """
        progress = self._coverage_service.get_overall_progress()
        sections = self._coverage_service.get_section_progress()
        metrics = self._coverage_service.get_quality_metrics()
        heatmap = self._coverage_service.get_heatmap_data()

        return {
            "export_type": "coverage",
            "export_version": EXPORT_VERSION,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "progress": progress,
            "sections": sections,
            "metrics": metrics,
            "heatmap": heatmap,
        }

    def export_query_results_json(
        self,
        pattern: str,
        results: List[Dict[str, Any]],
        world: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Export query results as a JSON-serializable dict.

        Args:
            pattern: The query pattern that was executed
            results: List of result bindings
            world: Optional world context used

        Returns:
            Export dict with query metadata and results.
        """
        return {
            "export_type": "query_results",
            "export_version": EXPORT_VERSION,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "query": {
                "pattern": pattern,
                "world": world,
            },
            "results": results,
            "count": len(results),
        }
