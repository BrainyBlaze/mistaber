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
class DerivationNode:
    """A node in an xclingo derivation tree."""

    atom: str
    rule: Optional[str] = None
    label: Optional[str] = None
    world: Optional[str] = None
    makor: Optional[str] = None
    children: Optional[List["DerivationNode"]] = None


@strawberry.type
class ExplainResult:
    """Result of explaining an atom via xclingo."""

    atom: str
    world: str
    holds: bool
    using_xclingo: bool
    tree: Optional[strawberry.scalars.JSON] = None
    text_tree: Optional[str] = None
    method: str = "unknown"
    error: Optional[str] = None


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
