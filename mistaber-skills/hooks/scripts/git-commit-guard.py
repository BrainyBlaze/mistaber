#!/usr/bin/env python3
"""
Git Commit Guard Hook

Event: PreToolUse (Bash)
Purpose: Require review approval before committing ontology changes.

This hook:
1. Detects git commit commands
2. Checks if ontology files are staged
3. BLOCKS commit if review checkpoint not approved
"""

import json
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


def load_session_state() -> dict | None:
    """Load existing session state."""
    session_path = Path(".mistaber-session.yaml")
    if not session_path.exists():
        return None

    if yaml is None:
        return None

    try:
        with open(session_path, "r") as f:
            return yaml.safe_load(f)
    except Exception:
        return None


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
        r'^git\s+commit\b',
        r'&&\s*git\s+commit\b',
        r';\s*git\s+commit\b',
    ]
    return any(re.search(pattern, command) for pattern in patterns)


def has_ontology_files_staged() -> bool:
    """Check if any ontology .lp files are staged for commit."""
    try:
        result = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode != 0:
            return False

        staged_files = result.stdout.strip().split('\n')

        for file in staged_files:
            if file.endswith('.lp') and 'ontology' in file:
                return True

        return False
    except Exception:
        return False


def get_staged_ontology_files() -> list[str]:
    """Get list of staged ontology files."""
    try:
        result = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode != 0:
            return []

        staged_files = result.stdout.strip().split('\n')
        return [f for f in staged_files if f.endswith('.lp') and 'ontology' in f]
    except Exception:
        return []


def main():
    """Main hook execution."""
    tool_input = sys.argv[1] if len(sys.argv) > 1 else "{}"

    command = parse_bash_command(tool_input)

    output = {
        "continue": True,
        "message": ""
    }

    # Only check git commit commands
    if not is_git_commit_command(command):
        print(json.dumps(output))
        return 0

    # Check if ontology files are staged
    if not has_ontology_files_staged():
        # Not committing ontology files - allow
        print(json.dumps(output))
        return 0

    # Ontology files are being committed - check review approval
    session = load_session_state()

    if session is None:
        # No session - block
        ontology_files = get_staged_ontology_files()
        output["continue"] = False
        output["message"] = (
            "🚫 **BLOCKED: No Active Encoding Session**\n\n"
            "Cannot commit ontology files without approved encoding session.\n\n"
            f"**Staged ontology files:**\n"
            f"{chr(10).join('  • ' + f for f in ontology_files)}\n\n"
            "The encoding workflow requires:\n"
            "1. Corpus preparation → approval\n"
            "2. HLL encoding → approval\n"
            "3. Validation → approval\n"
            "4. Review → approval\n"
            "5. Then commit\n\n"
            "Start with: \"Prepare corpus for YD {siman}:{seif}\""
        )
        print(json.dumps(output))
        return 1

    # Check checkpoint status
    checkpoints = session.get("checkpoints", {})
    review_status = checkpoints.get("review", {}).get("status", "not_started")
    validate_status = checkpoints.get("validate", {}).get("status", "not_started")

    if review_status != "approved":
        ontology_files = get_staged_ontology_files()

        # More specific error based on what's missing
        if validate_status != "approved":
            missing = "validation and review"
        else:
            missing = "review"

        output["continue"] = False
        output["message"] = (
            f"🚫 **BLOCKED: {missing.title()} Not Approved**\n\n"
            f"Cannot commit ontology files without approved {missing}.\n\n"
            f"**Staged ontology files:**\n"
            f"{chr(10).join('  • ' + f for f in ontology_files)}\n\n"
            f"**Current checkpoint status:**\n"
            f"  • corpus-prep: {checkpoints.get('corpus-prep', {}).get('status', 'not_started')}\n"
            f"  • hll-encode: {checkpoints.get('hll-encode', {}).get('status', 'not_started')}\n"
            f"  • validate: {validate_status}\n"
            f"  • review: {review_status}\n\n"
            "Complete the remaining checkpoints before committing."
        )
        print(json.dumps(output))
        return 1

    # All checkpoints approved - allow commit
    ontology_files = get_staged_ontology_files()
    output["message"] = (
        f"✅ Git commit guard: Review approved\n"
        f"   Committing {len(ontology_files)} ontology file(s)"
    )
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
