# dashboard/backend/tests/unit/test_coverage_resolver.py
"""Tests for coverage query resolver."""


def test_coverage_query():
    """Test that coverage query returns expected structure."""
    from app.graphql.schema import schema

    query = """
    query {
        coverage {
            code {
                percentage
                covered
                total
            }
            feature {
                percentage
            }
            api {
                percentage
            }
            aggregate
        }
    }
    """
    result = schema.execute_sync(query, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    assert "aggregate" in result.data["coverage"]


def test_coverage_query_full_fields():
    """Test that all coverage metric fields are accessible."""
    from app.graphql.schema import schema

    query = """
    query {
        coverage {
            code {
                percentage
                covered
                total
                uncoveredItems
            }
            feature {
                percentage
                covered
                total
                uncoveredItems
            }
            api {
                percentage
                covered
                total
                uncoveredItems
            }
            aggregate
        }
    }
    """
    result = schema.execute_sync(query, context_value={"token": "fake", "current_user": None})
    assert result.errors is None

    coverage = result.data["coverage"]

    # Verify code metric
    assert coverage["code"]["percentage"] >= 0
    assert coverage["code"]["covered"] >= 0
    assert coverage["code"]["total"] >= 0
    assert isinstance(coverage["code"]["uncoveredItems"], list)

    # Verify feature metric
    assert coverage["feature"]["percentage"] >= 0

    # Verify api metric
    assert coverage["api"]["percentage"] >= 0

    # Verify aggregate is calculated
    assert coverage["aggregate"] >= 0


def test_coverage_aggregate_calculation():
    """Test that aggregate is average of three metrics."""
    from app.graphql.schema import schema

    query = """
    query {
        coverage {
            code { percentage }
            feature { percentage }
            api { percentage }
            aggregate
        }
    }
    """
    result = schema.execute_sync(query, context_value={"token": "fake", "current_user": None})
    assert result.errors is None

    coverage = result.data["coverage"]
    expected_aggregate = (
        coverage["code"]["percentage"]
        + coverage["feature"]["percentage"]
        + coverage["api"]["percentage"]
    ) / 3

    # Resolver rounds aggregate to 1 decimal place
    assert abs(coverage["aggregate"] - round(expected_aggregate, 1)) < 0.01
