# dashboard/backend/tests/unit/test_schema.py


def test_schema_has_query_type():
    from app.graphql.schema import schema

    assert schema.query is not None
    assert hasattr(schema, "execute_sync")


def test_health_query_returns_status():
    from app.graphql.schema import schema

    result = schema.execute_sync("{ health { status } }")
    assert result.errors is None
    assert result.data["health"]["status"] == "ok"


def test_predicates_returns_empty_without_auth():
    """Unauthenticated predicates query returns empty list."""
    from app.graphql.schema import schema

    result = schema.execute_sync(
        "{ predicates { name } }",
        context_value={"token": None, "current_user": None},
    )
    assert result.errors is None
    assert result.data["predicates"] == []


def test_file_content_returns_null_without_auth():
    """Unauthenticated file_content query returns null."""
    from app.graphql.schema import schema

    result = schema.execute_sync(
        '{ fileContent(path: "mistaber/ontology/base/sorts.lp") }',
        context_value={"token": None, "current_user": None},
    )
    assert result.errors is None
    assert result.data["fileContent"] is None


def test_execute_query_requires_auth():
    """Unauthenticated execute_query mutation returns error."""
    from app.graphql.schema import schema

    result = schema.execute_sync(
        'mutation { executeQuery(pattern: "world(X)") { atoms { predicate } } }',
        context_value={"token": None, "current_user": None},
    )
    assert result.errors is not None
    assert "Authentication required" in str(result.errors[0])


def test_introspection_blocked_without_auth():
    """Unauthenticated introspection queries are rejected."""
    from app.graphql.schema import schema

    result = schema.execute_sync("{ __schema { queryType { name } } }")
    assert result.errors is not None
    assert "Authentication required" in str(result.errors[0])


def test_introspection_allowed_with_auth():
    """Authenticated introspection queries succeed."""
    from app.graphql.schema import schema

    result = schema.execute_sync(
        "{ __schema { queryType { name } } }",
        context_value={"token": "valid", "current_user": None},
    )
    assert result.errors is None
    assert result.data["__schema"]["queryType"]["name"] == "Query"
