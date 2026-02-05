#!/bin/bash
set -e

# 1. Authenticate Claude Code (shared subscription)
if [ -n "$CLAUDE_TOKEN" ]; then
    echo "Authenticating Claude Code..."
    claude setup-token "$CLAUDE_TOKEN" 2>/dev/null || echo "Claude auth skipped (CLI not available or token invalid)"
fi

# 2. Install mistaber-skills plugin if not already installed
if [ -d "/app/mistaber-skills" ] && [ ! -L "/home/app/.claude/plugins/mistaber-skills" ]; then
    echo "Installing mistaber-skills plugin..."
    ln -sf /app/mistaber-skills /home/app/.claude/plugins/mistaber-skills 2>/dev/null || true
fi

# 3. Run database migrations
echo "Running database migrations..."
cd /app/dashboard/backend
alembic upgrade head

# 4. Start the server
echo "Starting Mistaber Dashboard backend..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8001
