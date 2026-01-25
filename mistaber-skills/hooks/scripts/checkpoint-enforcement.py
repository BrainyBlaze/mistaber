#!/usr/bin/env python3
"""
Checkpoint Enforcement Hook

Event: Stop
Purpose: Ensure checkpoints are addressed before session ends.

This hook:
1. Checks for pending review checkpoints
2. Checks for in-progress work
3. WARNs (does not block) if work will be lost
"""

import json
import sys
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


def load_session_state() -> dict | None:
    """Load existing session state."""
    session_path = Path(".mistaber-session.yaml")
    if not session_path.exists():
        return None

    if yaml is None:
        return None

    try:
        with open(session_path, "r") as f:
            return yaml.safe_load(f)
    except Exception:
        return None


def save_session_state(session: dict) -> None:
    """Save session state with last activity timestamp."""
    if yaml is None:
        return

    session["last_activity"] = datetime.now().isoformat()

    session_path = Path(".mistaber-session.yaml")

    try:
        with open(session_path, "w") as f:
            yaml.dump(session, f, default_flow_style=False, allow_unicode=True)
    except Exception:
        pass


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
        # No session - nothing to warn about
        print(json.dumps(output))
        return 0

    messages = []

    # Check for pending checkpoints
    pending = get_pending_checkpoints(session)
    if pending:
        messages.append(
            f"⏳ **Pending Checkpoints:** {', '.join(pending)}\n"
            "   These require human review before proceeding."
        )

    # Check for in-progress work
    current_phase = get_in_progress_phase(session)
    if current_phase and current_phase not in ["complete", "not_started"]:
        target = session.get("target_seif", "unknown")
        messages.append(
            f"📋 **In-Progress Work:** {target} ({current_phase})\n"
            "   Session state saved - resume with 'Resume encoding {target}'"
        )

    # Generate artifacts reminder if needed
    artifacts_dir = Path(".mistaber-artifacts")
    if artifacts_dir.exists():
        artifact_count = len(list(artifacts_dir.glob("*")))
        if artifact_count > 0:
            messages.append(
                f"📁 **Artifacts:** {artifact_count} files in .mistaber-artifacts/\n"
                "   Review these before next session."
            )

    if messages:
        output["message"] = (
            "═══════════════════════════════════════════\n"
            "📋 **Mistaber Session Summary**\n"
            "═══════════════════════════════════════════\n\n"
            + "\n\n".join(messages)
            + "\n\n═══════════════════════════════════════════"
        )

        # Update session with last activity
        save_session_state(session)

    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
