"""Path-discipline tests for validate-stage tech-health checks."""

from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENGINE_TESTS = PROJECT_ROOT / "tests" / "engine"


def test_tech_health_tests_do_not_inspect_session_artifacts() -> None:
    """Tech-health tests must stay independent of interactive QA artifacts."""

    forbidden = ".mistaber-artifacts"
    offenders: list[str] = []
    for path in sorted(ENGINE_TESTS.glob("test_tech_health*.py")):
        text = path.read_text(encoding="utf-8")
        for line_no, line in enumerate(text.splitlines(), start=1):
            if forbidden in line:
                rel = path.relative_to(PROJECT_ROOT)
                offenders.append(f"{rel}:{line_no}: {line.strip()}")

    assert offenders == [], (
        "Tech-health tests must not inspect session QA artifacts:\n" + "\n".join(offenders)
    )
