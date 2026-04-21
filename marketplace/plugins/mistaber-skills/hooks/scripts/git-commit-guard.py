#!/usr/bin/env python3
"""
Git Commit Guard Hook

Event: PreToolUse (Bash)
Purpose: Require review approval before committing ontology changes.

This hook:
1. Detects git commit commands
2. Checks if ontology files are staged
3. BLOCKS commit if review checkpoint not approved (via dashboard API)
4. Fail-safe: blocks if API is unreachable
"""

import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

try:
    import mistaber_client
except ImportError:
    mistaber_client = None


def parse_bash_command(tool_input: str) -> str:
    """Extract bash command from tool input."""
    try:
        data = json.loads(tool_input)
        return data.get("command", "")
    except json.JSONDecodeError:
        return tool_input


def is_git_commit_command(command: str) -> bool:
    """Check if command is a git commit."""
    # Match various git commit patterns
    patterns = [
        r"^git\s+commit\b",
        r"&&\s*git\s+commit\b",
        r";\s*git\s+commit\b",
    ]
    return any(re.search(pattern, command) for pattern in patterns)


def is_git_push_command(command: str) -> bool:
    """Check if command is a git push."""
    patterns = [
        r"^git\s+push\b",
        r"&&\s*git\s+push\b",
        r";\s*git\s+push\b",
    ]
    return any(re.search(pattern, command) for pattern in patterns)


def is_push_to_protected_branch(command: str) -> bool:
    """Check if a git push targets main or master."""
    # Match: git push origin main, git push -u origin main, etc.
    patterns = [
        r"git\s+push\s+.*\b(main|master)\b",
        r"git\s+push\s+.*\borigin\s+(main|master)\b",
    ]
    return any(re.search(pattern, command) for pattern in patterns)


def is_push_to_session_branch(command: str) -> bool:
    """Check if a git push targets a session/* branch."""
    return bool(re.search(r"git\s+push\s+.*\bsession/", command))


def has_ontology_files_staged() -> bool:
    """Check if any ontology .lp files are staged for commit."""
    try:
        result = subprocess.run(
            ["git", "diff", "--cached", "--name-only"], capture_output=True, text=True, timeout=5
        )

        if result.returncode != 0:
            return False

        staged_files = result.stdout.strip().split("\n")

        for file in staged_files:
            if file.endswith(".lp") and "ontology" in file:
                return True

        return False
    except Exception:
        return False


def get_staged_ontology_files() -> list[str]:
    """Get list of staged ontology files."""
    try:
        result = subprocess.run(
            ["git", "diff", "--cached", "--name-only"], capture_output=True, text=True, timeout=5
        )

        if result.returncode != 0:
            return []

        staged_files = result.stdout.strip().split("\n")
        return [f for f in staged_files if f.endswith(".lp") and "ontology" in f]
    except Exception:
        return []


def check_review_status() -> dict | None:
    """Check review checkpoint status via the API.

    Returns:
        Dict with 'review' and 'validate' status, or None if API unreachable.
    """
    if mistaber_client is None:
        return None

    try:
        review_cp = mistaber_client.get_checkpoint("review")
        validate_cp = mistaber_client.get_checkpoint("validate")

        if review_cp is None and validate_cp is None:
            return None

        return {
            "review": review_cp.get("status", "not_started") if review_cp else "not_started",
            "validate": validate_cp.get("status", "not_started") if validate_cp else "not_started",
            "corpus-prep": "unknown",
            "hll-encode": "unknown",
        }
    except Exception:
        return None


def check_full_status() -> dict | None:
    """Check all checkpoint statuses via the API for display purposes.

    Returns:
        Dict with all checkpoint statuses, or None if API unreachable.
    """
    if mistaber_client is None:
        return None

    try:
        state = mistaber_client.get_state()
        if state is None:
            return None

        checkpoints = state.get("checkpoints", {})
        # Handle list format from API
        if isinstance(checkpoints, list):
            checkpoints = {cp["phase"]: cp for cp in checkpoints}

        return {name: data.get("status", "not_started") for name, data in checkpoints.items()}
    except Exception:
        return None


def main():
    """Main hook execution."""
    tool_input = sys.argv[1] if len(sys.argv) > 1 else "{}"

    command = parse_bash_command(tool_input)

    output = {"continue": True, "message": ""}

    # Only check git commit and git push commands
    if not is_git_commit_command(command) and not is_git_push_command(command):
        print(json.dumps(output))
        return 0

    # Check git commit commands
    if is_git_commit_command(command):
        # Check if ontology files are staged
        if not has_ontology_files_staged():
            # Not committing ontology files - allow
            print(json.dumps(output))
            return 0

        # Ontology files are being committed - check review approval via API
        statuses = check_review_status()

        if statuses is None:
            # API unreachable. Fail closed only when we appear to be inside an
            # active dashboard session; otherwise (third-party install, local
            # dev, no dashboard running) fail open with a warning so normal
            # commits work.
            in_session = bool(os.environ.get("MISTABER_SESSION_ID")) and bool(
                os.environ.get("MISTABER_API_KEY")
            )
            ontology_files = get_staged_ontology_files()
            if in_session:
                output["continue"] = False
                output["message"] = (
                    "BLOCKED: Cannot Verify Review Status\n\n"
                    "Cannot commit ontology files: the Mistaber dashboard API is unreachable.\n"
                    "Review approval must be verified before committing.\n\n"
                    f"**Staged ontology files:**\n"
                    f"{chr(10).join('  - ' + f for f in ontology_files)}\n\n"
                    "Ensure the dashboard is running and MISTABER_SESSION_ID is set,\n"
                    "then try again."
                )
                print(json.dumps(output))
                return 2
            output["message"] = (
                "git-commit-guard: no MISTABER_SESSION_ID set — "
                f"skipping review-status verification for {len(ontology_files)} ontology file(s)"
            )
            print(json.dumps(output))
            return 0

        review_status = statuses.get("review", "not_started")
        validate_status = statuses.get("validate", "not_started")

        if review_status != "approved":
            ontology_files = get_staged_ontology_files()

            # More specific error based on what's missing
            if validate_status != "approved":
                missing = "validation and review"
            else:
                missing = "review"

            # Get full status for display
            full_statuses = check_full_status() or statuses

            output["continue"] = False
            output["message"] = (
                f"BLOCKED: {missing.title()} Not Approved\n\n"
                f"Cannot commit ontology files without approved {missing}.\n\n"
                f"**Staged ontology files:**\n"
                f"{chr(10).join('  - ' + f for f in ontology_files)}\n\n"
                f"**Current checkpoint status:**\n"
                f"  - corpus-prep: {full_statuses.get('corpus-prep', 'not_started')}\n"
                f"  - hll-encode: {full_statuses.get('hll-encode', 'not_started')}\n"
                f"  - validate: {full_statuses.get('validate', validate_status)}\n"
                f"  - review: {review_status}\n\n"
                "Complete the remaining checkpoints before committing."
            )
            print(json.dumps(output))
            return 2

        # All checkpoints approved - allow commit
        ontology_files = get_staged_ontology_files()
        output["message"] = (
            f"Git commit guard: Review approved\n   Committing {len(ontology_files)} ontology file(s)"
        )
        print(json.dumps(output))
        return 0

    # Check git push commands
    if is_git_push_command(command):
        if is_push_to_protected_branch(command):
            output["continue"] = False
            output["message"] = (
                "BLOCKED: Push to Protected Branch\n\n"
                "Cannot push directly to main or master.\n"
                "Session branches are pushed automatically during the commit phase.\n"
                "If you need to merge, create a Pull Request instead."
            )
            print(json.dumps(output))
            return 2

        if not is_push_to_session_branch(command):
            # Allow push but warn if not a session branch
            output["message"] = "Git push guard: Allowing push (non-protected branch)"

        print(json.dumps(output))
        return 0


if __name__ == "__main__":
    sys.exit(main())
