"""
Mistaber Dashboard API Client
==============================

A lightweight Python client for communicating with the Mistaber dashboard
backend REST API.  Designed for use by agent hooks and skills that run
inside Claude Code sessions.

Environment variables
---------------------
MISTABER_SESSION_ID   (required) UUID of the active encoding session.
MISTABER_API_KEY      (required) API key for v1 authentication.
MISTABER_API_TOKEN    (legacy)   Bearer token for legacy JWT authentication.
MISTABER_API_BASE     (optional) Base URL of the dashboard backend.
                       Defaults to http://localhost:8001
MISTABER_CLIENT_STRICT (optional) When set to any truthy value, non-2xx
                       responses raise ``MistaberClientError`` instead of
                       returning ``None`` silently.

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
exceptions to the caller (unless ``MISTABER_CLIENT_STRICT`` is set).
"""

from __future__ import annotations

import json
import logging
import os
import time
import uuid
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
# Rate limit retry configuration
# ---------------------------------------------------------------------------
_RATE_LIMIT_RETRIES = 3  # Max retry attempts on 429
_RATE_LIMIT_BACKOFF_BASE = 1.0  # Initial backoff in seconds (exponential: 1s, 2s, 4s)

# ---------------------------------------------------------------------------
# Module-level token override state
# ---------------------------------------------------------------------------
# _access_token_override is kept for test-fixture injection (legacy JWT path).
# _api_key_override is kept for test-fixture injection (v1 API key path).
# ---------------------------------------------------------------------------

_access_token_override: Optional[str] = None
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


def _auth_key() -> Optional[str]:
    """Prefer the test-override, else the env var. Used only for v1 auth."""
    return _api_key_override or os.environ.get("MISTABER_API_KEY")


def _legacy_token() -> Optional[str]:
    """Prefer the test-override, else the env var. Used only for legacy auth."""
    return _access_token_override or os.environ.get("MISTABER_API_TOKEN")


# Strict mode configuration
_STRICT_VALUES = {"1", "true", "yes", "on"}


def _strict_mode() -> bool:
    """Check if strict mode is enabled.

    Strict mode is only enabled when MISTABER_CLIENT_STRICT is set to an
    explicit truthy value (1, true, yes, on). Avoids Python truthiness
    pitfall where "0", "false", etc. are truthy strings.
    """
    return os.environ.get("MISTABER_CLIENT_STRICT", "").strip().lower() in _STRICT_VALUES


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


def _raw_request(method: str, url: str, data: Optional[bytes] = None, idempotency_key: Optional[str] = None) -> Any:
    """Perform an HTTP request and return the raw response object.

    For ``requests`` lib: returns the ``Response`` object directly (does NOT
    call ``raise_for_status``).

    For ``urllib``: catches ``HTTPError`` and returns it as a response-like
    object so callers can inspect ``.code``.  Successful responses are
    returned as the normal ``http.client.HTTPResponse``.

    Raises on network-level errors (connection refused, DNS failure, etc.).
    """
    if _HAS_REQUESTS:
        return _requests_lib.request(method, url, headers=_headers(idempotency_key=idempotency_key), data=data, timeout=_TIMEOUT)
    else:
        req = urllib.request.Request(url, data=data, headers=_headers(idempotency_key=idempotency_key), method=method)
        try:
            return urllib.request.urlopen(req, timeout=_TIMEOUT)
        except urllib.error.HTTPError as exc:
            # HTTPError is also a response — has .code, .read(), etc.
            return exc


def _request_with_retry(method: str, url: str, data: Optional[bytes] = None, idempotency_key: Optional[str] = None) -> Any:
    """Retry on 429 (rate limit) with exponential backoff.

    Retries up to _RATE_LIMIT_RETRIES times on 429, sleeping with exponential
    backoff (1s, 2s, 4s). Passes through all other status codes.

    Args:
        method: HTTP method (GET, POST, etc.)
        url: Full URL to request
        data: Optional request body as bytes
        idempotency_key: Optional idempotency key for deduplication

    Returns:
        Raw response object (same as _raw_request).
    """
    delay = _RATE_LIMIT_BACKOFF_BASE
    attempt = 0
    while True:
        resp = _raw_request(method, url, data=data, idempotency_key=idempotency_key)
        status = getattr(resp, "status_code", None) or getattr(resp, "code", None)
        if status != 429 or attempt >= _RATE_LIMIT_RETRIES:
            return resp
        time.sleep(delay)
        delay *= 2
        attempt += 1


def _handle_response(resp: Any) -> Any:
    """Standardize response handling.

    On 2xx: return parsed JSON (or None if no body).
    On non-2xx: raise ``MistaberClientError`` when ``MISTABER_CLIENT_STRICT``
    is set, else log a warning and return ``None``.
    """
    status = getattr(resp, "status_code", None) or getattr(resp, "code", None)

    if status is not None and status < 300:
        # Try requests-style .json() first
        try:
            if hasattr(resp, "json") and callable(resp.json):
                return resp.json()
        except Exception:
            pass
        # Fallback: urllib response / HTTPError — both have .read()
        try:
            if hasattr(resp, "read"):
                raw = resp.read()
                if isinstance(raw, bytes):
                    return json.loads(raw.decode("utf-8"))
                return json.loads(raw)
        except Exception:
            pass
        return None

    # Non-2xx
    body = getattr(resp, "text", "") or ""
    url = getattr(getattr(resp, "request", None), "url", "?")
    if _strict_mode():
        raise MistaberClientError(
            status=status,
            message=body[:500],
            hint="",
        )
    logger.warning("%s -> %s", url, status)
    return None


def _request(method: str, path: str, data: Any = None, idempotency_key: Optional[str] = None) -> Optional[Any]:
    """Unified HTTP request handler.

    1. Builds the full URL from path.
    2. Performs the request via ``_request_with_retry`` (retries on 429).
    3. Routes the response through ``_handle_response`` which handles
       2xx (parse JSON) and non-2xx (raise in strict mode, warn + None
       in silent mode).  Transport-level errors bubble up from
       ``_request_with_retry`` and are caught here, returning ``None``.
    """
    url = _url(path)
    if url is None:
        return None

    body = json.dumps(data).encode("utf-8") if data is not None else b"{}"

    try:
        resp = _request_with_retry(method, url, data=body, idempotency_key=idempotency_key)
    except Exception as exc:
        logger.warning("%s %s failed: %s", method, url, exc)
        return None

    return _handle_response(resp)


# ---------------------------------------------------------------------------
# Thin wrappers (preserve original call sites)
# ---------------------------------------------------------------------------


def _get(path: str) -> Optional[Any]:
    """Perform a GET request and return parsed JSON, or ``None`` on error."""
    return _request("GET", path)


def _put(path: str, data: Any = None) -> Optional[Any]:
    """Perform a PUT request and return parsed JSON, or ``None`` on error."""
    return _request("PUT", path, data)


def _post(path: str, data: Any = None, *, idempotency_key: Optional[str] = None) -> Optional[Any]:
    """Perform a POST request and return parsed JSON, or ``None`` on error."""
    return _request("POST", path, data, idempotency_key=idempotency_key)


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


def log_source_fetch(tool: str, reference: str, category: Optional[str] = None, *, idempotency_key: Optional[str] = None) -> bool:
    """Log a source fetch to the session's source chain.

    Args:
        tool: Name of the tool that performed the fetch.
        reference: The textual reference fetched.
        category: Optional category (e.g. ``"text_fetch"``, ``"search"``).
        idempotency_key: Optional stable key for deduplication. If not provided,
            a UUID is auto-generated.

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``POST /api/session/{id}/source-chain``
    """
    data: Dict[str, Any] = {"tool": tool, "reference": reference}
    if category is not None:
        data["category"] = category
    key = idempotency_key or str(uuid.uuid4())
    result = _post("/source-chain", data, idempotency_key=key)
    return result is not None


def add_note(phase: str, note: str, *, idempotency_key: Optional[str] = None) -> bool:
    """Add a note to the session.

    Args:
        phase: Phase the note belongs to.
        note: Note text content.
        idempotency_key: Optional stable key for deduplication. If not provided,
            a UUID is auto-generated.

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``POST /api/session/{id}/notes``
    """
    key = idempotency_key or str(uuid.uuid4())
    result = _post("/notes", {"phase": phase, "note": note}, idempotency_key=key)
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


def update_status(status: str) -> bool:
    """Update session status (e.g. 'in_progress', 'complete').

    Args:
        status: New status value.

    Returns:
        ``True`` on success, ``False`` on error.

    Endpoint: ``PUT /api/session/{id}/status``
    """
    result = _put("/status", {"status": status})
    return result is not None


def is_connected() -> bool:
    """Check whether the client is configured and the API is reachable.

    Returns ``True`` when ``MISTABER_SESSION_ID`` and either ``MISTABER_API_KEY``
    or ``MISTABER_API_TOKEN`` are set **and** a GET to the session state succeeds.

    Always returns bool, never raises — even under STRICT mode.
    """
    if not _session_id():
        logger.warning("MISTABER_SESSION_ID not set")
        return False
    if not _auth_key() and not _api_token():
        logger.warning(
            "Neither MISTABER_API_KEY nor MISTABER_API_TOKEN set; cannot reach backend"
        )
        return False
    try:
        return get_state() is not None
    except MistaberClientError:
        return False
