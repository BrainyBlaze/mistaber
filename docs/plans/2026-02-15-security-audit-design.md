# Security Audit Design: Mistaber Dashboard

**Date:** 2026-02-15
**Deployment:** Public-facing (DigitalOcean)
**Approach:** Fix-Forward in 3 priority rounds

## Findings Summary

| Severity | Count | Description |
|----------|-------|-------------|
| Critical | 3 | JWT default secret, command injection, unauthenticated WebSocket shell |
| High | 9 | Unauthenticated GraphQL, long token expiry, path traversal, branch name injection, **Mermaid SVG XSS, D3 tooltip XSS** |
| Medium | 14 | Security headers, CORS, rate limiting, token blacklist, status validation |
| Low/Info | 2 | Pagination, WebSocket token in query params |
| **Total** | **28** | |

## Post-Audit v1.2 Fixes

Two additional issues found during validation review (commit `6fe969f`):

1. **[Medium] JWT validation in GraphQL context** — `get_context()` now decodes and validates JWT signature/expiry before exposing the token to resolvers. Previously any non-empty Bearer value passed `info.context.get("token")` checks.

2. **[Medium] Path containment checks** — Replaced all `str().startswith()` path containment checks with `Path.is_relative_to()` across 3 files (6 locations). Prevents sibling-directory bypass (e.g., `/repo` vs `/repo-backup`).

## Round 1: Critical Fixes (Must-Fix Before Public)

### 1.1 JWT Secret Enforcement

**File:** `dashboard/backend/app/utils/security.py:13-21`

Remove hardcoded `_DEFAULT_SECRET` fallback. Always require `JWT_SECRET_KEY` env var with minimum 32 characters. Fail at import time if not set.

Current:
```python
_DEFAULT_SECRET = "mistaber-dev-secret-change-in-production"
SECRET_KEY = os.getenv("JWT_SECRET_KEY", _DEFAULT_SECRET)
```

Change to:
```python
SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "")
if len(SECRET_KEY) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be set and >= 32 characters. "
        "Generate one with: openssl rand -hex 32"
    )
```

**Risk mitigated:** Complete authentication bypass via forged tokens.

### 1.2 Command Injection in Terminal Manager

**Files:**
- `dashboard/backend/app/main.py:283-303`
- `dashboard/backend/app/services/terminal_manager.py:73-126`

The `claude_session_id` is interpolated into an f-string passed to `bash -c`. While it comes from filesystem filenames (not direct user input), a malicious filename in `.claude/projects/` could inject shell commands.

**Changes:**
1. Refactor `TerminalManager.create_attach()` to accept `command` as either a string or a list
2. When a list is provided, use `subprocess.Popen(cmd, ...)` directly (no `bash -c` wrapper)
3. In `main.py`, build the Claude command as a list:
   ```python
   claude_cmd = ["claude", "--dangerously-skip-permissions"]
   if claude_session_id:
       claude_cmd.extend(["--resume", claude_session_id])
   ```

**Risk mitigated:** Remote code execution via crafted filesystem entries.

### 1.3 Authentication on All GraphQL Endpoints

**File:** `dashboard/backend/app/graphql/schema.py` + all resolvers

Currently unauthenticated:
- `predicates`, `predicate` -- ontology structure
- `ontology_files`, `file_content` -- read source files from disk
- `ontology_graph`, `ontology_sort`, `ontology_predicate_node` -- full graph
- `coverage`, `corpus_coverage` -- encoding progress
- `sefaria_text` -- external API proxy
- `execute_query`, `execute_file`, `explain_atom` -- execute ASP solver
- `run_session_test` -- execute subprocess commands
- `session_tests` -- list session test files

**Change:** Add auth check helper and apply to every resolver. Pattern:
```python
@strawberry.field
def predicates(self, info: Info, ...) -> List[Predicate]:
    if not info.context.get("token"):
        return []
    return get_predicates(...)
```

For mutations (`execute_query`, `execute_file`, `explain_atom`, `run_session_test`), raise `GraphQLError("Authentication required")` for unauthenticated requests.

Keep `health` query and `login`/`register` mutations public.

**Risk mitigated:** Unauthenticated file reads, ASP query execution, and subprocess execution.

### 1.4 Shared Terminal WebSocket Authentication

**File:** `dashboard/backend/app/main.py:157-168`

The `/ws/terminal` endpoint has zero authentication. Anyone reaching the server gets a bash shell.

**Change:** Require `?token=...` query param and verify with `get_user_from_token()`, same pattern as `/ws/terminal/{session_id}`.

**Risk mitigated:** Unauthenticated remote shell access.

## Round 2: High-Severity Hardening

### 2.1 Security Headers Middleware

**New file:** `dashboard/backend/app/middleware/security_headers.py`

Add standard security headers to all responses:
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `X-XSS-Protection: 0`

Register in `main.py` before CORS middleware.

### 2.2 CORS Lockdown

**File:** `dashboard/backend/app/main.py:85-91`

Change from:
```python
allow_methods=["*"],
allow_headers=["*"],
```
To:
```python
allow_methods=["GET", "POST", "OPTIONS"],
allow_headers=["Content-Type", "Authorization"],
max_age=3600,
```

### 2.3 Token Expiry Reduction

**File:** `dashboard/backend/app/utils/security.py:23`

Change `ACCESS_TOKEN_EXPIRE_DAYS = 7` to `ACCESS_TOKEN_EXPIRE_DAYS = 1`.

The frontend already detects expired tokens and forces re-login via `isTokenValid()` in `authStore.ts`.

### 2.4 Rate Limiting Improvements

**File:** `dashboard/backend/app/middleware/rate_limit.py`

Changes:
1. **Fix IP detection:** Don't blindly trust `X-Real-IP`. Use `X-Forwarded-For` only when behind a known reverse proxy (check `TRUSTED_PROXY` env var), otherwise use `request.client.host`.
2. **Tighten login:** Change from 5/minute to 3 per 5 minutes.
3. **Tighten register:** Change from 3/minute to 2 per 10 minutes.
4. **Add rate limit to REST API:** Currently only covers `/graphql`. Extend to `/api/` prefix.

### 2.5 Path Traversal Hardening

**File:** `dashboard/backend/app/services/git_service.py:68-79`

Remove `/` from allowed characters in `_sanitize_branch_name()`:
```python
def _sanitize_branch_name(name: str) -> str:
    name = re.sub(r"[\s:]+", "_", name)
    name = re.sub(r"[^\w\-.]", "", name)  # removed /
    name = name.lstrip(".")
    name = name.strip("_")
    return name or "session"
```

**File:** `dashboard/backend/app/graphql/resolvers/files.py:227-259`

Add symlink rejection in `get_file_content()`:
```python
# After resolve(), check no symlinks in chain
for parent in file_path.parents:
    if parent == REPO_ROOT.resolve():
        break
    if parent.is_symlink():
        return None
```

### 2.6 Filename Validation in Session Tests

**File:** `dashboard/backend/app/graphql/resolvers/session_tests.py:176-278`

Add filename validation before path construction:
```python
# Reject filenames with path separators or traversal
if "/" in filename or "\\" in filename or ".." in filename or filename.startswith("."):
    return SessionTestResult(passed=False, ..., error="Invalid filename")
```

### 2.7 DB Echo Guard

**File:** `dashboard/backend/app/db/database.py:38-41`

Prevent `DB_ECHO=true` when using PostgreSQL (production):
```python
db_echo = os.getenv("DB_ECHO", "").lower() == "true"
if db_echo and "postgresql" in DATABASE_URL:
    db_echo = False
    logger.warning("DB_ECHO disabled for PostgreSQL (production safety)")
```

## Round 3: Defense-in-Depth

### 3.1 GraphQL Introspection Control

**File:** `dashboard/backend/app/graphql/schema.py`

Disable introspection for unauthenticated requests using a Strawberry schema extension. This prevents attackers from enumerating the API surface.

### 3.2 ASP Query Input Validation

**File:** `dashboard/backend/app/graphql/resolvers/query.py`

Add basic validation for `execute_query` pattern:
- Max length: 500 characters
- Max variables: 10
- Reject `#include`, `#script`, and other meta-directives

### 3.3 Checkpoint Status Transition Validation

**File:** `dashboard/backend/app/api/session_state.py`

Add valid transition map to prevent agents from skipping phases:
```python
VALID_TRANSITIONS = {
    "not_started": {"in_progress"},
    "in_progress": {"pending_review", "tests_failed", "compile_failed"},
    "pending_review": {"approved", "in_progress"},
    "tests_failed": {"in_progress"},
    "compile_failed": {"in_progress"},
    "approved": set(),
}
```

### 3.4 Token Blacklist (Future Enhancement)

On logout, record token's `jti` in a blacklist table. Check against blacklist on every request. Mitigated in the short term by reducing token expiry to 24h (Round 2).

### 3.5 `--dangerously-skip-permissions` Documentation

**File:** `dashboard/backend/app/main.py:286-288`

Add comment documenting the security boundary:
```python
# SECURITY NOTE: --dangerously-skip-permissions is intentional.
# Claude agents require unrestricted filesystem access within their
# isolated git worktree. Security boundary: Docker container +
# worktree isolation + per-user auth on WebSocket endpoint.
```

### 3.6 Dependency Pinning

**File:** `dashboard/backend/requirements.txt`

Pin all dependencies to exact versions for reproducible builds. Run `pip freeze` to capture current working versions.

### 3.7 Audit Logging (Documented TODO)

Add structured logging for security events. Not implementing in this round, but document requirements:
- Login success/failure (IP, username, timestamp)
- Session creation/deletion
- File content access
- Test execution
- Checkpoint status changes

## Database Security Assessment

### SQL Injection: Not Vulnerable
All queries use SQLAlchemy ORM with parameterized statements. Zero raw SQL in the codebase.

### Password Storage: Secure
Uses bcrypt with auto-generated salt (industry standard).

### Data at Rest: Secure
DigitalOcean managed PostgreSQL provides encryption at rest by default.

## Frontend Security Assessment

### Token Storage
JWT stored in `localStorage` via Zustand `persist` middleware. Standard for SPAs. XSS risk mitigated by CSP headers (Round 2) and React's default escaping.

### XSS Protection
- Zero usage of React's unsafe HTML injection APIs in the codebase
- All user content rendered through React's JSX (auto-escaped)
- File content displayed in `<pre>` tags (auto-escaped)
- Email service uses `html.escape()` for all user inputs

### CSRF Protection
Not applicable for Bearer token auth (tokens not sent automatically by browser like cookies). CORS restrictions in Round 2 provide additional protection.

### Route Protection
Frontend has `ProtectedRoute` wrapper that checks auth state. Backend independently verifies tokens on every request (defense in depth).

## Files to Modify

### Round 1 (Critical)
1. `dashboard/backend/app/utils/security.py` -- JWT secret enforcement
2. `dashboard/backend/app/main.py` -- command list, shared terminal auth, documentation
3. `dashboard/backend/app/services/terminal_manager.py` -- accept command as list
4. `dashboard/backend/app/graphql/schema.py` -- auth checks on all resolvers
5. `dashboard/backend/app/graphql/resolvers/query.py` -- auth check
6. `dashboard/backend/app/graphql/resolvers/files.py` -- auth check
7. `dashboard/backend/app/graphql/resolvers/ontology.py` -- auth check
8. `dashboard/backend/app/graphql/resolvers/corpus.py` -- auth check
9. `dashboard/backend/app/graphql/resolvers/coverage.py` -- auth check
10. `dashboard/backend/app/graphql/resolvers/sefaria.py` -- auth check
11. `dashboard/backend/app/graphql/resolvers/session_tests.py` -- auth check

### Round 2 (High)
12. `dashboard/backend/app/middleware/security_headers.py` -- new file
13. `dashboard/backend/app/middleware/rate_limit.py` -- improvements
14. `dashboard/backend/app/services/git_service.py` -- branch name sanitization
15. `dashboard/backend/app/db/database.py` -- DB echo guard

### Round 3 (Defense-in-Depth)
16. `dashboard/backend/app/api/session_state.py` -- status transitions
17. `dashboard/backend/requirements.txt` -- pin versions
