# Validator Dashboard Implementation Plan - Phase 2

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Complete the remaining validator dashboard views: Sources, Tests, Checklist, Coverage, and Session management.

**Prerequisite:** Phase 1 complete (Backend Infrastructure, Frontend Foundation, Query Builder, Worlds View)

---

## Phase 3 (continued): Query Enhancements

### Task 3.4: Add Derivation Tree Visualization

**Files:**
- Create: `dashboard/frontend/src/components/DerivationTree.tsx`
- Modify: `dashboard/frontend/src/views/QueryView.tsx`

**Step 1: Create DerivationTree component using @xyflow/react**

Create `src/components/DerivationTree.tsx`:

```tsx
/**
 * Derivation Tree visualization using @xyflow/react.
 * Shows why an atom holds with rule-by-rule explanation.
 */

import { useMemo } from "react"
import {
  ReactFlow,
  Node,
  Edge,
  Background,
  Controls,
  useNodesState,
  useEdgesState,
} from "@xyflow/react"
import "@xyflow/react/dist/style.css"

interface DerivationTreeProps {
  tree: Record<string, unknown> | null
  atom: string
  method: string
}

export function DerivationTree({ tree, atom, method }: DerivationTreeProps) {
  // Convert tree structure to nodes/edges
  const { nodes, edges } = useMemo(() => {
    if (!tree) return { nodes: [], edges: [] }

    const nodes: Node[] = []
    const edges: Edge[] = []
    let nodeId = 0

    function traverse(node: any, parentId: string | null, depth: number, xOffset: number) {
      const id = `node-${nodeId++}`
      const atomText = node.atom || node.conclusion || String(node)

      nodes.push({
        id,
        position: { x: xOffset * 200, y: depth * 100 },
        data: {
          label: (
            <div className="p-2 text-center">
              <div className="font-mono text-xs">{atomText}</div>
              {node.rule && (
                <div className="text-xs text-muted-foreground mt-1">
                  via: {node.rule}
                </div>
              )}
            </div>
          ),
        },
        style: {
          background: depth === 0 ? "#3b82f6" : "#2d3748",
          color: "white",
          border: "1px solid #718096",
          borderRadius: 8,
          minWidth: 150,
        },
      })

      if (parentId) {
        edges.push({
          id: `edge-${parentId}-${id}`,
          source: parentId,
          target: id,
          type: "smoothstep",
          style: { stroke: "#718096" },
        })
      }

      // Traverse children
      const children = node.children || node.premises || []
      children.forEach((child: any, i: number) => {
        traverse(child, id, depth + 1, xOffset + i - children.length / 2)
      })
    }

    traverse(tree, null, 0, 0)
    return { nodes, edges }
  }, [tree])

  const [nodesState, , onNodesChange] = useNodesState(nodes)
  const [edgesState, , onEdgesChange] = useEdgesState(edges)

  if (!tree) {
    return (
      <div className="text-center py-8 text-muted-foreground">
        No derivation tree available (method: {method})
      </div>
    )
  }

  return (
    <div className="h-[300px] border rounded-lg">
      <ReactFlow
        nodes={nodesState}
        edges={edgesState}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        fitView
        proOptions={{ hideAttribution: true }}
      >
        <Background />
        <Controls />
      </ReactFlow>
    </div>
  )
}
```

**Step 2: Integrate into QueryView explain results**

Update the explain results section in `QueryView.tsx` to use the DerivationTree component:

```tsx
import { DerivationTree } from "@/components/DerivationTree"

// In the explain results Card:
{explainMutation.data?.tree && (
  <DerivationTree
    tree={explainMutation.data.tree}
    atom={explainMutation.data.atom}
    method={explainMutation.data.method}
  />
)}
```

**Step 3: Verify derivation trees render**

Test: Run a query with Explain action, verify tree visualizes.

**Step 4: Commit**

```bash
git add dashboard/frontend/src/
git commit -m "feat(dashboard): add derivation tree visualization component"
```

---

## Phase 4: Validation Views

### Task 4.1: Add Backend Artifact Endpoints

**Files:**
- Complete: `dashboard/api/services/artifact_service.py` (already started)
- Create: `dashboard/api/services/test_service.py`
- Create: `dashboard/api/routes/artifacts.py`
- Modify: `dashboard/api/main.py`
- Modify: `dashboard/api/models.py`

**Step 1: Add artifact models to models.py**

Add to `dashboard/api/models.py`:

```python
# ============================================================================
# Artifact Models
# ============================================================================

class EncodingFile(BaseModel):
    """Single LP encoding file."""
    name: str = Field(..., description="File name")
    content: str = Field(..., description="File content")
    path: str = Field(..., description="Relative path")

class ExtractedRule(BaseModel):
    """Rule extracted from LP file."""
    text: str = Field(..., description="Full rule text")
    head: str = Field(..., description="Rule head")
    body: Optional[str] = Field(None, description="Rule body (None for facts)")
    type: str = Field(..., description="Rule type: rule or fact")

class EncodingResponse(BaseModel):
    """Encoding files for a reference."""
    reference: str = Field(..., description="Parsed reference string")
    exists: bool = Field(..., description="Whether encoding exists")
    files: List[EncodingFile] = Field(default_factory=list)
    rules: List[ExtractedRule] = Field(default_factory=list)
    predicates_used: List[str] = Field(default_factory=list)

class SourceTextResponse(BaseModel):
    """Source text for a reference."""
    reference: str
    sefaria_reference: str
    sefaria_url: str
    mechaber: Optional[Dict[str, Optional[str]]] = None
    rema: Optional[Dict[str, Optional[str]]] = None
    commentaries: List[Dict[str, Any]] = Field(default_factory=list)

class CorpusReference(BaseModel):
    """Available corpus reference."""
    reference: str
    directory: str
    file_count: int
    files: List[str]

# ============================================================================
# Test Models
# ============================================================================

class TestCase(BaseModel):
    """Individual test case."""
    id: str
    name: str
    category: str = Field(..., description="positive, negative, edge, machloket, inheritance")
    setup_facts: List[str] = Field(default_factory=list)
    query: str
    expected: Dict[str, Any]
    world: str = "base"

class TestResult(BaseModel):
    """Result of running a test."""
    test_id: str
    passed: bool
    expected: Dict[str, Any]
    actual: Dict[str, Any]
    diagnosis: Optional[str] = None
    derivation: Optional[Dict[str, Any]] = None

class TestSuiteResponse(BaseModel):
    """Test suite execution results."""
    total: int
    passed: int
    failed: int
    skipped: int
    results: List[TestResult]
    pass_rate: float
```

**Step 2: Create test_service.py**

Create `dashboard/api/services/test_service.py`:

```python
"""Test service for discovering and executing behavioral tests.

This service provides:
- Test discovery from test files
- Test execution via HsrsEngine
- Auto-diagnosis for failures
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from mistaber.engine import HsrsEngine

logger = logging.getLogger(__name__)


class TestService:
    """Service for running behavioral tests."""

    def __init__(self, engine: HsrsEngine, test_path: Optional[Path] = None):
        """Initialize test service.

        Args:
            engine: HsrsEngine instance
            test_path: Path to test scenarios (default: tests/integration/gold_scenarios)
        """
        self._engine = engine
        self._test_path = test_path or Path(__file__).parent.parent.parent.parent / "tests" / "integration" / "gold_scenarios"

    def discover_tests(self, reference: Optional[str] = None) -> List[Dict[str, Any]]:
        """Discover available tests.

        Args:
            reference: Optional reference to filter tests (e.g., 'yd_87')

        Returns:
            List of test case dicts
        """
        tests = []

        if not self._test_path.exists():
            logger.warning(f"Test path does not exist: {self._test_path}")
            return self._get_builtin_tests(reference)

        # Load from YAML files
        for yaml_file in self._test_path.glob("*.yaml"):
            try:
                with open(yaml_file, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)

                if not data or "tests" not in data:
                    continue

                for test in data.get("tests", []):
                    test_ref = test.get("reference", yaml_file.stem)
                    if reference and reference not in test_ref:
                        continue

                    tests.append({
                        "id": f"{yaml_file.stem}_{test.get('id', len(tests))}",
                        "name": test.get("name", "Unnamed test"),
                        "category": test.get("category", "positive"),
                        "setup_facts": test.get("facts", []),
                        "query": test.get("query", ""),
                        "expected": test.get("expected", {}),
                        "world": test.get("world", "base"),
                        "reference": test_ref,
                    })
            except Exception as e:
                logger.warning(f"Failed to load test file {yaml_file}: {e}")

        # Add builtin tests if no YAML tests found
        if not tests:
            tests = self._get_builtin_tests(reference)

        return tests

    def run_test(self, test: Dict[str, Any]) -> Dict[str, Any]:
        """Run a single test case.

        Args:
            test: Test case dict

        Returns:
            Test result dict
        """
        try:
            # Build scenario from setup facts
            scenario = "\n".join(test.get("setup_facts", []))
            query = test.get("query", "")
            world = test.get("world", "base")
            expected = test.get("expected", {})

            # Run analysis
            result = self._engine.analyze(scenario, world=world)
            atoms = result.get("atoms", [])

            # Check expected outcomes
            passed = True
            actual = {"atoms": atoms, "query_matches": []}

            # If expected has specific atoms
            if "holds" in expected:
                for atom in expected["holds"]:
                    if atom not in atoms:
                        passed = False
                        break

            if "not_holds" in expected:
                for atom in expected["not_holds"]:
                    if atom in atoms:
                        passed = False
                        break

            # Query-based check
            if query:
                query_result = self._engine.query(query)
                actual["query_matches"] = query_result

                if "count" in expected:
                    if len(query_result) != expected["count"]:
                        passed = False

            # Generate diagnosis for failures
            diagnosis = None
            derivation = None
            if not passed:
                diagnosis = self._diagnose_failure(test, actual, expected)
                # Try to get derivation for unexpected result
                if actual.get("query_matches"):
                    first_match = actual["query_matches"][0]
                    try:
                        explain_result = self._engine.explain(
                            query.replace("X", str(list(first_match.values())[0])) if first_match else query,
                            world=world,
                            additional_facts=scenario
                        )
                        derivation = explain_result.get("tree")
                    except Exception:
                        pass

            return {
                "test_id": test["id"],
                "passed": passed,
                "expected": expected,
                "actual": actual,
                "diagnosis": diagnosis,
                "derivation": derivation,
            }

        except Exception as e:
            logger.exception(f"Test execution failed: {e}")
            return {
                "test_id": test.get("id", "unknown"),
                "passed": False,
                "expected": test.get("expected", {}),
                "actual": {"error": str(e)},
                "diagnosis": f"Test execution error: {e}",
                "derivation": None,
            }

    def run_suite(self, reference: Optional[str] = None) -> Dict[str, Any]:
        """Run all tests for a reference.

        Args:
            reference: Optional reference filter

        Returns:
            Suite results dict
        """
        tests = self.discover_tests(reference)
        results = []
        passed = 0
        failed = 0
        skipped = 0

        for test in tests:
            result = self.run_test(test)
            results.append(result)

            if result["passed"]:
                passed += 1
            else:
                failed += 1

        total = len(tests)
        pass_rate = (passed / total * 100) if total > 0 else 0

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "results": results,
            "pass_rate": round(pass_rate, 1),
        }

    def _diagnose_failure(self, test: Dict[str, Any], actual: Dict[str, Any], expected: Dict[str, Any]) -> str:
        """Generate human-readable diagnosis for test failure."""
        diagnosis_parts = []

        if "holds" in expected:
            missing = [a for a in expected["holds"] if a not in actual.get("atoms", [])]
            if missing:
                diagnosis_parts.append(f"Missing expected atoms: {', '.join(missing)}")

        if "not_holds" in expected:
            unexpected = [a for a in expected["not_holds"] if a in actual.get("atoms", [])]
            if unexpected:
                diagnosis_parts.append(f"Unexpected atoms present: {', '.join(unexpected)}")

        if "count" in expected:
            actual_count = len(actual.get("query_matches", []))
            if actual_count != expected["count"]:
                diagnosis_parts.append(
                    f"Expected {expected['count']} matches, got {actual_count}"
                )

        if not diagnosis_parts:
            diagnosis_parts.append("Unknown failure - check test configuration")

        return "; ".join(diagnosis_parts)

    def _get_builtin_tests(self, reference: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get builtin tests when no YAML files exist."""
        builtin = [
            {
                "id": "builtin_worlds_exist",
                "name": "All 7 worlds exist",
                "category": "positive",
                "setup_facts": [],
                "query": "world(X)",
                "expected": {"count": 7},
                "world": "base",
                "reference": "all",
            },
            {
                "id": "builtin_base_root",
                "name": "Base world has no parent",
                "category": "positive",
                "setup_facts": [],
                "query": "accessible(base, P)",
                "expected": {"count": 0},
                "world": "base",
                "reference": "all",
            },
            {
                "id": "builtin_mechaber_inherits",
                "name": "Mechaber inherits from base",
                "category": "inheritance",
                "setup_facts": [],
                "query": "accessible(mechaber, P)",
                "expected": {"count": 1},
                "world": "base",
                "reference": "all",
            },
        ]

        if reference:
            return [t for t in builtin if reference in t.get("reference", "all") or t["reference"] == "all"]
        return builtin
```

**Step 3: Create artifact routes**

Create `dashboard/api/routes/artifacts.py`:

```python
"""Artifact and test API routes."""

import logging
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException

from dashboard.api.models import (
    CorpusReference,
    EncodingResponse,
    SourceTextResponse,
    TestSuiteResponse,
)
from dashboard.api.services.artifact_service import ArtifactService
from dashboard.api.services.test_service import TestService
from dashboard.api.routes.engine import get_engine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["artifacts"])

# Services (initialized on first use)
_artifact_service: Optional[ArtifactService] = None
_test_service: Optional[TestService] = None


def get_artifact_service() -> ArtifactService:
    """Get or create artifact service."""
    global _artifact_service
    if _artifact_service is None:
        engine = get_engine()
        _artifact_service = ArtifactService(engine.ontology_path)
    return _artifact_service


def get_test_service() -> TestService:
    """Get or create test service."""
    global _test_service
    if _test_service is None:
        engine = get_engine()
        _test_service = TestService(engine._engine)
    return _test_service


# =============================================================================
# Artifact Endpoints
# =============================================================================


@router.get("/artifacts", response_model=list[CorpusReference])
async def list_artifacts() -> list[CorpusReference]:
    """List all available corpus references."""
    try:
        service = get_artifact_service()
        refs = service.list_corpus_references()
        return [CorpusReference(**r) for r in refs]
    except Exception as e:
        logger.exception(f"Failed to list artifacts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artifacts/{reference}/encoding", response_model=EncodingResponse)
async def get_encoding(reference: str) -> EncodingResponse:
    """Get encoding files for a reference."""
    try:
        service = get_artifact_service()
        data = service.get_encoding(reference)
        return EncodingResponse(**data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Failed to get encoding: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artifacts/{reference}/source", response_model=SourceTextResponse)
async def get_source_text(reference: str) -> SourceTextResponse:
    """Get source text for a reference."""
    try:
        service = get_artifact_service()
        data = service.get_source_text(reference)
        return SourceTextResponse(**data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Failed to get source text: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# Test Endpoints
# =============================================================================


@router.get("/tests")
async def list_tests(reference: Optional[str] = None):
    """List available tests."""
    try:
        service = get_test_service()
        tests = service.discover_tests(reference)
        return {"tests": tests, "count": len(tests)}
    except Exception as e:
        logger.exception(f"Failed to list tests: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tests/run", response_model=TestSuiteResponse)
async def run_tests(reference: Optional[str] = None) -> TestSuiteResponse:
    """Run test suite."""
    try:
        service = get_test_service()
        results = service.run_suite(reference)
        return TestSuiteResponse(**results)
    except Exception as e:
        logger.exception(f"Failed to run tests: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tests/{test_id}/run")
async def run_single_test(test_id: str):
    """Run a single test by ID."""
    try:
        service = get_test_service()
        tests = service.discover_tests()
        test = next((t for t in tests if t["id"] == test_id), None)
        if not test:
            raise HTTPException(status_code=404, detail=f"Test not found: {test_id}")
        result = service.run_test(test)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to run test: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

**Step 4: Register routes in main.py**

Update `dashboard/api/main.py`:

```python
from dashboard.api.routes import engine, artifacts

# Include routers
app.include_router(engine.router)
app.include_router(artifacts.router)
```

**Step 5: Test endpoints work**

```bash
# Start server
python -m dashboard.cli serve --no-browser

# Test endpoints
curl http://localhost:8080/api/artifacts
curl http://localhost:8080/api/tests
curl -X POST http://localhost:8080/api/tests/run
```

**Step 6: Commit**

```bash
git add dashboard/
git commit -m "feat(dashboard): add artifact and test backend endpoints"
```

---

### Task 4.2: Create Sources View

**Files:**
- Create: `dashboard/frontend/src/views/SourcesView.tsx`
- Create: `dashboard/frontend/src/components/CodeEditor.tsx`
- Update: `dashboard/frontend/src/lib/api.ts`
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`

**Step 1: Add artifact API methods to api.ts**

Add to `src/lib/api.ts`:

```typescript
// ============================================================================
// Artifact Types
// ============================================================================

export interface EncodingFile {
  name: string
  content: string
  path: string
}

export interface ExtractedRule {
  text: string
  head: string
  body: string | null
  type: "rule" | "fact"
}

export interface EncodingResponse {
  reference: string
  exists: boolean
  files: EncodingFile[]
  rules: ExtractedRule[]
  predicates_used: string[]
}

export interface SourceTextResponse {
  reference: string
  sefaria_reference: string
  sefaria_url: string
  mechaber: { hebrew: string | null; english: string | null } | null
  rema: { hebrew: string | null; english: string | null } | null
  commentaries: Array<{ name: string; code: string; has_encoding: boolean }>
}

export interface CorpusReference {
  reference: string
  directory: string
  file_count: number
  files: string[]
}

// Add to api object:
  async listArtifacts(): Promise<CorpusReference[]> {
    const res = await fetch(`${API_BASE}/artifacts`)
    return handleResponse<CorpusReference[]>(res)
  },

  async getEncoding(reference: string): Promise<EncodingResponse> {
    const res = await fetch(`${API_BASE}/artifacts/${encodeURIComponent(reference)}/encoding`)
    return handleResponse<EncodingResponse>(res)
  },

  async getSourceText(reference: string): Promise<SourceTextResponse> {
    const res = await fetch(`${API_BASE}/artifacts/${encodeURIComponent(reference)}/source`)
    return handleResponse<SourceTextResponse>(res)
  },
```

**Step 2: Create CodeEditor component (Monaco placeholder)**

Create `src/components/CodeEditor.tsx`:

```tsx
/**
 * Code editor component.
 * Uses a textarea for now - Monaco Editor can be added later for syntax highlighting.
 */

interface CodeEditorProps {
  value: string
  language?: "asp" | "hll" | "yaml"
  readOnly?: boolean
  onChange?: (value: string) => void
  height?: string
}

export function CodeEditor({
  value,
  language = "asp",
  readOnly = true,
  onChange,
  height = "300px",
}: CodeEditorProps) {
  return (
    <div
      className="border rounded-lg overflow-hidden"
      style={{ height }}
    >
      <div className="bg-muted px-3 py-1 text-xs text-muted-foreground border-b">
        {language.toUpperCase()}
      </div>
      <textarea
        className="w-full h-full p-3 font-mono text-sm bg-background resize-none focus:outline-none"
        value={value}
        readOnly={readOnly}
        onChange={(e) => onChange?.(e.target.value)}
        style={{ height: `calc(${height} - 28px)` }}
        spellCheck={false}
      />
    </div>
  )
}
```

**Step 3: Create SourcesView**

Create `src/views/SourcesView.tsx`:

```tsx
/**
 * Sources View - Side-by-side source text and encoding verification.
 */

import { useState } from "react"
import { useQuery } from "@tanstack/react-query"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { CodeEditor } from "@/components/CodeEditor"
import { api } from "@/lib/api"
import { useDashboardStore } from "@/stores/dashboardStore"

export function SourcesView() {
  const { currentReference, setCurrentReference } = useDashboardStore()
  const [selectedFile, setSelectedFile] = useState<string | null>(null)

  // Fetch available references
  const { data: artifacts } = useQuery({
    queryKey: ["artifacts"],
    queryFn: () => api.listArtifacts(),
  })

  // Fetch encoding for current reference
  const { data: encoding, isLoading: encodingLoading } = useQuery({
    queryKey: ["encoding", currentReference],
    queryFn: () => api.getEncoding(currentReference),
    enabled: !!currentReference,
  })

  // Fetch source text for current reference
  const { data: sourceText, isLoading: sourceLoading } = useQuery({
    queryKey: ["sourceText", currentReference],
    queryFn: () => api.getSourceText(currentReference),
    enabled: !!currentReference,
  })

  const isLoading = encodingLoading || sourceLoading

  // Get currently selected file content
  const selectedFileContent = encoding?.files.find(
    (f) => f.name === selectedFile
  )?.content || encoding?.files[0]?.content || ""

  return (
    <div className="flex gap-4 h-full">
      {/* Left Panel - Source Text */}
      <div className="flex-1 space-y-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center justify-between">
              <span>Hebrew Source</span>
              <Select value={currentReference} onValueChange={setCurrentReference}>
                <SelectTrigger className="w-40">
                  <SelectValue placeholder="Select reference" />
                </SelectTrigger>
                <SelectContent>
                  {artifacts?.map((ref) => (
                    <SelectItem key={ref.directory} value={ref.reference}>
                      {ref.reference}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <div className="text-center py-8 text-muted-foreground">
                Loading source...
              </div>
            ) : sourceText ? (
              <div className="space-y-4">
                {/* Mechaber Text */}
                <div className="p-4 border rounded-lg">
                  <div className="flex items-center gap-2 mb-2">
                    <Badge>Mechaber</Badge>
                    <span className="text-sm text-muted-foreground">
                      {sourceText.sefaria_reference}
                    </span>
                  </div>
                  {sourceText.mechaber?.hebrew ? (
                    <p className="text-lg leading-relaxed font-serif" dir="rtl">
                      {sourceText.mechaber.hebrew}
                    </p>
                  ) : (
                    <p className="text-muted-foreground">
                      Hebrew text not available.{" "}
                      <a
                        href={sourceText.sefaria_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-primary hover:underline"
                      >
                        View on Sefaria →
                      </a>
                    </p>
                  )}
                </div>

                {/* Rema Text */}
                {sourceText.rema?.hebrew && (
                  <div className="p-4 border rounded-lg bg-muted/30">
                    <div className="flex items-center gap-2 mb-2">
                      <Badge variant="outline">Rema</Badge>
                    </div>
                    <p className="text-lg leading-relaxed font-serif" dir="rtl">
                      {sourceText.rema.hebrew}
                    </p>
                  </div>
                )}

                {/* Commentaries */}
                {sourceText.commentaries.length > 0 && (
                  <div className="pt-4 border-t">
                    <div className="text-sm font-medium mb-2">Commentaries</div>
                    <div className="flex gap-2 flex-wrap">
                      {sourceText.commentaries.map((comm) => (
                        <Badge
                          key={comm.code}
                          variant={comm.has_encoding ? "default" : "outline"}
                        >
                          {comm.name}
                          {comm.has_encoding && " ✓"}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                {/* Sefaria Link */}
                <div className="pt-4">
                  <Button variant="outline" size="sm" asChild>
                    <a
                      href={sourceText.sefaria_url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Open in Sefaria →
                    </a>
                  </Button>
                </div>
              </div>
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                Select a reference to view source text
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Right Panel - Encoding */}
      <div className="flex-1 space-y-4">
        <Card className="h-full flex flex-col">
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center justify-between">
              <span>Encoded Rules</span>
              {encoding?.exists && (
                <Badge variant="secondary">
                  {encoding.files.length} file(s)
                </Badge>
              )}
            </CardTitle>
          </CardHeader>
          <CardContent className="flex-1 flex flex-col">
            {isLoading ? (
              <div className="text-center py-8 text-muted-foreground">
                Loading encoding...
              </div>
            ) : encoding?.exists ? (
              <div className="flex flex-col gap-4 flex-1">
                {/* File Selector */}
                {encoding.files.length > 1 && (
                  <Select
                    value={selectedFile || encoding.files[0]?.name}
                    onValueChange={setSelectedFile}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {encoding.files.map((file) => (
                        <SelectItem key={file.name} value={file.name}>
                          {file.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                )}

                {/* Code Editor */}
                <div className="flex-1">
                  <CodeEditor
                    value={selectedFileContent}
                    language="asp"
                    height="400px"
                  />
                </div>

                {/* Predicates Used */}
                <div className="pt-2 border-t">
                  <div className="text-sm font-medium mb-2">
                    Predicates ({encoding.predicates_used.length})
                  </div>
                  <div className="flex gap-1 flex-wrap">
                    {encoding.predicates_used.map((pred) => (
                      <Badge key={pred} variant="outline" className="text-xs">
                        {pred}
                      </Badge>
                    ))}
                  </div>
                </div>

                {/* Rules Summary */}
                <div className="pt-2 border-t">
                  <div className="text-sm font-medium mb-2">
                    Rules ({encoding.rules.length})
                  </div>
                  <ScrollArea className="h-[150px]">
                    <div className="space-y-1">
                      {encoding.rules.slice(0, 20).map((rule, i) => (
                        <div
                          key={i}
                          className="p-2 bg-muted rounded text-xs font-mono"
                        >
                          <span className="text-primary">{rule.head}</span>
                          {rule.body && (
                            <span className="text-muted-foreground">
                              {" "}
                              :- {rule.body}
                            </span>
                          )}
                        </div>
                      ))}
                      {encoding.rules.length > 20 && (
                        <div className="text-xs text-muted-foreground text-center">
                          ... and {encoding.rules.length - 20} more
                        </div>
                      )}
                    </div>
                  </ScrollArea>
                </div>
              </div>
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                {currentReference
                  ? `No encoding found for ${currentReference}`
                  : "Select a reference to view encoding"}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
```

**Step 4: Add SourcesView to AppShell**

Update `renderView()` in `AppShell.tsx`:

```tsx
import { SourcesView } from "@/views/SourcesView"

// In renderView():
case "sources":
  return <SourcesView />
```

**Step 5: Verify Sources view works**

Test: Navigate to Sources view, select a reference, verify source text and encoding display.

**Step 6: Commit**

```bash
git add dashboard/frontend/src/
git commit -m "feat(dashboard): add sources view with side-by-side source and encoding"
```

---

### Task 4.3: Create Tests View

**Files:**
- Create: `dashboard/frontend/src/views/TestsView.tsx`
- Update: `dashboard/frontend/src/lib/api.ts`
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`

**Step 1: Add test API methods to api.ts**

Add to `src/lib/api.ts`:

```typescript
// ============================================================================
// Test Types
// ============================================================================

export interface TestCase {
  id: string
  name: string
  category: string
  setup_facts: string[]
  query: string
  expected: Record<string, unknown>
  world: string
  reference?: string
}

export interface TestResult {
  test_id: string
  passed: boolean
  expected: Record<string, unknown>
  actual: Record<string, unknown>
  diagnosis: string | null
  derivation: Record<string, unknown> | null
}

export interface TestSuiteResponse {
  total: number
  passed: number
  failed: number
  skipped: number
  results: TestResult[]
  pass_rate: number
}

// Add to api object:
  async listTests(reference?: string): Promise<{ tests: TestCase[]; count: number }> {
    const url = reference
      ? `${API_BASE}/tests?reference=${encodeURIComponent(reference)}`
      : `${API_BASE}/tests`
    const res = await fetch(url)
    return handleResponse(res)
  },

  async runTests(reference?: string): Promise<TestSuiteResponse> {
    const url = reference
      ? `${API_BASE}/tests/run?reference=${encodeURIComponent(reference)}`
      : `${API_BASE}/tests/run`
    const res = await fetch(url, { method: "POST" })
    return handleResponse<TestSuiteResponse>(res)
  },

  async runSingleTest(testId: string): Promise<TestResult> {
    const res = await fetch(`${API_BASE}/tests/${encodeURIComponent(testId)}/run`, {
      method: "POST",
    })
    return handleResponse<TestResult>(res)
  },
```

**Step 2: Create TestsView**

Create `src/views/TestsView.tsx`:

```tsx
/**
 * Tests View - Execute behavioral tests with drill-down into failures.
 */

import { useState } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion"
import { api, TestResult, TestCase } from "@/lib/api"
import { DerivationTree } from "@/components/DerivationTree"

const CATEGORY_LABELS: Record<string, string> = {
  positive: "Positive Cases",
  negative: "Negative Cases",
  edge: "Edge Cases",
  machloket: "Machloket (Disputes)",
  inheritance: "Inheritance Tests",
}

const CATEGORY_ORDER = ["positive", "negative", "edge", "machloket", "inheritance"]

export function TestsView() {
  const queryClient = useQueryClient()
  const [selectedResult, setSelectedResult] = useState<TestResult | null>(null)

  // Fetch available tests
  const { data: testsData, isLoading: testsLoading } = useQuery({
    queryKey: ["tests"],
    queryFn: () => api.listTests(),
  })

  // Run tests mutation
  const runTestsMutation = useMutation({
    mutationFn: () => api.runTests(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tests"] })
    },
  })

  // Group tests by category
  const testsByCategory = testsData?.tests.reduce(
    (acc, test) => {
      const cat = test.category || "positive"
      if (!acc[cat]) acc[cat] = []
      acc[cat].push(test)
      return acc
    },
    {} as Record<string, TestCase[]>
  )

  // Get result for a test
  const getResult = (testId: string): TestResult | undefined => {
    return runTestsMutation.data?.results.find((r) => r.test_id === testId)
  }

  return (
    <div className="flex gap-4 h-full">
      {/* Left Panel - Test Suite */}
      <div className="flex-1 space-y-4">
        {/* Dashboard */}
        {runTestsMutation.data && (
          <div className="grid grid-cols-4 gap-4">
            <Card>
              <CardContent className="pt-4 text-center">
                <div className="text-3xl font-bold text-green-600">
                  {runTestsMutation.data.passed}
                </div>
                <div className="text-sm text-muted-foreground">Passed</div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4 text-center">
                <div className="text-3xl font-bold text-red-600">
                  {runTestsMutation.data.failed}
                </div>
                <div className="text-sm text-muted-foreground">Failed</div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4 text-center">
                <div className="text-3xl font-bold text-yellow-600">
                  {runTestsMutation.data.skipped}
                </div>
                <div className="text-sm text-muted-foreground">Skipped</div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4 text-center">
                <div className="text-3xl font-bold">
                  {runTestsMutation.data.pass_rate}%
                </div>
                <div className="text-sm text-muted-foreground">Pass Rate</div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Test List */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span>Test Suite</span>
              <div className="flex gap-2">
                <Badge variant="secondary">
                  {testsData?.count || 0} tests
                </Badge>
                <Button
                  onClick={() => runTestsMutation.mutate()}
                  disabled={runTestsMutation.isPending}
                >
                  {runTestsMutation.isPending ? "Running..." : "▶ Run All"}
                </Button>
              </div>
            </CardTitle>
          </CardHeader>
          <CardContent>
            {testsLoading ? (
              <div className="text-center py-8 text-muted-foreground">
                Loading tests...
              </div>
            ) : (
              <Accordion type="multiple" defaultValue={CATEGORY_ORDER}>
                {CATEGORY_ORDER.map((category) => {
                  const tests = testsByCategory?.[category] || []
                  if (tests.length === 0) return null

                  const passedCount = tests.filter(
                    (t) => getResult(t.id)?.passed
                  ).length
                  const failedCount = tests.filter(
                    (t) => getResult(t.id)?.passed === false
                  ).length

                  return (
                    <AccordionItem key={category} value={category}>
                      <AccordionTrigger>
                        <div className="flex items-center gap-2">
                          <span>{CATEGORY_LABELS[category] || category}</span>
                          <Badge variant="outline">{tests.length}</Badge>
                          {runTestsMutation.data && (
                            <>
                              {passedCount > 0 && (
                                <Badge className="bg-green-600">
                                  ✓ {passedCount}
                                </Badge>
                              )}
                              {failedCount > 0 && (
                                <Badge className="bg-red-600">
                                  ✗ {failedCount}
                                </Badge>
                              )}
                            </>
                          )}
                        </div>
                      </AccordionTrigger>
                      <AccordionContent>
                        <div className="space-y-2">
                          {tests.map((test) => {
                            const result = getResult(test.id)
                            return (
                              <div
                                key={test.id}
                                className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                                  selectedResult?.test_id === test.id
                                    ? "ring-2 ring-primary"
                                    : "hover:bg-muted"
                                } ${
                                  result?.passed === true
                                    ? "border-green-500/50"
                                    : result?.passed === false
                                    ? "border-red-500/50"
                                    : ""
                                }`}
                                onClick={() =>
                                  result && setSelectedResult(result)
                                }
                              >
                                <div className="flex items-center justify-between">
                                  <span className="font-medium">
                                    {test.name}
                                  </span>
                                  {result !== undefined && (
                                    <span
                                      className={
                                        result.passed
                                          ? "text-green-600"
                                          : "text-red-600"
                                      }
                                    >
                                      {result.passed ? "✓ Passed" : "✗ Failed"}
                                    </span>
                                  )}
                                </div>
                                <div className="text-sm text-muted-foreground mt-1">
                                  <code>{test.query}</code>
                                </div>
                              </div>
                            )
                          })}
                        </div>
                      </AccordionContent>
                    </AccordionItem>
                  )
                })}
              </Accordion>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Right Panel - Failure Detail */}
      <div className="w-96 space-y-4">
        <Card>
          <CardHeader>
            <CardTitle>Test Detail</CardTitle>
          </CardHeader>
          <CardContent>
            {selectedResult ? (
              <div className="space-y-4">
                {/* Status */}
                <div
                  className={`p-3 rounded-lg ${
                    selectedResult.passed
                      ? "bg-green-500/10 text-green-600"
                      : "bg-red-500/10 text-red-600"
                  }`}
                >
                  <div className="font-medium">
                    {selectedResult.passed ? "✓ Test Passed" : "✗ Test Failed"}
                  </div>
                </div>

                {/* Expected vs Actual */}
                <div className="space-y-2">
                  <div className="text-sm font-medium">Expected</div>
                  <pre className="p-2 bg-muted rounded text-xs overflow-auto">
                    {JSON.stringify(selectedResult.expected, null, 2)}
                  </pre>
                </div>

                <div className="space-y-2">
                  <div className="text-sm font-medium">Actual</div>
                  <pre className="p-2 bg-muted rounded text-xs overflow-auto">
                    {JSON.stringify(selectedResult.actual, null, 2)}
                  </pre>
                </div>

                {/* Diagnosis */}
                {selectedResult.diagnosis && (
                  <div className="space-y-2">
                    <div className="text-sm font-medium">Auto-Diagnosis</div>
                    <div className="p-3 bg-yellow-500/10 rounded text-sm">
                      {selectedResult.diagnosis}
                    </div>
                  </div>
                )}

                {/* Derivation Tree */}
                {selectedResult.derivation && (
                  <div className="space-y-2">
                    <div className="text-sm font-medium">Derivation</div>
                    <DerivationTree
                      tree={selectedResult.derivation}
                      atom=""
                      method="xclingo"
                    />
                  </div>
                )}
              </div>
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                Run tests and select a result to see details
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
```

**Step 3: Add TestsView to AppShell**

Update `renderView()` in `AppShell.tsx`:

```tsx
import { TestsView } from "@/views/TestsView"

// In renderView():
case "tests":
  return <TestsView />
```

**Step 4: Verify Tests view works**

Test: Navigate to Tests view, run tests, verify results display.

**Step 5: Commit**

```bash
git add dashboard/frontend/src/
git commit -m "feat(dashboard): add tests view with execution and failure analysis"
```

---

## Phase 5: Approval Workflow

### Task 5.1: Create Session Backend Service

**Files:**
- Create: `dashboard/api/services/session_service.py`
- Create: `dashboard/api/routes/session.py`
- Modify: `dashboard/api/models.py`
- Modify: `dashboard/api/main.py`

**Step 1: Add session models to models.py**

Add to `dashboard/api/models.py`:

```python
# ============================================================================
# Session & Checklist Models
# ============================================================================

class ChecklistItem(BaseModel):
    """Single checklist item."""
    id: str = Field(..., description="Item ID (e.g., H1, T2)")
    category: str = Field(..., description="halachic, technical, testing, quality")
    label: str = Field(..., description="Short label")
    description: str = Field(..., description="Full description")
    signed: bool = Field(False, description="Whether signed off")
    signed_at: Optional[str] = Field(None, description="ISO timestamp")
    evidence: Optional[str] = Field(None, description="Evidence/notes")

class Session(BaseModel):
    """Validation session."""
    id: str = Field(..., description="Session UUID")
    reference: str = Field(..., description="Reference being validated (e.g., YD 87:3)")
    created_at: str = Field(..., description="ISO timestamp")
    updated_at: str = Field(..., description="ISO timestamp")
    status: str = Field("in_progress", description="in_progress, approved, rejected")
    checklist: List[ChecklistItem] = Field(default_factory=list)
    notes: Optional[str] = Field(None, description="Session notes")

class SessionCreateRequest(BaseModel):
    """Create session request."""
    reference: str

class ChecklistUpdateRequest(BaseModel):
    """Update checklist item request."""
    signed: bool
    evidence: Optional[str] = None
```

**Step 2: Create session_service.py**

Create `dashboard/api/services/session_service.py`:

```python
"""Session service with SQLite persistence.

Manages validation sessions and checklist state.
"""

import json
import logging
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Default checklist template
CHECKLIST_TEMPLATE = [
    # Halachic Accuracy
    {"id": "H1", "category": "halachic", "label": "Ruling Accuracy", "description": "Primary ruling matches source text exactly"},
    {"id": "H2", "category": "halachic", "label": "Conditions Complete", "description": "All qualifying conditions are encoded"},
    {"id": "H3", "category": "halachic", "label": "Exceptions Encoded", "description": "All exceptions and edge cases captured"},
    {"id": "H4", "category": "halachic", "label": "Madrega Correct", "description": "D'oraita/d'rabanan levels correctly assigned"},
    {"id": "H5", "category": "halachic", "label": "Machloket Positions", "description": "Dispute positions correctly attributed"},
    # Technical Accuracy
    {"id": "T1", "category": "technical", "label": "Predicates Correct", "description": "All predicates from vocabulary used correctly"},
    {"id": "T2", "category": "technical", "label": "Variables Scoped", "description": "Variable scope and binding are correct"},
    {"id": "T3", "category": "technical", "label": "World Inheritance", "description": "Inheritance and overrides work correctly"},
    # Testing
    {"id": "TE1", "category": "testing", "label": "Tests Pass", "description": "All automated tests pass"},
    {"id": "TE2", "category": "testing", "label": "Edge Cases Verified", "description": "Edge cases manually verified"},
    # Quality
    {"id": "Q1", "category": "quality", "label": "Makor Chain", "description": "Source citations complete and accurate"},
    {"id": "Q2", "category": "quality", "label": "No Regressions", "description": "No regressions in other encodings"},
]


class SessionService:
    """Service for managing validation sessions."""

    def __init__(self, db_path: Optional[Path] = None):
        """Initialize session service.

        Args:
            db_path: Path to SQLite database (default: dashboard/sessions.db)
        """
        self._db_path = db_path or Path(__file__).parent.parent / "sessions.db"
        self._init_db()

    def _init_db(self) -> None:
        """Initialize database schema."""
        conn = sqlite3.connect(self._db_path)
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    reference TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'in_progress',
                    checklist TEXT NOT NULL,
                    notes TEXT
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def create_session(self, reference: str) -> Dict[str, Any]:
        """Create a new validation session.

        Args:
            reference: Reference being validated

        Returns:
            Session dict
        """
        session_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()

        # Initialize checklist from template
        checklist = [
            {**item, "signed": False, "signed_at": None, "evidence": None}
            for item in CHECKLIST_TEMPLATE
        ]

        conn = sqlite3.connect(self._db_path)
        try:
            conn.execute(
                """
                INSERT INTO sessions (id, reference, created_at, updated_at, status, checklist, notes)
                VALUES (?, ?, ?, ?, 'in_progress', ?, NULL)
                """,
                (session_id, reference, now, now, json.dumps(checklist)),
            )
            conn.commit()
        finally:
            conn.close()

        return {
            "id": session_id,
            "reference": reference,
            "created_at": now,
            "updated_at": now,
            "status": "in_progress",
            "checklist": checklist,
            "notes": None,
        }

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID."""
        conn = sqlite3.connect(self._db_path)
        try:
            cursor = conn.execute(
                "SELECT * FROM sessions WHERE id = ?", (session_id,)
            )
            row = cursor.fetchone()
            if not row:
                return None

            return {
                "id": row[0],
                "reference": row[1],
                "created_at": row[2],
                "updated_at": row[3],
                "status": row[4],
                "checklist": json.loads(row[5]),
                "notes": row[6],
            }
        finally:
            conn.close()

    def list_sessions(self, reference: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all sessions, optionally filtered by reference."""
        conn = sqlite3.connect(self._db_path)
        try:
            if reference:
                cursor = conn.execute(
                    "SELECT * FROM sessions WHERE reference = ? ORDER BY created_at DESC",
                    (reference,),
                )
            else:
                cursor = conn.execute(
                    "SELECT * FROM sessions ORDER BY created_at DESC"
                )

            sessions = []
            for row in cursor.fetchall():
                sessions.append({
                    "id": row[0],
                    "reference": row[1],
                    "created_at": row[2],
                    "updated_at": row[3],
                    "status": row[4],
                    "checklist": json.loads(row[5]),
                    "notes": row[6],
                })
            return sessions
        finally:
            conn.close()

    def update_checklist_item(
        self, session_id: str, item_id: str, signed: bool, evidence: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Update a checklist item.

        Args:
            session_id: Session ID
            item_id: Checklist item ID (e.g., "H1")
            signed: Whether signed off
            evidence: Optional evidence/notes

        Returns:
            Updated session or None if not found
        """
        session = self.get_session(session_id)
        if not session:
            return None

        checklist = session["checklist"]
        for item in checklist:
            if item["id"] == item_id:
                item["signed"] = signed
                item["signed_at"] = datetime.utcnow().isoformat() if signed else None
                item["evidence"] = evidence
                break

        now = datetime.utcnow().isoformat()
        conn = sqlite3.connect(self._db_path)
        try:
            conn.execute(
                "UPDATE sessions SET checklist = ?, updated_at = ? WHERE id = ?",
                (json.dumps(checklist), now, session_id),
            )
            conn.commit()
        finally:
            conn.close()

        session["checklist"] = checklist
        session["updated_at"] = now
        return session

    def approve_session(self, session_id: str, notes: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Approve a session (all checklist items must be signed)."""
        session = self.get_session(session_id)
        if not session:
            return None

        # Check all items are signed
        if not all(item["signed"] for item in session["checklist"]):
            raise ValueError("Cannot approve: not all checklist items are signed")

        now = datetime.utcnow().isoformat()
        conn = sqlite3.connect(self._db_path)
        try:
            conn.execute(
                "UPDATE sessions SET status = 'approved', notes = ?, updated_at = ? WHERE id = ?",
                (notes, now, session_id),
            )
            conn.commit()
        finally:
            conn.close()

        session["status"] = "approved"
        session["notes"] = notes
        session["updated_at"] = now
        return session

    def reject_session(self, session_id: str, notes: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Reject a session."""
        session = self.get_session(session_id)
        if not session:
            return None

        now = datetime.utcnow().isoformat()
        conn = sqlite3.connect(self._db_path)
        try:
            conn.execute(
                "UPDATE sessions SET status = 'rejected', notes = ?, updated_at = ? WHERE id = ?",
                (notes, now, session_id),
            )
            conn.commit()
        finally:
            conn.close()

        session["status"] = "rejected"
        session["notes"] = notes
        session["updated_at"] = now
        return session
```

**Step 3: Create session routes**

Create `dashboard/api/routes/session.py`:

```python
"""Session API routes."""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException

from dashboard.api.models import (
    ChecklistUpdateRequest,
    Session,
    SessionCreateRequest,
)
from dashboard.api.services.session_service import SessionService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/session", tags=["session"])

# Service singleton
_session_service: Optional[SessionService] = None


def get_session_service() -> SessionService:
    """Get or create session service."""
    global _session_service
    if _session_service is None:
        _session_service = SessionService()
    return _session_service


@router.post("", response_model=Session)
async def create_session(request: SessionCreateRequest) -> Session:
    """Create a new validation session."""
    try:
        service = get_session_service()
        session = service.create_session(request.reference)
        return Session(**session)
    except Exception as e:
        logger.exception(f"Failed to create session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=list[Session])
async def list_sessions(reference: Optional[str] = None) -> list[Session]:
    """List all sessions."""
    try:
        service = get_session_service()
        sessions = service.list_sessions(reference)
        return [Session(**s) for s in sessions]
    except Exception as e:
        logger.exception(f"Failed to list sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{session_id}", response_model=Session)
async def get_session(session_id: str) -> Session:
    """Get session by ID."""
    service = get_session_service()
    session = service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return Session(**session)


@router.put("/{session_id}/checklist/{item_id}", response_model=Session)
async def update_checklist(
    session_id: str, item_id: str, request: ChecklistUpdateRequest
) -> Session:
    """Update a checklist item."""
    try:
        service = get_session_service()
        session = service.update_checklist_item(
            session_id, item_id, request.signed, request.evidence
        )
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return Session(**session)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to update checklist: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{session_id}/approve", response_model=Session)
async def approve_session(session_id: str, notes: Optional[str] = None) -> Session:
    """Approve a session."""
    try:
        service = get_session_service()
        session = service.approve_session(session_id, notes)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return Session(**session)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to approve session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{session_id}/reject", response_model=Session)
async def reject_session(session_id: str, notes: Optional[str] = None) -> Session:
    """Reject a session."""
    try:
        service = get_session_service()
        session = service.reject_session(session_id, notes)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return Session(**session)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to reject session: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

**Step 4: Register routes in main.py**

```python
from dashboard.api.routes import engine, artifacts, session

app.include_router(session.router)
```

**Step 5: Test session endpoints**

```bash
curl -X POST http://localhost:8080/api/session -H "Content-Type: application/json" -d '{"reference": "YD 87:3"}'
curl http://localhost:8080/api/session
```

**Step 6: Commit**

```bash
git add dashboard/
git commit -m "feat(dashboard): add session and checklist backend service"
```

---

### Task 5.2: Create Checklist View

**Files:**
- Create: `dashboard/frontend/src/views/ChecklistView.tsx`
- Update: `dashboard/frontend/src/lib/api.ts`
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`

**Step 1: Add session API methods to api.ts**

```typescript
// ============================================================================
// Session Types
// ============================================================================

export interface ChecklistItem {
  id: string
  category: string
  label: string
  description: string
  signed: boolean
  signed_at: string | null
  evidence: string | null
}

export interface Session {
  id: string
  reference: string
  created_at: string
  updated_at: string
  status: "in_progress" | "approved" | "rejected"
  checklist: ChecklistItem[]
  notes: string | null
}

// Add to api object:
  async createSession(reference: string): Promise<Session> {
    const res = await fetch(`${API_BASE}/session`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reference }),
    })
    return handleResponse<Session>(res)
  },

  async listSessions(reference?: string): Promise<Session[]> {
    const url = reference
      ? `${API_BASE}/session?reference=${encodeURIComponent(reference)}`
      : `${API_BASE}/session`
    const res = await fetch(url)
    return handleResponse<Session[]>(res)
  },

  async getSession(sessionId: string): Promise<Session> {
    const res = await fetch(`${API_BASE}/session/${sessionId}`)
    return handleResponse<Session>(res)
  },

  async updateChecklist(
    sessionId: string,
    itemId: string,
    signed: boolean,
    evidence?: string
  ): Promise<Session> {
    const res = await fetch(`${API_BASE}/session/${sessionId}/checklist/${itemId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ signed, evidence }),
    })
    return handleResponse<Session>(res)
  },

  async approveSession(sessionId: string, notes?: string): Promise<Session> {
    const url = notes
      ? `${API_BASE}/session/${sessionId}/approve?notes=${encodeURIComponent(notes)}`
      : `${API_BASE}/session/${sessionId}/approve`
    const res = await fetch(url, { method: "POST" })
    return handleResponse<Session>(res)
  },

  async rejectSession(sessionId: string, notes?: string): Promise<Session> {
    const url = notes
      ? `${API_BASE}/session/${sessionId}/reject?notes=${encodeURIComponent(notes)}`
      : `${API_BASE}/session/${sessionId}/reject`
    const res = await fetch(url, { method: "POST" })
    return handleResponse<Session>(res)
  },
```

**Step 2: Create ChecklistView** (See design document for full UI)

Create `src/views/ChecklistView.tsx` with:
- Progress dashboard with category completion bars
- Checklist items with sign-off capability
- Evidence input fields
- Final approval gate

**Step 3: Add to AppShell and test**

**Step 4: Commit**

---

### Task 5.3: Create Session View

Create `src/views/SessionView.tsx` with session history and management.

---

## Phase 6: Coverage & Polish

### Task 6.1: Create Coverage View

**Files:**
- Create: `dashboard/api/services/coverage_service.py`
- Create: `dashboard/api/routes/coverage.py`
- Create: `dashboard/frontend/src/views/CoverageView.tsx`

See design document for full requirements.

### Task 6.2-6.5: Polish Tasks

- Add keyboard shortcuts (Ctrl+Enter to run query, etc.)
- Add export functionality (PDF, JSON, ZIP)
- Add status bar component
- Final UI polish

---

## Summary

| Phase | Tasks | Estimated Steps |
|-------|-------|-----------------|
| 3.4 | Derivation Tree | 4 |
| 4.1 | Artifact Backend | 6 |
| 4.2 | Sources View | 6 |
| 4.3 | Tests View | 5 |
| 5.1 | Session Backend | 6 |
| 5.2 | Checklist View | 4 |
| 5.3 | Session View | 4 |
| 6.1 | Coverage View | 6 |
| 6.2-6.5 | Polish | 8 |

**Total: 49 steps across 9 tasks**

---

*Plan created 2026-01-25*
