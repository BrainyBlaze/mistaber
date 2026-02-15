"""Tests for HLL Normalizer."""

import pytest

from mistaber.dsl.compiler.normalizer import NormalizationError, Normalizer
from mistaber.dsl.compiler.parser import HLLParser


@pytest.fixture
def parser():
    """Create HLL parser instance."""
    return HLLParser()


@pytest.fixture
def normalizer():
    """Create normalizer instance."""
    return Normalizer()


def test_normalize_issur_to_forbidden(normalizer, parser):
    """issur(achiila, X) -> forbidden(W, achiila, X, Ctx)"""
    result = parser.parse("issur(achiila, chicken).")
    normalized = normalizer.normalize(result)
    # Should have expanded issur to forbidden
    assert len(normalized.facts) == 1
    assert normalized.facts[0].predicate == "forbidden"
    assert len(normalized.facts[0].args) == 4  # W, action, food, ctx


def test_normalize_mutar_to_permitted(normalizer, parser):
    """mutar(achiila, X) -> permitted(W, achiila, X, Ctx)"""
    result = parser.parse("mutar(achiila, chicken).")
    normalized = normalizer.normalize(result)
    assert len(normalized.facts) == 1
    assert normalized.facts[0].predicate == "permitted"


def test_normalize_basar_to_food_type(normalizer, parser):
    """basar(X) -> food_type(X, basar)"""
    result = parser.parse("basar(chicken).")
    normalized = normalizer.normalize(result)
    assert len(normalized.facts) == 1
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["chicken", "basar"]


def test_normalize_chalav_to_food_type(normalizer, parser):
    """chalav(X) -> food_type(X, chalav)"""
    result = parser.parse("chalav(milk).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["milk", "chalav"]


def test_normalize_parve_to_food_type(normalizer, parser):
    """parve(X) -> food_type(X, parve)"""
    result = parser.parse("parve(vegetables).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["vegetables", "parve"]


def test_no_normalization_for_standard_predicates(normalizer, parser):
    """Standard predicates pass through unchanged"""
    result = parser.parse("food(chicken).")
    normalized = normalizer.normalize(result)
    assert len(normalized.facts) == 1
    assert normalized.facts[0].predicate == "food"
    assert normalized.facts[0].args == ["chicken"]


def test_normalize_rule_body(normalizer, parser):
    """Normalization applies to rule bodies too"""
    source = "forbidden(W, achiila, F, C) :- basar(F)."
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    assert len(normalized.rules) == 1
    # Body should have food_type(F, basar) instead of basar(F)
    assert normalized.rules[0].body[0].predicate == "food_type"


def test_normalize_preserves_world_metadata(normalizer, parser):
    """World and rule block metadata should be preserved"""
    source = """
    @world(rema)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    basar(chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    assert normalized.world == "rema"
    assert len(normalized.rule_blocks) == 1
    assert normalized.rule_blocks[0].rule_id == "r_test"
    assert normalized.rule_blocks[0].sources == [("sa", "yd:87:1")]


def test_normalize_rule_with_issur(normalizer, parser):
    """issur shortcuts in rules should be expanded"""
    source = "issur(achiila, X) :- basar(X)."
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    assert len(normalized.rules) == 1
    # Head should be forbidden
    assert normalized.rules[0].head.predicate == "forbidden"
    assert len(normalized.rules[0].head.args) == 4
    # Body should be food_type
    assert normalized.rules[0].body[0].predicate == "food_type"


def test_normalize_rule_with_mutar(normalizer, parser):
    """mutar shortcuts in rules should be expanded"""
    source = "mutar(achiila, X) :- parve(X)."
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    assert len(normalized.rules) == 1
    # Head should be permitted
    assert normalized.rules[0].head.predicate == "permitted"
    assert len(normalized.rules[0].head.args) == 4
    # Body should be food_type
    assert normalized.rules[0].body[0].predicate == "food_type"


def test_normalize_preserves_negation(normalizer, parser):
    """Negated atoms should remain negated after normalization"""
    source = "permitted(W, A, F, C) :- not basar(F)."
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    assert len(normalized.rules) == 1
    assert normalized.rules[0].body[0].negated is True
    assert normalized.rules[0].body[0].predicate == "food_type"


def test_normalize_multiple_facts(normalizer, parser):
    """Multiple facts should all be normalized"""
    source = """
    basar(chicken).
    chalav(milk).
    parve(vegetables).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    assert len(normalized.facts) == 3
    assert all(f.predicate == "food_type" for f in normalized.facts)


def test_normalize_beheima_to_food_type(normalizer, parser):
    """beheima(X) -> food_type(X, beheima)"""
    result = parser.parse("beheima(cow).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["cow", "beheima"]


def test_normalize_chaya_to_food_type(normalizer, parser):
    """chaya(X) -> food_type(X, chaya)"""
    result = parser.parse("chaya(deer).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["deer", "chaya"]


def test_normalize_of_to_food_type(normalizer, parser):
    """of(X) -> food_type(X, of)"""
    result = parser.parse("of(chicken).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["chicken", "of"]


def test_normalize_dag_to_food_type(normalizer, parser):
    """dag(X) -> food_type(X, dag)"""
    result = parser.parse("dag(salmon).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["salmon", "dag"]


def test_normalize_mashkeh_to_food_type(normalizer, parser):
    """mashkeh(X) -> food_type(X, mashkeh)"""
    result = parser.parse("mashkeh(water).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["water", "mashkeh"]


def test_normalize_tavlin_to_food_type(normalizer, parser):
    """tavlin(X) -> food_type(X, tavlin)"""
    result = parser.parse("tavlin(salt).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["salt", "tavlin"]


def test_normalize_with_world_uses_world_variable(normalizer, parser):
    """When world is specified, use it instead of W"""
    source = """
    @world(rema)
    issur(achiila, chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    # First arg should be 'rema', not 'W'
    assert normalized.facts[0].args[0] == "rema"


def test_normalize_empty_parse_result(normalizer, parser):
    """Empty input should produce empty output"""
    result = parser.parse("")
    normalized = normalizer.normalize(result)
    assert len(normalized.facts) == 0
    assert len(normalized.rules) == 0


def test_normalize_preserves_madrega(normalizer, parser):
    """Madrega metadata should be preserved in rule block"""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    @madrega(d_oraita)
    food(chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    assert normalized.rule_blocks[0].madrega == "d_oraita"


def test_normalize_preserves_rule_blocks(normalizer, parser):
    """Normalizer passes rule_blocks through unchanged."""
    source = """
    @rule(r_one)
    @makor([sa("yd:87:1")])
    @madrega(d_oraita)
    @rule(r_two)
    @makor([rema("yd:87:2")])
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    assert len(normalized.rule_blocks) == 2
    assert normalized.rule_blocks[0].rule_id == "r_one"
    assert normalized.rule_blocks[1].rule_id == "r_two"


def test_normalize_issur_wrong_arity_fact(normalizer, parser):
    """issur() with wrong number of arguments should raise NormalizationError"""
    result = parser.parse("issur(achiila).")
    with pytest.raises(NormalizationError, match="issur\\(\\) expects exactly 2 arguments, got 1"):
        normalizer.normalize(result)


def test_normalize_mutar_wrong_arity_fact(normalizer, parser):
    """mutar() with wrong number of arguments should raise NormalizationError"""
    result = parser.parse("mutar(achiila, chicken, extra).")
    with pytest.raises(NormalizationError, match="mutar\\(\\) expects exactly 2 arguments, got 3"):
        normalizer.normalize(result)


def test_normalize_basar_wrong_arity_fact(normalizer, parser):
    """basar() with wrong number of arguments should raise NormalizationError"""
    result = parser.parse("basar(chicken, extra).")
    with pytest.raises(NormalizationError, match="basar\\(\\) expects exactly 1 argument, got 2"):
        normalizer.normalize(result)


def test_normalize_chalav_wrong_arity_fact(normalizer, parser):
    """chalav() with wrong number of arguments should raise NormalizationError"""
    result = parser.parse("chalav().")
    with pytest.raises(NormalizationError, match="chalav\\(\\) expects exactly 1 argument, got 0"):
        normalizer.normalize(result)


def test_normalize_issur_wrong_arity_in_rule(normalizer, parser):
    """issur() in rule with wrong arity should raise NormalizationError"""
    source = "issur(achiila) :- basar(X)."
    result = parser.parse(source)
    with pytest.raises(NormalizationError, match="issur\\(\\) expects exactly 2 arguments, got 1"):
        normalizer.normalize(result)


def test_normalize_food_type_wrong_arity_in_rule_body(normalizer, parser):
    """Food type shortcuts in rule body with wrong arity should raise NormalizationError"""
    source = "forbidden(W, A, F, C) :- basar(X, Y)."
    result = parser.parse(source)
    with pytest.raises(NormalizationError, match="basar\\(\\) expects exactly 1 argument, got 2"):
        normalizer.normalize(result)
