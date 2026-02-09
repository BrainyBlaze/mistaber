#!/usr/bin/env python3
"""
Checkpoint Enforcement Hook

Event: Stop
Purpose: Ensure checkpoints are addressed before session ends.

This hook:
1. Queries the dashboard API for session state
2. Checks for pending review checkpoints
3. Checks for in-progress work
4. WARNs (does not block) if work will be lost
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

try:
    import mistaber_client
except ImportError:
    mistaber_client = None


def load_session_state() -> dict | None:
    """Load session state from the dashboard API."""
    if mistaber_client is None:
        return None

    try:
        state = mistaber_client.get_state()
        if state and "checkpoints" in state:
            # Convert list to dict keyed by phase if needed
            if isinstance(state["checkpoints"], list):
                state["checkpoints"] = {cp["phase"]: cp for cp in state["checkpoints"]}
        return state
    except Exception:
        return None


def get_pending_checkpoints(session: dict) -> list[str]:
    """Get list of checkpoints pending review."""
    pending = []
    checkpoints = session.get("checkpoints", {})

    for name, data in checkpoints.items():
        status = data.get("status", "not_started")
        if status == "pending_review":
            pending.append(name)

    return pending


def get_in_progress_phase(session: dict) -> str | None:
    """Get current in-progress phase."""
    return session.get("current_phase")


def main():
    """Main hook execution."""
    output = {
        "continue": True,  # Never block session end
        "message": "",
    }

    session = load_session_state()

    if session is None:
        if mistaber_client is not None:
            # API is configured but unreachable
            output["message"] = (
                "Warning: Could not reach Mistaber dashboard API.\n"
                "Session state may not be up to date."
            )
            print(json.dumps(output))
            return 0

        # No client configured - nothing to warn about
        print(json.dumps(output))
        return 0

    messages = []

    # Check for pending checkpoints
    pending = get_pending_checkpoints(session)
    if pending:
        messages.append(
            f"Pending Checkpoints: {', '.join(pending)}\n"
            "   These require human review before proceeding."
        )

    # Check for in-progress work
    current_phase = get_in_progress_phase(session)
    if current_phase and current_phase not in ["complete", "not_started"]:
        target = session.get("target_seif", "unknown")
        messages.append(
            f"In-Progress Work: {target} ({current_phase})\n"
            f"   Session state saved - resume with 'Resume encoding {target}'"
        )

    # Check for required test files in validate phase
    artifacts_dir = Path(".mistaber-artifacts")
    current_phase = get_in_progress_phase(session)
    if current_phase == "validate":
        tests_dir = artifacts_dir / "tests"
        has_lp = any(tests_dir.glob("*.lp")) if tests_dir.exists() else False
        has_py = any(tests_dir.glob("test_*.py")) if tests_dir.exists() else False
        if not has_lp or not has_py:
            missing = []
            if not has_lp:
                missing.append(".lp scenario file")
            if not has_py:
                missing.append("test_*.py pytest file")
            messages.append(
                f"Missing Test Files: {', '.join(missing)}\n"
                "   MANDATORY: Create test files in .mistaber-artifacts/tests/ before checkpoint approval."
            )

    # Generate artifacts reminder if needed
    artifacts_dir = Path(".mistaber-artifacts")
    if artifacts_dir.exists():
        artifact_count = len(list(artifacts_dir.glob("*")))
        if artifact_count > 0:
            messages.append(
                f"Artifacts: {artifact_count} files in .mistaber-artifacts/\n"
                "   Review these before next session."
            )

    if messages:
        output["message"] = (
            "===================================\n"
            "Mistaber Session Summary\n"
            "===================================\n\n"
            + "\n\n".join(messages)
            + "\n\n==================================="
        )

    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
