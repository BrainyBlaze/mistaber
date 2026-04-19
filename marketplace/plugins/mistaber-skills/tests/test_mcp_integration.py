"""Integration: MCP tool → library → mocked HTTP → response.

Each layer is real except for the outermost HTTP transport, which is mocked
at _raw_request. This catches wiring regressions that would slip past layer-
isolated unit tests.
"""

import json
import sys
from pathlib import Path

# Add the plugin root so `servers` and `lib` are importable.
_PLUGIN_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PLUGIN_ROOT))


def test_round_trip_session_add_note(monkeypatch):
    """Calling session_add_note through MCP produces an HTTP POST with the
    expected URL, X-API-Key header, Idempotency-Key header, and JSON body."""

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess-rt")
    monkeypatch.setenv("MISTABER_API_KEY", "key-rt")
    monkeypatch.setenv("MISTABER_API_BASE", "http://backend")
    monkeypatch.delenv("MISTABER_API_TOKEN", raising=False)

    # Reset module caches so env takes effect cleanly.
    for mod in ("lib.mistaber_client", "servers.mcp_mistaber"):
        if mod in sys.modules:
            del sys.modules[mod]

    import lib.mistaber_client as mc
    from servers.mcp_mistaber import session_add_note

    captured = {}

    class _FakeResp:
        status_code = 201
        text = '{"id": 42, "phase": "corpus-prep", "note": "hello"}'
        request = type("Req", (), {"url": "<filled-in>"})()

        def json(self):
            return {"id": 42, "phase": "corpus-prep", "note": "hello"}

    def _fake_raw_request(method, url, data=None, idempotency_key=None):
        captured["method"] = method
        captured["url"] = url
        captured["data"] = data
        captured["headers"] = mc._headers(idempotency_key=idempotency_key)
        return _FakeResp()

    monkeypatch.setattr(mc, "_raw_request", _fake_raw_request)

    # Provide an explicit idempotency key so the assertion is deterministic.
    result = session_add_note(phase="corpus-prep", note="hello", idempotency_key="abc-123")

    assert result == {"ok": True}
    assert captured["method"] == "POST"
    assert captured["url"] == "http://backend/api/v1/session/sess-rt/notes"
    assert captured["headers"].get("X-API-Key") == "key-rt"
    assert captured["headers"].get("Idempotency-Key") == "abc-123"
    assert captured["headers"].get("Content-Type") == "application/json"
    assert "Authorization" not in captured["headers"]
    body = json.loads(captured["data"].decode() if isinstance(captured["data"], bytes) else captured["data"])
    assert body == {"phase": "corpus-prep", "note": "hello"}


def test_round_trip_session_get_state(monkeypatch):
    """GET via session_get_state returns parsed JSON from the mocked backend."""

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess-rt")
    monkeypatch.setenv("MISTABER_API_KEY", "key-rt")
    monkeypatch.setenv("MISTABER_API_BASE", "http://backend")
    monkeypatch.delenv("MISTABER_API_TOKEN", raising=False)

    for mod in ("lib.mistaber_client", "servers.mcp_mistaber"):
        if mod in sys.modules:
            del sys.modules[mod]

    import lib.mistaber_client as mc
    from servers.mcp_mistaber import session_get_state

    class _Ok:
        status_code = 200
        text = '{"phase": "hll-encode", "checkpoints": []}'
        request = type("Req", (), {"url": "<x>"})()

        def json(self):
            return {"phase": "hll-encode", "checkpoints": []}

    captured_url = {}

    def _fake(method, url, data=None, idempotency_key=None):
        captured_url["url"] = url
        captured_url["method"] = method
        return _Ok()

    monkeypatch.setattr(mc, "_raw_request", _fake)
    result = session_get_state()

    assert result["phase"] == "hll-encode"
    assert captured_url["url"] == "http://backend/api/v1/session/sess-rt/state"
    assert captured_url["method"] == "GET"


def test_round_trip_legacy_fallback(monkeypatch):
    """When only MISTABER_API_TOKEN is set, the library falls back to Bearer
    + /api/session/ and the MCP tool still returns sensibly."""

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess-legacy")
    monkeypatch.delenv("MISTABER_API_KEY", raising=False)
    monkeypatch.setenv("MISTABER_API_TOKEN", "jwt-old")
    monkeypatch.setenv("MISTABER_API_BASE", "http://backend")

    for mod in ("lib.mistaber_client", "servers.mcp_mistaber"):
        if mod in sys.modules:
            del sys.modules[mod]

    import warnings

    import lib.mistaber_client as mc
    from servers.mcp_mistaber import session_get_state

    class _Ok:
        status_code = 200
        text = "{}"
        request = type("Req", (), {"url": "<x>"})()

        def json(self):
            return {}

    captured = {}

    def _fake(method, url, data=None, idempotency_key=None):
        captured["url"] = url
        captured["headers"] = mc._headers(idempotency_key=idempotency_key)
        return _Ok()

    monkeypatch.setattr(mc, "_raw_request", _fake)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        session_get_state()

    assert captured["url"] == "http://backend/api/session/sess-legacy/state"
    assert captured["headers"].get("Authorization") == "Bearer jwt-old"
    assert "X-API-Key" not in captured["headers"]
