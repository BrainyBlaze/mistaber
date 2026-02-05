#!/usr/bin/env python3
"""
Session Initialization Hook

Event: SessionStart
Purpose: Load workflow state, inject context about current phase and pending checkpoints.

This hook runs at the start of every Claude Code session and:
1. Queries the dashboard API for session state
2. Loads current workflow state
3. Outputs reminder about workflow rules
4. Injects context about pending work
"""

import json
import os
import sys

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
            # Convert list to dict keyed by phase for format_checkpoint_status
            if isinstance(state["checkpoints"], list):
                state["checkpoints"] = {cp["phase"]: cp for cp in state["checkpoints"]}
        return state
    except Exception as e:
        return {"exists": True, "parse_error": str(e)}


def format_checkpoint_status(checkpoints: dict) -> str:
    """Format checkpoint status for display."""
    lines = []
    checkpoint_order = ["corpus-prep", "hll-encode", "validate", "review"]

    for checkpoint in checkpoint_order:
        data = checkpoints.get(checkpoint, {})
        status = data.get("status", "not_started")

        if status == "approved":
            icon = "✅"
        elif status == "pending_review":
            icon = "⏳"
        else:
            icon = "◻️"

        lines.append(f"  {icon} {checkpoint}: {status}")

    return "\n".join(lines)


def main():
    """Main hook execution."""
    session = load_session_state()

    output = {
        "continue": True,  # Always continue - this is informational
        "message": "",
    }

    messages = []

    if session is None:
        # No active session
        messages.append(
            "📋 **Mistaber Encoding Plugin Active**\n"
            "No active encoding session found.\n"
            'To start encoding: "Prepare corpus for YD {siman}:{seif}"'
        )
    elif "parse_error" in session:
        messages.append(
            f"⚠️ **Session State Warning**\n"
            f"Could not load session state: {session['parse_error']}"
        )
    else:
        # Active session found
        current_phase = session.get("current_phase", "unknown")
        target_seif = session.get("target_seif", "unknown")
        checkpoints = session.get("checkpoints", {})

        messages.append(
            f"📋 **Resuming Encoding Session**\n"
            f"Target: {target_seif}\n"
            f"Current Phase: {current_phase}\n\n"
            f"**Checkpoint Status:**\n"
            f"{format_checkpoint_status(checkpoints)}"
        )

        # Check for pending review
        for checkpoint, data in checkpoints.items():
            if data.get("status") == "pending_review":
                messages.append(
                    f"\n⏳ **Action Required:** {checkpoint} checkpoint awaiting review"
                )
                break

    # Add workflow rules reminder
    messages.append(
        "\n**Workflow Rules:**\n"
        "• Cannot write .lp files until corpus-prep approved\n"
        "• Cannot commit until review approved\n"
        "• All rules require @makor attribution"
    )

    output["message"] = "\n".join(messages)

    # Output as JSON for hook system
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
