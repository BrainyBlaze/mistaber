#!/usr/bin/env python3
"""
Dashboard Update Tracker Hook

Event: PostToolUse (Bash)
Purpose: Detect raw HTTP calls to the dashboard API and nudge the agent
         to use mistaber_client instead.

This hook:
1. Parses the original Bash command from TOOL_INPUT env var
2. Checks for raw HTTP patterns (urllib, requests, curl) targeting the API
3. Returns a guidance message if raw HTTP is detected
4. Never blocks — only injects nudge messages
"""

import json
import os
import re
import sys

NUDGE_MESSAGE = (
    "Use mistaber_client instead of raw HTTP calls.\n"
    "Example: python3 -c \"import sys; sys.path.insert(0, '/app/marketplace/"
    "plugins/mistaber-skills'); from lib.mistaber_client import add_note; "
    "add_note('phase', 'message')\""
)

# Patterns that indicate correct mistaber_client usage
CLIENT_PATTERNS = [
    r"from\s+lib\.mistaber_client\s+import",
    r"from\s+mistaber_client\s+import",
    r"import\s+mistaber_client",
]

# Patterns that indicate raw HTTP calls to the dashboard API
RAW_HTTP_PATTERNS = [
    r"urllib\.request",
    r"urllib\.parse",
    r"requests\.(?:put|post|get)\(.*localhost:8001/api/session",
    r"localhost:8001/api/session.*requests\.(?:put|post|get)\(",
    r"curl.*localhost:8001/api/session",
]


def get_command_from_env() -> str:
    """Extract the original Bash command from TOOL_INPUT env var."""
    tool_input_raw = os.environ.get("TOOL_INPUT", "{}")
    try:
        data = json.loads(tool_input_raw)
        return data.get("command", "")
    except (json.JSONDecodeError, TypeError):
        return ""


def uses_mistaber_client(command: str) -> bool:
    """Check if the command imports from mistaber_client."""
    for pattern in CLIENT_PATTERNS:
        if re.search(pattern, command):
            return True
    return False


def uses_raw_http(command: str) -> bool:
    """Check if the command makes raw HTTP calls to the dashboard API."""
    for pattern in RAW_HTTP_PATTERNS:
        if re.search(pattern, command, re.DOTALL):
            return True
    return False


def main():
    # tool_output is the first arg (bash stdout/stderr), not used for detection
    # but accepted per the hook contract
    _tool_output = sys.argv[1] if len(sys.argv) > 1 else ""

    command = get_command_from_env()
    output = {"continue": True, "message": ""}

    # If the command uses mistaber_client, no nudge needed
    if uses_mistaber_client(command):
        print(json.dumps(output))
        return 0

    # If the command uses raw HTTP calls, nudge toward mistaber_client
    if uses_raw_http(command):
        output["message"] = NUDGE_MESSAGE

    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
