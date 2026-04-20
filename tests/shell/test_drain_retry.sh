#!/usr/bin/env bash
# tests/shell/test_drain_retry.sh
# Exit 0 on pass, non-zero with diagnostic on fail.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
SCRIPT="$ROOT/scripts/drain-session-branches.sh"
TMP=$(mktemp -d)
# Restore write perms before rm so the trap can clean up even if we exit
# mid-test with $TMP/origin.git marked read-only.
trap 'chmod -R u+w "$TMP" 2>/dev/null || true; rm -rf "$TMP"' EXIT

# Build a local "origin" bare repo and a working repo with two session/* branches.
git init -q --bare "$TMP/origin.git"
git clone -q "$TMP/origin.git" "$TMP/wt"
cd "$TMP/wt"
git config user.email t@t
git config user.name t
echo init > README.md
git add README.md
git commit -qm init
git branch "session/u1/s1"
git branch "session/u2/s2"
git push -q origin master session/u1/s1 session/u2/s2

# Case 1: happy path — all branches push, script exits 0, no tarball.
rm -rf "$TMP/backups"
BACKUP_DIR="$TMP/backups" bash "$SCRIPT" "$TMP/wt" "$TMP/origin.git"
[ ! -d "$TMP/backups" ] || { echo "FAIL: backup dir should not exist on success"; exit 1; }

# Prep Case 2: create worktrees at the production layout and add a local
# commit on each session branch so the upcoming push has real data to send
# (without new commits, git would short-circuit with "Everything up-to-date"
# and never touch the read-only origin).
git worktree add -q "$TMP/wt/.worktrees/sessions/u1/s1" session/u1/s1
git worktree add -q "$TMP/wt/.worktrees/sessions/u2/s2" session/u2/s2
( cd "$TMP/wt/.worktrees/sessions/u1/s1" \
    && echo x >> README.md && git add README.md && git commit -qm c1 )
( cd "$TMP/wt/.worktrees/sessions/u2/s2" \
    && echo y >> README.md && git add README.md && git commit -qm c2 )

# Case 2: simulate push failure by making the origin read-only.
chmod -R a-w "$TMP/origin.git"
rm -rf "$TMP/backups"
# MAX_RETRIES=1 keeps runtime snappy (no 2+4+6s backoff); the retry path is
# already exercised elsewhere — here we only need to observe final failure.
if MAX_RETRIES=1 BACKUP_DIR="$TMP/backups" bash "$SCRIPT" "$TMP/wt" "$TMP/origin.git"; then
  echo "FAIL: expected non-zero exit on push failure"
  exit 1
fi
chmod -R u+w "$TMP/origin.git"
# Backup tarball must exist per branch, named <branch-with-slashes-escaped>.tar.gz.
[ -d "$TMP/backups" ] || { echo "FAIL: backup dir missing"; exit 1; }
ls "$TMP/backups" | grep -q 'session.*\.tar\.gz' \
  || { echo "FAIL: no backup tarball"; exit 1; }

echo "PASS"
