#!/usr/bin/env python3
"""
Validation Result Handler Hook

Event: PostToolUse (Bash pytest/compile)
Purpose: Parse test results, update session state.

This hook:
1. Detects pytest or compile output
2. Parses pass/fail counts
3. Updates session checkpoint status
"""

import json
import re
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
    """Save session state."""
    if yaml is None:
        return

    session_path = Path(".mistaber-session.yaml")

    try:
        with open(session_path, "w") as f:
            yaml.dump(session, f, default_flow_style=False, allow_unicode=True)
    except Exception:
        pass


def parse_pytest_output(output: str) -> dict | None:
    """Parse pytest output for pass/fail counts."""
    # Match patterns like "10 passed", "5 failed", "2 skipped"
    passed_match = re.search(r"(\d+)\s+passed", output)
    failed_match = re.search(r"(\d+)\s+failed", output)
    skipped_match = re.search(r"(\d+)\s+skipped", output)
    error_match = re.search(r"(\d+)\s+error", output)

    # Only process if this looks like pytest output
    if not any([passed_match, failed_match]):
        return None

    return {
        "passed": int(passed_match.group(1)) if passed_match else 0,
        "failed": int(failed_match.group(1)) if failed_match else 0,
        "skipped": int(skipped_match.group(1)) if skipped_match else 0,
        "errors": int(error_match.group(1)) if error_match else 0,
    }


def parse_compile_output(output: str) -> dict | None:
    """Parse compile output for success/failure."""
    # Check for common compilation success/failure indicators
    if "error" in output.lower() and "syntax" in output.lower():
        return {"success": False, "error_type": "syntax"}

    if "UNSAT" in output or "UNSATISFIABLE" in output:
        return {"success": False, "error_type": "unsat"}

    if "grounding" in output.lower() and "error" in output.lower():
        return {"success": False, "error_type": "grounding"}

    # Check for success indicators
    if "SAT" in output or "SATISFIABLE" in output:
        return {"success": True, "status": "sat"}

    if "Models" in output and re.search(r"Models\s*:\s*[1-9]", output):
        return {"success": True, "status": "sat"}

    return None


def is_validation_command(output: str) -> bool:
    """Check if output is from a validation-related command."""
    indicators = [
        "pytest",
        "passed",
        "failed",
        "PASSED",
        "FAILED",
        "clingo",
        "grounding",
        "UNSAT",
        "SAT",
        "compile",
        "syntax error",
    ]
    return any(ind in output for ind in indicators)


def main():
    """Main hook execution."""
    tool_output = sys.argv[1] if len(sys.argv) > 1 else ""

    output = {
        "continue": True,  # Never block - post-processing only
        "message": "",
    }

    # Check if this is validation-related output
    if not is_validation_command(tool_output):
        print(json.dumps(output))
        return 0

    # Try to parse as pytest
    pytest_results = parse_pytest_output(tool_output)
    if pytest_results:
        session = load_session_state()

        if session:
            # Update validation checkpoint
            if "checkpoints" not in session:
                session["checkpoints"] = {}

            if "validate" not in session["checkpoints"]:
                session["checkpoints"]["validate"] = {}

            validate_cp = session["checkpoints"]["validate"]
            validate_cp["last_test_run"] = datetime.now().isoformat()
            validate_cp["test_results"] = pytest_results

            # Determine status based on results
            if pytest_results["failed"] > 0 or pytest_results["errors"] > 0:
                validate_cp["status"] = "tests_failed"
                output["message"] = (
                    f"❌ **Tests Failed**\n"
                    f"   Passed: {pytest_results['passed']}\n"
                    f"   Failed: {pytest_results['failed']}\n"
                    f"   Errors: {pytest_results['errors']}"
                )
            else:
                validate_cp["status"] = "tests_passed"
                output["message"] = (
                    f"✅ **Tests Passed**\n"
                    f"   Passed: {pytest_results['passed']}\n"
                    f"   Skipped: {pytest_results['skipped']}"
                )

            save_session_state(session)
        else:
            output["message"] = (
                f"📊 Test Results: {pytest_results['passed']} passed, "
                f"{pytest_results['failed']} failed"
            )

        print(json.dumps(output))
        return 0

    # Try to parse as compile output
    compile_results = parse_compile_output(tool_output)
    if compile_results:
        session = load_session_state()

        if session:
            if "checkpoints" not in session:
                session["checkpoints"] = {}

            if "validate" not in session["checkpoints"]:
                session["checkpoints"]["validate"] = {}

            validate_cp = session["checkpoints"]["validate"]
            validate_cp["last_compile"] = datetime.now().isoformat()
            validate_cp["compile_results"] = compile_results

            if compile_results.get("success"):
                output["message"] = "✅ Compilation successful (SAT)"
            else:
                error_type = compile_results.get("error_type", "unknown")
                output["message"] = f"❌ Compilation failed: {error_type}"
                validate_cp["status"] = "compile_failed"

            save_session_state(session)
        else:
            if compile_results.get("success"):
                output["message"] = "✅ Compilation successful"
            else:
                output["message"] = "❌ Compilation failed"

    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
