"""Compatibility shims for xclingo when used with newer clingo versions.

As of clingo 5.8, comparison literals in the clingo AST changed shape from
`Comparison(left,right)` to `Comparison(term, guards)`. xclingo 2.0b19 still
expects the older `left/right` attributes and crashes on real-world programs
containing comparisons (common in aggregates and numeric constraints).

We patch xclingo's free-variable collector to support both AST shapes.
This keeps Mistaber's explanation feature production-usable without requiring
end-users to manually pin incompatible solver/tool versions.
"""

from __future__ import annotations

from typing import Sequence


def ensure_xclingo_compat() -> bool:
    """Patch xclingo in-process for clingo AST compatibility.

    Returns True if xclingo was patched (or was already compatible), False if
    xclingo is not installed.
    """
    try:
        from clingo.ast import AST, ASTType, Function, Sign, Variable  # type: ignore
    except Exception:
        # clingo is a hard dependency for the engine; if absent, no patching.
        return False

    try:
        import xclingo.preprocessor.xclingo_ast._ast_shortcuts as shortcuts  # type: ignore
    except Exception:
        return False

    if getattr(shortcuts, "_MISTABER_PATCHED_XCLINGO_COMPAT", False):
        return True

    def _collect_vars_from_term(term: AST, out: set[str]) -> None:
        if term.ast_type == ASTType.Variable:
            out.add(str(term.name))
            return
        if term.ast_type == ASTType.Function:
            for a in term.arguments:
                _collect_vars_from_term(a, out)
            return
        if term.ast_type == ASTType.UnaryOperation:
            _collect_vars_from_term(term.argument, out)
            return
        if term.ast_type == ASTType.BinaryOperation:
            _collect_vars_from_term(term.left, out)
            _collect_vars_from_term(term.right, out)
            return
        # SymbolicTerm / Number / String / etc: no variables.

    def collect_free_vars(lit_list: Sequence[AST]):
        """Drop-in replacement for xclingo's collect_free_vars with clingo>=5.8 support."""

        def collect_symbolic_atom_vars(_lit: AST):
            def _collect_vars(arguments: Sequence[AST]):
                vars: list[str] = []
                for arg in arguments:
                    if arg.ast_type == ASTType.Variable:
                        vars.append(str(arg.name))
                    elif arg.ast_type == ASTType.Function:
                        vars = vars + _collect_vars(arg.arguments)
                    elif arg.ast_type == ASTType.UnaryOperation:
                        vars = vars + _collect_vars(arg.argument.arguments)
                return vars

            if _lit.ast_type == ASTType.Literal:
                if _lit.atom.symbol.ast_type == ASTType.UnaryOperation:
                    arguments = _lit.atom.symbol.argument.arguments
                else:
                    arguments = _lit.atom.symbol.arguments

                for v in _collect_vars(arguments):
                    yield v

        seen_vars: set[str] = set()
        unsafe_vars: set[str] = set()
        for lit in lit_list:
            # handle conditional literals
            if lit.ast_type == ASTType.ConditionalLiteral:
                for var_name in collect_symbolic_atom_vars(lit.literal):
                    unsafe_vars.add(var_name)
                continue

            # handle comparisons (clingo<=5.7: left/right; clingo>=5.8: term/guards)
            if lit.atom.ast_type == ASTType.Comparison:
                comp = lit.atom
                if hasattr(comp, "left") and hasattr(comp, "right"):
                    _collect_vars_from_term(comp.left, seen_vars)
                    _collect_vars_from_term(comp.right, seen_vars)
                else:
                    _collect_vars_from_term(comp.term, seen_vars)
                    for guard in comp.guards:
                        _collect_vars_from_term(guard.term, seen_vars)

            if lit.atom.ast_type == ASTType.BodyAggregate:
                if (
                    lit.atom.left_guard is not None
                    and lit.atom.left_guard.term.ast_type == ASTType.Variable
                ):
                    seen_vars.add(str(lit.atom.left_guard.term.name))
                if (
                    lit.atom.right_guard is not None
                    and lit.atom.right_guard.term.ast_type == ASTType.Variable
                ):
                    seen_vars.add(str(lit.atom.right_guard.term.name))

            # Skip negative literals
            elif lit.sign != Sign.NoSign:
                continue

            # handle positive body literals
            elif lit.atom.ast_type == ASTType.SymbolicAtom:
                for var_name in collect_symbolic_atom_vars(lit):
                    seen_vars.add(var_name)
                continue

        for var_name in seen_vars:
            # clingo represents anonymous variables as "#AnonN". Keeping them in
            # xclingo's reference literals can make the translated program
            # unsafe because the anonymized variable may disappear during
            # wrapping. They carry no semantic meaning, so we drop them.
            if var_name == "_" or var_name.startswith("#Anon"):
                continue
            if var_name not in unsafe_vars:
                yield Variable(shortcuts.loc, var_name)

    shortcuts.collect_free_vars = collect_free_vars  # type: ignore[attr-defined]

    # xclingo imports helpers by value at module import time. Because importing `xclingo.*`
    # executes `xclingo/__init__.py`, these modules may already be imported before we patch
    # `_ast_shortcuts.*`. Patch the references too.
    try:
        import xclingo.preprocessor.xclingo_ast._xclingo_ast as xast  # type: ignore

        xast.collect_free_vars = collect_free_vars  # type: ignore[attr-defined]
    except Exception:
        # If the import fails for any reason, `_ast_shortcuts.collect_free_vars` is still patched.
        pass

    # Patch dependency-head construction to avoid introducing unsafe anonymous variables
    # (clingo renders them as "#AnonN"). xclingo's translator may place anonymous variables
    # inside the "Cause" argument of `_xclingo_depends/2`, but the depends rules do not
    # mention that variable in the body, making the translated program unsafe.
    orig_dep = shortcuts.xclingo_dependency_head_literal  # type: ignore[attr-defined]

    def _anonymize_term(term: AST) -> AST:
        if term.ast_type == ASTType.Variable:
            name = str(term.name)
            if name == "_" or name.startswith("#Anon"):
                # Use a normal constant functor name (must be valid clingo syntax).
                return Function(shortcuts.loc, "mistaber_any", [], False)
            return term
        if term.ast_type == ASTType.Function:
            return term.update(arguments=[_anonymize_term(a) for a in term.arguments])
        if term.ast_type == ASTType.UnaryOperation:
            return term.update(argument=_anonymize_term(term.argument))
        if term.ast_type == ASTType.BinaryOperation:
            return term.update(left=_anonymize_term(term.left), right=_anonymize_term(term.right))
        return term

    def _anonymize_cause(cause: AST) -> AST:
        if cause.ast_type != ASTType.Literal:
            return cause
        if cause.atom.ast_type != ASTType.SymbolicAtom:
            return cause
        return cause.update(atom=cause.atom.update(symbol=_anonymize_term(cause.atom.symbol)))

    def xclingo_dependency_head_literal(function_name: str, refernce_lit: AST, causes: Sequence[AST]):
        return orig_dep(function_name, refernce_lit, [_anonymize_cause(c) for c in causes])

    shortcuts.xclingo_dependency_head_literal = xclingo_dependency_head_literal  # type: ignore[attr-defined]
    try:
        import xclingo.preprocessor.xclingo_ast._xclingo_ast as xast2  # type: ignore

        xast2.xclingo_dependency_head_literal = xclingo_dependency_head_literal  # type: ignore[attr-defined]
    except Exception:
        pass

    shortcuts._MISTABER_PATCHED_XCLINGO_COMPAT = True  # type: ignore[attr-defined]
    shortcuts._MISTABER_PATCHED_COMPARISON = True  # type: ignore[attr-defined]

    return True
