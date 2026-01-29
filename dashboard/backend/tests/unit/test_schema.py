# dashboard/backend/tests/unit/test_schema.py
import pytest
from strawberry import Schema

def test_schema_has_query_type():
    from app.graphql.schema import schema
    assert schema.query is not None
    assert hasattr(schema, 'execute_sync')

def test_health_query_returns_status():
    from app.graphql.schema import schema
    result = schema.execute_sync("{ health { status } }")
    assert result.errors is None
    assert result.data["health"]["status"] == "ok"
