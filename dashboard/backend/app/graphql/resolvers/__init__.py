# dashboard/backend/app/graphql/resolvers/__init__.py
"""GraphQL resolvers."""

from app.graphql.resolvers.ontology import get_predicates, get_predicate

__all__ = ["get_predicates", "get_predicate"]
