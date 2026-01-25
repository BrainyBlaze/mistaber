"""Artifact and test API routes.

Provides REST endpoints for:
- Artifact/corpus file access
- Source text retrieval
- Test discovery and execution
"""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException

from dashboard.api.models import (
    CorpusReference,
    EncodingResponse,
    EncodingFile,
    ExtractedRule,
    SourceTextResponse,
    TestCase,
    TestResult,
    TestSuiteResponse,
)
from dashboard.api.services.artifact_service import ArtifactService
from dashboard.api.services.test_service import TestService
from dashboard.api.routes.engine import get_engine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["artifacts"])

# Services (initialized on first use)
_artifact_service: Optional[ArtifactService] = None
_test_service: Optional[TestService] = None


def get_artifact_service() -> ArtifactService:
    """Get or create artifact service."""
    global _artifact_service
    if _artifact_service is None:
        engine = get_engine()
        _artifact_service = ArtifactService(engine.ontology_path)
    return _artifact_service


def get_test_service() -> TestService:
    """Get or create test service."""
    global _test_service
    if _test_service is None:
        engine = get_engine()
        _test_service = TestService(engine._engine)
    return _test_service


# =============================================================================
# Artifact Endpoints
# =============================================================================


@router.get("/artifacts", response_model=list[CorpusReference])
async def list_artifacts() -> list[CorpusReference]:
    """List all available corpus references.

    Returns directory listing of encoded references with file counts.
    """
    try:
        service = get_artifact_service()
        refs = service.list_corpus_references()
        return [CorpusReference(**r) for r in refs]
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to list artifacts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artifacts/{reference}/encoding", response_model=EncodingResponse)
async def get_encoding(reference: str) -> EncodingResponse:
    """Get encoding files for a reference.

    Returns LP files with extracted rules and predicates.

    Args:
        reference: Reference string (e.g., 'YD 87' or 'yd_87')
    """
    try:
        service = get_artifact_service()
        data = service.get_encoding(reference)
        return EncodingResponse(
            reference=data["reference"],
            exists=data["exists"],
            files=[EncodingFile(**f) for f in data.get("files", [])],
            rules=[ExtractedRule(**r) for r in data.get("rules", [])],
            predicates_used=data.get("predicates_used", []),
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to get encoding: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artifacts/{reference}/source", response_model=SourceTextResponse)
async def get_source_text(reference: str) -> SourceTextResponse:
    """Get source text for a reference.

    Returns Hebrew source text and Sefaria reference.

    Args:
        reference: Reference string (e.g., 'YD 87:3')
    """
    try:
        service = get_artifact_service()
        data = service.get_source_text(reference)
        return SourceTextResponse(**data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to get source text: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artifacts/vocabulary")
async def get_vocabulary():
    """Get vocabulary definitions from base.yaml.

    Returns predicates, sorts, and enumerations.
    """
    try:
        service = get_artifact_service()
        vocab = service.get_vocabulary()
        return vocab
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to get vocabulary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# Test Endpoints
# =============================================================================


@router.get("/tests")
async def list_tests(reference: Optional[str] = None):
    """List available tests.

    Args:
        reference: Optional reference filter (e.g., 'yd_87')

    Returns:
        Dict with tests list and count.
    """
    try:
        service = get_test_service()
        tests = service.discover_tests(reference)
        return {
            "tests": [TestCase(**t) for t in tests],
            "count": len(tests),
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to list tests: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tests/run", response_model=TestSuiteResponse)
async def run_tests(reference: Optional[str] = None) -> TestSuiteResponse:
    """Run test suite.

    Args:
        reference: Optional reference filter

    Returns:
        Test suite results with pass/fail counts and individual results.
    """
    try:
        service = get_test_service()
        results = service.run_suite(reference)
        return TestSuiteResponse(
            total=results["total"],
            passed=results["passed"],
            failed=results["failed"],
            skipped=results["skipped"],
            results=[TestResult(**r) for r in results["results"]],
            pass_rate=results["pass_rate"],
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to run tests: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tests/{test_id}/run", response_model=TestResult)
async def run_single_test(test_id: str) -> TestResult:
    """Run a single test by ID.

    Args:
        test_id: Test identifier

    Returns:
        Individual test result.
    """
    try:
        service = get_test_service()
        tests = service.discover_tests()
        test = next((t for t in tests if t["id"] == test_id), None)
        if not test:
            raise HTTPException(status_code=404, detail=f"Test not found: {test_id}")
        result = service.run_test(test)
        return TestResult(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to run test: {e}")
        raise HTTPException(status_code=500, detail=str(e))
