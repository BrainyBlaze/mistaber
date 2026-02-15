"""Tests for HLL type checker with sort enforcement."""

from pathlib import Path

import pytest

from mistaber.dsl.compiler.parser import HLLParser
from mistaber.dsl.compiler.type_checker import TypeChecker
from mistaber.dsl.vocabulary import PredicateRegistry


@pytest.fixture
def registry():
    """Load the registry from base.yaml."""
    base_yaml_path = (
        Path(__file__).parent.parent.parent / "mistaber" / "dsl" / "vocabulary" / "base.yaml"
    )
    return PredicateRegistry.load(base_yaml_path)


@pytest.fixture
def checker(registry):
    """Create a type checker with loaded registry."""
    return TypeChecker(registry)


@pytest.fixture
def parser():
    """Create an HLL parser."""
    return HLLParser()


def test_valid_predicate(checker, parser):
    """Valid predicate passes type checking."""
    result = parser.parse("is_food(chicken).")
    errors = checker.check(result)
    assert len(errors) == 0


def test_undeclared_predicate(checker, parser):
    """Undeclared predicate generates error."""
    result = parser.parse("undefined_predicate(x).")
    errors = checker.check(result)
    assert len(errors) == 1
    assert "undeclared predicate" in errors[0].message.lower()


def test_arity_mismatch(checker, parser):
    """Arity mismatch generates error."""
    result = parser.parse("food_cat(chicken).")  # Should be arity 2
    errors = checker.check(result)
    assert len(errors) == 1
    assert "arity" in errors[0].message.lower()


def test_missing_makor_for_normative_rule(checker, parser):
    """Normative rules without @makor generate warning."""
    source = """
    @world(base)
    @rule(r_test)
    forbidden(W, achiila, F, ctx_normal) :- food_cat(F, basar).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    makor_warnings = [e for e in errors if "makor" in e.message.lower()]
    assert len(makor_warnings) == 1
    assert "r_test" in makor_warnings[0].message


def test_valid_normative_rule_with_makor(checker, parser):
    """Normative rules with @makor pass type checking."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(W, achiila, F, ctx_normal) :- food_cat(F, basar).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    assert len(errors) == 0


def test_warn_owa_with_negation(checker, parser):
    """Using negation on OWA predicate generates warning."""
    source = """
    derived_fact(F) :- not is_kosher(F).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    # Should have a warning about OWA predicate with negation
    warnings = [e for e in errors if e.severity == "warning"]
    assert len(warnings) >= 1


def test_owa_safe_negation_no_warning(checker, parser):
    """OWA predicate with safe_negation=true does not generate warning."""
    # 'asserts' is cwa=false, safe_negation=true — negation is intentional
    source = """
    derived(Prop, W) :- not asserts(W, Prop), world(W).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    owa_warnings = [e for e in errors if "OWA" in e.message or "unsafe permissiveness" in e.message]
    assert len(owa_warnings) == 0, f"Unexpected OWA warnings: {owa_warnings}"


def test_owa_without_safe_negation_still_warns(checker, parser):
    """OWA predicate without safe_negation=true still generates warning."""
    # 'is_kosher' is cwa=false, safe_negation=false (default)
    source = """
    derived_fact(F) :- not is_kosher(F).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    owa_warnings = [e for e in errors if "unsafe permissiveness" in e.message]
    assert len(owa_warnings) == 1
    assert "is_kosher" in owa_warnings[0].predicate


def test_valid_enumeration_value(checker, parser):
    """Valid enumeration values pass type checking."""
    # achiila is a valid action_type
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(W, achiila, F, ctx_normal) :- food_cat(F, basar), action_type(achiila).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    errors_only = [e for e in errors if e.severity == "error"]
    assert len(errors_only) == 0


def test_invalid_madrega_value(checker, parser):
    """Invalid madrega value in a rule block generates error."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    @madrega(invalid_level)
    forbidden(W, achiila, F, ctx_normal) :- is_food(F).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    errors_only = [e for e in errors if e.severity == "error"]
    assert any("madrega" in e.message.lower() for e in errors_only)
    assert any("r_test" in e.message for e in errors_only)


def test_valid_madrega_value(checker, parser):
    """Valid madrega value passes type checking."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    @madrega(d_oraita)
    forbidden(F) :- is_food(F).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    errors_only = [e for e in errors if e.severity == "error"]
    assert len(errors_only) == 0


def test_invalid_action_type(checker, parser):
    """Invalid action_type value generates warning."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(F) :- is_food(F), action_type(A, invalid_action).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    warnings = [e for e in errors if e.severity == "warning"]
    assert any("action_type" in e.message.lower() for e in warnings)


def test_invalid_context_value(checker, parser):
    """Invalid context value generates warning."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(F) :- is_food(F), context_type(I, invalid_context).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    warnings = [e for e in errors if e.severity == "warning"]
    assert any("context" in e.message.lower() for e in warnings)


def test_variables_not_checked_as_enums(checker, parser):
    """Variables (uppercase) are not checked against enumerations."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(F) :- is_food(F), action_type(A, T), context_type(I, C).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    errors_only = [e for e in errors if e.severity == "error"]
    assert len(errors_only) == 0


def test_multiple_warnings(checker, parser):
    """Multiple warnings are collected and reported."""
    source = """
    @world(base)
    @rule(r_test)
    forbidden(F) :- undefined_pred(F), action_type(A, invalid_action), context_type(I, invalid_context).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    warnings = [e for e in errors if e.severity == "warning"]
    # Should have: missing makor, invalid action_type, invalid context, undeclared predicate
    assert len(warnings) >= 3


def test_valid_food_category_in_fact(checker, parser):
    """Valid food_category in fact passes type checking."""
    result = parser.parse("food_cat(chicken, basar).")
    errors = checker.check(result)
    errors_only = [e for e in errors if e.severity == "error"]
    assert len(errors_only) == 0


def test_invalid_food_category_in_fact(checker, parser):
    """Invalid food_category in fact generates warning."""
    result = parser.parse("food_cat(chicken, invalid_category).")
    errors = checker.check(result)
    warnings = [e for e in errors if e.severity == "warning"]
    assert len(warnings) == 1
    assert "food_category" in warnings[0].message.lower()


def test_rule_with_valid_body(checker, parser):
    """Rule with valid body predicates passes type checking."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(F) :- is_food(F), food_cat(F, basar).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    errors_only = [e for e in errors if e.severity == "error"]
    assert len(errors_only) == 0


def test_rule_with_invalid_body_predicate(checker, parser):
    """Rule with undeclared body predicate generates warning."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(F) :- undefined_pred(F).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    warnings = [e for e in errors if e.severity == "warning"]
    assert any("undeclared predicate" in e.message.lower() for e in warnings)


def test_permitted_predicate_is_normative(checker, parser):
    """The 'permitted' predicate is treated as normative and warns about @makor."""
    source = """
    @world(base)
    @rule(r_test)
    permitted(F) :- food_cat(F, parve).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    warnings = [e for e in errors if e.severity == "warning"]
    assert any("makor" in e.message.lower() for e in warnings)


def test_safek_predicate_is_normative(checker, parser):
    """The 'safek' predicate is treated as normative and warns about @makor."""
    source = """
    @world(base)
    @rule(r_test)
    safek(F) :- is_food(F).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    warnings = [e for e in errors if e.severity == "warning"]
    assert any("makor" in e.message.lower() for e in warnings)


def test_non_normative_rule_without_makor(checker, parser):
    """Non-normative rules don't require @makor."""
    source = """
    @world(base)
    @rule(r_test)
    derived_fact(F) :- is_food(F), food_cat(F, basar).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    errors_only = [e for e in errors if e.severity == "error"]
    # Should not complain about missing makor
    assert not any("makor" in e.message.lower() for e in errors_only)
