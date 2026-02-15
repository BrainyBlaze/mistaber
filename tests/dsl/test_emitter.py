"""Tests for ASP Emitter."""

import pytest

from mistaber.dsl.compiler.emitter import ASPEmitter, EmitterError
from mistaber.dsl.compiler.normalizer import Normalizer
from mistaber.dsl.compiler.parser import Fact, HLLParser, ParseResult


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
    from mistaber.dsl.compiler.parser import ParseResult

    empty = ParseResult()
    asp = emitter.emit(empty)
    # Should just return empty string or minimal output
    assert asp is not None
    assert isinstance(asp, str)


def test_emit_comments_for_world_and_rule(parser, normalizer, emitter):
    """Test that header comments are generated for world and rule blocks."""
    source = """
    @world(base)
    @rule(r_test)
    food(chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "% World: base" in asp
    assert "% Rule IDs: r_test" in asp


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


# Validation Error Tests


def test_emit_with_none_ast_raises_error(emitter):
    """Test that passing None as AST raises EmitterError."""
    with pytest.raises(EmitterError, match="ParseResult cannot be None"):
        emitter.emit(None)


def test_emit_fact_with_semicolon_injection(emitter):
    """Test that semicolon in argument is rejected to prevent code injection."""
    malicious_fact = Fact(predicate="food", args=["chicken; malicious_code()"])
    ast = ParseResult(facts=[malicious_fact])
    with pytest.raises(EmitterError, match="Invalid character ';'"):
        emitter.emit(ast)


def test_emit_fact_with_newline_injection(emitter):
    """Test that newline in argument is rejected to prevent code injection."""
    malicious_fact = Fact(predicate="food", args=["chicken\nmalicious_rule."])
    ast = ParseResult(facts=[malicious_fact])
    with pytest.raises(EmitterError, match="Invalid character"):
        emitter.emit(ast)


def test_emit_fact_with_percent_injection(emitter):
    """Test that percent sign in argument is rejected to prevent comment injection."""
    malicious_fact = Fact(predicate="food", args=["chicken%comment"])
    ast = ParseResult(facts=[malicious_fact])
    with pytest.raises(EmitterError, match="Invalid character '%'"):
        emitter.emit(ast)


def test_emit_fact_with_hash_injection(emitter):
    """Test that hash sign in argument is rejected to prevent comment injection."""
    malicious_fact = Fact(predicate="food", args=["chicken#comment"])
    ast = ParseResult(facts=[malicious_fact])
    with pytest.raises(EmitterError, match="Invalid character '#'"):
        emitter.emit(ast)


def test_emit_fact_with_asp_operator_injection(emitter):
    """Test that ASP operator :- in argument is rejected."""
    malicious_fact = Fact(predicate="food", args=["chicken :- malicious."])
    ast = ParseResult(facts=[malicious_fact])
    with pytest.raises(EmitterError, match="Invalid sequence"):
        emitter.emit(ast)


def test_emit_with_invalid_predicate_name(emitter):
    """Test that predicate starting with uppercase is rejected."""
    invalid_fact = Fact(predicate="InvalidPredicate", args=["arg"])
    ast = ParseResult(facts=[invalid_fact])
    with pytest.raises(EmitterError, match="must start with lowercase letter or underscore"):
        emitter.emit(ast)


def test_emit_with_invalid_world_identifier(emitter):
    """Test that world identifier with special characters is rejected."""
    ast = ParseResult(facts=[Fact(predicate="food", args=["chicken"])], world="world;malicious")
    with pytest.raises(EmitterError, match="Invalid character"):
        emitter.emit(ast)


def test_emit_allows_valid_numbers_with_dots(emitter):
    """Test that valid decimal numbers are allowed in arguments."""
    fact = Fact(predicate="weight", args=["3.14"])
    ast = ParseResult(facts=[fact])
    asp = emitter.emit(ast)
    assert "weight(3.14)." in asp


def test_emit_allows_compound_terms_with_dots(emitter):
    """Test that compound terms with dots are allowed."""
    fact = Fact(predicate="ref", args=["yd.87.1"])
    _ast = ParseResult(facts=[fact])  # noqa: F841
    # This should be allowed since it contains parentheses or looks like a number
    # Let's test with actual compound term
    fact2 = Fact(predicate="term", args=["f(x.y)"])
    ast2 = ParseResult(facts=[fact2])
    asp2 = emitter.emit(ast2)
    assert "term(f(x.y))." in asp2


def test_sanitize_argument_with_carriage_return(emitter):
    """Test that carriage return is rejected in arguments."""
    malicious_fact = Fact(predicate="food", args=["chicken\rmalicious"])
    ast = ParseResult(facts=[malicious_fact])
    with pytest.raises(EmitterError, match="Invalid character"):
        emitter.emit(ast)


def test_emit_multiple_rule_blocks(parser, normalizer, emitter):
    """Multiple @rule blocks each emit their own metadata."""
    source = """
    @world(mechaber)

    @rule(r_beheima_achiila)
    @makor([sa("yd:87:1"), torah("shemot:23:19")])
    @madrega(d_oraita)

    asserts(mechaber, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).

    @rule(r_beheima_bishul)
    @makor([sa("yd:87:1"), torah("shemot:34:26")])
    @madrega(d_oraita)

    asserts(mechaber, issur(bishul, M, d_oraita)) :- is_beheima_chalav_mixture(M).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    # Both rules emit metadata
    assert "rule(r_beheima_achiila)." in asp
    assert "rule(r_beheima_bishul)." in asp
    assert 'makor(r_beheima_achiila, torah("shemot:23:19")).' in asp
    assert 'makor(r_beheima_bishul, torah("shemot:34:26")).' in asp
    assert "madrega(r_beheima_achiila, d_oraita)." in asp
    assert "madrega(r_beheima_bishul, d_oraita)." in asp
    assert "scope(r_beheima_achiila, mechaber)." in asp
    assert "scope(r_beheima_bishul, mechaber)." in asp
    # Trace annotations reference correct rule_id per block
    assert "r_beheima_achiila:" in asp
    assert "r_beheima_bishul:" in asp


def test_emit_header_multiple_blocks(parser, normalizer, emitter):
    """Header comment lists all rule IDs."""
    source = """
    @world(base)
    @rule(r_one)
    @rule(r_two)
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "% Rule IDs: r_one, r_two" in asp
