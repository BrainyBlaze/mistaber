"""
HLL Normalizer.
Transforms surface syntax to normalized ASP predicates.

Surface forms (Hebrew-friendly):
  - issur(action, X) -> forbidden(W, action, X, Ctx)
  - mutar(action, X) -> permitted(W, action, X, Ctx)
  - basar(X) -> food_type(X, basar)
  - chalav(X) -> food_type(X, chalav)
  - parve(X) -> food_type(X, parve)
"""

from typing import List, Optional, Union

from mistaber.dsl.compiler.parser import (
    Atom,
    Comparison,
    Constraint,
    Fact,
    ParseResult,
    Rule,
)


class NormalizationError(Exception):
    """Raised when normalization fails."""

    pass


class Normalizer:
    """
    Normalizes HLL surface syntax to canonical ASP predicates.
    """

    # Surface predicates that expand to food_type/2
    FOOD_TYPE_SHORTCUTS = {
        "basar": "basar",
        "chalav": "chalav",
        "parve": "parve",
        "beheima": "beheima",
        "chaya": "chaya",
        "of": "of",
        "dag": "dag",
        "mashkeh": "mashkeh",
        "tavlin": "tavlin",
    }

    def normalize(self, ast: ParseResult) -> ParseResult:
        """
        Normalize an HLL AST by expanding surface syntax.
        Returns a new ParseResult with normalized predicates.
        """
        result = ParseResult(
            world=ast.world,
            rule_id=ast.rule_id,
            sources=list(ast.sources) if ast.sources else None,
            madrega=ast.madrega,
            # Pass through all declaration directives unchanged
            declares=list(ast.declares),
            sorts=list(ast.sorts),
            subsorts=list(ast.subsorts),
            enums=list(ast.enums),
            world_defs=list(ast.world_defs),
            endorsements=list(ast.endorsements),
            interprets_list=list(ast.interprets_list),
            interpretations=list(ast.interpretations),
            shows=list(ast.shows),
            encoding_notes=list(ast.encoding_notes),
            constraint_defs=list(ast.constraint_defs),
        )

        # Normalize facts
        for fact in ast.facts:
            normalized_facts = self._normalize_fact(fact, ast.world)
            result.facts.extend(normalized_facts)

        # Normalize rules
        for rule in ast.rules:
            normalized_rule = self._normalize_rule(rule, ast.world)
            result.rules.append(normalized_rule)

        # Normalize constraints
        for constraint in ast.constraints:
            normalized_constraint = self._normalize_constraint(constraint, ast.world)
            result.constraints.append(normalized_constraint)

        return result

    def _normalize_fact(self, fact: Fact, world: Optional[str] = None) -> list[Fact]:
        """Normalize a single fact, potentially expanding to multiple facts."""
        # Check for food type shortcuts
        if fact.predicate in self.FOOD_TYPE_SHORTCUTS:
            if len(fact.args) != 1:
                raise NormalizationError(
                    f"{fact.predicate}() expects exactly 1 argument, got {len(fact.args)}"
                )
            category = self.FOOD_TYPE_SHORTCUTS[fact.predicate]
            return [Fact(predicate="food_type", args=[fact.args[0], category])]

        # Check for issur/mutar shortcuts
        if fact.predicate == "issur":
            if len(fact.args) != 2:
                raise NormalizationError(
                    f"issur() expects exactly 2 arguments, got {len(fact.args)}"
                )
            # issur(action, food) -> forbidden(W, action, food, ctx_normal)
            w = world if world else "W"
            return [Fact(predicate="forbidden", args=[w, fact.args[0], fact.args[1], "ctx_normal"])]

        if fact.predicate == "mutar":
            if len(fact.args) != 2:
                raise NormalizationError(
                    f"mutar() expects exactly 2 arguments, got {len(fact.args)}"
                )
            # mutar(action, food) -> permitted(W, action, food, ctx_normal)
            w = world if world else "W"
            return [Fact(predicate="permitted", args=[w, fact.args[0], fact.args[1], "ctx_normal"])]

        # No normalization needed
        return [fact]

    def _normalize_rule(self, rule: Rule, world: Optional[str] = None) -> Rule:
        """Normalize a rule's head and body."""
        normalized_head = self._normalize_atom(rule.head, world)
        normalized_body: List[Union[Atom, Comparison]] = []
        for lit in rule.body:
            if isinstance(lit, Comparison):
                normalized_body.append(lit)  # Pass comparisons through unchanged
            else:
                normalized_body.append(self._normalize_atom(lit, world))
        return Rule(head=normalized_head, body=normalized_body)

    def _normalize_constraint(
        self, constraint: Constraint, world: Optional[str] = None
    ) -> Constraint:
        """Normalize a constraint's body."""
        normalized_body: List[Union[Atom, Comparison]] = []
        for lit in constraint.body:
            if isinstance(lit, Comparison):
                normalized_body.append(lit)  # Pass comparisons through unchanged
            else:
                normalized_body.append(self._normalize_atom(lit, world))
        return Constraint(body=normalized_body)

    def _normalize_atom(self, atom: Atom, world: Optional[str] = None) -> Atom:
        """Normalize a single atom."""
        # Check for food type shortcuts
        if atom.predicate in self.FOOD_TYPE_SHORTCUTS:
            if len(atom.args) != 1:
                raise NormalizationError(
                    f"{atom.predicate}() expects exactly 1 argument, got {len(atom.args)}"
                )
            category = self.FOOD_TYPE_SHORTCUTS[atom.predicate]
            return Atom(predicate="food_type", args=[atom.args[0], category], negated=atom.negated)

        # Check for issur/mutar shortcuts
        if atom.predicate == "issur":
            if len(atom.args) != 2:
                raise NormalizationError(
                    f"issur() expects exactly 2 arguments, got {len(atom.args)}"
                )
            w = world if world else "W"
            return Atom(
                predicate="forbidden",
                args=[w, atom.args[0], atom.args[1], "ctx_normal"],
                negated=atom.negated,
            )

        if atom.predicate == "mutar":
            if len(atom.args) != 2:
                raise NormalizationError(
                    f"mutar() expects exactly 2 arguments, got {len(atom.args)}"
                )
            w = world if world else "W"
            return Atom(
                predicate="permitted",
                args=[w, atom.args[0], atom.args[1], "ctx_normal"],
                negated=atom.negated,
            )

        # No normalization needed
        return atom
