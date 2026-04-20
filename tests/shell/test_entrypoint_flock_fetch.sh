#!/usr/bin/env bash
# tests/shell/test_entrypoint_flock_fetch.sh
# Exercises the restore_worktrees function in isolation.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# Extract the restore_worktrees function definition from entrypoint.sh.
sed -n '/^restore_worktrees()/,/^}$/p' "$ROOT/docker/entrypoint.sh" > "$TMP/fn.sh"

# Build a fake /app with a reachable origin.
git init -q --bare "$TMP/origin.git"
mkdir -p "$TMP/app" && cd "$TMP/app"
git init -q
git remote add origin "$TMP/origin.git"
git config user.email t@t && git config user.name t
echo init > README.md && git add README.md && git commit -qm init
git push -q origin master

# Case 1: fetch succeeds, no session branches to restore → exit 0.
(
  set -euo pipefail
  APP_DIR="$TMP/app"
  WORKTREES_BASE="$TMP/app/.worktrees/sessions"
  mkdir -p "$TMP/app/.worktrees/.locks"
  . "$TMP/fn.sh"
  restore_worktrees "$APP_DIR" "$WORKTREES_BASE"
) || { echo "FAIL: case 1 should succeed"; exit 1; }

# Case 2: fetch fails (unreachable origin) → exit non-zero.
cd "$TMP/app"
git remote set-url origin "$TMP/nonexistent.git"
if (
  set -euo pipefail
  APP_DIR="$TMP/app"
  WORKTREES_BASE="$TMP/app/.worktrees/sessions"
  . "$TMP/fn.sh"
  restore_worktrees "$APP_DIR" "$WORKTREES_BASE"
); then
  echo "FAIL: case 2 should fail"
  exit 1
fi

echo "PASS"
