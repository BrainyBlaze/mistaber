"""Session-scoped rate limiter with token buckets per (session_id, key_id).

Complements the IP-based `rate_limit.py` in this package.
Applied as a FastAPI dependency on the /api/v1/session/* mount only.
"""

from __future__ import annotations

import time
from collections import OrderedDict
from typing import Any, Callable


class TokenBucket:
    __slots__ = ("capacity", "refill_per_sec", "_tokens", "_last")

    def __init__(self, capacity: float, refill_per_sec: float) -> None:
        self.capacity = float(capacity)
        self.refill_per_sec = float(refill_per_sec)
        self._tokens = float(capacity)
        self._last = time.monotonic()

    def take(self, amount: float = 1.0) -> bool:
        now = time.monotonic()
        self._tokens = min(
            self.capacity,
            self._tokens + (now - self._last) * self.refill_per_sec,
        )
        self._last = now
        if self._tokens >= amount:
            self._tokens -= amount
            return True
        return False


class _LRU(OrderedDict):
    """Tiny LRU used to bound the bucket count."""

    def __init__(self, maxsize: int) -> None:
        super().__init__()
        self._maxsize = maxsize

    def get_or_create(self, key: Any, factory: Callable[[], Any]) -> Any:
        if key in self:
            self.move_to_end(key)
            return self[key]
        if len(self) >= self._maxsize:
            self.popitem(last=False)
        self[key] = factory()
        return self[key]


class SessionRateLimiter:
    """Conjunctive rules per (session_id, key_id):
      - `rpm`  requests per minute (baseline; applies to all)
      - `write_rps`  writes per second (applied to PUT/POST/PATCH/DELETE)
    Both must pass for a write; only rpm applies to reads.
    """

    def __init__(
        self,
        rpm: int = 60,
        write_rps: int = 15,
        maxsize: int = 1024,
    ) -> None:
        self.rpm_buckets: _LRU = _LRU(maxsize=maxsize)
        self.write_buckets: _LRU = _LRU(maxsize=maxsize)
        self.rpm = rpm
        self.write_rps = write_rps

    def allow(self, session_id: str, key_id: int, is_write: bool) -> bool:
        k = (str(session_id), key_id)
        rpm_bucket = self.rpm_buckets.get_or_create(
            k, lambda: TokenBucket(self.rpm, self.rpm / 60.0)
        )
        if not rpm_bucket.take():
            return False
        if is_write:
            w_bucket = self.write_buckets.get_or_create(
                k, lambda: TokenBucket(self.write_rps, self.write_rps)
            )
            if not w_bucket.take():
                return False
        return True


# App-wide singleton. Attached to the /api/v1 mount via require_rate_limit().
limiter = SessionRateLimiter()


def require_rate_limit() -> Callable:
    """FastAPI dependency factory. Determines is_write from request.method.

    Depends transitively on require_session_key — FastAPI deduplicates, so
    the principal lookup runs once per request.
    """
    from fastapi import Depends, HTTPException, Request

    from app.api.deps.session_key import SessionPrincipal, require_session_key

    async def _dep(
        request: Request,
        principal: SessionPrincipal = Depends(require_session_key),
    ) -> None:
        is_write = request.method.upper() in {"POST", "PUT", "PATCH", "DELETE"}
        if not limiter.allow(
            session_id=principal.session_id,
            key_id=principal.key_id,
            is_write=is_write,
        ):
            raise HTTPException(
                status_code=429, detail="rate limit exceeded"
            )

    return _dep
