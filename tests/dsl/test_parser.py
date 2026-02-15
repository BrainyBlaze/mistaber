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
    """Parse rule directive: @rule(r_test) creates a RuleBlock."""
    source = "@rule(r_test)"
    result = parser.parse(source)

    assert result is not None
    assert len(result.rule_blocks) == 1
    assert result.rule_blocks[0].rule_id == "r_test"


def test_parse_makor_directive(parser):
    """Parse makor directive attaches sources to rule block."""
    source = """
    @rule(r_test)
    @makor([sa("yd:87:1"), gemara("chulin:115b")])
    """
    result = parser.parse(source)

    assert result is not None
    assert len(result.rule_blocks) == 1
    block = result.rule_blocks[0]
    assert block.sources is not None
    assert len(block.sources) == 2
    assert block.sources[0] == ("sa", "yd:87:1")
    assert block.sources[1] == ("gemara", "chulin:115b")


def test_parse_madrega_directive(parser):
    """Parse madrega directive attaches to rule block."""
    source = """
    @rule(r_test)
    @madrega(d_oraita)
    """
    result = parser.parse(source)

    assert result is not None
    assert len(result.rule_blocks) == 1
    assert result.rule_blocks[0].madrega == "d_oraita"


def test_parse_orphan_makor_warns(parser):
    """@makor without preceding @rule produces a warning."""
    source = '@makor([sa("yd:87:1")])'
    result = parser.parse(source)
    assert any("Orphan @makor" in w for w in result.warnings)
    assert len(result.rule_blocks) == 0


def test_parse_orphan_madrega_warns(parser):
    """@madrega without preceding @rule produces a warning."""
    source = "@madrega(d_oraita)"
    result = parser.parse(source)
    assert any("Orphan @madrega" in w for w in result.warnings)
    assert len(result.rule_blocks) == 0


def test_parse_multiple_rule_blocks(parser):
    """Multiple @rule directives create multiple RuleBlock entries."""
    source = """
    @rule(r_one)
    @makor([sa("yd:87:1")])
    @madrega(d_oraita)

    @rule(r_two)
    @makor([sa("yd:87:1"), torah("shemot:34:26")])
    @madrega(d_rabanan)
    """
    result = parser.parse(source)
    assert len(result.rule_blocks) == 2
    assert result.rule_blocks[0].rule_id == "r_one"
    assert result.rule_blocks[0].madrega == "d_oraita"
    assert len(result.rule_blocks[0].sources) == 1
    assert result.rule_blocks[1].rule_id == "r_two"
    assert result.rule_blocks[1].madrega == "d_rabanan"
    assert len(result.rule_blocks[1].sources) == 2


def test_parse_duplicate_world_warning(parser):
    """Multiple @world directives produce a warning."""
    source = """
    @world(mechaber)
    @world(rema)
    """
    result = parser.parse(source)
    assert result.world == "rema"
    assert any("Multiple @world" in w for w in result.warnings)


def test_parse_duplicate_rule_id_warning(parser):
    """Duplicate @rule IDs produce a warning."""
    source = """
    @rule(r_same)
    @makor([sa("yd:87:1")])
    @rule(r_same)
    @makor([sa("yd:87:2")])
    """
    result = parser.parse(source)
    assert len(result.rule_blocks) == 2
    assert any("Duplicate @rule ID" in w for w in result.warnings)


def test_parse_duplicate_makor_in_block_warning(parser):
    """Duplicate @makor within a @rule block produces a warning."""
    source = """
    @rule(r_one)
    @makor([sa("yd:87:1")])
    @makor([rema("yd:87:2")])
    """
    result = parser.parse(source)
    assert any("Duplicate @makor" in w for w in result.warnings)
    # Last one wins
    assert result.rule_blocks[0].sources[0] == ("rema", "yd:87:2")


def test_parse_duplicate_madrega_in_block_warning(parser):
    """Duplicate @madrega within a @rule block produces a warning."""
    source = """
    @rule(r_one)
    @madrega(d_oraita)
    @madrega(d_rabanan)
    """
    result = parser.parse(source)
    assert any("Duplicate @madrega" in w for w in result.warnings)
    assert result.rule_blocks[0].madrega == "d_rabanan"


def test_parse_rule_block_first_rule_idx(parser):
    """first_rule_idx tracks where each block's ASP rules start."""
    source = """
    @rule(r_one)
    foo(x) :- bar(x).

    @rule(r_two)
    baz(x) :- qux(x).
    """
    result = parser.parse(source)
    assert result.rule_blocks[0].first_rule_idx == 0
    assert result.rule_blocks[1].first_rule_idx == 1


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


def test_parse_comparison_in_constraint(parser):
    """Parse comparison operator in constraint body."""
    source = "@world(base)\n:- madrega(R, M1), madrega(R, M2), M1 != M2.\n"

    result = parser.parse(source)
    assert len(result.constraints) == 1
    body = result.constraints[0].body
    assert len(body) == 3
    # First two are atoms
    assert body[0].predicate == "madrega"
    assert body[1].predicate == "madrega"
    # Third is a comparison
    from mistaber.dsl.compiler.parser import Comparison

    assert isinstance(body[2], Comparison)
    assert body[2].left == "M1"
    assert body[2].op == "!="
    assert body[2].right == "M2"


def test_parse_comparison_in_rule(parser):
    """Parse comparison operators in rule body."""
    source = "@world(base)\nnullified(M) :- mixture(M), ratio(M, R), bitul_threshold(T), R >= T.\n"

    result = parser.parse(source)
    assert len(result.rules) == 1
    body = result.rules[0].body
    assert len(body) == 4
    from mistaber.dsl.compiler.parser import Comparison

    assert isinstance(body[3], Comparison)
    assert body[3].left == "R"
    assert body[3].op == ">="
    assert body[3].right == "T"


def test_parse_comparison_less_than(parser):
    """Parse < comparison in rule body."""
    source = "@world(base)\nben_yomo(V) :- vessel(V), hours_since_use(V, H), H < 24.\n"

    result = parser.parse(source)
    assert len(result.rules) == 1
    from mistaber.dsl.compiler.parser import Comparison

    cmp = result.rules[0].body[2]
    assert isinstance(cmp, Comparison)
    assert cmp.left == "H"
    assert cmp.op == "<"
    assert cmp.right == "24"


def test_parse_invalid_syntax(parser):
    """Parse invalid syntax raises ParseError."""
    # Missing period at end
    source = "food(chicken)"

    with pytest.raises(ParseError) as exc_info:
        parser.parse(source)

    assert exc_info.value is not None
