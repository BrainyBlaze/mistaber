# dashboard/backend/app/graphql/schema.py
"""GraphQL schema definition."""

import strawberry
from typing import Optional, List

from app.graphql.types.ontology import Predicate
from app.graphql.types.query import QueryResult
from app.graphql.resolvers.ontology import get_predicates, get_predicate
from app.graphql.resolvers.query import execute_query as _execute_query
from app.graphql.resolvers.query import execute_file as _execute_file


@strawberry.type
class HealthStatus:
    """Health check status response."""

    status: str
    version: str = "1.0.0"


@strawberry.type
class Query:
    """Root query type."""

    @strawberry.field
    def health(self) -> HealthStatus:
        """Check API health status."""
        return HealthStatus(status="ok")

    @strawberry.field
    def predicates(
        self,
        domain: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[Predicate]:
        """
        Query predicates from the ontology.

        Args:
            domain: Filter by domain (first sort in signature)
            search: Search term for predicate names

        Returns:
            List of predicates matching the filters
        """
        return get_predicates(domain, search)

    @strawberry.field
    def predicate(self, name: str) -> Optional[Predicate]:
        """
        Get a single predicate by name.

        Args:
            name: The predicate name

        Returns:
            The predicate if found, None otherwise
        """
        return get_predicate(name)


@strawberry.type
class Mutation:
    """Root mutation type."""

    @strawberry.mutation
    def execute_query(
        self,
        pattern: str,
        world: Optional[str] = None,
    ) -> QueryResult:
        """
        Execute a Clingo query pattern.

        Args:
            pattern: ASP atom pattern like "world(X)" or "waiting_hours(W, H)"
            world: Optional world context for the query

        Returns:
            QueryResult with atoms, timing, and any warnings
        """
        return _execute_query(pattern, world)

    @strawberry.mutation
    def execute_file(self, path: str) -> QueryResult:
        """
        Execute queries from a .lp file.

        Args:
            path: Path to the .lp file to execute

        Returns:
            QueryResult with atoms from file execution
        """
        return _execute_file(path)


schema = strawberry.Schema(query=Query, mutation=Mutation)
