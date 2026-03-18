#!/usr/bin/env python3
"""
Checkpoint Enforcement Hook

Event: Stop
Purpose: Enforce Definition of Done before session ends.

This hook:
1. Queries the dashboard API for session state
2. BLOCKS if critical DoD items are incomplete:
   - Validate phase: missing test files
   - Any phase: 0 notes logged (agent skipped dashboard updates)
   - Corpus-prep: 0 source chain entries (no Sefaria fetches logged)
   - Commit phase: artifacts in .mistaber-artifacts/ but not archived to worktree
   - Commit phase: corpus-manifest.yaml not updated with current siman entry
3. Warns (does not block) for non-critical items
"""

import json
import os
import re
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


def get_notes_count(session: dict) -> int:
    """Get total notes logged for the session."""
    notes = session.get("notes", [])
    if isinstance(notes, list):
        return len(notes)
    return 0


def get_source_chain_count(session: dict) -> int:
    """Get total source chain entries."""
    chain = session.get("source_chain", [])
    if isinstance(chain, list):
        return len(chain)
    return 0


def get_checkpoint_status(session: dict, phase: str) -> str:
    """Get the status of a specific checkpoint."""
    checkpoints = session.get("checkpoints", {})
    cp = checkpoints.get(phase, {})
    return cp.get("status", "not_started")


def main():
    """Main hook execution."""
    output = {
        "continue": True,
        "message": "",
    }

    session = load_session_state()

    if session is None:
        if mistaber_client is not None:
            output["message"] = (
                "Warning: Could not reach Mistaber dashboard API.\n"
                "Session state may not be up to date."
            )
            print(json.dumps(output))
            return 0

        print(json.dumps(output))
        return 0

    blockers = []
    warnings = []

    current_phase = get_in_progress_phase(session)

    # ── BLOCKING CHECKS ──────────────────────────────────────────────

    # 1. Validate phase: missing test files
    if current_phase == "validate":
        cp_status = get_checkpoint_status(session, "validate")
        if cp_status == "in_progress":
            artifacts_dir = Path(".mistaber-artifacts")
            tests_dir = artifacts_dir / "tests"
            has_lp = any(tests_dir.glob("*.lp")) if tests_dir.exists() else False
            has_py = any(tests_dir.glob("test_*.py")) if tests_dir.exists() else False
            if not has_lp or not has_py:
                missing = []
                if not has_lp:
                    missing.append(".lp scenario file")
                if not has_py:
                    missing.append("test_*.py pytest file")
                blockers.append(
                    f"MISSING TEST FILES: {', '.join(missing)}\n"
                    "   Create test files in .mistaber-artifacts/tests/ before stopping.\n"
                    "   This is a MANDATORY Definition of Done requirement."
                )

    # 2. In-progress phase with 0 notes = agent skipped dashboard updates
    if current_phase and current_phase not in ["complete", "not_started"]:
        cp_status = get_checkpoint_status(session, current_phase.replace("_", "-"))
        if cp_status == "in_progress":
            notes_count = get_notes_count(session)
            if notes_count == 0:
                blockers.append(
                    f"NO NOTES LOGGED for phase '{current_phase}'\n"
                    "   You must call mistaber_client.add_note() at each milestone.\n"
                    "   Log at least one note before stopping."
                )

    # 3. Corpus-prep with 0 source chain entries
    if current_phase == "corpus_prep":
        cp_status = get_checkpoint_status(session, "corpus-prep")
        if cp_status == "in_progress":
            chain_count = get_source_chain_count(session)
            if chain_count == 0:
                blockers.append(
                    "NO SOURCE FETCHES LOGGED during corpus-prep\n"
                    "   All Sefaria fetches must be logged via log_source_fetch().\n"
                    "   Fetch and log at least one source before stopping."
                )

    # 4. Commit phase: artifacts exist locally but not archived to worktree
    if current_phase == "commit":
        cp_status = get_checkpoint_status(session, "commit")
        if cp_status == "in_progress":
            artifacts_dir = Path(".mistaber-artifacts")
            worktree = os.environ.get("WORKTREE_PATH", "")
            if artifacts_dir.exists() and worktree:
                local_artifacts = list(artifacts_dir.glob("*"))
                corpus_dir = Path(worktree) / "mistaber" / "corpus"
                # Check if any artifacts were copied to the corpus archive
                has_archived = corpus_dir.exists() and any(corpus_dir.rglob("*"))
                if local_artifacts and not has_archived:
                    blockers.append(
                        f"UNARCHIVED ARTIFACTS: {len(local_artifacts)} files in .mistaber-artifacts/\n"
                        f"   Must copy to: $WORKTREE/mistaber/corpus/yoreh_deah/siman_XX/seif_Y/\n"
                        f"   Your worktree: {worktree}\n"
                        "   Archive all artifacts before stopping."
                    )

    # 5. Commit phase: corpus-manifest.yaml not updated with current siman
    if current_phase == "commit":
        cp_status = get_checkpoint_status(session, "commit")
        if cp_status == "in_progress":
            worktree = os.environ.get("WORKTREE_PATH", "")
            manifest_path = (
                Path(worktree) / "mistaber" / "corpus" / "corpus-manifest.yaml"
                if worktree
                else Path("mistaber/corpus/corpus-manifest.yaml")
            )
            if manifest_path.exists():
                try:
                    import yaml

                    manifest = yaml.safe_load(manifest_path.read_text()) or {}
                    target = session.get("target_seif", "")
                    match = re.match(r"YD:?(\d+)", target)
                    if match:
                        siman_key = f"yd_{match.group(1)}"
                        encoded = manifest.get("encoded_seifim", {})
                        if siman_key not in encoded:
                            blockers.append(
                                f"CORPUS MANIFEST NOT UPDATED: No entry for {siman_key}\n"
                                "   Must update mistaber/corpus/corpus-manifest.yaml before stopping.\n"
                                "   The Coverage View dashboard depends on this file."
                            )
                except ImportError:
                    pass  # yaml not available, skip check

    # ── WARNING CHECKS (non-blocking) ────────────────────────────────

    # Pending review checkpoints
    pending = get_pending_checkpoints(session)
    if pending:
        warnings.append(
            f"Pending Checkpoints: {', '.join(pending)}\n"
            "   These require human review before proceeding."
        )

    # In-progress work
    if current_phase and current_phase not in ["complete", "not_started"]:
        target = session.get("target_seif", "unknown")
        warnings.append(
            f"In-Progress Work: {target} ({current_phase})\n"
            f"   Session state saved - resume with 'Resume encoding {target}'"
        )

    # Artifacts reminder
    artifacts_dir = Path(".mistaber-artifacts")
    if artifacts_dir.exists():
        artifact_count = len(list(artifacts_dir.glob("*")))
        if artifact_count > 0:
            warnings.append(
                f"Artifacts: {artifact_count} files in .mistaber-artifacts/\n"
                "   Review these before next session."
            )

    # ── BUILD OUTPUT ─────────────────────────────────────────────────

    messages = []

    if blockers:
        output["continue"] = False
        messages.append(
            "BLOCKED: Definition of Done Incomplete\n"
            "=========================================\n"
            "The following issues MUST be resolved before stopping:\n"
        )
        for i, blocker in enumerate(blockers, 1):
            messages.append(f"  {i}. {blocker}")
        messages.append("\nResolve these issues, then try stopping again.")

    if warnings:
        if blockers:
            messages.append("\n--- Additional Warnings ---\n")
        else:
            messages.append(
                "===================================\n"
                "Mistaber Session Summary\n"
                "===================================\n"
            )
        for warning in warnings:
            messages.append(f"  {warning}")
        messages.append("\n===================================")

    if messages:
        output["message"] = "\n".join(messages)

    print(json.dumps(output))
    return 2 if blockers else 0


if __name__ == "__main__":
    sys.exit(main())
