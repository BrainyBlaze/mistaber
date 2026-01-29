# dashboard/backend/app/graphql/types/ontology.py
"""GraphQL types for ontology entities."""

import strawberry
from typing import Optional, List


@strawberry.type
class Predicate:
    """Represents a predicate in the halachic ontology."""

    name: str
    arity: int
    domain: str
    signature: str
    description: Optional[str] = None


@strawberry.type
class Rule:
    """Represents a halachic rule in ASP format."""

    id: str
    file: str
    line: int
    head: str
    body: List[str]
    worlds: List[str]
