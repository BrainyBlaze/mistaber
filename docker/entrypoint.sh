#!/bin/bash
set -e

# 1. Initialize git repo at /app (required for worktree-based session isolation)
if [ ! -d "/app/.git" ]; then
    echo "Initializing git repository..."
    cd /app
    git init -q
    git config user.email "app@mistaber.ai"
    git config user.name "Mistaber"
    echo "__pycache__/" > .gitignore
    echo "*.pyc" >> .gitignore
    git add -A
    git commit -q -m "Initial container state"
fi

# 2. Authenticate Claude Code (shared subscription)
if [ -n "$CLAUDE_TOKEN" ]; then
    echo "Authenticating Claude Code..."
    claude setup-token "$CLAUDE_TOKEN" 2>/dev/null || echo "Claude auth skipped (CLI not available or token invalid)"
fi

# 3. Install mistaber-skills plugin from local marketplace
if [ -d "/app/marketplace/.claude-plugin" ]; then
    echo "Installing mistaber-skills plugin..."
    claude plugin marketplace add /app/marketplace 2>/dev/null || true
    claude plugin install mistaber-skills 2>/dev/null || true
fi

# 4. Configure MCP servers (Sefaria) - user scope so they're available in all projects
echo "Configuring MCP servers..."
claude mcp add --scope user --transport http sefaria-texts https://mcp.sefaria.org/sse 2>/dev/null || true
claude mcp add --scope user --transport http sefaria-developers https://developers.sefaria.org/mcp 2>/dev/null || true

# 5. Run database migrations
echo "Running database migrations..."
cd /app/dashboard/backend
alembic upgrade head

# 6. Start the server (CWD=/app so worktrees resolve correctly)
echo "Starting Mistaber Dashboard backend..."
cd /app
exec uvicorn app.main:app --host 0.0.0.0 --port 8001 --app-dir /app/dashboard/backend
