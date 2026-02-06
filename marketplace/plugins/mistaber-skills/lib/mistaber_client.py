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
# Configuration helpers
# ---------------------------------------------------------------------------


def _session_id() -> Optional[str]:
    return os.environ.get("MISTABER_SESSION_ID")


def _api_base() -> str:
    return os.environ.get("MISTABER_API_BASE", "http://localhost:8001").rstrip("/")


def _api_token() -> Optional[str]:
    return os.environ.get("MISTABER_API_TOKEN")


# ---------------------------------------------------------------------------
# Internal HTTP helpers
# ---------------------------------------------------------------------------


def _headers() -> Dict[str, str]:
    """Build common request headers including Authorization."""
    token = _api_token()
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _url(path: str) -> Optional[str]:
    """Build the full endpoint URL.

    Returns ``None`` if ``MISTABER_SESSION_ID`` is not set.
    """
    sid = _session_id()
    if not sid:
        logger.debug("MISTABER_SESSION_ID not set; skipping API call")
        return None
    return f"{_api_base()}/api/session/{sid}{path}"


def _get(path: str) -> Optional[Any]:
    """Perform a GET request and return parsed JSON, or ``None`` on error."""
    url = _url(path)
    if url is None:
        return None

    try:
        if _HAS_REQUESTS:
            resp = _requests_lib.get(url, headers=_headers(), timeout=_TIMEOUT)
            resp.raise_for_status()
            return resp.json()
        else:
            req = urllib.request.Request(url, headers=_headers(), method="GET")
            with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
                return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        logger.debug("GET %s failed: %s", url, exc)
        return None


def _put(path: str, data: Any = None) -> Optional[Any]:
    """Perform a PUT request and return parsed JSON, or ``None`` on error."""
    url = _url(path)
    if url is None:
        return None

    body = json.dumps(data).encode("utf-8") if data is not None else b"{}"

    try:
        if _HAS_REQUESTS:
            resp = _requests_lib.put(
                url,
                headers=_headers(),
                data=body,
                timeout=_TIMEOUT,
            )
            resp.raise_for_status()
            return resp.json()
        else:
            req = urllib.request.Request(url, data=body, headers=_headers(), method="PUT")
            with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
                return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        logger.debug("PUT %s failed: %s", url, exc)
        return None


def _post(path: str, data: Any = None) -> Optional[Any]:
    """Perform a POST request and return parsed JSON, or ``None`` on error."""
    url = _url(path)
    if url is None:
        return None

    body = json.dumps(data).encode("utf-8") if data is not None else b"{}"

    try:
        if _HAS_REQUESTS:
            resp = _requests_lib.post(
                url,
                headers=_headers(),
                data=body,
                timeout=_TIMEOUT,
            )
            resp.raise_for_status()
            return resp.json()
        else:
            req = urllib.request.Request(url, data=body, headers=_headers(), method="POST")
            with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
                return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        logger.debug("POST %s failed: %s", url, exc)
        return None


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

    Returns ``True`` when ``MISTABER_SESSION_ID`` and ``MISTABER_API_TOKEN``
    are set **and** a GET to ``/api/session/{id}/state`` succeeds.
    """
    if not _session_id() or not _api_token():
        return False
    return get_state() is not None
