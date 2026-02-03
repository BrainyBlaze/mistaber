"""Tests for extractor.py."""

import json
import tempfile
import time
from pathlib import Path

import pytest

from mistaber.viz.extractor import OntologyExtractor
from mistaber.viz.generate_meta import generate_meta_lp, load_vocabulary


@pytest.fixture
def temp_ontology_dir():
    """Create a temporary ontology directory with meta.lp."""
    with tempfile.TemporaryDirectory() as tmpdir:
        base_path = Path(tmpdir)
        schema_dir = base_path / "schema"
        schema_dir.mkdir()

        # Generate meta.lp from base.yaml
        vocab = load_vocabulary()
        content = generate_meta_lp(vocab)
        (base_path / "meta.lp").write_text(content)

        # Create empty schema files (extractor checks for them)
        (schema_dir / "sorts.lp").write_text("")
        (schema_dir / "constraints.lp").write_text("")
        (schema_dir / "disjointness.lp").write_text("")

        yield base_path


def test_extract_sorts(temp_ontology_dir):
    """Extracted sorts match base.yaml."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph = extractor.extract()

    vocab = load_vocabulary()
    expected_sort_names = {
        s["name"] if isinstance(s, dict) else s
        for s in vocab["sorts"]
    }

    actual_sort_names = {s.name for s in graph.sorts}
    assert actual_sort_names == expected_sort_names


def test_extract_sorts_have_domains(temp_ontology_dir):
    """Extracted sorts have correct domain values."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph = extractor.extract()

    # Find food sort (should be physical)
    food_sort = next((s for s in graph.sorts if s.name == "food"), None)
    assert food_sort is not None
    assert food_sort.domain == "physical"

    # Find issue sort (should be normative)
    issue_sort = next((s for s in graph.sorts if s.name == "issue"), None)
    assert issue_sort is not None
    assert issue_sort.domain == "normative"


def test_extract_predicates(temp_ontology_dir):
    """Predicate arity and signature are correct."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph = extractor.extract()

    vocab = load_vocabulary()
    expected_pred_names = {p["name"] for p in vocab["predicates"]}

    actual_pred_names = {p.name for p in graph.predicates}
    assert actual_pred_names == expected_pred_names

    # Check a specific predicate
    food_cat = next((p for p in graph.predicates if p.name == "food_cat"), None)
    assert food_cat is not None
    assert food_cat.arity == 2
    assert food_cat.signature == ["food", "food_category"]


def test_extract_enums(temp_ontology_dir):
    """Enum values match base.yaml."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph = extractor.extract()

    vocab = load_vocabulary()

    for enum_name, expected_values in vocab["enumerations"].items():
        enum_node = next((e for e in graph.enums if e.name == enum_name), None)
        assert enum_node is not None, f"Missing enum: {enum_name}"
        assert set(enum_node.values) == set(expected_values)


def test_extract_edges(temp_ontology_dir):
    """Edges created for domain/range relationships."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph = extractor.extract()

    # Should have predicate edges
    predicate_edges = [e for e in graph.edges if e.edge_type == "predicate"]
    assert len(predicate_edges) > 0

    # Check food_cat edges: food -> pred_food_cat -> food_category
    food_to_pred = next(
        (e for e in predicate_edges
         if e.source == "sort_food" and e.target == "pred_food_cat"),
        None
    )
    assert food_to_pred is not None

    pred_to_category = next(
        (e for e in predicate_edges
         if e.source == "pred_food_cat" and e.target == "sort_food_category"),
        None
    )
    assert pred_to_category is not None


def test_extract_ordering_edges(temp_ontology_dir):
    """Ordering edges are self-loops with labels."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph = extractor.extract()

    ordering_edges = [e for e in graph.edges if e.edge_type == "ordering"]
    assert len(ordering_edges) == 2  # madrega_type and stringency_level

    madrega_edge = next(
        (e for e in ordering_edges if "madrega" in e.label),
        None
    )
    assert madrega_edge is not None
    assert madrega_edge.source == madrega_edge.target  # Self-loop


def test_extract_viz_hints(temp_ontology_dir):
    """viz_hint atoms populate viz_hints dict."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph = extractor.extract()

    # viz_hints keyed by "elementtype_elementname"
    assert "sort_food" in graph.viz_hints
    assert graph.viz_hints["sort_food"]["color"] == "#aaccff"

    assert "sort_issue" in graph.viz_hints
    assert graph.viz_hints["sort_issue"]["color"] == "#c4e0a5"


def test_statistics(temp_ontology_dir):
    """Statistics are correctly calculated."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph = extractor.extract()

    assert graph.statistics.sort_count == len(graph.sorts)
    assert graph.statistics.predicate_count == len(graph.predicates)
    assert graph.statistics.enum_type_count == len(graph.enums)
    assert graph.statistics.edge_count == len(graph.edges)


def test_cache(temp_ontology_dir):
    """Cache returns same object on subsequent calls."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph1 = extractor.extract()
    graph2 = extractor.extract()

    assert graph1 is graph2  # Same object (cached)


def test_cache_invalidation(temp_ontology_dir):
    """Cache invalidates when files change."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph1 = extractor.extract()

    # Modify meta.lp
    time.sleep(0.1)  # Ensure mtime changes
    meta_path = temp_ontology_dir / "meta.lp"
    content = meta_path.read_text()
    meta_path.write_text(content + "\n% Modified")

    graph2 = extractor.extract()
    assert graph1 is not graph2  # Different object (cache invalidated)


def test_invalidate_cache(temp_ontology_dir):
    """Manual cache invalidation works."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    graph1 = extractor.extract()

    extractor.invalidate_cache()

    graph2 = extractor.extract()
    assert graph1 is not graph2


def test_to_json(temp_ontology_dir):
    """JSON serialization works."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)
    json_str = extractor.to_json()

    data = json.loads(json_str)
    assert "sorts" in data
    assert "predicates" in data
    assert "enums" in data
    assert "edges" in data
    assert "statistics" in data
    assert "viz_hints" in data


def test_get_sort(temp_ontology_dir):
    """get_sort returns correct sort or None."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)

    food = extractor.get_sort("food")
    assert food is not None
    assert food.name == "food"
    assert food.domain == "physical"

    nonexistent = extractor.get_sort("nonexistent")
    assert nonexistent is None


def test_get_predicate(temp_ontology_dir):
    """get_predicate returns correct predicate or None."""
    extractor = OntologyExtractor(base_path=temp_ontology_dir)

    food_cat = extractor.get_predicate("food_cat")
    assert food_cat is not None
    assert food_cat.name == "food_cat"
    assert food_cat.arity == 2

    nonexistent = extractor.get_predicate("nonexistent")
    assert nonexistent is None
