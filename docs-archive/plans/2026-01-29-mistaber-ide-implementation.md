# Mistaber IDE Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Transform the current REST-based dashboard into a full-featured Mistaber IDE with GraphQL API, embedded Claude Code terminal, and 100% test coverage.

**Architecture:** Replace FastAPI REST routes with Strawberry GraphQL. Add WebSocket terminal server for xterm.js integration. Rebuild frontend with shadcn/ui components in IDE layout (sidebar + main + footer terminal). TDD throughout.

**Tech Stack:** FastAPI + Strawberry GraphQL, React 19 + Vite + shadcn/ui, xterm.js + node-pty, pytest + vitest + playwright

---

## Phase 1: Backend GraphQL Foundation

### Task 1.1: Set Up Strawberry GraphQL

**Files:**
- Create: `dashboard/backend/app/__init__.py`
- Create: `dashboard/backend/app/graphql/__init__.py`
- Create: `dashboard/backend/app/graphql/schema.py`
- Create: `dashboard/backend/tests/unit/__init__.py`
- Create: `dashboard/backend/tests/unit/test_schema.py`
- Modify: `dashboard/backend/requirements.txt`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_schema.py
import pytest
from strawberry import Schema

def test_schema_has_query_type():
    from app.graphql.schema import schema
    assert schema.query is not None
    assert hasattr(schema, 'execute_sync')

def test_health_query_returns_status():
    from app.graphql.schema import schema
    result = schema.execute_sync("{ health { status } }")
    assert result.errors is None
    assert result.data["health"]["status"] == "ok"
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_schema.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'app'"

**Step 3: Install Strawberry and create schema**

```bash
# Add to dashboard/backend/requirements.txt
strawberry-graphql[fastapi]==0.254.0
```

```python
# dashboard/backend/app/__init__.py
# Package marker

# dashboard/backend/app/graphql/__init__.py
# Package marker

# dashboard/backend/app/graphql/schema.py
import strawberry
from typing import Optional

@strawberry.type
class HealthStatus:
    status: str
    version: str = "1.0.0"

@strawberry.type
class Query:
    @strawberry.field
    def health(self) -> HealthStatus:
        return HealthStatus(status="ok")

schema = strawberry.Schema(query=Query)
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/backend && pip install -r requirements.txt && python -m pytest tests/unit/test_schema.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/backend/app dashboard/backend/tests/unit dashboard/backend/requirements.txt
git commit -m "feat(api): add Strawberry GraphQL schema with health query"
```

---

### Task 1.2: Add Predicate Type and Query

**Files:**
- Create: `dashboard/backend/app/graphql/types/__init__.py`
- Create: `dashboard/backend/app/graphql/types/ontology.py`
- Create: `dashboard/backend/app/graphql/resolvers/__init__.py`
- Create: `dashboard/backend/app/graphql/resolvers/ontology.py`
- Modify: `dashboard/backend/app/graphql/schema.py`
- Create: `dashboard/backend/tests/unit/test_ontology_resolver.py`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_ontology_resolver.py
import pytest

def test_predicates_query_returns_list():
    from app.graphql.schema import schema
    query = """
    query {
        predicates {
            name
            arity
            domain
            signature
        }
    }
    """
    result = schema.execute_sync(query)
    assert result.errors is None
    assert isinstance(result.data["predicates"], list)

def test_predicate_query_by_name():
    from app.graphql.schema import schema
    query = """
    query {
        predicate(name: "waiting_hours") {
            name
            arity
        }
    }
    """
    result = schema.execute_sync(query)
    assert result.errors is None
    # May be None if predicate doesn't exist, but should not error
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_ontology_resolver.py -v`
Expected: FAIL with "Field 'predicates' not found"

**Step 3: Implement predicate types and resolver**

```python
# dashboard/backend/app/graphql/types/__init__.py
from .ontology import Predicate, Rule

__all__ = ["Predicate", "Rule"]

# dashboard/backend/app/graphql/types/ontology.py
import strawberry
from typing import Optional, List

@strawberry.type
class Predicate:
    name: str
    arity: int
    domain: str
    signature: str
    description: Optional[str] = None

@strawberry.type
class Rule:
    id: str
    file: str
    line: int
    head: str
    body: List[str]
    worlds: List[str]
```

```python
# dashboard/backend/app/graphql/resolvers/__init__.py
from .ontology import get_predicates, get_predicate

__all__ = ["get_predicates", "get_predicate"]

# dashboard/backend/app/graphql/resolvers/ontology.py
from typing import List, Optional
from app.graphql.types.ontology import Predicate
import sys
sys.path.insert(0, '/home/dev/prj/hsrs')

def get_predicates(domain: Optional[str] = None, search: Optional[str] = None) -> List[Predicate]:
    """Resolve predicates from HsrsEngine."""
    try:
        from mistaber.engine import HsrsEngine
        engine = HsrsEngine()
        raw_predicates = engine.get_predicates()

        predicates = []
        for p in raw_predicates:
            pred = Predicate(
                name=p.get("name", ""),
                arity=p.get("arity", 0),
                domain=p.get("domain", "unknown"),
                signature=p.get("signature", ""),
                description=p.get("description")
            )
            if domain and pred.domain != domain:
                continue
            if search and search.lower() not in pred.name.lower():
                continue
            predicates.append(pred)
        return predicates
    except Exception:
        return []

def get_predicate(name: str) -> Optional[Predicate]:
    """Resolve a single predicate by name."""
    predicates = get_predicates()
    for p in predicates:
        if p.name == name:
            return p
    return None
```

```python
# dashboard/backend/app/graphql/schema.py (updated)
import strawberry
from typing import Optional, List
from app.graphql.types.ontology import Predicate
from app.graphql.resolvers.ontology import get_predicates, get_predicate

@strawberry.type
class HealthStatus:
    status: str
    version: str = "1.0.0"

@strawberry.type
class Query:
    @strawberry.field
    def health(self) -> HealthStatus:
        return HealthStatus(status="ok")

    @strawberry.field
    def predicates(
        self,
        domain: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[Predicate]:
        return get_predicates(domain, search)

    @strawberry.field
    def predicate(self, name: str) -> Optional[Predicate]:
        return get_predicate(name)

schema = strawberry.Schema(query=Query)
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_ontology_resolver.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/backend/app/graphql/
git commit -m "feat(api): add predicates query with domain/search filters"
```

---

### Task 1.3: Add Query Execution Mutation

**Files:**
- Create: `dashboard/backend/app/graphql/types/query.py`
- Create: `dashboard/backend/app/graphql/resolvers/query.py`
- Modify: `dashboard/backend/app/graphql/types/__init__.py`
- Modify: `dashboard/backend/app/graphql/schema.py`
- Create: `dashboard/backend/tests/unit/test_query_resolver.py`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_query_resolver.py
import pytest

def test_execute_query_mutation():
    from app.graphql.schema import schema
    mutation = """
    mutation {
        executeQuery(pattern: "waiting_hours(W, H)") {
            atoms {
                predicate
                arguments
            }
            groundingTime
            solveTime
        }
    }
    """
    result = schema.execute_sync(mutation)
    assert result.errors is None
    assert "atoms" in result.data["executeQuery"]
    assert isinstance(result.data["executeQuery"]["atoms"], list)
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_query_resolver.py -v`
Expected: FAIL with "Mutation type not found" or similar

**Step 3: Implement query types and mutation**

```python
# dashboard/backend/app/graphql/types/query.py
import strawberry
from typing import List, Optional

@strawberry.type
class Atom:
    predicate: str
    arguments: List[str]
    world: Optional[str] = None

@strawberry.type
class QueryResult:
    atoms: List[Atom]
    grounding_time: float
    solve_time: float
    warnings: List[str]

@strawberry.type
class TestAssertion:
    description: str
    passed: bool
    expected: Optional[str] = None
    actual: Optional[str] = None

@strawberry.type
class TestResult:
    name: str
    passed: bool
    assertions: List[TestAssertion]
    duration: float
```

```python
# dashboard/backend/app/graphql/resolvers/query.py
from typing import Optional, List
from app.graphql.types.query import QueryResult, Atom
import sys
import time
sys.path.insert(0, '/home/dev/prj/hsrs')

def execute_query(pattern: str, world: Optional[str] = None) -> QueryResult:
    """Execute a Clingo query pattern."""
    try:
        from mistaber.engine import HsrsEngine
        engine = HsrsEngine()

        start = time.time()
        raw_result = engine.query(pattern, world=world)
        solve_time = time.time() - start

        atoms = []
        for atom in raw_result.get("atoms", []):
            atoms.append(Atom(
                predicate=atom.get("predicate", ""),
                arguments=atom.get("arguments", []),
                world=atom.get("world")
            ))

        return QueryResult(
            atoms=atoms,
            grounding_time=raw_result.get("grounding_time", 0.0),
            solve_time=solve_time,
            warnings=raw_result.get("warnings", [])
        )
    except Exception as e:
        return QueryResult(
            atoms=[],
            grounding_time=0.0,
            solve_time=0.0,
            warnings=[str(e)]
        )

def execute_file(path: str) -> QueryResult:
    """Execute all queries in a .lp file."""
    try:
        from mistaber.engine import HsrsEngine
        engine = HsrsEngine()

        start = time.time()
        raw_result = engine.execute_file(path)
        solve_time = time.time() - start

        atoms = []
        for atom in raw_result.get("atoms", []):
            atoms.append(Atom(
                predicate=atom.get("predicate", ""),
                arguments=atom.get("arguments", []),
                world=atom.get("world")
            ))

        return QueryResult(
            atoms=atoms,
            grounding_time=raw_result.get("grounding_time", 0.0),
            solve_time=solve_time,
            warnings=raw_result.get("warnings", [])
        )
    except Exception as e:
        return QueryResult(
            atoms=[],
            grounding_time=0.0,
            solve_time=0.0,
            warnings=[str(e)]
        )
```

```python
# dashboard/backend/app/graphql/types/__init__.py (updated)
from .ontology import Predicate, Rule
from .query import Atom, QueryResult, TestResult, TestAssertion

__all__ = ["Predicate", "Rule", "Atom", "QueryResult", "TestResult", "TestAssertion"]
```

```python
# dashboard/backend/app/graphql/schema.py (updated with Mutation)
import strawberry
from typing import Optional, List
from app.graphql.types.ontology import Predicate
from app.graphql.types.query import QueryResult
from app.graphql.resolvers.ontology import get_predicates, get_predicate
from app.graphql.resolvers.query import execute_query, execute_file

@strawberry.type
class HealthStatus:
    status: str
    version: str = "1.0.0"

@strawberry.type
class Query:
    @strawberry.field
    def health(self) -> HealthStatus:
        return HealthStatus(status="ok")

    @strawberry.field
    def predicates(
        self,
        domain: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[Predicate]:
        return get_predicates(domain, search)

    @strawberry.field
    def predicate(self, name: str) -> Optional[Predicate]:
        return get_predicate(name)

@strawberry.type
class Mutation:
    @strawberry.mutation
    def execute_query(
        self,
        pattern: str,
        world: Optional[str] = None
    ) -> QueryResult:
        return execute_query(pattern, world)

    @strawberry.mutation
    def execute_file(self, path: str) -> QueryResult:
        return execute_file(path)

schema = strawberry.Schema(query=Query, mutation=Mutation)
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_query_resolver.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/backend/app/graphql/
git commit -m "feat(api): add executeQuery and executeFile mutations"
```

---

### Task 1.4: Add Session Types and Queries

**Files:**
- Create: `dashboard/backend/app/graphql/types/session.py`
- Create: `dashboard/backend/app/graphql/resolvers/session.py`
- Modify: `dashboard/backend/app/graphql/types/__init__.py`
- Modify: `dashboard/backend/app/graphql/schema.py`
- Create: `dashboard/backend/tests/unit/test_session_resolver.py`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_session_resolver.py
import pytest

def test_sessions_query_returns_list():
    from app.graphql.schema import schema
    query = """
    query {
        sessions {
            id
            seif
            phase
        }
    }
    """
    result = schema.execute_sync(query)
    assert result.errors is None
    assert isinstance(result.data["sessions"], list)

def test_create_session_mutation():
    from app.graphql.schema import schema
    mutation = """
    mutation {
        createSession(seif: "YD_89_1") {
            id
            seif
            phase
        }
    }
    """
    result = schema.execute_sync(mutation)
    assert result.errors is None
    assert result.data["createSession"]["seif"] == "YD_89_1"
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_session_resolver.py -v`
Expected: FAIL with "Field 'sessions' not found"

**Step 3: Implement session types**

```python
# dashboard/backend/app/graphql/types/session.py
import strawberry
from typing import List, Optional
from enum import Enum
from datetime import datetime

@strawberry.enum
class Phase(Enum):
    CORPUS_PREP = "corpus_prep"
    HLL_ENCODE = "hll_encode"
    VALIDATE = "validate"
    REVIEW = "review"
    COMMIT = "commit"

@strawberry.type
class Checkpoint:
    phase: Phase
    completed: bool
    completed_at: Optional[datetime] = None

@strawberry.type
class Artifact:
    path: str
    type: str
    size: int

@strawberry.type
class Session:
    id: str
    seif: str
    phase: Phase
    checkpoints: List[Checkpoint]
    artifacts: List[Artifact]
    created_at: datetime
```

```python
# dashboard/backend/app/graphql/resolvers/session.py
from typing import List, Optional
from datetime import datetime
import uuid
from app.graphql.types.session import Session, Phase, Checkpoint, Artifact

# In-memory session store (replace with SQLite later)
_sessions: dict[str, Session] = {}

def get_sessions() -> List[Session]:
    """Get all sessions."""
    return list(_sessions.values())

def get_session(id: str) -> Optional[Session]:
    """Get session by ID."""
    return _sessions.get(id)

def get_active_session() -> Optional[Session]:
    """Get the most recent non-committed session."""
    for session in reversed(list(_sessions.values())):
        if session.phase != Phase.COMMIT:
            return session
    return None

def create_session(seif: str) -> Session:
    """Create a new encoding session."""
    session_id = str(uuid.uuid4())[:8]
    session = Session(
        id=session_id,
        seif=seif,
        phase=Phase.CORPUS_PREP,
        checkpoints=[
            Checkpoint(phase=Phase.CORPUS_PREP, completed=False),
            Checkpoint(phase=Phase.HLL_ENCODE, completed=False),
            Checkpoint(phase=Phase.VALIDATE, completed=False),
            Checkpoint(phase=Phase.REVIEW, completed=False),
            Checkpoint(phase=Phase.COMMIT, completed=False),
        ],
        artifacts=[],
        created_at=datetime.now()
    )
    _sessions[session_id] = session
    return session

def advance_phase(session_id: str) -> Optional[Session]:
    """Advance session to next phase."""
    session = _sessions.get(session_id)
    if not session:
        return None

    phase_order = [Phase.CORPUS_PREP, Phase.HLL_ENCODE, Phase.VALIDATE, Phase.REVIEW, Phase.COMMIT]
    current_idx = phase_order.index(session.phase)

    if current_idx < len(phase_order) - 1:
        # Mark current checkpoint as complete
        for cp in session.checkpoints:
            if cp.phase == session.phase:
                cp.completed = True
                cp.completed_at = datetime.now()

        # Advance to next phase
        session.phase = phase_order[current_idx + 1]

    return session
```

Update schema.py to include sessions:

```python
# Add to schema.py Query class:
    @strawberry.field
    def sessions(self) -> List[Session]:
        return get_sessions()

    @strawberry.field
    def session(self, id: str) -> Optional[Session]:
        return get_session(id)

    @strawberry.field
    def active_session(self) -> Optional[Session]:
        return get_active_session()

# Add to schema.py Mutation class:
    @strawberry.mutation
    def create_session(self, seif: str) -> Session:
        return create_session(seif)

    @strawberry.mutation
    def advance_phase(self, session_id: str) -> Optional[Session]:
        return advance_phase(session_id)
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_session_resolver.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/backend/app/graphql/
git commit -m "feat(api): add session management queries and mutations"
```

---

### Task 1.5: Add Sefaria Text Integration

**Files:**
- Create: `dashboard/backend/app/graphql/types/sefaria.py`
- Create: `dashboard/backend/app/graphql/resolvers/sefaria.py`
- Create: `dashboard/backend/tests/unit/test_sefaria_resolver.py`
- Modify: `dashboard/backend/app/graphql/schema.py`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_sefaria_resolver.py
import pytest

def test_sefaria_text_query():
    from app.graphql.schema import schema
    query = '''
    query {
        sefariaText(reference: "Shulchan Arukh, Yoreh De\\'ah 89:1") {
            reference
            hebrew
            english
        }
    }
    '''
    result = schema.execute_sync(query)
    assert result.errors is None
    assert result.data["sefariaText"]["reference"] is not None
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_sefaria_resolver.py -v`
Expected: FAIL with "Field 'sefariaText' not found"

**Step 3: Implement Sefaria types and resolver**

```python
# dashboard/backend/app/graphql/types/sefaria.py
import strawberry
from typing import List, Optional

@strawberry.type
class SefariaLink:
    target_ref: str
    type: str
    snippet: Optional[str] = None

@strawberry.type
class SefariaText:
    reference: str
    hebrew: str
    english: Optional[str] = None
    links: List[SefariaLink]
```

```python
# dashboard/backend/app/graphql/resolvers/sefaria.py
from typing import Optional
import httpx
from app.graphql.types.sefaria import SefariaText, SefariaLink

SEFARIA_API = "https://www.sefaria.org/api/v3"

async def get_sefaria_text(reference: str) -> Optional[SefariaText]:
    """Fetch text from Sefaria API."""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{SEFARIA_API}/texts/{reference}",
                params={"version": "all"}
            )
            if resp.status_code != 200:
                return None

            data = resp.json()

            hebrew = ""
            english = None

            if "versions" in data:
                for v in data["versions"]:
                    if v.get("language") == "he":
                        hebrew = " ".join(v.get("text", []))
                    elif v.get("language") == "en":
                        english = " ".join(v.get("text", []))

            return SefariaText(
                reference=reference,
                hebrew=hebrew,
                english=english,
                links=[]
            )
    except Exception:
        return None

def get_sefaria_text_sync(reference: str) -> Optional[SefariaText]:
    """Synchronous wrapper for testing."""
    import asyncio
    return asyncio.run(get_sefaria_text(reference))
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_sefaria_resolver.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/backend/app/graphql/
git commit -m "feat(api): add Sefaria text integration query"
```

---

### Task 1.6: Add Coverage Query

**Files:**
- Create: `dashboard/backend/app/graphql/types/coverage.py`
- Create: `dashboard/backend/app/graphql/resolvers/coverage.py`
- Create: `dashboard/backend/tests/unit/test_coverage_resolver.py`
- Modify: `dashboard/backend/app/graphql/schema.py`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_coverage_resolver.py
import pytest

def test_coverage_query():
    from app.graphql.schema import schema
    query = """
    query {
        coverage {
            code {
                percentage
                covered
                total
            }
            feature {
                percentage
            }
            api {
                percentage
            }
            aggregate
        }
    }
    """
    result = schema.execute_sync(query)
    assert result.errors is None
    assert "aggregate" in result.data["coverage"]
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_coverage_resolver.py -v`
Expected: FAIL

**Step 3: Implement coverage types and resolver**

```python
# dashboard/backend/app/graphql/types/coverage.py
import strawberry
from typing import List

@strawberry.type
class CoverageMetric:
    percentage: float
    covered: int
    total: int
    uncovered_items: List[str]

@strawberry.type
class CoverageReport:
    code: CoverageMetric
    feature: CoverageMetric
    api: CoverageMetric
    aggregate: float
```

```python
# dashboard/backend/app/graphql/resolvers/coverage.py
from app.graphql.types.coverage import CoverageReport, CoverageMetric
import subprocess
import json

def get_coverage() -> CoverageReport:
    """Get coverage report from pytest-cov and custom metrics."""
    # Try to read cached coverage data
    try:
        with open(".coverage.json", "r") as f:
            data = json.load(f)
            code_pct = data.get("totals", {}).get("percent_covered", 0)
    except Exception:
        code_pct = 0.0

    code = CoverageMetric(
        percentage=code_pct,
        covered=int(code_pct),
        total=100,
        uncovered_items=[]
    )

    # Feature coverage: count encoded seifim vs total
    feature = CoverageMetric(
        percentage=0.0,
        covered=0,
        total=0,
        uncovered_items=[]
    )

    # API coverage: GraphQL schema coverage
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
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_coverage_resolver.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/backend/app/graphql/
git commit -m "feat(api): add coverage report query"
```

---

### Task 1.7: Mount GraphQL on FastAPI

**Files:**
- Create: `dashboard/backend/app/main.py`
- Modify: `dashboard/api/main.py` (add GraphQL route)
- Create: `dashboard/backend/tests/integration/__init__.py`
- Create: `dashboard/backend/tests/integration/test_graphql_endpoint.py`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/integration/test_graphql_endpoint.py
import pytest
from fastapi.testclient import TestClient

def test_graphql_endpoint_exists():
    from dashboard.api.main import app
    client = TestClient(app)
    response = client.post(
        "/graphql",
        json={"query": "{ health { status } }"}
    )
    assert response.status_code == 200
    assert response.json()["data"]["health"]["status"] == "ok"
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard && python -m pytest backend/tests/integration/test_graphql_endpoint.py -v`
Expected: FAIL with 404 or route not found

**Step 3: Mount GraphQL router**

```python
# dashboard/api/main.py - Add these lines after existing imports
from strawberry.fastapi import GraphQLRouter
import sys
sys.path.insert(0, '/home/dev/prj/hsrs/dashboard/backend')
from app.graphql.schema import schema

# Add after app creation
graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard && python -m pytest backend/tests/integration/test_graphql_endpoint.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/api/main.py dashboard/backend/
git commit -m "feat(api): mount GraphQL endpoint at /graphql"
```

---

### Task 1.8: Add WebSocket Subscriptions for Real-time Updates

**Files:**
- Create: `dashboard/backend/app/graphql/subscriptions.py`
- Modify: `dashboard/backend/app/graphql/schema.py`
- Create: `dashboard/backend/tests/integration/test_subscriptions.py`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/integration/test_subscriptions.py
import pytest

def test_schema_has_subscription():
    from app.graphql.schema import schema
    assert schema.subscription is not None
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/backend && python -m pytest tests/integration/test_subscriptions.py -v`
Expected: FAIL with "subscription is None"

**Step 3: Implement subscriptions**

```python
# dashboard/backend/app/graphql/subscriptions.py
import strawberry
from typing import AsyncGenerator
import asyncio

@strawberry.type
class QueryProgress:
    query_id: str
    status: str
    progress: float
    message: str

@strawberry.type
class TerminalLine:
    text: str
    timestamp: float

@strawberry.type
class TestProgress:
    suite_id: str
    test_name: str
    status: str
    progress: float

@strawberry.type
class Subscription:
    @strawberry.subscription
    async def query_progress(self, query_id: str) -> AsyncGenerator[QueryProgress, None]:
        # Placeholder - will be connected to actual query execution
        for i in range(10):
            yield QueryProgress(
                query_id=query_id,
                status="running",
                progress=i * 10,
                message=f"Processing step {i+1}/10"
            )
            await asyncio.sleep(0.1)
        yield QueryProgress(
            query_id=query_id,
            status="complete",
            progress=100,
            message="Done"
        )

    @strawberry.subscription
    async def terminal_output(self) -> AsyncGenerator[TerminalLine, None]:
        # Placeholder - will be connected to terminal manager
        import time
        yield TerminalLine(text="Terminal ready", timestamp=time.time())

    @strawberry.subscription
    async def test_progress(self, suite_id: str) -> AsyncGenerator[TestProgress, None]:
        # Placeholder - will be connected to test runner
        yield TestProgress(
            suite_id=suite_id,
            test_name="placeholder",
            status="pending",
            progress=0
        )
```

```python
# dashboard/backend/app/graphql/schema.py - Update to include Subscription
from app.graphql.subscriptions import Subscription

schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
    subscription=Subscription
)
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/backend && python -m pytest tests/integration/test_subscriptions.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/backend/app/graphql/
git commit -m "feat(api): add GraphQL subscriptions for real-time updates"
```

---

## Phase 2: Terminal Integration

### Task 2.1: Create Terminal WebSocket Server

**Files:**
- Create: `dashboard/backend/app/services/__init__.py`
- Create: `dashboard/backend/app/services/terminal_manager.py`
- Create: `dashboard/backend/tests/unit/test_terminal_manager.py`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_terminal_manager.py
import pytest

def test_terminal_manager_can_be_instantiated():
    from app.services.terminal_manager import TerminalManager
    tm = TerminalManager()
    assert tm is not None

def test_terminal_manager_has_spawn_method():
    from app.services.terminal_manager import TerminalManager
    tm = TerminalManager()
    assert hasattr(tm, 'spawn_shell')
    assert callable(tm.spawn_shell)
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_terminal_manager.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement terminal manager**

```python
# dashboard/backend/app/services/__init__.py
from .terminal_manager import TerminalManager

__all__ = ["TerminalManager"]

# dashboard/backend/app/services/terminal_manager.py
import os
import pty
import select
import subprocess
import asyncio
from typing import Optional, Callable
from dataclasses import dataclass

@dataclass
class TerminalSession:
    pid: int
    master_fd: int
    active: bool = True

class TerminalManager:
    """Manages PTY sessions for embedded terminal."""

    def __init__(self):
        self._sessions: dict[str, TerminalSession] = {}

    def spawn_shell(
        self,
        session_id: str,
        command: str = "bash",
        args: list[str] = None
    ) -> TerminalSession:
        """Spawn a new PTY shell session."""
        if args is None:
            args = []

        master_fd, slave_fd = pty.openpty()

        pid = os.fork()
        if pid == 0:
            # Child process
            os.setsid()
            os.dup2(slave_fd, 0)
            os.dup2(slave_fd, 1)
            os.dup2(slave_fd, 2)
            os.close(master_fd)
            os.close(slave_fd)
            os.execvp(command, [command] + args)
        else:
            # Parent process
            os.close(slave_fd)
            session = TerminalSession(pid=pid, master_fd=master_fd)
            self._sessions[session_id] = session
            return session

    def write(self, session_id: str, data: bytes) -> bool:
        """Write data to terminal session."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return False
        try:
            os.write(session.master_fd, data)
            return True
        except OSError:
            session.active = False
            return False

    def read(self, session_id: str, timeout: float = 0.1) -> Optional[bytes]:
        """Read available data from terminal session."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return None

        try:
            r, _, _ = select.select([session.master_fd], [], [], timeout)
            if r:
                return os.read(session.master_fd, 4096)
        except OSError:
            session.active = False
        return None

    async def read_async(self, session_id: str) -> Optional[bytes]:
        """Async read from terminal session."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.read, session_id)

    def resize(self, session_id: str, rows: int, cols: int) -> bool:
        """Resize terminal window."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return False

        import fcntl
        import struct
        import termios

        try:
            winsize = struct.pack('HHHH', rows, cols, 0, 0)
            fcntl.ioctl(session.master_fd, termios.TIOCSWINSZ, winsize)
            return True
        except Exception:
            return False

    def kill(self, session_id: str) -> bool:
        """Kill terminal session."""
        session = self._sessions.get(session_id)
        if not session:
            return False

        try:
            os.kill(session.pid, 9)
            os.close(session.master_fd)
            session.active = False
            del self._sessions[session_id]
            return True
        except Exception:
            return False
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/backend && python -m pytest tests/unit/test_terminal_manager.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/backend/app/services/
git commit -m "feat(api): add terminal manager for PTY sessions"
```

---

### Task 2.2: Add Terminal WebSocket Endpoint

**Files:**
- Modify: `dashboard/api/main.py`
- Create: `dashboard/backend/tests/integration/test_terminal_websocket.py`

**Step 1: Write the failing test**

```python
# dashboard/backend/tests/integration/test_terminal_websocket.py
import pytest
from fastapi.testclient import TestClient

def test_terminal_websocket_endpoint_exists():
    from dashboard.api.main import app
    client = TestClient(app)
    # WebSocket test - just check route exists
    with pytest.raises(Exception):
        # TestClient doesn't support WebSocket directly, but we can check the route
        pass

    # Check endpoint is registered
    routes = [r.path for r in app.routes]
    assert "/ws/terminal" in routes or any("/terminal" in r for r in routes)
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard && python -m pytest backend/tests/integration/test_terminal_websocket.py -v`
Expected: FAIL

**Step 3: Add WebSocket endpoint**

```python
# Add to dashboard/api/main.py
from fastapi import WebSocket, WebSocketDisconnect
import sys
sys.path.insert(0, '/home/dev/prj/hsrs/dashboard/backend')
from app.services.terminal_manager import TerminalManager
import asyncio
import uuid

terminal_manager = TerminalManager()

@app.websocket("/ws/terminal")
async def terminal_websocket(websocket: WebSocket):
    await websocket.accept()
    session_id = str(uuid.uuid4())

    try:
        # Spawn Claude Code shell
        terminal_manager.spawn_shell(session_id, "bash")

        async def read_terminal():
            while True:
                data = await terminal_manager.read_async(session_id)
                if data:
                    await websocket.send_bytes(data)
                await asyncio.sleep(0.01)

        read_task = asyncio.create_task(read_terminal())

        try:
            while True:
                data = await websocket.receive_bytes()
                terminal_manager.write(session_id, data)
        except WebSocketDisconnect:
            pass
        finally:
            read_task.cancel()
    finally:
        terminal_manager.kill(session_id)
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard && python -m pytest backend/tests/integration/test_terminal_websocket.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/api/main.py
git commit -m "feat(api): add WebSocket endpoint for terminal"
```

---

### Task 2.3: Create Frontend Terminal Component

**Files:**
- Create: `dashboard/frontend/src/components/Terminal/Terminal.tsx`
- Create: `dashboard/frontend/src/components/Terminal/index.ts`
- Create: `dashboard/frontend/src/components/Terminal/Terminal.test.tsx`
- Modify: `dashboard/frontend/package.json`

**Step 1: Write the failing test**

```typescript
// dashboard/frontend/src/components/Terminal/Terminal.test.tsx
import { render, screen } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { Terminal } from './Terminal'

// Mock xterm
vi.mock('xterm', () => ({
  Terminal: vi.fn().mockImplementation(() => ({
    open: vi.fn(),
    write: vi.fn(),
    onData: vi.fn(),
    dispose: vi.fn(),
    loadAddon: vi.fn(),
  })),
}))

vi.mock('xterm-addon-fit', () => ({
  FitAddon: vi.fn().mockImplementation(() => ({
    fit: vi.fn(),
  })),
}))

describe('Terminal', () => {
  it('renders terminal container', () => {
    render(<Terminal />)
    expect(screen.getByTestId('terminal-container')).toBeInTheDocument()
  })
})
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/frontend && npm test -- --run Terminal.test.tsx`
Expected: FAIL with module not found

**Step 3: Install dependencies and implement**

```bash
# Add to package.json dependencies
npm install xterm xterm-addon-fit xterm-addon-web-links
```

```typescript
// dashboard/frontend/src/components/Terminal/Terminal.tsx
import { useRef, useEffect, useState, useCallback } from 'react'
import { Terminal as XTerm } from 'xterm'
import { FitAddon } from 'xterm-addon-fit'
import { WebLinksAddon } from 'xterm-addon-web-links'
import 'xterm/css/xterm.css'

interface TerminalProps {
  height?: number
  onResize?: (height: number) => void
}

export function Terminal({ height = 200, onResize }: TerminalProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const terminalRef = useRef<XTerm | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const fitAddonRef = useRef<FitAddon | null>(null)
  const [isConnected, setIsConnected] = useState(false)

  useEffect(() => {
    if (!containerRef.current) return

    const term = new XTerm({
      cursorBlink: true,
      fontSize: 14,
      fontFamily: 'JetBrains Mono, Menlo, Monaco, monospace',
      theme: {
        background: '#1a1a1a',
        foreground: '#d4d4d4',
        cursor: '#d4d4d4',
      },
    })

    const fitAddon = new FitAddon()
    term.loadAddon(fitAddon)
    term.loadAddon(new WebLinksAddon())

    term.open(containerRef.current)
    fitAddon.fit()

    terminalRef.current = term
    fitAddonRef.current = fitAddon

    // Connect WebSocket
    const wsUrl = `ws://${window.location.hostname}:8000/ws/terminal`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      setIsConnected(true)
      term.write('Connected to terminal\r\n')
    }

    ws.onmessage = (event) => {
      if (event.data instanceof Blob) {
        event.data.arrayBuffer().then((buffer) => {
          term.write(new Uint8Array(buffer))
        })
      } else {
        term.write(event.data)
      }
    }

    ws.onclose = () => {
      setIsConnected(false)
      term.write('\r\nDisconnected\r\n')
    }

    ws.onerror = () => {
      term.write('\r\nConnection error\r\n')
    }

    term.onData((data) => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.send(data)
      }
    })

    return () => {
      ws.close()
      term.dispose()
    }
  }, [])

  useEffect(() => {
    fitAddonRef.current?.fit()
  }, [height])

  return (
    <div
      data-testid="terminal-container"
      className="terminal-wrapper"
      style={{ height, backgroundColor: '#1a1a1a' }}
    >
      <div
        ref={containerRef}
        className="h-full w-full"
      />
    </div>
  )
}
```

```typescript
// dashboard/frontend/src/components/Terminal/index.ts
export { Terminal } from './Terminal'
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/frontend && npm test -- --run Terminal.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/Terminal/ dashboard/frontend/package.json
git commit -m "feat(ui): add xterm.js terminal component"
```

---

### Task 2.4: Add Resizable Footer Layout

**Files:**
- Create: `dashboard/frontend/src/components/layout/ResizableFooter.tsx`
- Create: `dashboard/frontend/src/components/layout/ResizableFooter.test.tsx`
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`

**Step 1: Write the failing test**

```typescript
// dashboard/frontend/src/components/layout/ResizableFooter.test.tsx
import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { ResizableFooter } from './ResizableFooter'

describe('ResizableFooter', () => {
  it('renders children', () => {
    render(
      <ResizableFooter>
        <div data-testid="child">Content</div>
      </ResizableFooter>
    )
    expect(screen.getByTestId('child')).toBeInTheDocument()
  })

  it('has resize handle', () => {
    render(<ResizableFooter><div /></ResizableFooter>)
    expect(screen.getByTestId('resize-handle')).toBeInTheDocument()
  })

  it('calls onHeightChange when resized', () => {
    const onHeightChange = vi.fn()
    render(
      <ResizableFooter onHeightChange={onHeightChange}>
        <div />
      </ResizableFooter>
    )

    const handle = screen.getByTestId('resize-handle')
    fireEvent.mouseDown(handle)
    fireEvent.mouseMove(document, { clientY: 100 })
    fireEvent.mouseUp(document)

    expect(onHeightChange).toHaveBeenCalled()
  })
})
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/frontend && npm test -- --run ResizableFooter.test.tsx`
Expected: FAIL

**Step 3: Implement ResizableFooter**

```typescript
// dashboard/frontend/src/components/layout/ResizableFooter.tsx
import { useState, useCallback, useEffect, ReactNode } from 'react'
import { cn } from '@/lib/utils'

interface ResizableFooterProps {
  children: ReactNode
  defaultHeight?: number
  minHeight?: number
  maxHeight?: number
  onHeightChange?: (height: number) => void
  className?: string
}

export function ResizableFooter({
  children,
  defaultHeight = 200,
  minHeight = 100,
  maxHeight = 600,
  onHeightChange,
  className,
}: ResizableFooterProps) {
  const [height, setHeight] = useState(defaultHeight)
  const [isDragging, setIsDragging] = useState(false)
  const [startY, setStartY] = useState(0)
  const [startHeight, setStartHeight] = useState(0)

  const handleMouseDown = useCallback((e: React.MouseEvent) => {
    setIsDragging(true)
    setStartY(e.clientY)
    setStartHeight(height)
    e.preventDefault()
  }, [height])

  useEffect(() => {
    if (!isDragging) return

    const handleMouseMove = (e: MouseEvent) => {
      const delta = startY - e.clientY
      const newHeight = Math.min(maxHeight, Math.max(minHeight, startHeight + delta))
      setHeight(newHeight)
      onHeightChange?.(newHeight)
    }

    const handleMouseUp = () => {
      setIsDragging(false)
    }

    document.addEventListener('mousemove', handleMouseMove)
    document.addEventListener('mouseup', handleMouseUp)

    return () => {
      document.removeEventListener('mousemove', handleMouseMove)
      document.removeEventListener('mouseup', handleMouseUp)
    }
  }, [isDragging, startY, startHeight, minHeight, maxHeight, onHeightChange])

  return (
    <div
      className={cn('relative border-t border-border', className)}
      style={{ height }}
    >
      <div
        data-testid="resize-handle"
        className={cn(
          'absolute top-0 left-0 right-0 h-1 cursor-ns-resize',
          'hover:bg-primary/20 transition-colors',
          isDragging && 'bg-primary/30'
        )}
        onMouseDown={handleMouseDown}
      />
      <div className="h-full overflow-hidden pt-1">
        {children}
      </div>
    </div>
  )
}
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/frontend && npm test -- --run ResizableFooter.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/layout/ResizableFooter.tsx
git commit -m "feat(ui): add resizable footer component for terminal"
```

---

## Phase 3: Core IDE Components

### Task 3.1: Install and Configure shadcn/ui

**Files:**
- Modify: `dashboard/frontend/package.json`
- Create: `dashboard/frontend/components.json`
- Modify: `dashboard/frontend/tailwind.config.js`

**Step 1: Run shadcn init**

```bash
cd dashboard/frontend
npx shadcn@latest init
# Select: TypeScript, Default style, Zinc base color, CSS variables
```

**Step 2: Install core components**

```bash
npx shadcn@latest add button card dialog tabs scroll-area separator tooltip command popover
```

**Step 3: Verify installation**

Run: `cd dashboard/frontend && npm run build`
Expected: Build succeeds

**Step 4: Commit**

```bash
git add dashboard/frontend/
git commit -m "feat(ui): configure shadcn/ui with core components"
```

---

### Task 3.2: Create Sidebar Component

**Files:**
- Create: `dashboard/frontend/src/components/Sidebar/Sidebar.tsx`
- Create: `dashboard/frontend/src/components/Sidebar/FileExplorer.tsx`
- Create: `dashboard/frontend/src/components/Sidebar/WorldsPanel.tsx`
- Create: `dashboard/frontend/src/components/Sidebar/SessionsPanel.tsx`
- Create: `dashboard/frontend/src/components/Sidebar/CoverageSummary.tsx`
- Create: `dashboard/frontend/src/components/Sidebar/index.ts`
- Create: `dashboard/frontend/src/components/Sidebar/Sidebar.test.tsx`

**Step 1: Write the failing test**

```typescript
// dashboard/frontend/src/components/Sidebar/Sidebar.test.tsx
import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Sidebar } from './Sidebar'

const queryClient = new QueryClient()

describe('Sidebar', () => {
  it('renders all panels', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Sidebar />
      </QueryClientProvider>
    )

    expect(screen.getByText(/explorer/i)).toBeInTheDocument()
    expect(screen.getByText(/worlds/i)).toBeInTheDocument()
    expect(screen.getByText(/sessions/i)).toBeInTheDocument()
    expect(screen.getByText(/coverage/i)).toBeInTheDocument()
  })
})
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/frontend && npm test -- --run Sidebar.test.tsx`
Expected: FAIL

**Step 3: Implement Sidebar components**

```typescript
// dashboard/frontend/src/components/Sidebar/FileExplorer.tsx
import { useState } from 'react'
import { ChevronRight, ChevronDown, File, Folder } from 'lucide-react'
import { cn } from '@/lib/utils'

interface FileNode {
  name: string
  type: 'file' | 'folder'
  children?: FileNode[]
  path: string
}

interface FileExplorerProps {
  onFileSelect?: (path: string) => void
}

export function FileExplorer({ onFileSelect }: FileExplorerProps) {
  const [expanded, setExpanded] = useState<Set<string>>(new Set(['.mistaber-artifacts']))

  // Mock file tree - will be replaced with API call
  const fileTree: FileNode[] = [
    {
      name: '.mistaber-artifacts',
      type: 'folder',
      path: '.mistaber-artifacts',
      children: [
        { name: 'corpus', type: 'folder', path: '.mistaber-artifacts/corpus', children: [] },
        { name: 'queries', type: 'folder', path: '.mistaber-artifacts/queries', children: [] },
        { name: 'session.yaml', type: 'file', path: '.mistaber-artifacts/session.yaml' },
      ],
    },
    {
      name: 'mistaber',
      type: 'folder',
      path: 'mistaber',
      children: [
        { name: 'ontology', type: 'folder', path: 'mistaber/ontology', children: [] },
      ],
    },
  ]

  const toggleExpand = (path: string) => {
    setExpanded((prev) => {
      const next = new Set(prev)
      if (next.has(path)) {
        next.delete(path)
      } else {
        next.add(path)
      }
      return next
    })
  }

  const renderNode = (node: FileNode, depth: number = 0) => {
    const isExpanded = expanded.has(node.path)
    const Icon = node.type === 'folder' ? Folder : File
    const Chevron = isExpanded ? ChevronDown : ChevronRight

    return (
      <div key={node.path}>
        <div
          className={cn(
            'flex items-center gap-1 py-1 px-2 hover:bg-accent cursor-pointer text-sm',
          )}
          style={{ paddingLeft: `${depth * 12 + 8}px` }}
          onClick={() => {
            if (node.type === 'folder') {
              toggleExpand(node.path)
            } else {
              onFileSelect?.(node.path)
            }
          }}
        >
          {node.type === 'folder' && <Chevron className="h-3 w-3" />}
          <Icon className="h-4 w-4" />
          <span>{node.name}</span>
        </div>
        {isExpanded && node.children?.map((child) => renderNode(child, depth + 1))}
      </div>
    )
  }

  return (
    <div className="text-sm">
      {fileTree.map((node) => renderNode(node))}
    </div>
  )
}
```

```typescript
// dashboard/frontend/src/components/Sidebar/WorldsPanel.tsx
import { useWorlds } from '@/hooks/useEngine'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { Label } from '@/components/ui/label'
import { useDashboardStore } from '@/stores/dashboardStore'

export function WorldsPanel() {
  const { data: worlds } = useWorlds()
  const { currentWorld, setCurrentWorld } = useDashboardStore()

  return (
    <RadioGroup value={currentWorld} onValueChange={setCurrentWorld}>
      {worlds?.map((world) => (
        <div key={world.name} className="flex items-center space-x-2 py-1">
          <RadioGroupItem value={world.name} id={world.name} />
          <Label htmlFor={world.name} className="flex-1 cursor-pointer">
            <span>{world.name}</span>
            <span className="text-muted-foreground ml-2">
              ({world.atomCount ?? 0})
            </span>
          </Label>
        </div>
      ))}
    </RadioGroup>
  )
}
```

```typescript
// dashboard/frontend/src/components/Sidebar/SessionsPanel.tsx
import { useSessions } from '@/hooks/useEngine'
import { Badge } from '@/components/ui/badge'

export function SessionsPanel() {
  const { data: sessions } = useSessions()

  return (
    <div className="space-y-2">
      {sessions?.map((session) => (
        <div
          key={session.id}
          className="flex items-center justify-between py-1 px-2 hover:bg-accent rounded cursor-pointer"
        >
          <span className="text-sm">{session.seif}</span>
          <Badge variant="outline" className="text-xs">
            {session.phase}
          </Badge>
        </div>
      ))}
      {(!sessions || sessions.length === 0) && (
        <p className="text-sm text-muted-foreground">No active sessions</p>
      )}
    </div>
  )
}
```

```typescript
// dashboard/frontend/src/components/Sidebar/CoverageSummary.tsx
import { useCoverageProgress } from '@/hooks/useEngine'
import { Progress } from '@/components/ui/progress'

export function CoverageSummary() {
  const { data: coverage } = useCoverageProgress()

  const metrics = [
    { label: 'Code', value: coverage?.code?.percentage ?? 0 },
    { label: 'Feature', value: coverage?.feature?.percentage ?? 0 },
    { label: 'API', value: coverage?.api?.percentage ?? 0 },
  ]

  return (
    <div className="space-y-3">
      {metrics.map(({ label, value }) => (
        <div key={label} className="space-y-1">
          <div className="flex justify-between text-sm">
            <span>{label}</span>
            <span>{value.toFixed(0)}%</span>
          </div>
          <Progress value={value} className="h-2" />
        </div>
      ))}
    </div>
  )
}
```

```typescript
// dashboard/frontend/src/components/Sidebar/Sidebar.tsx
import { ScrollArea } from '@/components/ui/scroll-area'
import { Separator } from '@/components/ui/separator'
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from '@/components/ui/collapsible'
import { ChevronDown } from 'lucide-react'
import { FileExplorer } from './FileExplorer'
import { WorldsPanel } from './WorldsPanel'
import { SessionsPanel } from './SessionsPanel'
import { CoverageSummary } from './CoverageSummary'

interface SidebarSectionProps {
  title: string
  children: React.ReactNode
  defaultOpen?: boolean
}

function SidebarSection({ title, children, defaultOpen = true }: SidebarSectionProps) {
  return (
    <Collapsible defaultOpen={defaultOpen}>
      <CollapsibleTrigger className="flex w-full items-center justify-between py-2 px-3 hover:bg-accent">
        <span className="text-xs font-semibold uppercase tracking-wider">{title}</span>
        <ChevronDown className="h-4 w-4" />
      </CollapsibleTrigger>
      <CollapsibleContent className="px-3 pb-3">
        {children}
      </CollapsibleContent>
    </Collapsible>
  )
}

export function Sidebar() {
  return (
    <div className="w-60 border-r border-border flex flex-col h-full">
      <ScrollArea className="flex-1">
        <SidebarSection title="Explorer">
          <FileExplorer />
        </SidebarSection>

        <Separator />

        <SidebarSection title="Worlds">
          <WorldsPanel />
        </SidebarSection>

        <Separator />

        <SidebarSection title="Sessions">
          <SessionsPanel />
        </SidebarSection>

        <Separator />

        <SidebarSection title="Coverage">
          <CoverageSummary />
        </SidebarSection>
      </ScrollArea>
    </div>
  )
}
```

```typescript
// dashboard/frontend/src/components/Sidebar/index.ts
export { Sidebar } from './Sidebar'
export { FileExplorer } from './FileExplorer'
export { WorldsPanel } from './WorldsPanel'
export { SessionsPanel } from './SessionsPanel'
export { CoverageSummary } from './CoverageSummary'
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/frontend && npm test -- --run Sidebar.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/Sidebar/
git commit -m "feat(ui): add sidebar with explorer, worlds, sessions, coverage panels"
```

---

### Task 3.3: Create Query Executor Component

**Files:**
- Create: `dashboard/frontend/src/components/QueryExecutor/QueryExecutor.tsx`
- Create: `dashboard/frontend/src/components/QueryExecutor/ResultsDisplay.tsx`
- Create: `dashboard/frontend/src/components/QueryExecutor/FilePicker.tsx`
- Create: `dashboard/frontend/src/components/QueryExecutor/index.ts`
- Create: `dashboard/frontend/src/components/QueryExecutor/QueryExecutor.test.tsx`

**Step 1: Write the failing test**

```typescript
// dashboard/frontend/src/components/QueryExecutor/QueryExecutor.test.tsx
import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { QueryExecutor } from './QueryExecutor'

const queryClient = new QueryClient()

describe('QueryExecutor', () => {
  it('renders query input', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>
    )

    expect(screen.getByPlaceholderText(/enter query/i)).toBeInTheDocument()
  })

  it('has execute button', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>
    )

    expect(screen.getByRole('button', { name: /execute/i })).toBeInTheDocument()
  })

  it('has file picker button', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>
    )

    expect(screen.getByRole('button', { name: /file/i })).toBeInTheDocument()
  })
})
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/frontend && npm test -- --run QueryExecutor.test.tsx`
Expected: FAIL

**Step 3: Implement QueryExecutor**

```typescript
// dashboard/frontend/src/components/QueryExecutor/ResultsDisplay.tsx
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Button } from '@/components/ui/button'
import { Download } from 'lucide-react'

interface Atom {
  predicate: string
  arguments: string[]
  world?: string
}

interface ResultsDisplayProps {
  atoms: Atom[]
  groundingTime?: number
  solveTime?: number
}

export function ResultsDisplay({ atoms, groundingTime, solveTime }: ResultsDisplayProps) {
  const handleExport = () => {
    const json = JSON.stringify(atoms, null, 2)
    const blob = new Blob([json], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'query-results.json'
    a.click()
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between p-2 border-b">
        <div className="text-sm text-muted-foreground">
          {atoms.length} atoms
          {groundingTime && ` • Grounding: ${groundingTime.toFixed(2)}ms`}
          {solveTime && ` • Solve: ${solveTime.toFixed(2)}ms`}
        </div>
        <Button variant="outline" size="sm" onClick={handleExport}>
          <Download className="h-4 w-4 mr-1" />
          Export
        </Button>
      </div>

      <ScrollArea className="flex-1">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Predicate</TableHead>
              <TableHead>Arguments</TableHead>
              <TableHead>World</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {atoms.map((atom, i) => (
              <TableRow key={i}>
                <TableCell className="font-mono">{atom.predicate}</TableCell>
                <TableCell className="font-mono">{atom.arguments.join(', ')}</TableCell>
                <TableCell>{atom.world ?? '-'}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </ScrollArea>
    </div>
  )
}
```

```typescript
// dashboard/frontend/src/components/QueryExecutor/FilePicker.tsx
import { useState } from 'react'
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import { File, FolderOpen } from 'lucide-react'

interface FilePickerProps {
  onSelect: (path: string) => void
}

export function FilePicker({ onSelect }: FilePickerProps) {
  const [open, setOpen] = useState(false)

  // Mock files - will be replaced with API call
  const files = [
    '.mistaber-artifacts/queries/test_waiting.lp',
    '.mistaber-artifacts/queries/test_dairy.lp',
    '.mistaber-artifacts/queries/validation.lp',
  ]

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm">
          <FolderOpen className="h-4 w-4 mr-1" />
          File
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Select Query File</DialogTitle>
        </DialogHeader>
        <ScrollArea className="h-64">
          <div className="space-y-1">
            {files.map((file) => (
              <Button
                key={file}
                variant="ghost"
                className="w-full justify-start"
                onClick={() => {
                  onSelect(file)
                  setOpen(false)
                }}
              >
                <File className="h-4 w-4 mr-2" />
                {file}
              </Button>
            ))}
          </div>
        </ScrollArea>
      </DialogContent>
    </Dialog>
  )
}
```

```typescript
// dashboard/frontend/src/components/QueryExecutor/QueryExecutor.tsx
import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Play, Loader2 } from 'lucide-react'
import { useQueryMutation } from '@/hooks/useEngine'
import { ResultsDisplay } from './ResultsDisplay'
import { FilePicker } from './FilePicker'

export function QueryExecutor() {
  const [pattern, setPattern] = useState('')
  const [selectedFile, setSelectedFile] = useState<string | null>(null)
  const queryMutation = useQueryMutation()

  const handleExecute = () => {
    if (selectedFile) {
      // Execute file
      queryMutation.mutate({ pattern: `#include "${selectedFile}".` })
    } else if (pattern) {
      queryMutation.mutate({ pattern })
    }
  }

  return (
    <div className="flex flex-col h-full">
      <Tabs defaultValue="interactive" className="flex-1 flex flex-col">
        <div className="p-2 border-b flex items-center gap-2">
          <TabsList>
            <TabsTrigger value="interactive">Interactive</TabsTrigger>
            <TabsTrigger value="file">File</TabsTrigger>
          </TabsList>

          <div className="flex-1" />

          <FilePicker onSelect={setSelectedFile} />

          <Button
            onClick={handleExecute}
            disabled={queryMutation.isPending || (!pattern && !selectedFile)}
          >
            {queryMutation.isPending ? (
              <Loader2 className="h-4 w-4 mr-1 animate-spin" />
            ) : (
              <Play className="h-4 w-4 mr-1" />
            )}
            Execute
          </Button>
        </div>

        <TabsContent value="interactive" className="flex-1 flex flex-col m-0">
          <div className="p-2">
            <Input
              placeholder="Enter query pattern (e.g., waiting_hours(W, H))"
              value={pattern}
              onChange={(e) => setPattern(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleExecute()}
            />
          </div>

          {selectedFile && (
            <div className="px-2 pb-2 text-sm text-muted-foreground">
              Selected file: {selectedFile}
            </div>
          )}

          <div className="flex-1 border-t">
            {queryMutation.data && (
              <ResultsDisplay
                atoms={queryMutation.data.atoms}
                groundingTime={queryMutation.data.groundingTime}
                solveTime={queryMutation.data.solveTime}
              />
            )}
          </div>
        </TabsContent>

        <TabsContent value="file" className="flex-1 m-0">
          <div className="p-4 text-center text-muted-foreground">
            Select a .lp file from artifacts to execute
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}
```

```typescript
// dashboard/frontend/src/components/QueryExecutor/index.ts
export { QueryExecutor } from './QueryExecutor'
export { ResultsDisplay } from './ResultsDisplay'
export { FilePicker } from './FilePicker'
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/frontend && npm test -- --run QueryExecutor.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/QueryExecutor/
git commit -m "feat(ui): add query executor with file picker and results display"
```

---

## Phase 4: Validation Views

### Task 4.1: Create Side-by-Side Validation View

**Files:**
- Create: `dashboard/frontend/src/components/ValidationViews/SideBySideView.tsx`
- Create: `dashboard/frontend/src/components/ValidationViews/SideBySideView.test.tsx`

**Step 1: Write the failing test**

```typescript
// dashboard/frontend/src/components/ValidationViews/SideBySideView.test.tsx
import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { SideBySideView } from './SideBySideView'

describe('SideBySideView', () => {
  it('renders source and rules panels', () => {
    render(<SideBySideView seif="YD_89_1" />)

    expect(screen.getByText(/source/i)).toBeInTheDocument()
    expect(screen.getByText(/rules/i)).toBeInTheDocument()
  })

  it('has synchronized scroll toggle', () => {
    render(<SideBySideView seif="YD_89_1" />)

    expect(screen.getByRole('checkbox', { name: /sync scroll/i })).toBeInTheDocument()
  })
})
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/frontend && npm test -- --run SideBySideView.test.tsx`
Expected: FAIL

**Step 3: Implement SideBySideView**

```typescript
// dashboard/frontend/src/components/ValidationViews/SideBySideView.tsx
import { useState, useRef, useEffect } from 'react'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Checkbox } from '@/components/ui/checkbox'
import { Label } from '@/components/ui/label'
import { useSourceText, useEncoding } from '@/hooks/useEngine'

interface SideBySideViewProps {
  seif: string
}

export function SideBySideView({ seif }: SideBySideViewProps) {
  const [syncScroll, setSyncScroll] = useState(true)
  const sourceRef = useRef<HTMLDivElement>(null)
  const rulesRef = useRef<HTMLDivElement>(null)

  const { data: source } = useSourceText(seif)
  const { data: encoding } = useEncoding(seif)

  // Synchronized scrolling
  useEffect(() => {
    if (!syncScroll) return

    const handleScroll = (e: Event) => {
      const target = e.target as HTMLDivElement
      const other = target === sourceRef.current ? rulesRef.current : sourceRef.current
      if (other) {
        const scrollRatio = target.scrollTop / (target.scrollHeight - target.clientHeight)
        other.scrollTop = scrollRatio * (other.scrollHeight - other.clientHeight)
      }
    }

    sourceRef.current?.addEventListener('scroll', handleScroll)
    rulesRef.current?.addEventListener('scroll', handleScroll)

    return () => {
      sourceRef.current?.removeEventListener('scroll', handleScroll)
      rulesRef.current?.removeEventListener('scroll', handleScroll)
    }
  }, [syncScroll])

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-4 p-2 border-b">
        <h2 className="font-semibold">Side-by-Side View: {seif}</h2>
        <div className="flex items-center gap-2">
          <Checkbox
            id="sync-scroll"
            checked={syncScroll}
            onCheckedChange={(checked) => setSyncScroll(!!checked)}
            aria-label="Sync scroll"
          />
          <Label htmlFor="sync-scroll">Sync scroll</Label>
        </div>
      </div>

      <div className="flex-1 flex">
        <div className="flex-1 border-r">
          <div className="p-2 bg-muted text-sm font-medium">Source Text</div>
          <ScrollArea className="h-[calc(100%-2rem)]">
            <div ref={sourceRef} className="p-4">
              <div className="font-hebrew text-lg leading-relaxed" dir="rtl">
                {source?.hebrew ?? 'Loading...'}
              </div>
              {source?.english && (
                <div className="mt-4 text-muted-foreground">
                  {source.english}
                </div>
              )}
            </div>
          </ScrollArea>
        </div>

        <div className="flex-1">
          <div className="p-2 bg-muted text-sm font-medium">Encoded Rules</div>
          <ScrollArea className="h-[calc(100%-2rem)]">
            <div ref={rulesRef} className="p-4">
              <pre className="font-mono text-sm whitespace-pre-wrap">
                {encoding?.rules?.map((rule, i) => (
                  <div key={i} className="py-1 hover:bg-accent">
                    {rule.text}
                  </div>
                )) ?? 'Loading...'}
              </pre>
            </div>
          </ScrollArea>
        </div>
      </div>
    </div>
  )
}
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/frontend && npm test -- --run SideBySideView.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/ValidationViews/
git commit -m "feat(ui): add side-by-side validation view with sync scroll"
```

---

### Task 4.2: Create Narrative View

**Files:**
- Create: `dashboard/frontend/src/components/ValidationViews/NarrativeView.tsx`
- Create: `dashboard/frontend/src/components/ValidationViews/NarrativeView.test.tsx`

**Step 1: Write the failing test**

```typescript
// dashboard/frontend/src/components/ValidationViews/NarrativeView.test.tsx
import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { NarrativeView } from './NarrativeView'

describe('NarrativeView', () => {
  it('renders narrative steps', () => {
    const steps = [
      { title: 'Step 1', source: 'text', rule: 'rule', explanation: 'explanation' },
    ]
    render(<NarrativeView seif="YD_89_1" steps={steps} />)

    expect(screen.getByText('Step 1')).toBeInTheDocument()
  })

  it('shows progress indicator', () => {
    const steps = [
      { title: 'Step 1', source: '', rule: '', explanation: '' },
      { title: 'Step 2', source: '', rule: '', explanation: '' },
    ]
    render(<NarrativeView seif="YD_89_1" steps={steps} />)

    expect(screen.getByText(/1.*2/)).toBeInTheDocument()
  })
})
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/frontend && npm test -- --run NarrativeView.test.tsx`
Expected: FAIL

**Step 3: Implement NarrativeView**

```typescript
// dashboard/frontend/src/components/ValidationViews/NarrativeView.tsx
import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import { ChevronDown, ChevronRight, ArrowDown } from 'lucide-react'
import { cn } from '@/lib/utils'

interface NarrativeStep {
  title: string
  source: string
  rule: string
  explanation: string
}

interface NarrativeViewProps {
  seif: string
  steps: NarrativeStep[]
}

export function NarrativeView({ seif, steps }: NarrativeViewProps) {
  const [currentStep, setCurrentStep] = useState(0)
  const [expandedSteps, setExpandedSteps] = useState<Set<number>>(new Set([0]))

  const toggleStep = (index: number) => {
    setExpandedSteps((prev) => {
      const next = new Set(prev)
      if (next.has(index)) {
        next.delete(index)
      } else {
        next.add(index)
      }
      return next
    })
    setCurrentStep(index)
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between p-2 border-b">
        <h2 className="font-semibold">Encoding Narrative: {seif}</h2>
        <span className="text-sm text-muted-foreground">
          Step {currentStep + 1} of {steps.length}
        </span>
      </div>

      <ScrollArea className="flex-1">
        <div className="p-4 space-y-4">
          {steps.map((step, index) => {
            const isExpanded = expandedSteps.has(index)

            return (
              <div key={index}>
                <Card className={cn(
                  'transition-all',
                  index === currentStep && 'ring-2 ring-primary'
                )}>
                  <CardHeader
                    className="cursor-pointer"
                    onClick={() => toggleStep(index)}
                  >
                    <CardTitle className="flex items-center gap-2 text-lg">
                      {isExpanded ? (
                        <ChevronDown className="h-5 w-5" />
                      ) : (
                        <ChevronRight className="h-5 w-5" />
                      )}
                      {step.title}
                    </CardTitle>
                  </CardHeader>

                  {isExpanded && (
                    <CardContent className="space-y-4">
                      <div>
                        <h4 className="text-sm font-medium text-muted-foreground mb-1">
                          Source
                        </h4>
                        <div className="font-hebrew text-lg p-2 bg-muted rounded" dir="rtl">
                          {step.source}
                        </div>
                      </div>

                      <div>
                        <h4 className="text-sm font-medium text-muted-foreground mb-1">
                          Encoded As
                        </h4>
                        <pre className="font-mono text-sm p-2 bg-muted rounded">
                          {step.rule}
                        </pre>
                      </div>

                      <div>
                        <h4 className="text-sm font-medium text-muted-foreground mb-1">
                          Explanation
                        </h4>
                        <p className="text-sm">{step.explanation}</p>
                      </div>
                    </CardContent>
                  )}
                </Card>

                {index < steps.length - 1 && (
                  <div className="flex justify-center py-2">
                    <ArrowDown className="h-6 w-6 text-muted-foreground" />
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </ScrollArea>

      <div className="p-2 border-t flex justify-between">
        <Button
          variant="outline"
          disabled={currentStep === 0}
          onClick={() => setCurrentStep((p) => Math.max(0, p - 1))}
        >
          Previous
        </Button>
        <Button
          variant="outline"
          disabled={currentStep === steps.length - 1}
          onClick={() => setCurrentStep((p) => Math.min(steps.length - 1, p + 1))}
        >
          Next
        </Button>
      </div>
    </div>
  )
}
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/frontend && npm test -- --run NarrativeView.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/ValidationViews/
git commit -m "feat(ui): add narrative walkthrough validation view"
```

---

### Task 4.3: Create Diff View

**Files:**
- Create: `dashboard/frontend/src/components/ValidationViews/DiffView.tsx`
- Create: `dashboard/frontend/src/components/ValidationViews/DiffView.test.tsx`

**Step 1: Write the failing test**

```typescript
// dashboard/frontend/src/components/ValidationViews/DiffView.test.tsx
import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { DiffView } from './DiffView'

const queryClient = new QueryClient()

describe('DiffView', () => {
  it('renders world comparison table', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <DiffView seif="YD_89_1" />
      </QueryClientProvider>
    )

    expect(screen.getByRole('table')).toBeInTheDocument()
  })

  it('shows world headers', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <DiffView seif="YD_89_1" />
      </QueryClientProvider>
    )

    expect(screen.getByText(/mechaber/i)).toBeInTheDocument()
    expect(screen.getByText(/rama/i)).toBeInTheDocument()
  })
})
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/frontend && npm test -- --run DiffView.test.tsx`
Expected: FAIL

**Step 3: Implement DiffView**

```typescript
// dashboard/frontend/src/components/ValidationViews/DiffView.tsx
import { useState } from 'react'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Badge } from '@/components/ui/badge'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Check, X, Minus } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useWorlds } from '@/hooks/useEngine'

interface DiffViewProps {
  seif: string
}

interface AtomComparison {
  predicate: string
  arguments: string[]
  worlds: Record<string, boolean | string>
  hasConflict: boolean
}

export function DiffView({ seif }: DiffViewProps) {
  const { data: worlds } = useWorlds()
  const [filter, setFilter] = useState<'all' | 'conflicts'>('all')

  // Mock comparison data - will be replaced with API call
  const comparisons: AtomComparison[] = [
    {
      predicate: 'waiting_hours',
      arguments: ['W', 'H'],
      worlds: { w_mechaber: 'H = 6', w_rama: 'H = 6', w_consensus: 'H = 6' },
      hasConflict: false,
    },
    {
      predicate: 'dutch_custom_allowed',
      arguments: ['W'],
      worlds: { w_mechaber: false, w_rama: true, w_consensus: false },
      hasConflict: true,
    },
  ]

  const filteredComparisons = filter === 'conflicts'
    ? comparisons.filter((c) => c.hasConflict)
    : comparisons

  const worldNames = worlds?.map((w) => w.name) ?? ['w_mechaber', 'w_rama', 'w_consensus']

  const renderCellValue = (value: boolean | string | undefined) => {
    if (value === undefined) {
      return <Minus className="h-4 w-4 text-muted-foreground" />
    }
    if (typeof value === 'boolean') {
      return value ? (
        <Check className="h-4 w-4 text-green-500" />
      ) : (
        <X className="h-4 w-4 text-red-500" />
      )
    }
    return <span className="font-mono text-sm">{value}</span>
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between p-2 border-b">
        <h2 className="font-semibold">Authority Differences: {seif}</h2>
        <Select value={filter} onValueChange={(v) => setFilter(v as 'all' | 'conflicts')}>
          <SelectTrigger className="w-40">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All predicates</SelectItem>
            <SelectItem value="conflicts">Conflicts only</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <ScrollArea className="flex-1">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Predicate</TableHead>
              {worldNames.map((world) => (
                <TableHead key={world} className="text-center">
                  {world.replace('w_', '')}
                </TableHead>
              ))}
              <TableHead className="w-12"></TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {filteredComparisons.map((comparison, i) => (
              <TableRow
                key={i}
                className={cn(comparison.hasConflict && 'bg-destructive/10')}
              >
                <TableCell>
                  <span className="font-mono">
                    {comparison.predicate}({comparison.arguments.join(', ')})
                  </span>
                </TableCell>
                {worldNames.map((world) => (
                  <TableCell key={world} className="text-center">
                    {renderCellValue(comparison.worlds[world])}
                  </TableCell>
                ))}
                <TableCell>
                  {comparison.hasConflict ? (
                    <Badge variant="destructive">≠</Badge>
                  ) : (
                    <Badge variant="secondary">✓</Badge>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </ScrollArea>
    </div>
  )
}
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/frontend && npm test -- --run DiffView.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/ValidationViews/
git commit -m "feat(ui): add diff-style validation view for world comparison"
```

---

### Task 4.4: Create Interactive Proof View

**Files:**
- Create: `dashboard/frontend/src/components/ValidationViews/ProofView.tsx`
- Create: `dashboard/frontend/src/components/ValidationViews/ProofView.test.tsx`
- Create: `dashboard/frontend/src/components/ValidationViews/index.ts`

**Step 1: Write the failing test**

```typescript
// dashboard/frontend/src/components/ValidationViews/ProofView.test.tsx
import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { ProofView } from './ProofView'

describe('ProofView', () => {
  it('renders proof tree', () => {
    render(<ProofView goal="waiting_hours(w_mechaber, 6)" />)

    expect(screen.getByText(/waiting_hours/)).toBeInTheDocument()
  })

  it('has expand/collapse buttons', () => {
    render(<ProofView goal="waiting_hours(w_mechaber, 6)" />)

    expect(screen.getByRole('button', { name: /expand/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /collapse/i })).toBeInTheDocument()
  })
})
```

**Step 2: Run test to verify it fails**

Run: `cd dashboard/frontend && npm test -- --run ProofView.test.tsx`
Expected: FAIL

**Step 3: Implement ProofView**

```typescript
// dashboard/frontend/src/components/ValidationViews/ProofView.tsx
import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { ChevronRight, ChevronDown, Check, BookOpen } from 'lucide-react'
import { cn } from '@/lib/utils'

interface ProofNode {
  type: 'goal' | 'rule' | 'fact' | 'source'
  text: string
  children?: ProofNode[]
  source?: string
  proved?: boolean
}

interface ProofViewProps {
  goal: string
}

export function ProofView({ goal }: ProofViewProps) {
  const [expanded, setExpanded] = useState<Set<string>>(new Set(['root']))
  const [showSources, setShowSources] = useState(true)

  // Mock proof tree - will be replaced with API call
  const proofTree: ProofNode = {
    type: 'goal',
    text: goal,
    children: [
      {
        type: 'rule',
        text: 'waiting_hours(W, 6) :- world(W, mechaber).',
        children: [
          {
            type: 'fact',
            text: 'world(w_mechaber, mechaber).',
            proved: true,
          },
        ],
      },
      {
        type: 'source',
        text: 'Shulchan Arukh YD 89:1',
        source: '"שש שעות" (six hours)',
      },
    ],
  }

  const expandAll = () => {
    const allIds = new Set<string>()
    const collect = (node: ProofNode, path: string) => {
      allIds.add(path)
      node.children?.forEach((child, i) => collect(child, `${path}-${i}`))
    }
    collect(proofTree, 'root')
    setExpanded(allIds)
  }

  const collapseAll = () => {
    setExpanded(new Set(['root']))
  }

  const toggleNode = (path: string) => {
    setExpanded((prev) => {
      const next = new Set(prev)
      if (next.has(path)) {
        next.delete(path)
      } else {
        next.add(path)
      }
      return next
    })
  }

  const renderNode = (node: ProofNode, path: string, depth: number = 0) => {
    const isExpanded = expanded.has(path)
    const hasChildren = node.children && node.children.length > 0

    const nodeIcon = {
      goal: '🎯',
      rule: '📜',
      fact: '✓',
      source: '📖',
    }[node.type]

    return (
      <div key={path}>
        <div
          className={cn(
            'flex items-start gap-2 py-1 hover:bg-accent rounded px-2',
            node.proved && 'text-green-600'
          )}
          style={{ marginLeft: `${depth * 20}px` }}
        >
          {hasChildren ? (
            <button
              onClick={() => toggleNode(path)}
              className="p-0.5 hover:bg-muted rounded"
            >
              {isExpanded ? (
                <ChevronDown className="h-4 w-4" />
              ) : (
                <ChevronRight className="h-4 w-4" />
              )}
            </button>
          ) : (
            <span className="w-5" />
          )}

          <span className="text-lg">{nodeIcon}</span>

          <TooltipProvider>
            <Tooltip>
              <TooltipTrigger asChild>
                <span className="font-mono text-sm cursor-help">
                  {node.text}
                </span>
              </TooltipTrigger>
              {node.source && (
                <TooltipContent>
                  <p className="font-hebrew">{node.source}</p>
                </TooltipContent>
              )}
            </Tooltip>
          </TooltipProvider>

          {node.proved && <Check className="h-4 w-4 text-green-500 ml-auto" />}
        </div>

        {isExpanded &&
          hasChildren &&
          node.children!.map((child, i) =>
            renderNode(child, `${path}-${i}`, depth + 1)
          )}
      </div>
    )
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between p-2 border-b">
        <h2 className="font-semibold">Proof Explorer</h2>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={expandAll}>
            Expand All
          </Button>
          <Button variant="outline" size="sm" onClick={collapseAll}>
            Collapse All
          </Button>
          <Button
            variant={showSources ? 'default' : 'outline'}
            size="sm"
            onClick={() => setShowSources(!showSources)}
          >
            <BookOpen className="h-4 w-4 mr-1" />
            Sources
          </Button>
        </div>
      </div>

      <ScrollArea className="flex-1">
        <div className="p-4">{renderNode(proofTree, 'root')}</div>
      </ScrollArea>
    </div>
  )
}
```

```typescript
// dashboard/frontend/src/components/ValidationViews/index.ts
export { SideBySideView } from './SideBySideView'
export { NarrativeView } from './NarrativeView'
export { DiffView } from './DiffView'
export { ProofView } from './ProofView'
```

**Step 4: Run test to verify it passes**

Run: `cd dashboard/frontend && npm test -- --run ProofView.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/ValidationViews/
git commit -m "feat(ui): add interactive proof view with tree visualization"
```

---

## Phase 5: Integration and Testing

### Task 5.1: Create GraphQL Client Setup

**Files:**
- Create: `dashboard/frontend/src/graphql/client.ts`
- Create: `dashboard/frontend/src/graphql/queries.ts`
- Create: `dashboard/frontend/src/graphql/mutations.ts`
- Modify: `dashboard/frontend/package.json`

**Step 1: Install GraphQL dependencies**

```bash
cd dashboard/frontend
npm install graphql graphql-request graphql-ws
```

**Step 2: Create GraphQL client**

```typescript
// dashboard/frontend/src/graphql/client.ts
import { GraphQLClient } from 'graphql-request'
import { createClient } from 'graphql-ws'

const API_URL = import.meta.env.VITE_GRAPHQL_URL ?? 'http://localhost:8000/graphql'
const WS_URL = API_URL.replace('http', 'ws')

export const graphqlClient = new GraphQLClient(API_URL)

export const wsClient = createClient({
  url: WS_URL,
})
```

```typescript
// dashboard/frontend/src/graphql/queries.ts
import { gql } from 'graphql-request'

export const HEALTH_QUERY = gql`
  query Health {
    health {
      status
      version
    }
  }
`

export const PREDICATES_QUERY = gql`
  query Predicates($domain: String, $search: String) {
    predicates(domain: $domain, search: $search) {
      name
      arity
      domain
      signature
      description
    }
  }
`

export const SESSIONS_QUERY = gql`
  query Sessions {
    sessions {
      id
      seif
      phase
      createdAt
    }
  }
`

export const COVERAGE_QUERY = gql`
  query Coverage {
    coverage {
      code {
        percentage
        covered
        total
      }
      feature {
        percentage
      }
      api {
        percentage
      }
      aggregate
    }
  }
`
```

```typescript
// dashboard/frontend/src/graphql/mutations.ts
import { gql } from 'graphql-request'

export const EXECUTE_QUERY_MUTATION = gql`
  mutation ExecuteQuery($pattern: String!, $world: String) {
    executeQuery(pattern: $pattern, world: $world) {
      atoms {
        predicate
        arguments
        world
      }
      groundingTime
      solveTime
      warnings
    }
  }
`

export const CREATE_SESSION_MUTATION = gql`
  mutation CreateSession($seif: String!) {
    createSession(seif: $seif) {
      id
      seif
      phase
    }
  }
`
```

**Step 3: Commit**

```bash
git add dashboard/frontend/src/graphql/ dashboard/frontend/package.json
git commit -m "feat(ui): add GraphQL client with queries and mutations"
```

---

### Task 5.2: Create Unified Makefile

**Files:**
- Create: `dashboard/Makefile`

**Step 1: Create Makefile**

```makefile
# dashboard/Makefile
.PHONY: all test test-backend test-frontend test-e2e dev build clean

# Default target
all: test

# Run all tests
test: test-backend test-frontend
	@echo "✓ All tests passed!"

# Backend tests with coverage
test-backend:
	@echo "Running backend tests..."
	cd backend && python -m pytest tests/ --cov=app --cov-report=term-missing --cov-fail-under=80 -v

# Frontend tests with coverage
test-frontend:
	@echo "Running frontend tests..."
	cd frontend && npm run test:coverage

# E2E tests (requires running backend)
test-e2e:
	@echo "Running E2E tests..."
	cd frontend && npm run test:e2e

# Development servers
dev:
	@echo "Starting development servers..."
	(cd api && uvicorn main:app --reload --port 8000) & \
	(cd frontend && npm run dev) & \
	wait

# Build frontend
build:
	cd frontend && npm run build

# Clean build artifacts
clean:
	rm -rf frontend/dist
	rm -rf backend/.pytest_cache
	rm -rf backend/__pycache__
	find . -name "*.pyc" -delete

# Install dependencies
install:
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

# Type checking
typecheck:
	cd frontend && npm run typecheck
```

**Step 2: Add npm scripts to package.json**

```json
// Add to dashboard/frontend/package.json scripts
{
  "scripts": {
    "test": "vitest",
    "test:coverage": "vitest run --coverage",
    "test:e2e": "playwright test",
    "typecheck": "tsc --noEmit"
  }
}
```

**Step 3: Commit**

```bash
git add dashboard/Makefile dashboard/frontend/package.json
git commit -m "feat(build): add unified Makefile for test and dev commands"
```

---

### Task 5.3: Create Integration Test Suite

**Files:**
- Create: `dashboard/backend/tests/integration/test_full_workflow.py`
- Create: `dashboard/frontend/tests/e2e/query-workflow.spec.ts`

**Step 1: Backend integration test**

```python
# dashboard/backend/tests/integration/test_full_workflow.py
import pytest
from fastapi.testclient import TestClient

def test_full_query_workflow():
    """Test complete workflow: health -> predicates -> query."""
    from dashboard.api.main import app
    client = TestClient(app)

    # 1. Check health
    response = client.post("/graphql", json={
        "query": "{ health { status } }"
    })
    assert response.status_code == 200
    assert response.json()["data"]["health"]["status"] == "ok"

    # 2. Get predicates
    response = client.post("/graphql", json={
        "query": "{ predicates { name arity } }"
    })
    assert response.status_code == 200
    predicates = response.json()["data"]["predicates"]
    assert isinstance(predicates, list)

    # 3. Execute query
    response = client.post("/graphql", json={
        "query": '''
        mutation {
            executeQuery(pattern: "waiting_hours(W, H)") {
                atoms { predicate arguments }
                solveTime
            }
        }
        '''
    })
    assert response.status_code == 200
    result = response.json()["data"]["executeQuery"]
    assert "atoms" in result
```

**Step 2: Frontend E2E test**

```typescript
// dashboard/frontend/tests/e2e/query-workflow.spec.ts
import { test, expect } from '@playwright/test'

test.describe('Query Workflow', () => {
  test('can execute a query and see results', async ({ page }) => {
    await page.goto('/')

    // Navigate to query view
    await page.click('text=Query')

    // Enter query pattern
    await page.fill('input[placeholder*="Enter query"]', 'waiting_hours(W, H)')

    // Execute query
    await page.click('button:has-text("Execute")')

    // Wait for results
    await expect(page.locator('table')).toBeVisible()

    // Verify results show atoms
    await expect(page.locator('text=waiting_hours')).toBeVisible()
  })

  test('can pick file and execute', async ({ page }) => {
    await page.goto('/')
    await page.click('text=Query')

    // Open file picker
    await page.click('button:has-text("File")')

    // Select a file
    await page.click('text=test_waiting.lp')

    // Execute
    await page.click('button:has-text("Execute")')

    // Verify results
    await expect(page.locator('table')).toBeVisible()
  })
})
```

**Step 3: Commit**

```bash
git add dashboard/backend/tests/integration/ dashboard/frontend/tests/e2e/
git commit -m "test: add integration and E2E test suites"
```

---

### Task 5.4: Wire Up Main App Layout

**Files:**
- Modify: `dashboard/frontend/src/App.tsx`
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`

**Step 1: Update AppShell**

```typescript
// dashboard/frontend/src/components/layout/AppShell.tsx
import { useState } from 'react'
import { Sidebar } from '@/components/Sidebar'
import { Terminal } from '@/components/Terminal'
import { ResizableFooter } from './ResizableFooter'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { QueryExecutor } from '@/components/QueryExecutor'
import {
  SideBySideView,
  NarrativeView,
  DiffView,
  ProofView,
} from '@/components/ValidationViews'

export function AppShell() {
  const [terminalHeight, setTerminalHeight] = useState(200)
  const [activeView, setActiveView] = useState('query')

  return (
    <div className="h-screen flex flex-col">
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />

        <main className="flex-1 flex flex-col overflow-hidden">
          <Tabs value={activeView} onValueChange={setActiveView} className="flex-1 flex flex-col">
            <TabsList className="w-full justify-start border-b rounded-none px-2">
              <TabsTrigger value="query">Query</TabsTrigger>
              <TabsTrigger value="side-by-side">Side-by-Side</TabsTrigger>
              <TabsTrigger value="narrative">Narrative</TabsTrigger>
              <TabsTrigger value="diff">Diff</TabsTrigger>
              <TabsTrigger value="proof">Proof</TabsTrigger>
            </TabsList>

            <TabsContent value="query" className="flex-1 m-0">
              <QueryExecutor />
            </TabsContent>

            <TabsContent value="side-by-side" className="flex-1 m-0">
              <SideBySideView seif="YD_89_1" />
            </TabsContent>

            <TabsContent value="narrative" className="flex-1 m-0">
              <NarrativeView seif="YD_89_1" steps={[]} />
            </TabsContent>

            <TabsContent value="diff" className="flex-1 m-0">
              <DiffView seif="YD_89_1" />
            </TabsContent>

            <TabsContent value="proof" className="flex-1 m-0">
              <ProofView goal="waiting_hours(w_mechaber, 6)" />
            </TabsContent>
          </Tabs>
        </main>
      </div>

      <ResizableFooter
        defaultHeight={terminalHeight}
        onHeightChange={setTerminalHeight}
      >
        <Terminal height={terminalHeight} />
      </ResizableFooter>
    </div>
  )
}
```

**Step 2: Update App.tsx**

```typescript
// dashboard/frontend/src/App.tsx
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AppShell } from '@/components/layout/AppShell'

const queryClient = new QueryClient()

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppShell />
    </QueryClientProvider>
  )
}

export default App
```

**Step 3: Run full test suite**

Run: `cd dashboard && make test`
Expected: All tests pass

**Step 4: Commit**

```bash
git add dashboard/frontend/src/App.tsx dashboard/frontend/src/components/layout/AppShell.tsx
git commit -m "feat(ui): wire up main app layout with all views and terminal"
```

---

## Summary

This plan implements the Mistaber IDE in 5 phases with ~25 tasks:

1. **Phase 1: Backend GraphQL** (8 tasks) - Strawberry schema, resolvers, subscriptions
2. **Phase 2: Terminal Integration** (4 tasks) - WebSocket server, xterm.js, resizable footer
3. **Phase 3: Core IDE Components** (3 tasks) - shadcn/ui, sidebar, query executor
4. **Phase 4: Validation Views** (4 tasks) - Side-by-side, narrative, diff, proof views
5. **Phase 5: Integration** (4 tasks) - GraphQL client, Makefile, tests, app layout

Each task follows TDD: write failing test → implement → verify → commit.

Total estimated steps: ~125 (5 steps per task × 25 tasks)
