"""Server-Sent Events endpoints for live progress streaming.

Provides SSE streams for:
- Test suite execution progress (test-by-test updates)
"""

import json
import logging
import asyncio
from typing import Optional

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from dashboard.api.routes.engine import get_engine
from dashboard.api.services.test_service import TestService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sse", tags=["sse"])

# Service
_test_service: Optional[TestService] = None


def _get_test_service() -> TestService:
    """Get or create test service."""
    global _test_service
    if _test_service is None:
        engine = get_engine()
        _test_service = TestService(engine._engine)
    return _test_service


def _format_sse(event: str, data: dict) -> str:
    """Format a dict as an SSE message."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def _stream_test_execution(reference: Optional[str] = None):
    """Generator that streams test execution progress via SSE.

    Yields SSE events:
    - test:start — suite is starting, includes total count
    - test:progress — a single test completed, includes result + running counts
    - test:complete — all tests finished, includes final summary
    - test:error — an error occurred
    """
    try:
        service = _get_test_service()
        tests = service.discover_tests(reference)
        total = len(tests)

        # Start event
        yield _format_sse("test:start", {
            "total": total,
            "reference": reference,
        })

        passed = 0
        failed = 0
        skipped = 0
        results = []

        for idx, test in enumerate(tests):
            result = service.run_test(test)
            results.append(result)

            if result["passed"]:
                passed += 1
            else:
                failed += 1

            # Progress event
            yield _format_sse("test:progress", {
                "index": idx,
                "total": total,
                "test_id": test["id"],
                "test_name": test["name"],
                "category": test.get("category", "positive"),
                "passed": result["passed"],
                "diagnosis": result.get("diagnosis"),
                "running_passed": passed,
                "running_failed": failed,
                "running_skipped": skipped,
                "progress_pct": round(((idx + 1) / total) * 100, 1),
            })

            # Small yield to allow SSE flush
            await asyncio.sleep(0.01)

        # Complete event
        pass_rate = round((passed / total * 100), 1) if total > 0 else 0
        yield _format_sse("test:complete", {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "pass_rate": pass_rate,
            "results": results,
        })

    except Exception as e:
        logger.exception(f"SSE test execution error: {e}")
        yield _format_sse("test:error", {"error": str(e)})


@router.get("/tests/run")
async def stream_test_execution(reference: Optional[str] = None):
    """Stream test execution progress via SSE.

    Returns a text/event-stream response with real-time test results.
    """
    return StreamingResponse(
        _stream_test_execution(reference),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
