# dashboard/backend/app/graphql/resolvers/session_tests.py
"""Resolvers for session test operations — lists and runs tests from session artifacts."""

import json
import os
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple

from app.graphql.types.session_tests import (
    SessionTestFile,
    SessionTestResult,
    SessionTestType,
)


def _find_main_repo_root() -> Path:
    """Find the main (non-worktree) repo root.

    Worktrees have a .git *file* pointing back to the main repo's
    .git/worktrees/<name>.  We follow that pointer to locate the
    actual repo root so that security checks allow paths under any
    sibling worktree (e.g. session worktrees under .worktrees/sessions/).
    """
    current = Path(__file__).resolve().parent
    for _ in range(10):
        git_path = current / ".git"
        if git_path.exists():
            if git_path.is_file():
                # Worktree — follow pointer to main repo
                content = git_path.read_text().strip()
                if content.startswith("gitdir:"):
                    # e.g. gitdir: /home/.../mistaber/.git/worktrees/dashboard-finalization
                    main_git = Path(content.split(":", 1)[1].strip())
                    # .git/worktrees/<name> -> .git -> repo root
                    main_repo = main_git.parent.parent.parent
                    if main_repo.is_dir():
                        return main_repo
            elif git_path.is_dir():
                # Real repo root
                return current
        parent = current.parent
        if parent == current:
            break
        current = parent
    return Path(__file__).resolve().parent.parent.parent.parent.parent


_ont = os.environ.get("MISTABER_ONTOLOGY")
REPO_ROOT = Path(_ont).parent.parent if _ont else _find_main_repo_root()

# Extensions for test files
TEST_EXTENSIONS = {".lp", ".hll", ".py"}


def _get_tests_dir(worktree_path: str) -> Optional[Path]:
    """Resolve the tests directory for a session worktree.

    worktree_path may be absolute (stored that way in DB) or relative
    to the repo root.
    """
    wt = Path(worktree_path)
    if not wt.is_absolute():
        wt = REPO_ROOT / wt
    tests_dir = wt / ".mistaber-artifacts" / "tests"

    # Security: verify path is under the main repo root
    try:
        resolved = tests_dir.resolve()
        if not resolved.is_relative_to(REPO_ROOT.resolve()):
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
        data = json.loads(sidecar.read_text(encoding="utf-8"))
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
        sidecar.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _classify_file(filename: str) -> Optional[SessionTestType]:
    """Classify a file as QUERY (.lp), QUERY_HLL (.hll), or TEST (.py)."""
    if filename.endswith(".lp"):
        return SessionTestType.QUERY
    if filename.endswith(".hll"):
        return SessionTestType.QUERY_HLL
    if filename.endswith(".py") and filename.startswith("test_"):
        return SessionTestType.TEST
    return None


async def get_session_tests(session_id: str) -> List[SessionTestFile]:
    """
    List test/query files from a session's .mistaber-artifacts/tests/.

    Resolves the session's worktree path from the database, then lists
    .lp and .py files with their last run results from JSON sidecars.
    """
    # Get session from database to find worktree path
    from sqlalchemy import select

    from app.db.database import get_db
    from app.db.models import Session as SessionModel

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

            files.append(
                SessionTestFile(
                    name=path.stem.replace("_", " ").title(),
                    filename=path.name,
                    type=file_type,
                    last_result=_load_sidecar(tests_dir, path.name),
                )
            )

        return files

    return []


async def run_session_test(
    session_id: str, filename: str, *, timeout_seconds: Optional[int] = None
) -> SessionTestResult:
    """
    Run a session test/query file.

    For .lp files: runs `mistaber -f json analyze <file>`
    For .py files: runs `python -m pytest <file> -v --tb=short`

    Writes result to JSON sidecar for persistence.
    """
    # Reject filenames with path separators or traversal patterns
    if "/" in filename or "\\" in filename or ".." in filename or filename.startswith("."):
        return SessionTestResult(
            passed=False,
            output="",
            duration_ms=0,
            error="Invalid filename",
            ran_at=datetime.now(timezone.utc).isoformat(),
        )

    # Get session from database
    from sqlalchemy import select

    from app.db.database import get_db
    from app.db.models import Session as SessionModel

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
            if not resolved.is_relative_to(tests_dir.resolve()):
                return SessionTestResult(
                    passed=False,
                    output="",
                    duration_ms=0,
                    error="Invalid file path",
                    ran_at=datetime.now(timezone.utc).isoformat(),
                )
        except Exception:
            return SessionTestResult(
                passed=False,
                output="",
                duration_ms=0,
                error="Path resolution failed",
                ran_at=datetime.now(timezone.utc).isoformat(),
            )

        if not file_path.exists():
            return SessionTestResult(
                passed=False,
                output="",
                duration_ms=0,
                error=f"File not found: {filename}",
                ran_at=datetime.now(timezone.utc).isoformat(),
            )

        # Determine worktree root (where mistaber/ lives)
        wt = Path(session.worktree_path)
        worktree_root = wt if wt.is_absolute() else REPO_ROOT / wt
        ontology_path = worktree_root / "mistaber" / "ontology"
        if not ontology_path.exists():
            # Fall back to main repo ontology
            ontology_path = REPO_ROOT / "mistaber" / "ontology"

        ran_at = datetime.now(timezone.utc).isoformat()

        if filename.endswith(".hll"):
            hll_timeout = timeout_seconds if timeout_seconds else 30
            test_result = _run_hll_file(file_path, ontology_path, ran_at, hll_timeout)
        elif filename.endswith(".lp"):
            lp_timeout = timeout_seconds if timeout_seconds else 30
            test_result = _run_lp_file(file_path, ontology_path, ran_at, lp_timeout)
        elif filename.endswith(".py"):
            py_timeout = timeout_seconds if timeout_seconds else 60
            test_result = _run_py_file(file_path, worktree_root, ran_at, py_timeout)
        else:
            test_result = SessionTestResult(
                passed=False,
                output="",
                duration_ms=0,
                error=f"Unsupported file type: {filename}",
                ran_at=ran_at,
            )

        # Persist result
        _write_sidecar(tests_dir, filename, test_result)

        return test_result

    return SessionTestResult(
        passed=False,
        output="",
        duration_ms=0,
        error="Database unavailable",
        ran_at=datetime.now(timezone.utc).isoformat(),
    )


def _parse_show_directives(file_path: Path) -> List[Tuple[str, int]]:
    """Parse ``#show pred/arity.`` directives from an .lp file.

    Returns a list of (predicate_name, arity) tuples.  An empty list means
    no ``#show`` directives were found (show everything).
    """
    try:
        content = file_path.read_text(encoding="utf-8")
        return [
            (m.group(1), int(m.group(2))) for m in re.finditer(r"#show\s+(\w+)/(\d+)\s*\.", content)
        ]
    except Exception:
        return []


def _atom_matches_show(atom: str, show_directives: List[Tuple[str, int]]) -> bool:
    """Check whether *atom* matches any ``#show pred/arity`` directive."""
    for pred, arity in show_directives:
        if arity == 0 and atom == pred:
            return True
        if not atom.startswith(pred + "("):
            continue
        # Count top-level commas to determine arity
        args_str = atom[len(pred) + 1 : -1]  # strip "pred(" and ")"
        depth = 0
        arg_count = 1
        for ch in args_str:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == "," and depth == 0:
                arg_count += 1
        if arg_count == arity:
            return True
    return False


def _extract_scenario_facts(file_path: Path) -> str:
    """Extract user-defined facts from an .lp file for use with explain().

    Returns only lines that are plain ASP facts (ending with a period),
    stripping comments, ``#show`` directives, and ``#include`` directives.
    """
    try:
        lines: List[str] = []
        for raw in file_path.read_text(encoding="utf-8").splitlines():
            stripped = raw.split("%", 1)[0].strip()
            if not stripped:
                continue
            if stripped.startswith("#"):
                continue  # skip #show, #include, etc.
            lines.append(stripped)
        return "\n".join(lines)
    except Exception:
        return ""


def _explain_key_atoms(
    atoms: List[str], ontology_path: Path, file_path: Path, max_atoms: int = 3
) -> str:
    """Run xclingo explain for key atoms and return text trees.

    Tries ``asserts/2`` atoms first (directly derived from encoded rules),
    then falls back to ``holds/2``.  Skips results that contain
    "No derivation" since those mean xclingo could not trace the atom.

    The scenario facts from the .lp file are passed as ``additional_facts``
    so xclingo can derive the atom in the same context as the analyze run.
    """
    try:
        from mistaber.engine.engine import MistaberEngine

        # Prefer asserts/2 (directly derived) over holds/2 (propagated)
        candidate_atoms = [a for a in atoms if a.startswith("asserts(")]
        if not candidate_atoms:
            candidate_atoms = [a for a in atoms if a.startswith("holds(")]
        if not candidate_atoms:
            return ""

        scenario_facts = _extract_scenario_facts(file_path)
        engine = MistaberEngine(ontology_path=ontology_path, default_world="base")
        snippets: List[str] = []

        for atom in candidate_atoms:
            if len(snippets) >= max_atoms:
                break
            try:
                result = engine.explain(atom, additional_facts=scenario_facts)
                tree_text = result.get("tree", "")
                # Skip empty or "no derivation" results
                if not tree_text or "no derivation" in tree_text.lower():
                    continue
                snippets.append(tree_text)
            except Exception:
                continue

        return "\n\n".join(snippets)
    except Exception:
        return ""


def _compile_hll_to_lp(hll_path: Path) -> str:
    """Compile an .hll file to ASP string via the DSL compiler."""
    from mistaber.dsl.compiler.compiler import compile_hll

    source = hll_path.read_text(encoding="utf-8")
    return str(compile_hll(source))


def _parse_show_directives_hll(file_path: Path) -> List[Tuple[str, int]]:
    """Parse @show(pred/arity) directives from an .hll file."""
    try:
        content = file_path.read_text(encoding="utf-8")
        return [
            (m.group(1), int(m.group(2))) for m in re.finditer(r"@show\((\w+)/(\d+)\)", content)
        ]
    except Exception:
        return []


def _extract_scenario_facts_hll(file_path: Path) -> str:
    """Extract user-defined facts from an .hll file for use with explain().

    Strips comments (%%), @show directives, and @-directives.
    Returns only plain HLL/ASP facts.
    """
    try:
        lines: List[str] = []
        for raw in file_path.read_text(encoding="utf-8").splitlines():
            stripped = raw.split("%%", 1)[0].strip()
            if not stripped:
                continue
            if stripped.startswith("@"):
                continue
            if stripped.startswith("%"):
                stripped = raw.split("%", 1)[0].strip()
                if not stripped:
                    continue
            lines.append(stripped)
        return "\n".join(lines)
    except Exception:
        return ""


def _run_lp_file(
    file_path: Path, ontology_path: Path, ran_at: str, timeout: int = 30
) -> SessionTestResult:
    """Run an .lp file via mistaber CLI analyze command."""
    try:
        start = time.time()
        proc = subprocess.run(
            [
                "python",
                "-m",
                "mistaber.cli.main",
                "--ontology",
                str(ontology_path),
                "--format",
                "json",
                "analyze",
                str(file_path),
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(file_path.parent),
        )
        duration_ms = (time.time() - start) * 1000

        output = proc.stdout
        atoms: List[str] = []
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

        # Apply #show filtering — the engine API returns all atoms regardless
        # of #show directives, so we filter client-side.
        show_directives = _parse_show_directives(file_path)
        if show_directives and atoms:
            atoms = [a for a in atoms if _atom_matches_show(a, show_directives)]
            # Rebuild the output JSON with only the filtered atoms
            try:
                out_data = json.loads(output)
                if isinstance(out_data, dict):
                    out_data["atoms"] = atoms
                    output = json.dumps(out_data, indent=2, ensure_ascii=False)
            except (json.JSONDecodeError, TypeError):
                pass

        # Append xclingo derivation traces for key derived atoms
        if passed and atoms:
            explain_text = _explain_key_atoms(atoms, ontology_path, file_path)
            if explain_text:
                output = (output or "") + "\n\n--- Derivation Traces ---\n\n" + explain_text

        error = proc.stderr.strip() if proc.stderr.strip() else None

        return SessionTestResult(
            passed=passed,
            output=output or "",
            duration_ms=duration_ms,
            atoms=atoms if atoms else None,
            error=error,
            ran_at=ran_at,
        )

    except subprocess.TimeoutExpired:
        return SessionTestResult(
            passed=False,
            output="",
            duration_ms=timeout * 1000,
            error=f"Timed out after {timeout} seconds",
            ran_at=ran_at,
        )
    except Exception as e:
        return SessionTestResult(
            passed=False,
            output="",
            duration_ms=0,
            error=str(e),
            ran_at=ran_at,
        )


def _run_hll_file(
    file_path: Path, ontology_path: Path, ran_at: str, timeout: int = 30
) -> SessionTestResult:
    """Run an .hll file via MistaberEngine.analyze_hll() — the canonical engine path.

    Phase ii.1 conservative wrapper (per spec 2026-05-03 §4.5 + F3): replaces the
    inline compile-then-execute pipeline with a direct call to the engine method
    introduced in Phase i (commit f3b9c62 / fe003f6). Helpers
    `_compile_hll_to_lp`, `_parse_show_directives_hll`, `_extract_scenario_facts_hll`,
    `_atom_matches_show`, and the HLL-fallback branch in `_explain_key_atoms`
    remain in place this commit; deletion is a follow-up commit AFTER green tests
    confirm no caller still needs them.

    Output shape preserved: SessionTestResult.output is JSON (matching what
    `mistaber analyze --format json` produces) followed by `--- Derivation Traces ---`
    section. SessionTestResult fields (passed/output/duration_ms/atoms/error/ran_at)
    unchanged.

    `timeout` parameter is retained for signature compatibility; the engine method
    is in-process and does not honor it (engine.analyze_hll has its own internal
    xclingo subprocess timeouts via the explain layer).
    """
    del timeout  # Reserved for signature compatibility; engine has internal timeouts.
    try:
        from mistaber.engine.engine import MistaberEngine

        try:
            engine = MistaberEngine(ontology_path=ontology_path, default_world="base")
            result_dict = engine.analyze_hll(file_path, world="base")
        except Exception as e:
            return SessionTestResult(
                passed=False,
                output="",
                duration_ms=0,
                error=f"HLL execution failed: {type(e).__name__}: {e}",
                ran_at=ran_at,
            )

        # Build the JSON block — matches what `mistaber analyze --format json`
        # produces for the dashboard UI to consume.
        atoms = result_dict.get("atoms", [])
        json_payload = {
            "world": result_dict.get("world", "base"),
            "atoms": atoms,
            "scenario": result_dict.get("scenario", ""),
        }
        output = json.dumps(json_payload, indent=2, ensure_ascii=False)

        # Append derivation traces matching the existing
        # `--- Derivation Traces ---` shape consumed by the dashboard UI.
        traces = result_dict.get("explain_traces") or []
        if traces:
            trace_lines = ["", "", "--- Derivation Traces ---", ""]
            for trace in traces:
                trace_lines.append(trace.get("atom", ""))
                tree_text = trace.get("tree_text") or ""
                if tree_text:
                    trace_lines.append(tree_text)
                trace_lines.append("")
            output = output + "\n".join(trace_lines)

        return SessionTestResult(
            passed=True,
            output=output,
            duration_ms=float(result_dict.get("elapsed_ms", 0)),
            atoms=atoms if atoms else None,
            error=None,
            ran_at=ran_at,
        )

    except Exception as e:
        return SessionTestResult(
            passed=False,
            output="",
            duration_ms=0,
            error=f"{type(e).__name__}: {e}",
            ran_at=ran_at,
        )


def _run_py_file(
    file_path: Path, worktree_root: Path, ran_at: str, timeout: int = 60
) -> SessionTestResult:
    """Run a .py test file via pytest."""
    try:
        start = time.time()
        proc = subprocess.run(
            ["python", "-m", "pytest", str(file_path), "-v", "--tb=short"],
            capture_output=True,
            text=True,
            timeout=timeout,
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
            output=output or "",
            duration_ms=duration_ms,
            error=error,
            ran_at=ran_at,
        )

    except subprocess.TimeoutExpired:
        return SessionTestResult(
            passed=False,
            output="",
            duration_ms=timeout * 1000,
            error=f"Timed out after {timeout} seconds",
            ran_at=ran_at,
        )
    except Exception as e:
        return SessionTestResult(
            passed=False,
            output="",
            duration_ms=0,
            error=str(e),
            ran_at=ran_at,
        )
