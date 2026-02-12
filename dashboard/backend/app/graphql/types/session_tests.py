# dashboard/backend/app/graphql/types/session_tests.py
"""GraphQL types for session test operations."""

from enum import Enum
from typing import List, Optional

import strawberry


@strawberry.enum
class SessionTestType(Enum):
    """Type of session test file."""

    QUERY = "query"  # .lp files — ASP scenarios
    QUERY_HLL = "query_hll"  # .hll files — HLL scenarios (compiled to .lp)
    TEST = "test"  # .py files — pytest tests


@strawberry.type
class SessionTestResult:
    """Result of running a session test."""

    passed: bool
    output: str
    duration_ms: float
    atoms: Optional[List[str]] = None  # For .lp files — derived atoms
    error: Optional[str] = None
    ran_at: str = ""  # ISO timestamp


@strawberry.type
class SessionTestFile:
    """A test or query file in a session's artifacts."""

    name: str
    filename: str
    type: SessionTestType
    last_result: Optional[SessionTestResult] = None
