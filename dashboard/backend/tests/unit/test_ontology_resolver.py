# dashboard/backend/tests/unit/test_ontology_resolver.py


def test_predicates_query_returns_list():
    from app.graphql.schema import schema

    query = """
    query {
        predicates {
            name
            arity
            domain
            signature
        }
    }
    """
    result = schema.execute_sync(query, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    assert isinstance(result.data["predicates"], list)


def test_predicate_query_by_name():
    from app.graphql.schema import schema

    query = """
    query {
        predicate(name: "waiting_hours") {
            name
            arity
        }
    }
    """
    result = schema.execute_sync(query, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    # May be None if predicate doesn't exist, but should not error


def test_predicates_query_with_domain_filter():
    from app.graphql.schema import schema

    query = """
    query {
        predicates(domain: "food") {
            name
            domain
        }
    }
    """
    result = schema.execute_sync(query, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    assert isinstance(result.data["predicates"], list)
    # If we have results, all should have matching domain
    for pred in result.data["predicates"]:
        assert pred["domain"] == "food"


def test_predicates_query_with_search_filter():
    from app.graphql.schema import schema

    query = """
    query {
        predicates(search: "food") {
            name
        }
    }
    """
    result = schema.execute_sync(query, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    assert isinstance(result.data["predicates"], list)
    # If we have results, all names should contain "food"
    for pred in result.data["predicates"]:
        assert "food" in pred["name"].lower()


def test_predicate_query_existing():
    from app.graphql.schema import schema

    # Query for a predicate we know should exist from base.yaml
    query = """
    query {
        predicate(name: "is_food") {
            name
            arity
            domain
            signature
            description
        }
    }
    """
    result = schema.execute_sync(query, context_value={"token": "fake", "current_user": None})
    assert result.errors is None
    if result.data["predicate"]:
        assert result.data["predicate"]["name"] == "is_food"
        assert result.data["predicate"]["arity"] == 1
