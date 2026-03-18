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


# Minimum notes required per phase (from CLAUDE.md Dashboard State Calls table)
PHASE_MIN_NOTES = {
    "corpus-prep": 5,
    "hll-encode": 5,
    "validate": 4,
    "review": 5,
    "commit": 4,
}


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

    # 1. Validate phase: test files must have real content
    if current_phase == "validate":
        cp_status = get_checkpoint_status(session, "validate")
        if cp_status == "in_progress":
            artifacts_dir = Path(".mistaber-artifacts")
            tests_dir = artifacts_dir / "tests"

            # Check .hll scenario files exist and have substance
            hll_files = list(tests_dir.glob("*.hll")) if tests_dir.exists() else []
            lp_files = list(tests_dir.glob("*.lp")) if tests_dir.exists() else []
            scenario_files = hll_files + lp_files
            scenario_valid = False
            has_show = False
            for sf in scenario_files:
                content = sf.read_text()
                if "is_food(" in content or "mixture(" in content or "food_cat(" in content:
                    scenario_valid = True
                if "@show(" in content:
                    has_show = True

            # Check test_*.py files exist and have substance
            py_files = list(tests_dir.glob("test_*.py")) if tests_dir.exists() else []
            py_valid = False
            for py in py_files:
                content = py.read_text()
                if "def test_" in content and ("analyze(" in content or "engine" in content):
                    py_valid = True
                    break

            if not scenario_valid or not py_valid:
                missing = []
                if not scenario_valid:
                    if not scenario_files:
                        missing.append(".hll scenario file")
                    else:
                        missing.append(".hll file with scenario facts (is_food, mixture, food_cat)")
                if not py_valid:
                    if not py_files:
                        missing.append("test_*.py pytest file")
                    else:
                        missing.append("test_*.py with test functions using engine.analyze()")
                blockers.append(
                    f"INVALID TEST FILES: {', '.join(missing)}\n"
                    "   Test files must contain real scenario data and assertions.\n"
                    "   .hll files need: is_food(), mixture(), or food_cat() facts\n"
                    "   .py files need: def test_*() with engine.analyze() calls\n"
                    "   This is a MANDATORY Definition of Done requirement."
                )
            elif not has_show:
                blockers.append(
                    "MISSING @show DIRECTIVES in scenario files\n"
                    "   Scenario .hll files must include @show directives for xclingo traces.\n"
                    "   Add at minimum: @show(holds/2) and @show(asserts/2)\n"
                    "   This enables derivation trace output in the dashboard test runner."
                )

    # 2. In-progress phase with insufficient notes
    if current_phase and current_phase not in ["complete", "not_started"]:
        phase_key = current_phase.replace("_", "-")
        cp_status = get_checkpoint_status(session, phase_key)
        if cp_status in ("in_progress", "pending_review"):
            notes_count = get_notes_count(session)
            min_notes = PHASE_MIN_NOTES.get(phase_key, 1)
            if notes_count == 0:
                blockers.append(
                    f"NO NOTES LOGGED for phase '{current_phase}'\n"
                    "   You must call mistaber_client.add_note() at each milestone.\n"
                    f"   Minimum required: {min_notes} notes. Currently: 0."
                )
            elif notes_count < min_notes:
                warnings.append(
                    f"INSUFFICIENT NOTES for phase '{current_phase}': "
                    f"{notes_count}/{min_notes}\n"
                    f"   CLAUDE.md requires at least {min_notes} add_note() calls for this phase."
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
