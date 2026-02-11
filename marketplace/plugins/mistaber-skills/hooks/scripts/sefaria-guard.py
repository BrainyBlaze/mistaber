#!/usr/bin/env python3
"""PreToolUse hook: Block WebFetch calls to sefaria.org — agent must use MCP tools."""

import json
import sys


def main():
    input_data = json.load(sys.stdin)
    tool_input = input_data.get("tool_input", {})
    url = tool_input.get("url", "")

    if "sefaria.org" in url.lower() or "sefaria.com" in url.lower():
        print(
            json.dumps(
                {
                    "decision": "block",
                    "reason": "Do NOT use WebFetch for Sefaria. Use MCP tools instead: run ToolSearch with query 'sefaria' to load mcp__sefaria_texts__get_text and other Sefaria MCP tools.",
                }
            )
        )
    else:
        print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
