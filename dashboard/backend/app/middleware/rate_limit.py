"""Rate limiting middleware for GraphQL operations."""
import time
import logging
from collections import defaultdict
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)

# In-memory rate limit store (per IP)
_requests: dict = defaultdict(list)

# Rate limits: operation_name -> (max_requests, window_seconds)
RATE_LIMITS = {
    "Login": (5, 60),       # 5 per minute
    "Register": (3, 60),    # 3 per minute
}
DEFAULT_LIMIT = (60, 60)    # 60 per minute for other operations


class GraphQLRateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path != "/graphql" or request.method != "POST":
            return await call_next(request)

        # Get client IP
        client_ip = request.headers.get("X-Real-IP", request.client.host if request.client else "unknown")

        # Try to read operation name from body
        try:
            body = await request.body()
            import json
            data = json.loads(body)
            operation = data.get("operationName", "")
        except Exception:
            operation = ""

        # Get rate limit for this operation
        max_requests, window = RATE_LIMITS.get(operation, DEFAULT_LIMIT)
        key = f"{client_ip}:{operation}"

        # Clean old entries and check limit
        now = time.time()
        _requests[key] = [t for t in _requests[key] if now - t < window]

        if len(_requests[key]) >= max_requests:
            logger.warning("Rate limit exceeded for %s on operation %s", client_ip, operation)
            return JSONResponse(
                status_code=429,
                content={"errors": [{"message": "Too many requests. Please try again later."}]},
            )

        _requests[key].append(now)
        return await call_next(request)
