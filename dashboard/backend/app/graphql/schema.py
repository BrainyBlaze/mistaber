# dashboard/backend/app/graphql/schema.py
"""GraphQL schema definition."""

import strawberry
from typing import Optional, List

from app.graphql.types.ontology import Predicate
from app.graphql.resolvers.ontology import get_predicates, get_predicate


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


schema = strawberry.Schema(query=Query)
