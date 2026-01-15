"""Tests for ASP Emitter."""

import pytest
from core.dsl.compiler.parser import HLLParser
from core.dsl.compiler.normalizer import Normalizer
from core.dsl.compiler.emitter import ASPEmitter


@pytest.fixture
def parser():
    """Create HLL parser instance."""
    return HLLParser()


@pytest.fixture
def normalizer():
    """Create normalizer instance."""
    return Normalizer()


@pytest.fixture
def emitter():
    """Create ASP emitter instance."""
    return ASPEmitter()


def test_emit_simple_fact(parser, normalizer, emitter):
    """Test emitting a simple fact."""
    result = parser.parse("food(chicken).")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "food(chicken)." in asp


def test_emit_rule(parser, normalizer, emitter):
    """Test emitting a rule with body."""
    result = parser.parse("ben_yomo(V) :- vessel(V), hours_since_use(V, H).")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "ben_yomo(V) :-" in asp
    assert "vessel(V)" in asp
    assert "hours_since_use(V, H)" in asp


def test_emit_negation(parser, normalizer, emitter):
    """Test emitting negation in rule body."""
    result = parser.parse("permitted(W, A, F, C) :- not forbidden(W, A, F, C).")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "not forbidden(W, A, F, C)" in asp


def test_emit_with_world_generates_scope(parser, normalizer, emitter):
    """Test that world directive generates scope metadata."""
    source = """
    @world(rema)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    food(chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "rule(r_test)." in asp
    assert "scope(r_test, rema)." in asp
    assert 'makor(r_test, sa("yd:87:1")).' in asp


def test_emit_trace_rule_annotation(parser, normalizer, emitter):
    """Test that rules with rule_id generate xclingo2 trace annotations."""
    source = """
    @world(base)
    @rule(r_basar)
    @makor([sa("yd:87:1")])
    forbidden(W, achiila, M, ctx_normal) :- mixture(M), food_type(F, basar).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    # Should include xclingo2 trace annotation
    assert "%!trace_rule" in asp


def test_emit_madrega(parser, normalizer, emitter):
    """Test that madrega directive is emitted."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    @madrega(d_oraita)
    food(chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "madrega(r_test, d_oraita)." in asp


def test_emit_multiple_facts(parser, normalizer, emitter):
    """Test emitting multiple facts."""
    source = """
    food(chicken).
    food(beef).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "food(chicken)." in asp
    assert "food(beef)." in asp


def test_emit_multiple_rules(parser, normalizer, emitter):
    """Test emitting multiple rules."""
    source = """
    permitted(W, A, F, C) :- not forbidden(W, A, F, C).
    safek(W, A, F, C) :- forbidden(W, A, F, C), permitted(W, A, F, C).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "permitted(W, A, F, C) :-" in asp
    assert "safek(W, A, F, C) :-" in asp


def test_emit_multiple_sources(parser, normalizer, emitter):
    """Test emitting multiple makor sources."""
    source = """
    @rule(r_test)
    @makor([sa("yd:87:1"), rama("yd:87:2")])
    food(chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert 'makor(r_test, sa("yd:87:1")).' in asp
    assert 'makor(r_test, rama("yd:87:2")).' in asp


def test_emit_fact_with_no_args(parser, normalizer, emitter):
    """Test emitting a fact with no arguments."""
    result = parser.parse("kosher.")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "kosher." in asp


def test_emit_rule_with_no_body(parser, normalizer, emitter):
    """Test emitting a rule with no body (just head)."""
    result = parser.parse("fact(x).")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "fact(x)." in asp


def test_emit_empty_parse_result(emitter):
    """Test emitting an empty parse result."""
    from core.dsl.compiler.parser import ParseResult
    empty = ParseResult()
    asp = emitter.emit(empty)
    # Should just return empty string or minimal output
    assert asp is not None
    assert isinstance(asp, str)


def test_emit_comments_for_world_and_rule(parser, normalizer, emitter):
    """Test that header comments are generated for world and rule."""
    source = """
    @world(base)
    @rule(r_test)
    food(chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "% World: base" in asp
    assert "% Rule ID: r_test" in asp


def test_emit_normalized_food_type(parser, normalizer, emitter):
    """Test that normalized food types are properly emitted."""
    result = parser.parse("basar(chicken).")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    # Should be normalized to food_type(chicken, basar)
    assert "food_type(chicken, basar)." in asp


def test_emit_normalized_issur(parser, normalizer, emitter):
    """Test that normalized issur is properly emitted."""
    result = parser.parse("issur(achiila, chicken).")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    # Should be normalized to forbidden(W, achiila, chicken, ctx_normal)
    assert "forbidden(W, achiila, chicken, ctx_normal)." in asp


def test_emit_trace_message_for_forbidden(parser, normalizer, emitter):
    """Test trace message for forbidden predicate."""
    source = """
    @rule(r_test)
    forbidden(W, A, F, C) :- mixture(F).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "%!trace_rule" in asp
    assert "forbidden" in asp.lower() or "r_test" in asp


def test_emit_trace_message_for_permitted(parser, normalizer, emitter):
    """Test trace message for permitted predicate."""
    source = """
    @rule(r_test)
    permitted(W, A, F, C) :- pure(F).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "%!trace_rule" in asp
    assert "permitted" in asp.lower() or "r_test" in asp


def test_emit_complex_rule_with_multiple_body_atoms(parser, normalizer, emitter):
    """Test emitting a rule with multiple body atoms."""
    source = """
    @rule(r_complex)
    forbidden(W, achiila, M, ctx_normal) :-
        mixture(M),
        contains(M, F),
        food_type(F, basar),
        food_type(F2, chalav),
        contains(M, F2).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "mixture(M)" in asp
    assert "contains(M, F)" in asp
    assert "food_type(F, basar)" in asp
    assert "food_type(F2, chalav)" in asp
    assert "contains(M, F2)" in asp


def test_emit_rule_with_mixed_negation(parser, normalizer, emitter):
    """Test emitting a rule with mixed positive and negative literals."""
    source = """
    safek(W, A, F, C) :-
        food_type(F, basar),
        not forbidden(W, A, F, C),
        mixture(M),
        not pure(F).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "food_type(F, basar)" in asp
    assert "not forbidden(W, A, F, C)" in asp
    assert "mixture(M)" in asp
    assert "not pure(F)" in asp
