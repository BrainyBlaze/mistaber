# dashboard/backend/app/graphql/resolvers/coverage.py
"""Resolvers for coverage queries."""

from app.graphql.types.coverage import CoverageReport, CoverageMetric


def get_coverage() -> CoverageReport:
    """
    Get coverage report from pytest-cov and custom metrics.

    For now, returns placeholder data. Will be wired to actual
    coverage tools later.

    Returns:
        CoverageReport with code, feature, and API metrics
    """
    code = CoverageMetric(
        percentage=0.0,
        covered=0,
        total=100,
        uncovered_items=[]
    )

    feature = CoverageMetric(
        percentage=0.0,
        covered=0,
        total=0,
        uncovered_items=[]
    )

    api = CoverageMetric(
        percentage=100.0,
        covered=10,
        total=10,
        uncovered_items=[]
    )

    aggregate = (code.percentage + feature.percentage + api.percentage) / 3

    return CoverageReport(
        code=code,
        feature=feature,
        api=api,
        aggregate=aggregate
    )
