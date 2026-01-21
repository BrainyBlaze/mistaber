"""World management for Kripke semantics."""

from typing import Dict, List, Optional, Set
from mistaber.engine.kripke.validation import WorldDAGValidator, CyclicWorldError


class WorldNotFoundError(Exception):
    """Raised when referencing a non-existent world."""
    pass


class WorldManager:
    """
    Manages the world DAG for Kripke semantics.

    Worlds form a directed acyclic graph where edges represent
    accessibility (inheritance) relations.
    """

    def __init__(self):
        self._worlds: Set[str] = set()
        self._parents: Dict[str, List[str]] = {}
        self._validator = WorldDAGValidator()
        self._actual_world: Optional[str] = None

    @property
    def worlds(self) -> Set[str]:
        """Return all registered worlds."""
        return self._worlds.copy()

    @property
    def actual_world(self) -> Optional[str]:
        """Return the designated actual world."""
        return self._actual_world

    def add_world(
        self,
        name: str,
        parent: Optional[str] = None,
        parents: Optional[List[str]] = None
    ) -> None:
        """
        Add a world to the DAG.

        Args:
            name: World identifier
            parent: Single parent world (shorthand)
            parents: List of parent worlds (for multiple inheritance)

        Raises:
            WorldNotFoundError: If any parent doesn't exist
            CyclicWorldError: If adding would create a cycle
        """
        # Collect all parents
        all_parents = []
        if parent:
            all_parents.append(parent)
        if parents:
            all_parents.extend(parents)

        # Validate parents exist
        for p in all_parents:
            if p not in self._worlds:
                raise WorldNotFoundError(f"Parent world '{p}' does not exist")

        # Check for cycles before adding
        if name in self._worlds and all_parents:
            # Re-adding with new parents - check for cycle
            test_edges = self._get_all_edges()
            for p in all_parents:
                test_edges.append((name, p))
            self._validator.validate(test_edges)

        # Add world
        self._worlds.add(name)
        if name not in self._parents:
            self._parents[name] = []
        self._parents[name].extend(all_parents)

    def get_parents(self, world: str) -> List[str]:
        """Get direct parents of a world."""
        if world not in self._worlds:
            raise WorldNotFoundError(f"World '{world}' does not exist")
        return self._parents.get(world, []).copy()

    def get_ancestors(self, world: str) -> List[str]:
        """
        Get all ancestors (transitive parents) of a world.

        Returns ancestors in BFS order (closest first).
        """
        if world not in self._worlds:
            raise WorldNotFoundError(f"World '{world}' does not exist")

        ancestors = []
        visited = set()
        queue = self._parents.get(world, [])[:]

        while queue:
            current = queue.pop(0)
            if current not in visited:
                visited.add(current)
                ancestors.append(current)
                queue.extend(self._parents.get(current, []))

        return ancestors

    def set_actual_world(self, world: str) -> None:
        """Set the designated actual world."""
        if world not in self._worlds:
            raise WorldNotFoundError(f"World '{world}' does not exist")
        self._actual_world = world

    def _get_all_edges(self) -> List[tuple]:
        """Get all edges in the DAG."""
        edges = []
        for child, parents in self._parents.items():
            for parent in parents:
                edges.append((child, parent))
        return edges
