"""Rate limiting middleware for GraphQL and API operations."""

import json
import logging
import os
import re
import time
from collections import defaultdict

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)

# In-memory rate limit store (per IP)
_requests: dict[str, list[float]] = defaultdict(list)

# Rate limits: operation_name -> (max_requests, window_seconds)
RATE_LIMITS = {
    "Login": (3, 300),  # 3 per 5 minutes
    "Register": (2, 600),  # 2 per 10 minutes
}
DEFAULT_LIMIT = (60, 60)  # 60 per minute for other operations

# Patterns to detect auth mutations in query text (fallback when operationName missing)
_LOGIN_RE = re.compile(r"\blogin\s*\(", re.IGNORECASE)
_REGISTER_RE = re.compile(r"\bregister\s*\(", re.IGNORECASE)


def _get_client_ip(request: Request) -> str:
    """Get client IP, only trusting proxy headers when behind a known proxy."""
    trusted_proxy = os.environ.get("TRUSTED_PROXY", "")
    client_host = request.client.host if request.client else "unknown"

    if trusted_proxy and client_host == trusted_proxy:
        forwarded = request.headers.get("X-Forwarded-For", "")
        if forwarded:
            return forwarded.split(",")[0].strip()

    return client_host


def _detect_operation(data: dict) -> str:
    """Detect operation from operationName or by inspecting the query text."""
    op = data.get("operationName") or ""
    if op in RATE_LIMITS:
        return op
    # Fallback: inspect query text for auth mutations
    query = data.get("query", "")
    if _LOGIN_RE.search(query):
        return "Login"
    if _REGISTER_RE.search(query):
        return "Register"
    return op


class GraphQLRateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        is_graphql = request.url.path == "/graphql" and request.method == "POST"
        is_api = request.url.path.startswith("/api/")

        if not is_graphql and not is_api:
            return await call_next(request)

        # Get client IP using secure detection
        client_ip = _get_client_ip(request)

        # Parse operation from body (only for GraphQL POST)
        operation = ""
        if is_graphql:
            try:
                body = await request.body()
                data = json.loads(body)
                operation = _detect_operation(data)
            except Exception:
                operation = ""

        # Get rate limit for this operation
        max_requests, window = RATE_LIMITS.get(operation, DEFAULT_LIMIT)
        key = f"{client_ip}:{operation}"

        # Clean old entries and check limit
        now = time.time()
        entries = [t for t in _requests[key] if now - t < window]

        if len(entries) >= max_requests:
            logger.warning("Rate limit exceeded for %s on operation %s", client_ip, operation)
            return JSONResponse(
                status_code=429,
                content={"errors": [{"message": "Too many requests. Please try again later."}]},
            )

        entries.append(now)
        # Prune empty keys to prevent unbounded memory growth
        if entries:
            _requests[key] = entries
        elif key in _requests:
            del _requests[key]

        return await call_next(request)
