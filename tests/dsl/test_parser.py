"""Tests for HLL parser."""

import pytest

from mistaber.dsl.compiler.parser import (
    Atom,
    Fact,
    HLLParser,
    ParseError,
    ParseResult,
    Rule,
)


@pytest.fixture
def parser():
    """Create a parser instance."""
    return HLLParser()


def test_parse_simple_fact(parser):
    """Parse a simple fact: food(chicken)."""
    source = "food(chicken)."
    result = parser.parse(source)

    assert result is not None
    assert isinstance(result, ParseResult)
    assert len(result.facts) == 1
    assert len(result.rules) == 0

    fact = result.facts[0]
    assert isinstance(fact, Fact)
    assert fact.predicate == "food"
    assert fact.args == ["chicken"]


def test_parse_rule(parser):
    """Parse a rule with body."""
    source = "kosher(X) :- food(X), not traif(X)."
    result = parser.parse(source)

    assert result is not None
    assert len(result.rules) == 1
    assert len(result.facts) == 0

    rule = result.rules[0]
    assert isinstance(rule, Rule)
    assert isinstance(rule.head, Atom)
    assert rule.head.predicate == "kosher"
    assert rule.head.args == ["X"]
    assert rule.head.negated is False

    assert len(rule.body) == 2

    # First body atom: food(X)
    body_atom1 = rule.body[0]
    assert isinstance(body_atom1, Atom)
    assert body_atom1.predicate == "food"
    assert body_atom1.args == ["X"]
    assert body_atom1.negated is False

    # Second body atom: not traif(X)
    body_atom2 = rule.body[1]
    assert isinstance(body_atom2, Atom)
    assert body_atom2.predicate == "traif"
    assert body_atom2.args == ["X"]
    assert body_atom2.negated is True


def test_parse_world_directive(parser):
    """Parse world directive: @world(rema)."""
    source = "@world(rema)"
    result = parser.parse(source)

    assert result is not None
    assert result.world == "rema"


def test_parse_rule_directive(parser):
    """Parse rule directive: @rule(r_test)."""
    source = "@rule(r_test)"
    result = parser.parse(source)

    assert result is not None
    assert result.rule_id == "r_test"


def test_parse_makor_directive(parser):
    """Parse makor directive with multiple sources."""
    source = '@makor([sa("yd:87:1"), gemara("chulin:115b")])'
    result = parser.parse(source)

    assert result is not None
    assert result.sources is not None
    assert len(result.sources) == 2

    # Sources should be tuples of (type, ref)
    assert result.sources[0] == ("sa", "yd:87:1")
    assert result.sources[1] == ("gemara", "chulin:115b")


def test_parse_madrega_directive(parser):
    """Parse madrega directive: @madrega(d_oraita)."""
    source = "@madrega(d_oraita)"
    result = parser.parse(source)

    assert result is not None
    assert result.madrega == "d_oraita"


def test_parse_negation(parser):
    """Parse negation in body: not atom."""
    source = "result(X) :- atom(X), not negated(X)."
    result = parser.parse(source)

    assert result is not None
    assert len(result.rules) == 1

    rule = result.rules[0]
    assert len(rule.body) == 2

    # First atom is not negated
    assert rule.body[0].negated is False
    assert rule.body[0].predicate == "atom"

    # Second atom is negated
    assert rule.body[1].negated is True
    assert rule.body[1].predicate == "negated"


def test_parse_invalid_syntax(parser):
    """Parse invalid syntax raises ParseError."""
    # Missing period at end
    source = "food(chicken)"

    with pytest.raises(ParseError) as exc_info:
        parser.parse(source)

    assert exc_info.value is not None
