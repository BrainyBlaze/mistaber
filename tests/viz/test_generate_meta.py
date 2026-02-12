"""Tests for generate_meta.py."""

import tempfile
from pathlib import Path

import clingo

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
    parsed = _parse_sort(entry)
    assert parsed["name"] == "food"
    assert parsed["domain"] == "physical"


def test_parse_sort_legacy_format():
    """Parse legacy string format."""
    parsed = _parse_sort("food")
    assert parsed["name"] == "food"
    assert parsed["domain"] == "normative"  # Default


def test_generate_meta_lp_sorts():
    """All sorts from base.yaml appear as domain/2 facts."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    for sort_entry in vocab["sorts"]:
        parsed = _parse_sort(sort_entry)
        assert f"domain({parsed['name']}, {parsed['domain']})." in content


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


def test_generate_meta_lp_sort_info():
    """All sorts get sort_info/3 facts with descriptions."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    assert "sort_info(food, physical," in content
    assert "sort_info(vessel, physical," in content


def test_generate_meta_lp_predicate_hebrew():
    """Predicates with hebrew labels get predicate_hebrew/2 facts."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    # is_food has hebrew="מאכל"
    assert 'predicate_hebrew(is_food, "' in content


def test_generate_meta_lp_predicate_mandatory():
    """Mandatory predicates get predicate_mandatory/1 facts."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    # There should be at least one mandatory predicate
    assert "predicate_mandatory(" in content


def test_generate_meta_lp_predicate_derived():
    """Derived predicates get predicate_derived/1 facts."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    assert "predicate_derived(" in content


def test_generate_meta_lp_predicate_notes():
    """Predicates with note field get predicate_encoding_note/2."""
    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)

    # is_food has note="Closed world - only explicitly declared foods exist"
    assert "predicate_encoding_note(is_food," in content


def test_generate_meta_lp_world_metadata():
    """World metadata atoms are generated from worlds section."""
    vocab = {
        "sorts": [],
        "predicates": [],
        "enumerations": {},
        "worlds": [
            {
                "name": "test_world",
                "parents": ["base"],
                "era": "21st_century",
                "endorsement": "active",
                "awareness": ["mechaber", "rema"],
                "encoding_note": "Test world for unit tests",
            }
        ],
    }
    content = generate_meta_lp(vocab)

    assert 'world_era(test_world, "21st_century").' in content
    assert "world_endorsement_mode(test_world, active)." in content
    assert "world_aware_of(test_world, mechaber)." in content
    assert "world_aware_of(test_world, rema)." in content
    assert 'world_encoding_note(test_world, "Test world for unit tests").' in content


def test_generate_meta_lp_world_default_endorsement_skipped():
    """Default endorsement mode is not emitted."""
    vocab = {
        "sorts": [],
        "predicates": [],
        "enumerations": {},
        "worlds": [{"name": "w", "parents": ["base"], "endorsement": "default"}],
    }
    content = generate_meta_lp(vocab)
    assert "world_endorsement_mode" not in content


def test_generate_meta_lp_interpretation_source():
    """Interpretation rules with source_file get interpretation_source/3."""
    vocab = {
        "sorts": [],
        "predicates": [],
        "enumerations": {},
        "interpretations": [
            {
                "commentator": "shach",
                "interprets": "mechaber",
                "rules": [
                    {
                        "rule": "r_bb_dag_sakana",
                        "type": "respecify",
                        "condition": "is_dag(X)",
                        "source_file": "dsl/interpretations/shach.hll",
                    }
                ],
            }
        ],
    }
    content = generate_meta_lp(vocab)

    assert (
        'interpretation_source(shach, r_bb_dag_sakana, "dsl/interpretations/shach.hll").' in content
    )


def test_generate_meta_lp_sort_provenance():
    """Sorts with source_file get sort_source/2 facts."""
    vocab = {
        "sorts": [
            {
                "name": "test_sort",
                "domain": "normative",
                "description": "Test",
                "source_file": "dsl/schema/test.hll",
            }
        ],
        "predicates": [],
        "enumerations": {},
    }
    content = generate_meta_lp(vocab)
    assert 'sort_source(test_sort, "dsl/schema/test.hll").' in content


def test_generate_meta_lp_predicate_provenance():
    """Predicates with source_file get predicate_source/2 facts."""
    vocab = {
        "sorts": [],
        "predicates": [
            {
                "name": "test_pred",
                "arity": 1,
                "signature": ["food"],
                "hebrew": "t",
                "english": "t",
                "cwa": True,
                "source_file": "dsl/base/test.hll",
            }
        ],
        "enumerations": {},
    }
    content = generate_meta_lp(vocab)
    assert 'predicate_source(test_pred, "dsl/base/test.hll").' in content


def test_generate_meta_roundtrip_with_new_atoms():
    """Generated meta.lp with all new atom types still loads in clingo."""
    vocab = {
        "sorts": [
            {"name": "food", "domain": "physical", "description": "Food items"},
        ],
        "predicates": [
            {
                "name": "is_food",
                "arity": 1,
                "signature": ["food"],
                "hebrew": "מאכל",
                "english": "Is food",
                "cwa": True,
                "mandatory": True,
                "derived": False,
                "note": "Test note",
            }
        ],
        "enumerations": {"food_category": ["basar", "chalav", "parve"]},
        "worlds": [
            {
                "name": "test_w",
                "parents": ["base"],
                "era": "modern",
                "endorsement": "active",
                "awareness": ["mechaber"],
            }
        ],
        "interpretations": [
            {
                "commentator": "shach",
                "interprets": "mechaber",
                "rules": [
                    {
                        "rule": "r1",
                        "type": "respecify",
                        "condition": "p(X)",
                        "source_file": "test.hll",
                    }
                ],
            }
        ],
    }
    content = generate_meta_lp(vocab)

    ctl = clingo.Control()
    ctl.add("base", [], content)
    ctl.ground([("base", [])])

    atom_count = 0
    with ctl.solve(yield_=True) as handle:
        for model in handle:
            atom_count = len(model.symbols(atoms=True))

    assert atom_count > 0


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
