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
- POST endpoints (`/notes`, `/source-chain`) accept no idempotency key — library-level retries after transient failures can create duplicate writes when the original request landed server-side but the response was lost.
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
| Auth model | Per-session API key, hashed in DB, scoped to session lifetime via cascade-on-delete | Global static key; hybrid token; renamed JWT | Tightest blast radius; single indexed lookup combines identity and ownership |
| Engine exec | MCP wraps local `mistaber` CLI | Proxy through GraphQL resolvers; keep out of scope | Fast, offline-capable; dashboard doesn't need to observe every query |
| Rollout | 4 PRs with feature flag | One big PR; indefinite grace period | Each PR is safe to ship alone; flag supports rollback |
| Idempotency cache backend | In-memory LRU | Redis from day 1 | Single-instance backend today; LRU is adequate and simpler |
| Hashing | SHA-256 (hex) | bcrypt | API keys are high-entropy random; bcrypt slowness buys nothing |

---

## 4. Authentication lifecycle

### 4.1 Mint

On session spawn (in `dashboard/backend/app/main.py` around the current line 326–350 where JWT and refresh tokens are created today):

```python
# session.id is str (VARCHAR(36)); match the repo's existing type everywhere.
plaintext, _ = await session_api_key_service.mint(
    db,
    session_id=str(session.id),
    ttl=None,   # default: key lives as long as the session row
)
session_env = {
    "MISTABER_SESSION_ID": session_id,
    "MISTABER_API_KEY":    plaintext,
    "MISTABER_API_BASE":   os.environ.get("MISTABER_API_BASE", "http://localhost:8001"),
    "WORKTREE_PATH":       worktree_path or "",
}
# MISTABER_API_TOKEN and MISTABER_REFRESH_TOKEN removed in PR #3
```

Default TTL is **None** — keys live as long as the session row and are removed via `ON DELETE CASCADE` when the session is deleted. The `expires_at` column is kept nullable to support explicit admin-set TTLs in the future (e.g. for leaked-key rotation scenarios) but is not populated by the spawn flow. This resolves the TTL question raised in review: there is one default, and it is "lifetime of the session".

`session_api_key_service.mint()` generates `secrets.token_urlsafe(32)` (~43 chars of URL-safe base64), SHA-256-hashes it, and inserts:

```sql
-- session_id is VARCHAR(36) to match sessions.id (VARCHAR(36) in initial_schema.py:38
-- and Mapped[str] = mapped_column(String(36), ...) in app/db/models.py:74).
CREATE TABLE session_api_keys (
    id           SERIAL       PRIMARY KEY,
    session_id   VARCHAR(36)  NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    key_hash     VARCHAR(64)  NOT NULL UNIQUE,
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    expires_at   TIMESTAMPTZ,
    revoked_at   TIMESTAMPTZ,
    last_used_at TIMESTAMPTZ
);
-- Index names follow the repo's existing Alembic convention (op.f("ix_<table>_<col>")).
CREATE INDEX ix_session_api_keys_session_id ON session_api_keys(session_id);
-- key_hash uniqueness is enforced via a unique index (no separate column-level unique).
```

Plaintext is never stored. It lives only in container env and in `mistaber_client`'s stack frames.

### 4.2 Validate

A new FastAPI dependency replaces the trio `_extract_token() + _get_user_id() + _verify_ownership()`. The backend is async (`AsyncSession` from `dashboard/backend/app/db/database.py:59`), so the dependency and service helpers are too. The `last_used_at` touch opens its **own** short-lived `AsyncSessionLocal()` because the request-scoped session is closed by the time a `BackgroundTasks` callback runs.

```python
# app/api/deps/session_key.py
# session_id is str (matches sessions.id — String(36) — throughout the codebase).
async def require_session_key(
    session_id: str = Path(...),
    request: Request = None,
    db: AsyncSession = Depends(get_db),
    background: BackgroundTasks = None,
) -> SessionPrincipal:
    plaintext = request.headers.get("X-API-Key")
    if not plaintext:
        raise HTTPException(401, "missing X-API-Key")
    key_hash = hashlib.sha256(plaintext.encode()).hexdigest()
    result = await db.execute(
        select(SessionApiKey).where(SessionApiKey.key_hash == key_hash)
    )
    row = result.scalar_one_or_none()
    if row is None or row.revoked_at is not None:
        raise HTTPException(401, "invalid or revoked key")
    if row.expires_at and row.expires_at < datetime.utcnow():
        raise HTTPException(401, "key expired")
    if row.session_id != session_id:
        raise HTTPException(403, "key not for this session")
    background.add_task(_touch_last_used, row.id)   # opens its own session
    return SessionPrincipal(session_id=row.session_id, key_id=row.id)


async def _touch_last_used(key_id: int) -> None:
    async with AsyncSessionLocal() as s:
        await s.execute(
            update(SessionApiKey)
            .where(SessionApiKey.id == key_id)
            .values(last_used_at=datetime.utcnow())
        )
        await s.commit()
```

The `key_hash → session_id` binding is cryptographic. One indexed lookup replaces two DB round-trips (decode + ownership). Net ~30% fewer queries per agent request.

### 4.3 Lifecycle matrix

| Event | Effect |
|---|---|
| Session spawn | Mint + inject via env |
| Session delete | DB cascade removes key row → all future calls return 401 |
| Manual revoke | Set `revoked_at` → 401 on next call |
| Container rebuild / worktree restore | Session and key rows preserved → key still works |
| `expires_at` set and elapsed (admin TTL only; default `None`) | 401 on next call; a future reaper job can sweep rows |
| 401 seen by agent | Skill prose directs human to respawn the session |

### 4.4 What stays on JWT

- `/graphql` (human frontend)
- `/api/auth/refresh`, `/api/auth/revoke`
- WebSocket terminal `?token=` query param

---

## 5. Components

### 5.1 Internal library (`lib/mistaber_client.py`)

**Removed (post-transition — see "Transition mode" below for PR #2 state)**

- `_access_token_override`, `_refresh_token_override` module globals (removed in PR #2).
- `_refresh_access_token()` and the 401→refresh→retry flow (removed in PR #2).
- `MISTABER_API_TOKEN`, `MISTABER_REFRESH_TOKEN` env handling (removed in PR #4 — kept as a read-only fallback in PRs #2–#3 to support dual-stack transition).

**Added**

- `MISTABER_API_KEY` env read on every call (no caching).
- `X-API-Key` header on every request.
- **Two-layer idempotency on POSTs to `/notes` and `/source-chain`:**
  - (a) **Caller-supplied key (optional)** — `add_note()` and `log_source_fetch()` accept a new keyword argument `idempotency_key: str | None = None`. Same MCP tools accept the same argument. Callers with logical-retry needs (e.g. a hook that re-invokes on timeout) pass a stable key they compute; repeated invocations collapse to one server row.
  - (b) **Library-retry key (automatic)** — if the caller does not pass a key, the library generates a UUIDv4 **per call**. This key is reused across the library's internal 5xx/429 retry attempts within that same call, so a retry after the server already wrote the row (but the response was lost) is idempotent.
  - The library no longer claims to dedupe caller-level re-invocations by default; it only solves the HTTP-retry case unless the caller supplies a key. The problem statement in §1.3 has been narrowed to match.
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

**Transition mode (PRs #2–#3)**

PR #2 ships the rewritten library to plugin marketplace users. At that moment, no backend has yet mounted `/api/v1/session/*` — the spawn flow still injects `MISTABER_API_TOKEN` (JWT) and the live routes are still `/api/session/*`. A library that hard-switched to `X-API-Key` + `/api/v1/` on PR #2 would break every running session. Finding #1 in review caught this: **"zero production impact" was wrong.**

To make PR #2 actually shippable alone, the library goes through a short dual-stack phase:

```python
def _auth_header_and_url(path: str) -> tuple[dict, str]:
    sid = os.environ["MISTABER_SESSION_ID"]
    if key := os.environ.get("MISTABER_API_KEY"):
        return ({"X-API-Key": key}, f"{_api_base()}/api/v1/session/{sid}{path}")
    if tok := os.environ.get("MISTABER_API_TOKEN"):
        warnings.warn("MISTABER_API_TOKEN is deprecated; expect MISTABER_API_KEY after PR #3",
                      DeprecationWarning, stacklevel=2)
        return ({"Authorization": f"Bearer {tok}"}, f"{_api_base()}/api/session/{sid}{path}")
    raise MistaberClientError("neither MISTABER_API_KEY nor MISTABER_API_TOKEN is set")
```

- If `MISTABER_API_KEY` is present (post PR #3 spawn), use new path + `X-API-Key`.
- Else if `MISTABER_API_TOKEN` is present (pre PR #3 spawn, or PR #3 rolled back), fall back to old path + `Bearer`, log a deprecation warning.
- Else raise — the session env is misconfigured.

Critically, the dual-stack client does **not** carry the old 401→refresh flow. If a `Bearer`-auth request returns 401 in the transition window, it fails cleanly; the refresh flow is gone from day one of PR #2. The user's 24-hour JWT window is short enough that a session in the transition period won't hit a natural expiration before the rollout completes; in the extremely unlikely case it does, a human respawn is the remedy.

**PR #4 removes** the `MISTABER_API_TOKEN` branch and the deprecation warning. The library becomes API-key-only.

This is the piece of the plan that makes `MISTABER_AUTH_MODE=jwt` a real rollback button: if PR #3 is reverted in-place (backend reverts spawn flow + remounts legacy routes with JWT), the library running in any existing session container picks up the old env vars and routes automatically. Without the dual-stack client, the "rollback" is fiction.

### 5.2 MCP server (`servers/mcp_mistaber.py`)

Stdio MCP server. **Registered in the repo-root `.mcp.json`** (`/home/dev/projects/mistaber/.mcp.json`), alongside the existing `sefaria-developers` and `sefaria-texts` entries:

```json
{
  "mcpServers": {
    "sefaria-developers": { ... },
    "sefaria-texts": { ... },
    "mistaber": {
      "type": "stdio",
      "command": "python3",
      "args": ["marketplace/plugins/mistaber-skills/servers/mcp_mistaber.py"]
    }
  }
}
```

**Why repo-root instead of plugin-local?** T2.0's probe verified that Claude Code does NOT auto-discover plugin-local `.mcp.json` files in a mistaber-skills-style repo layout (the plugin isn't marketplace-installed; it's developed in-tree). The repo-root file is auto-loaded for the current project and, crucially, `git_service.py:166` copies it into every session worktree — so any session container spawned from this repo inherits the server registration without further wiring. The path `marketplace/plugins/mistaber-skills/servers/mcp_mistaber.py` is relative; Claude Code resolves it from the project root containing the `.mcp.json`.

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

Each tool is ~10 lines: parse args, call library, return dict. Engine tools resolve the ontology path from `WORKTREE_PATH` (the env var the existing spawn flow injects at `main.py:350`, and the same var every current hook script reads — e.g. `encoding-guard.py:102`, `checkpoint-enforcement.py:218`, `path-validator.py:163`). Fallback to the repo default if unset. Library exceptions are caught and returned as `{"ok": false, "error": str, "hint": str}`.

**MCP registration — plugin-local, not repo-root.** A new file `marketplace/plugins/mistaber-skills/.mcp.json` declares the server. The plugin is installed via the Claude Code marketplace, so Claude Code picks up the MCP server automatically when the plugin is active. This is **distinct from** the repo-root `.mcp.json` that `git_service.py:166` copies into each worktree — that file is for project-scoped external MCP servers (`sefaria-texts`, `sefaria-developers`) and does not need to contain the `mistaber` server. The plugin's own `.mcp.json` travels via plugin install; no worktree copy is needed.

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

- `app/main.py` — mount existing session-state router under **both** `/api/session` (legacy, JWT) and `/api/v1/session` (new, API-key) during PRs #1–#3; register new middlewares scoped to the v1 mount only; flip session-spawn to mint API-key in PR #3.
- `app/api/session_state.py` — the router at line 27 no longer hardcodes its prefix. It becomes `APIRouter(tags=["session-state"])`, and every route's path gets a leading `/{session_id}` segment (e.g. `@router.get("/{session_id}/state")`). This is what lets `main.py` mount the same router twice under different prefixes with different auth dependencies.

**Dual-tree mount (PR #1–#3)**

FastAPI supports including the same router multiple times with different prefixes and per-mount dependencies. Concretely:

```python
# main.py — PR #1–#3 state
from app.api.session_state import router as session_state_router
from app.api.deps.session_key import require_session_key
from app.api.deps.legacy_jwt import legacy_require_jwt   # new file, extracts
                                                          # _extract_token +
                                                          # _get_user_id +
                                                          # _verify_ownership
                                                          # from today's inline code

app.include_router(
    session_state_router,
    prefix="/api/session",
    dependencies=[Depends(legacy_require_jwt)],
)
app.include_router(
    session_state_router,
    prefix="/api/v1/session",
    dependencies=[Depends(require_session_key)],
)
```

In PR #4, the legacy mount is deleted and only the v1 mount remains. This is the concrete "router factory or duplicated route tree" answer raised in review — no factory needed, because FastAPI's per-mount dependency injection is the idiomatic way to parameterize auth across route trees.

**Middleware scope**

Rate limiter and idempotency are **route-scoped** (registered via dependencies on the v1 mount or as decorators on v1 routes), not app-level. The legacy mount is entirely unaffected by either.

**Rate limiter**

- Applies only to routes mounted under `/api/v1/session`.
- Two conjunctive rules — both must pass for the request to proceed:
  - 60 req/min per `(session_id, key_id)` on all `/api/v1/session/{id}/*`.
  - 15 writes/sec per session across all PUT/POST.
- In-memory LRU, 1024 buckets. Returns 429 + `Retry-After`.

**Idempotency cache**

- Applies to POST `/notes` and `/source-chain` on the v1 mount.
- Keyed on `(session_id, Idempotency-Key)`. Value: `(status_code, response_body)`. TTL 10 min.
- In-memory LRU. On hit, return without re-executing.

**JWT path** is unchanged. `/api/auth/*`, `/graphql`, and the legacy `/api/session/*` mount all continue to use the existing JWT flow.

### 5.6 Documentation and env-var migration surface

`MISTABER_API_TOKEN` and `MISTABER_REFRESH_TOKEN` are referenced by 14 files outside of this spec, the old `jwt-refresh` spec, and the old `jwt-refresh` plan (all three stay as historical record). These are part of PR #3's change set — not incidental cleanup:

```
dashboard/backend/app/main.py                                       (spawn flow)
marketplace/plugins/mistaber-skills/lib/mistaber_client.py          (env reads)
marketplace/plugins/mistaber-skills/tests/test_mistaber_client.py   (test fixtures)
marketplace/plugins/mistaber-skills/skills/commit/SKILL.md
marketplace/plugins/mistaber-skills/skills/corpus-prep/SKILL.md
marketplace/plugins/mistaber-skills/skills/hll-encode/SKILL.md
marketplace/plugins/mistaber-skills/skills/review/SKILL.md
marketplace/plugins/mistaber-skills/skills/validate/SKILL.md
marketplace/plugins/mistaber-skills/skills/using-mistaber/SKILL.md
marketplace/plugins/mistaber-skills/skills/using-mistaber/references/artifact-formats.md
marketplace/plugins/mistaber-skills/skills/commit/scripts/finalize-commit.py
marketplace/plugins/mistaber-skills/skills/commit/scripts/archive-session.py
marketplace/plugins/mistaber-skills/README.md
CLAUDE.md
```

Migration rules applied to each:

- Replace `MISTABER_API_TOKEN` references with `MISTABER_API_KEY` where the doc describes the agent env.
- Remove `MISTABER_REFRESH_TOKEN` references outright — no equivalent exists in the new model.
- Update skill prose that instructs bash one-liners like `python3 -c "from lib.mistaber_client import ..."` to reference the corresponding MCP tool (`mcp__mistaber__session_add_note`, etc.). Old prose is updated, not appended.
- The CLAUDE.md "Your Environment" section loses `MISTABER_API_TOKEN` from the env-var list and gains `MISTABER_API_KEY`.
- `test_mistaber_client.py` fixtures switch from setting `MISTABER_API_TOKEN` to setting `MISTABER_API_KEY`; Bearer-header assertions become `X-API-Key` assertions.

PR #3 carries all of these changes. They do not need to land in PR #2 — during PR #2 the library reads both env vars per §5.1 transition mode.

### 5.5 Feature flag

`MISTABER_AUTH_MODE=api_key|jwt` is a backend env var read at session-spawn time (not per-request). It gates the **spawn flow**, not the route dependencies — the route dependencies are already permanent in each tree:

- `api_key` (default once PR #3 ships) — spawn mints an API key, injects `MISTABER_API_KEY`, and does **not** inject `MISTABER_API_TOKEN` / `MISTABER_REFRESH_TOKEN`. The library's dual-stack logic picks the new path.
- `jwt` (rollback path) — spawn falls back to the legacy JWT + refresh-token mint, injecting `MISTABER_API_TOKEN` and `MISTABER_REFRESH_TOKEN`. The library's dual-stack logic picks the legacy path. Requests hit the legacy `/api/session` mount that is still alive until PR #4.

The old `/api/session/*` mount is untouched by this flag — it stays JWT-authed throughout PRs #1–#3 and is removed entirely in PR #4, at which point the flag and the library's dual-stack branch are both deleted. During PR #1 and PR #2 the flag doesn't need to be set by operators; it becomes operationally relevant only when PR #3 ships. The flag exists *only* to make PR #3 revertible without re-deploying the client; after one week in production, PR #4 removes both.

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

Alembic migration; `SessionApiKey` model; service; `require_session_key` async dep; `legacy_require_jwt` extracted; router refactor (drop hardcoded prefix, prepend `{session_id}` to routes); rate limiter + idempotency middleware as route-scoped dependencies for the v1 mount; **dual mount** in `main.py` (`/api/session` with legacy JWT dep, `/api/v1/session` with API-key dep). Unit + dep tests. Spawn flow unchanged. Safe to ship alone — new v1 tree exists but no clients hit it yet.

### PR #2 — Plugin layer (dual-stack)

Library rewrite **with the dual-stack transition branch** (§5.1). MCP server (`.mcp.json` at plugin root). Five slash commands. `MistaberClientError`. Idempotency-key support. Tests. Hook scripts work unchanged under both env-var regimes. Ships alone: any session spawned before PR #3 keeps using its JWT, library detects that and takes the legacy branch. No production breakage.

### PR #3 — Session-spawn switch + docs migration

`main.py` session-spawn mints API key instead of JWT (gated on `MISTABER_AUTH_MODE=api_key`, which becomes the default). Injects `MISTABER_API_KEY` and stops injecting `MISTABER_API_TOKEN` / `MISTABER_REFRESH_TOKEN`. Docs/skills/scripts that reference the old env vars are updated (see §5.6 below). New sessions use v1 routes and new env. **Any session running from before PR #3 keeps its JWT env and keeps hitting the legacy `/api/session/*` mount** — no forced respawns. Rollback path: set `MISTABER_AUTH_MODE=jwt` and redeploy; new sessions revert to JWT mint. Library dual-stack makes this transparent.

### PR #4 — Cleanup

Delete the legacy `/api/session/*` mount and `legacy_require_jwt` dep from `main.py`. Delete the library's `MISTABER_API_TOKEN` fallback branch. Delete the feature flag. Remove any remaining `MISTABER_REFRESH_TOKEN` references. Ships only after one week of production traffic on PR #3 with no rollbacks and no sessions observed hitting the legacy mount in the last 72 hours.

---

## 9. Success criteria

- [ ] Agent container env carries no JWT. `MISTABER_API_TOKEN` and `MISTABER_REFRESH_TOKEN` are gone.
- [ ] Every call from `mistaber_client` carries `X-API-Key` and (POSTs) `Idempotency-Key`.
- [ ] All 13 session-state routes require a matching-session API key. Cross-session access returns 403.
- [ ] Claude agents complete a full 5-phase encoding cycle using only MCP tools and slash commands. Skills rewritten to drop bash one-liners.
- [ ] Hook scripts pass integration tests with no changes beyond the library rewrite.
- [ ] 429 appears under synthetic load at the documented thresholds and never under normal skill flow.
- [ ] Idempotency cache hit rate ≥ 99% under a synthetic retry storm within the 10-min window.
- [ ] MCP tool round-trip p95 ≤ 50 ms on localhost.

---

## 10. Resolved questions / future work

### Resolved during review

- **TTL default.** Resolved: `ttl=None` by default. Keys live as long as the session row, removed via `ON DELETE CASCADE`. The `expires_at` column stays nullable for admin-set TTLs, but the spawn flow does not populate it.
- **MCP registration.** Resolved — took the fallback path from §10's T2.0 checkpoint: the `mistaber` server is registered in the **repo-root** `/home/dev/projects/mistaber/.mcp.json` (joining `sefaria-developers` and `sefaria-texts`). Plugin-local `.mcp.json` auto-discovery did not work because `mistaber-skills` lives in-tree rather than being marketplace-installed. Because `git_service.py:166` copies the repo-root file into each session worktree, the registration automatically propagates to every spawned agent container. If/when `mistaber-skills` is eventually published and installed as a marketplace plugin, a plugin-local `.mcp.json` can be restored to shadow the repo-root entry; until then, repo-root is canonical.
- **Dual-route coexistence.** Resolved in §5.4 via FastAPI's per-mount dependency injection and a router refactor that removes the hardcoded prefix.
- **Rollout/rollback compatibility.** Resolved in §5.1 via a short-lived dual-stack branch in the library that reads either `MISTABER_API_KEY` or `MISTABER_API_TOKEN` and picks the matching URL + auth header.

### Implementation-time assumptions to verify

These are decisions the spec leans on that can only be confirmed by running the code. The implementation plan should treat them as explicit early checkpoints, not deferred risks.

1. **Plugin-local `.mcp.json` auto-registration.** The spec assumes Claude Code discovers MCP servers declared in a plugin's own `.mcp.json` once the plugin is installed via the marketplace. The repo's own `docs/plugin/installation.md:95` describes user-level and project-level `.mcp.json` locations but is silent on the plugin-local case. **Plan checkpoint #1: confirm the MCP server starts and its tools appear under `mcp__mistaber__*` after installing the plugin in a fresh test environment.** Fallback path if it does not: register the `mistaber` server in the repo-root `.mcp.json` (which `git_service.py:166` copies to every worktree) and update §5.2 accordingly. The rest of the spec is unaffected by this choice.

### Future work (explicitly out of scope here)

- **Key rotation.** Not needed today. If sessions ever run weeks or longer, add a rotation ceremony (mint new, return new plaintext, deprecate old with grace period).
- **Key reaper.** Today, expired rows accumulate until session deletion cascades. At current scale this is harmless; at 10× scale, add a nightly job.
- **Multi-instance backend.** Rate limiter and idempotency cache are in-memory LRU. When we horizontally scale, swap both for Redis and make it explicit in a follow-up spec.
- **Observability.** Backend emits structured log lines per agent request (`request_id`, `session_id`, `key_id`, endpoint, status, ms). A dashboard panel visualizing this is out of scope here.
- **Public API key endpoint.** No human-facing UI for minting keys manually. If operators need to issue keys for tooling outside a session, expose via the human frontend under JWT auth. Defer.
- **Spec #2: frontend consolidation.** The frontend `lib/api.ts` defines REST endpoints (`/query`, `/analyze`, `/ontology/worlds`, etc.) that do not exist on the backend. Every `useEngine.ts` consumer calls phantom endpoints. Spec #2 will confirm current behavior (broken / mocked / dev proxy) and migrate to GraphQL.
