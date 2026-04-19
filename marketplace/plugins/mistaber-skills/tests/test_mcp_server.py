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


def test_session_get_state_returns_dict(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    monkeypatch.setattr(srv.mc, "get_state", lambda: {"phase": "corpus-prep", "notes": [], "source_chain": []})
    result = srv.session_get_state()
    assert result["phase"] == "corpus-prep"
    assert result["notes"] == []


def test_session_get_state_returns_empty_when_client_returns_none(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    monkeypatch.setattr(srv.mc, "get_state", lambda: None)
    result = srv.session_get_state()
    assert result == {}


def test_session_get_checkpoint(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    monkeypatch.setattr(srv.mc, "get_checkpoint", lambda phase: {"status": "approved", "phase": phase})
    assert srv.session_get_checkpoint(phase="corpus-prep") == {"status": "approved", "phase": "corpus-prep"}


def test_session_get_source_chain_reads_from_state(monkeypatch):
    """source_chain is part of get_state, not a separate endpoint."""
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    state = {"source_chain": [{"tool": "sefaria_get_text", "reference": "YD 87:3"}]}
    monkeypatch.setattr(srv.mc, "get_state", lambda: state)
    assert srv.session_get_source_chain() == state["source_chain"]

    # No state → empty list
    monkeypatch.setattr(srv.mc, "get_state", lambda: None)
    assert srv.session_get_source_chain() == []


def test_session_get_notes_unfiltered(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    state = {"notes": [
        {"phase": "corpus-prep", "note": "a"},
        {"phase": "hll-encode", "note": "b"},
    ]}
    monkeypatch.setattr(srv.mc, "get_state", lambda: state)
    result = srv.session_get_notes()
    assert len(result) == 2


def test_session_get_notes_filtered_by_phase(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    state = {"notes": [
        {"phase": "corpus-prep", "note": "a"},
        {"phase": "hll-encode", "note": "b"},
        {"phase": "corpus-prep", "note": "c"},
    ]}
    monkeypatch.setattr(srv.mc, "get_state", lambda: state)
    result = srv.session_get_notes(phase="corpus-prep")
    assert len(result) == 2
    assert all(n["phase"] == "corpus-prep" for n in result)


def test_session_update_checkpoint_passes_fields(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}
    def fake(phase, **kw):
        captured["phase"] = phase
        captured["kw"] = kw
        return True

    monkeypatch.setattr(srv.mc, "update_checkpoint", fake)
    result = srv.session_update_checkpoint(
        phase="corpus-prep",
        status="pending_review",
        artifacts={"report": "path.md"},
    )
    assert result == {"ok": True}
    assert captured["phase"] == "corpus-prep"
    assert captured["kw"] == {"status": "pending_review", "artifacts": {"report": "path.md"}}


def test_session_update_checkpoint_omits_none_fields(monkeypatch):
    """Only non-None kwargs should reach mistaber_client; default None means 'don't change'."""
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}
    monkeypatch.setattr(
        srv.mc,
        "update_checkpoint",
        lambda phase, **kw: captured.update({"phase": phase, "kw": kw}) or True,
    )

    srv.session_update_checkpoint(phase="validate", status="tests_passed")
    assert captured["kw"] == {"status": "tests_passed"}
    # None-valued optional fields (approved_by, artifacts, etc.) must NOT be forwarded


def test_session_update_phase(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    monkeypatch.setattr(srv.mc, "update_phase", lambda phase: True)
    assert srv.session_update_phase("hll-encode") == {"ok": True}

    monkeypatch.setattr(srv.mc, "update_phase", lambda phase: False)
    assert srv.session_update_phase("hll-encode") == {"ok": False}


def test_session_update_status(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    monkeypatch.setattr(srv.mc, "update_status", lambda s: True)
    assert srv.session_update_status("complete") == {"ok": True}
