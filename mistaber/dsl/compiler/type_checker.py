"""Type checker for HLL.

Validates predicates against the registry, including sort enforcement.
This module performs semantic analysis on parsed HLL programs to ensure:
1. All predicates are declared in the registry
2. Arity matches declaration
3. Sort constraints are satisfied
4. Normative rules have proper source citations (@makor)
5. OWA predicates with negation generate appropriate warnings
6. Enumeration values are valid
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Literal, Optional

from mistaber.dsl.compiler.parser import Atom, Fact, ParseResult
from mistaber.dsl.vocabulary import PredicateRegistry
from mistaber.dsl.vocabulary.registry import Predicate


@dataclass
class TypeCheckError:
    """A type checking error or warning.

    Attributes:
        message: Human-readable error message
        severity: "error" or "warning"
        predicate: Name of the predicate involved (if applicable)
        line: Line number in source (reserved for future use)
    """

    message: str
    severity: Literal["error", "warning"]
    predicate: str = ""
    line: int = 0


class TypeChecker:
    """Type checker for HLL programs.

    Validates against the predicate registry to ensure:
    - All predicates exist in the registry
    - Arity matches declaration
    - Sort constraints are satisfied
    - Normative rules have @makor citations
    - OWA predicates with negation generate warnings
    - Enumeration values are valid

    Example:
        >>> registry = PredicateRegistry.load(path_to_base_yaml)
        >>> checker = TypeChecker(registry)
        >>> parser = HLLParser()
        >>> ast = parser.parse(source_code)
        >>> errors = checker.check(ast)
        >>> if errors:
        ...     for error in errors:
        ...         print(f"{error.severity}: {error.message}")
    """

    # Predicates that indicate normative rules
    NORMATIVE_PREDICATES = {"forbidden", "permitted", "safek"}

    def __init__(self, registry: Optional[PredicateRegistry] = None):
        """Initialize the type checker.

        Args:
            registry: PredicateRegistry to use for validation.
                     If None, loads from default location.
        """
        if registry is None:
            # Load from default location
            base_yaml_path = Path(__file__).parent.parent / "vocabulary" / "base.yaml"
            registry = PredicateRegistry.load(base_yaml_path)
        self.registry = registry

    def check(self, ast: ParseResult) -> List[TypeCheckError]:
        """Check an HLL AST for type errors.

        Args:
            ast: Parsed HLL program

        Returns:
            List of TypeCheckError objects (errors and warnings)
        """
        errors = []

        # Check madrega directive if present
        if ast.madrega:
            if ast.madrega not in self.registry.madrega_types:
                errors.append(
                    TypeCheckError(
                        message=f"Invalid madrega value: '{ast.madrega}'. Valid values: {self.registry.madrega_types}",
                        severity="error",
                    )
                )

        # Check all facts
        for fact in ast.facts:
            errors.extend(self._check_fact(fact))

        # Check all rules
        has_normative_rule = False
        for rule in ast.rules:
            errors.extend(self._check_atom(rule.head))
            if rule.head.predicate in self.NORMATIVE_PREDICATES:
                has_normative_rule = True
            for lit in rule.body:
                errors.extend(self._check_atom(lit))
                # Warn about OWA predicates with negation
                if lit.negated and self.registry.is_owa(lit.predicate):
                    errors.append(
                        TypeCheckError(
                            message=f"Using negation on OWA predicate '{lit.predicate}' may cause unsafe permissiveness",
                            severity="warning",
                            predicate=lit.predicate,
                        )
                    )

        # Check makor requirement for normative rules
        if has_normative_rule and (ast.sources is None or len(ast.sources) == 0):
            errors.append(
                TypeCheckError(
                    message="Normative rules require @makor directive with source citations",
                    severity="error",
                )
            )

        return errors

    def _check_fact(self, fact: Fact) -> List[TypeCheckError]:
        """Check a single fact for type errors.

        Args:
            fact: Fact to check

        Returns:
            List of TypeCheckError objects
        """
        return self._check_atom(Atom(predicate=fact.predicate, args=fact.args))

    def _check_atom(self, atom: Atom) -> List[TypeCheckError]:
        """Check a single atom for type errors.

        Args:
            atom: Atom to check

        Returns:
            List of TypeCheckError objects
        """
        errors = []

        # Check if predicate is declared
        pred = self.registry.get_predicate(atom.predicate)
        if pred is None:
            errors.append(
                TypeCheckError(
                    message=f"Undeclared predicate: '{atom.predicate}'",
                    severity="error",
                    predicate=atom.predicate,
                )
            )
            return errors

        # Check arity
        if len(atom.args) != pred.arity:
            errors.append(
                TypeCheckError(
                    message=f"Arity mismatch for '{atom.predicate}': expected {pred.arity}, got {len(atom.args)}",
                    severity="error",
                    predicate=atom.predicate,
                )
            )
            return errors

        # Check enumeration values for known positions
        errors.extend(self._check_enum_args(atom, pred))

        return errors

    def _check_enum_args(self, atom: Atom, pred: Predicate) -> List[TypeCheckError]:
        """Check that arguments at enum positions have valid values.

        Args:
            atom: Atom being checked
            pred: Predicate definition from registry

        Returns:
            List of TypeCheckError objects
        """
        errors = []

        # Get all enum sorts dynamically from registry
        enum_sorts = self.registry.get_all_enum_sorts()

        for i, (arg, sort) in enumerate(zip(atom.args, pred.signature)):
            # Skip variables (uppercase)
            if arg and arg[0].isupper():
                continue
            # Skip strings
            if arg and arg.startswith('"'):
                continue

            # Check if this sort has enum values
            if sort in enum_sorts:
                valid_values = enum_sorts[sort]
                if arg not in valid_values:
                    errors.append(
                        TypeCheckError(
                            message=f"Invalid value '{arg}' for {sort} in '{atom.predicate}'. Valid values: {valid_values}",
                            severity="error",
                            predicate=atom.predicate,
                        )
                    )

        return errors


class TypeCheckException(Exception):
    """Raised when type checking fails with errors.

    This exception can be used to halt compilation when type errors are found.
    """

    def __init__(self, errors: List[TypeCheckError]):
        """Initialize with list of type errors.

        Args:
            errors: List of TypeCheckError objects
        """
        self.errors = errors
        messages = [e.message for e in errors if e.severity == "error"]
        super().__init__(f"Type check failed with {len(messages)} error(s): {'; '.join(messages)}")
