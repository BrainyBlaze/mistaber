# core/engine/engine.py
"""HsrsEngine - Main interface for halachic reasoning."""

from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import clingo
except ImportError:
    raise ImportError("clingo is required. Install with: pip install clingo")

from core.engine.kripke import WorldManager


class HsrsEngine:
    """
    Main engine for halachic symbolic reasoning.

    Provides query interface for multi-world reasoning using
    Kripke semantics.
    """

    def __init__(
        self,
        ontology_path: Path,
        default_world: str = "base"
    ):
        """
        Initialize the engine.

        Args:
            ontology_path: Path to ontology directory
            default_world: Default world for queries
        """
        self.ontology_path = Path(ontology_path)
        self.default_world = default_world
        self._world_manager = WorldManager()
        self._ctl: Optional[clingo.Control] = None
        self._is_loaded = False

        self._load_ontology()

    @property
    def is_loaded(self) -> bool:
        """Return True if ontology is loaded."""
        return self._is_loaded

    def _load_ontology(self) -> None:
        """Load all ontology files."""
        self._ctl = clingo.Control(["--warn=none"])

        # Load schema files
        schema_dir = self.ontology_path / "schema"
        if schema_dir.exists():
            for lp_file in schema_dir.glob("*.lp"):
                self._ctl.load(str(lp_file))

        # Load base ontology files
        base_dir = self.ontology_path / "base"
        if base_dir.exists():
            for lp_file in base_dir.glob("*.lp"):
                self._ctl.load(str(lp_file))

        # Load world definitions
        worlds_dir = self.ontology_path / "worlds"
        if worlds_dir.exists():
            for lp_file in worlds_dir.glob("*.lp"):
                self._ctl.load(str(lp_file))

        # Ground the program
        self._ctl.ground([("base", [])])
        self._is_loaded = True

    def query(self, pattern: str) -> List[Dict[str, Any]]:
        """
        Query for atoms matching a pattern.

        Args:
            pattern: ASP atom pattern like "world(X)" or "forbidden(W, A, F, C)"

        Returns:
            List of dicts with variable bindings
        """
        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        # Parse pattern to extract predicate and variables
        # Simple parsing for now - assumes pattern like "pred(X, Y, ...)"
        pred_name = pattern.split("(")[0]

        results = []
        with self._ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == pred_name:
                        # Extract variable bindings
                        binding = {}
                        args = pattern.split("(")[1].rstrip(")").split(",")
                        args = [a.strip() for a in args]

                        for i, arg in enumerate(args):
                            if arg and arg[0].isupper():
                                # It's a variable
                                if i < len(atom.arguments):
                                    binding[arg] = str(atom.arguments[i])

                        if binding:
                            results.append(binding)
                break  # Only need one model for basic queries

        return results
