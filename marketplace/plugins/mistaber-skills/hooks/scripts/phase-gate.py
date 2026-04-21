#!/usr/bin/env python3
"""
Phase Gate Enforcement Hook

Event: PreToolUse (Write, Edit)
Purpose: Prevent out-of-order writes to ontology files.

This hook:
1. Checks if the target file is an ontology .lp file
2. Verifies the appropriate checkpoint is approved via the dashboard API
3. BLOCKS the operation if workflow order is violated
"""

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

try:
    import mistaber_client
except ImportError:
    mistaber_client = None


def parse_tool_input(tool_input: str) -> dict:
    """Parse tool input to extract file path."""
    try:
        data = json.loads(tool_input)
        return data
    except json.JSONDecodeError:
        # Try to extract file_path from string representation
        match = re.search(r'file_path["\s:]+([^\s"]+)', tool_input)
        if match:
            return {"file_path": match.group(1)}
        return {}


def is_ontology_file(file_path: str) -> bool:
    """Check if file is an ontology .lp file."""
    path = Path(file_path)
    return path.suffix == ".lp" and "ontology" in str(path) and "corpus" in str(path)


def is_seif_file(file_path: str) -> bool:
    """Check if file is a seif encoding file."""
    path = Path(file_path)
    return path.suffix == ".lp" and "seif_" in path.name


def get_required_checkpoint(file_path: str) -> str | None:
    """Determine which checkpoint must be approved to write this file."""
    if is_seif_file(file_path):
        return "corpus-prep"  # Must have corpus-prep approved to write seif files

    return None


def check_checkpoint_approved(checkpoint_name: str) -> bool | None:
    """Check if a checkpoint is approved via the API.

    Returns:
        True if approved, False if not approved, None if API unreachable.
    """
    if mistaber_client is None:
        return None

    try:
        cp = mistaber_client.get_checkpoint(checkpoint_name)
        if cp is None:
            return None
        return cp.get("status") == "approved"
    except Exception:
        return None


def main():
    """Main hook execution."""
    # Get tool input from command line
    tool_input = sys.argv[1] if len(sys.argv) > 1 else "{}"

    data = parse_tool_input(tool_input)
    file_path = data.get("file_path", "")

    output = {"continue": True, "message": ""}

    # Only check ontology .lp files
    if not is_ontology_file(file_path):
        print(json.dumps(output))
        return 0

    # Check what checkpoint is required
    required_checkpoint = get_required_checkpoint(file_path)
    if required_checkpoint is None:
        print(json.dumps(output))
        return 0

    # Check checkpoint status via API
    approved = check_checkpoint_approved(required_checkpoint)

    if approved is None:
        # API unreachable. If we're inside a dashboard session (both creds set),
        # fail closed — the agent must not silently bypass the gate. Otherwise
        # (third-party install, local dev without the dashboard), fail open
        # with a visible warning so normal Write/Edit operations are possible.
        in_session = bool(os.environ.get("MISTABER_SESSION_ID")) and bool(
            os.environ.get("MISTABER_API_KEY")
        )
        if in_session:
            output["continue"] = False
            output["message"] = (
                f"BLOCKED: Cannot Verify Phase Gate\n\n"
                f"Cannot write to: {file_path}\n\n"
                f"Required checkpoint: **{required_checkpoint}**\n"
                f"The Mistaber dashboard API is unreachable.\n\n"
                "Ensure the dashboard is running and MISTABER_SESSION_ID is set,\n"
                "then try again."
            )
            print(json.dumps(output))
            return 2
        # No active session → soft pass.
        output["message"] = (
            f"phase-gate: no MISTABER_SESSION_ID set — "
            f"skipping checkpoint verification for {file_path}"
        )
        print(json.dumps(output))
        return 0

    if not approved:
        output["continue"] = False
        output["message"] = (
            f"BLOCKED: Checkpoint Not Approved\n\n"
            f"Cannot write to: {file_path}\n\n"
            f"Required checkpoint: **{required_checkpoint}**\n"
            f"Current status: not approved\n\n"
            "The encoding workflow requires human approval at each checkpoint.\n"
            f"Complete the {required_checkpoint} phase and get approval before proceeding."
        )
        print(json.dumps(output))
        return 1

    # Checkpoint approved - allow the write
    output["message"] = f"Phase gate: {required_checkpoint} approved, write allowed"
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
