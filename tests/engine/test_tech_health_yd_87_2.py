"""Per-seif tech-health overlay for YD 87:2.

Seif 87:2 is a metadata-only seif (scope-expansion declarative facts, no @rule blocks).
ED-87-2-001: modeled as meta-rule scope-expansion, not new asserts().
ED-87-2-003: no madrega on new atoms — definitional rule only.
"""

from __future__ import annotations

from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_HLL = PROJECT_ROOT / "mistaber" / "dsl" / "corpus" / "yd_87" / "seif_2.hll"
COMPILED_LP = PROJECT_ROOT / "mistaber" / "ontology" / "corpus" / "yd_87" / "seif_2.lp"


def test_production_hll_source_exists() -> None:
    assert SOURCE_HLL.exists(), f"Missing production HLL source: {SOURCE_HLL}"


def test_compiled_lp_output_exists() -> None:
    assert COMPILED_LP.exists(), f"Missing compiled ontology output: {COMPILED_LP}"


def test_seif_2_no_rule_blocks_per_ed_87_2_001() -> None:
    """Seif 87:2 must have NO @rule blocks — it is metadata-only per ED-87-2-001."""
    text = SOURCE_HLL.read_text(encoding="utf-8")
    assert "@rule(" not in text, (
        "seif_2.hll must not contain @rule blocks (ED-87-2-001: scope-expansion "
        "metadata only, not new normative asserts)"
    )


def test_seif_2_encoding_notes_reference_decisions() -> None:
    """All @encoding_note entries in seif_2 must reference ED-87-2-xxx decision IDs."""
    text = SOURCE_HLL.read_text(encoding="utf-8")
    notes = [line for line in text.splitlines() if "@encoding_note(" in line]
    assert notes, "Expected @encoding_note entries in seif_2.hll"
    for note in notes:
        assert "ED-87-2-" in note, (
            f"@encoding_note must reference an ED-87-2-xxx decision ID: {note!r}"
        )


def test_seif_2_vocabulary_declarations_present() -> None:
    """Key predicates must have @declare directives."""
    text = SOURCE_HLL.read_text(encoding="utf-8")
    required = [
        "is_beheima_species",
        "chalav_source_unrestricted",
        "hermeneutic_principle_applied",
        "scope_expansion_source",
        "bb_d_oraita_basar_scope",
        "bb_d_oraita_excludes",
    ]
    for pred in required:
        assert f"@declare({pred}," in text or f"@declare({pred} " in text, (
            f"Missing @declare for predicate: {pred}"
        )


def test_seif_2_beheima_species_enum_complete() -> None:
    """The beheima_species enum must contain exactly {cow, sheep, goat}."""
    text = SOURCE_HLL.read_text(encoding="utf-8")
    assert "@enum(beheima_species, [cow, sheep, goat])" in text, (
        "beheima_species enum must enumerate cow, sheep, goat (Chullin 113b)"
    )


def test_seif_2_scope_expansion_sources_in_compiled() -> None:
    """Compiled seif_2.lp must contain all 9 scope_expansion_source atoms."""
    text = COMPILED_LP.read_text(encoding="utf-8")
    expected_sources = [
        'sa("yd:87:2")',
        'tur("yd:87")',
        'rambam("ma:9:3")',
        'gemara("chullin:113b")',
        'gemara("chullin:114a")',
        'mishnah("chullin:8:1")',
        'torah("shemot:23:19")',
        'torah("shemot:34:26")',
        'torah("devarim:14:21")',
    ]
    for src in expected_sources:
        # Compiler may emit with or without space after comma
        found = (
            f"scope_expansion_source(r_yd87_2_scope_expansion,{src})" in text
            or f"scope_expansion_source(r_yd87_2_scope_expansion, {src})" in text
        )
        assert found, f"Missing scope_expansion_source atom for: {src}"


def test_seif_2_hermeneutic_principle_in_compiled() -> None:
    """Compiled output must contain the hermeneutic_principle_applied ground fact."""
    text = COMPILED_LP.read_text(encoding="utf-8")
    # Compiler may emit with or without space after comma
    found = (
        "hermeneutic_principle_applied(r_yd87_2_scope_expansion,dibber_hakatuv_bahoveh)" in text
        or "hermeneutic_principle_applied(r_yd87_2_scope_expansion, dibber_hakatuv_bahoveh)" in text
    )
    assert found, "Missing hermeneutic_principle_applied ground fact in compiled output"


def test_seif_2_chalav_source_unrestricted_in_compiled() -> None:
    """chalav_source_unrestricted(chalav) must be in compiled output."""
    text = COMPILED_LP.read_text(encoding="utf-8")
    assert "chalav_source_unrestricted(chalav)" in text


def test_seif_2_boundary_exclusions_in_compiled() -> None:
    """bb_d_oraita_excludes for chaya, of, dag must all be present."""
    text = COMPILED_LP.read_text(encoding="utf-8")
    for category in ["chaya", "of", "dag"]:
        assert f"bb_d_oraita_excludes({category})" in text, (
            f"Missing bb_d_oraita_excludes({category}) boundary fact"
        )


def test_seif_2_no_spurious_asserts_in_compiled() -> None:
    """seif_2.lp must not contain any asserts() atoms — per ED-87-2-001."""
    text = COMPILED_LP.read_text(encoding="utf-8")
    # Only assert-related lines should be the @encoding_note comments, not actual facts
    non_comment_lines = [
        line for line in text.splitlines()
        if "asserts(" in line and not line.strip().startswith("%")
    ]
    assert not non_comment_lines, (
        f"seif_2.lp must not contain asserts() atoms (ED-87-2-001): {non_comment_lines}"
    )
