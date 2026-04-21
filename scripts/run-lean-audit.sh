#!/usr/bin/env bash
#
# End-to-end Lean audit runner.
#
# 1. Extract a fresh deterministic snapshot.
# 2. Build the Lean library + audit binary.
# 3. Run the Lean audit binary (emits lean/audit/lean_summary.json).
# 4. Generate the human + machine reports (strict mode fails on drift).
#
# All paths are relative to the repo root. Exits nonzero on any failure.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

echo "== (1/4) extracting normalized snapshot =="
python3 tools/lean_audit/extract_snapshot.py --verify-deterministic

echo "== (2/4) building Lean library =="
(cd lean && lake build)

echo "== (3/4) running Lean audit binary =="
(cd lean && lake exe MistaberAudit)

echo "== (4/4) generating audit reports =="
python3 tools/lean_audit/generate_report.py --strict

echo
echo "OK — audit run complete"
echo "  lean/snapshot/snapshot.json"
echo "  lean/audit/lean_summary.json"
echo "  lean/audit/report.{json,md}"
