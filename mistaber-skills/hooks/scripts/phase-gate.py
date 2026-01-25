#!/usr/bin/env python3
"""
Phase Gate Enforcement Hook

Event: PreToolUse (Write, Edit)
Purpose: Prevent out-of-order writes to ontology files.

This hook:
1. Checks if the target file is an ontology .lp file
2. Verifies the appropriate checkpoint is approved
3. BLOCKS the operation if workflow order is violated
"""

import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


def load_session_state() -> dict | None:
    """Load existing session state if it exists."""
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
    return (
        path.suffix == ".lp" and
        "ontology" in str(path) and
        "corpus" in str(path)
    )


def is_seif_file(file_path: str) -> bool:
    """Check if file is a seif encoding file."""
    path = Path(file_path)
    return (
        path.suffix == ".lp" and
        "seif_" in path.name
    )


def get_required_checkpoint(file_path: str) -> str | None:
    """Determine which checkpoint must be approved to write this file."""
    if is_seif_file(file_path):
        return "corpus-prep"  # Must have corpus-prep approved to write seif files

    return None


def main():
    """Main hook execution."""
    # Get tool input from command line
    tool_input = sys.argv[1] if len(sys.argv) > 1 else "{}"

    data = parse_tool_input(tool_input)
    file_path = data.get("file_path", "")

    output = {
        "continue": True,
        "message": ""
    }

    # Only check ontology .lp files
    if not is_ontology_file(file_path):
        print(json.dumps(output))
        return 0

    # Check what checkpoint is required
    required_checkpoint = get_required_checkpoint(file_path)
    if required_checkpoint is None:
        print(json.dumps(output))
        return 0

    # Load session state
    session = load_session_state()

    if session is None:
        # No session - block writing ontology files
        output["continue"] = False
        output["message"] = (
            "🚫 **BLOCKED: No Active Encoding Session**\n\n"
            f"Cannot write to ontology file: {file_path}\n\n"
            "You must start an encoding session first:\n"
            "1. Invoke the corpus-prep skill\n"
            "2. Complete corpus preparation\n"
            "3. Get human approval at checkpoint\n\n"
            "Start with: \"Prepare corpus for YD {siman}:{seif}\""
        )
        print(json.dumps(output))
        return 1

    # Check checkpoint status
    checkpoints = session.get("checkpoints", {})
    checkpoint_data = checkpoints.get(required_checkpoint, {})
    status = checkpoint_data.get("status", "not_started")

    if status != "approved":
        output["continue"] = False
        output["message"] = (
            f"🚫 **BLOCKED: Checkpoint Not Approved**\n\n"
            f"Cannot write to: {file_path}\n\n"
            f"Required checkpoint: **{required_checkpoint}**\n"
            f"Current status: **{status}**\n\n"
            "The encoding workflow requires human approval at each checkpoint.\n"
            f"Complete the {required_checkpoint} phase and get approval before proceeding."
        )
        print(json.dumps(output))
        return 1

    # Checkpoint approved - allow the write
    output["message"] = f"✅ Phase gate: {required_checkpoint} approved, write allowed"
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
