"""Tests for ontology graph resolvers."""

import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

# Set a dummy JWT secret before any dashboard imports trigger security.py
os.environ.setdefault("JWT_SECRET_KEY", "test-only-key-" + "x" * 32)


@pytest.fixture
def temp_ontology_setup():
    """Create temporary ontology and mock extractor path."""
    with tempfile.TemporaryDirectory() as tmpdir:
        base_path = Path(tmpdir)
        schema_dir = base_path / "schema"
        schema_dir.mkdir()

        # Generate meta.lp from base.yaml
        from mistaber.viz.generate_meta import generate_meta_lp, load_vocabulary

        vocab = load_vocabulary()
        content = generate_meta_lp(vocab)
        (base_path / "meta.lp").write_text(content)

        # Create empty schema files
        (schema_dir / "sorts.lp").write_text("")
        (schema_dir / "constraints.lp").write_text("")
        (schema_dir / "disjointness.lp").write_text("")

        yield base_path


def test_get_ontology_graph(temp_ontology_setup):
    """Test get_ontology_graph resolver."""
    from mistaber.viz.extractor import OntologyExtractor

    # Patch the extractor to use our temp directory
    with patch.object(
        OntologyExtractor,
        "__init__",
        lambda self, base_path=None: (
            setattr(self, "base_path", temp_ontology_setup)
            or setattr(self, "_cache", None)
            or setattr(self, "_cache_mtime", {})
            or setattr(
                self,
                "_asp_files",
                [
                    temp_ontology_setup / "meta.lp",
                    temp_ontology_setup / "schema" / "sorts.lp",
                    temp_ontology_setup / "schema" / "constraints.lp",
                    temp_ontology_setup / "schema" / "disjointness.lp",
                ],
            )
        ),
    ):
        # Import after patching
        sys.path.insert(0, str(Path(__file__).parents[2] / "dashboard" / "backend"))
        try:
            from app.graphql.resolvers.ontology import get_ontology_graph

            graph = get_ontology_graph()

            assert graph is not None
            assert graph.statistics.sort_count > 0
            assert graph.statistics.predicate_count > 0
            assert len(graph.sorts) > 0
            assert len(graph.predicates) > 0
        finally:
            sys.path.pop(0)


def test_get_ontology_sort(temp_ontology_setup):
    """Test get_ontology_sort resolver."""
    from mistaber.viz.extractor import OntologyExtractor

    with patch.object(
        OntologyExtractor,
        "__init__",
        lambda self, base_path=None: (
            setattr(self, "base_path", temp_ontology_setup)
            or setattr(self, "_cache", None)
            or setattr(self, "_cache_mtime", {})
            or setattr(
                self,
                "_asp_files",
                [
                    temp_ontology_setup / "meta.lp",
                    temp_ontology_setup / "schema" / "sorts.lp",
                    temp_ontology_setup / "schema" / "constraints.lp",
                    temp_ontology_setup / "schema" / "disjointness.lp",
                ],
            )
        ),
    ):
        sys.path.insert(0, str(Path(__file__).parents[2] / "dashboard" / "backend"))
        try:
            from app.graphql.resolvers.ontology import get_ontology_sort

            # Test existing sort
            food = get_ontology_sort("food")
            assert food is not None
            assert food.name == "food"
            assert food.domain == "physical"

            # Test non-existent sort
            nonexistent = get_ontology_sort("nonexistent")
            assert nonexistent is None
        finally:
            sys.path.pop(0)


def test_get_ontology_predicate_node(temp_ontology_setup):
    """Test get_ontology_predicate_node resolver."""
    from mistaber.viz.extractor import OntologyExtractor

    with patch.object(
        OntologyExtractor,
        "__init__",
        lambda self, base_path=None: (
            setattr(self, "base_path", temp_ontology_setup)
            or setattr(self, "_cache", None)
            or setattr(self, "_cache_mtime", {})
            or setattr(
                self,
                "_asp_files",
                [
                    temp_ontology_setup / "meta.lp",
                    temp_ontology_setup / "schema" / "sorts.lp",
                    temp_ontology_setup / "schema" / "constraints.lp",
                    temp_ontology_setup / "schema" / "disjointness.lp",
                ],
            )
        ),
    ):
        sys.path.insert(0, str(Path(__file__).parents[2] / "dashboard" / "backend"))
        try:
            from app.graphql.resolvers.ontology import get_ontology_predicate_node

            # Test existing predicate
            food_cat = get_ontology_predicate_node("food_cat")
            assert food_cat is not None
            assert food_cat.name == "food_cat"
            assert food_cat.arity == 2

            # Test non-existent predicate
            nonexistent = get_ontology_predicate_node("nonexistent")
            assert nonexistent is None
        finally:
            sys.path.pop(0)


def test_ontology_graph_types():
    """Test that ontology graph types are properly structured."""
    sys.path.insert(0, str(Path(__file__).parents[2] / "dashboard" / "backend"))
    try:
        from app.graphql.types.ontology import (
            OntologyStatistics,
            PredicateNodeGQL,
            SortNode,
        )

        # Test SortNode
        sort = SortNode(
            id="sort_food",
            name="food",
            domain="physical",
        )
        assert sort.id == "sort_food"
        assert sort.cwa is True  # Default

        # Test PredicateNodeGQL
        pred = PredicateNodeGQL(
            id="pred_food_cat",
            name="food_cat",
            arity=2,
            signature=["food", "food_category"],
        )
        assert pred.domain_sort() == "food"
        assert pred.range_sorts() == ["food_category"]

        # Test OntologyStatistics
        stats = OntologyStatistics(
            sort_count=10,
            predicate_count=20,
            enum_type_count=5,
            enum_value_count=50,
            constraint_count=2,
            edge_count=100,
        )
        assert stats.sort_count == 10
    finally:
        sys.path.pop(0)
