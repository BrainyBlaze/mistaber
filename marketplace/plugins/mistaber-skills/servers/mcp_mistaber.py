"""Stub MCP server for T2.0 discovery probe.

Replaced by the real server in Task 2.8. Only purpose: verify Claude Code
picks up the plugin-local .mcp.json after installation.
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("mistaber")


@mcp.tool()
def mistaber_probe() -> dict:
    """Probe tool — returns {'ok': true} if the MCP server is reachable."""
    return {"ok": True, "server": "mistaber", "probe": True}


if __name__ == "__main__":
    mcp.run()
