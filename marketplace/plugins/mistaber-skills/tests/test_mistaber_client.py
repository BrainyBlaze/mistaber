"""Tests for mistaber_client 401 detection and auto-refresh logic."""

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
            "MISTABER_REFRESH_TOKEN": "test-refresh-token",
            "MISTABER_API_BASE": "http://localhost:8001",
        },
    ):
        import lib.mistaber_client as mc

        mc._access_token_override = None
        mc._refresh_token_override = None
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


def test_refresh_token_returns_env(env_and_reset):
    mc = env_and_reset
    assert mc._refresh_token() == "test-refresh-token"


def test_refresh_token_returns_override_when_set(env_and_reset):
    mc = env_and_reset
    mc._refresh_token_override = "override-refresh"
    assert mc._refresh_token() == "override-refresh"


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


# ---- _is_401 / _is_error tests ----


def test_is_401_true_on_401(env_and_reset):
    mc = env_and_reset
    resp = MagicMock()
    resp.status_code = 401
    resp.code = 401
    assert mc._is_401(resp) is True


def test_is_401_false_on_200(env_and_reset):
    mc = env_and_reset
    resp = MagicMock()
    resp.status_code = 200
    resp.code = 200
    assert mc._is_401(resp) is False


def test_is_error_true_on_500(env_and_reset):
    mc = env_and_reset
    resp = MagicMock()
    resp.status_code = 500
    resp.code = 500
    assert mc._is_error(resp) is True


def test_is_error_false_on_200(env_and_reset):
    mc = env_and_reset
    resp = MagicMock()
    resp.status_code = 200
    resp.code = 200
    assert mc._is_error(resp) is False


# ---- _request retry logic ----


def test_request_retries_on_401_after_refresh(env_and_reset):
    mc = env_and_reset
    call_count = 0

    def mock_raw(method, url, data=None):
        nonlocal call_count
        call_count += 1
        resp = MagicMock()
        if call_count == 1:
            resp.status_code = 401
            resp.code = 401
        else:
            resp.status_code = 200
            resp.code = 200
            resp.json.return_value = {"phase": "corpus-prep"}
            resp.read.return_value = json.dumps({"phase": "corpus-prep"}).encode()
        return resp

    with patch.object(mc, "_raw_request", side_effect=mock_raw):
        with patch.object(mc, "_refresh_access_token", return_value=True):
            result = mc._request("GET", "/state")

    assert result == {"phase": "corpus-prep"}
    assert call_count == 2


def test_request_fails_when_refresh_fails(env_and_reset):
    mc = env_and_reset
    resp_401 = MagicMock()
    resp_401.status_code = 401
    resp_401.code = 401

    with patch.object(mc, "_raw_request", return_value=resp_401):
        with patch.object(mc, "_refresh_access_token", return_value=False):
            result = mc._request("GET", "/state")

    assert result is None


def test_request_does_not_retry_on_non_401_error(env_and_reset):
    mc = env_and_reset
    call_count = 0

    def mock_raw(method, url, data=None):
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


# ---- _refresh_access_token tests ----


def test_refresh_access_token_updates_overrides(env_and_reset):
    mc = env_and_reset

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.code = 200
    mock_resp.json.return_value = {
        "access_token": "new-access",
        "refresh_token": "new-refresh",
    }
    mock_resp.read.return_value = json.dumps(
        {
            "access_token": "new-access",
            "refresh_token": "new-refresh",
        }
    ).encode()

    with patch.object(mc, "_raw_request", return_value=mock_resp):
        result = mc._refresh_access_token()

    assert result is True
    assert mc._access_token_override == "new-access"
    assert mc._refresh_token_override == "new-refresh"


def test_refresh_access_token_returns_false_on_failure(env_and_reset):
    mc = env_and_reset

    mock_resp = MagicMock()
    mock_resp.status_code = 401
    mock_resp.code = 401

    with patch.object(mc, "_raw_request", return_value=mock_resp):
        result = mc._refresh_access_token()

    assert result is False
    assert mc._access_token_override is None


def test_refresh_access_token_returns_false_on_exception(env_and_reset):
    mc = env_and_reset

    with patch.object(mc, "_raw_request", side_effect=Exception("network error")):
        result = mc._refresh_access_token()

    assert result is False
    assert mc._access_token_override is None


def test_refresh_access_token_returns_false_when_no_refresh_token(env_and_reset):
    mc = env_and_reset
    with patch.dict(os.environ, {"MISTABER_REFRESH_TOKEN": ""}):
        mc._refresh_token_override = None
        result = mc._refresh_access_token()
    assert result is False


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
    mock_req.assert_called_once_with(
        "POST",
        "/source-chain",
        {"tool": "get_text", "reference": "Genesis 1:1", "category": "text_fetch"},
    )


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
    mock_req.assert_called_once_with("POST", "/notes", {"note": "test"})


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
