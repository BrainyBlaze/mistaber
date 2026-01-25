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
        self, scenario: str, query: str, world: str = "base"
    ) -> Dict[str, Any]:
        """
        Analyze a scenario with additional facts.

        Args:
            scenario: Additional ASP facts
            query: Query pattern to evaluate
            world: World context

        Returns:
            Analysis results with derived atoms
        """
        return self._engine.analyze(scenario, world)

    def explain(
        self, atom: str, world: str = "base", facts: str = ""
    ) -> Dict[str, Any]:
        """
        Get derivation explanation for an atom.

        Args:
            atom: Atom to explain
            world: World context
            facts: Additional facts

        Returns:
            Derivation tree
        """
        return self._engine.explain(atom, world, facts)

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
