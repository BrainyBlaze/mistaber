#!/usr/bin/env python3
"""
Worktree Environment Initialization Hook

Event: SessionStart
Purpose: Validate worktree environment and inject phase context.

This hook runs at the start of every Claude Code session and:
1. Validates WORKTREE_PATH is set and the directory structure is correct
2. Creates .mistaber-artifacts/tests/ if missing
3. Queries the dashboard API for session state
4. Injects comprehensive phase context as additionalContext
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
            if isinstance(state["checkpoints"], list):
                state["checkpoints"] = {cp["phase"]: cp for cp in state["checkpoints"]}
        return state
    except Exception:
        return None


def validate_worktree(worktree: str) -> list[str]:
    """Validate the worktree directory structure. Returns list of issues."""
    issues = []
    wt = Path(worktree)

    if not wt.exists():
        issues.append(f"WORKTREE_PATH does not exist: {worktree}")
        return issues

    # Check required subdirectories
    ontology_dir = wt / "mistaber" / "ontology"
    if not ontology_dir.exists():
        issues.append(f"Missing ontology directory: {ontology_dir}")

    corpus_dir = wt / "mistaber" / "corpus"
    if not corpus_dir.exists():
        issues.append(f"Missing corpus directory: {corpus_dir}")

    # Detached HEAD detection. After a container restart, restored
    # worktrees can land in detached HEAD (issue #11). `git push`
    # silently fails or pushes to the wrong ref in that state.
    # Surface a visible warning so the agent sees it at session start
    # rather than hours later during the commit phase.
    import subprocess  # local import to keep top-level imports unchanged

    try:
        result = subprocess.run(
            ["git", "symbolic-ref", "--quiet", "HEAD"],
            cwd=str(wt),
            capture_output=True,
            text=True,
            timeout=5,
        )
        # Exit code 1 (with empty output) means detached HEAD.
        if result.returncode != 0:
            issues.append(
                f"Worktree is in detached HEAD state: {worktree}\n"
                f"  Fix: cd {worktree} && git checkout -b <session-branch-name>\n"
                f"  See: https://github.com/BrainyBlaze/mistaber/issues/11"
            )
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        # Best-effort check — don't block session init if git is
        # unavailable or the call hangs.
        pass

    return issues


def ensure_artifacts_dir(worktree: str) -> None:
    """Create .mistaber-artifacts/tests/ if missing."""
    wt = Path(worktree) if worktree else Path(".")
    artifacts_tests = wt / ".mistaber-artifacts" / "tests"
    artifacts_tests.mkdir(parents=True, exist_ok=True)


def format_checkpoint_status(checkpoints: dict) -> str:
    """Format checkpoint status for display."""
    lines = []
    checkpoint_order = ["corpus-prep", "hll-encode", "validate", "review"]

    for checkpoint in checkpoint_order:
        data = checkpoints.get(checkpoint, {})
        status = data.get("status", "not_started")

        if status == "approved":
            icon = "[OK]"
        elif status == "pending_review":
            icon = "[PENDING]"
        elif status == "in_progress":
            icon = "[ACTIVE]"
        else:
            icon = "[  ]"

        lines.append(f"  {icon} {checkpoint}: {status}")

    return "\n".join(lines)


def get_phase_guidance(phase: str) -> str:
    """Get phase-specific guidance text."""
    guidance = {
        "corpus_prep": (
            "CORPUS-PREP PHASE: Fetch Sefaria sources, build corpus-sources.yaml.\n"
            "- Use MCP Sefaria tools for text retrieval\n"
            "- Log every fetch via mistaber_client.log_source_fetch()\n"
            "- Ask the user questions via AskUserQuestion tool (not YAML files)\n"
            "- All artifacts go in .mistaber-artifacts/"
        ),
        "hll_encode": (
            "HLL-ENCODE PHASE: Write .lp rules encoding the halakhic logic.\n"
            "- Use predicates from the vocabulary registry\n"
            "- Every rule needs @makor attribution\n"
            "- Write .lp files to $WORKTREE/mistaber/ontology/\n"
            "- Use mistaber CLI to validate: mistaber analyze <file>"
        ),
        "validate": (
            "VALIDATE PHASE: Test the encoding with queries and unit tests.\n"
            "- Use `mistaber query` and `mistaber analyze` (NOT raw clingo)\n"
            "- Create .lp scenario files in .mistaber-artifacts/tests/\n"
            "- Create test_*.py pytest files in .mistaber-artifacts/tests/\n"
            "- MANDATORY: at least one .lp and one test_*.py before checkpoint"
        ),
        "review": (
            "REVIEW PHASE: Present encoding for human review.\n"
            "- Use AskUserQuestion for each review checklist item\n"
            "- Generate review-package.md in .mistaber-artifacts/\n"
            "- Wait for human approval before proceeding"
        ),
        "commit": (
            "COMMIT PHASE: Archive artifacts, commit, push, and create PR.\n"
            "- Copy from .mistaber-artifacts/ to $WORKTREE/mistaber/corpus/\n"
            "- Do NOT copy to the main repo — stay in your worktree\n"
            "- Git add, commit, push to remote, and create PR\n"
            "- Use `gh pr create` for pull request creation"
        ),
    }
    return guidance.get(phase, "")


def main():
    """Main hook execution."""
    output = {
        "continue": True,
        "message": "",
    }

    worktree = os.environ.get("WORKTREE_PATH", "")
    messages = []

    # ── WORKTREE VALIDATION ─────────────────────────────────────────

    if worktree:
        issues = validate_worktree(worktree)
        if issues:
            messages.append(
                "WORKTREE VALIDATION WARNINGS:\n" + "\n".join(f"  - {issue}" for issue in issues)
            )

        # Create artifacts directory
        ensure_artifacts_dir(worktree)
    else:
        messages.append(
            "NOTE: WORKTREE_PATH not set. Running outside a session worktree.\n"
            "Path validation hooks will operate in permissive mode."
        )

    # ── SESSION STATE ───────────────────────────────────────────────

    session = load_session_state()

    if session is None:
        messages.append(
            "Mistaber Encoding Plugin Active\n"
            "No active encoding session found.\n"
            'To start encoding: "Prepare corpus for YD {siman}:{seif}"'
        )
    else:
        current_phase = session.get("current_phase", "unknown")
        target_seif = session.get("target_seif", "unknown")
        checkpoints = session.get("checkpoints", {})
        notes_count = len(session.get("notes", []))
        chain_count = len(session.get("source_chain", []))

        messages.append(
            f"Resuming Encoding Session\n"
            f"Target: {target_seif}\n"
            f"Current Phase: {current_phase}\n"
            f"Notes logged: {notes_count} | Source fetches: {chain_count}\n\n"
            f"Checkpoint Status:\n"
            f"{format_checkpoint_status(checkpoints)}"
        )

        # Check for pending review
        for checkpoint, data in checkpoints.items():
            if data.get("status") == "pending_review":
                messages.append(f"\nAction Required: {checkpoint} checkpoint awaiting human review")
                break

        # Phase-specific guidance
        guidance = get_phase_guidance(current_phase)
        if guidance:
            messages.append(f"\n{guidance}")

        # Worktree reminder
        if worktree:
            messages.append(
                f"\nWorktree: {worktree}\nAll file writes MUST stay within this worktree."
            )

    # ── WORKFLOW RULES ──────────────────────────────────────────────

    messages.append(
        "\nWorkflow Rules:\n"
        "- Cannot write .lp files until corpus-prep approved\n"
        "- Cannot commit until review approved\n"
        "- All rules require @makor attribution\n"
        "- Use mistaber CLI / MistaberEngine API (NOT raw clingo)\n"
        "- Use mistaber_client for dashboard updates (NOT raw HTTP)\n"
        "- Copy artifacts to $WORKTREE/mistaber/corpus/ (NOT main repo)\n"
        "- Push session branch to remote after commit (backup)"
    )

    output["message"] = "\n".join(messages)

    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
