# dashboard/backend/app/graphql/resolvers/session_tests.py
"""Resolvers for session test operations — lists and runs tests from session artifacts."""

import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from app.graphql.types.session_tests import (
    SessionTestFile,
    SessionTestResult,
    SessionTestType,
)


def _find_project_root() -> Path:
    """Find the project root by traversing up to find mistaber/ directory."""
    current = Path(__file__).resolve().parent
    for _ in range(10):
        if (current / "mistaber").is_dir():
            return current
        git_path = current / ".git"
        if git_path.exists() and git_path.is_file():
            content = git_path.read_text().strip()
            if content.startswith("gitdir:"):
                main_git = Path(content.split(":", 1)[1].strip())
                main_repo = main_git.parent.parent.parent
                if (main_repo / "mistaber").is_dir():
                    return main_repo
        parent = current.parent
        if parent == current:
            break
        current = parent
    return Path(__file__).resolve().parent.parent.parent.parent.parent


PROJECT_ROOT = _find_project_root()

# Extensions for test files
TEST_EXTENSIONS = {'.lp', '.py'}


def _get_tests_dir(worktree_path: str) -> Optional[Path]:
    """Resolve the tests directory for a session worktree."""
    tests_dir = PROJECT_ROOT / worktree_path / ".mistaber-artifacts" / "tests"

    # Security: verify path is under project root
    try:
        resolved = tests_dir.resolve()
        if not str(resolved).startswith(str(PROJECT_ROOT.resolve())):
            return None
    except Exception:
        return None

    return tests_dir


def _load_sidecar(tests_dir: Path, filename: str) -> Optional[SessionTestResult]:
    """Load last result from JSON sidecar file."""
    stem = Path(filename).stem
    sidecar = tests_dir / f"{stem}.json"
    if not sidecar.exists():
        return None
    try:
        data = json.loads(sidecar.read_text(encoding='utf-8'))
        return SessionTestResult(
            passed=data.get("passed", False),
            output=data.get("output", ""),
            duration_ms=data.get("duration_ms", 0),
            atoms=data.get("atoms"),
            error=data.get("error"),
            ran_at=data.get("ran_at", ""),
        )
    except Exception:
        return None


def _write_sidecar(tests_dir: Path, filename: str, result: SessionTestResult) -> None:
    """Write result to JSON sidecar file."""
    stem = Path(filename).stem
    sidecar = tests_dir / f"{stem}.json"
    data = {
        "passed": result.passed,
        "output": result.output,
        "duration_ms": result.duration_ms,
        "atoms": result.atoms,
        "error": result.error,
        "ran_at": result.ran_at,
    }
    try:
        sidecar.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
    except Exception:
        pass


def _classify_file(filename: str) -> Optional[SessionTestType]:
    """Classify a file as QUERY (.lp) or TEST (.py)."""
    if filename.endswith('.lp'):
        return SessionTestType.QUERY
    if filename.endswith('.py') and filename.startswith('test_'):
        return SessionTestType.TEST
    return None


async def get_session_tests(session_id: str) -> List[SessionTestFile]:
    """
    List test/query files from a session's .mistaber-artifacts/tests/.

    Resolves the session's worktree path from the database, then lists
    .lp and .py files with their last run results from JSON sidecars.
    """
    # Get session from database to find worktree path
    from app.db.database import get_db
    from app.db.models import Session as SessionModel
    from sqlalchemy import select

    async for db in get_db():
        stmt = select(SessionModel).where(SessionModel.id == session_id)
        result = await db.execute(stmt)
        session = result.scalar_one_or_none()
        if not session or not session.worktree_path:
            return []

        tests_dir = _get_tests_dir(session.worktree_path)
        if not tests_dir or not tests_dir.exists():
            return []

        files = []
        for path in sorted(tests_dir.iterdir()):
            if not path.is_file():
                continue
            file_type = _classify_file(path.name)
            if file_type is None:
                continue

            files.append(SessionTestFile(
                name=path.stem.replace('_', ' ').title(),
                filename=path.name,
                type=file_type,
                last_result=_load_sidecar(tests_dir, path.name),
            ))

        return files


async def run_session_test(session_id: str, filename: str) -> SessionTestResult:
    """
    Run a session test/query file.

    For .lp files: runs `mistaber -f json analyze <file>`
    For .py files: runs `python -m pytest <file> -v --tb=short`

    Writes result to JSON sidecar for persistence.
    """
    # Get session from database
    from app.db.database import get_db
    from app.db.models import Session as SessionModel
    from sqlalchemy import select

    async for db in get_db():
        stmt = select(SessionModel).where(SessionModel.id == session_id)
        result = await db.execute(stmt)
        session = result.scalar_one_or_none()
        if not session or not session.worktree_path:
            return SessionTestResult(
                passed=False,
                output="",
                duration_ms=0,
                error="Session not found or has no worktree",
                ran_at=datetime.now(timezone.utc).isoformat(),
            )

        tests_dir = _get_tests_dir(session.worktree_path)
        if not tests_dir:
            return SessionTestResult(
                passed=False,
                output="",
                duration_ms=0,
                error="Tests directory not accessible",
                ran_at=datetime.now(timezone.utc).isoformat(),
            )

        file_path = tests_dir / filename

        # Security: verify file is within tests dir
        try:
            resolved = file_path.resolve()
            if not str(resolved).startswith(str(tests_dir.resolve())):
                return SessionTestResult(
                    passed=False, output="", duration_ms=0,
                    error="Invalid file path",
                    ran_at=datetime.now(timezone.utc).isoformat(),
                )
        except Exception:
            return SessionTestResult(
                passed=False, output="", duration_ms=0,
                error="Path resolution failed",
                ran_at=datetime.now(timezone.utc).isoformat(),
            )

        if not file_path.exists():
            return SessionTestResult(
                passed=False, output="", duration_ms=0,
                error=f"File not found: {filename}",
                ran_at=datetime.now(timezone.utc).isoformat(),
            )

        # Determine worktree root (where mistaber/ lives)
        worktree_root = PROJECT_ROOT / session.worktree_path
        ontology_path = worktree_root / "mistaber" / "ontology"
        if not ontology_path.exists():
            # Fall back to main project ontology
            ontology_path = PROJECT_ROOT / "mistaber" / "ontology"

        ran_at = datetime.now(timezone.utc).isoformat()

        if filename.endswith('.lp'):
            test_result = _run_lp_file(file_path, ontology_path, ran_at)
        elif filename.endswith('.py'):
            test_result = _run_py_file(file_path, worktree_root, ran_at)
        else:
            test_result = SessionTestResult(
                passed=False, output="", duration_ms=0,
                error=f"Unsupported file type: {filename}",
                ran_at=ran_at,
            )

        # Persist result
        _write_sidecar(tests_dir, filename, test_result)

        return test_result


def _run_lp_file(file_path: Path, ontology_path: Path, ran_at: str) -> SessionTestResult:
    """Run an .lp file via mistaber CLI analyze command."""
    try:
        start = time.time()
        proc = subprocess.run(
            [
                "python", "-m", "mistaber.cli.main",
                "--ontology", str(ontology_path),
                "--format", "json",
                "analyze", str(file_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(file_path.parent),
        )
        duration_ms = (time.time() - start) * 1000

        output = proc.stdout
        atoms = []
        passed = proc.returncode == 0

        # Try to parse JSON output for atoms
        if passed and output.strip():
            try:
                data = json.loads(output)
                if isinstance(data, dict):
                    atoms = [str(a) for a in data.get("atoms", [])]
                elif isinstance(data, list):
                    atoms = [str(a) for a in data]
            except json.JSONDecodeError:
                pass

        error = proc.stderr.strip() if proc.stderr.strip() else None

        return SessionTestResult(
            passed=passed,
            output=output[-3000:] if output else "",
            duration_ms=duration_ms,
            atoms=atoms if atoms else None,
            error=error,
            ran_at=ran_at,
        )

    except subprocess.TimeoutExpired:
        return SessionTestResult(
            passed=False, output="", duration_ms=30000,
            error="Timed out after 30 seconds",
            ran_at=ran_at,
        )
    except Exception as e:
        return SessionTestResult(
            passed=False, output="", duration_ms=0,
            error=str(e),
            ran_at=ran_at,
        )


def _run_py_file(file_path: Path, worktree_root: Path, ran_at: str) -> SessionTestResult:
    """Run a .py test file via pytest."""
    try:
        start = time.time()
        proc = subprocess.run(
            ["python", "-m", "pytest", str(file_path), "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(worktree_root),
        )
        duration_ms = (time.time() - start) * 1000

        output = proc.stdout
        passed = proc.returncode == 0
        error = None
        if not passed:
            error = proc.stdout[-1000:] if proc.stdout else proc.stderr[-1000:]

        return SessionTestResult(
            passed=passed,
            output=output[-3000:] if output else "",
            duration_ms=duration_ms,
            error=error,
            ran_at=ran_at,
        )

    except subprocess.TimeoutExpired:
        return SessionTestResult(
            passed=False, output="", duration_ms=60000,
            error="Timed out after 60 seconds",
            ran_at=ran_at,
        )
    except Exception as e:
        return SessionTestResult(
            passed=False, output="", duration_ms=0,
            error=str(e),
            ran_at=ran_at,
        )
