# dashboard/backend/app/graphql/resolvers/tests.py
"""Resolvers for test queries - lists and runs tests."""

import re
import subprocess
from pathlib import Path
from typing import List, Optional

from app.graphql.types.files import TestFile, TestResult, TestSuiteResult


def _find_tests_root() -> Path:
    """Find the tests directory by traversing up to project root."""
    current = Path(__file__).resolve().parent

    for _ in range(10):
        # Check if we're in a worktree
        tests = current / "mistaber" / "tests"
        if tests.exists():
            return tests

        # Check for .git file (worktree indicator)
        git_path = current / ".git"
        if git_path.exists() and git_path.is_file():
            content = git_path.read_text().strip()
            if content.startswith("gitdir:"):
                main_git = Path(content.split(":", 1)[1].strip())
                main_repo = main_git.parent.parent.parent
                tests = main_repo / "mistaber" / "tests"
                if tests.exists():
                    return tests

        parent = current.parent
        if parent == current:
            break
        current = parent

    # Fallback
    return Path(__file__).parent.parent.parent.parent.parent / "mistaber" / "tests"


TESTS_ROOT = _find_tests_root()


def _count_tests_in_file(path: Path) -> int:
    """Count test functions in a Python test file."""
    try:
        content = path.read_text(encoding="utf-8")
        # Count functions starting with test_
        return len(re.findall(r"^\s*def test_", content, re.MULTILINE))
    except Exception:
        return 0


def get_test_files(module: Optional[str] = None) -> List[TestFile]:
    """
    Get list of test files.

    Args:
        module: Optional module filter (e.g., "engine", "dsl", "ontology")

    Returns:
        List of TestFile objects
    """
    if not TESTS_ROOT.exists():
        return []

    results = []
    search_path = TESTS_ROOT / module if module else TESTS_ROOT

    if not search_path.exists():
        return []

    for test_file in search_path.rglob("test_*.py"):
        relative_path = test_file.relative_to(TESTS_ROOT)
        parts = relative_path.parts

        # Determine module from path
        file_module = parts[0] if len(parts) > 1 else "root"

        results.append(
            TestFile(
                id=str(relative_path).replace("/", "_").replace(".py", ""),
                name=test_file.name,
                path=str(relative_path),
                module=file_module,
                test_count=_count_tests_in_file(test_file),
            )
        )

    return sorted(results, key=lambda f: (f.module, f.name))


def get_test_modules() -> List[str]:
    """
    Get list of available test modules.

    Returns:
        List of module names (e.g., ["cli", "dsl", "engine", "ontology", "integration"])
    """
    if not TESTS_ROOT.exists():
        return []

    modules = set()
    for path in TESTS_ROOT.iterdir():
        if path.is_dir() and not path.name.startswith("_") and not path.name.startswith("."):
            modules.add(path.name)

    return sorted(modules)


def run_test(test_path: str) -> TestResult:
    """
    Run a single test file.

    Args:
        test_path: Relative path to test file within tests directory

    Returns:
        TestResult with pass/fail status
    """
    full_path = TESTS_ROOT / test_path

    # Security: ensure path doesn't escape tests root
    try:
        full_path = full_path.resolve()
        if not str(full_path).startswith(str(TESTS_ROOT.resolve())):
            return TestResult(
                test_id=test_path.replace("/", "_").replace(".py", ""),
                name=test_path,
                passed=False,
                duration_ms=0,
                error_message="Invalid test path",
            )
    except Exception as e:
        return TestResult(
            test_id=test_path.replace("/", "_").replace(".py", ""),
            name=test_path,
            passed=False,
            duration_ms=0,
            error_message=str(e),
        )

    if not full_path.exists():
        return TestResult(
            test_id=test_path.replace("/", "_").replace(".py", ""),
            name=test_path,
            passed=False,
            duration_ms=0,
            error_message="Test file not found",
        )

    try:
        # Run pytest on the specific file
        result = subprocess.run(
            ["python", "-m", "pytest", str(full_path), "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(TESTS_ROOT.parent),  # Run from mistaber root
        )

        # Parse duration from output (rough estimate)
        duration_match = re.search(r"in ([\d.]+)s", result.stdout)
        duration_ms = float(duration_match.group(1)) * 1000 if duration_match else 0

        passed = result.returncode == 0

        return TestResult(
            test_id=test_path.replace("/", "_").replace(".py", ""),
            name=test_path,
            passed=passed,
            duration_ms=duration_ms,
            error_message=None if passed else result.stdout[-1000:],  # Last 1000 chars
            output=result.stdout[-2000:],  # Last 2000 chars
        )

    except subprocess.TimeoutExpired:
        return TestResult(
            test_id=test_path.replace("/", "_").replace(".py", ""),
            name=test_path,
            passed=False,
            duration_ms=60000,
            error_message="Test timed out after 60 seconds",
        )
    except Exception as e:
        return TestResult(
            test_id=test_path.replace("/", "_").replace(".py", ""),
            name=test_path,
            passed=False,
            duration_ms=0,
            error_message=str(e),
        )


def run_test_module(module: str) -> TestSuiteResult:
    """
    Run all tests in a module.

    Args:
        module: Module name (e.g., "engine", "dsl")

    Returns:
        TestSuiteResult with all test results
    """
    test_files = get_test_files(module)
    results = []
    total_duration: float = 0

    for test_file in test_files:
        result = run_test(test_file.path)
        results.append(result)
        total_duration += result.duration_ms

    passed = sum(1 for r in results if r.passed)
    failed = len(results) - passed

    return TestSuiteResult(
        total=len(results),
        passed=passed,
        failed=failed,
        duration_ms=total_duration,
        results=results,
    )
