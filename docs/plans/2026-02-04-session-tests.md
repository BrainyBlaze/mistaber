# Session Tests Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Show session test/query files in the sidebar with run buttons, execute via CLI subprocess, display results in Output tab, persist results as JSON sidecars.

**Architecture:** New `session_tests.py` resolver lists `.lp`/`.py` files from `<worktree>/.mistaber-artifacts/tests/` and runs them via subprocess (`mistaber analyze` for `.lp`, `pytest` for `.py`). Results written as `.json` sidecars. Frontend TestsPanel rewritten to show session tests grouped by type (Queries/Tests) with run buttons. Output pushed to existing outputStore.

**Tech Stack:** Strawberry GraphQL (Python), subprocess for CLI execution, React 19 + React Query + Zustand.

---

### Task 1: Create Session Test GraphQL Types

New types file for session test queries/mutations.

**Files:**
- Create: `dashboard/backend/app/graphql/types/session_tests.py`

**Step 1: Create the types file**

```python
# dashboard/backend/app/graphql/types/session_tests.py
"""GraphQL types for session test operations."""

import strawberry
from typing import List, Optional
from enum import Enum


@strawberry.enum
class SessionTestType(Enum):
    """Type of session test file."""
    QUERY = "query"   # .lp files — ASP scenarios
    TEST = "test"     # .py files — pytest tests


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
```

**Step 2: Verify types compile**

```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.graphql.types.session_tests import SessionTestFile, SessionTestResult, SessionTestType; print('OK')"
```
Expected: `OK`

**Step 3: Commit**

```bash
git add dashboard/backend/app/graphql/types/session_tests.py
git commit -m "feat(types): add SessionTestFile and SessionTestResult GraphQL types"
```

---

### Task 2: Create Session Tests Resolver

New resolver that lists and runs session test files. Uses CLI subprocess for execution and writes JSON sidecar files.

**Files:**
- Create: `dashboard/backend/app/graphql/resolvers/session_tests.py`

**Step 1: Create the resolver**

```python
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
```

**Step 2: Verify resolver imports**

```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.graphql.resolvers.session_tests import get_session_tests, run_session_test; print('OK')"
```
Expected: `OK`

**Step 3: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/session_tests.py
git commit -m "feat(resolver): session tests resolver with CLI execution and JSON sidecars"
```

---

### Task 3: Register Session Tests in GraphQL Schema

Wire the new types and resolvers to `schema.py`.

**Files:**
- Modify: `dashboard/backend/app/graphql/schema.py`

**Step 1: Add imports**

After line 21 (`from app.graphql.types.files import OntologyFile`), add:
```python
from app.graphql.types.session_tests import SessionTestFile, SessionTestResult
```

After line 33 (`from app.graphql.resolvers.files import ...`), add:
```python
from app.graphql.resolvers.session_tests import (
    get_session_tests as _get_session_tests,
    run_session_test as _run_session_test,
)
```

**Step 2: Add query field**

Add after the `file_content` field (after line 187), before the "Ontology Graph Queries" comment:

```python
    # =========================================================================
    # Session Test Queries
    # =========================================================================

    @strawberry.field
    async def session_tests(self, session_id: str) -> List[SessionTestFile]:
        """
        Get test/query files from a session's artifacts.

        Args:
            session_id: The session ID

        Returns:
            List of test files with last run results
        """
        return await _get_session_tests(session_id)
```

**Step 3: Add mutation**

Add after the `advance_phase` mutation (after line 299), before the "Auth Mutations" comment:

```python
    # =========================================================================
    # Session Test Mutations
    # =========================================================================

    @strawberry.mutation
    async def run_session_test(self, session_id: str, filename: str) -> SessionTestResult:
        """
        Run a test/query file from a session's artifacts.

        Args:
            session_id: The session ID
            filename: The test file name (e.g., "scenario_pos_87_3.lp")

        Returns:
            SessionTestResult with output, pass/fail, and duration
        """
        return await _run_session_test(session_id, filename)
```

**Step 4: Verify schema compiles**

```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "
from app.graphql.schema import schema
q_fields = [f.name for f in schema.schema.query_type.fields]
m_fields = [f.name for f in schema.schema.mutation_type.fields]
print('sessionTests' in q_fields, 'runSessionTest' in m_fields)
"
```
Expected: `True True`

**Step 5: Commit**

```bash
git add dashboard/backend/app/graphql/schema.py
git commit -m "feat(schema): register sessionTests query and runSessionTest mutation"
```

---

### Task 4: Add Frontend GraphQL Types and Operations

Add TypeScript types, queries, and hooks for session tests.

**Files:**
- Modify: `dashboard/frontend/src/lib/graphql-operations.ts`
- Modify: `dashboard/frontend/src/hooks/useGraphQL.ts`

**Step 1: Add TypeScript types to `graphql-operations.ts`**

After the `TestSuiteResult` interface (around line 235), add:

```typescript
// =============================================================================
// Session Test Types
// =============================================================================

export type SessionTestType = 'QUERY' | 'TEST'

export interface SessionTestResult {
  passed: boolean
  output: string
  durationMs: number
  atoms: string[] | null
  error: string | null
  ranAt: string
}

export interface SessionTestFile {
  name: string
  filename: string
  type: SessionTestType
  lastResult: SessionTestResult | null
}
```

**Step 2: Add GraphQL operations to `graphql-operations.ts`**

After the `TEST_MODULES_QUERY` (around line 598), add:

```typescript
export const SESSION_TESTS_QUERY = `
  query SessionTests($sessionId: String!) {
    sessionTests(sessionId: $sessionId) {
      name
      filename
      type
      lastResult {
        passed
        output
        durationMs
        atoms
        error
        ranAt
      }
    }
  }
`
```

After the `RUN_TEST_MODULE_MUTATION` (around line 797), add:

```typescript
export const RUN_SESSION_TEST_MUTATION = `
  mutation RunSessionTest($sessionId: String!, $filename: String!) {
    runSessionTest(sessionId: $sessionId, filename: $filename) {
      passed
      output
      durationMs
      atoms
      error
      ranAt
    }
  }
`
```

**Step 3: Add response types to `graphql-operations.ts`**

Find where other response types are defined (search for `QueryResponse`) and add alongside them:

```typescript
export interface SessionTestsQueryResponse {
  sessionTests: SessionTestFile[]
}

export interface RunSessionTestMutationResponse {
  runSessionTest: SessionTestResult
}
```

**Step 4: Add hooks to `useGraphQL.ts`**

Add imports at the top (alongside existing imports from graphql-operations):
```typescript
  SESSION_TESTS_QUERY,
  RUN_SESSION_TEST_MUTATION,
```
And response types:
```typescript
  SessionTestsQueryResponse,
  RunSessionTestMutationResponse,
```

Add the hooks after the existing `useRunTestModule` function (around line 350):

```typescript
/**
 * Fetch session test files from .mistaber-artifacts/tests/.
 */
export function useSessionTests(sessionId?: string | null) {
  return useQuery({
    queryKey: ['sessionTests', sessionId],
    queryFn: () =>
      executeQuery<SessionTestsQueryResponse>(SESSION_TESTS_QUERY, {
        sessionId,
      }),
    enabled: !!sessionId,
    staleTime: 30000,
    select: (data) => data.sessionTests,
  })
}

/**
 * Run a session test file (.lp or .py).
 */
export function useRunSessionTest() {
  return useMutation({
    mutationFn: ({ sessionId, filename }: { sessionId: string; filename: string }) =>
      executeQuery<RunSessionTestMutationResponse>(RUN_SESSION_TEST_MUTATION, {
        sessionId,
        filename,
      }),
  })
}
```

**Step 5: Verify TypeScript compiles**

```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/frontend && npx tsc --noEmit 2>&1 | head -20
```
Expected: Clean compilation.

**Step 6: Commit**

```bash
git add dashboard/frontend/src/lib/graphql-operations.ts dashboard/frontend/src/hooks/useGraphQL.ts
git commit -m "feat(frontend): add session test types, queries, and hooks"
```

---

### Task 5: Rewrite TestsPanel for Session Tests

Transform TestsPanel from project-level pytest listing to session-aware test/query panel.

**Files:**
- Modify: `dashboard/frontend/src/components/Sidebar/TestsPanel.tsx`
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx` (pass sessionId)

**Step 1: Rewrite TestsPanel.tsx**

Replace the entire content with:

```tsx
/**
 * TestsPanel - Session-aware test & query file browser.
 *
 * Shows .lp (queries) and .py (tests) from the active session's
 * .mistaber-artifacts/tests/ directory. Each file has a run button.
 * Results are displayed inline and pushed to the output store.
 */

import { useState, useMemo } from "react"
import { cn } from "@/lib/utils"
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import {
  ChevronRight,
  ChevronDown,
  Play,
  CheckCircle,
  XCircle,
  AlertCircle,
  RefreshCw,
  Loader2,
  FileCode,
  TestTube,
  PlayCircle,
} from "lucide-react"
import { useSessionTests, useRunSessionTest } from "@/hooks/useGraphQL"
import { useOutputStore } from "@/stores/outputStore"
import { useQueryClient } from "@tanstack/react-query"
import type { SessionTestFile } from "@/lib/graphql-operations"

// =============================================================================
// Test File Node
// =============================================================================

interface TestFileNodeProps {
  file: SessionTestFile
  isRunning: boolean
  onRun: () => void
}

function TestFileNode({ file, isRunning, onRun }: TestFileNodeProps) {
  const getStatusIcon = () => {
    if (isRunning) {
      return <Loader2 className="size-3.5 shrink-0 animate-spin text-blue-500" />
    }
    if (file.lastResult) {
      return file.lastResult.passed ? (
        <CheckCircle className="size-3.5 shrink-0 text-green-500" />
      ) : (
        <XCircle className="size-3.5 shrink-0 text-red-500" />
      )
    }
    return file.type === 'QUERY' ? (
      <FileCode className="size-3.5 shrink-0 text-muted-foreground" />
    ) : (
      <TestTube className="size-3.5 shrink-0 text-muted-foreground" />
    )
  }

  const duration = file.lastResult?.durationMs
    ? `${(file.lastResult.durationMs / 1000).toFixed(1)}s`
    : null

  return (
    <div
      className={cn(
        "flex items-center gap-1.5 w-full px-2 py-1 text-xs rounded-sm",
        "hover:bg-accent group"
      )}
    >
      {getStatusIcon()}
      <span className="flex-1 truncate text-muted-foreground">{file.filename}</span>
      {duration && (
        <span className="text-[10px] text-muted-foreground">{duration}</span>
      )}
      <Button
        variant="ghost"
        size="icon-xs"
        className="opacity-0 group-hover:opacity-100 transition-opacity"
        onClick={onRun}
        disabled={isRunning}
        title={`Run ${file.filename}`}
      >
        <Play className="size-3" />
      </Button>
    </div>
  )
}

// =============================================================================
// Type Section (Queries or Tests)
// =============================================================================

interface TypeSectionProps {
  label: string
  files: SessionTestFile[]
  runningFiles: Set<string>
  onRun: (filename: string) => void
}

function TypeSection({ label, files, runningFiles, onRun }: TypeSectionProps) {
  const [isOpen, setIsOpen] = useState(true)

  if (files.length === 0) return null

  const passedCount = files.filter(f => f.lastResult?.passed).length
  const failedCount = files.filter(f => f.lastResult && !f.lastResult.passed).length

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <CollapsibleTrigger asChild>
        <button
          className={cn(
            "flex items-center gap-1.5 w-full px-2 py-1.5 text-xs rounded-sm",
            "hover:bg-accent hover:text-accent-foreground",
            "text-left font-semibold uppercase tracking-wider text-muted-foreground"
          )}
        >
          {isOpen ? <ChevronDown className="size-3 shrink-0" /> : <ChevronRight className="size-3 shrink-0" />}
          <span className="flex-1">{label}</span>
          <span className="text-[10px]">{files.length}</span>
          {passedCount > 0 && (
            <span className="text-[10px] text-green-500">{passedCount}p</span>
          )}
          {failedCount > 0 && (
            <span className="text-[10px] text-red-500">{failedCount}f</span>
          )}
        </button>
      </CollapsibleTrigger>
      <CollapsibleContent>
        <div className="pl-2">
          {files.map((file) => (
            <TestFileNode
              key={file.filename}
              file={file}
              isRunning={runningFiles.has(file.filename)}
              onRun={() => onRun(file.filename)}
            />
          ))}
        </div>
      </CollapsibleContent>
    </Collapsible>
  )
}

// =============================================================================
// Main TestsPanel
// =============================================================================

interface TestsPanelProps {
  sessionId?: string | null
  className?: string
}

export function TestsPanel({ sessionId, className }: TestsPanelProps) {
  const { data: files, isLoading, isError, refetch } = useSessionTests(sessionId)
  const runTest = useRunSessionTest()
  const addEntry = useOutputStore((s) => s.addEntry)
  const queryClient = useQueryClient()
  const [runningFiles, setRunningFiles] = useState<Set<string>>(new Set())

  const { queries, tests } = useMemo(() => {
    if (!files) return { queries: [], tests: [] }
    return {
      queries: files.filter(f => f.type === 'QUERY'),
      tests: files.filter(f => f.type === 'TEST'),
    }
  }, [files])

  const handleRun = async (filename: string) => {
    if (!sessionId) return
    setRunningFiles(prev => new Set(prev).add(filename))

    try {
      const response = await runTest.mutateAsync({ sessionId, filename })
      const result = response.runSessionTest

      // Push to output store
      addEntry({
        type: result.passed ? 'test' : 'error',
        title: filename,
        content: result.output || result.error || 'No output',
        duration: result.durationMs,
      })

      // Invalidate to refresh last results
      queryClient.invalidateQueries({ queryKey: ['sessionTests', sessionId] })
    } catch (error) {
      addEntry({
        type: 'error',
        title: filename,
        content: error instanceof Error ? error.message : 'Unknown error',
      })
    } finally {
      setRunningFiles(prev => {
        const next = new Set(prev)
        next.delete(filename)
        return next
      })
    }
  }

  const handleRunAll = async () => {
    if (!files || !sessionId) return
    for (const file of files) {
      await handleRun(file.filename)
    }
  }

  if (!sessionId) {
    return (
      <div className={cn("py-4 px-2", className)}>
        <p className="text-xs text-muted-foreground text-center">
          Select a session to see tests
        </p>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="py-1 px-2 space-y-1">
        {[1, 2, 3].map((i) => (
          <div key={i} className="flex items-center gap-1.5 px-2 py-1">
            <Skeleton className="size-3.5 shrink-0" />
            <Skeleton className="h-4 flex-1" />
          </div>
        ))}
      </div>
    )
  }

  if (isError) {
    return (
      <div className={cn("py-2 px-2", className)}>
        <div className="flex flex-col items-center gap-2 text-center py-2">
          <AlertCircle className="size-5 text-destructive" />
          <p className="text-xs text-muted-foreground">Failed to load tests</p>
          <Button variant="outline" size="sm" onClick={() => refetch()} className="h-7 text-xs gap-1">
            <RefreshCw className="size-3" /> Retry
          </Button>
        </div>
      </div>
    )
  }

  if (!files || files.length === 0) {
    return (
      <div className={cn("py-4 px-2", className)}>
        <p className="text-xs text-muted-foreground text-center">
          No tests in session artifacts
        </p>
      </div>
    )
  }

  return (
    <div className={cn("py-1", className)}>
      <TypeSection
        label="Queries"
        files={queries}
        runningFiles={runningFiles}
        onRun={handleRun}
      />
      <TypeSection
        label="Tests"
        files={tests}
        runningFiles={runningFiles}
        onRun={handleRun}
      />
    </div>
  )
}
```

**Step 2: Update AppShell to pass sessionId and Run All action**

In `AppShell.tsx`, update the tests sidebar section (around line 201-204):

Replace:
```tsx
    tests: (
      <SidebarSection title="Tests">
        <TestsPanel />
      </SidebarSection>
    ),
```

With:
```tsx
    tests: (
      <SidebarSection title="Tests">
        <TestsPanel sessionId={activeSessionId} />
      </SidebarSection>
    ),
```

**Step 3: Verify TypeScript compiles**

```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/frontend && npx tsc --noEmit 2>&1 | head -20
```
Expected: Clean compilation.

**Step 4: Commit**

```bash
git add dashboard/frontend/src/components/Sidebar/TestsPanel.tsx dashboard/frontend/src/components/layout/AppShell.tsx
git commit -m "feat(tests): session-aware TestsPanel with run buttons and output integration"
```

---

### Task 6: Restart Backend and Verify Full Stack

Runtime verification only.

**Step 1: Create test fixtures**

```bash
# Create artifacts/tests dir in an existing session worktree for testing
SESSION_DIR=$(ls -d /home/dev/projects/mistaber/.worktrees/sessions/*/test-debug 2>/dev/null | head -1)
if [ -z "$SESSION_DIR" ]; then
  echo "No session worktree found, skipping fixture creation"
else
  mkdir -p "$SESSION_DIR/.mistaber-artifacts/tests"

  # Create a sample .lp scenario
  cat > "$SESSION_DIR/.mistaber-artifacts/tests/scenario_basic.lp" << 'SCENARIO'
% Basic basar bechalav test scenario
food(beef_steak).
food(cow_milk).
food_type(beef_steak, beheima).
food_type(cow_milk, chalav).
mixture(beef_milk_mix).
contains(beef_milk_mix, beef_steak).
contains(beef_milk_mix, cow_milk).
SCENARIO

  # Create a sample .py test
  cat > "$SESSION_DIR/.mistaber-artifacts/tests/test_basic.py" << 'PYTEST'
"""Basic test to verify engine loads."""

def test_always_passes():
    assert True

def test_arithmetic():
    assert 2 + 2 == 4
PYTEST

  echo "Test fixtures created in $SESSION_DIR/.mistaber-artifacts/tests/"
fi
```

**Step 2: Restart backend**

```bash
pkill -f "uvicorn app.main:app" || true
sleep 1
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend
uvicorn app.main:app --host 0.0.0.0 --port 8001 &
sleep 3
curl -s http://localhost:8001/graphql -H 'Content-Type: application/json' -d '{"query": "{ health { status } }"}' | python3 -m json.tool
```

**Step 3: Verify sessionTests query**

Find a session ID from the database and test the query:
```bash
# Get a session ID
SESSION_ID=$(curl -s http://localhost:8001/graphql -H 'Content-Type: application/json' \
  -d '{"query": "{ sessions { id name worktreePath } }"}' | python3 -c "
import sys, json
data = json.loads(sys.stdin.read())
sessions = data['data']['sessions']
for s in sessions:
    if s.get('worktreePath'):
        print(s['id'])
        break
")
echo "Session ID: $SESSION_ID"

# Query session tests
curl -s http://localhost:8001/graphql -H 'Content-Type: application/json' \
  -d "{\"query\": \"{ sessionTests(sessionId: \\\"$SESSION_ID\\\") { name filename type lastResult { passed durationMs } } }\"}" | python3 -m json.tool
```

**Step 4: Verify TypeScript compilation**

```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/frontend && npx tsc --noEmit
```

---

### Task 7: Update Validate Skill Documentation

Update the mistaber-skills plugin to include runnable test file generation.

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/skills/validate/SKILL.md`

Add a new section after "Phase C: Behavioral Testing" that instructs the agent to generate runnable `.lp` files and pytest files in `.mistaber-artifacts/tests/`:

```markdown
## Phase D: Generate Runnable Test Files

After defining test scenarios in the YAML spec, generate runnable files in `.mistaber-artifacts/tests/` for dashboard integration:

### .lp Scenario Files

For each test group (positive, negative, machloket), generate a standalone `.lp` file:

**Naming:** `scenario_<group>_<siman>_<seif>.lp`

```prolog
% scenario_pos_87_3.lp — Positive tests for YD 87:3
% Auto-generated from test-scenarios-YD-87-3.yaml

% Setup facts
food(beef_steak).
food_type(beef_steak, beheima).
food(cow_milk).
food_type(cow_milk, chalav).
mixture(beef_milk_mix).
contains(beef_milk_mix, beef_steak).
contains(beef_milk_mix, cow_milk).

% Expected: issur(achila, beef_milk_mix, d_oraita) should be derivable
```

### Pytest Files

Generate a single pytest file per seif:

**Naming:** `test_yd_<siman>_<seif>.py`

```python
"""Integration tests for YD {siman}:{seif} encoding."""
from pathlib import Path
from mistaber.engine import HsrsEngine

ONTOLOGY = Path("mistaber/ontology")

def test_positive_basar_bechalav():
    engine = HsrsEngine(ONTOLOGY, default_world="base")
    facts = "food(beef). food_type(beef, beheima). food(milk). food_type(milk, chalav). mixture(m). contains(m, beef). contains(m, milk)."
    result = engine.analyze(facts)
    atoms = [str(a) for a in result.get("atoms", [])]
    assert any("issur" in a for a in atoms)
```

### Result Persistence

After running tests (via dashboard or manually), results are saved as JSON sidecars:
- `scenario_pos_87_3.json` — last run output, pass/fail, atoms
- `test_yd_87_3.json` — last pytest output, pass/fail, duration

The agent can read these `.json` files to check previous results without re-running.
```

**Commit:**

```bash
git add marketplace/plugins/mistaber-skills/skills/validate/SKILL.md
git commit -m "docs(skills): add runnable test file generation to validate skill"
```

---

## Summary

| Task | What | Files |
|------|------|-------|
| 1 | GraphQL types | `types/session_tests.py` (new) |
| 2 | Resolver with CLI execution | `resolvers/session_tests.py` (new) |
| 3 | Schema wiring | `schema.py` |
| 4 | Frontend types + hooks | `graphql-operations.ts`, `useGraphQL.ts` |
| 5 | TestsPanel rewrite | `TestsPanel.tsx`, `AppShell.tsx` |
| 6 | Verification | Runtime only |
| 7 | Skill docs update | `validate/SKILL.md` |
