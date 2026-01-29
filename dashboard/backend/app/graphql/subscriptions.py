# dashboard/backend/app/graphql/subscriptions.py
"""GraphQL subscription types for real-time updates."""

import strawberry
from typing import AsyncGenerator
import asyncio
import time


@strawberry.type
class QueryProgress:
    """Progress update for a running query."""

    query_id: str
    status: str
    progress: float
    message: str


@strawberry.type
class TerminalLine:
    """A single line of terminal output."""

    text: str
    timestamp: float


@strawberry.type
class TestProgress:
    """Progress update for a running test suite."""

    suite_id: str
    test_name: str
    status: str
    progress: float


@strawberry.type
class Subscription:
    """Root subscription type for real-time updates."""

    @strawberry.subscription
    async def query_progress(
        self, query_id: str
    ) -> AsyncGenerator[QueryProgress, None]:
        """
        Subscribe to progress updates for a running query.

        Args:
            query_id: The ID of the query to track

        Yields:
            QueryProgress updates as the query executes
        """
        # Placeholder - will be connected to actual query execution
        for i in range(10):
            yield QueryProgress(
                query_id=query_id,
                status="running",
                progress=i * 10,
                message=f"Processing step {i+1}/10",
            )
            await asyncio.sleep(0.1)
        yield QueryProgress(
            query_id=query_id,
            status="complete",
            progress=100,
            message="Done",
        )

    @strawberry.subscription
    async def terminal_output(self) -> AsyncGenerator[TerminalLine, None]:
        """
        Subscribe to terminal output stream.

        Yields:
            TerminalLine objects as terminal output is produced
        """
        # Placeholder - will be connected to terminal manager
        yield TerminalLine(text="Terminal ready", timestamp=time.time())

    @strawberry.subscription
    async def test_progress(
        self, suite_id: str
    ) -> AsyncGenerator[TestProgress, None]:
        """
        Subscribe to progress updates for a test suite.

        Args:
            suite_id: The ID of the test suite to track

        Yields:
            TestProgress updates as tests execute
        """
        # Placeholder - will be connected to test runner
        yield TestProgress(
            suite_id=suite_id,
            test_name="placeholder",
            status="pending",
            progress=0,
        )
