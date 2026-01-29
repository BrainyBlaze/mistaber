# dashboard/backend/app/graphql/resolvers/__init__.py
"""GraphQL resolvers."""

from app.graphql.resolvers.ontology import get_predicates, get_predicate
from app.graphql.resolvers.query import execute_query, execute_file

__all__ = ["get_predicates", "get_predicate", "execute_query", "execute_file"]
