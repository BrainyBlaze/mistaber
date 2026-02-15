# dashboard/backend/tests/unit/test_query_resolver.py
"""Tests for query execution mutations."""


def test_execute_query_mutation():
    """Test that executeQuery mutation returns expected structure."""
    from app.graphql.schema import schema

    mutation = """
    mutation {
        executeQuery(pattern: "waiting_hours(W, H)") {
            atoms {
                predicate
                arguments
            }
            groundingTime
            solveTime
        }
    }
    """
    result = schema.execute_sync(mutation, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    assert "atoms" in result.data["executeQuery"]
    assert isinstance(result.data["executeQuery"]["atoms"], list)


def test_execute_query_with_world():
    """Test executeQuery with world parameter."""
    from app.graphql.schema import schema

    mutation = """
    mutation {
        executeQuery(pattern: "world(W)", world: "base") {
            atoms {
                predicate
                arguments
                world
            }
            groundingTime
            solveTime
            warnings
        }
    }
    """
    result = schema.execute_sync(mutation, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    assert "atoms" in result.data["executeQuery"]
    assert isinstance(result.data["executeQuery"]["warnings"], list)


def test_execute_query_returns_timing():
    """Test that timing information is returned."""
    from app.graphql.schema import schema

    mutation = """
    mutation {
        executeQuery(pattern: "world(W)") {
            groundingTime
            solveTime
        }
    }
    """
    result = schema.execute_sync(mutation, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    assert "groundingTime" in result.data["executeQuery"]
    assert "solveTime" in result.data["executeQuery"]
    assert isinstance(result.data["executeQuery"]["groundingTime"], float)
    assert isinstance(result.data["executeQuery"]["solveTime"], float)


def test_execute_query_invalid_pattern_returns_warning():
    """Test that invalid patterns return warnings instead of crashing."""
    from app.graphql.schema import schema

    mutation = """
    mutation {
        executeQuery(pattern: "this_predicate_does_not_exist(X)") {
            atoms {
                predicate
                arguments
            }
            warnings
        }
    }
    """
    result = schema.execute_sync(mutation, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    # Should not crash, may return empty atoms or warnings
    assert "atoms" in result.data["executeQuery"]


def test_execute_file_mutation():
    """Test executeFile mutation exists and returns expected structure."""
    from app.graphql.schema import schema

    mutation = """
    mutation {
        executeFile(path: "/nonexistent/path.lp") {
            atoms {
                predicate
                arguments
            }
            warnings
        }
    }
    """
    result = schema.execute_sync(mutation, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    # Should handle missing file gracefully with warning
    assert "atoms" in result.data["executeFile"]
    assert len(result.data["executeFile"]["warnings"]) > 0
