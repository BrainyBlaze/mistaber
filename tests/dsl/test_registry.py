"""Tests for predicate registry loader."""

from pathlib import Path

import pytest

from mistaber.dsl.vocabulary import Predicate, PredicateRegistry


@pytest.fixture
def registry():
    """Load the registry from base.yaml."""
    base_yaml_path = (
        Path(__file__).parent.parent.parent / "mistaber" / "dsl" / "vocabulary" / "base.yaml"
    )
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


def test_validation_arity_mismatch(tmp_path):
    """Loading fails when arity doesn't match signature length."""
    # Create a malformed YAML with arity 2 but signature of length 1
    malformed_yaml = tmp_path / "malformed.yaml"
    malformed_yaml.write_text("""
sorts:
  - food

predicates:
  - name: bad_predicate
    arity: 2
    signature: [food]
    hebrew: "רע"
    english: "Bad predicate with mismatched arity"
    cwa: true
""")

    # Should raise ValueError with clear message
    with pytest.raises(ValueError) as exc_info:
        PredicateRegistry.load(malformed_yaml)

    assert "bad_predicate" in str(exc_info.value)
    assert "arity 2" in str(exc_info.value)
    assert "signature length 1" in str(exc_info.value)


def test_validation_undefined_sort_in_signature(tmp_path):
    """Loading fails when predicate references undefined sort."""
    # Create a YAML with predicate referencing undefined sort
    malformed_yaml = tmp_path / "malformed.yaml"
    malformed_yaml.write_text("""
sorts:
  - food

predicates:
  - name: bad_predicate
    arity: 2
    signature: [food, undefined_sort]
    hebrew: "רע"
    english: "Bad predicate with undefined sort"
    cwa: true
""")

    # Should raise ValueError with clear message
    with pytest.raises(ValueError) as exc_info:
        PredicateRegistry.load(malformed_yaml)

    assert "bad_predicate" in str(exc_info.value)
    assert "undefined_sort" in str(exc_info.value)
    assert "undefined sort" in str(exc_info.value).lower()


def test_validation_passes_for_valid_registry(registry):
    """Valid registry passes all validation checks."""
    # The fixture loads the actual base.yaml, which should be valid
    # If we get here without exceptions, validation passed
    assert registry is not None
    # Verify we can access predicates
    assert registry.get_predicate("is_food") is not None
