"""Mistaber MCP server — exposes mistaber_client functions and local engine CLI
as MCP tools for Claude Code agents.

Registered via the repo-root .mcp.json (see /home/dev/projects/mistaber/.mcp.json).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Ensure the plugin's lib/ is importable regardless of how the server is launched.
_PLUGIN_ROOT = Path(__file__).resolve().parent.parent
if str(_PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(_PLUGIN_ROOT))

from lib import mistaber_client as mc  # noqa: E402
from mcp.server.fastmcp import FastMCP  # noqa: E402

mcp = FastMCP("mistaber")


# ---------------------------------------------------------------------------
# Utility / debug tools
# ---------------------------------------------------------------------------


@mcp.tool()
def session_whoami() -> dict:
    """Return session identity + API base for debugging.

    Never returns the API key (that would leak it into logs/transcripts).
    """
    return {
        "session_id": os.environ.get("MISTABER_SESSION_ID", ""),
        "api_base": os.environ.get("MISTABER_API_BASE", ""),
    }


@mcp.tool()
def session_is_connected() -> dict:
    """Health check — can we reach the backend and read session state?

    Returns {'ok': bool}. Does not raise even under STRICT mode (mistaber_client
    wraps its own probe in try/except MistaberClientError).
    """
    return {"ok": mc.is_connected()}


if __name__ == "__main__":
    # Activate strict mode so library errors surface as structured exceptions
    # instead of the hook-friendly silent-None default. Only set when running
    # as the server entry point — not on import — to avoid test bleed.
    os.environ.setdefault("MISTABER_CLIENT_STRICT", "1")
    mcp.run()
