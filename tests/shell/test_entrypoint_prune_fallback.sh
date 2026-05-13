#!/usr/bin/env bash
# tests/shell/test_entrypoint_prune_fallback.sh
# Verifies the restore_worktrees() fallback introduced in the session-prune fix:
# when a session branch is absent from origin (e.g. merged+deleted via PR),
# working-tree files must be preserved on the persistent volume and only the
# stale .git pointer file must be removed — no rm -rf, no tar backup.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# Extract the restore_worktrees function from entrypoint.sh in isolation.
sed -n '/^restore_worktrees()/,/^}$/p' "$ROOT/docker/entrypoint.sh" > "$TMP/fn.sh"

# ── Fixture: a git repo whose origin has only main (no session/* branches) ──
git init -q --bare "$TMP/origin.git"
mkdir -p "$TMP/app"
cd "$TMP/app"
git init -q
git remote add origin "$TMP/origin.git"
git config user.email t@t && git config user.name t
echo init > README.md && git add README.md && git commit -qm init
git push -q origin master

WORKTREES_BASE="$TMP/app/.worktrees/sessions"
mkdir -p "$TMP/app/.worktrees/.locks"

# ── Case A: branch absent from origin — files preserved, .git removed ────────
mkdir -p "$WORKTREES_BASE/alice/my-session"
echo "my encoding work"  > "$WORKTREES_BASE/alice/my-session/important_file.txt"
mkdir -p "$WORKTREES_BASE/alice/my-session/dsl"
echo "rules"             > "$WORKTREES_BASE/alice/my-session/dsl/rules.hll"
# Stale .git pointer — admin dir does not exist (simulates post-redeploy state).
echo "gitdir: $TMP/app/.git/worktrees/stale-gone-id" \
    > "$WORKTREES_BASE/alice/my-session/.git"

(
  set -euo pipefail
  . "$TMP/fn.sh"
  restore_worktrees "$TMP/app" "$WORKTREES_BASE"
)

# Assert: directory survives
[ -d "$WORKTREES_BASE/alice/my-session" ] \
  || { echo "FAIL A1: worktree directory was destroyed (should be preserved)"; exit 1; }

# Assert: stale .git pointer removed
[ ! -f "$WORKTREES_BASE/alice/my-session/.git" ] \
  || { echo "FAIL A2: stale .git file still present (should be removed)"; exit 1; }

# Assert: working-tree files intact
[ -f "$WORKTREES_BASE/alice/my-session/important_file.txt" ] \
  || { echo "FAIL A3: important_file.txt deleted (should survive)"; exit 1; }
[ -f "$WORKTREES_BASE/alice/my-session/dsl/rules.hll" ] \
  || { echo "FAIL A4: dsl/rules.hll deleted (should survive)"; exit 1; }
[ "$(cat "$WORKTREES_BASE/alice/my-session/important_file.txt")" = "my encoding work" ] \
  || { echo "FAIL A5: file content corrupted"; exit 1; }

# ── Case B: branch present on origin — admin reconstructed in place ──────────
# Push a session branch so the reconstruction path fires, not the fallback.
cd "$TMP/app"
git checkout -qb "session/bob/live-session"
echo live > live.txt && git add live.txt && git commit -qm live
git push -q origin "session/bob/live-session"
git checkout -q master

mkdir -p "$WORKTREES_BASE/bob/live-session"
echo "live session work" > "$WORKTREES_BASE/bob/live-session/work.txt"
# Stale .git pointer for the same admin-id slot (admin dir absent).
echo "gitdir: $TMP/app/.git/worktrees/live-gone-id" \
    > "$WORKTREES_BASE/bob/live-session/.git"

(
  set -euo pipefail
  . "$TMP/fn.sh"
  restore_worktrees "$TMP/app" "$WORKTREES_BASE"
)

# Assert: directory survives
[ -d "$WORKTREES_BASE/bob/live-session" ] \
  || { echo "FAIL B1: live-session worktree directory destroyed"; exit 1; }

# Assert: .git file was REWRITTEN (reconstruction path), not removed
[ -f "$WORKTREES_BASE/bob/live-session/.git" ] \
  || { echo "FAIL B2: .git file removed for live branch (should be reconstructed)"; exit 1; }
grep -q "^gitdir:" "$WORKTREES_BASE/bob/live-session/.git" \
  || { echo "FAIL B3: .git file doesn't look like a valid gitdir pointer"; exit 1; }

# Assert: working-tree files intact
[ -f "$WORKTREES_BASE/bob/live-session/work.txt" ] \
  || { echo "FAIL B4: work.txt deleted (should survive)"; exit 1; }

echo "PASS"
