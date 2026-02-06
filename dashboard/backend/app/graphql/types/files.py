# dashboard/backend/app/graphql/types/files.py
"""GraphQL types for file system operations."""

from enum import Enum
from typing import List, Optional

import strawberry


@strawberry.enum
class FileType(Enum):
    """Type of file in the ontology."""

    FILE = "file"
    DIRECTORY = "directory"


@strawberry.type
class OntologyFile:
    """A file or directory in the ontology structure."""

    name: str
    path: str
    file_type: FileType
    size: Optional[int] = None
    extension: Optional[str] = None
    children: Optional[List["OntologyFile"]] = None


@strawberry.type
class TestFile:
    """A test file in the tests directory."""

    id: str
    name: str
    path: str
    module: str  # e.g., "engine", "dsl", "ontology", "integration"
    test_count: Optional[int] = None


@strawberry.type
class TestResult:
    """Result of running a test."""

    test_id: str
    name: str
    passed: bool
    duration_ms: float
    error_message: Optional[str] = None
    output: Optional[str] = None


@strawberry.type
class TestSuiteResult:
    """Result of running a test suite."""

    total: int
    passed: int
    failed: int
    duration_ms: float
    results: List[TestResult]
