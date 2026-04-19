"""MCP server unit tests — invoke tool functions directly.

These tests exercise the tools by calling them as plain Python functions.
The stdio wire protocol is verified separately (T2.0 tmux probe).
"""

import sys
from pathlib import Path

# Add the plugin root to the path so 'servers' and 'lib' are importable.
_PLUGIN_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PLUGIN_ROOT))


def test_session_whoami_reflects_env(monkeypatch):
    monkeypatch.setenv("MISTABER_SESSION_ID", "sess-42")
    monkeypatch.setenv("MISTABER_API_KEY", "secret")
    monkeypatch.setenv("MISTABER_API_BASE", "http://localhost:8001")

    # Reload the module so env is re-read if it captures at import.
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers.mcp_mistaber import session_whoami

    result = session_whoami()
    assert result["session_id"] == "sess-42"
    assert result["api_base"] == "http://localhost:8001"
    # whoami should NOT return the plaintext api key. That would leak it to logs.
    assert "api_key" not in result
    assert "secret" not in str(result)


def test_session_whoami_handles_missing_env(monkeypatch):
    monkeypatch.delenv("MISTABER_SESSION_ID", raising=False)
    monkeypatch.delenv("MISTABER_API_BASE", raising=False)
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers.mcp_mistaber import session_whoami

    result = session_whoami()
    # Missing values should be empty strings, not raise.
    assert result["session_id"] == ""
    assert result["api_base"] == ""


def test_session_is_connected_delegates_to_client(monkeypatch):
    """session_is_connected should wrap mistaber_client.is_connected."""
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    monkeypatch.setattr(srv.mc, "is_connected", lambda: True)
    assert srv.session_is_connected() == {"ok": True}

    monkeypatch.setattr(srv.mc, "is_connected", lambda: False)
    assert srv.session_is_connected() == {"ok": False}
