"""
HLL Compiler facade.
Provides a simple interface to compile HLL to ASP.
"""
from pathlib import Path
from typing import Union, List
from mistaber.dsl.compiler.parser import HLLParser, ParseError
from mistaber.dsl.compiler.type_checker import TypeChecker, TypeCheckError
from mistaber.dsl.compiler.normalizer import Normalizer, NormalizationError
from mistaber.dsl.compiler.emitter import ASPEmitter, EmitterError


class CompileError(Exception):
    """Raised when compilation fails."""
    pass


def compile_hll(
    source: str,
    return_warnings: bool = False
) -> Union[str, tuple[str, List[TypeCheckError]]]:
    """
    Compile HLL source to ASP.

    This function implements the complete compilation pipeline:
    1. Parse HLL source into AST
    2. Normalize surface syntax to canonical predicates
    3. Type check the normalized AST (stops on errors, continues with warnings)
    4. Emit ASP code

    Args:
        source: HLL source code
        return_warnings: If True, return (asp, warnings) tuple

    Returns:
        ASP source code, or (asp, warnings) if return_warnings=True

    Raises:
        CompileError: If parsing or type checking fails with errors
    """
    # Parse
    parser = HLLParser()
    try:
        ast = parser.parse(source)
    except ParseError as e:
        raise CompileError(f"Parse error: {e}")

    # Normalize (must happen before type checking to expand surface syntax)
    normalizer = Normalizer()
    try:
        normalized_ast = normalizer.normalize(ast)
    except NormalizationError as e:
        raise CompileError(f"Normalization error: {e}")

    # Type check (after normalization, on canonical predicates)
    checker = TypeChecker()
    errors = checker.check(normalized_ast)

    # Separate errors from warnings
    hard_errors = [e for e in errors if e.severity == "error"]
    warnings = [e for e in errors if e.severity == "warning"]

    if hard_errors:
        messages = [e.message for e in hard_errors]
        raise CompileError(f"Type errors: {'; '.join(messages)}")

    # Emit ASP
    emitter = ASPEmitter()
    try:
        asp = emitter.emit(normalized_ast)
    except EmitterError as e:
        raise CompileError(f"Emission error: {e}")

    if return_warnings:
        return asp, warnings
    return asp


def compile_hll_file(
    path: Path,
    return_warnings: bool = False
) -> Union[str, tuple[str, List[TypeCheckError]]]:
    """
    Compile an HLL file to ASP.

    Args:
        path: Path to HLL source file
        return_warnings: If True, return (asp, warnings) tuple

    Returns:
        ASP source code, or (asp, warnings) if return_warnings=True

    Raises:
        CompileError: If parsing, normalization, type checking, or emission fails
        FileNotFoundError: If the file does not exist
        PermissionError: If the file cannot be read due to permissions
        IsADirectoryError: If the path is a directory instead of a file
        OSError: If other I/O errors occur
    """
    with open(path, encoding='utf-8') as f:
        source = f.read()
    return compile_hll(source, return_warnings=return_warnings)
