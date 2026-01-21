"""World DAG validation for Kripke semantics."""

from collections import defaultdict
from typing import List, Tuple, Optional


class CyclicWorldError(Exception):
    """Raised when world accessibility graph contains a cycle."""

    def __init__(self, cycle: List[str]):
        self.cycle = cycle
        super().__init__(f"Cycle detected in world DAG: {' -> '.join(cycle)}")


class WorldDAGValidator:
    """Validates that world accessibility relations form a DAG (no cycles)."""

    def validate(self, edges: List[Tuple[str, Optional[str]]]) -> bool:
        """
        Validate that edges form a DAG.

        Args:
            edges: List of (child, parent) tuples. Parent=None means root.

        Returns:
            True if valid DAG.

        Raises:
            CyclicWorldError: If cycle detected.
        """
        if not edges:
            return True

        # Build adjacency list
        graph = defaultdict(list)
        nodes = set()

        for child, parent in edges:
            nodes.add(child)
            if parent is not None:
                nodes.add(parent)
                graph[child].append(parent)

        # DFS cycle detection
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {node: WHITE for node in nodes}
        path = []

        def dfs(node: str) -> bool:
            """Returns True if cycle found."""
            color[node] = GRAY
            path.append(node)

            for neighbor in graph[node]:
                if color[neighbor] == GRAY:
                    # Found cycle
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    raise CyclicWorldError(cycle)
                elif color[neighbor] == WHITE:
                    if dfs(neighbor):
                        return True

            path.pop()
            color[node] = BLACK
            return False

        for node in nodes:
            if color[node] == WHITE:
                dfs(node)

        return True
