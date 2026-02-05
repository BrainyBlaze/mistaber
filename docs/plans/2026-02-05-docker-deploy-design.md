# Docker Deployment and Managed Database — Design Document

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Package the Mistaber Dashboard as Docker containers and deploy to a DigitalOcean droplet with managed Postgres.

**Architecture:** Two containers (frontend Nginx + backend Python) connecting to DigitalOcean Managed Postgres. One shared Claude subscription authenticates all encoder sessions.

**Tech Stack:** Docker Compose, Nginx, PostgreSQL (asyncpg), Let's Encrypt, Claude Code CLI

---

## Database: SQLite to Managed Postgres

The backend currently uses SQLite at `.mistaber/dashboard.db`. Production uses DigitalOcean Managed Postgres.

### Changes to `database.py`

Read `DATABASE_URL` from environment. Fall back to SQLite for local development:

```python
def get_database_url() -> str:
    url = os.environ.get("DATABASE_URL")
    if url:
        return url
    # Local dev fallback
    repo_root = get_repo_root()
    db_dir = Path(repo_root) / ".mistaber"
    db_dir.mkdir(exist_ok=True)
    return f"sqlite+aiosqlite:///{db_dir / 'dashboard.db'}"
```

### New dependency

Add `asyncpg>=0.29.0` to `requirements.txt`. SQLAlchemy uses it automatically when the URL starts with `postgresql+asyncpg://`.

### Migrations

Existing Alembic migrations use standard SQLAlchemy types. They run on Postgres without modification. The `JSON` column type works on both SQLite (text) and Postgres (native JSON).

### CORS

Replace hardcoded localhost origins in `main.py` with `CORS_ORIGINS` environment variable. Default to localhost ports for local dev.

---

## Docker: Two Containers

### Frontend Container (`dashboard/frontend/Dockerfile`)

Multi-stage build:

1. **Stage 1 (build):** Node 20, `npm ci`, `npm run build` produces static files in `dist/`
2. **Stage 2 (serve):** Nginx Alpine serves static files and reverse-proxies API requests to the backend

Nginx routes:
- `/` — static frontend files
- `/graphql` — proxy to `backend:8001`
- `/ws/` — WebSocket proxy to `backend:8001` (terminal)
- `/api/` — proxy to `backend:8001`
- `/health` — proxy to `backend:8001`

SSL handled by Nginx with Let's Encrypt certificates for `ide.mistaber.ai`.

### Backend Container (`Dockerfile.backend`)

Single image containing the full encoding toolchain:

**System packages:** clingo, asprin, xclingo, tmux, git, Node.js

**Python:** mistaber engine + dashboard backend (asyncpg, strawberry, fastapi, uvicorn)

**Claude Code:** CLI installed globally, mistaber-skills plugin pre-installed, Sefaria MCP configured

**Entrypoint script (`docker/entrypoint.sh`):**
1. `claude setup-token "$CLAUDE_TOKEN"` — authenticate shared account
2. `alembic upgrade head` — run pending migrations
3. `uvicorn app.main:app --host 0.0.0.0 --port 8001` — start server

### Docker Compose (`docker-compose.yml`)

```yaml
services:
  frontend:
    build:
      context: dashboard/frontend
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
    volumes:
      - certs:/etc/letsencrypt

  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    environment:
      - DATABASE_URL
      - JWT_SECRET_KEY
      - CLAUDE_TOKEN
      - CORS_ORIGINS=https://ide.mistaber.ai
      - MISTABER_ONTOLOGY=/app/mistaber/ontology
    volumes:
      - worktrees:/home/app/worktrees
    expose:
      - "8001"

volumes:
  worktrees:
  certs:
```

---

## Secrets

Passed via `.env` file on the droplet (never committed):

| Variable | Source | Purpose |
|----------|--------|---------|
| `DATABASE_URL` | DigitalOcean DB dashboard | `postgresql+asyncpg://user:pass@host:25060/mistaber?sslmode=require` |
| `JWT_SECRET_KEY` | Generated (`openssl rand -hex 32`) | Dashboard auth token signing |
| `CLAUDE_TOKEN` | `claude setup-token` output | Shared Claude subscription |
| `CORS_ORIGINS` | Set to `https://ide.mistaber.ai` | Allowed frontend origins |

An `.env.example` template ships with the repo (no real values).

---

## Deployment

### Initial setup on droplet

1. Point DNS: A record `ide.mistaber.ai` → droplet IP
2. SSH into droplet, clone repo
3. Copy `.env` with real secrets
4. `docker compose up -d --build`
5. Run certbot for SSL certificate

### Updates

```bash
git pull && docker compose up -d --build
```

Alembic migrations run automatically on backend startup.

### Persistence

- **Database:** Managed by DigitalOcean — automatic backups, scaling, maintenance
- **Git worktrees:** Docker volume survives container restarts
- **Tmux sessions:** Lost on restart — terminal reconnects automatically

---

## File Changes

### New files (6)

| File | Purpose |
|------|---------|
| `Dockerfile.backend` | Backend image with full toolchain |
| `dashboard/frontend/Dockerfile` | Frontend multi-stage build |
| `dashboard/frontend/nginx.conf` | Reverse proxy configuration |
| `docker-compose.yml` | Service orchestration |
| `docker/entrypoint.sh` | Backend startup script |
| `.env.example` | Secrets template |

### Modified files (5)

| File | Change |
|------|--------|
| `dashboard/backend/app/db/database.py` | Read `DATABASE_URL` from env, fallback to SQLite |
| `dashboard/backend/requirements.txt` | Add `asyncpg>=0.29.0` |
| `dashboard/backend/app/main.py` | Read `CORS_ORIGINS` from env |
| `dashboard/Makefile` | Fix paths, add `docker-up`/`docker-down` targets |
| `.gitignore` | Add `.env` |
