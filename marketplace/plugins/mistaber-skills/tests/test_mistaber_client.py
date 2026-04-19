"""Tests for mistaber_client response handling and strict mode."""

import json
import os

# We need sys.path manipulation to import from lib/
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture(autouse=True)
def env_and_reset():
    """Set env vars and reset module-level state between tests."""
    with patch.dict(
        os.environ,
        {
            "MISTABER_SESSION_ID": "test-session-id",
            "MISTABER_API_TOKEN": "test-access-token",
            "MISTABER_API_BASE": "http://localhost:8001",
        },
    ):
        import lib.mistaber_client as mc

        mc._access_token_override = None
        if hasattr(mc, "_api_key_override"):
            mc._api_key_override = None
        yield mc


# ---- Token and header tests ----


def test_headers_uses_env_token(env_and_reset):
    mc = env_and_reset
    headers = mc._headers()
    assert headers["Authorization"] == "Bearer test-access-token"


def test_headers_prefers_override(env_and_reset):
    mc = env_and_reset
    mc._access_token_override = "refreshed-token"
    headers = mc._headers()
    assert headers["Authorization"] == "Bearer refreshed-token"


def test_api_token_returns_env_when_no_override(env_and_reset):
    mc = env_and_reset
    assert mc._api_token() == "test-access-token"


def test_api_token_returns_override_when_set(env_and_reset):
    mc = env_and_reset
    mc._access_token_override = "override-token"
    assert mc._api_token() == "override-token"


# ---- is_connected tests ----


def test_is_connected_returns_true_on_success(env_and_reset):
    mc = env_and_reset
    with patch.object(mc, "get_state", return_value={"phase": "corpus-prep"}):
        assert mc.is_connected() is True


def test_is_connected_returns_false_on_missing_session_id(env_and_reset):
    mc = env_and_reset
    with patch.dict(os.environ, {"MISTABER_SESSION_ID": ""}):
        assert mc.is_connected() is False


def test_is_connected_returns_false_on_missing_api_token(env_and_reset):
    mc = env_and_reset
    with patch.dict(os.environ, {"MISTABER_API_TOKEN": ""}):
        mc._access_token_override = None
        assert mc.is_connected() is False


def test_is_connected_returns_false_when_get_state_fails(env_and_reset):
    mc = env_and_reset
    with patch.object(mc, "get_state", return_value=None):
        assert mc.is_connected() is False


# ---- _request error handling ----


def test_request_does_not_retry_on_non_401_error(env_and_reset):
    mc = env_and_reset
    call_count = 0

    def mock_raw(method, url, data=None, idempotency_key=None):
        nonlocal call_count
        call_count += 1
        resp = MagicMock()
        resp.status_code = 500
        resp.code = 500
        return resp

    with patch.object(mc, "_raw_request", side_effect=mock_raw):
        result = mc._request("GET", "/state")

    assert result is None
    assert call_count == 1  # No retry for 500


def test_request_returns_parsed_json_on_success(env_and_reset):
    mc = env_and_reset
    resp = MagicMock()
    resp.status_code = 200
    resp.code = 200
    resp.json.return_value = {"key": "value"}
    resp.read.return_value = json.dumps({"key": "value"}).encode()

    with patch.object(mc, "_raw_request", return_value=resp):
        result = mc._request("GET", "/state")

    assert result == {"key": "value"}


def test_request_returns_none_on_network_error(env_and_reset):
    mc = env_and_reset

    with patch.object(mc, "_raw_request", side_effect=Exception("connection refused")):
        result = mc._request("GET", "/state")

    assert result is None


# ---- Public API passthrough tests ----


def test_get_state_calls_request(env_and_reset):
    mc = env_and_reset
    with patch.object(mc, "_request", return_value={"phase": "hll-encode"}) as mock_req:
        result = mc.get_state()
    assert result == {"phase": "hll-encode"}
    mock_req.assert_called_once_with("GET", "/state")


def test_update_checkpoint_calls_request(env_and_reset):
    mc = env_and_reset
    with patch.object(mc, "_request", return_value={"ok": True}) as mock_req:
        result = mc.update_checkpoint("corpus-prep", status="in_progress")
    assert result is True
    mock_req.assert_called_once_with("PUT", "/checkpoint/corpus-prep", {"status": "in_progress"})


def test_log_source_fetch_calls_request(env_and_reset):
    mc = env_and_reset
    with patch.object(mc, "_request", return_value={"ok": True}) as mock_req:
        result = mc.log_source_fetch("get_text", "Genesis 1:1", "text_fetch")
    assert result is True
    # Check the call, accounting for auto-generated idempotency_key
    call_args = mock_req.call_args
    assert call_args[0] == ("POST", "/source-chain", {"tool": "get_text", "reference": "Genesis 1:1", "category": "text_fetch"})
    assert "idempotency_key" in call_args[1]
    assert call_args[1]["idempotency_key"] is not None


# ---- _get/_put/_post thin wrapper tests ----


def test_get_delegates_to_request(env_and_reset):
    mc = env_and_reset
    with patch.object(mc, "_request", return_value={"data": 1}) as mock_req:
        result = mc._get("/state")
    assert result == {"data": 1}
    mock_req.assert_called_once_with("GET", "/state")


def test_put_delegates_to_request(env_and_reset):
    mc = env_and_reset
    with patch.object(mc, "_request", return_value={"ok": True}) as mock_req:
        result = mc._put("/phase", {"phase": "hll-encode"})
    assert result == {"ok": True}
    mock_req.assert_called_once_with("PUT", "/phase", {"phase": "hll-encode"})


def test_post_delegates_to_request(env_and_reset):
    mc = env_and_reset
    with patch.object(mc, "_request", return_value={"ok": True}) as mock_req:
        result = mc._post("/notes", {"note": "test"})
    assert result == {"ok": True}
    mock_req.assert_called_once_with("POST", "/notes", {"note": "test"}, idempotency_key=None)


# ---- MistaberClientError tests ----


def test_mistaber_client_error_carries_fields():
    from lib.mistaber_client import MistaberClientError

    e = MistaberClientError(status=401, message="no key", hint="set MISTABER_API_KEY")
    assert e.status == 401
    assert e.message == "no key"
    assert e.hint == "set MISTABER_API_KEY"
    # Stringification should include the status so log lines and repr are useful.
    assert "401" in str(e)


def test_headers_prefers_api_key(monkeypatch):
    """When MISTABER_API_KEY is set, use X-API-Key header and /api/v1/ path."""
    from lib.mistaber_client import _headers, _url

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "secret")
    monkeypatch.delenv("MISTABER_API_TOKEN", raising=False)

    h = _headers()
    assert h["X-API-Key"] == "secret"
    assert "Authorization" not in h

    assert "/api/v1/session/sess" in _url("/state")


def test_headers_falls_back_to_jwt(monkeypatch):
    """When only MISTABER_API_TOKEN is set, use Bearer + /api/session/ path."""
    from lib.mistaber_client import _headers, _url

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.delenv("MISTABER_API_KEY", raising=False)
    monkeypatch.setenv("MISTABER_API_TOKEN", "jwt")

    # This should emit a DeprecationWarning but still return valid headers.
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        h = _headers()
        assert h["Authorization"] == "Bearer jwt"
        assert "X-API-Key" not in h
        assert "/api/session/sess" in _url("/state")
        assert "/api/v1" not in _url("/state")


def test_headers_raises_when_no_auth(monkeypatch):
    """Neither env var set → MistaberClientError (misconfigured session)."""
    import pytest
    from lib.mistaber_client import MistaberClientError, _headers

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.delenv("MISTABER_API_KEY", raising=False)
    monkeypatch.delenv("MISTABER_API_TOKEN", raising=False)

    # Also clear any module-level override set by earlier tests.
    import lib.mistaber_client as mc
    mc._access_token_override = None
    if hasattr(mc, "_api_key_override"):
        mc._api_key_override = None

    with pytest.raises(MistaberClientError):
        _headers()


def test_headers_includes_idempotency_key_when_passed(monkeypatch):
    """If _headers() receives an idempotency_key, it's added as a header."""
    from lib.mistaber_client import _headers

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "k")

    h = _headers(idempotency_key="stable-abc")
    assert h["Idempotency-Key"] == "stable-abc"
    assert h["X-API-Key"] == "k"


def test_headers_prefers_api_key_when_both_set(monkeypatch):
    """During PR #2–#3 transition both env vars can coexist.
    The contract: API-key wins; Bearer is ignored."""
    from lib.mistaber_client import _headers, _url

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "new-key")
    monkeypatch.setenv("MISTABER_API_TOKEN", "old-jwt")

    h = _headers()
    assert h["X-API-Key"] == "new-key"
    assert "Authorization" not in h
    assert "/api/v1/session/sess" in _url("/state")
    assert "/api/session/sess/" not in _url("/state")  # no legacy path


# ---- T2.3: strict mode and removal of refresh ----


def test_no_refresh_on_401_silent_mode(monkeypatch):
    """By default (STRICT not set) a 401 returns None and does NOT retry."""
    import lib.mistaber_client as mc
    from lib.mistaber_client import get_state

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "bad")
    monkeypatch.delenv("MISTABER_CLIENT_STRICT", raising=False)

    calls = {"n": 0}

    class _R:
        status_code = 401
        text = "bad key"
        request = type("Req", (), {"url": "http://x/state"})()
        def json(self): return {}

    def _fake_raw_request(method, url, data=None, idempotency_key=None):
        calls["n"] += 1
        return _R()

    monkeypatch.setattr(mc, "_raw_request", _fake_raw_request)

    assert get_state() is None
    assert calls["n"] == 1, "no retry expected in silent mode"


def test_strict_mode_raises_on_401(monkeypatch):
    """When MISTABER_CLIENT_STRICT is set, 401 raises MistaberClientError."""
    import lib.mistaber_client as mc
    import pytest
    from lib.mistaber_client import MistaberClientError, get_state

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "bad")
    monkeypatch.setenv("MISTABER_CLIENT_STRICT", "1")

    class _R:
        status_code = 401
        text = "bad key"
        request = type("Req", (), {"url": "http://x/state"})()
        def json(self): return {}

    monkeypatch.setattr(mc, "_raw_request", lambda *a, **kw: _R())

    with pytest.raises(MistaberClientError) as exc:
        get_state()
    assert exc.value.status == 401


def test_refresh_function_removed():
    """_refresh_access_token should no longer exist."""
    import lib.mistaber_client as mc
    assert not hasattr(mc, "_refresh_access_token"), (
        "T2.3 should have removed _refresh_access_token"
    )


def test_strict_mode_only_enabled_by_explicit_true_values(monkeypatch):
    """STRICT should NOT be enabled by '0', 'false', etc."""
    import lib.mistaber_client as mc
    from lib.mistaber_client import get_state

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "bad")

    class _R:
        status_code = 401
        text = "bad"
        request = type("Req", (), {"url": "http://x/state"})()
        def json(self): return {}

    monkeypatch.setattr(mc, "_raw_request", lambda *a, **kw: _R())

    # These should NOT raise — they're falsy values
    for val in ["0", "false", "False", "no", "off", ""]:
        monkeypatch.setenv("MISTABER_CLIENT_STRICT", val)
        assert get_state() is None, f"{val!r} should NOT enable strict mode"

    # These should raise — explicit truthy values
    from lib.mistaber_client import MistaberClientError
    for val in ["1", "true", "True", "yes", "on"]:
        monkeypatch.setenv("MISTABER_CLIENT_STRICT", val)
        with pytest.raises(MistaberClientError):
            get_state()


def test_is_connected_returns_false_under_strict_on_backend_error(monkeypatch):
    """is_connected must return bool even when backend errors under STRICT mode."""
    import lib.mistaber_client as mc
    from lib.mistaber_client import is_connected

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "bad")
    monkeypatch.setenv("MISTABER_CLIENT_STRICT", "1")

    class _R:
        status_code = 500
        text = "server boom"
        request = type("Req", (), {"url": "http://x/state"})()
        def json(self): return {}

    monkeypatch.setattr(mc, "_raw_request", lambda *a, **kw: _R())

    # Must NOT raise — contract is always bool
    result = is_connected()
    assert result is False


def test_update_status_calls_put(monkeypatch):
    import lib.mistaber_client as mc

    captured = {}

    def _fake_put(path, data):
        captured["path"] = path
        captured["data"] = data
        return {"ok": True}

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "k")
    monkeypatch.setattr(mc, "_put", _fake_put)

    result = mc.update_status("complete")
    assert captured["path"] == "/status"
    assert captured["data"] == {"status": "complete"}
    assert result is True


# ---- T2.5: idempotency_key parameter tests ----


def test_add_note_auto_generates_idempotency_key(monkeypatch):
    """Without an explicit key, add_note generates a per-call UUID."""
    import lib.mistaber_client as mc

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "k")

    # Capture the idempotency_key argument that reaches _post.
    seen_keys = []

    def _spy_post(path, data, *, idempotency_key=None, **kw):
        seen_keys.append(idempotency_key)
        # Return a fake success — don't actually hit the network.
        return {"id": len(seen_keys)}

    monkeypatch.setattr(mc, "_post", _spy_post)

    mc.add_note(phase="corpus-prep", note="a")
    mc.add_note(phase="corpus-prep", note="b")

    assert len(seen_keys) == 2
    assert seen_keys[0] is not None
    assert seen_keys[1] is not None
    # Auto-UUIDs must differ between calls.
    assert seen_keys[0] != seen_keys[1]


def test_add_note_respects_caller_supplied_idempotency_key(monkeypatch):
    """If the caller passes an explicit key, the library uses it verbatim."""
    import lib.mistaber_client as mc

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "k")

    seen = {}
    def _spy_post(path, data, *, idempotency_key=None, **kw):
        seen["key"] = idempotency_key
        return True

    monkeypatch.setattr(mc, "_post", _spy_post)

    mc.add_note(phase="corpus-prep", note="hi", idempotency_key="caller-supplied-xyz")
    assert seen["key"] == "caller-supplied-xyz"


def test_log_source_fetch_propagates_idempotency_key(monkeypatch):
    """log_source_fetch accepts and forwards an idempotency_key too."""
    import lib.mistaber_client as mc

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "k")

    seen = {}
    def _spy_post(path, data, *, idempotency_key=None, **kw):
        seen["key"] = idempotency_key
        seen["path"] = path
        return True

    monkeypatch.setattr(mc, "_post", _spy_post)

    mc.log_source_fetch(
        tool="sefaria_get_text",
        reference="Shulchan Arukh, Yoreh De'ah 87:3",
        idempotency_key="stable-fetch-1",
    )
    assert seen["key"] == "stable-fetch-1"
    assert seen["path"] == "/source-chain"


# ---- T2.6: 429 exponential backoff ----


def test_429_retries_with_exponential_backoff(monkeypatch):
    """On 429, the library retries up to 3 times with backoff, then succeeds."""
    import lib.mistaber_client as mc

    calls = {"n": 0}
    sleeps = []

    def _fake_raw_request(method, url, data=None, idempotency_key=None):
        calls["n"] += 1
        if calls["n"] < 3:
            return type("R", (), {
                "status_code": 429,
                "text": "slow down",
                "request": type("Req", (), {"url": url})(),
                "json": lambda self: {},
            })()
        return type("R", (), {
            "status_code": 200,
            "text": '{"ok": true}',
            "request": type("Req", (), {"url": url})(),
            "json": lambda self: {"ok": True},
        })()

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "k")
    monkeypatch.setattr(mc, "_raw_request", _fake_raw_request)
    # Capture sleep delays without actually sleeping.
    monkeypatch.setattr(mc.time, "sleep", lambda d: sleeps.append(d))

    result = mc.get_state()
    assert result == {"ok": True}
    assert calls["n"] == 3, f"expected 3 attempts, got {calls['n']}"
    # Backoff delays should be exponential: 1s, 2s (no third sleep because 3rd attempt succeeded)
    assert sleeps == [1.0, 2.0], f"unexpected backoff sequence: {sleeps}"


def test_429_gives_up_after_max_retries(monkeypatch):
    """After 3 retries all 429, return None (silent mode) — no further attempts."""
    import lib.mistaber_client as mc

    calls = {"n": 0}

    def _always_429(method, url, data=None, idempotency_key=None):
        calls["n"] += 1
        return type("R", (), {
            "status_code": 429,
            "text": "rate limited",
            "request": type("Req", (), {"url": url})(),
            "json": lambda self: {},
        })()

    monkeypatch.setenv("MISTABER_SESSION_ID", "sess")
    monkeypatch.setenv("MISTABER_API_KEY", "k")
    monkeypatch.delenv("MISTABER_CLIENT_STRICT", raising=False)
    monkeypatch.setattr(mc, "_raw_request", _always_429)
    monkeypatch.setattr(mc.time, "sleep", lambda d: None)

    assert mc.get_state() is None
    # 1 initial + 3 retries = 4 total attempts
    assert calls["n"] == 4, f"expected 4 attempts (1+3 retries), got {calls['n']}"
