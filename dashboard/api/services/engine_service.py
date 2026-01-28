"""Engine service wrapping HsrsEngine.

This service provides a clean interface between the FastAPI routes and the
underlying HsrsEngine, handling:
- Engine lifecycle management
- Query execution with world context
- Predicate registry loading from vocabulary files
- World statistics computation
"""

import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from mistaber.engine import HsrsEngine

logger = logging.getLogger(__name__)


class EngineService:
    """Service wrapper for HsrsEngine with enhanced functionality.

    Provides:
    - All HsrsEngine methods with consistent error handling
    - World statistics (assertion/override counts)
    - Predicate registry loaded from vocabulary YAML
    - Pattern filtering for analyze results
    """

    def __init__(self, ontology_path: Path):
        """Initialize engine with ontology path.

        Args:
            ontology_path: Path to the ontology directory

        Raises:
            RuntimeError: If ontology cannot be loaded
        """
        self._ontology_path = ontology_path
        self._engine = HsrsEngine(ontology_path)
        self._predicate_registry: Optional[Dict[str, Any]] = None

        if not self._engine.is_loaded:
            raise RuntimeError(f"Failed to load ontology from {ontology_path}")

        logger.info(f"EngineService initialized with ontology at {ontology_path}")

    @property
    def is_loaded(self) -> bool:
        """Return True if engine is loaded."""
        return self._engine.is_loaded

    @property
    def ontology_path(self) -> Path:
        """Return the ontology path."""
        return self._ontology_path

    def get_atom_count(self) -> int:
        """Get count of atoms in current model.

        Returns:
            Number of atoms in the loaded model
        """
        try:
            all_atoms = self._engine.query("_")
            return len(all_atoms) if all_atoms else 0
        except Exception as e:
            logger.warning(f"Failed to count atoms: {e}")
            return 0

    # =========================================================================
    # Query Methods
    # =========================================================================

    def query(
        self, pattern: str, policy: Optional[Dict[str, str]] = None
    ) -> List[Dict[str, Any]]:
        """Execute a query pattern.

        Args:
            pattern: ASP query pattern (e.g., "world(X)", "forbidden(W,A,S,C)")
            policy: Optional policy overrides for interpretation

        Returns:
            List of result dictionaries with variable bindings
        """
        logger.debug(f"Query: pattern={pattern}, policy={policy}")
        return self._engine.query(pattern, policy=policy)

    def ask(self, atom: str, world: Optional[str] = None) -> bool:
        """Boolean query - does this atom hold?

        Args:
            atom: Ground atom to check
            world: Optional world context

        Returns:
            True if atom holds, False otherwise
        """
        logger.debug(f"Ask: atom={atom}, world={world}")
        return self._engine.ask(atom, world=world)

    def compare(
        self,
        pattern: str,
        worlds: Optional[List[str]] = None,
        policy: Optional[Dict[str, str]] = None,
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Compare query results across multiple worlds.

        Args:
            pattern: ASP query pattern
            worlds: List of world names to compare (None = all worlds)
            policy: Optional policy overrides

        Returns:
            Dict mapping world names to results
        """
        logger.debug(f"Compare: pattern={pattern}, worlds={worlds}")
        return self._engine.compare(pattern, worlds=worlds, policy=policy)

    def analyze(
        self,
        scenario: str,
        world: Optional[str] = None,
        filter_pattern: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Analyze a scenario (push mode).

        Args:
            scenario: ASP code describing the scenario
            world: World context for analysis
            filter_pattern: Optional pattern to filter derived atoms

        Returns:
            Dict with world, atoms, scenario, and optional filtered results
        """
        logger.debug(f"Analyze: world={world}, filter_pattern={filter_pattern}")
        result = self._engine.analyze(scenario, world=world)

        # Add filtered results if pattern provided
        if filter_pattern and result.get("atoms"):
            filtered = self._filter_atoms(result["atoms"], filter_pattern)
            result["filtered"] = filtered

        return result

    def explain(
        self, atom: str, world: Optional[str] = None, additional_facts: str = ""
    ) -> Dict[str, Any]:
        """Get derivation explanation for an atom.

        Args:
            atom: Atom to explain
            world: World context
            additional_facts: Additional ASP facts for context

        Returns:
            Explanation with derivation tree (if available)
        """
        logger.debug(f"Explain: atom={atom}, world={world}")
        return self._engine.explain(atom, world=world, additional_facts=additional_facts)

    def query_preferred(
        self, pattern: str, world: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Query with asprin preference optimization.

        Returns only preferred (optimal) outcomes based on preference ordering:
        1. madrega strength (d_oraita > d_rabanan > minhag > chumra)
        2. safek handling
        3. world priority
        4. rule specificity

        Args:
            pattern: ASP query pattern
            world: Optional world context

        Returns:
            List of preferred results
        """
        logger.debug(f"Query preferred: pattern={pattern}, world={world}")
        return self._engine.query_preferred(pattern, world=world)

    # =========================================================================
    # World Methods
    # =========================================================================

    def get_worlds(self) -> List[Dict[str, Any]]:
        """Get all worlds with their relationships and statistics.

        Returns:
            List of world info dicts with:
            - id: World identifier
            - name: Display name
            - parent: Parent world (or None for root)
            - children: List of child world IDs
            - assertion_count: Number of direct assertions
            - override_count: Number of overrides from parent
        """
        worlds_result = self._engine.query("world(W)")
        accessible_result = self._engine.query("accessible(Child, Parent)")

        # Build parent/children mappings efficiently
        parents_map: Dict[str, str] = {}
        children_map: Dict[str, List[str]] = {}

        for a in accessible_result:
            child = a["Child"]
            parent = a["Parent"]
            parents_map[child] = parent
            if parent not in children_map:
                children_map[parent] = []
            children_map[parent].append(child)

        # Count assertions and overrides per world
        assertion_counts = self._count_world_assertions()
        override_counts = self._count_world_overrides()

        worlds = []
        for w in worlds_result:
            world_id = w["W"]
            worlds.append({
                "id": world_id,
                "name": world_id,
                "parent": parents_map.get(world_id),
                "children": children_map.get(world_id, []),
                "assertion_count": assertion_counts.get(world_id, 0),
                "override_count": override_counts.get(world_id, 0),
            })

        return worlds

    def _count_world_assertions(self) -> Dict[str, int]:
        """Count direct assertions per world.

        Returns:
            Dict mapping world ID to assertion count
        """
        counts: Dict[str, int] = {}
        try:
            # Query for asserts(World, Proposition)
            asserts = self._engine.query("asserts(W, _)")
            for a in asserts:
                world = a.get("W", "unknown")
                counts[world] = counts.get(world, 0) + 1
        except Exception as e:
            logger.warning(f"Could not count assertions: {e}")
        return counts

    def _count_world_overrides(self) -> Dict[str, int]:
        """Count overrides per world.

        Returns:
            Dict mapping world ID to override count
        """
        counts: Dict[str, int] = {}
        try:
            # Query for override(World, Prop, Value)
            overrides = self._engine.query("override(W, _, _)")
            for o in overrides:
                world = o.get("W", "unknown")
                counts[world] = counts.get(world, 0) + 1
        except Exception as e:
            logger.warning(f"Could not count overrides: {e}")
        return counts

    # =========================================================================
    # Ontology Methods
    # =========================================================================

    def get_predicates(self) -> Dict[str, Any]:
        """Get predicate registry loaded from vocabulary YAML.

        Loads predicates from the canonical vocabulary file
        (dsl/vocabulary/base.yaml) if available, otherwise falls back
        to a basic set of known predicates.

        Returns:
            Dict with 'predicates' and 'sorts' lists
        """
        if self._predicate_registry is not None:
            return self._predicate_registry

        # Try to load from vocabulary YAML
        vocab_path = self._ontology_path.parent / "dsl" / "vocabulary" / "base.yaml"
        if vocab_path.exists():
            try:
                self._predicate_registry = self._load_vocabulary_yaml(vocab_path)
                logger.info(f"Loaded predicate registry from {vocab_path}")
                return self._predicate_registry
            except Exception as e:
                logger.warning(f"Failed to load vocabulary YAML: {e}")

        # Fallback to known predicates
        logger.warning("Using fallback predicate registry")
        self._predicate_registry = self._get_fallback_predicates()
        return self._predicate_registry

    def _load_vocabulary_yaml(self, path: Path) -> Dict[str, Any]:
        """Load predicate registry from vocabulary YAML file.

        Args:
            path: Path to base.yaml

        Returns:
            Dict with predicates and sorts
        """
        import yaml

        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        predicates = []
        for pred in data.get("predicates", []):
            predicates.append({
                "name": pred["name"],
                "arity": pred["arity"],
                "category": self._categorize_predicate(pred),
                "signature": pred["signature"],
                "cwa": pred.get("cwa", True),
                "description": pred.get("english", pred.get("hebrew", "")),
            })

        sorts = []
        enumerations = data.get("enumerations", {})
        for sort_name in data.get("sorts", []):
            values = enumerations.get(sort_name, [])
            sorts.append({
                "name": sort_name,
                "values": values if isinstance(values, list) else [],
            })

        return {"predicates": predicates, "sorts": sorts}

    def _categorize_predicate(self, pred: Dict[str, Any]) -> str:
        """Categorize a predicate based on its properties.

        Args:
            pred: Predicate data from YAML

        Returns:
            Category string: normative, definitional, world, or metadata
        """
        name = pred["name"]

        # Normative predicates
        if name in ("forbidden", "permitted", "obligated", "issur", "heter", "sakana"):
            return "normative"

        # World/modal predicates
        if name in ("world", "accessible", "holds", "asserts", "override", "machloket"):
            return "world"

        # Metadata predicates
        if name in ("rule", "makor", "madrega", "scope", "source_ref"):
            return "metadata"

        # Default to definitional
        return "definitional"

    def _get_fallback_predicates(self) -> Dict[str, Any]:
        """Get fallback predicate registry when YAML not available.

        Returns:
            Dict with basic predicates and sorts
        """
        predicates = [
            {
                "name": "world",
                "arity": 1,
                "category": "world",
                "signature": ["world"],
                "cwa": True,
                "description": "Declares a world",
            },
            {
                "name": "accessible",
                "arity": 2,
                "category": "world",
                "signature": ["world", "world"],
                "cwa": True,
                "description": "Child world inherits from parent",
            },
            {
                "name": "holds",
                "arity": 2,
                "category": "world",
                "signature": ["proposition", "world"],
                "cwa": False,
                "description": "Proposition holds in world",
            },
            {
                "name": "asserts",
                "arity": 2,
                "category": "world",
                "signature": ["world", "proposition"],
                "cwa": False,
                "description": "World directly asserts proposition",
            },
            {
                "name": "forbidden",
                "arity": 4,
                "category": "normative",
                "signature": ["world", "action_type", "food", "context"],
                "cwa": False,
                "description": "Action on food is forbidden in context",
            },
            {
                "name": "permitted",
                "arity": 4,
                "category": "normative",
                "signature": ["world", "action_type", "food", "context"],
                "cwa": False,
                "description": "Action on food is permitted in context",
            },
        ]

        sorts = [
            {"name": "world", "values": ["base", "mechaber", "rema", "gra", "sefardi_yo", "ashk_mb", "ashk_ah"]},
            {"name": "action_type", "values": ["achiila", "bishul", "hanaah"]},
            {"name": "context", "values": ["lechatchila", "bediavad", "shaas_hadchak"]},
            {"name": "food_category", "values": ["basar", "chalav", "dag", "parve"]},
        ]

        return {"predicates": predicates, "sorts": sorts}

    # =========================================================================
    # Utility Methods
    # =========================================================================

    def _filter_atoms(self, atoms: List[str], pattern: str) -> List[str]:
        """Filter atoms matching a pattern.

        Args:
            atoms: List of atom strings
            pattern: Pattern to match (supports * wildcard)

        Returns:
            Filtered list of atoms
        """
        # Convert pattern to regex
        # Replace variables (uppercase letters) with .+
        # Replace * with .*
        regex_pattern = pattern.replace("*", ".*")
        regex_pattern = re.sub(r"\b([A-Z][a-z0-9_]*)\b", r".+", regex_pattern)
        regex_pattern = f"^{regex_pattern}$"

        try:
            regex = re.compile(regex_pattern)
            return [a for a in atoms if regex.match(a)]
        except re.error as e:
            logger.warning(f"Invalid filter pattern '{pattern}': {e}")
            return []
