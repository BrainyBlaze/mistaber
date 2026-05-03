# dashboard/backend/app/services/git_service.py
"""Git operations service for session management.

Handles creating branches and worktrees for encoding sessions.
Each session gets its own isolated worktree to work in.
"""

import os
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

from app.services.git_audit import audit_git_op


class MergeConflictError(Exception):
    """Genuine git merge conflict — requires manual resolution."""


class MergePushExhaustedError(Exception):
    """All retry attempts on push-after-merge failed."""


@dataclass
class WorktreeInfo:
    """Information about a created worktree."""

    branch_name: str
    worktree_path: str
    success: bool
    error: Optional[str] = None


def _find_repo_root() -> Path:
    """Find the main git repository root.

    Handles both regular repos and worktrees by finding the main .git directory.
    Falls back to MISTABER_ONTOLOGY env var in Docker containers.
    """
    # Docker fallback: derive from MISTABER_ONTOLOGY env var
    # e.g. /app/mistaber/ontology -> /app
    ont = os.environ.get("MISTABER_ONTOLOGY")
    if ont:
        candidate = Path(ont).parent.parent
        if (candidate / ".git").exists():
            return candidate

    current = Path(__file__).resolve().parent

    for _ in range(10):
        git_path = current / ".git"

        if git_path.exists():
            if git_path.is_dir():
                # Regular repo - this is the root
                return current
            elif git_path.is_file():
                # Worktree - parse gitdir to find main repo
                content = git_path.read_text().strip()
                if content.startswith("gitdir:"):
                    # Format: "gitdir: /path/to/main/.git/worktrees/name"
                    main_git = Path(content.split(":", 1)[1].strip())
                    # Go up from .git/worktrees/name to main repo
                    main_repo = main_git.parent.parent.parent
                    if (main_repo / ".git").is_dir():
                        return main_repo

        parent = current.parent
        if parent == current:
            break
        current = parent

    raise RuntimeError("Could not find git repository root")


def _sanitize_branch_name(name: str) -> str:
    """Sanitize a string to be a valid git branch name.

    Replaces spaces and special characters with underscores.
    """
    # Replace spaces and common separators with underscores
    name = re.sub(r"[\s:]+", "_", name)
    # Remove invalid git branch characters — no / allowed
    name = re.sub(r"[^\w\-.]", "", name)
    # Remove leading dots (prevents hidden-file-style branch names)
    name = name.lstrip(".")
    # Remove leading/trailing underscores
    name = name.strip("_")
    return name or "session"


def _run_git_command(args: list[str], cwd: Path) -> Tuple[bool, str, str]:
    """Run a git command and return (success, stdout, stderr)."""
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)


@audit_git_op("create_session_worktree")
def create_session_worktree(session_name: str, user_label: str) -> WorktreeInfo:
    """Create a new git branch and worktree for a session.

    Args:
        session_name: Human-readable session name (e.g., "YD 87:3")
        user_label: Identifier used in branch + worktree paths. Callers
            should pass the human-readable username (not the UUID), so
            session branches read as `session/levi/yd_87_8` rather than
            `session/687d3b39-…/yd_87_8`. The label is sanitized to
            git-safe characters before use.

    Creates:
        - Git branch: session/{sanitized_user_label}/{sanitized_name}
        - Worktree at: .worktrees/sessions/{sanitized_user_label}/{sanitized_name}/

    Returns:
        WorktreeInfo with branch name, worktree path, and status
    """
    try:
        repo_root = _find_repo_root()
    except RuntimeError as e:
        return WorktreeInfo(
            branch_name="",
            worktree_path="",
            success=False,
            error=str(e),
        )

    user_segment = _sanitize_branch_name(user_label)

    # Sanitize session name for git branch
    branch_name = f"session/{user_segment}/{_sanitize_branch_name(session_name)}"

    # Worktree path under .worktrees/sessions/{user_segment} directory
    sessions_dir = repo_root / ".worktrees" / "sessions" / user_segment
    worktree_path = sessions_dir / _sanitize_branch_name(session_name)

    # Create sessions directory if needed
    sessions_dir.mkdir(parents=True, exist_ok=True)

    # Check if worktree already exists
    if worktree_path.exists():
        return WorktreeInfo(
            branch_name=branch_name,
            worktree_path=str(worktree_path),
            success=False,
            error=f"Worktree already exists at {worktree_path}",
        )

    # Check if branch already exists
    success, stdout, stderr = _run_git_command(["rev-parse", "--verify", branch_name], repo_root)

    if success:
        # Branch exists - create worktree from existing branch
        success, stdout, stderr = _run_git_command(
            ["worktree", "add", str(worktree_path), branch_name], repo_root
        )
    else:
        # Branch doesn't exist - create new branch and worktree from HEAD
        success, stdout, stderr = _run_git_command(
            ["worktree", "add", "-b", branch_name, str(worktree_path), "HEAD"], repo_root
        )

    if not success:
        return WorktreeInfo(
            branch_name=branch_name,
            worktree_path=str(worktree_path),
            success=False,
            error=f"Failed to create worktree: {stderr}",
        )

    # Copy .mcp.json to worktree for MCP server access
    mcp_source = Path("/app/.mcp.json")
    if mcp_source.exists():
        import shutil

        shutil.copy2(str(mcp_source), str(worktree_path / ".mcp.json"))

    # Publish the new branch to origin so it's visible on GitHub from
    # session creation. Without this, the branch only appears on the
    # remote at commit phase (commit_and_push_worktree) or via the
    # explicit publish_session GraphQL mutation — leading to the user-
    # observed "session in dashboard but not in git" symptom.
    # If the push fails (no network, no remote, branch protection),
    # the worktree is still usable locally and the user can retry via
    # publish_session; do not fail the creation.
    push_ok, _, push_stderr = _run_git_command(
        ["push", "-u", "origin", branch_name], worktree_path
    )
    if not push_ok:
        # Best-effort logging. The audit row written by @audit_git_op
        # only captures the outermost call; this push step is internal,
        # so its failure has to surface elsewhere. Stderr-only here so
        # tests can still parse stdout.
        import sys

        print(
            f"create_session_worktree: push for {branch_name} failed (worktree "
            f"created, branch local-only): {push_stderr.strip()}",
            file=sys.stderr,
        )

    return WorktreeInfo(
        branch_name=branch_name,
        worktree_path=str(worktree_path),
        success=True,
    )


@audit_git_op("remove_session_worktree")
def remove_session_worktree(session_name: str, user_id: str) -> Tuple[bool, Optional[str]]:
    """Remove a session's worktree.

    Args:
        session_name: Session name used when creating the worktree
        user_id: User ID for isolation

    Returns:
        (success, error_message)
    """
    try:
        repo_root = _find_repo_root()
    except RuntimeError as e:
        return False, str(e)

    sanitized_name = _sanitize_branch_name(session_name)
    worktree_path = repo_root / ".worktrees" / "sessions" / user_id / sanitized_name

    # Remove worktree
    success, stdout, stderr = _run_git_command(
        ["worktree", "remove", str(worktree_path), "--force"], repo_root
    )

    if not success:
        return False, f"Failed to remove worktree: {stderr}"

    # Optionally delete the branch (only if it was created for this session)
    # For now, keep the branch for safety

    return True, None


def list_session_worktrees() -> list[dict]:
    """List all session worktrees.

    Returns:
        List of worktree info dicts with 'path', 'branch', 'head' keys
    """
    try:
        repo_root = _find_repo_root()
    except RuntimeError:
        return []

    success, stdout, stderr = _run_git_command(["worktree", "list", "--porcelain"], repo_root)

    if not success:
        return []

    worktrees = []
    current_worktree: dict[str, str] = {}

    for line in stdout.strip().split("\n"):
        if not line:
            if current_worktree:
                # Only include session worktrees (in .worktrees/sessions/)
                path = current_worktree.get("worktree", "")
                if "/.worktrees/sessions/" in path:
                    worktrees.append(current_worktree)
                current_worktree = {}
        elif line.startswith("worktree "):
            current_worktree["worktree"] = line[9:]
        elif line.startswith("HEAD "):
            current_worktree["head"] = line[5:]
        elif line.startswith("branch "):
            current_worktree["branch"] = line[7:]

    # Don't forget last worktree
    if current_worktree:
        path = current_worktree.get("worktree", "")
        if "/.worktrees/sessions/" in path:
            worktrees.append(current_worktree)

    return worktrees


def get_repo_root() -> str:
    """Get the repository root path.

    Returns:
        Absolute path to the git repository root
    """
    return str(_find_repo_root())


@audit_git_op("remove_worktree_by_path")
def remove_worktree_by_path(worktree_path: str) -> Tuple[bool, Optional[str]]:
    """Remove a worktree given its absolute path.

    Unlike remove_session_worktree which derives the path from name+user_id,
    this takes the path directly from the DB record.

    Returns:
        (success, error_message)
    """
    try:
        repo_root = _find_repo_root()
    except RuntimeError as e:
        return False, str(e)

    success, stdout, stderr = _run_git_command(
        ["worktree", "remove", worktree_path, "--force"], repo_root
    )
    if not success:
        return False, f"Failed to remove worktree: {stderr}"
    return True, None


@audit_git_op("sync_worktree")
def sync_worktree(worktree_path: str, branch_name: str) -> Tuple[bool, Optional[str]]:
    """Fetch origin and reset worktree to match remote branch.

    Returns:
        (success, error_message)
    """
    wt = Path(worktree_path)
    if not wt.exists():
        return False, f"Worktree path does not exist: {worktree_path}"

    success, _, stderr = _run_git_command(["fetch", "origin"], wt)
    if not success:
        return False, f"Fetch failed: {stderr}"

    success, _, stderr = _run_git_command(["reset", "--hard", f"origin/{branch_name}"], wt)
    if not success:
        return False, f"Reset failed: {stderr}"

    return True, None


@audit_git_op("push_worktree_branch")
def push_worktree_branch(worktree_path: str, branch_name: str) -> Tuple[bool, Optional[str]]:
    """Push worktree branch to remote origin.

    Returns:
        (success, error_message)
    """
    wt = Path(worktree_path)
    if not wt.exists():
        return False, f"Worktree path does not exist: {worktree_path}"

    success, _, stderr = _run_git_command(["push", "-u", "origin", branch_name], wt)
    if not success:
        return False, f"Push failed: {stderr}"

    return True, None


@audit_git_op("commit_and_push_worktree")
def commit_and_push_worktree(worktree_path: str, message: str) -> Tuple[bool, Optional[str]]:
    """Stage all, commit, and push in a worktree.

    Returns success even if there is nothing to commit (clean tree).

    Returns:
        (success, error_message)
    """
    wt = Path(worktree_path)
    if not wt.exists():
        return False, f"Worktree path does not exist: {worktree_path}"

    # Stage all changes
    success, _, stderr = _run_git_command(["add", "-A"], wt)
    if not success:
        return False, f"Stage failed: {stderr}"

    # Commit (allow nothing-to-commit to succeed)
    success, _, stderr = _run_git_command(["commit", "-m", message], wt)
    if not success and "nothing to commit" not in stderr:
        return False, f"Commit failed: {stderr}"

    # Push. Resolve the branch name before pushing so we never push from
    # detached HEAD (which silently falls back to a synthetic ref). Refuse
    # to push if the worktree is detached — caller must repair the
    # worktree before retrying. See issue #11.
    ok_branch, branch_out, branch_err = _run_git_command(["rev-parse", "--abbrev-ref", "HEAD"], wt)
    if not ok_branch:
        return False, f"Failed to resolve branch name: {branch_err}"
    branch_name = branch_out.strip()
    if not branch_name or branch_name == "HEAD":
        return False, (
            "Cannot push: worktree is in detached HEAD state. "
            "Run `git checkout -b <branch>` in the worktree first."
        )

    success, _, stderr = _run_git_command(["push", "-u", "origin", branch_name], wt)
    if not success:
        return False, f"Push failed: {stderr}"

    return True, None


@audit_git_op("merge_branch_into_main")
def merge_branch_into_main(branch_name: str) -> Tuple[bool, Optional[str]]:
    """Merge a session branch into main and push, with retry on remote-advance.

    Up to 3 attempts. Each attempt fetches origin/main, fast-forwards local
    main, performs a --no-ff merge of the session branch, and pushes. If the
    push is rejected (remote advanced during our window), we rewind the local
    merge via reset --hard origin/main, back off exponentially (2**attempt s),
    and retry.

    Raises:
        MergeConflictError: genuine content conflict — manual resolution needed.
        MergePushExhaustedError: all 3 attempts rejected by remote.

    Returns:
        (True, None) on success, (False, err) on non-retryable git failure.
    """
    repo = _find_repo_root()
    MAX_ATTEMPTS = 3
    for attempt in range(1, MAX_ATTEMPTS + 1):
        ok, _, err = _run_git_command(["fetch", "origin", "main"], cwd=repo)
        if not ok:
            return False, f"fetch failed: {err}"

        ok, _, err = _run_git_command(["checkout", "main"], cwd=repo)
        if not ok:
            return False, f"checkout main failed: {err}"

        ok, _, err = _run_git_command(
            ["merge", "--ff-only", "origin/main"],
            cwd=repo,
        )
        if not ok:
            return False, f"fast-forward of main failed: {err}"

        ok, _, err = _run_git_command(
            ["merge", "--no-ff", branch_name, "-m", f"merge {branch_name}"],
            cwd=repo,
        )
        if not ok:
            if "CONFLICT" in err:
                _run_git_command(["merge", "--abort"], cwd=repo)
                raise MergeConflictError(err)
            return False, f"merge failed: {err}"

        ok, _, err = _run_git_command(["push", "origin", "main"], cwd=repo)
        if ok:
            return True, None
        if "rejected" not in err.lower():
            return False, f"push failed: {err}"

        # Remote-advance race: rewind merge, back off, retry.
        _run_git_command(["reset", "--hard", "origin/main"], cwd=repo)
        if attempt < MAX_ATTEMPTS:
            time.sleep(2**attempt)

    raise MergePushExhaustedError(f"push of {branch_name} into main rejected {MAX_ATTEMPTS} times")


@audit_git_op("delete_remote_branch")
def delete_remote_branch(branch_name: str) -> Tuple[bool, Optional[str]]:
    """Delete a branch from remote origin.

    Returns:
        (success, error_message)
    """
    try:
        repo_root = _find_repo_root()
    except RuntimeError as e:
        return False, str(e)

    success, _, stderr = _run_git_command(["push", "origin", "--delete", branch_name], repo_root)
    if not success:
        return False, f"Delete remote branch failed: {stderr}"

    return True, None


@audit_git_op("restore_worktree_from_remote")
def restore_worktree_from_remote(session) -> bool:
    """Restore a session's worktree from its remote branch.

    Used during startup to recover worktrees lost after container rebuild.

    Args:
        session: Session DB model with branch_name and worktree_path.

    Returns:
        True if worktree was successfully restored, False otherwise.
    """
    if not session.branch_name or not session.worktree_path:
        return False

    try:
        repo_root = _find_repo_root()
    except RuntimeError:
        return False

    worktree_path = Path(session.worktree_path)

    # Fetch latest from remote
    _run_git_command(["fetch", "origin"], repo_root)

    # Check if branch exists on remote
    remote_ref = f"origin/{session.branch_name}"
    success, _, _ = _run_git_command(["rev-parse", "--verify", remote_ref], repo_root)
    if not success:
        return False

    # Create parent directories
    worktree_path.parent.mkdir(parents=True, exist_ok=True)

    # Create worktree with a local branch tracking the remote ref. The `-b`
    # flag is REQUIRED — `git worktree add <path> origin/<branch>` checks
    # out the remote-tracking ref directly, which always produces detached
    # HEAD. Mirrors the initial creation path at lines 165–168.
    # See issue #11 (https://github.com/BrainyBlaze/mistaber/issues/11).
    success, _, stderr = _run_git_command(
        ["worktree", "add", "-b", session.branch_name, str(worktree_path), remote_ref],
        repo_root,
    )
    if not success:
        return False

    # Copy .mcp.json to restored worktree
    mcp_source = Path("/app/.mcp.json")
    if mcp_source.exists() and worktree_path.exists():
        import shutil

        shutil.copy2(str(mcp_source), str(worktree_path / ".mcp.json"))

    return True
