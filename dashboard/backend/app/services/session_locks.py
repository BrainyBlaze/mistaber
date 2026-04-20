"""Per-session asyncio.Lock registry.

In-process coordination primitive. All git-service and cleanup-worker
entry points that operate on a single session_id acquire this lock first
so concurrent create/sync/delete on the same session_id serialize.

Single-process only. Multi-container deployments must switch to Postgres
advisory locks (see spec §11).
"""

import asyncio
from collections import defaultdict
from contextlib import asynccontextmanager
from typing import AsyncIterator

_session_locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)


@asynccontextmanager
async def _with_session_lock(session_id: str) -> AsyncIterator[None]:
    async with _session_locks[session_id]:
        yield
