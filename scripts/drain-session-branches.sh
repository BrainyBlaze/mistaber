#!/usr/bin/env bash
# scripts/drain-session-branches.sh
# Push all local session/* branches to origin with retry+backoff.
# On final failure for any branch, tar its worktree to $BACKUP_DIR and exit 1.
#
# Args:
#   $1: repo path (default /app)
#   $2: origin url override (optional; for tests)
set -euo pipefail

REPO="${1:-/app}"
ORIGIN_OVERRIDE="${2:-}"
# Default backup dir is under the repo's worktrees/ volume — always
# container-writable and survives redeploys. Override with $BACKUP_DIR on
# the host (e.g., /opt/mistaber/drain-backups/<ts>/) when you want the
# archive to land on the deploy host instead of the container volume.
BACKUP_DIR="${BACKUP_DIR:-$REPO/.worktrees/.drain-backups/$(date +%Y%m%d-%H%M%S)}"
MAX_RETRIES="${MAX_RETRIES:-3}"
WORKTREES_BASE="${WORKTREES_BASE:-$REPO/.worktrees/sessions}"

if [ ! -d "$REPO/.git" ]; then
  echo "drain: no git repo at $REPO — nothing to do"
  exit 0
fi

if [ -n "$ORIGIN_OVERRIDE" ]; then
  git -C "$REPO" remote set-url origin "$ORIGIN_OVERRIDE"
fi

failed_branches=()

branches=$(git -C "$REPO" branch --list "session/*" \
             | sed -E 's/^[*+ ]+//;s/[[:space:]]+$//' | grep -v '^$' || true)

if [ -z "$branches" ]; then
  echo "drain: no session/* branches to push"
  exit 0
fi

while IFS= read -r branch; do
  echo "drain: pushing $branch"
  # Refresh this branch's remote-tracking ref so --force-with-lease has
  # current info. Without this, a "stale info" rejection fires whenever
  # local's view of origin/<branch> is older than origin's actual tip,
  # which happens whenever the container hasn't fetched that specific
  # session branch (the entrypoint only fetches main-ish refs on boot).
  # Ignore fetch failures — a missing/unreachable origin ref just means
  # the branch isn't on origin yet; the subsequent push will create it.
  git -C "$REPO" fetch origin "$branch" 2>/dev/null || true
  attempt=1
  pushed=0
  while [ "$attempt" -le "$MAX_RETRIES" ]; do
    if git -C "$REPO" push origin "$branch" --force-with-lease; then
      pushed=1
      break
    fi
    sleep_s=$((attempt * 2))
    echo "drain: push $branch attempt $attempt failed, retrying in ${sleep_s}s"
    sleep "$sleep_s"
    # Re-fetch before retry in case origin advanced between attempts.
    git -C "$REPO" fetch origin "$branch" 2>/dev/null || true
    attempt=$((attempt + 1))
  done
  if [ "$pushed" -ne 1 ]; then
    echo "drain: FINAL FAILURE pushing $branch — archiving"
    failed_branches+=("$branch")
  fi
done <<< "$branches"

if [ "${#failed_branches[@]}" -gt 0 ]; then
  mkdir -p "$BACKUP_DIR"
  for branch in "${failed_branches[@]}"; do
    safe=$(echo "$branch" | tr '/' '_')
    wt_path="$WORKTREES_BASE/${branch#session/}"
    tarball="$BACKUP_DIR/${safe}.tar.gz"
    if [ -d "$wt_path" ]; then
      tar -czf "$tarball" -C "$wt_path" . || true
      echo "drain: archived $wt_path -> $tarball"
    fi
    sha=$(git -C "$REPO" rev-parse "$branch" 2>/dev/null || echo "unknown")
    echo "$branch $sha" >> "$BACKUP_DIR/manifest.txt"
  done
  echo "drain: $(wc -l < "$BACKUP_DIR/manifest.txt") branch(es) failed; deploy must abort"
  exit 1
fi

echo "drain: all $(echo "$branches" | wc -l) session branches pushed"
exit 0
