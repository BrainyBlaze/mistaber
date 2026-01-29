# dashboard/backend/tests/integration/test_subscriptions.py
"""Integration tests for GraphQL subscriptions."""

import pytest


def test_schema_has_subscription():
    """Verify schema includes subscription type."""
    from app.graphql.schema import schema
    assert schema.subscription is not None


def test_subscription_has_query_progress():
    """Verify query_progress subscription exists."""
    from app.graphql.schema import schema
    # Use GraphQL introspection to check subscription fields
    result = schema.execute_sync(
        "{ __schema { subscriptionType { fields { name } } } }"
    )
    assert result.errors is None
    fields = result.data["__schema"]["subscriptionType"]["fields"]
    field_names = [f["name"] for f in fields]
    assert "queryProgress" in field_names


def test_subscription_has_terminal_output():
    """Verify terminal_output subscription exists."""
    from app.graphql.schema import schema
    result = schema.execute_sync(
        "{ __schema { subscriptionType { fields { name } } } }"
    )
    assert result.errors is None
    fields = result.data["__schema"]["subscriptionType"]["fields"]
    field_names = [f["name"] for f in fields]
    assert "terminalOutput" in field_names


def test_subscription_has_test_progress():
    """Verify test_progress subscription exists."""
    from app.graphql.schema import schema
    result = schema.execute_sync(
        "{ __schema { subscriptionType { fields { name } } } }"
    )
    assert result.errors is None
    fields = result.data["__schema"]["subscriptionType"]["fields"]
    field_names = [f["name"] for f in fields]
    assert "testProgress" in field_names


@pytest.mark.asyncio
async def test_query_progress_subscription_yields_values():
    """Verify query_progress subscription yields progress updates."""
    from app.graphql.subscriptions import Subscription

    subscription = Subscription()
    results = []

    async for progress in subscription.query_progress(query_id="test-123"):
        results.append(progress)
        if progress.status == "complete":
            break

    # Should have yielded multiple progress updates
    assert len(results) > 1

    # First result should be running
    assert results[0].status == "running"
    assert results[0].query_id == "test-123"

    # Last result should be complete
    assert results[-1].status == "complete"
    assert results[-1].progress == 100


@pytest.mark.asyncio
async def test_terminal_output_subscription_yields_line():
    """Verify terminal_output subscription yields at least one line."""
    from app.graphql.subscriptions import Subscription

    subscription = Subscription()

    async for line in subscription.terminal_output():
        assert line.text == "Terminal ready"
        assert line.timestamp > 0
        break  # Only check first line


@pytest.mark.asyncio
async def test_test_progress_subscription_yields_status():
    """Verify test_progress subscription yields test status."""
    from app.graphql.subscriptions import Subscription

    subscription = Subscription()

    async for progress in subscription.test_progress(suite_id="suite-456"):
        assert progress.suite_id == "suite-456"
        assert progress.status == "pending"
        assert progress.progress == 0
        break  # Only check first update
