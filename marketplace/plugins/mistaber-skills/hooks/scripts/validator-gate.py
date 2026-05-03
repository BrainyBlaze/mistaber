#!/usr/bin/env python3
"""PreToolUse hook for mcp__mistaber__session_update_checkpoint.

Blocks the call when the agent is about to mark a checkpoint as
`pending_review` without a valid validation-report-<phase>.md artifact.

The artifact must:
  - exist in .mistaber-artifacts/ (relative to WORKTREE_PATH or CWD)
  - contain YAML frontmatter with:
      phase: <matching checkpoint phase>
      passed: true

Any other status transition (in_progress, approved, tests_failed, etc.)
passes through. The hook never blocks non-transition calls.

Conventions (match phase-gate.py):
- Read tool_input JSON from sys.argv[1]
- Emit {"continue": bool, "message": str} to stdout
- Exit 0 to allow, 1 to block
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _parse_tool_input(raw: str) -> dict:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def _respond(allow: bool, message: str) -> None:
    print(json.dumps({"continue": allow, "message": message}))
    sys.exit(0 if allow else 1)


def _parse_frontmatter(text: str) -> dict | None:
    """Return parsed YAML frontmatter or None if malformed."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fm_raw = text[4:end]

    try:
        import yaml  # type: ignore[import-untyped]

        parsed = yaml.safe_load(fm_raw)
        return parsed if isinstance(parsed, dict) else None
    except ImportError:
        pass

    # Fallback tiny parser for the two keys we need.
    result: dict = {}
    for line in fm_raw.splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            result[k.strip()] = v.strip().strip('"').strip("'")
    return result


def main() -> None:
    raw = sys.argv[1] if len(sys.argv) > 1 else "{}"
    tool_input = _parse_tool_input(raw)

    phase = tool_input.get("phase")
    new_status = tool_input.get("status")

    # Only gate the → pending_review edge.
    if new_status != "pending_review":
        _respond(True, "validator-gate: no-op (status not pending_review)")

    if not phase:
        _respond(
            False,
            "validator-gate: session_update_checkpoint missing 'phase'; "
            "cannot verify validation report.",
        )

    worktree = os.environ.get("WORKTREE_PATH") or ""
    artifacts_dir = (
        Path(worktree) / ".mistaber-artifacts" if worktree else Path(".mistaber-artifacts")
    )
    report_path = artifacts_dir / f"validation-report-{phase}.md"

    if not report_path.exists():
        _respond(
            False,
            f"validator-gate: {report_path} missing. Create a valid "
            f"validation-report-{phase}.md (with YAML frontmatter declaring "
            f"phase: {phase!r} and passed: true) before marking this checkpoint "
            f"pending_review. The artifact may be produced by the encoding-validator "
            f"subagent (phases that dispatch it) or written directly by the agent "
            f"as a self-attestation (phases that own their own DoD).",
        )

    meta = _parse_frontmatter(report_path.read_text(encoding="utf-8"))
    if meta is None:
        _respond(False, f"validator-gate: {report_path} has malformed or missing YAML frontmatter.")

    if meta.get("phase") != phase:
        _respond(
            False,
            f"validator-gate: {report_path} reports phase="
            f"{meta.get('phase')!r} but transition is for phase={phase!r}. "
            f"Re-run the validator with the correct phase.",
        )

    passed = meta.get("passed")
    if passed not in (True, "true", "True"):
        _respond(
            False,
            f"validator-gate: {report_path} reports passed={passed!r}. "
            f"Read its findings_summary, address each failing item, then "
            f"re-invoke the validator.",
        )

    _respond(True, f"validator-gate: {report_path} PASS; allowing transition.")


if __name__ == "__main__":
    main()
