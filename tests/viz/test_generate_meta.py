"""Tests for generate_meta.py."""

import tempfile
from pathlib import Path

import clingo
import pytest

from mistaber.viz.generate_meta import (
    _parse_sort,
    generate_meta_lp,
    load_vocabulary,
    write_meta_lp,
)


def test_load_vocabulary():
    """Verifies base.yaml loads correctly."""
    vocab = load_vocabulary()
    assert "sorts" in vocab
    assert "predicates" in vocab
    assert "enumerations" in vocab
    assert len(vocab["sorts"]) > 0
    assert len(vocab["predicates"]) > 0


def test_parse_sort_object_format():
    """Parse sort entry with domain."""
    entry = {"name": "food", "domain": "physical"}
    name, domain = _parse_sort(entry)
    assert name == "food"
    assert domain == "physical"


def test_parse_sort_legacy_format():
    """Parse legacy string format."""
    name, domain = _parse_sort("food")
    assert name == "food"
    assert domain == "normative"  # Default


def test_generate_meta_lp_sorts():
    """All sorts from base.yaml appear as domain/2 facts."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    for sort_entry in vocab["sorts"]:
        name, domain = _parse_sort(sort_entry)
        assert f"domain({name}, {domain})." in content


def test_generate_meta_lp_enums():
    """All enumerations generate enum_type/1 and enum_value/2."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    for enum_name, values in vocab["enumerations"].items():
        assert f"enum_type({enum_name})." in content
        for value in values:
            assert f"enum_value({enum_name}, {value})." in content


def test_generate_meta_lp_predicates():
    """Predicates generate predicate_def/4 and predicate_arg/3."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    for pred in vocab["predicates"]:
        name = pred["name"]
        arity = pred["arity"]
        # Check predicate_def exists
        assert f"predicate_def({name}, {arity}," in content
        # Check predicate_arg for each signature element
        for i, sort in enumerate(pred.get("signature", []), 1):
            assert f"predicate_arg({name}, {i}, {sort})." in content


def test_generate_meta_lp_ordering():
    """Ordered sorts get ordering_def facts."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    assert 'ordering_def(madrega_type, "madrega_type_order").' in content
    assert 'ordering_def(stringency_level, "stringency_level_order").' in content


def test_generate_meta_lp_viz_hints():
    """All sorts get viz_hint facts with colors."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    # Check physical sort gets blue
    assert 'viz_hint(food, sort, color, "#aaccff").' in content
    # Check normative sort gets green
    assert 'viz_hint(issue, sort, color, "#c4e0a5").' in content
    # Check classification sort gets yellow
    assert 'viz_hint(food_category, sort, color, "#ffc").' in content


def test_roundtrip():
    """Generated meta.lp can be loaded by clingo without errors."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    ctl = clingo.Control()
    ctl.add("base", [], content)
    ctl.ground([("base", [])])

    # Count atoms to verify it parsed
    atom_count = 0
    with ctl.solve(yield_=True) as handle:
        for model in handle:
            atom_count = len(model.symbols(atoms=True))

    assert atom_count > 0, "No atoms found in model"


def test_write_meta_lp():
    """write_meta_lp creates file at specified path."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "meta.lp"
        result = write_meta_lp(output_path)

        assert result == output_path
        assert output_path.exists()
        content = output_path.read_text()
        assert "META-ONTOLOGY" in content
        assert "domain(" in content
