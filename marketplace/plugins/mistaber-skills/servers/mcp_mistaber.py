"""Mistaber MCP server — exposes mistaber_client functions and local engine CLI
as MCP tools for Claude Code agents.

Registered via the plugin manifest's ``mcpServers`` block (or, equivalently, via
an ``.mcp.json`` in the project that references ${CLAUDE_PLUGIN_ROOT}).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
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
    return list(state.get("source_chain", []))


@mcp.tool()
def session_get_notes(phase: str | None = None) -> list:
    """List session notes. Optionally filter by phase name."""
    state = mc.get_state() or {}
    notes = state.get("notes", [])
    if phase:
        notes = [n for n in notes if n.get("phase") == phase]
    return list(notes)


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
    """Update the session's complexity score and (optional) factor breakdown."""
    return {"ok": bool(mc.update_complexity(score=score, factors=factors))}


# ---------------------------------------------------------------------------
# Engine CLI wrappers — local ASP engine operations
# ---------------------------------------------------------------------------


def _ontology_path() -> str:
    wt = os.environ.get("WORKTREE_PATH") or ""
    if wt:
        return str(Path(wt) / "mistaber" / "ontology")
    return "./mistaber/ontology"


def _sanitize_stderr(text: str, limit: int = 500) -> str:
    """Trim and redact subprocess stderr before surfacing to MCP callers.

    Absolute paths in clingo/xclingo tracebacks leak local filesystem layout
    to anyone listening on the MCP stream. Keep the last `limit` chars and
    collapse `/home/<user>/` and `/root/` prefixes.
    """
    import re as _re

    snippet = (text or "").strip()
    if len(snippet) > limit:
        snippet = "..." + snippet[-limit:]
    snippet = _re.sub(r"/home/[^/\s]+/", "~/", snippet)
    snippet = _re.sub(r"/root/", "~/", snippet)
    return snippet


def _run_cli(args: list[str], timeout: int = 30) -> dict:
    cmd = ["mistaber", "--ontology", _ontology_path(), *args, "--format", "json"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=timeout)
        return json.loads(r.stdout) if r.stdout.strip() else {"ok": True}
    except subprocess.CalledProcessError as e:
        return {
            "ok": False,
            "error": _sanitize_stderr(e.stderr or str(e)),
            "hint": "mistaber CLI exited non-zero",
        }
    except FileNotFoundError:
        return {
            "ok": False,
            "error": "mistaber CLI not found on PATH",
            "hint": "run /mistaber-doctor or install the CLI",
        }
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "error": f"timed out after {timeout}s",
            "hint": "try a more specific pattern",
        }
    except json.JSONDecodeError:
        return {
            "ok": False,
            "error": "CLI output was not valid JSON",
            "hint": "pattern may need quoting",
        }


@mcp.tool()
def engine_query(pattern: str, world: str | None = None) -> dict:
    """Query atoms matching an ASP pattern (e.g. `holds(issur(A,M,L), W)`)."""
    args = ["query", pattern]
    if world:
        args += ["--world", world]
    return _run_cli(args)


@mcp.tool()
def engine_analyze(scenario_path: str, world: str | None = None) -> dict:
    """Analyze a scenario file (.hll or .lp) and return derived atoms."""
    args = ["analyze", scenario_path]
    if world:
        args += ["--world", world]
    return _run_cli(args, timeout=60)


@mcp.tool()
def engine_explain(atom: str, world: str | None = None) -> dict:
    """Explain the derivation of an atom via xclingo."""
    args = ["explain", atom]
    if world:
        args += ["--world", world]
    return _run_cli(args, timeout=60)


@mcp.tool()
def engine_compare(pattern: str, worlds: list[str]) -> dict:
    """Compare query results across multiple worlds."""
    return _run_cli(["compare", pattern, "--worlds", ",".join(worlds)])


@mcp.tool()
def engine_machloket(pattern: str) -> dict:
    """Find machloket (disputes) — atoms that disagree across worlds."""
    return _run_cli(["machloket", pattern])


@mcp.tool()
def engine_health() -> dict:
    """Check that the mistaber CLI is on PATH and the ontology dir exists."""
    cli = shutil.which("mistaber")
    ont = Path(_ontology_path())
    return {
        "cli_on_path": cli is not None,
        "cli_path": cli or "",
        "ontology_dir": str(ont),
        "ontology_exists": ont.is_dir(),
        "worktree_path": os.environ.get("WORKTREE_PATH", ""),
    }


@mcp.tool()
def dsl_build() -> dict:
    """Rebuild ontology/ from dsl/*.hll — runs `python -m mistaber.dsl.build`."""
    try:
        r = subprocess.run(
            ["python3", "-m", "mistaber.dsl.build"],
            cwd=os.environ.get("WORKTREE_PATH") or None,
            capture_output=True,
            text=True,
            timeout=120,
        )
        return {
            "ok": r.returncode == 0,
            "stdout": r.stdout[-2000:] if r.stdout else "",
            "stderr": r.stderr[-2000:] if r.stderr else "",
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


if __name__ == "__main__":
    # Activate strict mode so library errors surface as structured exceptions
    # instead of the hook-friendly silent-None default. Only set when running
    # as the server entry point — not on import — to avoid test bleed.
    os.environ.setdefault("MISTABER_CLIENT_STRICT", "1")
    mcp.run()
