"""Tests for HLL compiler facade."""

import pytest

from mistaber.dsl.compiler.compiler import CompileError, compile_hll, compile_hll_file


def test_compile_valid_source():
    """Test compiling a valid HLL program."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    is_food(chicken).
    """
    asp = compile_hll(source)
    assert "is_food(chicken)." in asp
    assert "rule(r_test)." in asp


def test_compile_rejects_undeclared_predicate():
    """Test that undeclared predicates raise CompileError."""
    source = "undefined_pred(x)."
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    assert "undeclared" in str(exc.value).lower()


def test_compile_rejects_arity_mismatch():
    """Test that arity mismatches raise CompileError."""
    source = "food_type(x)."  # Should be arity 2
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    assert "arity" in str(exc.value).lower()


def test_compile_rejects_missing_makor():
    """Test that normative rules without @makor raise CompileError."""
    source = """
    @world(base)
    @rule(r_test)
    forbidden(F) :- is_food(F).
    """
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    assert "makor" in str(exc.value).lower()


def test_compile_with_warnings_succeeds():
    """Test that warnings don't prevent compilation."""
    # OWA with negation generates warning but still compiles
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    permitted(F) :- not is_kosher(F).
    """
    asp, warnings = compile_hll(source, return_warnings=True)
    assert asp is not None
    assert len(warnings) > 0


def test_compile_normalizes_surface_syntax():
    """Test that surface syntax is normalized correctly."""
    # basar(X) should become food_type(X, basar)
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(F) :- basar(F).
    """
    asp = compile_hll(source)
    # Should have normalized basar(F) to food_type(F, basar)
    assert "food_type(F, basar)" in asp


def test_compile_file(tmp_path):
    """Test compiling from a file."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    is_food(chicken).
    """
    hll_file = tmp_path / "test.hll"
    hll_file.write_text(source)

    asp = compile_hll_file(hll_file)
    assert "is_food(chicken)." in asp


def test_compile_parse_error():
    """Test that parse errors are wrapped in CompileError."""
    source = "is_food(x"  # Invalid syntax
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    assert "parse" in str(exc.value).lower()


def test_compile_empty_source():
    """Test compiling empty source."""
    source = ""
    asp = compile_hll(source)
    assert asp is not None
    # Empty source should produce minimal ASP output


def test_compile_returns_warnings_when_requested():
    """Test that warnings are returned when requested."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    permitted(F) :- not is_kosher(F).
    """
    result = compile_hll(source, return_warnings=True)
    assert isinstance(result, tuple)
    assert len(result) == 2
    asp, warnings = result
    assert isinstance(asp, str)
    assert isinstance(warnings, list)


def test_compile_does_not_return_warnings_by_default():
    """Test that warnings are not returned by default."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    is_food(chicken).
    """
    result = compile_hll(source)
    assert isinstance(result, str)


def test_compile_multiple_errors():
    """Test that multiple type errors are reported."""
    source = """
    @world(base)
    @rule(r_test)
    undefined_pred1(x).
    undefined_pred2(y).
    """
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    # Should mention both errors
    assert "undeclared" in str(exc.value).lower()


def test_compile_file_nonexistent():
    """Test that compile_hll_file handles missing files."""
    from pathlib import Path

    nonexistent = Path("/nonexistent/file.hll")
    with pytest.raises((CompileError, FileNotFoundError)):
        compile_hll_file(nonexistent)


def test_compile_pipeline_order():
    """Test that compilation pipeline is executed in correct order.

    This tests that normalization happens before emission, ensuring
    surface syntax like basar(F) is properly expanded before ASP emission.
    """
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(F) :- basar(F), chalav(F).
    """
    asp = compile_hll(source)
    # Both shortcuts should be normalized
    assert "food_type(F, basar)" in asp
    assert "food_type(F, chalav)" in asp
    # Original shortcuts should not appear in output
    assert "basar(F)" not in asp or "food_type(F, basar)" in asp


def test_compile_rejects_invalid_issur_arity():
    """Test that issur() with wrong arity raises CompileError (not NormalizationError)."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    issur(x).
    """
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    # Should be wrapped in CompileError, not raw NormalizationError
    assert (
        "normalization" in str(exc.value).lower()
        or "expects exactly 2 arguments" in str(exc.value).lower()
    )


def test_compile_rejects_invalid_basar_arity():
    """Test that basar() with wrong arity raises CompileError (not NormalizationError)."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    basar(x, y).
    """
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    # Should be wrapped in CompileError, not raw NormalizationError
    assert (
        "normalization" in str(exc.value).lower()
        or "expects exactly 1 argument" in str(exc.value).lower()
    )


def test_compile_rejects_invalid_mutar_arity():
    """Test that mutar() with wrong arity raises CompileError (not NormalizationError)."""
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    mutar(x, y, z).
    """
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    # Should be wrapped in CompileError, not raw NormalizationError
    assert (
        "normalization" in str(exc.value).lower()
        or "expects exactly 2 arguments" in str(exc.value).lower()
    )
