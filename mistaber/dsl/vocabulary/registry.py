"""Predicate registry loader and validator.

This module provides classes for loading and validating the canonical
predicate registry from base.yaml. It supports sort validation, arity
checking, and closed/open world assumption queries.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import yaml


@dataclass
class Sort:
    """Represents a sort (type) in the predicate registry.

    Sorts can be simple names (from the sorts list) or classification
    sorts that have enumeration values (from the enumerations dict).
    """

    name: str
    description: Optional[str] = None


@dataclass
class Predicate:
    """Represents a predicate in the registry.

    Attributes:
        name: Predicate name (e.g., "is_food", "food_cat")
        arity: Number of arguments
        signature: List of sort names for each argument
        hebrew: Hebrew term/translation
        english: English description
        cwa: Closed World Assumption (True) or Open World Assumption (False)
        mandatory: Whether this predicate must be specified (optional)
        derived: Whether this predicate is derived from others (optional)
        note: Additional documentation (optional)
        safe_negation: Explicit exception for OWA predicates where negation-as-failure
            is architecturally intentional and safe. Does NOT change CWA semantics —
            the predicate remains open-world. It only suppresses the type checker
            warning for ``not pred(...)`` usage. Each use must be justified: the
            predicate's absence in a world must have a well-defined closed meaning
            (e.g., "world didn't address this topic") rather than representing
            genuine epistemic uncertainty. Requires review — this is a targeted
            waiver, not a blanket escape hatch.
    """

    name: str
    arity: int
    signature: List[str]
    hebrew: str
    english: str
    cwa: bool
    mandatory: bool = False
    derived: bool = False
    note: Optional[str] = None
    safe_negation: bool = False


class PredicateRegistry:
    """Registry for all predicates, sorts, and enumerations.

    Loads and validates the canonical predicate registry from base.yaml.
    Provides methods for querying predicates, validating arities and sorts,
    and checking closed/open world assumptions.
    """

    def __init__(self):
        """Initialize an empty registry."""
        self._predicates: Dict[str, Predicate] = {}
        self._sorts: Dict[str, Sort] = {}
        self._enumerations: Dict[str, List[str]] = {}

    @classmethod
    def load(cls, path: Path) -> "PredicateRegistry":
        """Load registry from YAML file.

        Args:
            path: Path to base.yaml file

        Returns:
            Loaded PredicateRegistry instance

        Raises:
            FileNotFoundError: If the YAML file doesn't exist
            yaml.YAMLError: If the YAML is malformed
            KeyError: If required keys are missing from YAML
            ValueError: If predicate validation fails (arity/signature mismatch or undefined sorts)
        """
        registry = cls()

        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        # Load sorts (supports both old flat list and new object format)
        if "sorts" in data:
            for sort_entry in data["sorts"]:
                if isinstance(sort_entry, str):
                    sort_name = sort_entry
                else:
                    sort_name = sort_entry["name"]
                registry._sorts[sort_name] = Sort(name=sort_name)

        # Load predicates
        if "predicates" in data:
            for pred_data in data["predicates"]:
                predicate = Predicate(
                    name=pred_data["name"],
                    arity=pred_data["arity"],
                    signature=pred_data["signature"],
                    hebrew=pred_data["hebrew"],
                    english=pred_data["english"],
                    cwa=pred_data.get("cwa", True),
                    mandatory=pred_data.get("mandatory", False),
                    derived=pred_data.get("derived", False),
                    note=pred_data.get("note"),
                    safe_negation=pred_data.get("safe_negation", False),
                )
                registry._predicates[predicate.name] = predicate

        # Load enumerations
        if "enumerations" in data:
            registry._enumerations = data["enumerations"]

        # Validate predicates after loading
        registry._validate_predicates()

        return registry

    def _validate_predicates(self):
        """Validate predicate integrity after loading.

        Checks:
        1. Arity matches signature length
        2. All sorts in signatures are defined

        Raises:
            ValueError: If validation fails
        """
        for pred_name, predicate in self._predicates.items():
            # Validate arity matches signature length
            if predicate.arity != len(predicate.signature):
                raise ValueError(
                    f"Predicate '{pred_name}' has arity {predicate.arity} "
                    f"but signature length {len(predicate.signature)}. "
                    f"Signature: {predicate.signature}"
                )

            # Validate all sorts in signature are defined
            for sort_name in predicate.signature:
                if not self.is_valid_sort(sort_name):
                    raise ValueError(
                        f"Predicate '{pred_name}' references undefined sort '{sort_name}' "
                        f"in signature {predicate.signature}. "
                        f"Valid sorts: {sorted(self._sorts.keys())}"
                    )

    def get_predicate(self, name: str) -> Optional[Predicate]:
        """Retrieve a predicate by name.

        Args:
            name: Predicate name

        Returns:
            Predicate instance or None if not found
        """
        return self._predicates.get(name)

    def validate_arity(self, name: str, arity: int) -> bool:
        """Validate that a predicate has the expected arity.

        Args:
            name: Predicate name
            arity: Expected number of arguments

        Returns:
            True if arity matches, False otherwise
        """
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return pred.arity == arity

    def is_cwa(self, name: str) -> bool:
        """Check if predicate uses Closed World Assumption.

        Args:
            name: Predicate name

        Returns:
            True if CWA, False if OWA or predicate not found
        """
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return pred.cwa

    def is_owa(self, name: str) -> bool:
        """Check if predicate uses Open World Assumption.

        Args:
            name: Predicate name

        Returns:
            True if OWA, False if CWA or predicate not found
        """
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return not pred.cwa

    def is_unsafe_owa_negation(self, name: str) -> bool:
        """Check if negating this predicate is potentially unsafe.

        Returns True for OWA predicates that have NOT been marked
        safe_negation=true. Predicates like asserts/endorses are OWA
        but their negation is architecturally safe (e.g., "world didn't
        explicitly state this" is a valid closed-world check within
        that world's own assertions).

        Args:
            name: Predicate name

        Returns:
            True if OWA and negation is not marked safe
        """
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return not pred.cwa and not pred.safe_negation

    def get_sorts(self) -> List[str]:
        """Get list of all sort names.

        Returns:
            List of sort names
        """
        return list(self._sorts.keys())

    def is_valid_sort(self, name: str) -> bool:
        """Check if a sort name is valid.

        Args:
            name: Sort name to validate

        Returns:
            True if sort exists, False otherwise
        """
        return name in self._sorts

    def get_signature(self, name: str) -> Optional[List[str]]:
        """Get the signature (list of sorts) for a predicate.

        Args:
            name: Predicate name

        Returns:
            List of sort names, or None if predicate not found
        """
        pred = self.get_predicate(name)
        if pred is None:
            return None
        return pred.signature

    def validate_sorts(self, pred_name: str, arg_sorts: List[str]) -> bool:
        """Validate that argument sorts match predicate signature.

        Args:
            pred_name: Predicate name
            arg_sorts: List of sort names for arguments

        Returns:
            True if sorts match signature, False otherwise
        """
        pred = self.get_predicate(pred_name)
        if pred is None:
            return False

        # Check arity first
        if len(arg_sorts) != pred.arity:
            return False

        # Check each sort matches
        return arg_sorts == pred.signature

    def is_mandatory(self, name: str) -> bool:
        """Check if predicate is mandatory.

        Args:
            name: Predicate name

        Returns:
            True if mandatory, False otherwise
        """
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return pred.mandatory

    def is_derived(self, name: str) -> bool:
        """Check if predicate is derived.

        Args:
            name: Predicate name

        Returns:
            True if derived, False otherwise
        """
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return pred.derived

    def get_enum_values(self, enum_name: str) -> Optional[List[str]]:
        """Get valid values for an enumeration sort.

        Args:
            enum_name: Enumeration name (e.g., "food_category", "action_type")

        Returns:
            List of valid enumeration values, or None if not found
        """
        return self._enumerations.get(enum_name)

    def get_all_enum_sorts(self) -> Dict[str, List[str]]:
        """Get all enumeration sorts and their valid values.

        Returns:
            Dictionary mapping sort names to their valid enumeration values
        """
        return self._enumerations

    # Convenience properties for accessing specific enumerations
    @property
    def action_types(self) -> List[str]:
        """Get list of valid action_type values."""
        return self._enumerations.get("action_type", [])

    @property
    def issur_types(self) -> List[str]:
        """Get list of valid issur_type values."""
        return self._enumerations.get("issur_type", [])

    @property
    def food_categories(self) -> List[str]:
        """Get list of valid food_category values."""
        return self._enumerations.get("food_category", [])

    @property
    def temp_statuses(self) -> List[str]:
        """Get list of valid temp_status values."""
        return self._enumerations.get("temp_status", [])

    @property
    def kli_statuses(self) -> List[str]:
        """Get list of valid kli_status values."""
        return self._enumerations.get("kli_status", [])

    @property
    def madrega_types(self) -> List[str]:
        """Get list of valid madrega_type values."""
        return self._enumerations.get("madrega_type", [])

    @property
    def status_types(self) -> List[str]:
        """Get list of valid status_type values."""
        return self._enumerations.get("status_type", [])

    @property
    def stringency_levels(self) -> List[str]:
        """Get list of valid stringency_level values."""
        return self._enumerations.get("stringency_level", [])

    @property
    def shiur_types(self) -> List[str]:
        """Get list of valid shiur_type values."""
        return self._enumerations.get("shiur_type", [])

    @property
    def context_types(self) -> List[str]:
        """Get list of valid context values."""
        return self._enumerations.get("context", [])

    @property
    def policy_types(self) -> List[str]:
        """Get list of valid policy_type values."""
        return self._enumerations.get("policy_type", [])
