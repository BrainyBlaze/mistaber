# Validator Dashboard Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a comprehensive web dashboard for validating Mistaber halacha encodings with source verification, query exploration, test execution, and approval workflows.

**Architecture:** FastAPI backend wrapping HsrsEngine + React frontend with shadcn/ui. The backend exposes REST endpoints for engine operations (query, compare, analyze, explain) and artifact loading. The frontend provides 7 views: Sources, Query Builder, Tests, Worlds, Checklist, Files, and Coverage.

**Tech Stack:**
- Backend: FastAPI, Python 3.10+, HsrsEngine, SQLite (sessions)
- Frontend: React 18, TypeScript, shadcn/ui, Tailwind, @xyflow/react, Monaco Editor, Zustand, @tanstack/react-query

---

## Phase 1: Backend Infrastructure

### Task 1.1: Create Dashboard Package Structure

**Files:**
- Create: `dashboard/` directory structure
- Create: `dashboard/__init__.py`
- Create: `dashboard/api/__init__.py`
- Create: `dashboard/api/main.py`

**Step 1: Create directory structure**

```bash
mkdir -p dashboard/api
touch dashboard/__init__.py
touch dashboard/api/__init__.py
```

**Step 2: Create minimal FastAPI app**

Create `dashboard/api/main.py`:

```python
"""Mistaber Validator Dashboard API."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Mistaber Validator Dashboard",
    description="API for validating halacha encodings",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "mistaber-dashboard"}
```

**Step 3: Test the server starts**

Run: `cd dashboard && uvicorn api.main:app --reload --port 8080`
Expected: Server starts, visit http://localhost:8080/api/health returns `{"status": "ok"}`

**Step 4: Commit**

```bash
git add dashboard/
git commit -m "feat(dashboard): initialize FastAPI backend structure"
```

---

### Task 1.2: Add Engine Wrapper Service

**Files:**
- Create: `dashboard/api/services/__init__.py`
- Create: `dashboard/api/services/engine_service.py`
- Test: `dashboard/tests/test_engine_service.py`

**Step 1: Create test file**

Create `dashboard/tests/__init__.py` and `dashboard/tests/test_engine_service.py`:

```python
"""Tests for engine service."""

import pytest
from pathlib import Path


class TestEngineService:
    """Test engine service wrapper."""

    def test_engine_initializes(self):
        """Engine should initialize with ontology path."""
        from dashboard.api.services.engine_service import EngineService

        ontology_path = Path(__file__).parent.parent.parent.parent / "mistaber" / "ontology"
        if not ontology_path.exists():
            pytest.skip("Ontology not found")

        service = EngineService(ontology_path)
        assert service.is_loaded

    def test_query_returns_results(self):
        """Query should return list of results."""
        from dashboard.api.services.engine_service import EngineService

        ontology_path = Path(__file__).parent.parent.parent.parent / "mistaber" / "ontology"
        if not ontology_path.exists():
            pytest.skip("Ontology not found")

        service = EngineService(ontology_path)
        results = service.query("world(X)")

        assert isinstance(results, list)
        assert len(results) >= 7  # At least 7 worlds
```

**Step 2: Run test to verify it fails**

Run: `pytest dashboard/tests/test_engine_service.py -v`
Expected: FAIL with "No module named 'dashboard.api.services'"

**Step 3: Create engine service**

Create `dashboard/api/services/__init__.py`:
```python
"""Services package."""
```

Create `dashboard/api/services/engine_service.py`:

```python
"""Engine service wrapping HsrsEngine."""

from pathlib import Path
from typing import Any, Dict, List, Optional

from mistaber.engine import HsrsEngine


class EngineService:
    """Service wrapper for HsrsEngine."""

    def __init__(self, ontology_path: Path):
        """Initialize engine with ontology path."""
        self._engine = HsrsEngine(ontology_path)

    @property
    def is_loaded(self) -> bool:
        """Return True if engine is loaded."""
        return self._engine.is_loaded

    def query(self, pattern: str, world: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Execute a query pattern.

        Args:
            pattern: ASP query pattern (e.g., "world(X)")
            world: Optional world context

        Returns:
            List of result dictionaries with variable bindings
        """
        return self._engine.query(pattern)

    def compare(
        self, pattern: str, worlds: List[str]
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Compare query results across multiple worlds.

        Args:
            pattern: ASP query pattern
            worlds: List of world names to compare

        Returns:
            Dict mapping world names to results
        """
        return self._engine.compare(pattern, worlds)

    def analyze(
        self, scenario: str, query: str, world: str = "base"
    ) -> Dict[str, Any]:
        """
        Analyze a scenario with additional facts.

        Args:
            scenario: Additional ASP facts
            query: Query pattern to evaluate
            world: World context

        Returns:
            Analysis results with derived atoms
        """
        return self._engine.analyze(scenario, query, world)

    def explain(
        self, atom: str, world: str = "base", facts: str = ""
    ) -> Dict[str, Any]:
        """
        Get derivation explanation for an atom.

        Args:
            atom: Atom to explain
            world: World context
            facts: Additional facts

        Returns:
            Derivation tree
        """
        return self._engine.explain(atom, world, facts)

    def get_worlds(self) -> List[Dict[str, Any]]:
        """
        Get all worlds with their relationships.

        Returns:
            List of world info dicts
        """
        worlds_result = self._engine.query("world(W)")
        accessible_result = self._engine.query("accessible(Child, Parent)")

        # Build world info
        worlds = []
        for w in worlds_result:
            world_id = w["W"]
            # Find parent
            parent = None
            children = []
            for a in accessible_result:
                if a["Child"] == world_id:
                    parent = a["Parent"]
                if a["Parent"] == world_id:
                    children.append(a["Child"])

            worlds.append({
                "id": world_id,
                "name": world_id,
                "parent": parent,
                "children": children,
            })

        return worlds
```

**Step 4: Run test to verify it passes**

Run: `pytest dashboard/tests/test_engine_service.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/
git commit -m "feat(dashboard): add engine service wrapper"
```

---

### Task 1.3: Add Query API Endpoint

**Files:**
- Modify: `dashboard/api/main.py`
- Create: `dashboard/api/routes/__init__.py`
- Create: `dashboard/api/routes/engine.py`
- Create: `dashboard/api/models.py`
- Test: `dashboard/tests/test_api.py`

**Step 1: Create test file**

Create `dashboard/tests/test_api.py`:

```python
"""Tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Create test client."""
    from dashboard.api.main import app
    return TestClient(app)


class TestEngineAPI:
    """Test engine API endpoints."""

    def test_query_endpoint(self, client):
        """POST /api/query should return results."""
        response = client.post(
            "/api/query",
            json={"pattern": "world(X)"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "count" in data
        assert isinstance(data["results"], list)

    def test_worlds_endpoint(self, client):
        """GET /api/ontology/worlds should return world graph."""
        response = client.get("/api/ontology/worlds")
        assert response.status_code == 200
        data = response.json()
        assert "worlds" in data
        assert len(data["worlds"]) >= 7
```

**Step 2: Run test to verify it fails**

Run: `pytest dashboard/tests/test_api.py -v`
Expected: FAIL with 404 or missing endpoint

**Step 3: Create Pydantic models**

Create `dashboard/api/models.py`:

```python
"""API request/response models."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class QueryRequest(BaseModel):
    """Query request body."""
    pattern: str
    world: Optional[str] = None


class QueryResponse(BaseModel):
    """Query response body."""
    results: List[Dict[str, Any]]
    count: int


class CompareRequest(BaseModel):
    """Compare request body."""
    pattern: str
    worlds: List[str]


class CompareResponse(BaseModel):
    """Compare response body."""
    results: Dict[str, List[Dict[str, Any]]]


class AnalyzeRequest(BaseModel):
    """Analyze request body."""
    scenario: str
    query: str
    world: str = "base"


class ExplainRequest(BaseModel):
    """Explain request body."""
    atom: str
    world: str = "base"
    facts: str = ""


class World(BaseModel):
    """World info."""
    id: str
    name: str
    parent: Optional[str]
    children: List[str]


class WorldsResponse(BaseModel):
    """Worlds response body."""
    worlds: List[World]
```

**Step 4: Create engine routes**

Create `dashboard/api/routes/__init__.py`:
```python
"""API routes package."""
```

Create `dashboard/api/routes/engine.py`:

```python
"""Engine API routes."""

from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException

from dashboard.api.models import (
    QueryRequest,
    QueryResponse,
    CompareRequest,
    CompareResponse,
    AnalyzeRequest,
    ExplainRequest,
    WorldsResponse,
)
from dashboard.api.services.engine_service import EngineService

router = APIRouter(prefix="/api", tags=["engine"])

# Initialize engine service (singleton)
_engine_service: Optional[EngineService] = None


def get_engine() -> EngineService:
    """Get or create engine service."""
    global _engine_service
    if _engine_service is None:
        ontology_path = Path(__file__).parent.parent.parent.parent / "mistaber" / "ontology"
        _engine_service = EngineService(ontology_path)
    return _engine_service


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """Execute a query pattern."""
    try:
        engine = get_engine()
        results = engine.query(request.pattern, request.world)
        return QueryResponse(results=results, count=len(results))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/compare", response_model=CompareResponse)
async def compare(request: CompareRequest):
    """Compare query across worlds."""
    try:
        engine = get_engine()
        results = engine.compare(request.pattern, request.worlds)
        return CompareResponse(results=results)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze")
async def analyze(request: AnalyzeRequest):
    """Analyze a scenario."""
    try:
        engine = get_engine()
        results = engine.analyze(request.scenario, request.query, request.world)
        return results
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/explain")
async def explain(request: ExplainRequest):
    """Get derivation explanation."""
    try:
        engine = get_engine()
        results = engine.explain(request.atom, request.world, request.facts)
        return results
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/ontology/worlds", response_model=WorldsResponse)
async def get_worlds():
    """Get all worlds with relationships."""
    try:
        engine = get_engine()
        worlds = engine.get_worlds()
        return WorldsResponse(worlds=worlds)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

**Step 5: Update main.py to include routes**

Update `dashboard/api/main.py`:

```python
"""Mistaber Validator Dashboard API."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from dashboard.api.routes import engine

app = FastAPI(
    title="Mistaber Validator Dashboard",
    description="API for validating halacha encodings",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(engine.router)


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "mistaber-dashboard"}
```

**Step 6: Run tests to verify they pass**

Run: `pytest dashboard/tests/test_api.py -v`
Expected: PASS

**Step 7: Commit**

```bash
git add dashboard/
git commit -m "feat(dashboard): add query and worlds API endpoints"
```

---

### Task 1.4: Add Ontology Predicates Endpoint

**Files:**
- Modify: `dashboard/api/services/engine_service.py`
- Modify: `dashboard/api/routes/engine.py`
- Modify: `dashboard/api/models.py`
- Test: `dashboard/tests/test_api.py`

**Step 1: Add test**

Add to `dashboard/tests/test_api.py`:

```python
    def test_predicates_endpoint(self, client):
        """GET /api/ontology/predicates should return predicate registry."""
        response = client.get("/api/ontology/predicates")
        assert response.status_code == 200
        data = response.json()
        assert "predicates" in data
        assert "sorts" in data
        # Should have known predicates
        pred_names = [p["name"] for p in data["predicates"]]
        assert "issur" in pred_names or "holds" in pred_names
```

**Step 2: Run test to verify it fails**

Run: `pytest dashboard/tests/test_api.py::TestEngineAPI::test_predicates_endpoint -v`
Expected: FAIL with 404

**Step 3: Add Predicate model**

Add to `dashboard/api/models.py`:

```python
class Predicate(BaseModel):
    """Predicate info from registry."""
    name: str
    arity: int
    category: str
    signature: List[str]
    cwa: bool
    description: str


class Sort(BaseModel):
    """Sort (type) info."""
    name: str
    values: List[str]


class PredicatesResponse(BaseModel):
    """Predicates response body."""
    predicates: List[Predicate]
    sorts: List[Sort]
```

**Step 4: Add get_predicates to engine service**

Add to `dashboard/api/services/engine_service.py`:

```python
    def get_predicates(self) -> Dict[str, Any]:
        """
        Get predicate registry.

        Returns:
            Dict with predicates and sorts
        """
        # Define known predicates (from schema/predicate_registry)
        predicates = [
            {"name": "issur", "arity": 3, "category": "normative",
             "signature": ["action", "mixture", "madrega"], "cwa": False,
             "description": "Prohibition on action for mixture at level"},
            {"name": "heter", "arity": 2, "category": "normative",
             "signature": ["action", "mixture"], "cwa": False,
             "description": "Permission for action on mixture"},
            {"name": "sakana", "arity": 1, "category": "normative",
             "signature": ["mixture"], "cwa": False,
             "description": "Health danger applies to mixture"},
            {"name": "holds", "arity": 2, "category": "world",
             "signature": ["proposition", "world"], "cwa": False,
             "description": "Proposition holds in world"},
            {"name": "asserts", "arity": 2, "category": "world",
             "signature": ["world", "proposition"], "cwa": False,
             "description": "World directly asserts proposition"},
            {"name": "override", "arity": 3, "category": "world",
             "signature": ["world", "proposition", "value"], "cwa": False,
             "description": "World overrides inherited proposition"},
            {"name": "accessible", "arity": 2, "category": "world",
             "signature": ["world", "world"], "cwa": True,
             "description": "Child world inherits from parent"},
            {"name": "world", "arity": 1, "category": "world",
             "signature": ["world"], "cwa": True,
             "description": "Declares a world"},
            {"name": "machloket", "arity": 4, "category": "world",
             "signature": ["topic", "world", "world", "entity"], "cwa": False,
             "description": "Dispute between authorities"},
            {"name": "food", "arity": 1, "category": "definitional",
             "signature": ["food"], "cwa": True,
             "description": "Declares a food item"},
            {"name": "food_type", "arity": 2, "category": "definitional",
             "signature": ["food", "food_category"], "cwa": True,
             "description": "Assigns food category"},
            {"name": "mixture", "arity": 1, "category": "definitional",
             "signature": ["mixture"], "cwa": True,
             "description": "Declares a mixture"},
            {"name": "contains", "arity": 2, "category": "definitional",
             "signature": ["mixture", "food"], "cwa": True,
             "description": "Mixture contains food"},
            {"name": "rule", "arity": 1, "category": "metadata",
             "signature": ["rule_id"], "cwa": True,
             "description": "Declares a rule ID"},
            {"name": "makor", "arity": 2, "category": "metadata",
             "signature": ["rule_id", "source"], "cwa": True,
             "description": "Rule source citation"},
            {"name": "madrega", "arity": 2, "category": "metadata",
             "signature": ["rule_id", "level"], "cwa": True,
             "description": "Rule normative level"},
            {"name": "scope", "arity": 2, "category": "metadata",
             "signature": ["rule_id", "world"], "cwa": True,
             "description": "Rule applies in world"},
        ]

        sorts = [
            {"name": "action", "values": ["achiila", "bishul", "hanaah"]},
            {"name": "madrega", "values": ["d_oraita", "d_rabanan", "minhag", "chumra"]},
            {"name": "food_category", "values": ["basar", "chalav", "dag", "of", "chaya", "beheima", "parve"]},
            {"name": "world", "values": ["base", "mechaber", "rema", "gra", "sefardi_yo", "ashk_mb", "ashk_ah"]},
            {"name": "context", "values": ["lechatchila", "bediavad", "shaas_hadchak"]},
        ]

        return {"predicates": predicates, "sorts": sorts}
```

**Step 5: Add endpoint to routes**

Add to `dashboard/api/routes/engine.py`:

```python
from dashboard.api.models import (
    # ... existing imports ...
    PredicatesResponse,
)

@router.get("/ontology/predicates", response_model=PredicatesResponse)
async def get_predicates():
    """Get predicate registry."""
    try:
        engine = get_engine()
        data = engine.get_predicates()
        return PredicatesResponse(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

**Step 6: Run test to verify it passes**

Run: `pytest dashboard/tests/test_api.py::TestEngineAPI::test_predicates_endpoint -v`
Expected: PASS

**Step 7: Commit**

```bash
git add dashboard/
git commit -m "feat(dashboard): add predicates endpoint for ontology browser"
```

---

### Task 1.5: Add CLI Entry Point

**Files:**
- Create: `dashboard/cli.py`
- Modify: `pyproject.toml` (add entry point)

**Step 1: Create CLI module**

Create `dashboard/cli.py`:

```python
"""CLI for Mistaber Validator Dashboard."""

import webbrowser
from pathlib import Path

import click
import uvicorn


@click.group()
def cli():
    """Mistaber Validator Dashboard CLI."""
    pass


@cli.command()
@click.option("--ontology", "-o", type=click.Path(exists=True),
              default="./mistaber/ontology", help="Path to ontology directory")
@click.option("--port", "-p", type=int, default=8080, help="Port to serve on")
@click.option("--host", "-h", type=str, default="127.0.0.1", help="Host to bind to")
@click.option("--no-browser", is_flag=True, help="Don't open browser automatically")
def serve(ontology: str, port: int, host: str, no_browser: bool):
    """Start the validator dashboard server."""
    import os
    os.environ["MISTABER_ONTOLOGY_PATH"] = str(Path(ontology).resolve())

    click.echo(f"Starting Mistaber Validator Dashboard...")
    click.echo(f"  Ontology: {ontology}")
    click.echo(f"  URL: http://{host}:{port}")

    if not no_browser:
        webbrowser.open(f"http://{host}:{port}")

    uvicorn.run(
        "dashboard.api.main:app",
        host=host,
        port=port,
        reload=True,
    )


if __name__ == "__main__":
    cli()
```

**Step 2: Test CLI works**

Run: `python -m dashboard.cli serve --help`
Expected: Shows help with options

**Step 3: Commit**

```bash
git add dashboard/cli.py
git commit -m "feat(dashboard): add CLI entry point for serve command"
```

---

## Phase 2: Frontend Foundation

### Task 2.1: Initialize React Project with Vite

**Files:**
- Create: `dashboard/frontend/` (Vite React TypeScript project)

**Step 1: Create Vite project**

```bash
cd dashboard
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
```

**Step 2: Install core dependencies**

```bash
npm install @tanstack/react-query zustand
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

**Step 3: Configure Tailwind**

Update `tailwind.config.js`:

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

Update `src/index.css`:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

**Step 4: Verify dev server starts**

Run: `npm run dev`
Expected: Vite dev server starts at http://localhost:5173

**Step 5: Commit**

```bash
git add dashboard/frontend/
git commit -m "feat(dashboard): initialize React frontend with Vite"
```

---

### Task 2.2: Install and Configure shadcn/ui

**Files:**
- Modify: `dashboard/frontend/` configuration

**Step 1: Initialize shadcn/ui**

```bash
cd dashboard/frontend
npx shadcn@latest init
```

Select:
- TypeScript: Yes
- Style: Default
- Base color: Slate
- CSS variables: Yes

**Step 2: Add core components**

```bash
npx shadcn@latest add button card input label tabs
npx shadcn@latest add dropdown-menu select checkbox
npx shadcn@latest add scroll-area separator badge
npx shadcn@latest add collapsible accordion tooltip
```

**Step 3: Verify components work**

Update `src/App.tsx`:

```tsx
import { Button } from "@/components/ui/button"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

function App() {
  return (
    <div className="min-h-screen bg-background p-8">
      <Card className="max-w-md mx-auto">
        <CardHeader>
          <CardTitle>Mistaber Validator</CardTitle>
        </CardHeader>
        <CardContent>
          <Button>Get Started</Button>
        </CardContent>
      </Card>
    </div>
  )
}

export default App
```

**Step 4: Verify it renders**

Run: `npm run dev`
Expected: Card with button renders correctly

**Step 5: Commit**

```bash
git add dashboard/frontend/
git commit -m "feat(dashboard): configure shadcn/ui components"
```

---

### Task 2.3: Create App Shell Layout

**Files:**
- Create: `dashboard/frontend/src/components/layout/`
- Create: `dashboard/frontend/src/components/layout/Header.tsx`
- Create: `dashboard/frontend/src/components/layout/Sidebar.tsx`
- Create: `dashboard/frontend/src/components/layout/AppShell.tsx`
- Modify: `dashboard/frontend/src/App.tsx`

**Step 1: Create Header component**

Create `src/components/layout/Header.tsx`:

```tsx
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

interface HeaderProps {
  currentReference: string
  currentWorld: string
  onWorldChange: (world: string) => void
}

const WORLDS = [
  { id: "base", label: "Base (SA)" },
  { id: "mechaber", label: "Mechaber" },
  { id: "rema", label: "Rema" },
  { id: "gra", label: "GRA" },
  { id: "sefardi_yo", label: "Sefardi (YO)" },
  { id: "ashk_mb", label: "Ashk (MB)" },
  { id: "ashk_ah", label: "Ashk (AH)" },
]

export function Header({ currentReference, currentWorld, onWorldChange }: HeaderProps) {
  return (
    <header className="h-14 border-b bg-background px-4 flex items-center justify-between">
      <div className="flex items-center gap-4">
        <h1 className="text-lg font-semibold">🏛️ Mistaber Validator</h1>
        <span className="text-muted-foreground">{currentReference}</span>
      </div>

      <div className="flex items-center gap-2">
        <span className="text-sm text-muted-foreground">World:</span>
        <Select value={currentWorld} onValueChange={onWorldChange}>
          <SelectTrigger className="w-40">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {WORLDS.map((w) => (
              <SelectItem key={w.id} value={w.id}>
                {w.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
    </header>
  )
}
```

**Step 2: Create Sidebar component**

Create `src/components/layout/Sidebar.tsx`:

```tsx
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Separator } from "@/components/ui/separator"

type View =
  | "sources"
  | "query"
  | "tests"
  | "worlds"
  | "checklist"
  | "coverage"
  | "files"
  | "session"

interface SidebarProps {
  currentView: View
  onViewChange: (view: View) => void
}

const NAV_ITEMS: { id: View; label: string; icon: string }[] = [
  { id: "sources", label: "Sources", icon: "📖" },
  { id: "query", label: "Query", icon: "🔍" },
  { id: "tests", label: "Tests", icon: "🧪" },
  { id: "worlds", label: "Worlds", icon: "🌐" },
  { id: "checklist", label: "Checklist", icon: "✅" },
  { id: "coverage", label: "Coverage", icon: "📊" },
]

const UTIL_ITEMS: { id: View; label: string; icon: string }[] = [
  { id: "files", label: "Files", icon: "📁" },
  { id: "session", label: "Session", icon: "📋" },
]

export function Sidebar({ currentView, onViewChange }: SidebarProps) {
  return (
    <aside className="w-48 border-r bg-muted/30">
      <ScrollArea className="h-full py-2">
        <div className="px-2 space-y-1">
          {NAV_ITEMS.map((item) => (
            <Button
              key={item.id}
              variant={currentView === item.id ? "secondary" : "ghost"}
              className={cn(
                "w-full justify-start gap-2",
                currentView === item.id && "bg-secondary"
              )}
              onClick={() => onViewChange(item.id)}
            >
              <span>{item.icon}</span>
              {item.label}
            </Button>
          ))}
        </div>

        <Separator className="my-2" />

        <div className="px-2 space-y-1">
          {UTIL_ITEMS.map((item) => (
            <Button
              key={item.id}
              variant={currentView === item.id ? "secondary" : "ghost"}
              className={cn(
                "w-full justify-start gap-2 text-muted-foreground",
                currentView === item.id && "bg-secondary text-foreground"
              )}
              onClick={() => onViewChange(item.id)}
            >
              <span>{item.icon}</span>
              {item.label}
            </Button>
          ))}
        </div>
      </ScrollArea>
    </aside>
  )
}
```

**Step 3: Create AppShell component**

Create `src/components/layout/AppShell.tsx`:

```tsx
import { useState } from "react"
import { Header } from "./Header"
import { Sidebar } from "./Sidebar"

type View =
  | "sources"
  | "query"
  | "tests"
  | "worlds"
  | "checklist"
  | "coverage"
  | "files"
  | "session"

export function AppShell() {
  const [currentView, setCurrentView] = useState<View>("query")
  const [currentWorld, setCurrentWorld] = useState("mechaber")
  const currentReference = "YD 87:3 - דגים בחלב"

  return (
    <div className="h-screen flex flex-col">
      <Header
        currentReference={currentReference}
        currentWorld={currentWorld}
        onWorldChange={setCurrentWorld}
      />

      <div className="flex-1 flex overflow-hidden">
        <Sidebar currentView={currentView} onViewChange={setCurrentView} />

        <main className="flex-1 overflow-auto p-4">
          <div className="text-muted-foreground text-center py-12">
            {currentView.charAt(0).toUpperCase() + currentView.slice(1)} View
            <br />
            <span className="text-sm">Coming soon...</span>
          </div>
        </main>
      </div>
    </div>
  )
}
```

**Step 4: Update App.tsx**

```tsx
import { AppShell } from "@/components/layout/AppShell"

function App() {
  return <AppShell />
}

export default App
```

**Step 5: Verify layout renders**

Run: `npm run dev`
Expected: Full app shell with header, sidebar, and main area

**Step 6: Commit**

```bash
git add dashboard/frontend/src/components/
git commit -m "feat(dashboard): add app shell layout with header and sidebar"
```

---

### Task 2.4: Add API Client and React Query Setup

**Files:**
- Create: `dashboard/frontend/src/lib/api.ts`
- Create: `dashboard/frontend/src/hooks/useEngine.ts`
- Modify: `dashboard/frontend/src/main.tsx`

**Step 1: Create API client**

Create `src/lib/api.ts`:

```typescript
const API_BASE = "http://localhost:8080/api"

export interface QueryRequest {
  pattern: string
  world?: string
}

export interface QueryResponse {
  results: Record<string, unknown>[]
  count: number
}

export interface World {
  id: string
  name: string
  parent: string | null
  children: string[]
}

export interface Predicate {
  name: string
  arity: number
  category: string
  signature: string[]
  cwa: boolean
  description: string
}

export interface Sort {
  name: string
  values: string[]
}

export const api = {
  async query(request: QueryRequest): Promise<QueryResponse> {
    const res = await fetch(`${API_BASE}/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    })
    if (!res.ok) throw new Error(`Query failed: ${res.statusText}`)
    return res.json()
  },

  async getWorlds(): Promise<{ worlds: World[] }> {
    const res = await fetch(`${API_BASE}/ontology/worlds`)
    if (!res.ok) throw new Error(`Failed to fetch worlds: ${res.statusText}`)
    return res.json()
  },

  async getPredicates(): Promise<{ predicates: Predicate[]; sorts: Sort[] }> {
    const res = await fetch(`${API_BASE}/ontology/predicates`)
    if (!res.ok) throw new Error(`Failed to fetch predicates: ${res.statusText}`)
    return res.json()
  },

  async compare(pattern: string, worlds: string[]): Promise<{ results: Record<string, unknown[]> }> {
    const res = await fetch(`${API_BASE}/compare`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pattern, worlds }),
    })
    if (!res.ok) throw new Error(`Compare failed: ${res.statusText}`)
    return res.json()
  },

  async health(): Promise<{ status: string }> {
    const res = await fetch(`${API_BASE}/health`)
    return res.json()
  },
}
```

**Step 2: Create React Query hooks**

Create `src/hooks/useEngine.ts`:

```typescript
import { useQuery, useMutation } from "@tanstack/react-query"
import { api, QueryRequest } from "@/lib/api"

export function useWorlds() {
  return useQuery({
    queryKey: ["worlds"],
    queryFn: () => api.getWorlds(),
  })
}

export function usePredicates() {
  return useQuery({
    queryKey: ["predicates"],
    queryFn: () => api.getPredicates(),
  })
}

export function useQuery_Engine(pattern: string, enabled = true) {
  return useQuery({
    queryKey: ["query", pattern],
    queryFn: () => api.query({ pattern }),
    enabled: enabled && pattern.length > 0,
  })
}

export function useQueryMutation() {
  return useMutation({
    mutationFn: (request: QueryRequest) => api.query(request),
  })
}

export function useHealth() {
  return useQuery({
    queryKey: ["health"],
    queryFn: () => api.health(),
    refetchInterval: 30000, // Check every 30s
  })
}
```

**Step 3: Setup React Query provider**

Update `src/main.tsx`:

```tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from './App.tsx'
import './index.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60, // 1 minute
      retry: 1,
    },
  },
})

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>
  </React.StrictMode>,
)
```

**Step 4: Commit**

```bash
git add dashboard/frontend/src/
git commit -m "feat(dashboard): add API client and React Query hooks"
```

---

## Phase 3: Core Views (Query Builder, Worlds)

### Task 3.1: Create Query View with Basic Query Input

**Files:**
- Create: `dashboard/frontend/src/views/QueryView.tsx`
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`

**Step 1: Create QueryView component**

Create `src/views/QueryView.tsx`:

```tsx
import { useState } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { useQueryMutation } from "@/hooks/useEngine"

export function QueryView() {
  const [pattern, setPattern] = useState("world(X)")
  const queryMutation = useQueryMutation()

  const handleQuery = () => {
    queryMutation.mutate({ pattern })
  }

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>Query Builder</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex gap-2">
            <Input
              placeholder="Enter query pattern..."
              value={pattern}
              onChange={(e) => setPattern(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleQuery()}
              className="font-mono"
            />
            <Button onClick={handleQuery} disabled={queryMutation.isPending}>
              {queryMutation.isPending ? "Running..." : "▶ Run"}
            </Button>
          </div>

          <div className="flex gap-2 flex-wrap">
            <span className="text-sm text-muted-foreground">Quick:</span>
            {["world(X)", "holds(sakana(M), W)", "machloket(T, A, B, E)"].map((q) => (
              <Badge
                key={q}
                variant="outline"
                className="cursor-pointer hover:bg-secondary"
                onClick={() => setPattern(q)}
              >
                {q}
              </Badge>
            ))}
          </div>
        </CardContent>
      </Card>

      {queryMutation.data && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              Results
              <Badge variant="secondary">{queryMutation.data.count} results</Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="bg-muted p-4 rounded-lg overflow-auto max-h-96 text-sm">
              {JSON.stringify(queryMutation.data.results, null, 2)}
            </pre>
          </CardContent>
        </Card>
      )}

      {queryMutation.error && (
        <Card className="border-destructive">
          <CardContent className="pt-4">
            <p className="text-destructive">
              Error: {(queryMutation.error as Error).message}
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
```

**Step 2: Add QueryView to AppShell**

Update `src/components/layout/AppShell.tsx` to render views:

```tsx
import { useState } from "react"
import { Header } from "./Header"
import { Sidebar } from "./Sidebar"
import { QueryView } from "@/views/QueryView"

// ... existing types ...

export function AppShell() {
  const [currentView, setCurrentView] = useState<View>("query")
  const [currentWorld, setCurrentWorld] = useState("mechaber")
  const currentReference = "YD 87:3 - דגים בחלב"

  const renderView = () => {
    switch (currentView) {
      case "query":
        return <QueryView />
      default:
        return (
          <div className="text-muted-foreground text-center py-12">
            {currentView.charAt(0).toUpperCase() + currentView.slice(1)} View
            <br />
            <span className="text-sm">Coming soon...</span>
          </div>
        )
    }
  }

  return (
    <div className="h-screen flex flex-col">
      <Header
        currentReference={currentReference}
        currentWorld={currentWorld}
        onWorldChange={setCurrentWorld}
      />

      <div className="flex-1 flex overflow-hidden">
        <Sidebar currentView={currentView} onViewChange={setCurrentView} />

        <main className="flex-1 overflow-auto p-4">
          {renderView()}
        </main>
      </div>
    </div>
  )
}
```

**Step 3: Test with backend running**

Terminal 1: `python -m dashboard.cli serve`
Terminal 2: `cd dashboard/frontend && npm run dev`

Visit http://localhost:5173, click Query view, run a query.

**Step 4: Commit**

```bash
git add dashboard/frontend/src/
git commit -m "feat(dashboard): add basic query view with pattern input"
```

---

### Task 3.2: Create Worlds View with Kripke Graph

**Files:**
- Install: `@xyflow/react`
- Create: `dashboard/frontend/src/views/WorldsView.tsx`
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`

**Step 1: Install xyflow**

```bash
cd dashboard/frontend
npm install @xyflow/react
```

**Step 2: Create WorldsView**

Create `src/views/WorldsView.tsx`:

```tsx
import { useCallback, useMemo } from "react"
import {
  ReactFlow,
  Node,
  Edge,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
} from "@xyflow/react"
import "@xyflow/react/dist/style.css"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { useWorlds } from "@/hooks/useEngine"

// Layout positions for Kripke hierarchy
const POSITIONS: Record<string, { x: number; y: number }> = {
  base: { x: 250, y: 0 },
  mechaber: { x: 100, y: 120 },
  rema: { x: 250, y: 120 },
  gra: { x: 400, y: 120 },
  sefardi_yo: { x: 100, y: 240 },
  ashk_mb: { x: 250, y: 240 },
  ashk_ah: { x: 400, y: 240 },
}

export function WorldsView() {
  const { data, isLoading, error } = useWorlds()

  const { nodes, edges } = useMemo(() => {
    if (!data?.worlds) return { nodes: [], edges: [] }

    const nodes: Node[] = data.worlds.map((world) => ({
      id: world.id,
      position: POSITIONS[world.id] || { x: 0, y: 0 },
      data: {
        label: (
          <div className="text-center">
            <div className="font-semibold">{world.name}</div>
            <div className="text-xs text-muted-foreground">
              {world.children.length} children
            </div>
          </div>
        ),
      },
      style: {
        background: world.id === "base" ? "#4a5568" : "#2d3748",
        color: "white",
        border: "1px solid #718096",
        borderRadius: 8,
        padding: 10,
        minWidth: 100,
      },
    }))

    const edges: Edge[] = data.worlds
      .filter((w) => w.parent)
      .map((world) => ({
        id: `${world.parent}-${world.id}`,
        source: world.parent!,
        target: world.id,
        type: "smoothstep",
        animated: true,
        style: { stroke: "#718096" },
      }))

    return { nodes, edges }
  }, [data])

  const [nodesState, setNodes, onNodesChange] = useNodesState(nodes)
  const [edgesState, setEdges, onEdgesChange] = useEdgesState(edges)

  // Update nodes when data changes
  useMemo(() => {
    setNodes(nodes)
    setEdges(edges)
  }, [nodes, edges, setNodes, setEdges])

  if (isLoading) {
    return <div className="text-center py-12">Loading worlds...</div>
  }

  if (error) {
    return (
      <Card className="border-destructive">
        <CardContent className="pt-4">
          <p className="text-destructive">
            Error loading worlds: {(error as Error).message}
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>Kripke World Hierarchy</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-[400px] border rounded-lg">
            <ReactFlow
              nodes={nodesState}
              edges={edgesState}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              fitView
            >
              <Background />
              <Controls />
              <MiniMap />
            </ReactFlow>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>World Details</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {data?.worlds.map((world) => (
              <div
                key={world.id}
                className="p-3 border rounded-lg hover:bg-muted cursor-pointer"
              >
                <div className="font-semibold">{world.name}</div>
                <div className="text-sm text-muted-foreground">
                  Parent: {world.parent || "none"}
                </div>
                <div className="text-sm text-muted-foreground">
                  Children: {world.children.join(", ") || "none"}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
```

**Step 3: Add WorldsView to AppShell**

Update the `renderView` function in `AppShell.tsx`:

```tsx
import { WorldsView } from "@/views/WorldsView"

// In renderView():
case "worlds":
  return <WorldsView />
```

**Step 4: Test**

Visit http://localhost:5173, click Worlds view.
Expected: Interactive Kripke graph renders with 7 worlds

**Step 5: Commit**

```bash
git add dashboard/frontend/
git commit -m "feat(dashboard): add worlds view with interactive Kripke graph"
```

---

## Summary of Remaining Tasks

The plan continues with these phases (to be detailed in follow-up):

### Phase 3 (continued):
- Task 3.3: Enhanced Query Builder with Ontology Browser
- Task 3.4: Query Results with Derivation Trees
- Task 3.5: World Comparison Panel

### Phase 4: Validation Views
- Task 4.1: Sources View with Hebrew Text
- Task 4.2: Tests View with Execution
- Task 4.3: Test Failure Detail Panel

### Phase 5: Approval Workflow
- Task 5.1: Checklist View
- Task 5.2: Sign-off Tracking
- Task 5.3: Session Management

### Phase 6: Coverage & Polish
- Task 6.1: Coverage Dashboard
- Task 6.2: Siman Heatmap
- Task 6.3: Timeline Charts
- Task 6.4: Keyboard Shortcuts
- Task 6.5: Export Functionality

---

**Total estimated tasks:** ~25 tasks across 6 phases
**Estimated implementation time:** 3-4 sessions

---

*Plan created 2026-01-25*
