"""In-memory POST idempotency cache.

Keyed on `(session_id, Idempotency-Key)`. Value is the full cached response
`(status_code, body_bytes)`. TTL 10 min by default.

Scale-out to Redis if we ever go multi-instance (noted in spec §10).
"""

from __future__ import annotations

import time
from collections import OrderedDict
from typing import Any


class IdempotencyCache:
    """Time- and size-bounded LRU cache for POST responses."""

    def __init__(self, maxsize: int = 10_000, ttl_sec: int = 600) -> None:
        self._data: OrderedDict[tuple, tuple[float, Any]] = OrderedDict()
        self._maxsize = maxsize
        self._ttl = ttl_sec

    def get(self, key: tuple) -> Any:
        if key not in self._data:
            return None
        stamp, value = self._data[key]
        if time.monotonic() - stamp > self._ttl:
            del self._data[key]
            return None
        self._data.move_to_end(key)
        return value

    def set(self, key: tuple, value: Any) -> None:
        self._data[key] = (time.monotonic(), value)
        self._data.move_to_end(key)
        if len(self._data) > self._maxsize:
            self._data.popitem(last=False)


# App-wide singleton, used by the POST route handlers on /api/v1/session/*/notes
# and /source-chain in Task 1.11.
cache = IdempotencyCache()
