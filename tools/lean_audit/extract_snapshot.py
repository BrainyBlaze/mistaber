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

  - `mistaber/ontology/worlds/*.lp`
        `world(W).` (declares the world)
        `accessible(child, parent).` (Kripke accessibility — lives in
         individual world modules, not just `kripke_rules.lp`)
  - `mistaber/ontology/engine/priorities.lp`
        `scope(rule, world).` and `override(loser, winner, world).`
  - `mistaber/ontology/engine/safek.lp`
        `safek_case(rule, world, resolution).`
  - `mistaber/ontology/**/*.lp`
        `madrega(rule, level).` (flat fact, single rule id)
        `makor(rule, kind("ref")).` or `makor(interpretation(agent, rule), kind("ref")).`
        — the source argument is a structured term `kind("ref")` such
        as `sa("yd:87:1")`, `gemara("chullin:115b")`, `rambam(...)`. We
        record the kind and the quoted reference verbatim; the rule
        argument may be `interpretation(agent, rule_id)` for
        commentator interpretation rules.

No other artifact is introspected. Raw normative rules (`asserts/2`,
`derives/2`, `holds/2`, `active_in_world/2`) require the full HLL
compiler or clingo grounding to extract reliably — that's next-
milestone scope, not this one.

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
WORLDS_DIR = ONTOLOGY_ROOT / "worlds"
ENGINE_DIR = ONTOLOGY_ROOT / "engine"
CORPUS_DIR = ONTOLOGY_ROOT / "corpus"
BASE_YAML = REPO_ROOT / "mistaber" / "dsl" / "vocabulary" / "base.yaml"

# Generated world + corpus modules carry rule(r_id)/scope(r_id, w)
# facts alongside their asserts clauses. Milestone 5 widens the
# narrow engine/priorities.lp scan to include these too, and emits
# rule head information via the trace_rule pairing primitive.
from tools.lean_audit.rule_head_extract import RuleHead, extract_rule_heads  # noqa: E402

SNAPSHOT_OUT = REPO_ROOT / "lean" / "snapshot" / "snapshot.json"

# === Regexes (targeted — NOT a general ASP parser) ===============

# accessible(child, parent).  — possibly with whitespace and trailing comment
ACCESSIBLE_RE = re.compile(
    r"^\s*accessible\(\s*([a-z][a-z0-9_]*)\s*,\s*([a-z][a-z0-9_]*)\s*\)\s*\.\s*$"
)

# scope(rule_id, world). — rule IDs are snake case, may start with r_
SCOPE_RE = re.compile(r"^\s*scope\(\s*([a-z_][a-z0-9_]*)\s*,\s*([a-z][a-z0-9_]*)\s*\)\s*\.\s*$")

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

# makor(rule, kind("ref")).
# Two shapes accepted for the rule id:
#   (a) plain snake-case id,  e.g.  r_bb_beheima_achiila
#   (b) interpretation(agent, rule_id), e.g. interpretation(shach, r_bb_dag_sakana)
# Source term is structured: `kind("ref")`, e.g. sa("yd:87:1"),
# gemara("chullin:115b"), rambam("maachalot:9:1"), bach("tur_yd:87").
# Any starts-with-`makor(` line that doesn't match this pattern is
# routed to `unsupported` so the audit surfaces the drop.
_MAKOR_RULE_ID = (
    r"(?:[a-z_][a-z0-9_]*|interpretation\(\s*[a-z_][a-z0-9_]*\s*,\s*[a-z_][a-z0-9_]*\s*\))"
)
MAKOR_RE = re.compile(
    r"^\s*makor\(\s*(" + _MAKOR_RULE_ID + r")\s*,"
    r'\s*([a-z_][a-z0-9_]*)\(\s*"([^"]*)"\s*\)\s*\)\s*\.\s*$'
)
MAKOR_LINE_RE = re.compile(r"^\s*makor\(")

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
IGNORED_PREFIXES = ("%", "#show", "#minimize", "#maximize", "#program", "#const", "%%%", "//")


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
    """Pull world declarations and `accessible/2` edges from every
    `mistaber/ontology/worlds/*.lp` file.

    Accessibility facts live in the individual world modules, not only
    in `kripke_rules.lp` (which in fact contains mostly rules, not
    facts). We therefore walk every `.lp` under `worlds/` and collect:

      - `world(W).`           — world declaration
      - `accessible(C, P).`   — child C inherits from parent P

    Lines in `kripke_rules.lp` that look fact-shaped but match neither
    pattern are routed to `unsupported` — that file's rule-shaped
    semantics (`holds/2`, `holds_via/3`, etc.) are deferred to a
    clingo-grounding milestone.
    """
    worlds_seen: dict[str, dict[str, Any]] = {}
    edges_by_key: dict[tuple[str, str], dict[str, Any]] = {}

    world_decl_re = re.compile(r"^\s*world\(\s*([a-z][a-z0-9_]*)\s*\)\s*\.\s*$")

    for wf in sorted(WORLDS_DIR.glob("*.lp")):
        for line_no, line in _iter_source_lines(wf):
            m_world = world_decl_re.match(line)
            if m_world:
                name = m_world.group(1)
                worlds_seen.setdefault(
                    name,
                    {"name": name, "prov": _prov(wf, line_no, "worlds_decl")},
                )
                continue
            m_acc = ACCESSIBLE_RE.match(line)
            if m_acc:
                child, parent = m_acc.group(1), m_acc.group(2)
                key = (child, parent)
                edges_by_key.setdefault(
                    key,
                    {
                        "child": child,
                        "parent": parent,
                        "prov": _prov(wf, line_no, "kripke_accessible"),
                    },
                )
                # Record worlds implied by the edge even if no `world/1`
                # declaration was found — upstream sometimes declares
                # worlds only by the first accessibility appearance.
                for w in (child, parent):
                    worlds_seen.setdefault(
                        w,
                        {"name": w, "prov": _prov(wf, line_no, "kripke_implied_world")},
                    )
                continue
            # Only kripke_rules.lp is allowed to be rule-shaped; flag any
            # stray fact-looking line there as unsupported so the next
            # milestone (clingo grounding) can cover it honestly.
            #
            # M12 Phase 12B.0 addendum: kripke_rules.lp now carries
            # rule/1, scope/2, and makor/2 facts for the symbolic
            # `r_kripke_inherit` meta-rule. Those are fully extracted by
            # `_extract_priorities` (rule/scope) and `_extract_provenance`
            # (makor), so we skip them here instead of double-counting
            # as unsupported.
            if wf.name == "kripke_rules.lp" and FACTLIKE_RE.match(line):
                if not (
                    line.startswith("rule(")
                    or line.startswith("scope(")
                    or line.startswith("makor(")
                    or line.startswith("madrega(")
                ):
                    unsupported.append(f"kripke_rules.lp:{line_no}:{line}")

    worlds = sorted(worlds_seen.values(), key=lambda w: w["name"])
    edges = sorted(edges_by_key.values(), key=lambda e: (e["child"], e["parent"]))
    return worlds, edges


def _extract_priorities(
    unsupported: list[str],
) -> tuple[list[dict], list[dict], list[dict]]:
    """Pull rule IDs, scope, override from priorities.lp + worlds + corpus.

    Milestone 5 §5.2: widened from the prior narrow priorities.lp
    scan so the snapshot's rules/scopes layers become non-empty on
    main. The generated world/corpus modules already carry
    `rule(r_id).` / `scope(r_id, w).` facts; they are the source
    of truth alongside priorities.lp (which carries override/3).
    """
    rules_seen: dict[str, dict[str, Any]] = {}
    scopes: list[dict[str, Any]] = []
    overrides: list[dict[str, Any]] = []

    lp_files: list[Path] = []
    seen: set[Path] = set()
    pf = ENGINE_DIR / "priorities.lp"
    # Milestone 5 Phase 5 (P5-A rebaseline): include every .lp file in
    # the engine directory so the extractor can see the sole `derives/2`
    # producer at engine/safek.lp:23 (annotated with
    # `rule(r_safek_doraita_chumra_derives).` + scope/makor/madrega
    # provenance in milestone 5 Phase 5). Before the widening, the
    # extractor only scanned `priorities.lp` here, so the `derives`
    # witness-rule head-match theorem had no rule to point at.
    for engine_lp in sorted(ENGINE_DIR.glob("*.lp")):
        if engine_lp not in seen:
            lp_files.append(engine_lp)
            seen.add(engine_lp)
    for worlds_lp in sorted(WORLDS_DIR.glob("*.lp")):
        if worlds_lp not in seen:
            lp_files.append(worlds_lp)
            seen.add(worlds_lp)
    for corpus_lp in sorted(CORPUS_DIR.rglob("*.lp")):
        if corpus_lp not in seen:
            lp_files.append(corpus_lp)
            seen.add(corpus_lp)

    for lp in lp_files:
        for line_no, raw in enumerate(lp.read_text().splitlines(), start=1):
            line = raw.strip()
            if not line or line.startswith("%"):
                continue
            # rule(r_id).
            m_rule = re.match(r"^rule\(\s*([a-z][a-z0-9_]*)\s*\)\s*\.", line)
            if m_rule:
                rid = m_rule.group(1)
                rules_seen.setdefault(
                    rid,
                    {"id": rid, "prov": _prov(lp, line_no, "rule")},
                )
                continue
            # scope(r_id, world).
            m_scope = re.match(
                r"^scope\(\s*([a-z][a-z0-9_]*)\s*,\s*([a-z][a-z0-9_]*)\s*\)\s*\.",
                line,
            )
            if m_scope:
                rid, world = m_scope.group(1), m_scope.group(2)
                scopes.append({"rule": rid, "world": world, "prov": _prov(lp, line_no, "scope")})
                continue
            # override(loser, winner, world, mode).
            m_ov = re.match(
                r"^override\(\s*([a-z][a-z0-9_]*)\s*,\s*([a-z][a-z0-9_]*)\s*,"
                r"\s*([a-z][a-z0-9_]*)\s*,\s*([a-z][a-z0-9_]*)\s*\)\s*\.",
                line,
            )
            if m_ov:
                overrides.append(
                    {
                        "loser": m_ov.group(1),
                        "winner": m_ov.group(2),
                        "world": m_ov.group(3),
                        "mode": m_ov.group(4),
                        "prov": _prov(lp, line_no, "override"),
                    }
                )
                continue
            # Every other line that looks fact-shaped (ends with `.`) is
            # unsupported on the priorities surface ONLY for priorities.lp
            # (worlds/corpus files intentionally contain rule bodies that
            # don't fit the rule/scope/override trio — they aren't
            # supposed to be flagged unsupported).
            if lp == pf and FACTLIKE_RE.match(line):
                unsupported.append(f"priorities.lp:{line_no}:{line}")

    # Attach heads recovered from trace_rule pairing.
    heads = extract_rule_heads(lp_files)
    heads_by_id: dict[str, RuleHead] = {h.rule_id: h for h in heads}
    for rid, entry in rules_seen.items():
        h = heads_by_id.get(rid)
        if h is None:
            # Rule declared but no trace_rule/asserts pairing found.
            # Emit with empty head + predicate so the Lean side can
            # detect missing heads if it becomes important.
            entry["head"] = {
                "predicate": "",
                "args": [],
                "source": "",
            }
        else:
            entry["head"] = {
                "predicate": h.predicate,
                "args": h.args,
                "source": f"{h.source_file}:{h.source_line}",
            }

    rules = sorted(rules_seen.values(), key=lambda r: r["id"])
    scopes.sort(key=lambda s: (s["rule"], s["world"]))
    overrides.sort(key=lambda o: (o["loser"], o["winner"], o["world"]))
    return rules, scopes, overrides


def _attach_source_chains(
    rules: list[dict[str, Any]],
    makor_rows: list[dict[str, Any]],
    madrega_rows: list[dict[str, Any]],
) -> None:
    """M7 Phase 7C Task 7C.2: attach a `source_chain` field to every
    rule entry, indexed from the top-level `makor` + `madrega` tables.

    Shape: `source_chain = {makor: [str], madrega: str}` where
      * `makor` is the sorted list of canonical `kind("ref")` serializations
        for every flat-form makor row that points at this rule id;
      * `madrega` is the single level string for this rule, or ``""``
        (empty-string sentinel) when no madrega entry covers it.

    Compound-rule (``interpretation(agent, rule_id)``) makor rows are
    intentionally excluded from the flat-rule source_chain: they index
    against a different rule form (commentator interpretation rules)
    and flowing them into the flat rule's chain would silently merge
    two attribution surfaces. If we later want to surface compound
    attribution in the Lean bridge, we add a separate field; the
    accounting invariant here is that every flat rule's chain draws
    only from flat-form makor rows.

    Deterministic: makor list is sorted by canonical `source` string;
    identical snapshot emits identical source_chains by construction.

    Invariant: every rule in today's snapshot has ≥1 flat-form makor
    entry (regression-pinned by
    `test_every_rule_has_source_chain_nonempty_makor`). If this floor
    regresses, the test loudens before anything downstream breaks.
    """
    flat_makor_by_rule: dict[str, list[str]] = {}
    for m in makor_rows:
        rule_id = str(m.get("rule", ""))
        # Skip compound-rule forms — flat-rule source_chain does not
        # absorb them. See docstring rationale.
        if rule_id.startswith("interpretation("):
            continue
        source = str(m.get("source", ""))
        flat_makor_by_rule.setdefault(rule_id, []).append(source)

    madrega_by_rule: dict[str, str] = {}
    for m in madrega_rows:
        rid = str(m.get("rule", ""))
        # First-write-wins if a rule carries multiple madrega entries
        # (shouldn't happen in current repo; defensive).
        madrega_by_rule.setdefault(rid, str(m.get("level", "")))

    for entry in rules:
        rid = entry["id"]
        entry["source_chain"] = {
            "makor": sorted(flat_makor_by_rule.get(rid, [])),
            "madrega": madrega_by_rule.get(rid, ""),
        }


def _extract_safek(unsupported: list[str]) -> list[dict]:
    sf = ENGINE_DIR / "safek.lp"
    cases: list[dict[str, Any]] = []
    # Milestone 5 Phase 5: facts authoritatively handled by the
    # provenance/priorities extractors (`makor/2`, `madrega/2`,
    # `rule/1`, `scope/2`) must NOT be double-routed here. Otherwise
    # the `test_h2_malformed_makor_routes_to_unsupported` accounting
    # invariant (matched + unsupported == repo_makor_lines) breaks.
    _PROVENANCE_OWNED = re.compile(r"^\s*(?:makor|madrega|rule|scope)\(")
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
        # Provenance-owned facts are picked up elsewhere; skip.
        if _PROVENANCE_OWNED.match(line):
            continue
        if FACTLIKE_RE.match(line):
            unsupported.append(f"safek.lp:{line_no}:{line}")
    cases.sort(key=lambda c: (c["rule"], c["world"]))
    return cases


def _extract_provenance(unsupported: list[str]) -> tuple[list[dict], list[dict]]:
    """Scan all `mistaber/ontology/**/*.lp` for `makor/2` and `madrega/2`.

    `makor/2` source term is structured: `kind("ref")` where kind is
    one of sa/gemara/torah/rambam/tur/taz/shach/rema/bach/perisha/etc.
    We record `kind` and the quoted reference separately and preserve
    the rule-id argument verbatim (it may be `interpretation(agent,
    rule_id)` for commentator rules). A line starting with `makor(`
    that fails to match our regex is routed to `unsupported` — silent
    drop of provenance would violate the "unsupported is a signal"
    contract (H2, review 2026-04-21).
    """
    makor_rows: list[dict[str, Any]] = []
    madrega_rows: list[dict[str, Any]] = []
    for lp in sorted(ONTOLOGY_ROOT.rglob("*.lp")):
        rel = lp.relative_to(REPO_ROOT)
        for line_no, line in _iter_source_lines(lp):
            if m := MAKOR_RE.match(line):
                rule, kind, ref = m.group(1), m.group(2), m.group(3)
                makor_rows.append(
                    {
                        "rule": rule,
                        "kind": kind,
                        "ref": ref,
                        "source": f'{kind}("{ref}")',
                        "prov": _prov(lp, line_no, "makor"),
                    }
                )
                continue
            if MAKOR_LINE_RE.match(line):
                unsupported.append(f"{rel}:{line_no}:{line}")
                continue
            if m := MADREGA_RE.match(line):
                madrega_rows.append(
                    {
                        "rule": m.group(1),
                        "level": m.group(2),
                        "prov": _prov(lp, line_no, "madrega"),
                    }
                )
                continue
    makor_rows.sort(key=lambda r: (r["rule"], r["kind"], r["ref"]))
    madrega_rows.sort(key=lambda r: (r["rule"], r["level"]))
    return makor_rows, madrega_rows


def _commit_sha() -> str:
    try:
        r = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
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


def _ground_base_layer() -> dict[str, Any] | None:
    """Invoke the clingo-grounding helper. Returns ``None`` if the
    ``mistaber`` CLI is not on PATH — the snapshot still builds, just
    without the grounded layer; audits will see ``grounded.available =
    false`` and classify appropriately rather than silently assume
    zero counts. We import lazily so the extractor keeps working in
    environments without the CLI (e.g. docs-only CI jobs)."""
    try:
        from tools.lean_audit.clingo_ground import ground_all, to_dict
    except Exception as e:  # pragma: no cover — only hit on import-time breakage
        return {"available": False, "reason": f"import failed: {e}"}
    try:
        res = ground_all()
    except RuntimeError as e:
        return {"available": False, "reason": str(e)}
    result = to_dict(res)
    result["available"] = True
    return result


def _ground_scenario_catalog() -> list[dict[str, Any]]:
    """Run the pinned scenario catalog through ``mistaber analyze``
    and return per-scenario rows. Always returns a list — a failed
    scenario row is ``{status: "failed", ...}``, NOT added to the
    ``unsupported`` bucket (failure semantics are kept distinct per
    the review 2026-04-21 contract)."""
    try:
        from tools.lean_audit.scenario_ground import (
            ground_catalog,
        )
        from tools.lean_audit.scenario_ground import (
            to_dict as _sc_to_dict,
        )
    except Exception as e:  # pragma: no cover
        # If the scenario module can't even import, record that as a
        # single catalog-level failure so the strict gate trips.
        return [
            {
                "id": "<import-error>",
                "world": "",
                "path": "",
                "status": "failed",
                "duration_ms": 0,
                "holds": [],
                "holds_via": [],
                "holds_via_rule": [],
                "derives": [],
                "safek": [],
                "error_kind": "import-error",
                "error_message": str(e),
            }
        ]
    results = ground_catalog()
    return [_sc_to_dict(r) for r in results]


def _compute_level_assignment(
    worlds: list[dict[str, Any]], edges: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Compute a topological level for each world: level 0 for worlds
    with no outgoing edges, otherwise `1 + max(level(parents))`.
    Iterates until stable (at most `len(worlds)` rounds for a DAG).

    This feeds the Lean bridge theorem `snapshot_yields_acyclic_graph`.
    The Lean side decidably re-checks the descent invariant; if any
    edge fails `level(parent) < level(child)` the witness construction
    fails and the theorem's hypothesis is not discharged.

    Deterministic: output rows sorted by world name; a world that's
    declared but has no edges is assigned level 0.
    """
    world_names = sorted({str(w["name"]) for w in worlds})
    parents_of: dict[str, list[str]] = {w: [] for w in world_names}
    for e in edges:
        child = str(e["child"])
        parent = str(e["parent"])
        parents_of.setdefault(child, []).append(parent)
        parents_of.setdefault(parent, parents_of.get(parent, []))
    level: dict[str, int] = {w: 0 for w in parents_of}
    # Iterate to fixpoint. For a DAG of N worlds, level is bounded by
    # N so 2*N rounds is generous.
    for _ in range(2 * len(parents_of) + 1):
        changed = False
        for w, ps in parents_of.items():
            new_level = 0 if not ps else 1 + max(level.get(p, 0) for p in ps)
            if level[w] != new_level:
                level[w] = new_level
                changed = True
        if not changed:
            break
    return [{"world": w, "level": level[w]} for w in sorted(level)]


def build_snapshot(*, ground: bool = True) -> dict[str, Any]:
    """Build the full snapshot.

    ``ground=True`` (default) adds a ``grounded`` section populated by
    invoking ``mistaber query`` on the base-grounded predicates. Tests
    can pass ``ground=False`` to exercise the flat-fact layer in
    isolation (the CLI dependency is otherwise a hidden requirement in
    every extractor test).
    """
    unsupported: list[str] = []
    worlds, edges = _extract_accessibility(unsupported)
    rules, scopes, overrides = _extract_priorities(unsupported)
    safek_cases = _extract_safek(unsupported)
    makor_rows, madrega_rows = _extract_provenance(unsupported)
    # M7 Phase 7C Task 7C.2: attach per-rule `source_chain` projections
    # from the top-level makor + madrega tables. The Lean bridge's
    # `derivation_preserves_source` theorem consumes these fields via
    # `RRule.sourceChain`.
    _attach_source_chains(rules, makor_rows, madrega_rows)

    grounded = _ground_base_layer() if ground else {"available": False, "reason": "ground=False"}
    scenarios = _ground_scenario_catalog() if ground else []
    level_assignment = _compute_level_assignment(worlds, edges)
    # Milestone 4: typed normalization of scenario-level grounded atoms.
    # Adds `holds_typed`, `holds_via_typed`, `derives_typed`,
    # `safek_typed`, `normalization_counts`, and
    # `normalization_unsupported` to each scenario row. Raw atom lists
    # are retained here for the count-preservation strict gate; the
    # Lean side (milestone 4 Phase B) consumes only the typed fields.
    from tools.lean_audit.atom_normalize import normalize_scenario

    for sc in scenarios:
        typed = normalize_scenario(
            scenario_id=sc.get("id", ""),
            scenario_world=sc.get("world", ""),
            raw_holds=sc.get("holds", []),
            raw_holds_via=sc.get("holds_via", []),
            raw_holds_via_rule=sc.get("holds_via_rule", []),
            raw_derives=sc.get("derives", []),
            raw_safek=sc.get("safek", []),
            rules=rules,
            scopes=scopes,
            # Milestone 6 Phase B (Task 6): feed the derives body-
            # witness antecedent buckets into normalization so
            # accepted derives rows can carry a typed `body_witness`.
            raw_policy=sc.get("policy", []),
            raw_madrega_of_safek=sc.get("madrega_of_safek", []),
            raw_unresolved_safek=sc.get("unresolved_safek", []),
            # M7 Phase 7A: universal-producer body-witness evidence
            # channel — `active_in_world/2` + `rule_conditions_met/1`
            # on the scenario atoms feed the `.activeRuleConditions`
            # arm in `_normalize_derives`.
            raw_active_in_world=sc.get("active_in_world", []),
            raw_rule_conditions_met=sc.get("rule_conditions_met", []),
        )
        sc.update(typed)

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
        "grounded": grounded,
        "level_assignment": level_assignment,
        "scenarios": scenarios,
        "unsupported": sorted(set(unsupported)),
    }
    payload["snapshot_hash"] = _compute_hash(payload)
    return payload


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out",
        type=Path,
        default=SNAPSHOT_OUT,
        help="Output path (default: lean/snapshot/snapshot.json)",
    )
    ap.add_argument(
        "--verify-deterministic",
        action="store_true",
        help="Extract twice and fail if output differs.",
    )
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
