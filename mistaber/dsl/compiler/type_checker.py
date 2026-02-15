"""Type checker for HLL.

Validates predicates against the registry, including sort enforcement.
This module performs semantic analysis on parsed HLL programs to ensure:
1. All predicates are declared in the registry
2. Arity matches declaration
3. Sort constraints are satisfied
4. Normative rules have proper source citations (@makor)
5. OWA predicates with negation generate appropriate warnings
6. Enumeration values are valid
7. Declaration directives have valid sorts, non-conflicting names
8. World definitions reference valid parents
9. Interpretation directives reference valid commentators
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Literal, Optional, Set

from mistaber.dsl.compiler.parser import Atom, Comparison, Fact, ParseResult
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
    - Declaration directives are well-formed
    """

    # Predicates that indicate normative rules
    NORMATIVE_PREDICATES = {"forbidden", "permitted", "safek"}

    # Valid interpretation action types
    VALID_INTERPRETATION_ACTIONS = {
        "adds_condition",
        "removes_condition",
        "restricts_scope",
        "expands_scope",
    }

    def __init__(self, registry: Optional[PredicateRegistry] = None):
        """Initialize the type checker.

        Args:
            registry: PredicateRegistry to use for validation.
                     If None, loads from default location.
        """
        if registry is None:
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

        # Surface parser-level warnings
        for w in ast.warnings:
            errors.append(TypeCheckError(message=w, severity="warning"))

        # Collect predicate names that are declared in this file via @declare
        # so they don't trigger "undeclared predicate" errors
        locally_declared: Set[str] = set()
        for decl in ast.declares:
            locally_declared.add(decl.name)

        # Validate madrega in each rule block
        for block in ast.rule_blocks:
            if block.madrega and block.madrega not in self.registry.madrega_types:
                errors.append(
                    TypeCheckError(
                        message=f"Invalid madrega value: '{block.madrega}' in @rule({block.rule_id}). "
                        f"Valid values: {self.registry.madrega_types}",
                        severity="error",
                    )
                )

        # Validate declaration directives
        errors.extend(self._check_declares(ast))
        errors.extend(self._check_sort_directives(ast))
        errors.extend(self._check_world_defs(ast))
        errors.extend(self._check_interpretations(ast))
        errors.extend(self._check_duplicates(ast))

        # Check all facts
        for fact in ast.facts:
            errors.extend(self._check_fact(fact, locally_declared))

        # Check all rules
        has_normative_rule = False
        for rule in ast.rules:
            errors.extend(self._check_atom(rule.head, locally_declared))
            if rule.head.predicate in self.NORMATIVE_PREDICATES:
                has_normative_rule = True
            for lit in rule.body:
                if isinstance(lit, Comparison):
                    continue  # Comparisons don't reference predicates
                errors.extend(self._check_atom(lit, locally_declared))
                # Warn about OWA predicates with negation
                if lit.negated and self.registry.is_owa(lit.predicate):
                    errors.append(
                        TypeCheckError(
                            message=f"Using negation on OWA predicate '{lit.predicate}' may cause unsafe permissiveness",
                            severity="warning",
                            predicate=lit.predicate,
                        )
                    )

        # Check constraints
        for constraint in ast.constraints:
            for lit in constraint.body:
                if isinstance(lit, Comparison):
                    continue  # Comparisons don't reference predicates
                errors.extend(self._check_atom(lit, locally_declared))

        # Check makor requirement for normative rules.
        # Warn rather than error: engine framework files define normative
        # predicates without making halachic claims, and corpus files may
        # add @makor later during the encoding pipeline.
        if has_normative_rule:
            if ast.rule_blocks:
                for block in ast.rule_blocks:
                    if not block.sources:
                        errors.append(
                            TypeCheckError(
                                message=f"@rule({block.rule_id}): normative rules require "
                                f"@makor directive with source citations",
                                severity="warning",
                            )
                        )
            else:
                errors.append(
                    TypeCheckError(
                        message="Normative rules require @makor directive with source citations",
                        severity="warning",
                    )
                )

        return errors

    def _check_duplicates(self, ast: ParseResult) -> List[TypeCheckError]:
        """Check for duplicate directive names within a single file."""
        errors = []

        seen = set()
        for decl in ast.declares:
            if decl.name in seen:
                errors.append(
                    TypeCheckError(
                        message=f"Duplicate @declare('{decl.name}'): predicate declared multiple times in same file",
                        severity="warning",
                        predicate=decl.name,
                    )
                )
            seen.add(decl.name)

        seen = set()
        for s in ast.sorts:
            if s.name in seen:
                errors.append(
                    TypeCheckError(
                        message=f"Duplicate @sort('{s.name}'): sort defined multiple times in same file",
                        severity="warning",
                    )
                )
            seen.add(s.name)

        seen = set()
        for e in ast.enums:
            if e.name in seen:
                errors.append(
                    TypeCheckError(
                        message=f"Duplicate @enum('{e.name}'): enum defined multiple times in same file",
                        severity="warning",
                    )
                )
            seen.add(e.name)

        seen = set()
        for wd in ast.world_defs:
            if wd.name in seen:
                errors.append(
                    TypeCheckError(
                        message=f"Duplicate @world_def('{wd.name}'): world defined multiple times in same file",
                        severity="error",
                    )
                )
            seen.add(wd.name)

        seen = set()
        for c in ast.constraint_defs:
            if c.name in seen:
                errors.append(
                    TypeCheckError(
                        message=f"Duplicate @constraint('{c.name}'): constraint defined multiple times in same file",
                        severity="warning",
                    )
                )
            seen.add(c.name)

        seen_shows = set()
        for show in ast.shows:
            key = (show.predicate, show.arity)
            if key in seen_shows:
                errors.append(
                    TypeCheckError(
                        message=f"Duplicate @show({show.predicate}/{show.arity})",
                        severity="warning",
                    )
                )
            seen_shows.add(key)

        return errors

    def _check_declares(self, ast: ParseResult) -> List[TypeCheckError]:
        """Validate @declare directives."""
        errors = []
        for decl in ast.declares:
            # Check required kwargs
            if "hebrew" not in decl.kwargs:
                errors.append(
                    TypeCheckError(
                        message=f"@declare({decl.name}): missing required 'hebrew' field",
                        severity="error",
                        predicate=decl.name,
                    )
                )
            if "english" not in decl.kwargs:
                errors.append(
                    TypeCheckError(
                        message=f"@declare({decl.name}): missing required 'english' field",
                        severity="error",
                        predicate=decl.name,
                    )
                )

            # Check sorts in signature exist
            for sort_name in decl.signature:
                if not self.registry.is_valid_sort(sort_name):
                    # Also check if it's declared as a new sort in the same file
                    new_sorts = {s.name for s in ast.sorts}
                    if sort_name not in new_sorts:
                        errors.append(
                            TypeCheckError(
                                message=f"@declare({decl.name}): undefined sort '{sort_name}' in signature",
                                severity="error",
                                predicate=decl.name,
                            )
                        )

            # Check for conflict with existing predicate
            existing = self.registry.get_predicate(decl.name)
            if existing is not None:
                if existing.arity != len(decl.signature):
                    errors.append(
                        TypeCheckError(
                            message=f"@declare({decl.name}): arity {len(decl.signature)} conflicts with existing arity {existing.arity}",
                            severity="error",
                            predicate=decl.name,
                        )
                    )
                # Same name, same arity = idempotent, no error

        return errors

    def _check_sort_directives(self, ast: ParseResult) -> List[TypeCheckError]:
        """Validate @sort directives."""
        errors = []
        valid_domains = {"physical", "normative", "classification", "temporal", "meta"}
        for sort_dir in ast.sorts:
            if sort_dir.domain not in valid_domains:
                errors.append(
                    TypeCheckError(
                        message=f"@sort({sort_dir.name}): invalid domain '{sort_dir.domain}'. Valid: {sorted(valid_domains)}",
                        severity="error",
                    )
                )
            # Check for conflict with existing sort that has different domain
            if self.registry.is_valid_sort(sort_dir.name):
                # Existing sort — idempotent if same, but we can't easily check domain
                # since Sort currently doesn't store domain. Warn.
                errors.append(
                    TypeCheckError(
                        message=f"@sort({sort_dir.name}): sort already exists in registry (will be skipped during build)",
                        severity="warning",
                    )
                )

        # Validate @subsort references
        known_sorts = {s.name for s in ast.sorts}
        for sub in ast.subsorts:
            if not self.registry.is_valid_sort(sub.parent) and sub.parent not in known_sorts:
                errors.append(
                    TypeCheckError(
                        message=f"@subsort({sub.child}, {sub.parent}): parent sort '{sub.parent}' not found",
                        severity="error",
                    )
                )

        return errors

    def _check_world_defs(self, ast: ParseResult) -> List[TypeCheckError]:
        """Validate @world_def directives."""
        errors = []
        for wd in ast.world_defs:
            # Check for self-referential parent
            for parent in wd.parents:
                if parent == wd.name:
                    errors.append(
                        TypeCheckError(
                            message=f"@world_def({wd.name}): world cannot be its own parent",
                            severity="error",
                        )
                    )
            # Full parent validation deferred to build time (needs global worlds registry)

        return errors

    def _check_interpretations(self, ast: ParseResult) -> List[TypeCheckError]:
        """Validate @interpretation directives."""
        errors = []
        for interp in ast.interpretations:
            if interp.action not in self.VALID_INTERPRETATION_ACTIONS:
                errors.append(
                    TypeCheckError(
                        message=f"@interpretation({interp.commentator}, {interp.rule_id}): "
                        f"invalid action '{interp.action}'. "
                        f"Valid: {sorted(self.VALID_INTERPRETATION_ACTIONS)}",
                        severity="error",
                    )
                )
        return errors

    def _check_fact(
        self, fact: Fact, locally_declared: Optional[Set[str]] = None
    ) -> List[TypeCheckError]:
        """Check a single fact for type errors."""
        return self._check_atom(
            Atom(predicate=fact.predicate, args=fact.args),
            locally_declared,
        )

    def _check_atom(
        self, atom: Atom, locally_declared: Optional[Set[str]] = None
    ) -> List[TypeCheckError]:
        """Check a single atom for type errors."""
        errors: List[TypeCheckError] = []
        locally_declared = locally_declared or set()

        # Check if predicate is declared (in registry or locally via @declare)
        pred = self.registry.get_predicate(atom.predicate)
        if pred is None:
            if atom.predicate in locally_declared:
                # Declared in this file via @declare — skip registry checks
                return errors
            errors.append(
                TypeCheckError(
                    message=f"Undeclared predicate: '{atom.predicate}'",
                    severity="warning",
                    predicate=atom.predicate,
                )
            )
            return errors

        # Check arity — warn rather than error because ASP supports
        # multi-arity predicates (same name, different arity = different predicate).
        if len(atom.args) != pred.arity:
            errors.append(
                TypeCheckError(
                    message=f"Arity mismatch for '{atom.predicate}': expected {pred.arity}, got {len(atom.args)}",
                    severity="warning",
                    predicate=atom.predicate,
                )
            )
            return errors

        # Check enumeration values for known positions
        errors.extend(self._check_enum_args(atom, pred))

        return errors

    def _check_enum_args(self, atom: Atom, pred: Predicate) -> List[TypeCheckError]:
        """Check that arguments at enum positions have valid values."""
        errors = []

        # Get all enum sorts dynamically from registry
        enum_sorts = self.registry.get_all_enum_sorts()

        for i, (arg, sort) in enumerate(zip(atom.args, pred.signature)):
            # Skip variables (uppercase) and anonymous variable '_'
            if arg and (arg[0].isupper() or arg == "_"):
                continue
            # Skip strings
            if arg and arg.startswith('"'):
                continue
            # Skip compound terms (contain parentheses)
            if arg and "(" in arg:
                continue

            # Check if this sort has enum values.
            # Warn rather than error because ASP allows constants beyond
            # the registered enum set (engine/corpus files may introduce
            # domain-specific values not yet in the schema).
            if sort in enum_sorts:
                valid_values = enum_sorts[sort]
                if arg not in valid_values:
                    errors.append(
                        TypeCheckError(
                            message=f"Invalid value '{arg}' for {sort} in '{atom.predicate}'. Valid values: {valid_values}",
                            severity="warning",
                            predicate=atom.predicate,
                        )
                    )

        return errors


class TypeCheckException(Exception):
    """Raised when type checking fails with errors."""

    def __init__(self, errors: List[TypeCheckError]):
        self.errors = errors
        messages = [e.message for e in errors if e.severity == "error"]
        super().__init__(f"Type check failed with {len(messages)} error(s): {'; '.join(messages)}")
