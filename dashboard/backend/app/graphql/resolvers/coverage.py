# dashboard/backend/app/graphql/resolvers/coverage.py
"""Resolvers for coverage queries - derives metrics from corpus manifest."""

from typing import Optional

from app.graphql.resolvers.corpus import get_corpus_coverage
from app.graphql.types.coverage import CoverageMetric, CoverageReport


def get_coverage(worktree_path: Optional[str] = None) -> CoverageReport:
    """
    Get coverage report derived from corpus-manifest.yaml.

    Maps corpus data to three coverage dimensions:
    - code: test pass rate (tests_passed / tests_total across encoded seifim)
    - feature: encoding coverage (seifim encoded / estimated total)
    - api: source attribution rate (seifim with makor / total encoded)

    Args:
        worktree_path: Optional worktree path for session-aware lookups

    Returns:
        CoverageReport with real metrics from the manifest
    """
    corpus = get_corpus_coverage(worktree_path)

    # --- Test pass rate (mapped to "code") ---
    tests_passed = 0
    tests_total = 0
    untested = []
    for seif in corpus.encoded_seifim:
        if seif.tests_total is not None and seif.tests_total > 0:
            tests_passed += seif.tests_passed or 0
            tests_total += seif.tests_total
        else:
            untested.append(seif.reference)

    test_pct = (tests_passed / tests_total * 100) if tests_total > 0 else 0.0

    code = CoverageMetric(
        percentage=round(test_pct, 1),
        covered=tests_passed,
        total=tests_total,
        uncovered_items=untested,
    )

    # --- Encoding coverage (mapped to "feature") ---
    total_estimated = sum(s.total_seifim for s in corpus.sections)
    encoded_count = corpus.progress.total_seifim_encoded
    encoding_pct = (encoded_count / total_estimated * 100) if total_estimated > 0 else 0.0

    uncovered_sections = [
        f"{s.name} ({s.siman_range}): {s.encoded_seifim}/{s.total_seifim}"
        for s in corpus.sections
        if s.encoded_seifim < s.total_seifim
    ]

    feature = CoverageMetric(
        percentage=round(encoding_pct, 1),
        covered=encoded_count,
        total=total_estimated,
        uncovered_items=uncovered_sections,
    )

    # --- Source attribution rate (mapped to "api") ---
    with_makor = sum(1 for s in corpus.encoded_seifim if s.makor_count and s.makor_count > 0)
    total_encoded = len(corpus.encoded_seifim)
    makor_pct = (with_makor / total_encoded * 100) if total_encoded > 0 else 0.0

    without_makor = [
        s.reference for s in corpus.encoded_seifim if not s.makor_count or s.makor_count == 0
    ]

    api = CoverageMetric(
        percentage=round(makor_pct, 1),
        covered=with_makor,
        total=total_encoded,
        uncovered_items=without_makor,
    )

    aggregate = (code.percentage + feature.percentage + api.percentage) / 3

    return CoverageReport(
        code=code,
        feature=feature,
        api=api,
        aggregate=round(aggregate, 1),
    )
