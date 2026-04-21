"""Determinism + schema tests for the Lean audit extractor."""

from __future__ import annotations

from tools.lean_audit.extract_snapshot import _canonical_json, build_snapshot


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
