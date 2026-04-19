#!/usr/bin/env bash
# Tests the auth-status regex in docker/entrypoint.sh against real-world
# output strings from `claude auth status --text` in various states.
#
# Why this test exists: the entrypoint's skip-if-valid block relies on a
# grep match of `claude auth status` output. A false-positive on the
# "Not logged in. ..." error message would silently skip re-auth and
# ship a broken container. A false-negative would cause every boot to
# redo setup-token (defeating the whole purpose of the change).
#
# Run: bash docker/tests/test_entrypoint_auth.sh

set -u

# The canonical regex used at docker/entrypoint.sh:42
REGEX='^Login method:'

PASS=0
FAIL=0

check() {
    local label="$1"
    local input="$2"
    local expected="$3"  # "match" or "nomatch"

    if echo "$input" | grep -qi "$REGEX"; then
        actual="match"
    else
        actual="nomatch"
    fi

    if [ "$actual" = "$expected" ]; then
        printf "  [PASS] %-60s\n" "$label"
        PASS=$((PASS + 1))
    else
        printf "  [FAIL] %-60s (expected %s, got %s)\n" "$label" "$expected" "$actual"
        printf "         input: %s\n" "$input"
        FAIL=$((FAIL + 1))
    fi
}

echo "== entrypoint auth-regex fixture tests =="
echo

# Authenticated states must match.
check "Claude Max subscription (happy path)" \
    "Login method: Claude Max account" "match"

check "Anthropic Console API key mode" \
    "Login method: Anthropic Console API key" "match"

check "Multi-line output with Login method first" \
    "$(printf 'Login method: Claude Max account\nOrganization: Example\nEmail: x@y.com')" \
    "match"

# Unauthenticated / error states must NOT match.
check "Not logged in (the bug we caught)" \
    "Not logged in. Run claude auth login to authenticate." "nomatch"

check "Token expired error" \
    "Token expired. Please re-authenticate." "nomatch"

check "Empty output (claude not installed)" \
    "" "nomatch"

check "Command not found fallback" \
    "bash: claude: command not found" "nomatch"

# Edge cases — must NOT match even if they contain 'login' substrings.
check "Text mentioning 'logged' in an error" \
    "Your session has been logged out. Please re-login." "nomatch"

check "Input containing 'Login method' but not at line start" \
    "See the 'Login method:' field in docs for setup." "nomatch"

echo
echo "results: $PASS passed, $FAIL failed"
exit $FAIL
