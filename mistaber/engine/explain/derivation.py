"""Derivation tree structures for explanation."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Derivation:
    """
    Represents a derivation tree node.

    Each node contains:
    - The conclusion (derived atom)
    - The rule that derived it
    - The world it holds in
    - Its madrega (obligation level)
    - Source citations (makor)
    - Premise derivations (recursive)
    - Inheritance info (if inherited from parent world)
    """

    conclusion: str
    rule_id: str
    world: str
    madrega: Optional[str] = None
    makor: List[str] = field(default_factory=list)
    certainty: str = "vadai"
    premises: List["Derivation"] = field(default_factory=list)
    inherited_from: Optional[str] = None
    interpretation: Optional[str] = None


class DerivationBuilder:
    """Builder pattern for creating Derivation objects."""

    def __init__(self):
        self._conclusion: Optional[str] = None
        self._rule_id: Optional[str] = None
        self._world: Optional[str] = None
        self._madrega: Optional[str] = None
        self._makor: List[str] = []
        self._certainty: str = "vadai"
        self._premises: List[Derivation] = []
        self._inherited_from: Optional[str] = None
        self._interpretation: Optional[str] = None

    def set_conclusion(self, conclusion: str) -> "DerivationBuilder":
        self._conclusion = conclusion
        return self

    def set_rule_id(self, rule_id: str) -> "DerivationBuilder":
        self._rule_id = rule_id
        return self

    def set_world(self, world: str) -> "DerivationBuilder":
        self._world = world
        return self

    def set_madrega(self, madrega: str) -> "DerivationBuilder":
        self._madrega = madrega
        return self

    def add_makor(self, makor: str) -> "DerivationBuilder":
        self._makor.append(makor)
        return self

    def set_certainty(self, certainty: str) -> "DerivationBuilder":
        self._certainty = certainty
        return self

    def add_premise(self, premise: Derivation) -> "DerivationBuilder":
        self._premises.append(premise)
        return self

    def set_inherited_from(self, world: str) -> "DerivationBuilder":
        self._inherited_from = world
        return self

    def set_interpretation(self, commentator: str) -> "DerivationBuilder":
        self._interpretation = commentator
        return self

    def build(self) -> Derivation:
        """Build the Derivation object."""
        if not self._conclusion:
            raise ValueError("Conclusion is required")

        return Derivation(
            conclusion=self._conclusion,
            rule_id=self._rule_id or "",
            world=self._world or "base",
            madrega=self._madrega,
            makor=self._makor,
            certainty=self._certainty,
            premises=self._premises,
            inherited_from=self._inherited_from,
            interpretation=self._interpretation,
        )
