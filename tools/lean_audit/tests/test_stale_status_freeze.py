"""M14 stale-status freeze gate (active post-Phase 14C).

This test enforces that no stale claim-status language remains in
user-facing prose after the M14 audit freeze. It scans configured
files for forbidden patterns (e.g., "blocked-by-bridge", "deferred",
"future work", "TBD") and fails if any unallowlisted occurrence is
found.

## Activation status (M14 Phase 14C closeout)

`SCAN_TARGETS` is populated; `run_freeze_gate` walks the live repo,
applies the comment-only restriction per language, filters
contextual false-positives (mkdocs admonition `???`, "deferred to
X" / "deferred pending Y" / "if deferred" workflow vocabulary), and
suppresses occurrences that match an entry in
`stale_status_allowlist.yaml`. Each allowlist entry is gated against
silent drift: if the matched line is later edited and the pattern
disappears, the gate fails with a "stale allowlist entry" error.

## Forbidden patterns (regex, case-insensitive)

- `\\bblocked-by-bridge\\b`
- `\\bfuture work\\b`
- `\\bM1[1-9] will\\b`  (and `\\bmilestone 1[1-9] will\\b`)
- `\\bTBD\\b`
- `\\?\\?\\?`  (excluding mkdocs-material admonition lines that begin
  with `???`)
- `\\b(planned|pending) (milestone|phase)\\b`
- `\\bdeferred\\b` (with context filter — see
  `CONTEXTUAL_DEFERRED_EXCLUSIONS`)

## Out-of-scope paths (never scanned)

- `docs/superpowers/**` (gitignored audit trail)
- `.codex/`, `.mistaber-artifacts/`, `lean/audit/`, `lean/snapshot/`
  (generated outputs)
- Anything ignored by `.gitignore`
- Lock files, snapshots, build artifacts (`*.aux`, `*.pdf`, `*.log`,
  `*.toc`, `*.bbl`, `*.blg`, `*.fls`, `*.fdb_latexmk`,
  `*.synctex.gz`, `*.out`)

## Comment-only scanning

When a `ScanTarget` declares `comments_only=True`, the gate strips
the file to comment text only (preserving line numbers). For Python:
`#` line comments + triple-quoted docstrings. For Lean: `--` line
comments + `/- ... -/` block comments. For ASP / `.lp`: `%` comments.
For HLL / `.hll`: `%` comments + `@encoding_note(...)` directive
strings (which compile to `% Encoding note: ...` ASP comments).

See M14 spec §3.8 + plan §"Files and Responsibilities".
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pytest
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


# Active scan path families — populated M14 Phase 14C.5.
SCAN_TARGETS: list[ScanTarget] = [
    ScanTarget(glob="paper/**/*.tex", comments_only=False),
    ScanTarget(glob="paper/arxiv-metadata.txt", comments_only=False),
    ScanTarget(glob="docs/**/*.md", comments_only=False),
    ScanTarget(glob="README.md", comments_only=False),
    ScanTarget(glob="ROADMAP.md", comments_only=False),
    ScanTarget(glob="lean/README.md", comments_only=False),
    ScanTarget(glob="lean/claims/ledger.yaml", comments_only=False),
    ScanTarget(glob="lean/**/*.lean", comments_only=True),
    ScanTarget(glob="mistaber/**/*.py", comments_only=True),
    ScanTarget(glob="tools/**/*.py", comments_only=True),
    ScanTarget(glob="mistaber/**/*.lp", comments_only=True),
    ScanTarget(glob="mistaber/**/*.hll", comments_only=True),
]


# Always-excluded path prefixes (gitignored or generated).
EXCLUDED_PREFIXES: tuple[str, ...] = (
    "docs/superpowers/",
    ".codex/",
    ".mistaber-artifacts/",
    "lean/audit/",
    "lean/snapshot/",
    "lean/.lake/",
    "node_modules/",
    "__pycache__/",
)

# Always-excluded file suffixes (build artifacts).
EXCLUDED_SUFFIXES: tuple[str, ...] = (
    ".pyc",
    ".aux",
    ".log",
    ".toc",
    ".bbl",
    ".blg",
    ".fls",
    ".fdb_latexmk",
    ".synctex.gz",
    ".out",
    ".pdf",
)


# Forbidden patterns. Each entry is (compiled_regex, label) where
# `label` is a short human-readable identifier used in allowlist
# matching and error messages.
FORBIDDEN_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bblocked-by-bridge\b", re.IGNORECASE), "blocked-by-bridge"),
    (re.compile(r"\bfuture work\b", re.IGNORECASE), "future work"),
    (re.compile(r"\bM1[1-9] will\b", re.IGNORECASE), "M1X will"),
    (re.compile(r"\bmilestone 1[1-9] will\b", re.IGNORECASE), "milestone 1X will"),
    (re.compile(r"\bTBD\b", re.IGNORECASE), "TBD"),
    (re.compile(r"\?\?\?"), "???"),
    (
        re.compile(r"\b(planned|pending) (milestone|phase)\b", re.IGNORECASE),
        "planned/pending milestone/phase",
    ),
    (re.compile(r"\bdeferred\b", re.IGNORECASE), "deferred"),
]


# Context filters applied per-pattern. If the matched line contains
# one of these substrings, the violation is suppressed without an
# allowlist entry. Domain-vocabulary uses, not stale-status mentions.
CONTEXTUAL_DEFERRED_EXCLUSIONS: tuple[str, ...] = (
    "deferred lookup",
    "deferred initialization",
    "deferred import",
    "deferred attribute",
    "deferred call",
    "deferred execution",
    "deferred to build time",
    "deferred to interpretation layer",
    "deferred to runtime",
    "deferred to compile time",
    "deferred pending expert",  # "Deferred pending expert consultation"
    "deferred pending review",
    "if deferred",  # "workaround if deferred"
    # Note: bare "deferred to ..." was REMOVED 2026-04-26 (M14 Phase 14C
    # review fix #1) because it silently suppressed real stale-status
    # mentions like "deferred to milestone N" or "deferred to a future
    # X". Each legitimate workflow-vocabulary use must now appear in
    # the enumeration above OR be explicitly allowlisted with a reason.
)


def _is_mkdocs_admonition_question(line: str) -> bool:
    """Return True iff this line is a mkdocs-material admonition
    header (`???` or `??? !` followed by whitespace + admonition
    type at the start of the line). These are documentation-syntax
    markers, not stale-status placeholders."""
    stripped = line.lstrip()
    if not stripped.startswith("???"):
        return False
    rest = stripped[3:]
    # Allow an optional `+` (open by default) or `!` after `???`.
    if rest[:1] in {"+", "!"}:
        rest = rest[1:]
    # mkdocs admonition format requires whitespace then admonition type.
    return rest[:1] == " "


def _context_filter_passes(label: str, line: str) -> bool:
    """Return True iff the matched line should NOT be suppressed by a
    contextual filter (i.e., the violation is real and proceeds to
    allowlist matching)."""
    if label == "???":
        # Suppress mkdocs admonition lines; everything else proceeds.
        return not _is_mkdocs_admonition_question(line)
    if label == "deferred":
        lower = line.lower()
        for excl in CONTEXTUAL_DEFERRED_EXCLUSIONS:
            if excl in lower:
                return False
        return True
    return True


# ---------------------------------------------------------------------------
# Comment extraction
# ---------------------------------------------------------------------------


def _extract_comment_lines_python(text: str) -> dict[int, str]:
    """Return a {line_number: line_text} mapping containing only
    Python comment / docstring content. Line numbers are 1-indexed."""
    out: dict[int, str] = {}
    in_docstring: Optional[str] = None  # quote string when inside a docstring
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if in_docstring is not None:
            out[idx] = line
            # Closing on this line?
            if in_docstring in line:
                # Find end and check if a new docstring opens after.
                # For simplicity, just exit after the first match.
                in_docstring = None
            continue
        # Triple-quoted docstring opener?
        for quote in ('"""', "'''"):
            if stripped.startswith(quote):
                out[idx] = line
                rest = stripped[3:]
                if quote in rest:
                    # Single-line docstring
                    pass
                else:
                    in_docstring = quote
                break
        else:
            # Line comment
            if stripped.startswith("#"):
                out[idx] = line
    return out


def _extract_comment_lines_lean(text: str) -> dict[int, str]:
    """Return a {line_number: line_text} mapping containing only
    Lean comment content (`--` line comments + `/- ... -/` block
    comments). Line numbers are 1-indexed."""
    out: dict[int, str] = {}
    in_block = False
    for idx, line in enumerate(text.splitlines(), start=1):
        if in_block:
            out[idx] = line
            if "-/" in line:
                in_block = False
            continue
        # Block comment opener?
        if "/-" in line:
            out[idx] = line
            # Could close on the same line.
            after = line.split("/-", 1)[1]
            if "-/" not in after:
                in_block = True
            continue
        # Line comment.
        stripped = line.lstrip()
        if stripped.startswith("--"):
            out[idx] = line
    return out


def _extract_comment_lines_asp(text: str) -> dict[int, str]:
    """Return a {line_number: line_text} mapping for ASP / .lp `%`
    line comments. Line numbers are 1-indexed."""
    out: dict[int, str] = {}
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if stripped.startswith("%"):
            out[idx] = line
    return out


_HLL_ENCODING_NOTE_RE = re.compile(r'@encoding_note\s*\(\s*"([^"]*)"\s*\)')


def _extract_comment_lines_hll(text: str) -> dict[int, str]:
    """Return a {line_number: line_text} mapping for HLL `%` line
    comments + `@encoding_note("...")` directive strings (which
    compile to `% Encoding note: ...` ASP comments)."""
    out: dict[int, str] = {}
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if stripped.startswith("%"):
            out[idx] = line
        elif _HLL_ENCODING_NOTE_RE.search(line):
            out[idx] = line
    return out


def _strip_to_comments(path: Path, text: str) -> dict[int, str]:
    """Dispatch to the per-language comment extractor based on file
    suffix. Unknown suffixes return all lines (no stripping)."""
    suffix = path.suffix
    if suffix == ".py":
        return _extract_comment_lines_python(text)
    if suffix == ".lean":
        return _extract_comment_lines_lean(text)
    if suffix == ".lp":
        return _extract_comment_lines_asp(text)
    if suffix == ".hll":
        return _extract_comment_lines_hll(text)
    # Fallback — treat all lines as comments (no stripping).
    return {idx: line for idx, line in enumerate(text.splitlines(), start=1)}


# ---------------------------------------------------------------------------
# Allowlist matching
# ---------------------------------------------------------------------------


def _load_allowlist(allowlist_path: Optional[Path] = None) -> list[dict]:
    """Read the allowlist file. Empty list if file is empty or has no entries."""
    p = allowlist_path or ALLOWLIST_PATH
    if not p.exists():
        return []
    raw = p.read_text()
    parsed = yaml.safe_load(raw) or {}
    return parsed.get("entries") or []


def _allowlist_entry_matches(
    entry: dict, file_rel: str, line_no: int, label: str
) -> bool:
    """Return True iff the allowlist entry matches the violation
    coordinates (file, line, pattern label)."""
    if entry.get("file") != file_rel:
        return False
    entry_line = entry.get("line")
    if isinstance(entry_line, list) and len(entry_line) == 2:
        if not (entry_line[0] <= line_no <= entry_line[1]):
            return False
    else:
        if entry_line != line_no:
            return False
    pattern = entry.get("pattern", "")
    if not pattern:
        # Empty `pattern` would silently match every label at the
        # entry's (file, line). Reject — allowlist entries MUST
        # specify a non-empty pattern. (M14 Phase 14C review fix #5.)
        return False
    # Strict equality between entry.pattern and the violation label.
    # Acceptable label values are the second tuple element of each
    # FORBIDDEN_PATTERNS row (e.g., "blocked-by-bridge", "future
    # work", "deferred", "TBD", "???", "M1X will", "milestone 1X
    # will", "planned/pending milestone/phase"). Substring fallback
    # was REMOVED 2026-04-26 (M14 Phase 14C review fix #5) to
    # eliminate the over-permissive matcher hole.
    return pattern == label


# ---------------------------------------------------------------------------
# Repo file enumeration
# ---------------------------------------------------------------------------


def _is_excluded(rel_path: str) -> bool:
    """Return True iff `rel_path` is in an always-excluded prefix
    or has an always-excluded suffix."""
    for pref in EXCLUDED_PREFIXES:
        if rel_path.startswith(pref):
            return True
    for suff in EXCLUDED_SUFFIXES:
        if rel_path.endswith(suff):
            return True
    return False


def _resolve_target_files(repo_root: Path, target: ScanTarget) -> list[Path]:
    """Resolve a `ScanTarget`'s glob to a list of concrete files
    under `repo_root`, applying the always-exclusion filters."""
    matches: list[Path] = []
    for path in repo_root.glob(target.glob):
        if not path.is_file():
            continue
        rel = path.relative_to(repo_root).as_posix()
        if _is_excluded(rel):
            continue
        matches.append(path)
    return sorted(matches)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def run_freeze_gate(
    repo_root: Path,
    allowlist_path: Optional[Path] = None,
    targets: Optional[list[ScanTarget]] = None,
) -> list[str]:
    """Scan `repo_root` for forbidden patterns under `targets`
    (defaults to module-level `SCAN_TARGETS`). Apply contextual
    filters and allowlist suppression. Return a list of error-message
    strings — one per unsuppressed violation, plus one per stale
    allowlist entry (entries whose pattern is no longer present at
    the referenced line).

    Empty list ↔ gate passes."""
    targets = targets if targets is not None else SCAN_TARGETS
    allowlist = _load_allowlist(allowlist_path)
    matched_entry_ids: set[int] = set()
    errors: list[str] = []

    for target in targets:
        files = _resolve_target_files(repo_root, target)
        for path in files:
            rel = path.relative_to(repo_root).as_posix()
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                errors.append(f"{rel}: read error: {exc}")
                continue
            if target.comments_only:
                lines = _strip_to_comments(path, text)
            else:
                lines = {
                    idx: line for idx, line in enumerate(text.splitlines(), start=1)
                }
            for line_no, line in lines.items():
                for pattern, label in FORBIDDEN_PATTERNS:
                    if not pattern.search(line):
                        continue
                    if not _context_filter_passes(label, line):
                        continue
                    # Check allowlist.
                    suppressed = False
                    for entry_idx, entry in enumerate(allowlist):
                        if _allowlist_entry_matches(entry, rel, line_no, label):
                            matched_entry_ids.add(entry_idx)
                            suppressed = True
                            break
                    if not suppressed:
                        snippet = line.strip()
                        if len(snippet) > 200:
                            snippet = snippet[:200] + "..."
                        errors.append(
                            f"{rel}:{line_no}: forbidden pattern "
                            f"{label!r}: {snippet}"
                        )

    # Stale-allowlist-entry check: every entry must have matched at
    # least one violation. If the line was edited / the pattern was
    # removed but the entry survived, fail loudly.
    for idx, entry in enumerate(allowlist):
        if idx in matched_entry_ids:
            continue
        # An entry can also be "stale" if the file no longer exists.
        rel_file = entry.get("file", "<unknown>")
        line_field = entry.get("line", "?")
        pattern_field = entry.get("pattern", "?")
        errors.append(
            f"stale allowlist entry: {rel_file}:{line_field} pattern="
            f"{pattern_field!r} no longer present (entry index {idx}); "
            "either delete the entry or restore the cited line"
        )

    return errors


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_allowlist_file_parses() -> None:
    """The allowlist file must be valid YAML and have an `entries` list
    (possibly empty). This is the minimum infrastructure invariant."""
    assert ALLOWLIST_PATH.exists(), (
        f"allowlist file missing at {ALLOWLIST_PATH}; M14 freeze gate cannot run"
    )
    raw = ALLOWLIST_PATH.read_text()
    parsed = yaml.safe_load(raw)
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
    """`SCAN_TARGETS` must be a list of `ScanTarget` with valid globs."""
    assert isinstance(SCAN_TARGETS, list)
    for target in SCAN_TARGETS:
        assert isinstance(target, ScanTarget)
        assert target.glob, "ScanTarget.glob must be non-empty"
        assert isinstance(target.comments_only, bool)


def test_freeze_gate_active_post_m14() -> None:
    """Post-M14: SCAN_TARGETS is populated; gate emits empty error
    list when scanning the live repo (legitimate historical mentions
    are allowlisted, false-positives are filtered contextually)."""
    assert SCAN_TARGETS, (
        "SCAN_TARGETS is empty: M14 closeout requires the freeze gate "
        "to be active. Populate per spec §3.8."
    )
    errors = run_freeze_gate(REPO_ROOT)
    assert errors == [], (
        f"Freeze gate found {len(errors)} unallowlisted stale-status "
        f"phrases (showing first 20):\n" + "\n".join(errors[:20])
    )


# ---------------------------------------------------------------------------
# Phase 14C.7 regressions — run on tmp_path fixtures with a custom
# allowlist file. Each test is hermetic (no dependence on the live
# repo state).
# ---------------------------------------------------------------------------


def _write_allowlist(path: Path, entries: list[dict]) -> None:
    """Write a YAML allowlist file at `path` containing `entries`."""
    payload = {"entries": entries}
    path.write_text(yaml.safe_dump(payload, sort_keys=False))


def test_clean_file_passes_freeze_gate(tmp_path: Path) -> None:
    """A clean fixture file with no forbidden patterns produces an
    empty error list."""
    (tmp_path / "clean.md").write_text(
        "# Clean Document\n\nThis document is fully audited; "
        "no stale claims here.\n"
    )
    _write_allowlist(tmp_path / "allowlist.yaml", [])
    target = ScanTarget(glob="clean.md", comments_only=False)
    errors = run_freeze_gate(
        tmp_path, allowlist_path=tmp_path / "allowlist.yaml", targets=[target]
    )
    assert errors == []


def test_forbidden_prose_fails_freeze_gate(tmp_path: Path) -> None:
    """A fixture file containing `blocked-by-bridge` and `future work`
    produces at least one error."""
    (tmp_path / "stale.md").write_text(
        "# Doc\n\nThis row stays blocked-by-bridge.\n"
        "More future work is needed here.\n"
    )
    _write_allowlist(tmp_path / "allowlist.yaml", [])
    target = ScanTarget(glob="stale.md", comments_only=False)
    errors = run_freeze_gate(
        tmp_path, allowlist_path=tmp_path / "allowlist.yaml", targets=[target]
    )
    assert len(errors) >= 2, errors
    joined = "\n".join(errors)
    assert "blocked-by-bridge" in joined
    assert "future work" in joined


def test_allowlisted_historical_mention_passes_freeze_gate(tmp_path: Path) -> None:
    """A forbidden phrase + matching allowlist entry suppresses the
    violation."""
    (tmp_path / "historical.md").write_text(
        "# History\n\n"
        "Originally the row was blocked-by-bridge under M3.\n"
    )
    _write_allowlist(
        tmp_path / "allowlist.yaml",
        [
            {
                "file": "historical.md",
                "line": 3,
                "pattern": "blocked-by-bridge",
                "reason": "Past-tense historical narrative.",
            }
        ],
    )
    target = ScanTarget(glob="historical.md", comments_only=False)
    errors = run_freeze_gate(
        tmp_path, allowlist_path=tmp_path / "allowlist.yaml", targets=[target]
    )
    assert errors == [], errors


def test_stale_allowlist_entry_fails_freeze_gate(tmp_path: Path) -> None:
    """An allowlist entry referencing a (file, line) where the
    forbidden pattern is no longer present makes the gate fail with
    a 'stale allowlist entry' message."""
    (tmp_path / "edited.md").write_text(
        "# Edited Doc\n\nThis line used to mention something stale.\n"
    )
    _write_allowlist(
        tmp_path / "allowlist.yaml",
        [
            {
                "file": "edited.md",
                "line": 3,
                "pattern": "blocked-by-bridge",
                "reason": "Was historical; line has since been edited.",
            }
        ],
    )
    target = ScanTarget(glob="edited.md", comments_only=False)
    errors = run_freeze_gate(
        tmp_path, allowlist_path=tmp_path / "allowlist.yaml", targets=[target]
    )
    assert any("stale allowlist entry" in e for e in errors), errors


def test_comments_only_scan_ignores_code_identifiers_but_catches_comments(
    tmp_path: Path,
) -> None:
    """In `comments_only=True` mode, a Python identifier containing
    'blocked' (e.g. `_blocked_until`) does NOT trip the gate, but a
    `# blocked-by-bridge ...` comment DOES."""
    (tmp_path / "src.py").write_text(
        "# This module manages timers.\n"
        "def _blocked_until():\n"
        "    return 0  # placeholder\n"
        "\n"
        "# blocked-by-bridge: this comment is stale.\n"
    )
    _write_allowlist(tmp_path / "allowlist.yaml", [])
    target = ScanTarget(glob="src.py", comments_only=True)
    errors = run_freeze_gate(
        tmp_path, allowlist_path=tmp_path / "allowlist.yaml", targets=[target]
    )
    assert len(errors) == 1, errors
    assert "blocked-by-bridge" in errors[0]
    assert ":5:" in errors[0], errors  # line 5 = the comment


def test_mkdocs_admonition_question_marks_are_ignored(tmp_path: Path) -> None:
    """Lines starting with `??? ` (mkdocs-material admonition syntax)
    are NOT treated as stale-status placeholders."""
    (tmp_path / "tutorial.md").write_text(
        "# Tutorial\n\n"
        "??? example \"Click to expand\"\n"
        "    Hidden content here.\n"
    )
    _write_allowlist(tmp_path / "allowlist.yaml", [])
    target = ScanTarget(glob="tutorial.md", comments_only=False)
    errors = run_freeze_gate(
        tmp_path, allowlist_path=tmp_path / "allowlist.yaml", targets=[target]
    )
    assert errors == [], errors


def test_contextual_deferred_filter_passes_workflow_vocabulary(
    tmp_path: Path,
) -> None:
    """Lines using `deferred` in a workflow-vocabulary context
    (`deferred to X`, `deferred pending Y`, `if deferred`) are NOT
    treated as stale-status mentions."""
    (tmp_path / "workflow.md").write_text(
        "# Workflow\n\n"
        "Validation deferred to build time.\n"
        "Deferred pending expert consultation.\n"
        "Resolve before release; defensible if deferred.\n"
    )
    _write_allowlist(tmp_path / "allowlist.yaml", [])
    target = ScanTarget(glob="workflow.md", comments_only=False)
    errors = run_freeze_gate(
        tmp_path, allowlist_path=tmp_path / "allowlist.yaml", targets=[target]
    )
    assert errors == [], errors


def test_bare_deferred_still_caught(tmp_path: Path) -> None:
    """Bare `deferred` (without a workflow-context phrase) still trips
    the gate — the contextual filter is a whitelist of legit-usage
    forms, not a blanket suppression."""
    (tmp_path / "bare.md").write_text(
        "# Doc\n\n"
        "This claim is deferred until a future milestone.\n"
    )
    _write_allowlist(tmp_path / "allowlist.yaml", [])
    target = ScanTarget(glob="bare.md", comments_only=False)
    errors = run_freeze_gate(
        tmp_path, allowlist_path=tmp_path / "allowlist.yaml", targets=[target]
    )
    assert any("deferred" in e for e in errors), errors


@pytest.mark.parametrize(
    "phrase,label_substring",
    [
        ("This is TBD.", "TBD"),
        ("M11 will deliver this.", "M1X will"),
        ("milestone 12 will deliver this.", "milestone 1X will"),
        ("planned milestone for next quarter.", "planned/pending milestone/phase"),
        ("pending phase work here.", "planned/pending milestone/phase"),
    ],
)
def test_other_forbidden_patterns_caught(
    tmp_path: Path, phrase: str, label_substring: str
) -> None:
    """The remaining forbidden patterns (TBD, M1X will, milestone
    1X will, planned/pending milestone/phase) all trip the gate."""
    (tmp_path / "doc.md").write_text(f"# Doc\n\n{phrase}\n")
    _write_allowlist(tmp_path / "allowlist.yaml", [])
    target = ScanTarget(glob="doc.md", comments_only=False)
    errors = run_freeze_gate(
        tmp_path, allowlist_path=tmp_path / "allowlist.yaml", targets=[target]
    )
    assert any(label_substring in e for e in errors), (errors, label_substring)
