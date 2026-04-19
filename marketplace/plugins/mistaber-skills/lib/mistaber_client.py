"""
Mistaber Dashboard API Client
==============================

A lightweight Python client for communicating with the Mistaber dashboard
backend REST API.  Designed for use by agent hooks and skills that run
inside Claude Code sessions.

Environment variables
---------------------
MISTABER_SESSION_ID   (required) UUID of the active encoding session.
MISTABER_API_TOKEN    (required) Bearer token for API authentication.
MISTABER_REFRESH_TOKEN (optional) Refresh token for automatic JWT renewal.
MISTABER_API_BASE     (optional) Base URL of the dashboard backend.
                       Defaults to http://localhost:8001

Usage example
-------------
    from lib.mistaber_client import get_state, update_phase, is_connected

    if is_connected():
        state = get_state()
        if state:
            print(state["current_phase"])

    update_phase("hll-encode")
    log_source_fetch("get_text", "Genesis 1:1", "text_fetch")

All public functions return ``None`` or ``False`` on failure and never raise
exceptions to the caller.
"""

from __future__ import annotations

import json
import logging
import os
import warnings
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# HTTP transport abstraction
# ---------------------------------------------------------------------------
# Prefer the ``requests`` library when available (nicer API, better error
# messages).  Fall back to the stdlib ``urllib.request`` so the client works
# even in minimal environments without third-party packages.
# ---------------------------------------------------------------------------

try:
    import requests as _requests_lib

    _HAS_REQUESTS = True
except ImportError:  # pragma: no cover
    _HAS_REQUESTS = False
    import urllib.error
    import urllib.request

_TIMEOUT = 5  # seconds

# ---------------------------------------------------------------------------
# Module-level token override state
# ---------------------------------------------------------------------------
# These are set by _refresh_access_token() when a 401 triggers a token
# refresh.  They take priority over the environment variables, allowing
# the client to continue working with new tokens without restarting.
# ---------------------------------------------------------------------------

_access_token_override: Optional[str] = None
_refresh_token_override: Optional[str] = None
# Test-fixture injection for v1 API key (parallel to _access_token_override).
_api_key_override: Optional[str] = None


# ---------------------------------------------------------------------------
# Exception classes
# ---------------------------------------------------------------------------


class MistaberClientError(Exception):
    """Raised (under STRICT mode) when a backend call fails.

    Attributes:
        status: HTTP status code, or None when the error predates sending (e.g.
            missing API key).
        message: short server-returned body or local descriptor.
        hint: one-line suggestion for the caller (e.g. "respawn the session").
    """

    def __init__(
        self,
        status: int | None = None,
        message: str = "",
        hint: str = "",
    ) -> None:
        self.status = status
        self.message = message
        self.hint = hint
        super().__init__(f"[{status}] {message} ({hint})")


# ---------------------------------------------------------------------------
# Configuration helpers
# ---------------------------------------------------------------------------


def _session_id() -> Optional[str]:
    return os.environ.get("MISTABER_SESSION_ID")


def _api_base() -> str:
    return os.environ.get("MISTABER_API_BASE", "http://localhost:8001").rstrip("/")


def _api_token() -> Optional[str]:
    return _access_token_override or os.environ.get("MISTABER_API_TOKEN")


def _refresh_token() -> Optional[str]:
    return _refresh_token_override or os.environ.get("MISTABER_REFRESH_TOKEN")


def _auth_key() -> Optional[str]:
    """Prefer the test-override, else the env var. Used only for v1 auth."""
    return _api_key_override or os.environ.get("MISTABER_API_KEY")


def _legacy_token() -> Optional[str]:
    """Prefer the test-override, else the env var. Used only for legacy auth."""
    return _access_token_override or os.environ.get("MISTABER_API_TOKEN")


# ---------------------------------------------------------------------------
# Internal HTTP helpers
# ---------------------------------------------------------------------------


def _headers(idempotency_key: Optional[str] = None) -> Dict[str, str]:
    """Build request headers. Prefers API-key (v1); falls back to Bearer (legacy).

    Raises MistaberClientError if neither env var is set.
    """
    headers: Dict[str, str] = {"Content-Type": "application/json"}
    key = _auth_key()
    if key:
        headers["X-API-Key"] = key
    else:
        tok = _legacy_token()
        if tok:
            warnings.warn(
                "MISTABER_API_TOKEN is deprecated; expect MISTABER_API_KEY after PR #3",
                DeprecationWarning,
                stacklevel=2,
            )
            headers["Authorization"] = f"Bearer {tok}"
        else:
            raise MistaberClientError(
                status=None,
                message="neither MISTABER_API_KEY nor MISTABER_API_TOKEN is set",
                hint="this session is misconfigured; respawn",
            )
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    return headers


def _url(path: str) -> Optional[str]:
    """Build the full endpoint URL, choosing prefix by auth mode.

    Returns ``None`` if ``MISTABER_SESSION_ID`` is not set.
    """
    sid = _session_id()
    if not sid:
        logger.warning("MISTABER_SESSION_ID not set; skipping API call")
        return None
    prefix = "/api/v1/session" if _auth_key() else "/api/session"
    return f"{_api_base()}{prefix}/{sid}{path}"


# ---------------------------------------------------------------------------
# Low-level HTTP transport
# ---------------------------------------------------------------------------


def _raw_request(method: str, url: str, data: Optional[bytes] = None) -> Any:
    """Perform an HTTP request and return the raw response object.

    For ``requests`` lib: returns the ``Response`` object directly (does NOT
    call ``raise_for_status``).

    For ``urllib``: catches ``HTTPError`` and returns it as a response-like
    object so callers can inspect ``.code``.  Successful responses are
    returned as the normal ``http.client.HTTPResponse``.

    Raises on network-level errors (connection refused, DNS failure, etc.).
    """
    if _HAS_REQUESTS:
        return _requests_lib.request(method, url, headers=_headers(), data=data, timeout=_TIMEOUT)
    else:
        req = urllib.request.Request(url, data=data, headers=_headers(), method=method)
        try:
            return urllib.request.urlopen(req, timeout=_TIMEOUT)
        except urllib.error.HTTPError as exc:
            # HTTPError is also a response — has .code, .read(), etc.
            return exc


def _is_401(response: Any) -> bool:
    """Check whether a response indicates a 401 Unauthorized status."""
    code = getattr(response, "status_code", None) or getattr(response, "code", None)
    return code == 401


def _is_error(response: Any) -> bool:
    """Check whether a response indicates an HTTP error (status >= 400)."""
    code = getattr(response, "status_code", None) or getattr(response, "code", None)
    return code is not None and code >= 400


def _parse_response(response: Any) -> Optional[Any]:
    """Extract JSON from a response object, returning None on error."""
    try:
        # requests library
        if hasattr(response, "json") and callable(response.json):
            return response.json()
    except Exception:
        pass

    try:
        # urllib response or HTTPError — both support .read()
        if hasattr(response, "read"):
            raw = response.read()
            if isinstance(raw, bytes):
                return json.loads(raw.decode("utf-8"))
            return json.loads(raw)
    except Exception:
        pass

    return None


def _refresh_access_token() -> bool:
    """Attempt to refresh the access token using the refresh token.

    POSTs directly to ``/api/auth/refresh`` (NOT through ``_request()`` to
    avoid infinite recursion).

    On success, updates both ``_access_token_override`` and
    ``_refresh_token_override`` module globals.

    Returns:
        ``True`` if refresh succeeded and new tokens are stored, ``False``
        otherwise.
    """
    global _access_token_override, _refresh_token_override

    rt = _refresh_token()
    if not rt:
        logger.warning("No refresh token available; cannot refresh access token")
        return False

    url = f"{_api_base()}/api/auth/refresh"
    body = json.dumps({"refresh_token": rt}).encode("utf-8")

    try:
        resp = _raw_request("POST", url, data=body)
    except Exception as exc:
        logger.warning("Token refresh request failed: %s", exc)
        return False

    if _is_error(resp):
        logger.warning("Token refresh returned error status")
        return False

    data = _parse_response(resp)
    if not data or "access_token" not in data:
        logger.warning("Token refresh response missing access_token")
        return False

    _access_token_override = data["access_token"]
    if "refresh_token" in data:
        _refresh_token_override = data["refresh_token"]

    logger.info("Successfully refreshed access token")
    return True


def _request(method: str, path: str, data: Any = None) -> Optional[Any]:
    """Unified HTTP request handler with 401 auto-refresh.

    1. Builds the full URL from path.
    2. Performs the request via ``_raw_request``.
    3. If response is 401, attempts token refresh and retries once.
    4. Parses and returns JSON on success, ``None`` on any error.
    """
    url = _url(path)
    if url is None:
        return None

    body = json.dumps(data).encode("utf-8") if data is not None else b"{}"

    try:
        resp = _raw_request(method, url, data=body)
    except Exception as exc:
        logger.warning("%s %s failed: %s", method, url, exc)
        return None

    # 401 — attempt refresh and retry once
    if _is_401(resp):
        logger.warning("%s %s returned 401; attempting token refresh", method, url)
        if _refresh_access_token():
            try:
                resp = _raw_request(method, url, data=body)
            except Exception as exc:
                logger.warning("%s %s retry failed: %s", method, url, exc)
                return None
            if _is_error(resp):
                logger.warning("%s %s failed after refresh with status error", method, url)
                return None
            return _parse_response(resp)
        else:
            logger.warning("Token refresh failed; cannot retry %s %s", method, url)
            return None

    # Other errors
    if _is_error(resp):
        logger.warning("%s %s failed with error status", method, url)
        return None

    return _parse_response(resp)


# ---------------------------------------------------------------------------
# Thin wrappers (preserve original call sites)
# ---------------------------------------------------------------------------


def _get(path: str) -> Optional[Any]:
    """Perform a GET request and return parsed JSON, or ``None`` on error."""
    return _request("GET", path)


def _put(path: str, data: Any = None) -> Optional[Any]:
    """Perform a PUT request and return parsed JSON, or ``None`` on error."""
    return _request("PUT", path, data)


def _post(path: str, data: Any = None) -> Optional[Any]:
    """Perform a POST request and return parsed JSON, or ``None`` on error."""
    return _request("POST", path, data)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def get_state() -> Optional[dict]:
    """Fetch the full session state.

    Returns:
        Session state dict on success, ``None`` on error.

    Endpoint: ``GET /api/session/{id}/state``
    """
    return _get("/state")


def get_checkpoint(phase: str) -> Optional[dict]:
    """Fetch a single checkpoint by phase name.

    Args:
        phase: Checkpoint phase (e.g. ``"corpus-prep"``, ``"hll-encode"``).

    Returns:
        Checkpoint dict on success, ``None`` on error or not found.

    Endpoint: ``GET /api/session/{id}/checkpoint/{phase}``
    """
    return _get(f"/checkpoint/{phase}")


def update_checkpoint(phase: str, **kwargs) -> bool:
    """Update a checkpoint.

    Args:
        phase: Checkpoint phase name.
        **kwargs: Fields to update.  Accepted keys: ``status``,
            ``approved_by``, ``artifacts``, ``test_results``,
            ``compile_results``, ``metadata``.

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``PUT /api/session/{id}/checkpoint/{phase}``
    """
    result = _put(f"/checkpoint/{phase}", kwargs)
    return result is not None


def update_phase(phase: str) -> bool:
    """Set the session's current workflow phase.

    Args:
        phase: New phase name (e.g. ``"corpus-prep"``).

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``PUT /api/session/{id}/phase``
    """
    result = _put("/phase", {"phase": phase})
    return result is not None


def log_source_fetch(tool: str, reference: str, category: Optional[str] = None) -> bool:
    """Log a source fetch to the session's source chain.

    Args:
        tool: Name of the tool that performed the fetch.
        reference: The textual reference fetched.
        category: Optional category (e.g. ``"text_fetch"``, ``"search"``).

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``POST /api/session/{id}/source-chain``
    """
    data: Dict[str, Any] = {"tool": tool, "reference": reference}
    if category is not None:
        data["category"] = category
    result = _post("/source-chain", data)
    return result is not None


def add_note(phase: str, note: str) -> bool:
    """Add a note to the session.

    Args:
        phase: Phase the note belongs to.
        note: Note text content.

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``POST /api/session/{id}/notes``
    """
    result = _post("/notes", {"phase": phase, "note": note})
    return result is not None


def update_complexity(score: int, factors: Optional[dict] = None) -> bool:
    """Update the session's complexity score and factors.

    Args:
        score: Numeric complexity score.
        factors: Optional dict of contributing complexity factors.

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``PUT /api/session/{id}/complexity``
    """
    data: Dict[str, Any] = {"score": score}
    if factors is not None:
        data["factors"] = factors
    result = _put("/complexity", data)
    return result is not None


def update_metrics(**kwargs) -> bool:
    """Merge key-value pairs into the session's metrics dict.

    Args:
        **kwargs: Metric fields to set or update.  These are merged with
            existing metrics on the server side.

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``PUT /api/session/{id}/metrics``
    """
    result = _put("/metrics", kwargs)
    return result is not None


def update_dependencies(
    required: Optional[List[str]] = None,
    optional: Optional[List[str]] = None,
) -> bool:
    """Update session dependency lists.

    Args:
        required: List of required dependency identifiers.
        optional: List of optional dependency identifiers.

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``PUT /api/session/{id}/dependencies``
    """
    data: Dict[str, Any] = {}
    if required is not None:
        data["required"] = required
    if optional is not None:
        data["optional"] = optional
    result = _put("/dependencies", data)
    return result is not None


def update_questions(pending: int, resolved: int) -> bool:
    """Update the session's question counts.

    Args:
        pending: Number of pending questions.
        resolved: Number of resolved questions.

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``PUT /api/session/{id}/questions``
    """
    result = _put("/questions", {"pending": pending, "resolved": resolved})
    return result is not None


def is_connected() -> bool:
    """Check whether the client is configured and the API is reachable.

    Returns ``True`` when ``MISTABER_SESSION_ID`` and either ``MISTABER_API_KEY``
    or ``MISTABER_API_TOKEN`` are set **and** a GET to the session state succeeds.
    """
    if not _session_id():
        logger.warning("MISTABER_SESSION_ID not set")
        return False
    if not _auth_key() and not _api_token():
        logger.warning(
            "Neither MISTABER_API_KEY nor MISTABER_API_TOKEN set; cannot reach backend"
        )
        return False
    return get_state() is not None
