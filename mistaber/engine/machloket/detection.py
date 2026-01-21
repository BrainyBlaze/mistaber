"""Machloket detection for cross-world disputes."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from mistaber.engine.engine import HsrsEngine


@dataclass
class Machloket:
    """Represents a halachic dispute between authorities."""

    topic: str
    opinions: Dict[str, str]  # world -> conclusion
    sources: Dict[str, str] = field(default_factory=dict)  # world -> makor


class MachloketDetector:
    """Detects disputes between halachic authorities (worlds)."""

    def __init__(self, engine: "HsrsEngine"):
        self.engine = engine

    def find_machloket(self, pattern: str) -> List[Machloket]:
        """
        Find all machloket for a given pattern across all worlds.

        Args:
            pattern: ASP pattern like "status(X, Y)"

        Returns:
            List of Machloket objects
        """
        # Get all worlds
        world_results = self.engine.query("world(W)")
        worlds = [r["W"] for r in world_results]

        return self.find_machloket_between(pattern, worlds)

    def find_machloket_between(
        self,
        pattern: str,
        worlds: List[str]
    ) -> List[Machloket]:
        """
        Find machloket between specific worlds.

        Args:
            pattern: ASP pattern
            worlds: List of worlds to compare

        Returns:
            List of Machloket objects
        """
        # Collect conclusions per world
        conclusions: Dict[str, Dict[str, str]] = {}  # topic -> {world: value}

        for world in worlds:
            # Query holds/2 for this world
            results = self._query_world(pattern, world)
            for topic, value in results:
                if topic not in conclusions:
                    conclusions[topic] = {}
                conclusions[topic][world] = value

        # Find disputes (different conclusions for same topic)
        machloket_list = []
        for topic, opinions in conclusions.items():
            values = set(opinions.values())
            if len(values) > 1:
                # Dispute found
                machloket_list.append(Machloket(
                    topic=topic,
                    opinions=opinions
                ))

        return machloket_list

    def _query_world(self, pattern: str, world: str) -> List[tuple]:
        """Query for pattern in specific world via holds/2."""
        results = []

        # Parse pattern to get predicate structure
        # e.g., "status(fish_dairy, X)" -> pred="status", args=["fish_dairy", "X"]
        pred_name = pattern.split("(")[0]
        args_str = pattern.split("(")[1].rstrip(")")
        args = [a.strip() for a in args_str.split(",")]

        # Find the topic (first non-variable arg) and value variable
        topic_idx = None
        value_idx = None
        for i, arg in enumerate(args):
            if arg[0].isupper():
                value_idx = i
            else:
                topic_idx = i

        # Query holds/2 atoms
        with self.engine._ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "holds" and len(atom.arguments) == 2:
                        prop = atom.arguments[0]
                        w = str(atom.arguments[1])

                        if w == world and prop.name == pred_name:
                            if topic_idx is not None and value_idx is not None:
                                topic = str(prop.arguments[topic_idx])
                                value = str(prop.arguments[value_idx])
                                results.append((topic, value))
                break

        return results
