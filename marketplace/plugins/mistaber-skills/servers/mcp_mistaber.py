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


# ---------------------------------------------------------------------------
# Session read tools — thin wrappers over mistaber_client
# ---------------------------------------------------------------------------


@mcp.tool()
def session_get_state() -> dict:
    """Fetch full session state: phase, checkpoints, notes, source_chain, metrics."""
    return mc.get_state() or {}


@mcp.tool()
def session_get_checkpoint(phase: str) -> dict:
    """Fetch a single checkpoint by phase name (corpus-prep, hll-encode, validate, review, commit)."""
    return mc.get_checkpoint(phase) or {}


@mcp.tool()
def session_get_source_chain() -> list:
    """List all Sefaria fetches logged in this session (from session state)."""
    state = mc.get_state() or {}
    return state.get("source_chain", [])


@mcp.tool()
def session_get_notes(phase: str | None = None) -> list:
    """List session notes. Optionally filter by phase name."""
    state = mc.get_state() or {}
    notes = state.get("notes", [])
    if phase:
        notes = [n for n in notes if n.get("phase") == phase]
    return notes


# ---------------------------------------------------------------------------
# Session write tools — phase / status / checkpoint
# ---------------------------------------------------------------------------


@mcp.tool()
def session_update_checkpoint(
    phase: str,
    status: str | None = None,
    approved_by: str | None = None,
    artifacts: dict | None = None,
    test_results: dict | None = None,
    compile_results: dict | None = None,
    metadata: dict | None = None,
) -> dict:
    """Update a phase checkpoint. Only non-None fields are sent to the backend.

    phase values: corpus-prep | hll-encode | validate | review | commit.
    status values: not_started | in_progress | pending_review | approved |
      complete | tests_passed | tests_failed.
    """
    kw = {
        k: v
        for k, v in {
            "status": status,
            "approved_by": approved_by,
            "artifacts": artifacts,
            "test_results": test_results,
            "compile_results": compile_results,
            "metadata": metadata,
        }.items()
        if v is not None
    }
    return {"ok": bool(mc.update_checkpoint(phase=phase, **kw))}


@mcp.tool()
def session_update_phase(phase: str) -> dict:
    """Set the session's current workflow phase."""
    return {"ok": bool(mc.update_phase(phase))}


@mcp.tool()
def session_update_status(status: str) -> dict:
    """Update session status (e.g. in_progress, complete)."""
    return {"ok": bool(mc.update_status(status))}


# ---------------------------------------------------------------------------
# Session write tools — notes / source-fetch / metrics / deps / questions / complexity
# ---------------------------------------------------------------------------


@mcp.tool()
def session_add_note(
    phase: str,
    note: str,
    idempotency_key: str | None = None,
) -> dict:
    """Add a milestone note to the session. Provide an explicit idempotency_key
    if you intend to retry across logical failures."""
    return {"ok": bool(mc.add_note(phase=phase, note=note, idempotency_key=idempotency_key))}


@mcp.tool()
def session_log_source_fetch(
    tool: str,
    reference: str,
    category: str | None = None,
    idempotency_key: str | None = None,
) -> dict:
    """Log a Sefaria MCP tool call to the session's source chain."""
    return {
        "ok": bool(
            mc.log_source_fetch(
                tool=tool,
                reference=reference,
                category=category,
                idempotency_key=idempotency_key,
            )
        )
    }


@mcp.tool()
def session_update_metrics(**fields) -> dict:
    """Merge arbitrary key-value pairs into session metrics."""
    return {"ok": bool(mc.update_metrics(**fields))}


@mcp.tool()
def session_update_dependencies(
    required: list[str] | None = None,
    optional: list[str] | None = None,
) -> dict:
    """Track dependencies on external sources (required/optional)."""
    return {"ok": bool(mc.update_dependencies(required=required, optional=optional))}


@mcp.tool()
def session_update_questions(pending: int, resolved: int) -> dict:
    """Update pending/resolved question counts."""
    return {"ok": bool(mc.update_questions(pending=pending, resolved=resolved))}


@mcp.tool()
def session_update_complexity(score: int, factors: dict | None = None) -> dict:
    """Update the seif's complexity score and (optional) factor breakdown."""
    return {"ok": bool(mc.update_complexity(score=score, factors=factors))}


if __name__ == "__main__":
    # Activate strict mode so library errors surface as structured exceptions
    # instead of the hook-friendly silent-None default. Only set when running
    # as the server entry point — not on import — to avoid test bleed.
    os.environ.setdefault("MISTABER_CLIENT_STRICT", "1")
    mcp.run()
