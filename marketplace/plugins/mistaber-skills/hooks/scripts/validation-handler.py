#!/usr/bin/env python3
"""
Validation Result Handler Hook

Event: PostToolUse (Bash pytest/compile)
Purpose: Parse test results, update session state via the dashboard API.

This hook:
1. Detects pytest or compile output
2. Parses pass/fail counts
3. Updates the validate checkpoint via mistaber_client
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

try:
    import mistaber_client
except ImportError:
    mistaber_client = None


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
        # Determine status based on results
        if pytest_results["failed"] > 0 or pytest_results["errors"] > 0:
            status = "tests_failed"
            output["message"] = (
                f"Tests Failed\n"
                f"   Passed: {pytest_results['passed']}\n"
                f"   Failed: {pytest_results['failed']}\n"
                f"   Errors: {pytest_results['errors']}"
            )
        else:
            status = "tests_passed"
            output["message"] = (
                f"Tests Passed\n"
                f"   Passed: {pytest_results['passed']}\n"
                f"   Skipped: {pytest_results['skipped']}"
            )

        # Update checkpoint via API
        if mistaber_client is not None:
            try:
                mistaber_client.update_checkpoint(
                    "validate",
                    test_results=pytest_results,
                    status=status,
                )
            except Exception:
                pass  # Output the message without updating state

        print(json.dumps(output))
        return 0

    # Try to parse as compile output
    compile_results = parse_compile_output(tool_output)
    if compile_results:
        if compile_results.get("success"):
            output["message"] = "Compilation successful (SAT)"
        else:
            error_type = compile_results.get("error_type", "unknown")
            output["message"] = f"Compilation failed: {error_type}"

        # Update checkpoint via API
        if mistaber_client is not None:
            try:
                update_kwargs = {"compile_results": compile_results}
                if not compile_results.get("success"):
                    update_kwargs["status"] = "compile_failed"
                mistaber_client.update_checkpoint("validate", **update_kwargs)
            except Exception:
                pass  # Output the message without updating state

    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
