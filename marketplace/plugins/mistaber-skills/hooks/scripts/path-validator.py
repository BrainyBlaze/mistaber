#!/usr/bin/env python3
"""
Worktree Path Validator Hook

Event: PreToolUse (Write, Edit, Read, Glob, Grep, Bash)
Purpose: Enforce worktree sandboxing so agents never read/write outside
         their assigned session worktree.

Each encoding session runs in an isolated git worktree, e.g.
  /app/.worktrees/sessions/yd-87-3/
The path is provided via WORKTREE_PATH (set by session-init).
"""

import json
import os
import re
import sys

# Paths the agent must never write to. System paths are always blocked; the
# host-user-specific `.ssh` / `.claude` are blocked inside our canonical
# container (APP_ROOT=/app, APP_USER=app) and can be overridden by operators
# of other deploys via MISTABER_BLOCKED_WRITE_PREFIXES (colon-separated).
APP_ROOT = os.environ.get("APP_ROOT", "/app")
_extra = os.environ.get("MISTABER_BLOCKED_WRITE_PREFIXES", "")
BLOCKED_WRITE_PREFIXES = [
    "/etc",
    "/var",
    "/root",
    "/home/app/.ssh",
    "/home/app/.claude",
] + [p for p in _extra.split(":") if p]
BLOCKED_READ_PATHS = ["/etc/shadow", "/etc/passwd", "/root"]
BLOCKED_READ_PREFIXES = ["/root/", "/home/app/.ssh/"]
WORKTREE_SESSIONS_SEGMENT = ".worktrees/sessions/"
MAIN_ONTOLOGY_PREFIX = f"{APP_ROOT}/mistaber/ontology/"


def parse_tool_input(tool_input: str) -> dict:
    try:
        return json.loads(tool_input)
    except json.JSONDecodeError:
        return {}


def resolve(path: str) -> str:
    """Normalize and resolve a path (handles .., symlinks, ~)."""
    return os.path.realpath(os.path.expanduser(path))


def block(message: str) -> dict:
    return {"continue": False, "message": message}


def allow(message: str = "") -> dict:
    return {"continue": True, "message": message}


def is_within(path: str, prefix: str) -> bool:
    """Check if resolved path is inside prefix directory."""
    norm = prefix if prefix.endswith("/") else prefix + "/"
    return path == prefix or path.startswith(norm)


def check_write_path(file_path: str, worktree: str) -> dict:
    """Validate a file path for Write/Edit operations."""
    resolved = resolve(file_path)

    # Block sensitive system paths
    for prefix in BLOCKED_WRITE_PREFIXES:
        if is_within(resolved, prefix):
            return block(
                f"BLOCKED: Write to restricted path\n"
                f"  Path: {file_path} -> {resolved}\n"
                f"  Writing to {prefix} is not allowed."
            )

    # Block writes to main repo ontology (must use worktree copy)
    if is_within(resolved, MAIN_ONTOLOGY_PREFIX):
        wt = worktree.rstrip("/") if worktree else "<WORKTREE>"
        return block(
            f"BLOCKED: Write to main repo ontology\n"
            f"  Path: {file_path} -> {resolved}\n"
            f"  Use your worktree copy instead: {wt}/mistaber/ontology/"
        )

    # Enforce worktree containment for absolute paths
    if worktree and os.path.isabs(file_path):
        resolved_wt = resolve(worktree)

        # Block writes into another session's worktree
        if WORKTREE_SESSIONS_SEGMENT in resolved and not is_within(resolved, resolved_wt):
            return block(
                f"BLOCKED: Write to another session's worktree\n"
                f"  Path: {file_path} -> {resolved}\n"
                f"  Your worktree: {worktree}\n"
                f"  You may only write within your own worktree."
            )

        # General containment
        if not is_within(resolved, resolved_wt):
            return block(
                f"BLOCKED: Write outside worktree\n"
                f"  Path: {file_path} -> {resolved}\n"
                f"  Your worktree: {worktree}\n"
                f"  All writes must be within your session worktree."
            )

    return allow()


def check_read_path(file_path: str, worktree: str) -> dict:
    """Validate a file path for Read/Glob/Grep operations."""
    resolved = resolve(file_path)

    for blocked in BLOCKED_READ_PATHS:
        if resolved == blocked:
            return block(f"BLOCKED: Reading {blocked} is not allowed.\n  Path: {file_path}")

    for prefix in BLOCKED_READ_PREFIXES:
        if resolved.startswith(prefix):
            return block(f"BLOCKED: Reading from {prefix} is not allowed.\n  Path: {file_path}")

    # Reads from /app/ (main repo) and current worktree are allowed
    return allow()


def check_bash_command(command: str, worktree: str) -> dict:
    """Validate Bash commands for artifact copy/move escapes."""
    if not worktree:
        return allow()

    resolved_wt = resolve(worktree)
    wt_display = worktree.rstrip("/")

    # Detect cp/mv from .mistaber-artifacts/
    # Handles flags, chained cd && cp, etc.
    artifact_re = re.compile(
        r"(?:^|&&|;)\s*"
        r"(?:cd\s+\S+\s*(?:&&|;)\s*)?"
        r"(?:cp|mv)\s+(?:-[a-zA-Z]+\s+)*"
        r"\S*\.mistaber-artifacts/\S+\s+"
        r"(\S+)"
    )

    for match in artifact_re.finditer(command):
        dest = match.group(1)
        effective_dest = dest

        # If there's a cd prefix, compose the effective destination
        cd_match = re.search(
            r"cd\s+(\S+)\s*(?:&&|;)",
            command[: match.start() + len(match.group(0))],
        )
        if cd_match and not os.path.isabs(dest):
            effective_dest = os.path.join(cd_match.group(1), dest)

        resolved_dest = resolve(effective_dest)

        if not is_within(resolved_dest, resolved_wt):
            return block(
                f"BLOCKED: Artifact copy escapes worktree\n\n"
                f"Artifacts must be copied WITHIN the worktree.\n"
                f"  Wrong:   cp .mistaber-artifacts/... mistaber/corpus/...  (goes to main repo root)\n"
                f"  Correct: cp .mistaber-artifacts/... {wt_display}/mistaber/corpus/...\n"
                f"  Your worktree: {worktree}\n\n"
                f"  Detected destination: {dest} -> {resolved_dest}"
            )

    return allow()


def main():
    """Main hook execution."""
    tool_input = sys.argv[1] if len(sys.argv) > 1 else "{}"
    tool_name = os.environ.get("TOOL_NAME", "")
    worktree = os.environ.get("WORKTREE_PATH", "")

    data = parse_tool_input(tool_input)
    output = allow()

    # Fail-safe: if no worktree, allow everything (non-session usage)
    if not worktree:
        output["message"] = "path-validator: WORKTREE_PATH not set, skipping checks"
        print(json.dumps(output))
        return 0

    if tool_name in ("Write", "Edit"):
        file_path = data.get("file_path", "")
        if file_path:
            output = check_write_path(file_path, worktree)

    elif tool_name in ("Read", "Glob", "Grep"):
        file_path = data.get("file_path", "") or data.get("path", "")
        if file_path:
            output = check_read_path(file_path, worktree)

    elif tool_name == "Bash":
        command = data.get("command", "")
        if command:
            output = check_bash_command(command, worktree)

    print(json.dumps(output))
    return 0 if output["continue"] else 2


if __name__ == "__main__":
    sys.exit(main())
