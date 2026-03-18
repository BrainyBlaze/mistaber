# JWT Token Refresh & Silent Failure Fix

**Issue:** [#4](https://github.com/BrainyBlaze/mistaber/issues/4) — JWT token expires silently; agent calls fail without error.

**Root cause:** Access tokens expire after 24 hours. Sessions span days. The Python client swallows 401 errors. No refresh mechanism exists.

**Solution:** Standard refresh-token flow for both browser and agent clients, plus proper 401 handling.

## Architecture

### Token Lifecycle

```
Login/Session creation
  → access_token  (24h, used for every API call)
  → refresh_token (30d, stored in DB, revocable, used only to get new access tokens)

API call returns 401
  → client calls POST /api/auth/refresh with refresh_token
  → server validates refresh_token against DB
  → server returns new access_token + rotated refresh_token
  → client stores both new tokens, retries original request

Refresh also fails (token revoked or expired)
  → browser: clearAuth() → AuthGuard redirects to /auth
  → agent: log WARNING with specific reason, return False
```

### Refresh Token Storage

Refresh tokens are stored in a `refresh_tokens` table:

| Column | Type | Purpose |
|--------|------|---------|
| id | UUID | Primary key |
| user_id | FK → users | Owner |
| token_hash | string | SHA-256 hash (refresh tokens are high-entropy random strings — bcrypt's slowness provides no benefit here) |
| family | UUID | Token family ID for replay detection (see Security below) |
| expires_at | datetime | 30 days from creation |
| revoked | bool | Explicit revocation flag |
| created_at | datetime | Audit trail |

A user can have multiple active refresh tokens (one per client/device).

### Security Considerations

**Token hashing:** Refresh tokens use SHA-256, not bcrypt. Unlike passwords, refresh tokens are 256-bit random strings immune to dictionary attacks. A fast cryptographic hash suffices and avoids the performance cost of bcrypt on every refresh request.

**Rotation with replay detection:** Every refresh token belongs to a `family` (set on first issuance). On refresh, the server revokes the old token and issues a new one in the same family. If a revoked token is presented (indicating theft + replay), the server revokes *all* tokens in that family, forcing re-authentication.

**localStorage trade-off:** Both tokens are stored in localStorage. An httpOnly cookie would protect against XSS exfiltration of the refresh token, but complicates the architecture (CSRF protection, cross-origin issues for the agent client). Since the access token is already in localStorage, the refresh token adds no new attack surface. If the frontend is vulnerable to XSS, both tokens are exposed regardless.

**Rate limiting:** The refresh endpoint enforces a basic per-user rate limit (10 requests/minute) to prevent brute-force and DoS. Implemented as simple in-memory tracking — no external dependency needed.

## Backend Changes

### 1. `POST /api/auth/refresh` endpoint

**Location:** New router at `dashboard/backend/app/api/auth_routes.py`

**Request:**
```json
{ "refresh_token": "..." }
```

**Response (200):**
```json
{
  "access_token": "...",
  "refresh_token": "...",
  "expires_in": 86400
}
```

**Response (401):**
```json
{ "detail": "Refresh token expired or revoked" }
```

**Response (429):**
```json
{ "detail": "Too many refresh attempts" }
```

**Behavior:**
1. Hash the incoming token with SHA-256, look up in DB
2. If not found → 401
3. If found but revoked → **replay detected**: revoke all tokens in the same `family`, return 401
4. If found but expired → 401
5. Otherwise: revoke old token, issue new access token + new refresh token (same family), return both

### 2. `DELETE /api/auth/refresh` endpoint (logout/revocation)

Revokes all refresh tokens for the authenticated user. Called on explicit logout or session termination.

### 3. Login response changes

`login_user()` in `auth_service.py` currently returns `(user, token)`. Change to return `(user, access_token, refresh_token)`.

The GraphQL login mutation and any REST login endpoint return both tokens.

### 4. Refresh token model

New SQLAlchemy model `RefreshToken` in `app/db/models.py`. Migration via Alembic (auto-generated). Existing sessions without refresh tokens continue to work — the agent client treats a missing `MISTABER_REFRESH_TOKEN` as "refresh unavailable" and falls back to WARNING-level logging on 401.

### 5. Security utility additions

In `app/utils/security.py`:
- `create_refresh_token(user_id) -> (raw_token, hashed_token)` — generate a `secrets.token_urlsafe(32)`, return raw value (for client) and SHA-256 hex digest (for DB)
- `hash_refresh_token(raw_token) -> str` — SHA-256 hex digest for lookup
- New constant: `REFRESH_TOKEN_EXPIRE_DAYS = 30`

### 6. Session termination cleanup

When a session is deleted (via `deleteSession` mutation), revoke all refresh tokens issued for that session's agent. The session creation resolver stores the refresh token's `family` ID on the session record for targeted revocation.

## Frontend Changes

### 1. `graphql-client.ts` — 401 interception

The `graphql-request` library throws a `ClientError` with HTTP status on non-200 responses. The backend's auth middleware returns HTTP 401 before reaching the GraphQL layer, so this surfaces as a `ClientError` with `response.status === 401`.

Wrap `executeQuery` to detect this. On 401:
1. If a refresh is already in flight, await its promise (shared across concurrent callers)
2. Otherwise, call `POST /api/auth/refresh` with stored refresh token
3. On success: update `authStore` with new tokens, retry original query
4. On failure: call `clearAuth()` — `AuthGuard` redirects to `/auth`

**Concurrent refresh pattern:** A module-level `let refreshPromise: Promise<boolean> | null = null`. The first 401 sets it; subsequent 401s await the same promise. The promise resolves with `true` (retry) or `false` (give up). Reset to `null` after resolution.

### 2. `authStore.ts` — store refresh token

Add `refreshToken: string | null` to the store. Update `setAuth(token, refreshToken, user)` and `clearAuth()` accordingly. Persisted in localStorage via the existing `persist` middleware.

### 3. Login flow

Update login components to store both tokens from the mutation response.

## Agent Client Changes (`mistaber_client.py`)

### 1. Environment variables

- `MISTABER_API_TOKEN` — access token (existing)
- `MISTABER_REFRESH_TOKEN` — refresh token (new, set at session creation)

### 2. Unified request handler with 401 detection

Refactor the three separate `_get`, `_put`, `_post` helpers into a unified `_request(method, path, data)` that handles 401 → refresh → retry:

```python
def _request(method, path, data=None):
    """Perform an HTTP request with automatic token refresh on 401."""
    url = _url(path)
    if url is None:
        return None

    response = _raw_request(method, url, data)

    if _is_401(response):
        if _refresh_access_token():
            response = _raw_request(method, url, data)
        else:
            logger.warning(
                "JWT token expired and refresh failed — "
                "dashboard updates will not be recorded. "
                "Create a new session to get fresh tokens."
            )
            return None

    return _parse_response(response)
```

The existing `_get`, `_put`, `_post` become thin wrappers: `return _request("GET", path)`, etc.

`_raw_request` returns the raw response object (not parsed JSON) so `_is_401` can check the status code. `_parse_response` handles JSON parsing and error logging.

### 3. `_refresh_access_token()` implementation

```python
_access_token_override: str | None = None
_refresh_token_override: str | None = None

def _refresh_access_token() -> bool:
    """Exchange refresh token for new access + refresh tokens."""
    global _access_token_override, _refresh_token_override

    refresh_token = _refresh_token_override or os.environ.get("MISTABER_REFRESH_TOKEN")
    if not refresh_token:
        logger.warning("MISTABER_REFRESH_TOKEN not set — cannot refresh")
        return False

    url = f"{_api_base()}/api/auth/refresh"
    # POST directly (not through _request, to avoid recursion)
    body = json.dumps({"refresh_token": refresh_token}).encode()
    resp = _raw_request("POST", url, body, use_override_headers=False)

    if resp is None or _is_error(resp):
        return False

    data = _parse_response(resp)
    _access_token_override = data["access_token"]
    _refresh_token_override = data["refresh_token"]  # store rotated token
    return True
```

**Key detail:** Both the new access token AND the rotated refresh token are stored in module-level variables. Without storing the rotated refresh token, the next refresh attempt would use the old (now-revoked) token and fail.

### 4. `_headers()` updated

```python
def _headers() -> dict[str, str]:
    token = _access_token_override or _api_token()
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers
```

### 5. `is_connected()` — diagnostic logging

Keeps the `bool` return type for backward compatibility. Logs specific failure reasons:

```python
def is_connected() -> bool:
    """Check API reachability. Logs specific failure reason."""
    if not _session_id():
        logger.warning("MISTABER_SESSION_ID not set")
        return False
    if not (_access_token_override or _api_token()):
        logger.warning("MISTABER_API_TOKEN not set")
        return False
    state = get_state()
    if state is None:
        logger.warning("Dashboard API unreachable or token invalid")
        return False
    return True
```

### 6. Logging upgrade

Change all `logger.debug` calls on HTTP errors to `logger.warning`. Silent failures are the root cause of this issue.

## Session Creation Flow

When the dashboard creates a session (via `createSession` mutation):
1. Generate access token + refresh token for the session's user
2. Store refresh token hash and family ID in DB
3. Store family ID on the session record (for targeted revocation on session delete)
4. Inject both as env vars into the agent container:
   - `MISTABER_API_TOKEN=<access_token>`
   - `MISTABER_REFRESH_TOKEN=<refresh_token>`

## Files to Modify

| File | Change |
|------|--------|
| `dashboard/backend/app/utils/security.py` | Add `create_refresh_token()`, `hash_refresh_token()`, `REFRESH_TOKEN_EXPIRE_DAYS` |
| `dashboard/backend/app/db/models.py` | Add `RefreshToken` model |
| `dashboard/backend/app/services/auth_service.py` | Update `login_user()` return; add `refresh_access_token()`, `revoke_user_tokens()` |
| `dashboard/backend/app/graphql/resolvers/auth.py` | Update login mutation response |
| `dashboard/backend/app/graphql/types/auth.py` | Add `refresh_token` to login response type |
| `dashboard/backend/app/graphql/resolvers/session.py` | Inject refresh token on session creation; revoke on session deletion |
| `dashboard/frontend/src/stores/authStore.ts` | Add `refreshToken` field |
| `dashboard/frontend/src/lib/graphql-client.ts` | Add 401 → refresh → retry with shared promise |
| `marketplace/plugins/mistaber-skills/lib/mistaber_client.py` | Unified `_request()`, 401 detection, auto-refresh, WARNING logging |

## Files to Create

| File | Purpose |
|------|---------|
| `dashboard/backend/app/api/auth_routes.py` | `POST /api/auth/refresh` and `DELETE /api/auth/refresh` endpoints |
| Alembic migration (auto-generated) | `refresh_tokens` table |

## Testing

- **Backend:** Refresh with valid token returns new pair. Expired token returns 401. Revoked token triggers family-wide revocation. Rate limit returns 429 after 10 requests/minute. Logout revokes all user tokens.
- **Frontend:** 401 triggers refresh and retries query. Concurrent 401s share one refresh call. Failed refresh calls `clearAuth()`.
- **Agent client:** 401 → auto-refresh → retry succeeds. Rotated refresh token is used for subsequent refreshes. Missing `MISTABER_REFRESH_TOKEN` logs WARNING. `is_connected()` reports specific failure reason.

## Migration Path

Existing sessions created before this change have no `MISTABER_REFRESH_TOKEN` env var. The agent client handles this gracefully: on 401, it attempts refresh, finds no refresh token, logs a WARNING, and returns `False`. Users must create new sessions to get refresh tokens. No data migration is needed — the `refresh_tokens` table starts empty.
