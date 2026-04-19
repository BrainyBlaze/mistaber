# Agent Plugin Layer & Per-Session API-Key Auth

**Status:** Design approved (2026-04-19). Awaiting implementation plan via `superpowers:writing-plans`.

**Scope:** This is spec #1 of two. It covers the agent-facing call layer (MCP server + slash commands + internal library) and the JWT→API-key auth swap for agent-facing routes. Spec #2 (to follow) will cover the frontend REST→GraphQL consolidation; that work is deliberately excluded from here.

---

## 1. Problem

### 1.1 Direct backend HTTP from agent skills and hooks

Today, Claude agents reach the Mistaber dashboard through two mechanisms:

- Skill prose instructs `python3 -c "from lib.mistaber_client import add_note; add_note(...)"` bash one-liners. Nine skills and 163 documented call-sites use this pattern.
- Hook scripts (`hooks/scripts/*.py`) import `mistaber_client` directly to enforce phase gates and log Sefaria fetches.

This means the agent's surface of "things it can do to the backend" is effectively unbounded — any skill author can add a new bash one-liner that reaches HTTP. There is no declared tool catalog and no clean way to scope permissions, audit calls, or version the surface.

### 1.2 JWT auth is the wrong fit for long-lived agents

Agents run for hours or days inside isolated containers. The backend mints a 24-hour JWT at session spawn (`main.py:326`) plus a 30-day refresh token. The library (`mistaber_client.py:182-225`) implements a 401→refresh→retry flow that stores the new access token in a **module-level global** (`_access_token_override`). This has three problems:

1. **Concurrency hazard.** Concurrent calls can race on the refresh, trampling each other's tokens.
2. **Complexity for no user benefit.** Human frontend benefits from refresh (minimizes re-login friction). An agent in a container does not — it already has secure env-var injection from the spawn flow.
3. **Session binding is indirect.** The JWT carries `sub=user_id`; session ownership is a separate DB lookup on every request (`_verify_ownership()` in `session_state.py:103`). A per-session credential collapses identity and authorization into one indexed lookup.

### 1.3 Ancillary debt surfaced during research

While mapping the above, we also found:

- `mistaber_client.update_status()` is missing — `finalize-commit.py:95` reaches into the private `_put()` to set session status.
- Zero rate limiting on session writes. `/api/auth/refresh` is the only throttled route.
- POST endpoints (`/notes`, `/source-chain`) accept no idempotency key — agent retries after network hiccups create duplicate entries.
- No API versioning prefix. Any breaking change to the agent surface ripples into every installed plugin environment.
- The library returns `None` on failure rather than raising — hooks depend on this, but it hides real errors from agents that would otherwise self-correct.

All five are folded into this spec as "bonus fixes" since we're already touching the adjacent code.

---

## 2. Goals and non-goals

### Goals

1. Agent calls to the dashboard go through a finite, declared tool catalog (MCP server + slash commands). No ad-hoc HTTP from skills or bash one-liners.
2. Agent HTTP calls are authenticated with a **per-session API key** minted at spawn, injected into container env, validated server-side via a single indexed lookup.
3. The existing `mistaber_client` library remains the single HTTP-speaking layer (used by the MCP server, slash command scripts, and hook scripts).
4. Hook scripts continue to work unchanged in structure (they still `import mistaber_client`); only the auth header and URL prefix change.
5. The human frontend auth path (`/graphql`, `/api/auth/*`, WebSocket terminals) is unchanged.
6. Bonus fixes from §1.3 land in the same PRs as the adjacent changes.

### Non-goals

- Frontend REST→GraphQL consolidation (spec #2).
- Wrapping engine-exec over HTTP (MCP tools call the local `mistaber` CLI; no backend hop).
- Multi-instance backend support. In-memory LRU is the chosen primitive for the rate limiter and idempotency cache. Switching to Redis is a future concern.
- API-key rotation. Keys live as long as the session. Rotation becomes relevant only when we have long-running (weeks+) sessions.
- Audit log UI for agent calls. Backend will emit structured log lines; visualization is out of scope.

---

## 3. Architecture

### 3.1 Diagram

```
┌────────────────────────────────────────────────────────────┐
│  Claude agent (inside session container)                   │
│  ────────────────────────────────                          │
│  • Invokes MCP tools autonomously                          │
│  • Human types slash commands                              │
│     │                              │                       │
│     ▼                              ▼                       │
│  MCP server (stdio)        /mistaber-* commands            │
│  servers/mcp_mistaber.py   commands/*.md                   │
│     │                              │                       │
│     └──────────────┬───────────────┘                       │
│                    ▼                                       │
└────────────────────┼───────────────────────────────────────┘
                     │
           ┌─────────▼──────────┐       ┌─────────────────┐
           │  mistaber_client   │ ◄──── │  Hook scripts   │
           │  (lib, internal)   │       │  (Python subp.) │
           │                    │       └─────────────────┘
           │  • HTTP transport  │
           │  • X-API-Key hdr   │
           │  • Typed wrappers  │
           └─────────┬──────────┘
                     │
               HTTPS (X-API-Key)
                     │
        ┌────────────▼──────────────────────────────┐
        │  Backend /api/v1/session/*                │
        │  require_session_key dep                  │
        │  Rate limiter + idempotency middleware    │
        └───────────────────────────────────────────┘
        (unchanged)  /graphql, /api/auth/* → JWT, for humans
```

### 3.2 Invariants

1. **Only the internal library speaks HTTP to the backend.** MCP tools, slash commands, and hooks never touch HTTP directly.
2. **Only the MCP server and the `mistaber` CLI run inside the agent's tool context.** The library is imported, never tool-visible.
3. **The per-session API key is read from `MISTABER_API_KEY` env on every call.** No module globals. No caching.
4. **Backend API routes for agents live under `/api/v1/`.** Human-facing routes and GraphQL are untouched.
5. **JWT stays for humans.** The spec adds API-key auth; it does not remove JWT.

### 3.3 Decision records

| Decision | Choice | Alternatives rejected | Why |
|---|---|---|---|
| Exposure shape | MCP server (primary) + ~5 slash commands | Slash-only; MCP-only with hooks shelled-out; Python-import-only | MCP matches ecosystem idioms; slash commands cover human-triggered ops; hooks stay simple |
| Auth model | Per-session API key, hashed in DB, auto-expires | Global static key; hybrid token; renamed JWT | Tightest blast radius; single indexed lookup combines identity and ownership |
| Engine exec | MCP wraps local `mistaber` CLI | Proxy through GraphQL resolvers; keep out of scope | Fast, offline-capable; dashboard doesn't need to observe every query |
| Rollout | 4 PRs with feature flag | One big PR; indefinite grace period | Each PR is safe to ship alone; flag supports rollback |
| Idempotency cache backend | In-memory LRU | Redis from day 1 | Single-instance backend today; LRU is adequate and simpler |
| Hashing | SHA-256 (hex) | bcrypt | API keys are high-entropy random; bcrypt slowness buys nothing |

---

## 4. Authentication lifecycle

### 4.1 Mint

On session spawn (in `main.py` around the current line 326 where the JWT is created today):

```python
plaintext, _ = session_api_key_service.mint(
    session_id=session.id,
    ttl=timedelta(days=30),
)
env["MISTABER_API_KEY"] = plaintext
env["MISTABER_SESSION_ID"] = str(session.id)
env["MISTABER_API_BASE"] = settings.api_base  # unchanged
# JWT mint and refresh-token mint are removed
```

`session_api_key_service.mint()` generates `secrets.token_urlsafe(32)` (~43 chars of URL-safe base64), SHA-256-hashes it, and inserts:

```sql
CREATE TABLE session_api_keys (
    id           SERIAL      PRIMARY KEY,
    session_id   UUID        NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    key_hash     VARCHAR(64) NOT NULL UNIQUE,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at   TIMESTAMPTZ,
    revoked_at   TIMESTAMPTZ,
    last_used_at TIMESTAMPTZ
);
CREATE INDEX idx_session_api_keys_hash    ON session_api_keys(key_hash);
CREATE INDEX idx_session_api_keys_session ON session_api_keys(session_id);
```

Plaintext is never stored. It lives only in container env and in `mistaber_client`'s stack frames.

### 4.2 Validate

A new FastAPI dependency replaces the trio `_extract_token() + _get_user_id() + _verify_ownership()`:

```python
async def require_session_key(
    session_id: UUID = Path(...),
    request: Request = ...,
    db: Session = Depends(get_db),
    background: BackgroundTasks = Depends(),
) -> SessionPrincipal:
    plaintext = request.headers.get("X-API-Key")
    if not plaintext:
        raise HTTPException(401, "missing X-API-Key")
    key_hash = hashlib.sha256(plaintext.encode()).hexdigest()
    row = db.execute(
        select(SessionApiKey).where(SessionApiKey.key_hash == key_hash)
    ).scalar_one_or_none()
    if row is None or row.revoked_at is not None:
        raise HTTPException(401, "invalid or revoked key")
    if row.expires_at and row.expires_at < datetime.utcnow():
        raise HTTPException(401, "key expired")
    if row.session_id != session_id:
        raise HTTPException(403, "key not for this session")
    background.add_task(_touch_last_used, db, row.id)
    return SessionPrincipal(session_id=row.session_id, key_id=row.id)
```

The key_hash → session_id binding is cryptographic. One indexed lookup replaces two DB round-trips (decode + ownership). Net ~30% fewer queries per agent request.

### 4.3 Lifecycle matrix

| Event | Effect |
|---|---|
| Session spawn | Mint + inject via env |
| Session delete | DB cascade removes key row → all future calls return 401 |
| Manual revoke | Set `revoked_at` → 401 on next call |
| Container rebuild / worktree restore | Session and key rows preserved → key still works |
| Idle session past `expires_at` | 401 on next call; a future reaper job can sweep rows |
| 401 seen by agent | Skill prose directs human to respawn the session |

### 4.4 What stays on JWT

- `/graphql` (human frontend)
- `/api/auth/refresh`, `/api/auth/revoke`
- WebSocket terminal `?token=` query param

---

## 5. Components

### 5.1 Internal library (`lib/mistaber_client.py`)

**Removed**

- `_access_token_override`, `_refresh_token_override` module globals.
- `_refresh_access_token()` and the 401→refresh→retry flow.
- `MISTABER_API_TOKEN`, `MISTABER_REFRESH_TOKEN` env handling.

**Added**

- `MISTABER_API_KEY` env read on every call (no caching).
- `X-API-Key` header on every request.
- `Idempotency-Key` header (UUIDv4 per call) on POSTs to `/notes` and `/source-chain`.
- 429 handling with exponential backoff (1s, 2s, 4s; max 3 retries).
- `MistaberClientError(status, message, hint)` exception class.
- `MISTABER_CLIENT_STRICT` env flag. When set (MCP server sets this), functions raise `MistaberClientError` instead of returning None on failure. When unset (hooks), silent-None default is preserved.
- `update_status(status)` wrapper that was missing.
- URL base rewritten from `/api/session/…` to `/api/v1/session/…`.

**Kept**

- All public function signatures (`get_state`, `get_checkpoint`, `update_checkpoint(**kwargs)`, `update_phase`, `log_source_fetch`, `add_note`, `update_complexity`, `update_metrics`, `update_dependencies`, `update_questions`, `is_connected`).
- Dual-mode HTTP transport (`requests` preferred, `urllib` fallback).
- Silent-None default.

Size: ~480 lines → ~380 lines.

### 5.2 MCP server (`servers/mcp_mistaber.py`)

Stdio MCP server. Registered via the plugin's `.mcp.json`:

```json
{
  "mcpServers": {
    "mistaber": {
      "type": "stdio",
      "command": "python3",
      "args": ["${CLAUDE_PLUGIN_ROOT}/servers/mcp_mistaber.py"]
    }
  }
}
```

Inherits env from the session container. Sets `MISTABER_CLIENT_STRICT=1` at startup so tool failures surface as structured errors.

**Tool catalog** (prefix `mcp__mistaber__`):

| Tool | R/W | Backs to |
|---|---|---|
| `session_get_state` | R | `GET /state` |
| `session_get_checkpoint` | R | `GET /checkpoint/{phase}` |
| `session_get_source_chain` | R | `GET /source-chain` |
| `session_get_notes` | R | `GET /notes` |
| `session_whoami` | R | (lib) — debug |
| `session_is_connected` | R | `GET /state` probe |
| `session_update_checkpoint` | W | `PUT /checkpoint/{phase}` |
| `session_update_phase` | W | `PUT /phase` |
| `session_update_status` | W | `PUT /status` (new wrapper) |
| `session_log_source_fetch` | W | `POST /source-chain` |
| `session_add_note` | W | `POST /notes` |
| `session_update_complexity` | W | `PUT /complexity` |
| `session_update_metrics` | W | `PUT /metrics` |
| `session_update_dependencies` | W | `PUT /dependencies` |
| `session_update_questions` | W | `PUT /questions` |
| `engine_query` | R | local `mistaber query` |
| `engine_analyze` | R | local `mistaber analyze` |
| `engine_explain` | R | local `mistaber explain` |
| `engine_compare` | R | local `mistaber compare` |
| `engine_machloket` | R | local `mistaber machloket` |
| `engine_health` | R | local — CLI + ontology dir present |
| `dsl_build` | W | local `python -m mistaber.dsl.build` |

Each tool is ~10 lines: parse args, call library, return dict. Engine tools resolve the ontology path from `MISTABER_WORKTREE` (set by the existing session-spawn flow that places each session in its own git worktree); fallback to the repo default if unset. Library exceptions are caught and returned as `{"ok": false, "error": str, "hint": str}`.

### 5.3 Slash commands (`commands/*.md`)

Five commands, each a markdown file with YAML frontmatter:

| Command | Purpose | Back-end |
|---|---|---|
| `/mistaber-status` | Pretty-print phase + checkpoints + blockers | `session_get_state` |
| `/mistaber-phase <phase>` | Jump to phase (admin / recovery) | `session_update_phase` |
| `/mistaber-notes [phase]` | List notes, optionally filtered | `session_get_notes` |
| `/mistaber-doctor` | Connectivity + CLI + ontology + permissions | `session_is_connected`, `engine_health`, `session_whoami` |
| `/mistaber-next` | "What should I do next?" — derives next DoD action | `session_get_state` + client-side logic |

Write-heavy ops that happen every few seconds (`add_note`, `log_source_fetch`, `update_checkpoint`) are **not** exposed as slash commands to avoid chat noise.

### 5.4 Backend additions

**New files**

- `app/db/migrations/XXXX_add_session_api_keys.py` — Alembic migration.
- `app/db/models/session_api_key.py` — SQLAlchemy model.
- `app/services/session_api_key_service.py` — `mint / revoke / get_by_hash`.
- `app/api/deps/session_key.py` — `require_session_key` dependency.
- `app/middleware/rate_limit.py` — token bucket per `(session_id, key_id)`.
- `app/middleware/idempotency.py` — LRU cache for POST idempotency.
- `app/api/v1/__init__.py` — aggregator that mounts session_state and future v1 routers.

**Modified files**

- `app/main.py` — mount routers under `/api/v1/`; register new middlewares; replace JWT mint with API-key mint at session spawn; inject `MISTABER_API_KEY` into container env.
- `app/api/session_state.py` — swap token+ownership trio for `Depends(require_session_key)` on all 14 routes; decorate POSTs with `idempotent`.

**Rate limiter**

- Applies only to `/api/v1/*` routes. Old `/api/session/*` routes (kept alive during PR #1–#3) are unchanged.
- Two conjunctive rules — both must pass for the request to proceed:
  - 60 req/min per `(session_id, key_id)` on all `/api/v1/session/{id}/*`.
  - 15 writes/sec per session across all PUT/POST.
- In-memory LRU, 1024 buckets. Returns 429 + `Retry-After`.

**Idempotency cache**

- Applies to POST `/notes` and `/source-chain`.
- Keyed on `(session_id, Idempotency-Key)`. Value: `(status_code, response_body)`. TTL 10 min.
- In-memory LRU. On hit, return without re-executing.

**JWT path** is unchanged.

### 5.5 Feature flag

`MISTABER_AUTH_MODE=api_key|jwt` is a backend env var that controls which dependency is applied to `/api/v1/session/*` routes:

- `api_key` (default once PR #3 ships) — routes use `require_session_key`.
- `jwt` (rollback path) — routes fall back to the legacy `_extract_token + _get_user_id + _verify_ownership` trio.

The old `/api/session/*` routes are untouched by this flag — they keep JWT auth throughout PRs #1–#3 and are removed entirely in PR #4, at which point the flag is also deleted. During PRs #1 and #2 the flag doesn't need to be set by operators; it becomes operationally relevant only when PR #3 ships.

---

## 6. Data flow examples

### 6.1 Agent logs a Sefaria fetch

```
1. Agent calls Sefaria MCP tool (sefaria_get_text).
2. sefaria-logger hook fires (PreToolUse).
3. Hook: `from lib.mistaber_client import log_source_fetch; log_source_fetch(...)`.
4. Library reads MISTABER_API_KEY from env, generates Idempotency-Key, POSTs /api/v1/session/{id}/source-chain with X-API-Key header.
5. Backend: require_session_key resolves key_hash → session row; rate limiter accepts; idempotency cache miss; handler writes row.
6. Response 201 → library returns dict → hook exits.
```

### 6.2 Agent reads its current phase

```
1. Skill prose: "use the session_get_state tool to confirm your phase".
2. Agent invokes mcp__mistaber__session_get_state().
3. MCP server calls mistaber_client.get_state() with strict mode on.
4. Library GET /api/v1/session/{id}/state with X-API-Key.
5. Backend: require_session_key; rate limiter; handler reads session row.
6. Response 200 → library returns dict → MCP tool returns dict → agent parses phase.
```

### 6.3 Human runs /mistaber-doctor

```
1. Human types /mistaber-doctor.
2. Command file executes: calls session_is_connected, engine_health, session_whoami in sequence.
3. Each tool returns {ok, ...}. Command formats a markdown status report.
4. Report rendered in chat.
```

---

## 7. Testing strategy

| Layer | What | Location |
|---|---|---|
| Unit | Library functions — stub HTTP, assert headers/URL/idempotency/retry | `marketplace/plugins/mistaber-skills/tests/test_client.py` |
| Unit | `session_api_key_service` — mint/revoke/lookup | `dashboard/backend/tests/unit/test_session_api_key_service.py` |
| Unit | `require_session_key` dep — missing/wrong/revoked/expired | `dashboard/backend/tests/unit/test_session_key_dep.py` |
| Unit | Rate limiter bucket overflow/refill | `dashboard/backend/tests/unit/test_rate_limit.py` |
| Unit | Idempotency cache hit/miss | `dashboard/backend/tests/unit/test_idempotency.py` |
| Integration | Full mint → MCP tool → library → backend → DB → read-back | `dashboard/backend/tests/integration/test_agent_api_key_flow.py` |
| Integration | Existing hooks unchanged structurally | `marketplace/plugins/mistaber-skills/tests/test_hook_integration.py` |
| Regression | JWT path on `/graphql` still works | existing `test_graphql_endpoint.py` |
| Security | Key-for-session-A fails on session-B (403) | `dashboard/backend/tests/integration/test_cross_session_isolation.py` |
| MCP | Tool catalog + stdio handshake + one round-trip | `marketplace/plugins/mistaber-skills/tests/test_mcp_server.py` |

Coverage target: every touched file meets the repo's current threshold or better.

---

## 8. Rollout

### PR #1 — Backend foundation

Alembic migration; `SessionApiKey` model; service; `require_session_key` dep; rate limiter and idempotency middleware wired in but flag-off. Old `/api/session/*` routes unchanged. Safe to deploy alone.

### PR #2 — Plugin layer

Library rewrite; MCP server; five slash commands; `.mcp.json` registration; tests. Zero production impact until PR #3 flips the mint flow.

### PR #3 — Session-spawn switch

`main.py` session-spawn mints API key instead of JWT; injects `MISTABER_API_KEY`. Backend mounts `/api/v1/session/*` behind the new dep. `MISTABER_AUTH_MODE` default flips to `api_key`. New sessions work immediately; any running old session container fails on its next HTTP call (expected) and prompts a respawn.

### PR #4 — Cleanup

Remove old `/api/session/*` routes. Remove JWT-mint calls from spawn flow. Delete `MISTABER_REFRESH_TOKEN` handling. Drop the feature flag. Ships only after one week of production traffic on PR #3 with no rollbacks.

---

## 9. Success criteria

- [ ] Agent container env carries no JWT. `MISTABER_API_TOKEN` and `MISTABER_REFRESH_TOKEN` are gone.
- [ ] Every call from `mistaber_client` carries `X-API-Key` and (POSTs) `Idempotency-Key`.
- [ ] All 14 session-state routes require a matching-session API key. Cross-session access returns 403.
- [ ] Claude agents complete a full 5-phase encoding cycle using only MCP tools and slash commands. Skills rewritten to drop bash one-liners.
- [ ] Hook scripts pass integration tests with no changes beyond the library rewrite.
- [ ] 429 appears under synthetic load at the documented thresholds and never under normal skill flow.
- [ ] Idempotency cache hit rate ≥ 99% under a synthetic retry storm within the 10-min window.
- [ ] MCP tool round-trip p95 ≤ 50 ms on localhost.

---

## 10. Open questions / future work

- **Key rotation.** Not needed today. If sessions ever run weeks or longer, add a rotation ceremony (mint new, return new plaintext, deprecate old with grace period).
- **Key reaper.** Today, expired rows accumulate until session deletion cascades. At current scale this is harmless; at 10× scale, add a nightly job.
- **Multi-instance backend.** Rate limiter and idempotency cache are in-memory LRU. When we horizontally scale, swap both for Redis and make it explicit in a follow-up spec.
- **Observability.** Backend emits structured log lines per agent request (`request_id`, `session_id`, `key_id`, endpoint, status, ms). A dashboard panel visualizing this is out of scope here.
- **Public API key endpoint.** No human-facing UI for minting keys manually. If operators need to issue keys for tooling outside a session, expose via the human frontend under JWT auth. Defer.
- **Spec #2: frontend consolidation.** The frontend `lib/api.ts` defines REST endpoints (`/query`, `/analyze`, `/ontology/worlds`, etc.) that do not exist on the backend. Every `useEngine.ts` consumer calls phantom endpoints. Spec #2 will confirm current behavior (broken / mocked / dev proxy) and migrate to GraphQL.
