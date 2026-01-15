"""Tests for predicate registry loader."""

import pytest
from pathlib import Path
from core.dsl.vocabulary import PredicateRegistry, Predicate, Sort


@pytest.fixture
def registry():
    """Load the registry from base.yaml."""
    base_yaml_path = Path(__file__).parent.parent.parent / "core" / "dsl" / "vocabulary" / "base.yaml"
    return PredicateRegistry.load(base_yaml_path)


def test_load_registry(registry):
    """Registry loads successfully."""
    assert registry is not None
    assert isinstance(registry, PredicateRegistry)
    assert len(registry.get_sorts()) > 0


def test_get_predicate(registry):
    """Can retrieve predicate by name."""
    # Test with a known predicate from base.yaml
    pred = registry.get_predicate("is_food")
    assert pred is not None
    assert isinstance(pred, Predicate)
    assert pred.name == "is_food"
    assert pred.arity == 1


def test_get_nonexistent_predicate(registry):
    """Returns None for unknown predicates."""
    pred = registry.get_predicate("NonexistentPredicate")
    assert pred is None


def test_validate_arity_correct(registry):
    """Validates correct arity."""
    # is_food has arity 1
    assert registry.validate_arity("is_food", 1) is True


def test_validate_arity_incorrect(registry):
    """Rejects wrong arity."""
    # is_food has arity 1, not 2
    assert registry.validate_arity("is_food", 2) is False


def test_is_cwa(registry):
    """Checks CWA flag."""
    # is_food should be CWA (closed world assumption)
    assert registry.is_cwa("is_food") is True
    # Test OWA predicate - is_kosher is OWA
    assert registry.is_owa("is_kosher") is True
    assert registry.is_cwa("is_kosher") is False


def test_get_sorts(registry):
    """Returns all sort names."""
    sorts = registry.get_sorts()
    assert isinstance(sorts, list)
    assert len(sorts) > 0
    # Check for known sorts from base.yaml
    assert "food" in sorts
    assert "time_point" in sorts
    assert "agent" in sorts


def test_is_valid_sort(registry):
    """Validates sort names."""
    assert registry.is_valid_sort("food") is True
    assert registry.is_valid_sort("time_point") is True
    assert registry.is_valid_sort("InvalidSort") is False


def test_get_signature(registry):
    """Gets predicate signature."""
    # is_food(food)
    signature = registry.get_signature("is_food")
    assert signature is not None
    assert isinstance(signature, list)
    assert len(signature) == 1
    assert signature == ["food"]


def test_validate_sorts_correct(registry):
    """Validates matching sorts."""
    # is_food(food) should accept food
    assert registry.validate_sorts("is_food", ["food"]) is True
    # food_cat(food, food_category) should accept food, food_category
    assert registry.validate_sorts("food_cat", ["food", "food_category"]) is True


def test_validate_sorts_incorrect(registry):
    """Rejects mismatched sorts."""
    # is_food(food) should reject time_point
    assert registry.validate_sorts("is_food", ["time_point"]) is False
    # Should also reject wrong number of arguments
    assert registry.validate_sorts("is_food", ["food", "food"]) is False
