#!/usr/bin/env python3
"""
Command Sandbox Hook

Event: PreToolUse (Bash)
Purpose: Block destructive and risky shell commands before they execute.

This hook:
1. Parses the bash command from tool input
2. Checks against blocked patterns (rm -rf, chmod 777, piped curl, etc.)
3. Allows safe overrides (localhost curl, normal git push)
4. BLOCKS if a dangerous pattern is matched
"""

import json
import re
import sys


def parse_bash_command(tool_input: str) -> str:
    """Extract bash command from tool input."""
    try:
        data = json.loads(tool_input)
        return data.get("command", "")
    except json.JSONDecodeError:
        return tool_input


def is_localhost_request(command: str) -> bool:
    """Check if a curl/wget command targets localhost only."""
    return bool(re.search(r"(curl|wget)\s+[^|]*\b(localhost|127\.0\.0\.1)\b", command))


def is_piped_to_shell(command: str) -> bool:
    """Check if a command pipes output to a shell interpreter."""
    return bool(re.search(r"\|\s*(sh|bash|python3?)\b", command))


def check_broad_rm(command: str) -> str | None:
    """Check for overly broad rm -rf commands.

    Blocks:
    - rm -rf / or ~ or . (catastrophic)
    - rm -rf on absolute paths with 3 or fewer components (e.g. /usr, /home/dev)

    Allows:
    - rm -rf .mistaber-artifacts/ (relative, targeted cleanup)
    - rm -rf /some/project/path/build (deep absolute path, ≥4 components)
    """
    match = re.search(
        r"\brm\s+(-[a-zA-Z]*f[a-zA-Z]*\s+-[a-zA-Z]*r[a-zA-Z]*|-[a-zA-Z]*r[a-zA-Z]*\s+-[a-zA-Z]*f[a-zA-Z]*|-[a-zA-Z]*rf[a-zA-Z]*|-[a-zA-Z]*fr[a-zA-Z]*)\s+(\S+)",
        command,
    )
    if not match:
        return None

    target = match.group(2)

    # Always block root, home, and cwd nukes
    if target in ("/", "~", "."):
        return f"BLOCKED: Catastrophic deletion — 'rm -rf {target}' would destroy critical data"

    # For absolute paths, block if 3 or fewer components (e.g. /usr, /home/dev)
    if target.startswith("/") or target.startswith("~"):
        parts = [p for p in target.rstrip("/").split("/") if p]
        if len(parts) <= 3:
            return f"BLOCKED: Overly broad deletion — 'rm -rf {target}' has too few path components"

    return None


# Each tuple: (compiled regex, reason string)
BLOCKED_PATTERNS = [
    # Permission changes
    (
        re.compile(r"\bchmod\s+(-R\s+)?777\b"),
        "BLOCKED: chmod 777 is overly permissive — use specific permissions",
    ),
    # Remote code execution (curl/wget piped to shell)
    (
        re.compile(r"\b(curl|wget)\b.*\|\s*(sh|bash|python3?)\b"),
        "BLOCKED: Piping downloaded content to a shell interpreter is unsafe",
    ),
    # Destructive git
    (
        re.compile(r"\bgit\s+push\s+[^|]*(-f|--force)\b"),
        "BLOCKED: Force push can destroy remote history — use --force-with-lease or push normally",
    ),
    (
        re.compile(r"\bgit\s+reset\s+--hard\b"),
        "BLOCKED: git reset --hard discards all uncommitted changes",
    ),
    (
        re.compile(r"\bgit\s+clean\s+-f"),
        "BLOCKED: git clean -f permanently deletes untracked files",
    ),
    (
        re.compile(r"\bgit\s+checkout\s+\.\s*$"),
        "BLOCKED: git checkout . discards all unstaged changes",
    ),
    (
        re.compile(r"\bgit\s+restore\s+\.\s*$"),
        "BLOCKED: git restore . discards all unstaged changes",
    ),
    # Process/system
    (
        re.compile(r"\bkill\s+-9\b"),
        "BLOCKED: kill -9 does not allow graceful shutdown — use SIGTERM first",
    ),
    (re.compile(r"\bpkill\b"), "BLOCKED: pkill can terminate unrelated processes"),
    (re.compile(r"\bsudo\b"), "BLOCKED: sudo escalation is not permitted in sandbox"),
    (
        re.compile(r"\bdocker\b"),
        "BLOCKED: Docker commands are not permitted (container escape vector)",
    ),
    (
        re.compile(r"\b(apt|yum|dnf)\s+(install|remove|update|upgrade)\b"),
        "BLOCKED: System package management is not permitted in sandbox",
    ),
    # Network tools
    (re.compile(r"\b(nc|ncat|socat|netcat)\b"), "BLOCKED: Raw network tools are not permitted"),
    (re.compile(r"\bssh\b"), "BLOCKED: SSH to external hosts is not permitted"),
]


def check_command(command: str) -> dict:
    """Check a command against all blocked patterns.

    Returns the hook output dict with 'continue' and 'message' fields.
    """
    # --- Allowed overrides ---
    # Localhost curl/wget is fine (unless piped to shell)
    if is_localhost_request(command) and not is_piped_to_shell(command):
        # Skip the curl/wget and network patterns but still check others
        # We only skip the remote-code-execution pattern here
        pass

    # --- Check broad rm -rf ---
    rm_reason = check_broad_rm(command)
    if rm_reason:
        return {"continue": False, "message": rm_reason}

    # --- Check all blocked patterns ---
    for pattern, reason in BLOCKED_PATTERNS:
        if pattern.search(command):
            # Allow localhost curl/wget that is NOT piped to shell
            if "curl" in reason or "wget" in reason or "Piping" in reason:
                if is_localhost_request(command) and not is_piped_to_shell(command):
                    continue
            # Allow normal git push (no --force/-f)
            if "Force push" in reason:
                # The pattern itself checks for -f/--force, so this only fires
                # when force is present. Normal push never matches.
                pass
            return {"continue": False, "message": reason}

    return {"continue": True, "message": ""}


def main():
    """Main hook execution."""
    tool_input = sys.argv[1] if len(sys.argv) > 1 else "{}"

    command = parse_bash_command(tool_input)

    if not command:
        print(json.dumps({"continue": True, "message": ""}))
        return 0

    output = check_command(command)
    print(json.dumps(output))
    return 0 if output["continue"] else 2


if __name__ == "__main__":
    sys.exit(main())
