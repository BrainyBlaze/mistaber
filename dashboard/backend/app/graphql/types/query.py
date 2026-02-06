# dashboard/backend/app/graphql/types/query.py
"""GraphQL types for query execution results."""

from typing import List, Optional

import strawberry


@strawberry.type
class Atom:
    """Represents a single atom in a query result."""

    predicate: str
    arguments: List[str]
    world: Optional[str] = None


@strawberry.type
class QueryResult:
    """Result of executing a Clingo query."""

    atoms: List[Atom]
    grounding_time: float
    solve_time: float
    warnings: List[str]


@strawberry.type
class TestAssertion:
    """A single assertion in a test result."""

    description: str
    passed: bool
    expected: Optional[str] = None
    actual: Optional[str] = None


@strawberry.type
class TestResult:
    """Result of running a test file."""

    name: str
    passed: bool
    assertions: List[TestAssertion]
    duration: float
