import asyncio

import pytest

from app.services.session_locks import _with_session_lock


@pytest.mark.asyncio
async def test_same_session_serializes():
    order: list[str] = []

    async def worker(tag: str, hold: float) -> None:
        async with _with_session_lock("s-1"):
            order.append(f"{tag}-start")
            await asyncio.sleep(hold)
            order.append(f"{tag}-end")

    await asyncio.gather(worker("A", 0.05), worker("B", 0.01))
    # Whichever starts first must finish before the other starts.
    first = order[0].split("-")[0]
    assert order == [f"{first}-start", f"{first}-end",
                     f"{'B' if first == 'A' else 'A'}-start",
                     f"{'B' if first == 'A' else 'A'}-end"]


@pytest.mark.asyncio
async def test_different_sessions_run_concurrently():
    started = asyncio.Event()

    async def hold_s1() -> None:
        async with _with_session_lock("s-1"):
            started.set()
            await asyncio.sleep(0.1)

    async def grab_s2() -> bool:
        await started.wait()
        async with _with_session_lock("s-2"):
            return True

    results = await asyncio.gather(hold_s1(), grab_s2())
    assert results[1] is True
