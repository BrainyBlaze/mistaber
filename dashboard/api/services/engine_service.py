"""Engine service wrapping HsrsEngine."""

from pathlib import Path
from typing import Any, Dict, List, Optional

from mistaber.engine import HsrsEngine


class EngineService:
    """Service wrapper for HsrsEngine."""

    def __init__(self, ontology_path: Path):
        """Initialize engine with ontology path."""
        self._engine = HsrsEngine(ontology_path)

    @property
    def is_loaded(self) -> bool:
        """Return True if engine is loaded."""
        return self._engine.is_loaded

    def query(self, pattern: str, world: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Execute a query pattern.

        Args:
            pattern: ASP query pattern (e.g., "world(X)")
            world: Optional world context

        Returns:
            List of result dictionaries with variable bindings
        """
        return self._engine.query(pattern)

    def compare(
        self, pattern: str, worlds: List[str]
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Compare query results across multiple worlds.

        Args:
            pattern: ASP query pattern
            worlds: List of world names to compare

        Returns:
            Dict mapping world names to results
        """
        return self._engine.compare(pattern, worlds)

    def analyze(
        self, scenario: str, world: str = "base"
    ) -> Dict[str, Any]:
        """
        Analyze a scenario with additional facts.

        Args:
            scenario: Additional ASP facts
            world: World context

        Returns:
            Analysis results with derived atoms
        """
        return self._engine.analyze(scenario, world)

    def explain(
        self, atom: str, world: str = "base", additional_facts: str = ""
    ) -> Dict[str, Any]:
        """
        Get derivation explanation for an atom.

        Args:
            atom: Atom to explain
            world: World context
            additional_facts: Additional facts

        Returns:
            Derivation tree
        """
        return self._engine.explain(atom, world, additional_facts)

    def get_worlds(self) -> List[Dict[str, Any]]:
        """
        Get all worlds with their relationships.

        Returns:
            List of world info dicts
        """
        worlds_result = self._engine.query("world(W)")
        accessible_result = self._engine.query("accessible(Child, Parent)")

        # Build world info
        worlds = []
        for w in worlds_result:
            world_id = w["W"]
            # Find parent
            parent = None
            children = []
            for a in accessible_result:
                if a["Child"] == world_id:
                    parent = a["Parent"]
                if a["Parent"] == world_id:
                    children.append(a["Child"])

            worlds.append({
                "id": world_id,
                "name": world_id,
                "parent": parent,
                "children": children,
            })

        return worlds

    def get_predicates(self) -> Dict[str, Any]:
        """
        Get predicate registry.

        Returns:
            Dict with predicates and sorts
        """
        # Define known predicates (from schema/predicate_registry)
        predicates = [
            {"name": "issur", "arity": 3, "category": "normative",
             "signature": ["action", "mixture", "madrega"], "cwa": False,
             "description": "Prohibition on action for mixture at level"},
            {"name": "heter", "arity": 2, "category": "normative",
             "signature": ["action", "mixture"], "cwa": False,
             "description": "Permission for action on mixture"},
            {"name": "sakana", "arity": 1, "category": "normative",
             "signature": ["mixture"], "cwa": False,
             "description": "Health danger applies to mixture"},
            {"name": "holds", "arity": 2, "category": "world",
             "signature": ["proposition", "world"], "cwa": False,
             "description": "Proposition holds in world"},
            {"name": "asserts", "arity": 2, "category": "world",
             "signature": ["world", "proposition"], "cwa": False,
             "description": "World directly asserts proposition"},
            {"name": "override", "arity": 3, "category": "world",
             "signature": ["world", "proposition", "value"], "cwa": False,
             "description": "World overrides inherited proposition"},
            {"name": "accessible", "arity": 2, "category": "world",
             "signature": ["world", "world"], "cwa": True,
             "description": "Child world inherits from parent"},
            {"name": "world", "arity": 1, "category": "world",
             "signature": ["world"], "cwa": True,
             "description": "Declares a world"},
            {"name": "machloket", "arity": 4, "category": "world",
             "signature": ["topic", "world", "world", "entity"], "cwa": False,
             "description": "Dispute between authorities"},
            {"name": "food", "arity": 1, "category": "definitional",
             "signature": ["food"], "cwa": True,
             "description": "Declares a food item"},
            {"name": "food_type", "arity": 2, "category": "definitional",
             "signature": ["food", "food_category"], "cwa": True,
             "description": "Assigns food category"},
            {"name": "mixture", "arity": 1, "category": "definitional",
             "signature": ["mixture"], "cwa": True,
             "description": "Declares a mixture"},
            {"name": "contains", "arity": 2, "category": "definitional",
             "signature": ["mixture", "food"], "cwa": True,
             "description": "Mixture contains food"},
            {"name": "rule", "arity": 1, "category": "metadata",
             "signature": ["rule_id"], "cwa": True,
             "description": "Declares a rule ID"},
            {"name": "makor", "arity": 2, "category": "metadata",
             "signature": ["rule_id", "source"], "cwa": True,
             "description": "Rule source citation"},
            {"name": "madrega", "arity": 2, "category": "metadata",
             "signature": ["rule_id", "level"], "cwa": True,
             "description": "Rule normative level"},
            {"name": "scope", "arity": 2, "category": "metadata",
             "signature": ["rule_id", "world"], "cwa": True,
             "description": "Rule applies in world"},
        ]

        sorts = [
            {"name": "action", "values": ["achiila", "bishul", "hanaah"]},
            {"name": "madrega", "values": ["d_oraita", "d_rabanan", "minhag", "chumra"]},
            {"name": "food_category", "values": ["basar", "chalav", "dag", "of", "chaya", "beheima", "parve"]},
            {"name": "world", "values": ["base", "mechaber", "rema", "gra", "sefardi_yo", "ashk_mb", "ashk_ah"]},
            {"name": "context", "values": ["lechatchila", "bediavad", "shaas_hadchak"]},
        ]

        return {"predicates": predicates, "sorts": sorts}
