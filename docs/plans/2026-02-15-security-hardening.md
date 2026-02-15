# Security Hardening Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Fix 26 security findings across 3 priority rounds (Critical, High, Defense-in-Depth) for the Mistaber dashboard backend, making it safe for public-facing deployment.

**Architecture:** Fix-forward approach — apply security fixes directly to existing files in 3 rounds. Round 1 (Critical) blocks public deployment. Round 2 (High) hardens auth/headers/rate-limiting. Round 3 adds defense-in-depth layers.

**Tech Stack:** Python 3.11, FastAPI, Strawberry GraphQL, SQLAlchemy async, Starlette middleware, React/TypeScript frontend

**Design Doc:** `docs/plans/2026-02-15-security-audit-design.md`

---

## Round 1: Critical Fixes

### Task 1: JWT Secret Enforcement

**Files:**
- Modify: `dashboard/backend/app/utils/security.py:12-23`
- Modify: `dashboard/backend/tests/conftest.py` (set env var)
- Test: `dashboard/backend/tests/unit/test_security.py` (new)

**Step 1: Set JWT_SECRET_KEY in test conftest**

The new code will raise `RuntimeError` at import time if `JWT_SECRET_KEY` is missing or too short. Every test needs this env var set before importing any app module.

Add to top of `dashboard/backend/tests/conftest.py` (before all imports):

```python
import os
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-minimum-32-characters-long")
```

**Step 2: Write security test**

Create `dashboard/backend/tests/unit/test_security.py`:

```python
"""Tests for JWT secret enforcement and token operations."""

import os
from unittest.mock import patch

import pytest


def test_jwt_secret_too_short_raises():
    """JWT_SECRET_KEY < 32 chars must raise RuntimeError at import."""
    import importlib
    with patch.dict(os.environ, {"JWT_SECRET_KEY": "short"}, clear=False):
        with pytest.raises(RuntimeError, match="JWT_SECRET_KEY must be set"):
            import app.utils.security as sec
            importlib.reload(sec)


def test_jwt_secret_missing_raises():
    """Missing JWT_SECRET_KEY must raise RuntimeError."""
    import importlib
    env = os.environ.copy()
    env.pop("JWT_SECRET_KEY", None)
    with patch.dict(os.environ, env, clear=True):
        with pytest.raises(RuntimeError, match="JWT_SECRET_KEY must be set"):
            import app.utils.security as sec
            importlib.reload(sec)


def test_jwt_roundtrip():
    """Valid secret allows token creation and decoding."""
    from app.utils.security import create_access_token, decode_access_token
    token = create_access_token("user-1", "testuser")
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "user-1"
    assert payload["username"] == "testuser"
```

**Step 3: Run test to verify failures**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_security.py -v`
Expected: `test_jwt_secret_too_short_raises` and `test_jwt_secret_missing_raises` FAIL (current code doesn't raise). `test_jwt_roundtrip` should PASS.

**Step 4: Implement JWT secret enforcement**

Replace lines 12-23 of `dashboard/backend/app/utils/security.py`:

```python
# Secret key - MUST be set via environment variable
SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "")
if len(SECRET_KEY) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be set and >= 32 characters. "
        "Generate one with: openssl rand -hex 32"
    )
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 1  # Reduced from 7 days (Round 2 item)
```

This removes the `_DEFAULT_SECRET` fallback and the `warnings.warn()` block entirely. Also reduces token expiry from 7 to 1 day (Task 8 from Round 2 — doing it here since we're already editing this file).

**Step 5: Run tests to verify pass**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_security.py -v`
Expected: ALL PASS

**Step 6: Run full test suite to verify no regressions**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS (conftest sets the env var before imports)

**Step 7: Commit**

```bash
git add dashboard/backend/app/utils/security.py dashboard/backend/tests/conftest.py dashboard/backend/tests/unit/test_security.py
git commit -m "$(cat <<'EOF'
fix(security): enforce JWT_SECRET_KEY env var, remove hardcoded default

Remove insecure _DEFAULT_SECRET fallback. Now raises RuntimeError at
import time if JWT_SECRET_KEY is missing or < 32 chars. Also reduces
token expiry from 7 days to 1 day.
EOF
)"
```

---

### Task 2: Command Injection Fix in Terminal Manager

**Files:**
- Modify: `dashboard/backend/app/services/terminal_manager.py:73-106`
- Modify: `dashboard/backend/app/main.py:282-303`
- Test: `dashboard/backend/tests/unit/test_terminal_manager.py` (existing)

**Step 1: Write test for list-based command**

Add to `dashboard/backend/tests/unit/test_terminal_manager.py`:

```python
def test_create_attach_with_command_list(terminal_mgr, mock_popen, mock_pty):
    """Command passed as list should be used directly (no bash -c wrapper)."""
    terminal_mgr.create_attach("test-list", command=["claude", "--resume", "abc123"])
    mock_popen.assert_called_once()
    cmd_arg = mock_popen.call_args[0][0]
    assert cmd_arg == ["claude", "--resume", "abc123"]
```

**Step 2: Run test to verify it fails**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_terminal_manager.py::test_create_attach_with_command_list -v`
Expected: FAIL — current code wraps in `["bash", "-c", ...]`

**Step 3: Implement list-based command in terminal_manager.py**

Change `create_attach()` lines 103-106 from:

```python
        if command:
            cmd = ["bash", "-c", command]
        else:
            cmd = ["bash"]
```

To:

```python
        if command:
            cmd = command if isinstance(command, list) else ["bash", "-c", command]
        else:
            cmd = ["bash"]
```

**Step 4: Update main.py to pass command as list**

Change lines 282-303 of `dashboard/backend/app/main.py`. Replace:

```python
    # Build Claude command
    # --resume: reconnect to a known conversation (page reload / container restart)
    # bare launch: first time — no prior conversation exists yet
    if claude_session_id:
        claude_cmd = f"claude --dangerously-skip-permissions --resume {claude_session_id}"
    else:
        claude_cmd = "claude --dangerously-skip-permissions"
```

With:

```python
    # Build Claude command as list to prevent shell injection.
    # SECURITY NOTE: --dangerously-skip-permissions is intentional.
    # Claude agents require unrestricted filesystem access within their
    # isolated git worktree. Security boundary: Docker container +
    # worktree isolation + per-user auth on WebSocket endpoint.
    claude_cmd = ["claude", "--dangerously-skip-permissions"]
    if claude_session_id:
        claude_cmd.extend(["--resume", claude_session_id])
```

**Step 5: Update type hint in terminal_manager.py**

Change the `command` parameter type in `create_attach()` and `ensure_session()` signatures from `Optional[str]` to `Optional[Union[str, list]]`:

```python
from typing import Optional, Union

def create_attach(
    self,
    session_id: str,
    rows: int = 24,
    cols: int = 80,
    cwd: Optional[str] = None,
    command: Optional[Union[str, list]] = None,
    extra_env: Optional[dict] = None,
) -> AttachHandle:
```

And for `ensure_session`:

```python
def ensure_session(
    self,
    session_id: str,
    cwd: Optional[str] = None,
    command: Optional[Union[str, list]] = None,
    rows: int = 24,
    cols: int = 80,
) -> bool:
```

**Step 6: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_terminal_manager.py -v`
Expected: ALL PASS

**Step 7: Commit**

```bash
git add dashboard/backend/app/services/terminal_manager.py dashboard/backend/app/main.py dashboard/backend/tests/unit/test_terminal_manager.py
git commit -m "$(cat <<'EOF'
fix(security): prevent command injection in terminal manager

Accept command as list in TerminalManager.create_attach() to bypass
shell interpolation. Build Claude CLI command as a list in main.py
instead of f-string passed to bash -c.
EOF
)"
```

---

### Task 3: Authentication on All GraphQL Endpoints

**Files:**
- Modify: `dashboard/backend/app/graphql/schema.py:73-290` (Query type)
- Modify: `dashboard/backend/app/graphql/schema.py:292-419` (Mutation type)
- Test: `dashboard/backend/tests/unit/test_schema.py` (existing)

**Step 1: Write tests for unauthenticated access**

Add to `dashboard/backend/tests/unit/test_schema.py`:

```python
def test_predicates_returns_empty_without_auth():
    """Unauthenticated predicates query returns empty list."""
    from app.graphql.schema import schema
    result = schema.execute_sync(
        '{ predicates { name } }',
        context_value={"token": None, "current_user": None},
    )
    assert result.errors is None
    assert result.data["predicates"] == []


def test_file_content_returns_null_without_auth():
    """Unauthenticated file_content query returns null."""
    from app.graphql.schema import schema
    result = schema.execute_sync(
        '{ fileContent(path: "mistaber/ontology/base/sorts.lp") }',
        context_value={"token": None, "current_user": None},
    )
    assert result.errors is None
    assert result.data["fileContent"] is None


def test_execute_query_requires_auth():
    """Unauthenticated execute_query mutation returns error."""
    from app.graphql.schema import schema
    result = schema.execute_sync(
        'mutation { executeQuery(pattern: "world(X)") { atoms { predicate } } }',
        context_value={"token": None, "current_user": None},
    )
    assert result.errors is not None
    assert "Authentication required" in str(result.errors[0])
```

**Step 2: Run tests to verify they fail**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_schema.py -v -k "without_auth or requires_auth"`
Expected: FAIL — currently all resolvers work without auth

**Step 3: Add auth checks to Query resolvers in schema.py**

Add `info: Info` parameter and auth check to every unauthenticated query resolver. For queries that return lists, return `[]`. For queries that return optional values, return `None`.

Pattern for list-returning queries (predicates, ontology_files, session_tests, etc.):
```python
@strawberry.field
def predicates(
    self,
    info: Info,
    domain: Optional[str] = None,
    search: Optional[str] = None,
    worktree_path: Optional[str] = None,
) -> List[Predicate]:
    if not info.context.get("token"):
        return []
    return get_predicates(domain, search, worktree_path)
```

Pattern for optional-returning queries (predicate, file_content, sefaria_text, ontology_sort, ontology_predicate_node):
```python
@strawberry.field
def file_content(self, info: Info, path: str) -> Optional[str]:
    if not info.context.get("token"):
        return None
    return _get_file_content(path)
```

Pattern for non-optional queries (coverage, corpus_coverage, ontology_graph):
```python
@strawberry.field
def coverage(self, info: Info, worktree_path: Optional[str] = None) -> CoverageReport:
    if not info.context.get("token"):
        return CoverageReport(...)  # empty default
    return _get_coverage(worktree_path)
```

For coverage/corpus_coverage/ontology_graph, change return type to `Optional` and return `None` when unauthenticated.

**Queries that need `info: Info` added + auth check:**
- `predicates` — return `[]`
- `predicate` — return `None`
- `sefaria_text` — return `None`
- `coverage` — change to `Optional[CoverageReport]`, return `None`
- `corpus_coverage` — change to `Optional[CorpusCoverage]`, return `None`
- `ontology_files` — return `[]`
- `file_content` — return `None`
- `session_tests` — return `[]` (add auth check)
- `ontology_graph` — change to `Optional[OntologyGraph]`, return `None`
- `ontology_sort` — return `None`
- `ontology_predicate_node` — return `None`

**Queries that already have auth (no changes needed):**
- `sessions`, `session`, `active_session` — already check auth
- `health` — public (keep public)
- `me` — already checks token

**Step 4: Add auth checks to Mutation resolvers in schema.py**

For mutations that execute code (`execute_query`, `execute_file`, `explain_atom`, `run_session_test`), add `info: Info` and raise `GraphQLError`:

```python
from strawberry.types import Info
import strawberry

@strawberry.mutation
def execute_query(
    self,
    info: Info,
    pattern: str,
    world: Optional[str] = None,
) -> QueryResult:
    if not info.context.get("token"):
        raise strawberry.exceptions.StrawberryGraphQLError("Authentication required")
    return _execute_query(pattern, world)
```

Note: Use `from graphql import GraphQLError` and `raise GraphQLError("Authentication required")` for proper Strawberry error handling.

**Mutations needing auth check:**
- `execute_query` — raise `GraphQLError`
- `execute_file` — raise `GraphQLError`
- `explain_atom` — raise `GraphQLError`
- `run_session_test` — raise `GraphQLError`

**Mutations that are already auth-gated or should stay public:**
- `create_session`, `advance_phase` — already have auth
- `login`, `register` — must stay public
- `logout` — already has info context

**Step 5: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_schema.py -v`
Expected: ALL PASS

**Step 6: Run full suite**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS. If any existing tests fail because they don't provide auth context, fix them by adding `context_value={"token": "fake", "current_user": None}` (for unit tests that mock the resolver anyway).

**Step 7: Commit**

```bash
git add dashboard/backend/app/graphql/schema.py dashboard/backend/tests/unit/test_schema.py
git commit -m "$(cat <<'EOF'
fix(security): require authentication on all GraphQL endpoints

Add auth checks to all previously unauthenticated query and mutation
resolvers. Queries return empty/null for unauthenticated requests.
Mutations raise GraphQLError. Only health, login, and register remain
public.
EOF
)"
```

---

### Task 4: Shared Terminal WebSocket Authentication

**Files:**
- Modify: `dashboard/backend/app/main.py:157-168`
- Test: `dashboard/backend/tests/integration/test_terminal_websocket.py` (existing)

**Step 1: Write test for unauthenticated shared terminal rejection**

Add to `dashboard/backend/tests/integration/test_terminal_websocket.py`:

```python
@pytest.mark.asyncio
async def test_shared_terminal_rejects_unauthenticated():
    """Shared terminal WebSocket rejects connections without token."""
    from starlette.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/terminal"):
            pass  # Should not reach here
```

**Step 2: Run test to verify it fails**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/integration/test_terminal_websocket.py -v -k "shared_terminal_rejects"`
Expected: FAIL — currently accepts all connections

**Step 3: Add auth to shared terminal WebSocket**

Replace the `terminal_websocket` function in `dashboard/backend/app/main.py` (lines 157-168):

```python
@app.websocket("/ws/terminal")
async def terminal_websocket(websocket: WebSocket, token: Optional[str] = None):
    """WebSocket endpoint for shared terminal (requires authentication)."""
    if not token:
        await websocket.close(code=4001, reason="Token required")
        return

    async with AsyncSessionLocal() as db:
        user = await get_user_from_token(db, token)
        if not user:
            await websocket.close(code=4001, reason="Invalid token")
            return

    await websocket.accept()

    terminal_id = "shared-terminal"

    # Ensure session exists, create attach handle
    terminal_manager.ensure_session(terminal_id)
    terminal_manager.create_attach(terminal_id)

    await _handle_terminal_websocket(websocket, terminal_id)
```

**Step 4: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/integration/test_terminal_websocket.py -v`
Expected: ALL PASS

**Step 5: Commit**

```bash
git add dashboard/backend/app/main.py dashboard/backend/tests/integration/test_terminal_websocket.py
git commit -m "$(cat <<'EOF'
fix(security): require authentication on shared terminal WebSocket

Add token verification to /ws/terminal endpoint. Previously accepted
all connections without any auth, giving unauthenticated users a bash
shell on the server.
EOF
)"
```

---

## Round 2: High-Severity Hardening

### Task 5: Security Headers Middleware

**Files:**
- Create: `dashboard/backend/app/middleware/security_headers.py`
- Modify: `dashboard/backend/app/main.py` (register middleware)
- Test: `dashboard/backend/tests/unit/test_security_headers.py` (new)

**Step 1: Write test**

Create `dashboard/backend/tests/unit/test_security_headers.py`:

```python
"""Tests for security headers middleware."""

import pytest
from starlette.testclient import TestClient


@pytest.fixture
def client():
    from app.main import app
    return TestClient(app)


def test_security_headers_present(client):
    """All security headers should be present on responses."""
    response = client.get("/health")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "max-age=" in response.headers["Strict-Transport-Security"]
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert response.headers["X-XSS-Protection"] == "0"
```

**Step 2: Run test to verify it fails**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_security_headers.py -v`
Expected: FAIL — headers not present

**Step 3: Create security headers middleware**

Create `dashboard/backend/app/middleware/security_headers.py`:

```python
"""Security headers middleware — adds standard security headers to all responses."""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "X-XSS-Protection": "0",
}


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        for header, value in SECURITY_HEADERS.items():
            response.headers[header] = value
        return response
```

**Step 4: Register middleware in main.py**

Add import and registration in `dashboard/backend/app/main.py`, **before** the CORS middleware (so security headers are added to all responses including CORS preflight):

```python
from app.middleware.security_headers import SecurityHeadersMiddleware

# Security headers (added before CORS)
app.add_middleware(SecurityHeadersMiddleware)
```

**Step 5: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_security_headers.py -v`
Expected: ALL PASS

**Step 6: Commit**

```bash
git add dashboard/backend/app/middleware/security_headers.py dashboard/backend/app/main.py dashboard/backend/tests/unit/test_security_headers.py
git commit -m "$(cat <<'EOF'
feat(security): add security headers middleware

Add X-Content-Type-Options, X-Frame-Options, HSTS,
Referrer-Policy, and X-XSS-Protection headers to all responses.
EOF
)"
```

---

### Task 6: CORS Lockdown

**Files:**
- Modify: `dashboard/backend/app/main.py:85-91`

**Step 1: Tighten CORS configuration**

Change the CORS middleware configuration from:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

To:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=3600,
)
```

**Step 2: Run full test suite**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS

**Step 3: Commit**

```bash
git add dashboard/backend/app/main.py
git commit -m "$(cat <<'EOF'
fix(security): restrict CORS to specific methods and headers

Lock down from wildcard allow_methods/allow_headers to explicit list.
Only GET, POST, OPTIONS methods and Content-Type, Authorization headers
are needed by the frontend.
EOF
)"
```

---

### Task 7: Rate Limiting Improvements

**Files:**
- Modify: `dashboard/backend/app/middleware/rate_limit.py`
- Test: `dashboard/backend/tests/unit/test_rate_limit.py` (new)

**Step 1: Write tests**

Create `dashboard/backend/tests/unit/test_rate_limit.py`:

```python
"""Tests for rate limiting middleware improvements."""

import os
from unittest.mock import patch

import pytest


def test_ip_detection_ignores_spoofed_header_without_proxy():
    """Without TRUSTED_PROXY, X-Real-IP should be ignored."""
    from app.middleware.rate_limit import _get_client_ip
    from unittest.mock import MagicMock

    request = MagicMock()
    request.headers = {"X-Real-IP": "1.2.3.4", "X-Forwarded-For": "1.2.3.4"}
    request.client.host = "10.0.0.1"

    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop("TRUSTED_PROXY", None)
        ip = _get_client_ip(request)
    assert ip == "10.0.0.1"


def test_ip_detection_trusts_header_with_proxy():
    """With TRUSTED_PROXY set, X-Forwarded-For should be used."""
    from app.middleware.rate_limit import _get_client_ip
    from unittest.mock import MagicMock

    request = MagicMock()
    request.headers = {"X-Forwarded-For": "5.6.7.8, 10.0.0.1"}
    request.client.host = "10.0.0.1"

    with patch.dict(os.environ, {"TRUSTED_PROXY": "10.0.0.1"}):
        ip = _get_client_ip(request)
    assert ip == "5.6.7.8"


def test_login_rate_limit_values():
    """Login rate limit should be 3 per 5 minutes."""
    from app.middleware.rate_limit import RATE_LIMITS
    max_req, window = RATE_LIMITS["Login"]
    assert max_req == 3
    assert window == 300


def test_register_rate_limit_values():
    """Register rate limit should be 2 per 10 minutes."""
    from app.middleware.rate_limit import RATE_LIMITS
    max_req, window = RATE_LIMITS["Register"]
    assert max_req == 2
    assert window == 600
```

**Step 2: Run tests to verify failures**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_rate_limit.py -v`
Expected: FAIL — `_get_client_ip` doesn't exist yet, rate limits are wrong

**Step 3: Implement rate limit improvements**

Rewrite `dashboard/backend/app/middleware/rate_limit.py`:

```python
"""Rate limiting middleware for GraphQL and REST API operations."""

import json
import logging
import os
import re
import time
from collections import defaultdict

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)

# In-memory rate limit store (per IP)
_requests: dict[str, list[float]] = defaultdict(list)

# Rate limits: operation_name -> (max_requests, window_seconds)
RATE_LIMITS = {
    "Login": (3, 300),  # 3 per 5 minutes
    "Register": (2, 600),  # 2 per 10 minutes
}
DEFAULT_LIMIT = (60, 60)  # 60 per minute for other operations

# Patterns to detect auth mutations in query text (fallback when operationName missing)
_LOGIN_RE = re.compile(r"\blogin\s*\(", re.IGNORECASE)
_REGISTER_RE = re.compile(r"\bregister\s*\(", re.IGNORECASE)


def _get_client_ip(request: Request) -> str:
    """Get client IP, only trusting proxy headers when behind a known proxy."""
    trusted_proxy = os.environ.get("TRUSTED_PROXY", "")
    client_host = request.client.host if request.client else "unknown"

    if trusted_proxy and client_host == trusted_proxy:
        forwarded = request.headers.get("X-Forwarded-For", "")
        if forwarded:
            # First IP in X-Forwarded-For is the original client
            return forwarded.split(",")[0].strip()

    return client_host


def _detect_operation(data: dict) -> str:
    """Detect operation from operationName or by inspecting the query text."""
    op = data.get("operationName") or ""
    if op in RATE_LIMITS:
        return op
    # Fallback: inspect query text for auth mutations
    query = data.get("query", "")
    if _LOGIN_RE.search(query):
        return "Login"
    if _REGISTER_RE.search(query):
        return "Register"
    return op


class GraphQLRateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Rate limit both /graphql POST and /api/ endpoints
        is_graphql = request.url.path == "/graphql" and request.method == "POST"
        is_api = request.url.path.startswith("/api/")

        if not is_graphql and not is_api:
            return await call_next(request)

        client_ip = _get_client_ip(request)

        # Detect operation for GraphQL requests
        operation = ""
        if is_graphql:
            try:
                body = await request.body()
                data = json.loads(body)
                operation = _detect_operation(data)
            except Exception:
                operation = ""

        # Get rate limit for this operation
        max_requests, window = RATE_LIMITS.get(operation, DEFAULT_LIMIT)
        key = f"{client_ip}:{operation}" if operation else f"{client_ip}:default"

        # Clean old entries and check limit
        now = time.time()
        entries = [t for t in _requests[key] if now - t < window]

        if len(entries) >= max_requests:
            logger.warning("Rate limit exceeded for %s on operation %s", client_ip, operation)
            return JSONResponse(
                status_code=429,
                content={"errors": [{"message": "Too many requests. Please try again later."}]},
            )

        entries.append(now)
        # Prune empty keys to prevent unbounded memory growth
        if entries:
            _requests[key] = entries
        elif key in _requests:
            del _requests[key]

        return await call_next(request)
```

**Step 4: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/unit/test_rate_limit.py -v`
Expected: ALL PASS

**Step 5: Run full suite**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS

**Step 6: Commit**

```bash
git add dashboard/backend/app/middleware/rate_limit.py dashboard/backend/tests/unit/test_rate_limit.py
git commit -m "$(cat <<'EOF'
fix(security): harden rate limiting — IP detection, tighter limits, API coverage

Fix IP spoofing via X-Real-IP by only trusting proxy headers when
TRUSTED_PROXY is set. Tighten login to 3/5min, register to 2/10min.
Extend rate limiting to /api/ REST endpoints.
EOF
)"
```

---

### Task 8: Path Traversal Hardening — Branch Name Sanitization

**Files:**
- Modify: `dashboard/backend/app/services/git_service.py:68-79`

**Step 1: Remove `/` from allowed branch name characters**

Change `_sanitize_branch_name()`:

```python
def _sanitize_branch_name(name: str) -> str:
    """Sanitize a string to be a valid git branch name.

    Replaces spaces and special characters with underscores.
    Rejects path separators to prevent traversal.
    """
    # Replace spaces and common separators with underscores
    name = re.sub(r"[\s:]+", "_", name)
    # Remove invalid git branch characters (no / to prevent path traversal)
    name = re.sub(r"[^\w\-.]", "", name)
    # Remove leading dots (hidden files)
    name = name.lstrip(".")
    # Remove leading/trailing underscores
    name = name.strip("_")
    return name or "session"
```

**Step 2: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS

**Step 3: Commit**

```bash
git add dashboard/backend/app/services/git_service.py
git commit -m "$(cat <<'EOF'
fix(security): remove / from allowed branch name characters

Prevent path traversal via branch names by disallowing forward slashes
in _sanitize_branch_name(). Also reject leading dots.
EOF
)"
```

---

### Task 9: Path Traversal Hardening — Symlink Rejection

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/files.py:227-259`

**Step 1: Add symlink rejection to get_file_content()**

After the `resolve()` + `startswith()` check, add symlink rejection:

```python
def get_file_content(path: str) -> Optional[str]:
    p = Path(path)
    file_path = p if p.is_absolute() else REPO_ROOT / path

    # Security: ensure path doesn't escape repo root
    try:
        file_path = file_path.resolve()
        if not str(file_path).startswith(str(REPO_ROOT.resolve())):
            return None
    except Exception:
        return None

    # Security: reject symlinks in the path chain
    check_path = file_path
    repo_resolved = REPO_ROOT.resolve()
    while check_path != repo_resolved:
        if check_path.is_symlink():
            return None
        parent = check_path.parent
        if parent == check_path:
            break
        check_path = parent

    if not file_path.exists() or not file_path.is_file():
        return None

    # Check extension
    if file_path.suffix not in ALLOWED_EXTENSIONS:
        return None

    try:
        return file_path.read_text(encoding="utf-8")
    except Exception:
        return None
```

**Step 2: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS

**Step 3: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/files.py
git commit -m "$(cat <<'EOF'
fix(security): reject symlinks in file content path resolution

Add symlink check to get_file_content() to prevent symlink-based path
traversal attacks that could bypass the resolve()+startswith() check.
EOF
)"
```

---

### Task 10: Filename Validation in Session Tests

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/session_tests.py:176-216`

**Step 1: Add filename validation before path construction**

Add validation at the start of `run_session_test()`, right after the function docstring (before the database query):

```python
async def run_session_test(
    session_id: str, filename: str, *, timeout_seconds: Optional[int] = None
) -> SessionTestResult:
    # Reject filenames with path separators or traversal patterns
    if "/" in filename or "\\" in filename or ".." in filename or filename.startswith("."):
        return SessionTestResult(
            passed=False,
            output="",
            duration_ms=0,
            error="Invalid filename",
            ran_at=datetime.now(timezone.utc).isoformat(),
        )
    # ... rest of function
```

**Step 2: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS

**Step 3: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/session_tests.py
git commit -m "$(cat <<'EOF'
fix(security): validate filenames in session test runner

Reject filenames containing path separators, traversal patterns, or
leading dots before constructing filesystem paths.
EOF
)"
```

---

### Task 11: DB Echo Guard

**Files:**
- Modify: `dashboard/backend/app/db/database.py:38-41`

**Step 1: Prevent DB echo in production**

Change the engine creation:

```python
db_echo = os.getenv("DB_ECHO", "").lower() == "true"
if db_echo and "postgresql" in DATABASE_URL:
    import logging as _logging
    _logging.getLogger(__name__).warning("DB_ECHO disabled for PostgreSQL (production safety)")
    db_echo = False

engine = create_async_engine(
    DATABASE_URL,
    echo=db_echo,
)
```

**Step 2: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS

**Step 3: Commit**

```bash
git add dashboard/backend/app/db/database.py
git commit -m "$(cat <<'EOF'
fix(security): prevent DB_ECHO in production PostgreSQL

Override DB_ECHO=true when using PostgreSQL to prevent SQL statement
logging in production environments.
EOF
)"
```

---

## Round 3: Defense-in-Depth

### Task 12: ASP Query Input Validation

**Files:**
- Modify: `dashboard/backend/app/graphql/resolvers/query.py:16-96`

**Step 1: Add input validation to execute_query()**

Add validation at the start of the function:

```python
import re

_MAX_PATTERN_LEN = 500
_MAX_VARIABLES = 10
_BLOCKED_DIRECTIVES = re.compile(r"#(include|script|program)\b", re.IGNORECASE)


def execute_query(pattern: str, world: Optional[str] = None) -> QueryResult:
    warnings = []

    # Input validation
    if len(pattern) > _MAX_PATTERN_LEN:
        warnings.append(f"Pattern too long ({len(pattern)} chars, max {_MAX_PATTERN_LEN})")
        return QueryResult(atoms=[], grounding_time=0.0, solve_time=0.0, warnings=warnings)

    if _BLOCKED_DIRECTIVES.search(pattern):
        warnings.append("Meta-directives (#include, #script, #program) are not allowed")
        return QueryResult(atoms=[], grounding_time=0.0, solve_time=0.0, warnings=warnings)

    # Count variables (uppercase words)
    variables = set(re.findall(r"\b[A-Z][A-Za-z0-9_]*\b", pattern))
    if len(variables) > _MAX_VARIABLES:
        warnings.append(f"Too many variables ({len(variables)}, max {_MAX_VARIABLES})")
        return QueryResult(atoms=[], grounding_time=0.0, solve_time=0.0, warnings=warnings)

    # ... rest of existing function
```

**Step 2: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS

**Step 3: Commit**

```bash
git add dashboard/backend/app/graphql/resolvers/query.py
git commit -m "$(cat <<'EOF'
feat(security): add input validation for ASP query patterns

Reject patterns > 500 chars, > 10 variables, or containing #include/
#script/#program meta-directives to limit abuse surface.
EOF
)"
```

---

### Task 13: Checkpoint Status Transition Validation

**Files:**
- Modify: `dashboard/backend/app/api/session_state.py:185-224`

**Step 1: Add status transition validation**

Add a transition map and validation to the `update_checkpoint` endpoint:

```python
# Valid checkpoint status transitions
VALID_TRANSITIONS: dict[str, set[str]] = {
    "not_started": {"in_progress"},
    "in_progress": {"pending_review", "tests_failed", "compile_failed", "tests_passed"},
    "pending_review": {"approved", "in_progress"},
    "tests_failed": {"in_progress"},
    "compile_failed": {"in_progress"},
    "tests_passed": {"pending_review", "in_progress"},
    "approved": set(),
}
```

In the `update_checkpoint` endpoint, add validation before calling `service.update_checkpoint()`:

```python
if body.status is not None:
    # Validate status transition
    cp_current = await service.get_checkpoint(session_id, phase)
    current_status = cp_current.status if cp_current else "not_started"
    allowed = VALID_TRANSITIONS.get(current_status, set())
    if body.status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid transition: {current_status} -> {body.status}. "
                   f"Allowed: {allowed or 'none (terminal state)'}",
        )
    kwargs["status"] = body.status
```

**Step 2: Run tests**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS (existing tests may need adjustments if they set statuses out of order)

**Step 3: Commit**

```bash
git add dashboard/backend/app/api/session_state.py
git commit -m "$(cat <<'EOF'
feat(security): validate checkpoint status transitions

Add transition map to prevent agents from skipping workflow phases.
Returns 400 for invalid transitions like not_started -> approved.
EOF
)"
```

---

### Task 14: Dependency Pinning

**Files:**
- Modify: `dashboard/backend/requirements.txt`

**Step 1: Pin dependencies**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && pip freeze > requirements-pinned.txt`

Review the output, then replace `requirements.txt` with exact versions.

**Step 2: Verify installation**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && pip install -r requirements.txt`
Expected: No errors, all packages at pinned versions

**Step 3: Commit**

```bash
git add dashboard/backend/requirements.txt
git commit -m "$(cat <<'EOF'
chore(security): pin all backend dependencies to exact versions

Pin dependencies for reproducible builds and supply chain security.
EOF
)"
```

---

### Task 15: Frontend XSS — Sanitize Mermaid SVG Output

**Files:**
- Modify: `dashboard/frontend/src/components/Editor/MarkdownPreview.tsx:30-33`
- Modify: `dashboard/frontend/package.json` (add dompurify)

**Context:** The `MermaidBlock` component renders mermaid diagrams by assigning `mermaid.render()` output directly to the DOM via unsafe assignment. While mermaid's own renderer performs some sanitization, SVG can still contain event handlers (`onload`, `onerror`) or embedded script elements if the mermaid code is crafted maliciously. Since the mermaid code comes from user-visible markdown files (potentially from session artifacts), this is an XSS vector.

**Step 1: Install DOMPurify**

Run: `cd /home/dev/projects/mistaber/dashboard/frontend && npm install dompurify && npm install -D @types/dompurify`

**Step 2: Sanitize SVG before DOM insertion**

In `MarkdownPreview.tsx`, add DOMPurify import at the top:

```typescript
import DOMPurify from "dompurify";
```

Then change the render callback (lines 30-33) to sanitize the SVG output through DOMPurify before assigning it to the container element. Use `DOMPurify.sanitize(svg, { USE_PROFILES: { svg: true, svgFilters: true }, ADD_TAGS: ["foreignObject"] })` to produce a safe SVG string, then assign that sanitized string to the container.

**Step 3: Run type check**

Run: `cd /home/dev/projects/mistaber/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 4: Run frontend tests**

Run: `cd /home/dev/projects/mistaber/dashboard/frontend && npx vitest run`
Expected: ALL PASS

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/Editor/MarkdownPreview.tsx dashboard/frontend/package.json dashboard/frontend/package-lock.json
git commit -m "$(cat <<'EOF'
fix(security): sanitize mermaid SVG output with DOMPurify

Prevent XSS via crafted mermaid diagrams by sanitizing the rendered
SVG through DOMPurify before DOM insertion.
EOF
)"
```

---

### Task 16: Frontend XSS — Escape D3 Tooltip Content

**Files:**
- Modify: `dashboard/frontend/src/components/ontology-visualizer/ForceGraph.tsx:260-270`

**Context:** The ontology graph tooltip uses D3's `.html()` method to render node labels, Hebrew names, and encoding notes. D3's `.html()` does NOT escape HTML entities. While the data originates from the backend (YAML files), a compromised or malicious encoding note could contain script payloads.

**Step 1: Replace `.html()` with safe DOM construction**

Change the tooltip rendering (lines 260-270). Replace the D3 `.html(interpolatedString)` call with safe DOM construction using D3's `.text()` (which auto-escapes) and `.append()` (which creates DOM elements safely):

```typescript
if (note || hebrew) {
  tooltip.selectAll("*").remove();
  tooltip.text("");
  tooltip.append("strong").text(d.label);
  if (hebrew)
    tooltip
      .append("span")
      .style("opacity", "0.7")
      .text(` (${hebrew})`);
  if (note) {
    tooltip.append("br");
    tooltip
      .append("span")
      .style("opacity", "0.8")
      .style("font-style", "italic")
      .text(note);
  }
  tooltip
    .style("left", `${event.offsetX + 12}px`)
    .style("top", `${event.offsetY - 10}px`)
    .style("opacity", "1");
}
```

**Step 2: Run type check**

Run: `cd /home/dev/projects/mistaber/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 3: Run frontend tests**

Run: `cd /home/dev/projects/mistaber/dashboard/frontend && npx vitest run`
Expected: ALL PASS

**Step 4: Commit**

```bash
git add dashboard/frontend/src/components/ontology-visualizer/ForceGraph.tsx
git commit -m "$(cat <<'EOF'
fix(security): escape D3 tooltip content to prevent XSS

Replace D3 .html() with .text() and .append() for tooltip rendering
in the ontology graph. Prevents XSS via crafted encoding notes or
Hebrew names containing HTML payloads.
EOF
)"
```

---

### Task 17: Final Verification & Lint

**Step 1: Run full backend test suite**

Run: `cd /home/dev/projects/mistaber/dashboard/backend && python -m pytest tests/ -v`
Expected: ALL PASS

**Step 2: Run ruff lint**

Run: `cd /home/dev/projects/mistaber && ruff check dashboard/backend/ --fix`
Expected: Clean or only auto-fixed issues

**Step 3: Run ruff format**

Run: `cd /home/dev/projects/mistaber && ruff format dashboard/backend/`
Expected: Files formatted

**Step 4: Run frontend type check**

Run: `cd /home/dev/projects/mistaber/dashboard/frontend && npx tsc --noEmit`
Expected: No errors (frontend changes are minimal — only if schema return types changed)

**Step 5: Commit any formatting fixes**

```bash
git add -A
git commit -m "style: fix lint and format issues from security hardening"
```

---

## Verification Checklist

After all tasks are complete, verify each finding is addressed:

### Round 1 (Critical)
- [ ] JWT_SECRET_KEY enforced at import time (no default)
- [ ] Command built as list (no shell interpolation)
- [ ] All GraphQL queries require auth (except health)
- [ ] All dangerous mutations require auth
- [ ] Shared terminal WebSocket requires token

### Round 2 (High)
- [ ] Security headers on all responses
- [ ] CORS locked to specific methods/headers
- [ ] Token expiry reduced to 1 day
- [ ] Rate limiting: safe IP detection, tighter limits, API coverage
- [ ] Branch name sanitization rejects `/`
- [ ] File content rejects symlinks
- [ ] Session test filenames validated
- [ ] DB echo disabled for PostgreSQL

### Round 2 (High) — Frontend
- [ ] Mermaid SVG sanitized with DOMPurify before DOM insertion
- [ ] D3 tooltip uses `.text()` / `.append()` instead of `.html()`

### Round 3 (Defense-in-Depth)
- [ ] ASP query input validated (length, variables, directives)
- [ ] Checkpoint status transitions enforced
- [ ] Dependencies pinned

### Not Vulnerable (confirmed)
- [ ] SQL injection: SQLAlchemy ORM only (zero raw SQL)
- [ ] XSS (general): React JSX auto-escaping covers all components except Mermaid/D3 (fixed above)
- [ ] Password storage: bcrypt with auto-salt
- [ ] CSRF: Not applicable (Bearer token auth)

### Deferred (documented)
- [ ] Token blacklist on logout (mitigated by 1-day expiry)
- [ ] GraphQL introspection control (low priority — schema is not secret)
- [ ] Audit logging (future enhancement)
