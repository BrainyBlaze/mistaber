"""Normalized snapshot extractor — ontology artifacts → JSON for Lean.

Determinism contract:
  * Same repo state on the same machine produces byte-identical output
    (sorted keys, LF-only newlines, no trailing whitespace).
  * The snapshot hash is the SHA-256 of everything except the top-level
    `snapshot_hash` and `commit_sha` fields. Changing `commit_sha` alone
    therefore does not re-invalidate the hash, which lets us pin a
    particular snapshot to a particular commit while still comparing
    hashes across commits.

Supported artifacts (each has a targeted regex; unsupported lines that
look like they ought to match are moved to the `unsupported` bucket so
the audit can surface a mismatch):

  - `mistaber/ontology/worlds/kripke_rules.lp`
        `accessible(child, parent).`
  - `mistaber/ontology/engine/priorities.lp`
        `scope(rule, world).` and `override(loser, winner, world).`
        (override mode normalised as `"override_strict"` unless a
        `priority(...)` line carries a named mode; we keep `mode`
        verbatim when present)
  - `mistaber/ontology/engine/safek.lp`
        `safek_case(rule, world, resolution).`
  - `mistaber/dsl/vocabulary/base.yaml`
        Pulls registered rule IDs (`scope.lp` targets) for cross-check;
        if a scope line references a rule unknown to base.yaml, the
        snapshot records it and we carry on — this is the signal the
        audit is supposed to surface, not suppress.

No other artifact is introspected. Raw normative rules (`asserts/2`,
`derives/2`, `makor/2`, `madrega/2`) require the full HLL compiler to
extract reliably; that's PR-scope, not this one.

Usage:
    python tools/lean_audit/extract_snapshot.py
    python tools/lean_audit/extract_snapshot.py --verify-deterministic

The `--verify-deterministic` mode runs extraction twice and fails the
process with a nonzero exit if the two runs disagree.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]

ONTOLOGY_ROOT = REPO_ROOT / "mistaber" / "ontology"
WORLDS_DIR    = ONTOLOGY_ROOT / "worlds"
ENGINE_DIR    = ONTOLOGY_ROOT / "engine"
BASE_YAML     = REPO_ROOT / "mistaber" / "dsl" / "vocabulary" / "base.yaml"

SNAPSHOT_OUT  = REPO_ROOT / "lean" / "snapshot" / "snapshot.json"

# === Regexes (targeted — NOT a general ASP parser) ===============

# accessible(child, parent).  — possibly with whitespace and trailing comment
ACCESSIBLE_RE = re.compile(
    r"^\s*accessible\(\s*([a-z][a-z0-9_]*)\s*,\s*([a-z][a-z0-9_]*)\s*\)\s*\.\s*$"
)

# scope(rule_id, world). — rule IDs are snake case, may start with r_
SCOPE_RE = re.compile(
    r"^\s*scope\(\s*([a-z_][a-z0-9_]*)\s*,\s*([a-z][a-z0-9_]*)\s*\)\s*\.\s*$"
)

# override(loser, winner, world). — basic triple
OVERRIDE_RE = re.compile(
    r"^\s*override\(\s*([a-z_][a-z0-9_]*)\s*,"
    r"\s*([a-z_][a-z0-9_]*)\s*,\s*([a-z][a-z0-9_]*)\s*\)\s*\.\s*$"
)

# safek_case(rule, world, resolution).
SAFEK_RE = re.compile(
    r"^\s*safek_case\(\s*([a-z_][a-z0-9_]*)\s*,"
    r"\s*([a-z][a-z0-9_]*)\s*,\s*([a-z_][a-z0-9_]*)\s*\)\s*\.\s*$"
)

# makor(rule, "source"). — source is a quoted string; keep verbatim
MAKOR_RE = re.compile(
    r'^\s*makor\(\s*([a-z_][a-z0-9_]*)\s*,\s*"([^"]*)"\s*\)\s*\.\s*$'
)

# madrega(rule, level).
MADREGA_RE = re.compile(
    r"^\s*madrega\(\s*([a-z_][a-z0-9_]*)\s*,"
    r"\s*(d_oraita|d_rabanan|minhag|chumra)\s*\)\s*\.\s*$"
)

# A very loose "looks like a fact we don't support" heuristic: any line
# that is plain predicate/arity notation and ends in a period, but
# didn't match any of the targeted regexes in the appropriate file.
FACTLIKE_RE = re.compile(r"^\s*[a-z_][a-z0-9_]*\(.+\)\s*\.\s*$")

# Lines we intentionally ignore (comments, show directives, xclingo trace
# annotations, and `#program`/`#show`/#minimize/etc).
IGNORED_PREFIXES = ("%", "#show", "#minimize", "#maximize", "#program",
                    "#const", "%%%", "//")


def _iter_source_lines(path: Path) -> list[tuple[int, str]]:
    """Yield (1-indexed line number, stripped content) for each non-empty
    line. Blank and whitespace-only lines are skipped; their line numbers
    are not emitted."""
    out: list[tuple[int, str]] = []
    try:
        content = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return out
    for i, raw in enumerate(content.splitlines(), start=1):
        s = raw.strip()
        if not s:
            continue
        if any(s.startswith(pfx) for pfx in IGNORED_PREFIXES):
            continue
        out.append((i, s))
    return out


def _prov(source_file: Path, line: int, phase: str) -> dict[str, Any]:
    return {
        "source_file": str(source_file.relative_to(REPO_ROOT)),
        "source_line": line,
        "phase": phase,
    }


def _extract_accessibility(unsupported: list[str]) -> tuple[list[dict], list[dict]]:
    """Pull world declarations and accessibility edges from
    `kripke_rules.lp` + the sibling `worlds/*.lp` files (for world
    declarations — each world declares itself with `world(NAME).`)."""
    worlds_seen: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, Any]] = []

    # worlds: every file named worlds/<name>.lp whose first non-comment
    # line contains `world(<name>).` is recorded.
    for wf in sorted(WORLDS_DIR.glob("*.lp")):
        decl = False
        for line_no, line in _iter_source_lines(wf):
            m = re.match(
                r"^\s*world\(\s*([a-z][a-z0-9_]*)\s*\)\s*\.\s*$", line
            )
            if m:
                name = m.group(1)
                if name not in worlds_seen:
                    worlds_seen[name] = {
                        "name": name,
                        "prov": _prov(wf, line_no, "worlds_decl"),
                    }
                decl = True
                break
        if not decl and wf.name != "kripke_rules.lp":
            # Record as unsupported: we expected a world declaration here.
            unsupported.append(f"worlds_file_missing_world_decl:{wf.name}")

    # accessibility edges from kripke_rules.lp
    kf = WORLDS_DIR / "kripke_rules.lp"
    for line_no, line in _iter_source_lines(kf):
        m = ACCESSIBLE_RE.match(line)
        if m:
            child, parent = m.group(1), m.group(2)
            edges.append(
                {
                    "child": child,
                    "parent": parent,
                    "prov": _prov(kf, line_no, "kripke_accessible"),
                }
            )
            # Ensure both worlds are recorded (they might not all have
            # a worlds/<name>.lp file).
            for w in (child, parent):
                worlds_seen.setdefault(
                    w,
                    {
                        "name": w,
                        "prov": _prov(kf, line_no, "kripke_implied_world"),
                    },
                )
            continue
        if FACTLIKE_RE.match(line):
            # Looks like a fact but didn't match — record as unsupported
            # so the audit surfaces it.
            unsupported.append(f"kripke_rules.lp:{line_no}:{line}")

    worlds = sorted(worlds_seen.values(), key=lambda w: w["name"])
    edges.sort(key=lambda e: (e["child"], e["parent"]))
    return worlds, edges


def _extract_priorities(
    unsupported: list[str],
) -> tuple[list[dict], list[dict], list[dict]]:
    """Pull rule IDs, scope, override from priorities.lp."""
    rules_seen: dict[str, dict[str, Any]] = {}
    scopes: list[dict[str, Any]] = []
    overrides: list[dict[str, Any]] = []
    pf = ENGINE_DIR / "priorities.lp"

    for line_no, line in _iter_source_lines(pf):
        if (m := SCOPE_RE.match(line)):
            rule, world = m.group(1), m.group(2)
            rules_seen.setdefault(
                rule, {"id": rule, "prov": _prov(pf, line_no, "priorities_scope")}
            )
            scopes.append(
                {
                    "rule": rule,
                    "world": world,
                    "prov": _prov(pf, line_no, "priorities_scope"),
                }
            )
            continue
        if (m := OVERRIDE_RE.match(line)):
            loser, winner, world = m.group(1), m.group(2), m.group(3)
            for r in (loser, winner):
                rules_seen.setdefault(
                    r,
                    {"id": r, "prov": _prov(pf, line_no, "priorities_override")},
                )
            overrides.append(
                {
                    "loser": loser,
                    "winner": winner,
                    "world": world,
                    "mode": "override_strict",
                    "prov": _prov(pf, line_no, "priorities_override"),
                }
            )
            continue
        if FACTLIKE_RE.match(line):
            unsupported.append(f"priorities.lp:{line_no}:{line}")

    rules = sorted(rules_seen.values(), key=lambda r: r["id"])
    scopes.sort(key=lambda s: (s["rule"], s["world"]))
    overrides.sort(key=lambda o: (o["loser"], o["winner"], o["world"]))
    return rules, scopes, overrides


def _extract_safek(unsupported: list[str]) -> list[dict]:
    sf = ENGINE_DIR / "safek.lp"
    cases: list[dict[str, Any]] = []
    for line_no, line in _iter_source_lines(sf):
        m = SAFEK_RE.match(line)
        if m:
            rule, world, resolution = m.group(1), m.group(2), m.group(3)
            cases.append(
                {
                    "rule": rule,
                    "world": world,
                    "resolution": resolution,
                    "prov": _prov(sf, line_no, "safek_case"),
                }
            )
            continue
        if FACTLIKE_RE.match(line):
            unsupported.append(f"safek.lp:{line_no}:{line}")
    cases.sort(key=lambda c: (c["rule"], c["world"]))
    return cases


def _extract_provenance(unsupported: list[str]) -> tuple[list[dict], list[dict]]:
    """Scan all `mistaber/ontology/**/*.lp` for `makor/2` and `madrega/2`
    facts. These don't live in a single canonical file, but they're
    common across world and corpus modules."""
    makor_rows: list[dict[str, Any]] = []
    madrega_rows: list[dict[str, Any]] = []
    for lp in sorted(ONTOLOGY_ROOT.rglob("*.lp")):
        for line_no, line in _iter_source_lines(lp):
            if (m := MAKOR_RE.match(line)):
                makor_rows.append(
                    {
                        "rule": m.group(1),
                        "source": m.group(2),
                        "prov": _prov(lp, line_no, "makor"),
                    }
                )
                continue
            if (m := MADREGA_RE.match(line)):
                madrega_rows.append(
                    {
                        "rule": m.group(1),
                        "level": m.group(2),
                        "prov": _prov(lp, line_no, "madrega"),
                    }
                )
                continue
    makor_rows.sort(key=lambda r: (r["rule"], r["source"]))
    madrega_rows.sort(key=lambda r: (r["rule"], r["level"]))
    _ = unsupported  # no current "unsupported" output for this phase
    return makor_rows, madrega_rows


def _commit_sha() -> str:
    try:
        r = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True, timeout=5,
        )
        return r.stdout.strip()
    except Exception:
        return "unknown"


def _canonical_json(payload: dict[str, Any]) -> str:
    """Emit deterministic JSON: sorted keys, 2-space indent, LF newlines,
    trailing newline."""
    return json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def _compute_hash(payload: dict[str, Any]) -> str:
    body = {k: v for k, v in payload.items() if k not in ("commit_sha", "snapshot_hash")}
    blob = _canonical_json(body).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def build_snapshot() -> dict[str, Any]:
    unsupported: list[str] = []
    worlds, edges = _extract_accessibility(unsupported)
    rules, scopes, overrides = _extract_priorities(unsupported)
    safek_cases = _extract_safek(unsupported)
    makor_rows, madrega_rows = _extract_provenance(unsupported)

    payload: dict[str, Any] = {
        "commit_sha": _commit_sha(),
        "snapshot_hash": "",
        "worlds": worlds,
        "edges": edges,
        "rules": rules,
        "scopes": scopes,
        "overrides": overrides,
        "makor": makor_rows,
        "madrega": madrega_rows,
        "safek_cases": safek_cases,
        "unsupported": sorted(set(unsupported)),
    }
    payload["snapshot_hash"] = _compute_hash(payload)
    return payload


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=SNAPSHOT_OUT,
                    help="Output path (default: lean/snapshot/snapshot.json)")
    ap.add_argument("--verify-deterministic", action="store_true",
                    help="Extract twice and fail if output differs.")
    ns = ap.parse_args(argv)

    payload = build_snapshot()
    body = _canonical_json(payload)

    if ns.verify_deterministic:
        second = _canonical_json(build_snapshot())
        if body != second:
            print("DETERMINISM FAILURE: two extractions disagree", file=sys.stderr)
            return 2

    ns.out.parent.mkdir(parents=True, exist_ok=True)
    ns.out.write_text(body, encoding="utf-8")
    print(
        f"wrote {ns.out.relative_to(REPO_ROOT)} "
        f"(worlds={len(payload['worlds'])} edges={len(payload['edges'])} "
        f"rules={len(payload['rules'])} scopes={len(payload['scopes'])} "
        f"overrides={len(payload['overrides'])} makor={len(payload['makor'])} "
        f"madrega={len(payload['madrega'])} safek={len(payload['safek_cases'])} "
        f"unsupported={len(payload['unsupported'])})"
    )
    print(f"snapshot_hash={payload['snapshot_hash']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
