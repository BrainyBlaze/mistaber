"""M14 stale-status freeze gate (skeleton).

This test enforces that no stale claim-status language remains in
user-facing prose after the M14 audit freeze. It scans configured
files for forbidden patterns (e.g., "blocked-by-bridge", "deferred",
"future work", "TBD") and fails if any unallowlisted occurrence is
found.

## Current state (M13 closeout, pre-M14)

The harness is in place but **no scan paths are active**. M14 phase
work activates `SCAN_TARGETS` one path family at a time, populating
`stale_status_allowlist.yaml` for legitimate historical mentions as
they surface (e.g., refuted-row repair_notes that document WHY a row
was retired).

Until activation, the test asserts only that:
- the test infrastructure imports + runs
- the allowlist file is parseable
- the (empty) `SCAN_TARGETS` config is consistent

This is the M14 brainstorming-Q7 adoption sequence step 1
("build the gate empty — verify the test infrastructure works").

## Forbidden patterns (regex, case-insensitive — activated post-M14)

Reserved for activation in M14 Phase work. Listed here as documentation
only; not enforced until `SCAN_TARGETS` is populated.

- `\\bblocked-by-bridge\\b`
- `\\bfuture work\\b`
- `\\bM1[1-9] will\\b`  (and analogues like "milestone 11 will")
- `\\bTBD\\b`
- `\\b\\?\\?\\?\\b`
- `\\b(planned|pending) (milestone|phase)\\b`
- "deferred" with context filter (avoid false positives on e.g.
  "deferred lookup", "deferred initialization")

## Out-of-scope paths (never scanned)

- `docs/superpowers/**` (gitignored audit trail; historical narratives
  expected here)
- `.codex/`, `.mistaber-artifacts/`, `lean/audit/` (generated outputs)
- Anything ignored by `.gitignore`
- Lock files, snapshots, build artifacts

See M13 evidence doc M14 residuals section + brainstorming Q7 for the
full activation plan.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[3]
ALLOWLIST_PATH = REPO_ROOT / "tools" / "lean_audit" / "stale_status_allowlist.yaml"


@dataclass(frozen=True)
class ScanTarget:
    """One scan-path family for the freeze gate.

    `glob`: repo-relative glob (e.g., "paper/**/*.tex").
    `comments_only`: if True, only inspect comment lines for the
        configured language (e.g., "# ..." for Python, "% ..." for
        ASP/LP, "-- ..." for Lean). Code identifiers do not trip the
        gate. If False, scan the entire file.
    """

    glob: str
    comments_only: bool


# Activated path-family-by-path-family during M14 phase work. Empty
# until M14 Phase activation. See module docstring for activation plan.
SCAN_TARGETS: list[ScanTarget] = []


def _load_allowlist() -> list[dict]:
    """Read the allowlist file. Empty list if file is empty or has no entries."""
    if not ALLOWLIST_PATH.exists():
        return []
    raw = ALLOWLIST_PATH.read_text()
    parsed = yaml.safe_load(raw) or {}
    return parsed.get("entries") or []


def test_allowlist_file_parses() -> None:
    """The allowlist file must be valid YAML and have an `entries` list
    (possibly empty). This is the minimum infrastructure invariant."""
    assert ALLOWLIST_PATH.exists(), (
        f"allowlist file missing at {ALLOWLIST_PATH}; M14 freeze gate cannot run"
    )
    raw = ALLOWLIST_PATH.read_text()
    parsed = yaml.safe_load(raw)
    # Empty file or file with no `entries:` key both parse to None or {};
    # both are acceptable as "no entries yet".
    if parsed is None:
        return
    assert isinstance(parsed, dict), (
        f"allowlist must parse to a dict, got {type(parsed).__name__}"
    )
    entries = parsed.get("entries")
    if entries is None:
        return
    assert isinstance(entries, list), (
        f"allowlist `entries` must be a list, got {type(entries).__name__}"
    )
    for i, entry in enumerate(entries):
        assert isinstance(entry, dict), f"entry {i}: must be a dict"
        for key in ("file", "line", "pattern", "reason"):
            assert key in entry, f"entry {i}: missing required key {key!r}"


def test_scan_targets_config_consistent() -> None:
    """`SCAN_TARGETS` must be a list of `ScanTarget`. Empty is acceptable
    pre-M14-activation; non-empty entries must have valid globs."""
    assert isinstance(SCAN_TARGETS, list)
    for target in SCAN_TARGETS:
        assert isinstance(target, ScanTarget)
        assert target.glob, "ScanTarget.glob must be non-empty"
        assert isinstance(target.comments_only, bool)


def test_freeze_gate_inactive_pre_m14() -> None:
    """Pre-M14: SCAN_TARGETS is empty. Post-M14: this test is removed
    or replaced with the active-scan assertion. The presence of this
    test is the explicit marker that the gate is in skeleton state."""
    assert SCAN_TARGETS == [], (
        "SCAN_TARGETS is non-empty: the freeze gate is now active. "
        "Remove or rewrite this test once activation is complete."
    )
    # Allowlist is parseable but loading it should also succeed at
    # runtime (used by the active-scan path post-activation).
    entries = _load_allowlist()
    assert isinstance(entries, list)
