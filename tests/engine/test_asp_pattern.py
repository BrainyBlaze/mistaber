from mistaber.engine.asp_pattern import parse_term, term_to_source, unify_terms


def test_parse_simple_atom() -> None:
    term = parse_term("world(X)")
    assert term_to_source(term) == "world(X)"


def test_parse_nested_atom() -> None:
    term = parse_term("holds(status(item, X), World)")
    assert term_to_source(term) == "holds(status(item,X),World)"


def test_parse_string_argument() -> None:
    term = parse_term('rema("yd:87:3")')
    assert term_to_source(term) == 'rema("yd:87:3")'


def test_unify_binds_variables() -> None:
    pattern = parse_term("world(X)")
    candidate = parse_term("world(base)")
    env = unify_terms(pattern, candidate)
    assert env is not None
    assert env["X"] == "base"


def test_unify_enforces_constants() -> None:
    pattern = parse_term("world(mechaber)")
    candidate = parse_term("world(rema)")
    assert unify_terms(pattern, candidate) is None


def test_unify_repeated_variable_requires_equality() -> None:
    pattern = parse_term("f(X, X)")
    candidate = parse_term("f(a, b)")
    assert unify_terms(pattern, candidate) is None


def test_unify_supports_wildcard_underscore() -> None:
    pattern = parse_term("asserts(W, _)")
    candidate = parse_term("asserts(mechaber, issur(achiila,m1,d_oraita))")
    env = unify_terms(pattern, candidate)
    assert env is not None
    assert env["W"] == "mechaber"

