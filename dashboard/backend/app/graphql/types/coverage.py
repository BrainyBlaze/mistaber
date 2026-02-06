# dashboard/backend/app/graphql/types/coverage.py
"""GraphQL types for coverage reporting."""

from typing import List

import strawberry


@strawberry.type
class CoverageMetric:
    """Represents a single coverage metric (code, feature, or API)."""

    percentage: float
    covered: int
    total: int
    uncovered_items: List[str]


@strawberry.type
class CoverageReport:
    """Aggregate coverage report containing all metrics."""

    code: CoverageMetric
    feature: CoverageMetric
    api: CoverageMetric
    aggregate: float
