#!/bin/bash
set -e

# Canonical default points at the upstream repo so the official deployment
# works without extra env wiring. Forks MUST override GIT_REPO_URL, otherwise
# every in-container `git fetch` will pull upstream instead of the fork.
GIT_REPO_URL="${GIT_REPO_URL:-https://github.com/BrainyBlaze/mistaber.git}"

# 1. Set git identity — used only for in-container automated committer name on
# session branches. Operators can override via GIT_USER_NAME / GIT_USER_EMAIL.
git config --global user.email "${GIT_USER_EMAIL:-code@mistaber.ai}"
git config --global user.name "${GIT_USER_NAME:-Mistaber Code}"

# 2. Authenticate git for GitHub (must happen before git clone)
if [ -n "$GITHUB_TOKEN" ]; then
    echo "Authenticating GitHub..."
    # gh CLI auto-uses GITHUB_TOKEN env var; configure git to use it for clone/push
    git config --global credential.helper '!gh auth git-credential'
    echo "  GitHub token configured for git operations"
fi

# 3. Clone or fetch git repo (required for worktree-based session isolation)
GIT_BRANCH="${GIT_BRANCH:-main}"

if [ ! -d "/app/.git" ]; then
    echo "Cloning repository from GitHub..."
    git clone --no-checkout "$GIT_REPO_URL" /tmp/repo-clone
    mv /tmp/repo-clone/.git /app/.git
    rm -rf /tmp/repo-clone
    git -C /app fetch origin "$GIT_BRANCH"
    git -C /app checkout "$GIT_BRANCH" -- 2>/dev/null \
        || git -C /app checkout master -- 2>/dev/null \
        || true
    git -C /app reset --hard "origin/$GIT_BRANCH"
    echo "Repository cloned successfully (branch=$GIT_BRANCH)"
else
    echo "Git repository already exists, fetching latest..."
    git -C /app fetch origin "$GIT_BRANCH"
    # Fast-forward the checked-out branch to origin so the container runs
    # whatever was just pushed. Prior behavior fetched but left HEAD
    # unchanged, which masked production hotfixes.
    git -C /app checkout "$GIT_BRANCH" 2>/dev/null || true
    git -C /app reset --hard "origin/$GIT_BRANCH"
fi

# 4. Authenticate Claude Code via env var (non-interactive).
# Newer Claude CLI versions require a TTY for `claude setup-token` (Ink raw-mode
# check). In Docker exec there's no TTY, so we export the token as
# CLAUDE_CODE_OAUTH_TOKEN and rely on the CLI's env-var fallback — which is
# exactly what the console tells the user to do when generating an OAuth token.
if [ -n "$CLAUDE_TOKEN" ]; then
    export CLAUDE_CODE_OAUTH_TOKEN="$CLAUDE_TOKEN"
    echo "Claude Code auth: CLAUDE_CODE_OAUTH_TOKEN exported for spawned claude processes"

    # Verify the CLI accepts the token. auth status is a read-only call that
    # exits 0 when authenticated, non-zero otherwise. Non-interactive-safe.
    if claude auth status --text 2>&1 | grep -qi "^Login method:"; then
        echo "Claude Code auth: verified via env var"
    else
        # Fall back to writing the credentials file directly for CLI versions
        # that don't honor the env var. Structure matches `claude setup-token`'s
        # on-disk output.
        CRED_FILE="/home/app/.claude/.credentials.json"
        mkdir -p "$(dirname "$CRED_FILE")"
        printf '{"oauthAccount":{"accessToken":"%s"}}\n' "$CLAUDE_TOKEN" > "$CRED_FILE"
        chmod 600 "$CRED_FILE"
        echo "Claude Code auth: wrote credentials.json fallback"
        # One more check; if still failing, don't exit — the backend itself
        # doesn't need claude auth to serve requests. Agent-spawned claude
        # processes pick up the env var on exec.
        if claude auth status --text 2>&1 | grep -qi "^Login method:"; then
            echo "Claude Code auth: verified after fallback"
        else
            echo "Claude Code auth: verification failed (non-fatal — backend will serve; agent claude processes will use env var)"
        fi
    fi
fi

# 5. Install mistaber-skills plugin from local marketplace
if [ -d "/app/marketplace/.claude-plugin" ]; then
    echo "Installing mistaber-skills plugin..."
    claude plugin marketplace add /app/marketplace 2>/dev/null || true
    claude plugin install mistaber-skills 2>/dev/null || true
fi

# 6. Configure MCP servers (Sefaria) - user scope so they're available in all projects
echo "Configuring MCP servers..."
if claude mcp add --scope user --transport sse sefaria-texts https://mcp.sefaria.org/sse 2>/dev/null; then
    echo "  sefaria-texts: OK"
else
    echo "  sefaria-texts: FAILED (will retry via .mcp.json)"
fi
if claude mcp add --scope user --transport http sefaria-developers https://developers.sefaria.org/mcp 2>/dev/null; then
    echo "  sefaria-developers: OK"
else
    echo "  sefaria-developers: FAILED (will retry via .mcp.json)"
fi

# Ensure .mcp.json is available for worktrees (belt-and-suspenders)
mkdir -p /app/scripts
cat > /app/scripts/copy-mcp-to-worktree.sh << 'MCPEOF'
#!/bin/bash
WORKTREE_DIR="$1"
if [ -n "$WORKTREE_DIR" ] && [ -d "$WORKTREE_DIR" ]; then
    if [ -f "/app/.mcp.json" ]; then
        cp /app/.mcp.json "$WORKTREE_DIR/.mcp.json"
        echo "Copied .mcp.json to $WORKTREE_DIR"
    fi
fi
MCPEOF
chmod +x /app/scripts/copy-mcp-to-worktree.sh

# 7. Restore session worktrees from remote branches
restore_worktrees() {
    local app_dir="${1:-/app}"
    local worktrees_base="${2:-/app/.worktrees/sessions}"
    local lock_dir="$app_dir/.worktrees/.locks"
    local lock_file="$lock_dir/startup.lock"

    mkdir -p "$lock_dir"

    # Serialize startup restoration across any concurrent container boots.
    exec 200>"$lock_file"
    if ! flock -x 200; then
        echo "restore_worktrees: could not acquire startup lock" >&2
        return 1
    fi

    # Prune orphaned worktree admin entries before any other git work.
    # Common scenario: persistent .worktrees/ volume survives a redeploy, but
    # /app/.git is freshly cloned — or vice versa, the admin dir lingers after
    # a worktree was deleted out-of-band. Without prune, every subsequent git
    # command that walks the worktree list emits
    #   fatal: not a git repository: /app/.git/worktrees/<name>
    # to stderr. Harmless but very noisy, and it masks real errors in logs.
    git -C "$app_dir" worktree prune 2>&1 | sed 's/^/worktree-prune: /' || true

    echo "Fetching remote refs (fatal on failure)..."
    if ! git -C "$app_dir" fetch --prune origin; then
        echo "FATAL: git fetch --prune origin failed; refusing to proceed with partial remote view" >&2
        return 1
    fi

    # Session working dirs on the persistent worktrees/ volume can survive
    # a fresh /app/.git clone — but their .git admin entry is gone with the
    # old image layer. Two recovery modes:
    #
    #   Preferred: reconstruct the admin files in place (HEAD + commondir +
    #   gitdir) and seed the worktree index from origin/<branch>. The
    #   working-tree contents stay untouched; any uncommitted user work is
    #   preserved.
    #
    #   Fallback (when origin no longer has the branch, e.g. merged+deleted):
    #   remove only the stale .git pointer and leave all working-tree files
    #   intact.  Python reconciliation sets health="missing_branch" so the
    #   session stays visible and clickable in the UI rather than becoming
    #   "unrecoverable" (disabled/grayed-out).
    local reconstructed=0
    for dir in "$worktrees_base"/*/*/; do
        [ -d "$dir" ] || continue
        local gitfile="$dir.git"

        # Skip dirs whose admin entry is already valid.
        if [ -f "$gitfile" ]; then
            local admin_path
            admin_path=$(sed -n 's/^gitdir: //p' "$gitfile")
            if [ -n "$admin_path" ] && [ -d "$admin_path" ]; then
                continue
            fi
        fi

        # Try in-place reconstruction.
        local wt="${dir%/}"
        local relative="${wt#$worktrees_base/}"  # <user_id>/<session_name>
        local branch_name="session/$relative"
        local commit_sha
        local admin_id=""
        if [ -f "$gitfile" ]; then
            admin_id=$(sed -n 's|^gitdir: .*/worktrees/||p' "$gitfile" | head -1)
        fi
        [ -z "$admin_id" ] && admin_id=$(basename "$wt")
        local admin_dir="$app_dir/.git/worktrees/$admin_id"

        if commit_sha=$(git -C "$app_dir" rev-parse "origin/$branch_name" 2>/dev/null) \
             && [ ! -d "$admin_dir" ]; then
            mkdir -p "$admin_dir"
            printf '%s\n' "$commit_sha" > "$admin_dir/HEAD"
            printf '%s\n' "../.." > "$admin_dir/commondir"
            printf '%s\n' "$wt/.git" > "$admin_dir/gitdir"
            printf 'gitdir: %s\n' "$admin_dir" > "$gitfile"
            # Seed the index so `git status` shows only real diffs instead
            # of flagging every tracked file as deleted.
            git -C "$wt" read-tree HEAD 2>/dev/null || true
            reconstructed=$((reconstructed + 1))
            echo "  Reconstructed worktree admin in place: $wt -> $branch_name"
            continue
        fi

        # Branch no longer exists on origin (most likely merged+deleted via PR).
        # Do NOT rm -rf the worktree: the persistent volume holds the user's
        # work files.  Destroying them here would make the session permanently
        # unrecoverable in the UI — the exact bug this change fixes.
        #
        # Instead, remove only the stale .git pointer so git doesn't error on
        # subsequent git -C "$wt" calls.  The working-tree files stay intact.
        # Python startup reconciliation will see: worktree dir exists, remote
        # branch absent → health="missing_branch" (visible + clickable in UI,
        # not the disabled "unrecoverable" state).
        if [ -f "$gitfile" ]; then
            rm -f "$gitfile"
        fi
        echo "  Branch $branch_name not on origin — kept worktree files, removed stale .git pointer (health will be missing_branch)"
    done
    if [ "$reconstructed" -gt 0 ]; then
        echo "  Reconstructed $reconstructed worktree(s) in place"
    fi

    local restored=0
    for remote_ref in $(git -C "$app_dir" branch -r 2>/dev/null \
                          | grep 'origin/session/' \
                          | sed 's|^[[:space:]]*origin/||'); do
        local local_path="$worktrees_base/$(echo "$remote_ref" | sed 's|^session/||')"
        if [ ! -d "$local_path" ]; then
            echo "  Restoring worktree: $remote_ref -> $local_path"
            mkdir -p "$(dirname "$local_path")"
            if git -C "$app_dir" worktree add "$local_path" "origin/$remote_ref" 2>/dev/null; then
                [ -f "$app_dir/.mcp.json" ] && cp "$app_dir/.mcp.json" "$local_path/.mcp.json"
                restored=$((restored + 1))
            else
                echo "  WARNING: Failed to restore $remote_ref (non-fatal; startup will mark as missing)"
            fi
        fi
    done

    # Rewrite relative paths in /app/.mcp.json to absolute before propagating.
    # The committed manifest uses a relative path
    #   "args": ["marketplace/plugins/mistaber-skills/servers/mcp_mistaber.py"]
    # which works when someone runs `claude` from the repo root locally. In
    # Docker, claude is spawned with cwd = worktree (not /app), and older
    # session branches never had `servers/mcp_mistaber.py` committed at that
    # relative path — so the server binary literally doesn't exist there and
    # `python3 <relpath>` exits 2. Rewriting to the absolute `/app/...`
    # before the refresh loop makes the manifest worktree-cwd-independent:
    # every `python3 /app/marketplace/.../mcp_mistaber.py` resolves to the
    # up-to-date plugin copy that landed with this deploy.
    if [ -f "$app_dir/.mcp.json" ] && command -v python3 >/dev/null 2>&1; then
        python3 - "$app_dir" <<'REWRITE'
import json, sys
from pathlib import Path

app = Path(sys.argv[1])
manifest = app / ".mcp.json"
data = json.loads(manifest.read_text())
changed = False
for name, cfg in (data.get("mcpServers") or {}).items():
    args = cfg.get("args") or []
    new_args = []
    for a in args:
        if isinstance(a, str) and a.endswith(".py") and not a.startswith("/"):
            new_args.append(str(app / a))
            changed = True
        else:
            new_args.append(a)
    if new_args != args:
        cfg["args"] = new_args
if changed:
    manifest.write_text(json.dumps(data, indent=2) + "\n")
    print(f"Rewrote relative MCP args to absolute paths in {manifest}")
REWRITE
    fi

    # Refresh every worktree's .mcp.json from the canonical /app/.mcp.json so
    # agent sessions always see the current MCP server manifest — including
    # recent additions (e.g. the `mistaber` stdio server) that landed on main
    # AFTER the session branch was originally created.
    #
    # Without this, the three restoration paths leave stale `.mcp.json`:
    #   • in-place admin reconstruction — volume file untouched
    #   • `git worktree add` from origin/session/* — tree contains whatever
    #     was committed when the branch was cut, which may pre-date
    #     `/app/.mcp.json`'s current contents
    #   • persistent-volume survivors (no admin entry on boot) — same
    #
    # The copy happens AFTER the restore loop so it covers every worktree
    # shape: newly-added, reconstructed-in-place, or long-lived.
    if [ -f "$app_dir/.mcp.json" ]; then
        local refreshed=0
        shopt -s nullglob
        for wt in "$worktrees_base"/*/*/; do
            [ -d "$wt" ] || continue
            cp "$app_dir/.mcp.json" "${wt}.mcp.json"
            refreshed=$((refreshed + 1))
        done
        shopt -u nullglob
        if [ "$refreshed" -gt 0 ]; then
            echo "Refreshed .mcp.json in $refreshed worktree(s) from $app_dir/.mcp.json"
        fi
    fi

    flock -u 200

    if [ "$restored" -gt 0 ]; then
        echo "Restored $restored session worktree(s) from remote"
    else
        echo "No session worktrees to restore"
    fi
}
restore_worktrees

# 8. Configure Claude Code attribution settings + enable plugin
mkdir -p /home/app/.claude
cat > /home/app/.claude/settings.json << 'SETTINGS'
{
  "attribution": {
    "commit": "Co-authored-by: Mistaber Code <code@mistaber.ai>",
    "pr": "Generated by [Mistaber Code](https://mistaber.ai) — Computational Halacha Encoding Agent"
  },
  "enabledPlugins": {
    "mistaber-skills@mistaber-marketplace": true
  }
}
SETTINGS

# 8b. Skip first-run interactive wizards for every spawned claude process.
# Without these flags, each session terminal hits: (1) theme picker,
# (2) workspace trust dialog, (3) bypass-permissions acceptance.
# We write the top-level flags and pre-trust /app at project scope —
# subdirectories (including every /app/.worktrees/sessions/<uid>/<name>/)
# inherit the trust from /app. Merges with any existing .claude.json so
# runtime-discovered state (userID, MCP config, theme refinements) is
# preserved across boots.
python3 - <<'PY'
import json
from pathlib import Path

path = Path("/home/app/.claude.json")
data = json.loads(path.read_text()) if path.exists() else {}

data.setdefault("theme", "dark")
data["hasCompletedOnboarding"] = True
data["bypassPermissionsModeAccepted"] = True
data["hasTrustDialogAccepted"] = True
data.setdefault("numStartups", 10)

projects = data.get("projects")
if not isinstance(projects, dict):
    projects = {}
app_project = projects.get("/app")
if not isinstance(app_project, dict):
    app_project = {}
app_project["hasTrustDialogAccepted"] = True
app_project["hasClaudeMdExternalIncludesApproved"] = True
app_project["hasClaudeMdExternalIncludesWarningShown"] = True
projects["/app"] = app_project
data["projects"] = projects

path.write_text(json.dumps(data, indent=2))
print("Claude Code onboarding flags set — wizards bypassed for spawned sessions")
PY

# 9. Run database migrations
echo "Running database migrations..."
cd /app/dashboard/backend
alembic upgrade head

# 10. Start the server (CWD=/app so worktrees resolve correctly)
echo "Starting Mistaber Dashboard backend..."
cd /app
exec uvicorn app.main:app --host 0.0.0.0 --port 8001 --app-dir /app/dashboard/backend
