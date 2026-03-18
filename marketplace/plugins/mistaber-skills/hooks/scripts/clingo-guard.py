#!/usr/bin/env python3
"""
Clingo Guard Hook

Event: PreToolUse (Bash, Write)
Purpose: Block direct clingo usage — enforce mistaber CLI or MistaberEngine API.

Allows: Files inside mistaber/engine/ (the engine itself wraps clingo internally).
Blocks: Everything else that tries to import clingo or run it directly.
"""

import json
import os
import sys


def check_bash_command(tool_input: dict) -> dict:
    """Check if a Bash command uses raw clingo."""
    command = tool_input.get("command", "")

    # Allow if running within mistaber/engine/ development
    if "mistaber/engine/" in command:
        return {"continue": True}

    # Block patterns
    blocked_patterns = [
        "import clingo",
        "from clingo",
        "clingo.Control",
        "clingo.Application",
    ]

    # Check for python -c with clingo
    for pattern in blocked_patterns:
        if pattern in command:
            return {
                "continue": False,
                "message": (
                    f"BLOCKED: Raw clingo usage detected ('{pattern}').\n\n"
                    "Use the mistaber CLI or MistaberEngine API instead:\n"
                    "  CLI:    mistaber --ontology ./mistaber/ontology analyze <file.lp>\n"
                    '  CLI:    mistaber --ontology ./mistaber/ontology query "holds(X, W)"\n'
                    "  Python: from mistaber.engine import MistaberEngine\n"
                    "          engine = MistaberEngine(Path('mistaber/ontology'))\n"
                    "          result = engine.analyze(facts_string)\n"
                ),
            }

    return {"continue": True}


def check_write_content(tool_input: dict) -> dict:
    """Check if a Write/Edit targets a .py file with raw clingo imports."""
    file_path = tool_input.get("file_path", "")
    content = tool_input.get("content", "") or tool_input.get("new_string", "")

    # Allow edits to engine internals
    if "mistaber/engine/" in file_path:
        return {"continue": True}

    # Only check Python files
    if not file_path.endswith(".py"):
        return {"continue": True}

    blocked_patterns = [
        "import clingo",
        "from clingo",
    ]

    for pattern in blocked_patterns:
        if pattern in content:
            return {
                "continue": False,
                "message": (
                    f"BLOCKED: Raw clingo import in {file_path}.\n\n"
                    "Use MistaberEngine API instead:\n"
                    "  from mistaber.engine import MistaberEngine\n"
                    "  engine = MistaberEngine(Path('mistaber/ontology'))\n"
                ),
            }

    return {"continue": True}


def main():
    """Main hook execution."""
    tool_name = os.environ.get("TOOL_NAME", "")
    tool_input_raw = sys.argv[1] if len(sys.argv) > 1 else "{}"

    try:
        tool_input = json.loads(tool_input_raw)
    except (json.JSONDecodeError, TypeError):
        tool_input = {"command": tool_input_raw} if tool_name == "Bash" else {}

    if tool_name == "Bash":
        result = check_bash_command(tool_input)
    elif tool_name in ("Write", "Edit"):
        result = check_write_content(tool_input)
    else:
        result = {"continue": True}

    print(json.dumps(result))
    return 2 if not result.get("continue", True) else 0


if __name__ == "__main__":
    sys.exit(main())
