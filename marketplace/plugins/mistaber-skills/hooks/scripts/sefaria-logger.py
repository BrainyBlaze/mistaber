#!/usr/bin/env python3
"""
Sefaria Source Chain Logger Hook

Event: PreToolUse (Sefaria MCP tools)
Purpose: Log all Sefaria source fetches via the dashboard API.

This hook:
1. Captures Sefaria MCP tool calls
2. Logs the reference, tool, and category via mistaber_client
3. Never blocks - logging only
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

try:
    import mistaber_client
except ImportError:
    mistaber_client = None


def extract_reference(tool_name: str, tool_input: str) -> str | None:
    """Extract reference from tool input."""
    try:
        data = json.loads(tool_input)

        # Different tools use different parameter names
        ref = data.get("reference")
        if ref:
            return ref

        ref = data.get("name")
        if ref:
            return ref

        ref = data.get("book_name")
        if ref:
            return ref

        ref = data.get("query")
        if ref:
            return f"search: {ref}"

        ref = data.get("topic_slug")
        if ref:
            return f"topic: {ref}"

        return None
    except json.JSONDecodeError:
        return None


def get_tool_category(tool_name: str) -> str:
    """Categorize the Sefaria tool."""
    if "get_text" in tool_name:
        return "text_fetch"
    elif "links" in tool_name:
        return "links_fetch"
    elif "search" in tool_name:
        return "search"
    elif "topic" in tool_name:
        return "topic_lookup"
    elif "clarify" in tool_name:
        return "validation"
    elif "shape" in tool_name:
        return "structure"
    elif "translations" in tool_name:
        return "translations"
    elif "dictionar" in tool_name:
        return "dictionary"
    else:
        return "other"


def main():
    """Main hook execution."""
    tool_name = sys.argv[1] if len(sys.argv) > 1 else "unknown"
    tool_input = sys.argv[2] if len(sys.argv) > 2 else "{}"

    output = {
        "continue": True,  # Never block - logging only
        "message": "",
    }

    # Extract reference
    reference = extract_reference(tool_name, tool_input)

    if reference:
        short_tool = tool_name.replace("mcp__sefaria_texts__", "")
        category = get_tool_category(tool_name)

        # Log via API (silently skip if unavailable)
        if mistaber_client is not None:
            try:
                mistaber_client.log_source_fetch(
                    tool=short_tool,
                    reference=reference,
                    category=category,
                )
            except Exception:
                pass  # Silently skip - don't block Sefaria calls

        output["message"] = f"Logged source fetch: {reference}"

    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
