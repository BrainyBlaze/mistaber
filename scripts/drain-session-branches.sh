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

# Fetch origin/main so the merged-branch check below sees the current state.
# Failure is non-fatal — we fall through and push everything, which is the
# conservative direction (better to push a merged branch than lose an unmerged
# one).  But we MUST surface the failure so operators can correlate unexpected
# zombie-branch pushes with a stale origin/main view.
echo "drain: fetching origin/main to check for merged branches"
if ! _fetch_err=$(git -C "$REPO" fetch origin main 2>&1); then
  echo "drain: WARNING — fetch origin/main failed; merged-branch guard is disabled for this run, pushing all branches" >&2
  echo "drain:   fetch error: $_fetch_err" >&2
fi
unset _fetch_err

while IFS= read -r branch; do
  # Skip branches whose tip is already reachable from origin/main — those
  # were merged via a --no-ff PR merge and intentionally deleted from GitHub.
  # Re-pushing them would resurrect zombie branches on every deploy.
  # Note: this check passes for --no-ff merges (branch tip becomes an ancestor
  # of the merge commit on main).  Squash-merged branches still get pushed
  # (squash creates a new commit, so the original tip is not an ancestor).
  if git -C "$REPO" merge-base --is-ancestor "$branch" "origin/main" 2>/dev/null; then
    echo "drain: $branch is merged into origin/main — skipping push"
    continue
  fi

  echo "drain: pushing $branch"
  attempt=1
  pushed=0
  # Drain uses `--force` (not `--force-with-lease`) on purpose: the
  # container is the single authoritative writer for session/* branches,
  # and drain's contract is "preserve local state before teardown".
  # `--force-with-lease` kept rejecting with "stale info" when origin's
  # ref had drifted from the container's remote-tracking ref (which
  # only refreshes for the deploy branch on boot). Refreshing via
  # `git fetch origin <branch>` doesn't reliably update the lease
  # target across all ref encodings (verified: unicode branch names
  # like `дерех_бишуль` still fail after fetch). Plain `--force`
  # bypasses the lease entirely — correct for this use case.
  while [ "$attempt" -le "$MAX_RETRIES" ]; do
    if git -C "$REPO" push origin "$branch" --force; then
      pushed=1
      break
    fi
    sleep_s=$((attempt * 2))
    echo "drain: push $branch attempt $attempt failed, retrying in ${sleep_s}s"
    sleep "$sleep_s"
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
