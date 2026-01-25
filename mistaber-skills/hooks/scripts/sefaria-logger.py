#!/usr/bin/env python3
"""
Sefaria Source Chain Logger Hook

Event: PreToolUse (Sefaria MCP tools)
Purpose: Log all Sefaria source fetches to corpus-sources.yaml.

This hook:
1. Captures Sefaria MCP tool calls
2. Logs the reference and timestamp
3. Updates the source chain log
"""

import json
import sys
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


def load_source_log() -> list:
    """Load existing source chain log."""
    log_path = Path(".mistaber-artifacts/source-chain-log.yaml")

    if not log_path.exists():
        return []

    if yaml is None:
        return []

    try:
        with open(log_path, "r") as f:
            data = yaml.safe_load(f)
            return data.get("source_chain", []) if data else []
    except Exception:
        return []


def save_source_log(log: list) -> None:
    """Save source chain log."""
    if yaml is None:
        return

    log_dir = Path(".mistaber-artifacts")
    log_dir.mkdir(exist_ok=True)

    log_path = log_dir / "source-chain-log.yaml"

    data = {
        "source_chain": log,
        "last_updated": datetime.now().isoformat()
    }

    try:
        with open(log_path, "w") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
    except Exception:
        pass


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
        "message": ""
    }

    # Extract reference
    reference = extract_reference(tool_name, tool_input)

    if reference:
        # Load existing log
        log = load_source_log()

        # Add new entry
        entry = {
            "tool": tool_name.replace("mcp__sefaria_texts__", ""),
            "reference": reference,
            "category": get_tool_category(tool_name),
            "timestamp": datetime.now().isoformat(),
        }

        log.append(entry)

        # Save updated log
        save_source_log(log)

        output["message"] = f"📚 Logged source fetch: {reference}"

    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
