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

    monkeypatch.setattr(
        srv.mc, "get_state", lambda: {"phase": "corpus-prep", "notes": [], "source_chain": []}
    )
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

    monkeypatch.setattr(
        srv.mc, "get_checkpoint", lambda phase: {"status": "approved", "phase": phase}
    )
    assert srv.session_get_checkpoint(phase="corpus-prep") == {
        "status": "approved",
        "phase": "corpus-prep",
    }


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

    state = {
        "notes": [
            {"phase": "corpus-prep", "note": "a"},
            {"phase": "hll-encode", "note": "b"},
        ]
    }
    monkeypatch.setattr(srv.mc, "get_state", lambda: state)
    result = srv.session_get_notes()
    assert len(result) == 2


def test_session_get_notes_filtered_by_phase(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    state = {
        "notes": [
            {"phase": "corpus-prep", "note": "a"},
            {"phase": "hll-encode", "note": "b"},
            {"phase": "corpus-prep", "note": "c"},
        ]
    }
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


def test_session_add_note_forwards_idempotency_key(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}

    def fake(phase, note, *, idempotency_key=None):
        captured["phase"] = phase
        captured["note"] = note
        captured["idempotency_key"] = idempotency_key
        return True

    monkeypatch.setattr(srv.mc, "add_note", fake)
    srv.session_add_note(phase="corpus-prep", note="hi", idempotency_key="stable-1")
    assert captured["idempotency_key"] == "stable-1"
    assert captured["phase"] == "corpus-prep"
    assert captured["note"] == "hi"


def test_session_log_source_fetch(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}

    def fake(tool, reference, category=None, *, idempotency_key=None):
        captured.update(locals())
        return True

    monkeypatch.setattr(srv.mc, "log_source_fetch", fake)
    result = srv.session_log_source_fetch(
        tool="sefaria_get_text",
        reference="Shulchan Arukh, Yoreh De'ah 87:3",
        category="primary_text",
    )
    assert result == {"ok": True}
    assert captured["tool"] == "sefaria_get_text"
    assert captured["category"] == "primary_text"


def test_session_update_metrics_passes_kwargs(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}
    monkeypatch.setattr(srv.mc, "update_metrics", lambda **kw: captured.update(kw) or True)
    srv.session_update_metrics(rulesCount=12, worlds=6)
    assert captured == {"rulesCount": 12, "worlds": 6}


def test_session_update_dependencies(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}
    monkeypatch.setattr(
        srv.mc,
        "update_dependencies",
        lambda required=None, optional=None: (
            captured.update({"required": required, "optional": optional}) or True
        ),
    )
    srv.session_update_dependencies(required=["SA YD 87"], optional=["Shach"])
    assert captured == {"required": ["SA YD 87"], "optional": ["Shach"]}


def test_session_update_questions(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}
    monkeypatch.setattr(
        srv.mc,
        "update_questions",
        lambda pending, resolved: (
            captured.update({"pending": pending, "resolved": resolved}) or True
        ),
    )
    srv.session_update_questions(pending=3, resolved=7)
    assert captured == {"pending": 3, "resolved": 7}


def test_session_update_complexity(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}
    monkeypatch.setattr(
        srv.mc,
        "update_complexity",
        lambda score, factors=None: captured.update({"score": score, "factors": factors}) or True,
    )
    srv.session_update_complexity(score=7, factors={"machloket": 2})
    assert captured == {"score": 7, "factors": {"machloket": 2}}


def test_engine_query_shells_out_to_cli(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}

    class _Ok:
        def __init__(self):
            self.stdout = '{"results": ["a", "b"], "count": 2}'
            self.stderr = ""

    def fake_run(cmd, capture_output, text, check, timeout):
        captured["cmd"] = cmd
        return _Ok()

    monkeypatch.setattr(srv.subprocess, "run", fake_run)
    monkeypatch.setenv("WORKTREE_PATH", "/tmp/wt")

    result = srv.engine_query(pattern="holds(issur(A,M,L), W)", world="mechaber")
    assert result.get("results") == ["a", "b"]
    # CLI invocation built correctly
    assert captured["cmd"][0] == "mistaber"
    assert "--ontology" in captured["cmd"]
    assert "/tmp/wt/mistaber/ontology" in captured["cmd"]
    assert "query" in captured["cmd"]
    assert "holds(issur(A,M,L), W)" in captured["cmd"]
    assert "--world" in captured["cmd"]
    assert "mechaber" in captured["cmd"]
    assert "--format" in captured["cmd"]
    assert "json" in captured["cmd"]


def test_engine_query_handles_cli_not_found(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    def boom(*a, **kw):
        raise FileNotFoundError("mistaber")

    monkeypatch.setattr(srv.subprocess, "run", boom)
    result = srv.engine_query(pattern="holds(x, W)")
    assert result["ok"] is False
    assert "not found" in result["error"].lower()


def test_engine_query_handles_non_zero_exit(monkeypatch):
    import subprocess

    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    def fake_run(*a, **kw):
        raise subprocess.CalledProcessError(1, "mistaber", stderr="parser error")

    monkeypatch.setattr(srv.subprocess, "run", fake_run)
    result = srv.engine_query(pattern="bad")
    assert result["ok"] is False
    assert "parser error" in result["error"]


def test_engine_compare_joins_worlds(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}

    class _Ok:
        stdout = "{}"
        stderr = ""

    def fake_run(cmd, **kw):
        captured["cmd"] = cmd
        return _Ok()

    monkeypatch.setattr(srv.subprocess, "run", fake_run)

    srv.engine_compare(pattern="status(X, Y)", worlds=["mechaber", "rema"])
    assert "--worlds" in captured["cmd"]
    idx = captured["cmd"].index("--worlds")
    assert captured["cmd"][idx + 1] == "mechaber,rema"


def test_engine_health_reports_cli_presence(monkeypatch, tmp_path):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    monkeypatch.setenv("WORKTREE_PATH", str(tmp_path))
    (tmp_path / "mistaber" / "ontology").mkdir(parents=True)
    # Pretend CLI is on path
    monkeypatch.setattr(srv.shutil, "which", lambda name: "/usr/local/bin/mistaber")

    result = srv.engine_health()
    assert result["cli_on_path"] is True
    assert result["ontology_exists"] is True
    assert result["worktree_path"] == str(tmp_path)


def test_engine_health_reports_missing_cli(monkeypatch):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    monkeypatch.setattr(srv.shutil, "which", lambda name: None)
    monkeypatch.delenv("WORKTREE_PATH", raising=False)

    result = srv.engine_health()
    assert result["cli_on_path"] is False
    # ontology_exists reports False for the fallback path when it doesn't exist
    # (we can't assert its value without knowing CWD — skip that check)


def test_dsl_build_invokes_python_module(monkeypatch, tmp_path):
    if "servers.mcp_mistaber" in sys.modules:
        del sys.modules["servers.mcp_mistaber"]
    from servers import mcp_mistaber as srv

    captured = {}

    class _Ok:
        returncode = 0
        stdout = "built ok"
        stderr = ""

    def fake_run(cmd, cwd=None, capture_output=None, text=None, timeout=None):
        captured["cmd"] = cmd
        captured["cwd"] = cwd
        return _Ok()

    monkeypatch.setattr(srv.subprocess, "run", fake_run)
    monkeypatch.setenv("WORKTREE_PATH", str(tmp_path))

    result = srv.dsl_build()
    assert result["ok"] is True
    assert captured["cmd"] == ["python3", "-m", "mistaber.dsl.build"]
    assert captured["cwd"] == str(tmp_path)
