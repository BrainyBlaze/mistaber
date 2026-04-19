"""Tests for validator-gate.py hook.

The hook is invoked with a JSON tool_input as sys.argv[1] and must emit
{"continue": bool, "message": str} on stdout, exit 0 (allow) or 1 (block).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HOOK = (
    Path(__file__).resolve().parent.parent
    / "hooks"
    / "scripts"
    / "validator-gate.py"
)


def _run(tool_input: dict, worktree: Path | None = None) -> tuple[int, dict]:
    """Invoke the hook with a given tool_input; return (exit_code, parsed stdout)."""
    env = {"PATH": "/usr/bin:/bin"}
    if worktree is not None:
        env["WORKTREE_PATH"] = str(worktree)
    result = subprocess.run(
        [sys.executable, str(HOOK), json.dumps(tool_input)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    out = json.loads(result.stdout) if result.stdout.strip() else {}
    return result.returncode, out


def test_non_pending_review_status_allows(tmp_path):
    """Status transitions other than → pending_review pass through."""
    rc, resp = _run(
        {"phase": "hll-encode", "status": "in_progress"},
        worktree=tmp_path,
    )
    assert rc == 0
    assert resp["continue"] is True


def test_missing_phase_blocks(tmp_path):
    rc, resp = _run({"status": "pending_review"}, worktree=tmp_path)
    assert rc == 1
    assert resp["continue"] is False
    assert "missing 'phase'" in resp["message"]


def test_report_missing_blocks(tmp_path):
    (tmp_path / ".mistaber-artifacts").mkdir()
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 1
    assert resp["continue"] is False
    assert "missing" in resp["message"]


def test_report_malformed_blocks(tmp_path):
    artifacts = tmp_path / ".mistaber-artifacts"
    artifacts.mkdir()
    (artifacts / "validation-report-hll-encode.md").write_text(
        "no frontmatter here", encoding="utf-8"
    )
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 1
    assert "frontmatter" in resp["message"]


def test_report_phase_mismatch_blocks(tmp_path):
    artifacts = tmp_path / ".mistaber-artifacts"
    artifacts.mkdir()
    (artifacts / "validation-report-hll-encode.md").write_text(
        "---\nphase: corpus-prep\npassed: true\n---\n# body\n",
        encoding="utf-8",
    )
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 1
    assert "hll-encode" in resp["message"]


def test_report_passed_false_blocks(tmp_path):
    artifacts = tmp_path / ".mistaber-artifacts"
    artifacts.mkdir()
    (artifacts / "validation-report-hll-encode.md").write_text(
        "---\nphase: hll-encode\npassed: false\n---\n# body\n",
        encoding="utf-8",
    )
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 1
    assert "passed" in resp["message"].lower()


def test_report_passed_true_allows(tmp_path):
    artifacts = tmp_path / ".mistaber-artifacts"
    artifacts.mkdir()
    (artifacts / "validation-report-hll-encode.md").write_text(
        "---\nphase: hll-encode\npassed: true\n---\n# body\n",
        encoding="utf-8",
    )
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 0
    assert resp["continue"] is True
    assert "PASS" in resp["message"]
