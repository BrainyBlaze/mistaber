"""Determinism + schema + regression tests for the Lean audit extractor.

Regression coverage:
  * H1 (review 2026-04-21) — `accessible/2` facts live in individual
    world modules, not only in `kripke_rules.lp`. A broken extractor
    would return edges=0; we pin the exact set.
  * H2 (review 2026-04-21) — `makor/2` source term is
    `kind("ref")`, not a bare `"ref"`, and the rule id may be
    `interpretation(agent, rule_id)`. A broken extractor would return
    makor=0 and silently drop every makor line. We pin row counts,
    the structured-source shape, and routing of non-matching lines.
"""

from __future__ import annotations

import re

from tools.lean_audit.extract_snapshot import (
    ONTOLOGY_ROOT,
    _canonical_json,
    build_snapshot,
)


def test_snapshot_is_deterministic() -> None:
    """Same repo state ⇒ byte-identical canonical JSON."""
    a = _canonical_json(build_snapshot())
    b = _canonical_json(build_snapshot())
    assert a == b, "two consecutive extractions disagreed"


def test_snapshot_has_required_top_level_keys() -> None:
    s = build_snapshot()
    for k in (
        "commit_sha",
        "snapshot_hash",
        "worlds",
        "edges",
        "rules",
        "scopes",
        "overrides",
        "makor",
        "madrega",
        "safek_cases",
        "unsupported",
    ):
        assert k in s, f"missing key: {k}"


def test_unsupported_entries_are_strings() -> None:
    s = build_snapshot()
    assert all(isinstance(x, str) for x in s["unsupported"])


def test_every_world_has_provenance() -> None:
    s = build_snapshot()
    for w in s["worlds"]:
        assert "prov" in w
        p = w["prov"]
        for field in ("source_file", "source_line", "phase"):
            assert field in p, f"world {w['name']!r} missing prov.{field}"


def test_worlds_are_sorted() -> None:
    s = build_snapshot()
    names = [w["name"] for w in s["worlds"]]
    assert names == sorted(names), "worlds not emitted in sorted order"


def test_snapshot_hash_is_64_hex() -> None:
    s = build_snapshot()
    h = s["snapshot_hash"]
    assert isinstance(h, str)
    assert len(h) == 64, f"expected 64-char SHA-256 hex, got {len(h)}"
    int(h, 16)  # raises if not hex


def test_report_json_matches_known_status_keys() -> None:
    """The Markdown + JSON report emitter uses a fixed set of status
    keys. If a new status is added without updating the generator, this
    test catches it at the source."""
    from tools.lean_audit.generate_report import STATUS_KEYS

    assert set(STATUS_KEYS) == {
        "proved",
        "refuted",
        "underspecified",
        "artifact-mismatch",
        "blocked-by-bridge",
        "deferred",
    }


# --- Regression tests for review 2026-04-21 findings ------------------------


def test_h1_accessibility_edges_extracted_from_world_modules() -> None:
    """REGRESSION for H1: the 9 real `accessible/2` facts live in
    individual `worlds/*.lp` modules, not only in kripke_rules.lp. A
    narrow extractor that only scans kripke_rules.lp returns edges=0;
    this test pins the exact set so regression is loud."""
    s = build_snapshot()
    edge_pairs = {(e["child"], e["parent"]) for e in s["edges"]}
    expected = {
        ("ashk_ah", "gra"),
        ("ashk_ah", "rema"),
        ("ashk_mb", "rema"),
        ("bach", "mechaber"),
        ("gra", "base"),
        ("mechaber", "base"),
        ("minhag_ashk_fish_dairy", "mechaber"),
        ("rema", "base"),
        ("sefardi_yo", "mechaber"),
    }
    assert edge_pairs == expected, (
        f"accessibility extraction regressed. "
        f"missing: {sorted(expected - edge_pairs)} "
        f"extra: {sorted(edge_pairs - expected)}"
    )
    # Every edge carries provenance back to the file it was extracted from,
    # and that file lives under `mistaber/ontology/worlds/`.
    for e in s["edges"]:
        assert e["prov"]["source_file"].startswith("mistaber/ontology/worlds/"), (
            f"edge {e['child']}→{e['parent']} provenance points outside worlds/: "
            f"{e['prov']['source_file']}"
        )


def test_h2_makor_uses_structured_source_and_interpretation_rules() -> None:
    """REGRESSION for H2: the real `makor/2` shape is
    `kind("ref")`, not a bare string, and the rule argument may be
    `interpretation(agent, rule_id)`. A narrow extractor that only
    accepts `makor(rule, "string")` drops every real makor fact."""
    s = build_snapshot()
    assert len(s["makor"]) > 0, "makor extraction regressed to zero rows"
    assert len(s["makor"]) >= 100, (
        f"makor extraction undershot: got {len(s['makor'])} rows, "
        f"expected ≥100 — the ontology has roughly 150 makor facts"
    )

    # Every row carries the structured kind/ref decomposition.
    for m in s["makor"]:
        for field in ("rule", "kind", "ref", "source", "prov"):
            assert field in m, f"makor row missing field {field!r}: {m}"
        # `source` must round-trip the kind/ref pair.
        assert m["source"] == f'{m["kind"]}("{m["ref"]}")', (
            f"makor source not canonical: {m['source']!r} vs kind={m['kind']!r} ref={m['ref']!r}"
        )

    # At least one canonical repo-verified row is present (spot check).
    canonical = {
        "rule": "r_bb_beheima_achiila",
        "kind": "sa",
        "ref": "yd:87:1",
    }
    hits = [m for m in s["makor"] if all(m[k] == v for k, v in canonical.items())]
    assert hits, f"expected a row matching {canonical}, none found"

    # Interpretation-wrapped rules must come through verbatim.
    interp_rules = [m for m in s["makor"] if m["rule"].startswith("interpretation(")]
    assert interp_rules, (
        "no interpretation(agent, rule_id) makor rows found — "
        "the makor regex is not accepting compound rule ids"
    )
    # A known interpretation row spot check.
    assert any(
        m["rule"] == "interpretation(shach, r_bb_dag_sakana)"
        and m["kind"] == "shach"
        and m["ref"] == "yd:87:5"
        for m in interp_rules
    ), "canonical Shach interpretation makor row missing"


def test_h2_malformed_makor_routes_to_unsupported() -> None:
    """REGRESSION for H2: any `makor(...)` line that fails to match
    the supported regex MUST be added to `unsupported` rather than
    silently dropped. Under normal repo state this count is zero; the
    guarantee is that no makor-looking line passes through invisibly."""
    s = build_snapshot()
    # Count unsupported lines whose content starts with `makor(`.
    makor_prefix_unsupported = [
        u for u in s["unsupported"] if ":makor(" in u or u.lstrip().startswith("makor(")
    ]
    # Zero today because every makor fact in the repo is well-formed.
    # The contract this test enforces is that the MAKOR_LINE_RE routing
    # path still exists — if someone removes it and the repo grows a
    # malformed makor line, the test would still fail loudly because
    # the count of extracted makor rows wouldn't match the count of
    # `makor(` lines in the repo. We codify that invariant here.
    repo_makor_lines = 0
    for lp in ONTOLOGY_ROOT.rglob("*.lp"):
        for line in lp.read_text(encoding="utf-8").splitlines():
            if re.match(r"^\s*makor\(", line):
                repo_makor_lines += 1
    matched = len(s["makor"])
    assert matched + len(makor_prefix_unsupported) == repo_makor_lines, (
        f"makor accounting mismatch: repo has {repo_makor_lines} makor lines, "
        f"extractor matched {matched}, unsupported bucket has "
        f"{len(makor_prefix_unsupported)} — some makor lines are being silently dropped"
    )


# --- Regression tests for grounded-reflection milestone --------------------


def test_grounded_layer_present_and_available() -> None:
    """Grounded-reflection regression. CLI bump or pattern drift shows up here."""
    s = build_snapshot()
    assert "grounded" in s, "snapshot missing `grounded` top-level key"
    g = s["grounded"]
    assert g["available"] is True, f"grounded layer not available: {g.get('reason', '<no reason>')}"
    atoms = g["atoms"]
    assert len(atoms["accessible"]) == 9, (
        f"grounded accessible count regressed: {len(atoms['accessible'])}"
    )
    assert len(atoms["active_in_world"]) >= 200, (
        f"grounded active_in_world undershot: {len(atoms['active_in_world'])}"
    )
    assert len(atoms["scope"]) >= 50, f"grounded scope undershot: {len(atoms['scope'])}"


def test_grounded_accessible_matches_flat_fact_edges() -> None:
    """Dual-channel sanity — grounding and flat-fact extraction must agree on edges."""
    s = build_snapshot()
    flat = {(e["child"], e["parent"]) for e in s["edges"]}
    grounded = {(a["C"], a["P"]) for a in s["grounded"]["atoms"]["accessible"]}
    assert flat == grounded, (
        f"grounding vs flat-fact extraction disagree on accessibility:"
        f" only-flat={sorted(flat - grounded)} only-grounded={sorted(grounded - flat)}"
    )


def test_snapshot_determinism_includes_grounded_layer() -> None:
    a = _canonical_json(build_snapshot())
    b = _canonical_json(build_snapshot())
    assert a == b, "snapshot with grounded layer is not deterministic"


def test_snapshot_without_grounding_still_builds() -> None:
    s = build_snapshot(ground=False)
    assert s["grounded"]["available"] is False
    for k in ("worlds", "edges", "makor", "madrega", "unsupported"):
        assert k in s, f"missing key {k!r} when ground=False"


# --- Level assignment + descent invariant (review 2026-04-21 step 3) --------


def test_level_assignment_present_and_covers_all_worlds() -> None:
    """The snapshot's `level_assignment` section must carry one entry
    per world in the snapshot's `worlds` list. The Lean bridge
    theorem `snapshot_yields_acyclic_graph` consumes this field."""
    s = build_snapshot()
    assert "level_assignment" in s, "snapshot missing `level_assignment` key"
    assigned = {row["world"] for row in s["level_assignment"]}
    worlds = {w["name"] for w in s["worlds"]}
    assert assigned >= worlds, f"level_assignment missing worlds: {worlds - assigned}"


def test_level_assignment_satisfies_descent_invariant() -> None:
    """Every edge `child → parent` must have `level(parent) <
    level(child)`. This is the invariant that discharges the Lean
    bridge theorem. If this test fails, `descentHolds s` on the Lean
    side returns false and the acyclicity proof's hypothesis is not
    satisfied — a real bug, not a test issue."""
    s = build_snapshot()
    level = {row["world"]: row["level"] for row in s["level_assignment"]}
    for e in s["edges"]:
        child_level = level.get(e["child"])
        parent_level = level.get(e["parent"])
        assert child_level is not None, f"edge {e} references unlevelled child"
        assert parent_level is not None, f"edge {e} references unlevelled parent"
        assert parent_level < child_level, (
            f"descent invariant violated: edge {e['child']}→{e['parent']} "
            f"has child.level={child_level} parent.level={parent_level}"
        )


def test_level_assignment_is_deterministic() -> None:
    """Level computation must not drift between runs of the same repo."""
    s1 = build_snapshot()
    s2 = build_snapshot()
    assert s1["level_assignment"] == s2["level_assignment"], (
        "level_assignment not deterministic across runs"
    )
