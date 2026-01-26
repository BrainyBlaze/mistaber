"""Regression tracking API routes."""

from typing import Optional

from fastapi import APIRouter, HTTPException

from dashboard.api.services.regression_service import RegressionService

router = APIRouter(prefix="/api/regression", tags=["regression"])

_regression_service: Optional[RegressionService] = None


def _get_regression_service() -> RegressionService:
    global _regression_service
    if _regression_service is None:
        _regression_service = RegressionService()
    return _regression_service


@router.post("/save")
async def save_results(reference: str, results: dict):
    """Save test results to history."""
    service = _get_regression_service()
    return service.save_results(reference, results)


@router.post("/baseline")
async def save_baseline(reference: str, results: dict):
    """Save current results as baseline."""
    service = _get_regression_service()
    return service.save_baseline(reference, results)


@router.get("/baseline/{reference}")
async def get_baseline(reference: str):
    """Get baseline for reference."""
    service = _get_regression_service()
    baseline = service.get_baseline(reference)
    if not baseline:
        raise HTTPException(status_code=404, detail="No baseline found")
    return baseline


@router.get("/history/{reference}")
async def get_history(reference: str, limit: int = 20):
    """Get test history for reference."""
    service = _get_regression_service()
    return service.get_history(reference, limit)


@router.post("/compare")
async def compare_with_baseline(reference: str, results: dict):
    """Compare results with baseline."""
    service = _get_regression_service()
    return service.compare_with_baseline(reference, results)
