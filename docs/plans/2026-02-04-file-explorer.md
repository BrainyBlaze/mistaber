# File Explorer Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Wire the file explorer to the GraphQL backend with 5 separate roots (ontology, corpus, dsl, engine, session artifacts) displayed as collapsible sections, with session artifacts dynamically switching based on selected session.

**Architecture:** Same pattern as coverage fix — resolver and types exist but aren't registered in the schema. Expand the resolver to serve 4 static roots + 1 dynamic session artifacts root. Update the frontend `FileExplorer` component to render 5 collapsible root sections, with the artifacts section appearing only when a session is selected.

**Tech Stack:** Strawberry GraphQL (Python), React 19 + React Query + Zustand, Monaco Editor for file content display.

---

### Task 1: Register File Queries in GraphQL Schema

The resolver (`files.py`) and types (`types/files.py`) exist but were never wired to `schema.py`. Same pattern as the coverage fix.

**Files:**
- Modify: `dashboard/backend/app/graphql/schema.py:8-40` (imports) and `:155-196` (add fields)

**Step 1: Add imports to schema.py**

After line 20 (`from app.graphql.types.corpus import CorpusCoverage`), add:
```python
from app.graphql.types.files import OntologyFile
```

After line 31 (`from app.graphql.resolvers.corpus import ...`), add:
```python
from app.graphql.resolvers.files import get_ontology_files as _get_ontology_files, get_file_content as _get_file_content
```

**Step 2: Add query fields to Query class**

Add these two fields after the `corpus_coverage` field (after line 155), before the Ontology Graph section comment:

```python
    # =========================================================================
    # File System Queries
    # =========================================================================

    @strawberry.field
    def ontology_files(self, subpath: Optional[str] = None) -> List[OntologyFile]:
        """
        Get files as a tree structure from the project.

        Args:
            subpath: Optional root to list (e.g., "ontology", "dsl", "engine")

        Returns:
            List of OntologyFile nodes representing the file tree
        """
        return _get_ontology_files(subpath)

    @strawberry.field
    def file_content(self, path: str) -> Optional[str]:
        """
        Get content of a file by path.

        Args:
            path: Relative path within the project

        Returns:
            File content as string, or None if not found
        """
        return _get_file_content(path)
```

**Step 3: Verify schema compiles**

Run:
```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "from app.graphql.schema import schema; fields = [f.name for f in schema.schema.query_type.fields]; print('ontologyFiles' in fields, 'fileContent' in fields)"
```
Expected: `True True`

**Step 4: Commit**

```bash
git add dashboard/backend/app/graphql/schema.py
git commit -m "feat(schema): register ontologyFiles and fileContent queries"
```

---

### Task 2: Expand Resolver to Serve Multiple Roots

The current resolver only serves `mistaber/ontology/`. Expand it to serve 4 static roots (ontology, corpus, dsl, engine) plus a dynamic session artifacts root. Also expand the file extension filter to include `.py` and `.lark`.

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/files.py` (lines 1-149, significant rewrite)

**Step 1: Replace the resolver with multi-root support**

Replace the entire content of `files.py` with:

```python
# dashboard/backend/app/graphql/resolvers/files.py
"""Resolvers for file system queries - lists project files from multiple roots."""

from pathlib import Path
from typing import List, Optional

from app.graphql.types.files import OntologyFile, FileType


# File extensions to include (all source files)
ALLOWED_EXTENSIONS = {
    '.lp', '.yaml', '.yml', '.md',
    '.py', '.lark',
}

# Directories to always skip
SKIP_DIRS = {'__pycache__', '.git', '.pytest_cache', 'node_modules', '.mypy_cache'}

# Static roots: id -> subdirectory under mistaber/
STATIC_ROOTS = {
    "ontology": "mistaber/ontology",
    "corpus": "mistaber/corpus",
    "dsl": "mistaber/dsl",
    "engine": "mistaber/engine",
}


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


def _build_file_tree(
    path: Path, base_path: Path, max_depth: int = 5, current_depth: int = 0
) -> Optional[OntologyFile]:
    """Recursively build file tree from directory."""
    if current_depth > max_depth:
        return None

    if not path.exists():
        return None

    name = path.name

    if path.is_file():
        if path.suffix not in ALLOWED_EXTENSIONS:
            return None

        return OntologyFile(
            name=name,
            path=str(path.relative_to(base_path)),
            file_type=FileType.FILE,
            size=path.stat().st_size,
            extension=path.suffix[1:] if path.suffix else None,
            children=None,
        )

    if path.is_dir():
        if name in SKIP_DIRS or name.startswith('.'):
            return None

        children = []
        try:
            entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        except PermissionError:
            return None

        for child in entries:
            child_node = _build_file_tree(child, base_path, max_depth, current_depth + 1)
            if child_node:
                children.append(child_node)

        if not children:
            return None

        return OntologyFile(
            name=name,
            path=str(path.relative_to(base_path)),
            file_type=FileType.DIRECTORY,
            size=None,
            extension=None,
            children=children,
        )

    return None


def _list_root(root_path: Path, base_path: Path) -> List[OntologyFile]:
    """List files under a root directory."""
    if not root_path.exists():
        return []

    result = []
    try:
        entries = sorted(root_path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
    except PermissionError:
        return []

    for child in entries:
        node = _build_file_tree(child, base_path)
        if node:
            result.append(node)

    return result


def get_ontology_files(subpath: Optional[str] = None) -> List[OntologyFile]:
    """
    Get project files as a tree structure.

    Args:
        subpath: Which root to list. One of:
            - "ontology", "corpus", "dsl", "engine" (static roots)
            - "artifacts:<worktree_path>" (session artifacts, e.g. "artifacts:.worktrees/sessions/yd-89/")
            - None (returns all 4 static roots as top-level entries)

    Returns:
        List of OntologyFile nodes representing the file tree
    """
    # Session artifacts: "artifacts:/path/to/worktree"
    if subpath and subpath.startswith("artifacts:"):
        worktree_rel = subpath[len("artifacts:"):]
        artifacts_dir = PROJECT_ROOT / worktree_rel / ".mistaber-artifacts"
        if not artifacts_dir.exists():
            return []
        # Security: verify path is under project root
        try:
            resolved = artifacts_dir.resolve()
            if not str(resolved).startswith(str(PROJECT_ROOT.resolve())):
                return []
        except Exception:
            return []
        return _list_root(artifacts_dir, artifacts_dir)

    # Single static root
    if subpath and subpath in STATIC_ROOTS:
        root_path = PROJECT_ROOT / STATIC_ROOTS[subpath]
        return _list_root(root_path, root_path)

    # Legacy: subpath within ontology (backwards compat)
    if subpath:
        root_path = PROJECT_ROOT / "mistaber" / "ontology" / subpath
        base_path = PROJECT_ROOT / "mistaber" / "ontology"
        if root_path.exists():
            return _list_root(root_path, base_path)
        return []

    # No subpath: return all static roots as top-level entries
    result = []
    for root_id, rel_path in STATIC_ROOTS.items():
        root_path = PROJECT_ROOT / rel_path
        if root_path.exists():
            children = _list_root(root_path, root_path)
            result.append(OntologyFile(
                name=root_id,
                path=rel_path,
                file_type=FileType.DIRECTORY,
                size=None,
                extension=None,
                children=children if children else None,
            ))
    return result


def get_file_content(path: str) -> Optional[str]:
    """
    Get content of a file.

    Args:
        path: Relative path within the project (e.g., "mistaber/ontology/base/sorts.lp")
              or within a specific root

    Returns:
        File content as string, or None if not found
    """
    # Try path relative to project root first
    file_path = PROJECT_ROOT / path

    # Security: ensure path doesn't escape project root
    try:
        file_path = file_path.resolve()
        if not str(file_path).startswith(str(PROJECT_ROOT.resolve())):
            return None
    except Exception:
        return None

    if not file_path.exists() or not file_path.is_file():
        return None

    # Check extension
    if file_path.suffix not in ALLOWED_EXTENSIONS:
        return None

    try:
        return file_path.read_text(encoding='utf-8')
    except Exception:
        return None
```

**Step 2: Verify the resolver works**

Run:
```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "
from app.graphql.resolvers.files import get_ontology_files
# All roots
roots = get_ontology_files()
print('Roots:', [r.name for r in roots])
# Single root
onto = get_ontology_files('ontology')
print('Ontology:', [f.name for f in onto[:5]])
dsl = get_ontology_files('dsl')
print('DSL:', [f.name for f in dsl[:5]])
engine = get_ontology_files('engine')
print('Engine:', [f.name for f in engine[:5]])
"
```

Expected: 4 roots (ontology, corpus, dsl, engine). Each root contains files/dirs.

**Step 3: Verify file content works for .py files**

Run:
```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend && python -c "
from app.graphql.resolvers.files import get_file_content
content = get_file_content('mistaber/engine/engine.py')
print('Engine.py lines:', len(content.splitlines()) if content else 'NOT FOUND')
content2 = get_file_content('mistaber/dsl/grammar.lark')
print('Grammar.lark lines:', len(content2.splitlines()) if content2 else 'NOT FOUND')
"
```

Expected: Both files found with line counts.

**Step 4: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/files.py
git commit -m "feat(files): expand resolver to serve 4 roots + session artifacts"
```

---

### Task 3: Update Frontend FileExplorer for Multi-Root Sections

Transform `FileExplorer.tsx` from a flat tree into 5 collapsible root sections. The 4 static roots always show. The 5th "Session Artifacts" section appears only when a session is selected.

**Files:**
- Modify: `dashboard/frontend/src/components/Sidebar/FileExplorer.tsx` (significant rewrite)
- Modify: `dashboard/frontend/src/hooks/useGraphQL.ts:193-203` (add per-root query support)

**Step 1: Update useGraphQL hook to support root parameter**

In `useGraphQL.ts`, replace the `useOntologyFiles` hook (lines 193-203) with:

```typescript
/**
 * Fetch project files for a specific root.
 * Supports "ontology", "corpus", "dsl", "engine", or "artifacts:<path>".
 */
export function useOntologyFiles(subpath?: string) {
  return useQuery({
    queryKey: ['ontologyFiles', subpath ?? 'all'],
    queryFn: () =>
      executeQuery<OntologyFilesQueryResponse>(ONTOLOGY_FILES_QUERY, {
        subpath: subpath || null,
      }),
    staleTime: 60000,
    select: (data) => data.ontologyFiles,
  })
}
```

This is functionally the same (it already accepts `subpath`) but the queryKey now varies by root, so each root is cached independently.

**Step 2: Rewrite FileExplorer.tsx**

Replace the entire content with a multi-root version:

```tsx
/**
 * FileExplorer - Multi-root project file browser.
 *
 * Shows 5 collapsible root sections:
 * - Ontology, Corpus, DSL, Engine (static, always visible)
 * - Session Artifacts (dynamic, visible when a session is selected)
 *
 * Data comes from the ontologyFiles GraphQL query with root parameter.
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
  Folder,
  FolderOpen,
  FileText,
  FileCode,
  AlertCircle,
  RefreshCw,
  Package,
} from "lucide-react"
import { useOntologyFiles } from "@/hooks/useGraphQL"
import { useDashboardStore } from "@/stores/dashboardStore"
import { useSessions } from "@/hooks/useGraphQL"
import type { OntologyFile } from "@/lib/graphql-operations"

// =============================================================================
// File Node Component (recursive tree item)
// =============================================================================

interface FileNodeProps {
  node: OntologyFile
  depth: number
  rootPrefix?: string
  onSelect?: (path: string) => void
}

function FileNodeItem({ node, depth, rootPrefix, onSelect }: FileNodeProps) {
  const [isOpen, setIsOpen] = useState(depth === 0)

  const handleClick = () => {
    if (node.fileType === "FILE") {
      // Prepend root prefix so backend can resolve the full path
      const fullPath = rootPrefix ? `${rootPrefix}/${node.path}` : node.path
      onSelect?.(fullPath)
    }
  }

  if (node.fileType === "FILE") {
    const ext = node.extension?.toLowerCase()
    const isCode = ext === "lp" || ext === "py" || ext === "lark"
    const Icon = isCode ? FileCode : FileText

    return (
      <button
        onClick={handleClick}
        className={cn(
          "flex items-center gap-1.5 w-full px-2 py-1 text-xs rounded-sm",
          "hover:bg-accent hover:text-accent-foreground",
          "text-left text-muted-foreground"
        )}
        style={{ paddingLeft: `${depth * 12 + 8}px` }}
      >
        <Icon className="size-3.5 shrink-0" />
        <span className="truncate">{node.name}</span>
      </button>
    )
  }

  const sortedChildren = [...(node.children ?? [])].sort((a, b) => {
    if (a.fileType !== b.fileType) return a.fileType === "DIRECTORY" ? -1 : 1
    return a.name.localeCompare(b.name)
  })

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <CollapsibleTrigger asChild>
        <button
          className={cn(
            "flex items-center gap-1.5 w-full px-2 py-1 text-xs rounded-sm",
            "hover:bg-accent hover:text-accent-foreground",
            "text-left font-medium"
          )}
          style={{ paddingLeft: `${depth * 12 + 8}px` }}
        >
          {isOpen ? (
            <>
              <ChevronDown className="size-3 shrink-0" />
              <FolderOpen className="size-3.5 shrink-0 text-amber-500" />
            </>
          ) : (
            <>
              <ChevronRight className="size-3 shrink-0" />
              <Folder className="size-3.5 shrink-0 text-amber-500" />
            </>
          )}
          <span className="truncate">{node.name}</span>
        </button>
      </CollapsibleTrigger>
      <CollapsibleContent>
        {sortedChildren.map((child) => (
          <FileNodeItem
            key={child.path}
            node={child}
            depth={depth + 1}
            rootPrefix={rootPrefix}
            onSelect={onSelect}
          />
        ))}
      </CollapsibleContent>
    </Collapsible>
  )
}

// =============================================================================
// Root Section (collapsible section for one root)
// =============================================================================

interface RootSectionProps {
  id: string
  label: string
  icon?: React.ReactNode
  onFileSelect?: (path: string) => void
  filterQuery?: string
  subpath: string
}

function RootSection({ id, label, icon, onFileSelect, filterQuery, subpath }: RootSectionProps) {
  const [isOpen, setIsOpen] = useState(true)
  const { data, isLoading, isError, refetch } = useOntologyFiles(subpath)

  const fileTree = useMemo(() => {
    if (!data || data.length === 0) return []
    if (!filterQuery?.trim()) return data
    return filterTree(data, filterQuery)
  }, [data, filterQuery])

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
          {icon}
          <span>{label}</span>
        </button>
      </CollapsibleTrigger>
      <CollapsibleContent>
        {isLoading && (
          <div className="py-1 px-2 space-y-1">
            {[1, 2, 3].map((i) => (
              <div key={i} className="flex items-center gap-1.5 px-2 py-1">
                <Skeleton className="size-3.5 shrink-0" />
                <Skeleton className="h-4 flex-1" />
              </div>
            ))}
          </div>
        )}
        {isError && (
          <div className="py-1 px-4">
            <div className="flex items-center gap-2 text-xs text-destructive">
              <AlertCircle className="size-3" />
              <span>Failed to load</span>
              <Button variant="ghost" size="sm" onClick={() => refetch()} className="h-5 text-xs px-1">
                <RefreshCw className="size-3" />
              </Button>
            </div>
          </div>
        )}
        {!isLoading && !isError && fileTree.length === 0 && (
          <p className="text-xs text-muted-foreground px-4 py-1">No files</p>
        )}
        {!isLoading && !isError && fileTree.map((node) => (
          <FileNodeItem
            key={node.path}
            node={node}
            depth={1}
            rootPrefix={id === "artifacts" ? undefined : STATIC_ROOT_PATHS[id]}
            onSelect={onFileSelect}
          />
        ))}
      </CollapsibleContent>
    </Collapsible>
  )
}

// Path prefixes for each static root (prepended to file paths for content loading)
const STATIC_ROOT_PATHS: Record<string, string> = {
  ontology: "mistaber/ontology",
  corpus: "mistaber/corpus",
  dsl: "mistaber/dsl",
  engine: "mistaber/engine",
}

// =============================================================================
// Filter helper
// =============================================================================

function filterTree(nodes: OntologyFile[], query: string): OntologyFile[] {
  if (!query.trim()) return nodes
  const lowerQuery = query.toLowerCase()

  function filterNode(node: OntologyFile): OntologyFile | null {
    if (node.fileType === "FILE") {
      return node.name.toLowerCase().includes(lowerQuery) ? node : null
    }
    const filteredChildren = node.children
      ?.map(filterNode)
      .filter((n): n is OntologyFile => n !== null)
    if (node.name.toLowerCase().includes(lowerQuery) || (filteredChildren && filteredChildren.length > 0)) {
      return { ...node, children: filteredChildren }
    }
    return null
  }

  return nodes.map(filterNode).filter((n): n is OntologyFile => n !== null)
}

// =============================================================================
// Main FileExplorer Component
// =============================================================================

interface FileExplorerProps {
  onFileSelect?: (path: string) => void
  filterQuery?: string
}

export function FileExplorer({ onFileSelect, filterQuery = "" }: FileExplorerProps) {
  const { activeSessionId } = useDashboardStore()
  const { data: sessions } = useSessions()

  // Find the active session's worktree path for artifacts root
  const activeSession = useMemo(() => {
    if (!activeSessionId || !sessions) return null
    return sessions.find(s => s.id === activeSessionId) ?? null
  }, [activeSessionId, sessions])

  const artifactsSubpath = useMemo(() => {
    if (!activeSession?.worktreePath) return null
    return `artifacts:${activeSession.worktreePath}`
  }, [activeSession?.worktreePath])

  return (
    <div className="py-1 space-y-0.5">
      <RootSection
        id="ontology"
        label="Ontology"
        subpath="ontology"
        onFileSelect={onFileSelect}
        filterQuery={filterQuery}
      />
      <RootSection
        id="corpus"
        label="Corpus"
        subpath="corpus"
        onFileSelect={onFileSelect}
        filterQuery={filterQuery}
      />
      <RootSection
        id="dsl"
        label="DSL"
        subpath="dsl"
        onFileSelect={onFileSelect}
        filterQuery={filterQuery}
      />
      <RootSection
        id="engine"
        label="Engine"
        subpath="engine"
        onFileSelect={onFileSelect}
        filterQuery={filterQuery}
      />
      {artifactsSubpath && (
        <RootSection
          id="artifacts"
          label={`Artifacts: ${activeSession?.name ?? 'Session'}`}
          icon={<Package className="size-3.5 shrink-0 text-blue-500" />}
          subpath={artifactsSubpath}
          onFileSelect={onFileSelect}
          filterQuery={filterQuery}
        />
      )}
    </div>
  )
}
```

**Step 3: Verify TypeScript compiles**

Run:
```bash
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/frontend && npx tsc --noEmit
```
Expected: Clean compilation.

**Step 4: Commit**

```bash
git add dashboard/frontend/src/components/Sidebar/FileExplorer.tsx dashboard/frontend/src/hooks/useGraphQL.ts
git commit -m "feat(explorer): multi-root file explorer with session artifacts"
```

---

### Task 4: Restart Backend and Verify Full Stack

**Files:**
- No file changes — runtime verification only

**Step 1: Restart the backend**

```bash
pkill -f "uvicorn app.main:app" || true
sleep 1
cd /home/dev/projects/mistaber/.worktrees/dashboard-finalization/dashboard/backend
uvicorn app.main:app --host 0.0.0.0 --port 8001 &
sleep 3
```

**Step 2: Verify ontologyFiles query**

```bash
curl -s http://localhost:8001/graphql -H 'Content-Type: application/json' \
  -d '{"query": "{ ontologyFiles(subpath: \"ontology\") { name path fileType children { name fileType } } }"}' | python3 -m json.tool | head -30
```
Expected: Ontology directory tree with base/, corpus/, schema/, worlds/ etc.

**Step 3: Verify all 4 roots work**

```bash
for root in ontology corpus dsl engine; do
  count=$(curl -s http://localhost:8001/graphql -H 'Content-Type: application/json' \
    -d "{\"query\": \"{ ontologyFiles(subpath: \\\"$root\\\") { name } }\"}" | python3 -c "import sys,json; print(len(json.load(sys.stdin)['data']['ontologyFiles']))")
  echo "$root: $count top-level entries"
done
```
Expected: Each root has entries.

**Step 4: Verify fileContent query**

```bash
curl -s http://localhost:8001/graphql -H 'Content-Type: application/json' \
  -d '{"query": "{ fileContent(path: \"mistaber/engine/engine.py\") }"}' | python3 -c "import sys,json; d=json.load(sys.stdin); c=d['data']['fileContent']; print(f'Got {len(c)} chars' if c else 'NOT FOUND')"
```
Expected: File content returned.

**Step 5: Verify frontend via Chrome CDP**

Use the CDP WebSocket to reload the page and check for errors:
```bash
# After reloading browser, check:
# - Explorer sidebar shows 4 roots (Ontology, Corpus, DSL, Engine)
# - Each root expands to show files
# - Clicking a file opens it in Monaco editor
# - .py and .lark files are included
```

---

## Summary

| Task | What | Files Changed |
|------|------|---------------|
| 1 | Register `ontologyFiles` + `fileContent` in schema | `schema.py` |
| 2 | Multi-root resolver (4 static + session artifacts) | `files.py` |
| 3 | Multi-root FileExplorer component | `FileExplorer.tsx`, `useGraphQL.ts` |
| 4 | Restart and full-stack verification | None (runtime) |

**Key design decisions:**
- 4 static roots always visible, 5th "artifacts" root appears when session selected
- `subpath` parameter routes: `"ontology"`, `"corpus"`, `"dsl"`, `"engine"`, `"artifacts:<worktree_path>"`
- File filter expanded: `.lp`, `.yaml`, `.yml`, `.md`, `.py`, `.lark`
- Security: all paths validated to stay under project root
- Each root has independent React Query cache key for independent loading/caching
