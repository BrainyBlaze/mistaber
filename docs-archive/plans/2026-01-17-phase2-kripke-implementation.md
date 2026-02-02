# Phase 2: Kripke Semantics Engine Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a multi-world halachic reasoning engine using Kripke semantics for machloket detection, psak derivation, and full provenance explanation.

**Architecture:** Three-tier world DAG (base → authorities → commentator streams) with default-with-exceptions inheritance. Safek handling via world policy + rule marking + propagation. Query interface supports push (scenario analysis), pull (direct queries), and compare modes.

**Tech Stack:** Python 3.11+, clingo (ASP solver), xclingo2 (explanations)

**Design Doc:** `docs/plans/2026-01-17-kripke-semantics-phase2-design.md`

---

## Task 1: World DAG Validation Module

**Files:**
- Create: `mistaber/engine/kripke/__init__.py`
- Create: `mistaber/engine/kripke/validation.py`
- Create: `tests/engine/test_kripke_validation.py`

**Step 1: Create package structure**

```bash
mkdir -p mistaber/engine/kripke
touch mistaber/engine/kripke/__init__.py
```

**Step 2: Write failing test for cycle detection**

```python
# tests/engine/test_kripke_validation.py
"""Tests for Kripke world DAG validation."""

import pytest
from mistaber.engine.kripke.validation import WorldDAGValidator, CyclicWorldError


class TestWorldDAGValidator:
    """Tests for world DAG acyclicity validation."""

    def test_empty_dag_is_valid(self):
        """Empty DAG should be valid."""
        validator = WorldDAGValidator()
        assert validator.validate([]) is True

    def test_single_world_no_edges_is_valid(self):
        """Single world with no edges is valid."""
        validator = WorldDAGValidator()
        worlds = [("base", None)]
        assert validator.validate(worlds) is True

    def test_linear_chain_is_valid(self):
        """Linear chain base -> mechaber -> sefardi is valid."""
        validator = WorldDAGValidator()
        edges = [
            ("mechaber", "base"),
            ("sefardi", "mechaber"),
        ]
        assert validator.validate(edges) is True

    def test_self_loop_raises_error(self):
        """Self-loop should raise CyclicWorldError."""
        validator = WorldDAGValidator()
        edges = [("base", "base")]
        with pytest.raises(CyclicWorldError) as exc:
            validator.validate(edges)
        assert "base" in str(exc.value)

    def test_two_node_cycle_raises_error(self):
        """A -> B -> A should raise CyclicWorldError."""
        validator = WorldDAGValidator()
        edges = [
            ("a", "b"),
            ("b", "a"),
        ]
        with pytest.raises(CyclicWorldError):
            validator.validate(edges)

    def test_diamond_is_valid(self):
        """Diamond pattern (no cycle) is valid."""
        validator = WorldDAGValidator()
        edges = [
            ("mechaber", "base"),
            ("rema", "base"),
            ("combined", "mechaber"),
            ("combined", "rema"),
        ]
        assert validator.validate(edges) is True
```

**Step 3: Run test to verify it fails**

Run: `pytest tests/engine/test_kripke_validation.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'core.engine.kripke.validation'"

**Step 4: Write minimal implementation**

```python
# mistaber/engine/kripke/validation.py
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
```

**Step 5: Update __init__.py**

```python
# mistaber/engine/kripke/__init__.py
"""Kripke semantics module for multi-world reasoning."""

from mistaber.engine.kripke.validation import WorldDAGValidator, CyclicWorldError

__all__ = ["WorldDAGValidator", "CyclicWorldError"]
```

**Step 6: Run tests to verify they pass**

Run: `pytest tests/engine/test_kripke_validation.py -v`
Expected: 6 passed

**Step 7: Commit**

```bash
git add mistaber/engine/kripke/ tests/engine/test_kripke_validation.py
git commit -m "feat(engine): add world DAG validation with cycle detection"
```

---

## Task 2: World Manager Module

**Files:**
- Create: `mistaber/engine/kripke/worlds.py`
- Create: `tests/engine/test_worlds.py`
- Modify: `mistaber/engine/kripke/__init__.py`

**Step 1: Write failing tests for WorldManager**

```python
# tests/engine/test_worlds.py
"""Tests for World Manager."""

import pytest
from mistaber.engine.kripke.worlds import WorldManager, WorldNotFoundError
from mistaber.engine.kripke.validation import CyclicWorldError


class TestWorldManager:
    """Tests for WorldManager class."""

    def test_add_root_world(self):
        """Can add a root world with no parent."""
        mgr = WorldManager()
        mgr.add_world("base")
        assert "base" in mgr.worlds

    def test_add_child_world(self):
        """Can add a child world with parent."""
        mgr = WorldManager()
        mgr.add_world("base")
        mgr.add_world("mechaber", parent="base")
        assert "mechaber" in mgr.worlds
        assert mgr.get_parents("mechaber") == ["base"]

    def test_add_world_with_missing_parent_raises(self):
        """Adding world with non-existent parent raises error."""
        mgr = WorldManager()
        with pytest.raises(WorldNotFoundError):
            mgr.add_world("mechaber", parent="base")

    def test_get_ancestors(self):
        """get_ancestors returns full inheritance chain."""
        mgr = WorldManager()
        mgr.add_world("base")
        mgr.add_world("rema", parent="base")
        mgr.add_world("ashk_mb", parent="rema")

        ancestors = mgr.get_ancestors("ashk_mb")
        assert ancestors == ["rema", "base"]

    def test_multiple_parents_diamond(self):
        """World can have multiple parents (diamond)."""
        mgr = WorldManager()
        mgr.add_world("base")
        mgr.add_world("mechaber", parent="base")
        mgr.add_world("rema", parent="base")
        mgr.add_world("combined", parents=["mechaber", "rema"])

        parents = mgr.get_parents("combined")
        assert set(parents) == {"mechaber", "rema"}

    def test_cycle_rejected(self):
        """Creating a cycle raises CyclicWorldError."""
        mgr = WorldManager()
        mgr.add_world("a")
        mgr.add_world("b", parent="a")
        with pytest.raises(CyclicWorldError):
            mgr.add_world("a", parent="b")  # Would create cycle

    def test_set_actual_world(self):
        """Can set and get actual world."""
        mgr = WorldManager()
        mgr.add_world("base")
        mgr.add_world("ashk_mb", parent="base")
        mgr.set_actual_world("ashk_mb")
        assert mgr.actual_world == "ashk_mb"

    def test_set_actual_world_not_found_raises(self):
        """Setting non-existent actual world raises error."""
        mgr = WorldManager()
        with pytest.raises(WorldNotFoundError):
            mgr.set_actual_world("nonexistent")
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/engine/test_worlds.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# mistaber/engine/kripke/worlds.py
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
```

**Step 4: Update __init__.py**

```python
# mistaber/engine/kripke/__init__.py
"""Kripke semantics module for multi-world reasoning."""

from mistaber.engine.kripke.validation import WorldDAGValidator, CyclicWorldError
from mistaber.engine.kripke.worlds import WorldManager, WorldNotFoundError

__all__ = [
    "WorldDAGValidator",
    "CyclicWorldError",
    "WorldManager",
    "WorldNotFoundError",
]
```

**Step 5: Run tests to verify they pass**

Run: `pytest tests/engine/test_worlds.py -v`
Expected: 8 passed

**Step 6: Commit**

```bash
git add mistaber/engine/kripke/ tests/engine/test_worlds.py
git commit -m "feat(engine): add WorldManager for DAG management"
```

---

## Task 3: World Definition ASP Files

**Files:**
- Create: `mistaber/ontology/worlds/base.lp`
- Create: `mistaber/ontology/worlds/mechaber.lp`
- Create: `mistaber/ontology/worlds/rema.lp`
- Create: `tests/engine/test_world_files.py`

**Step 1: Write test for world file loading**

```python
# tests/engine/test_world_files.py
"""Tests for world definition files."""

import pytest
from pathlib import Path

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
WORLDS_DIR = PROJECT_ROOT / "core" / "ontology" / "worlds"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestWorldFiles:
    """Tests for world definition ASP files."""

    def test_worlds_directory_exists(self):
        """Worlds directory should exist."""
        assert WORLDS_DIR.exists(), f"Missing: {WORLDS_DIR}"

    def test_base_world_file_exists(self):
        """base.lp should exist."""
        assert (WORLDS_DIR / "base.lp").exists()

    def test_mechaber_world_file_exists(self):
        """mechaber.lp should exist."""
        assert (WORLDS_DIR / "mechaber.lp").exists()

    def test_rema_world_file_exists(self):
        """rema.lp should exist."""
        assert (WORLDS_DIR / "rema.lp").exists()

    def test_base_world_declares_world(self):
        """base.lp should declare world(base)."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.ground([("base", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        assert "world(base)" in atoms

    def test_mechaber_accessible_to_base(self):
        """mechaber should be accessible to base."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "mechaber.lp"))
        ctl.ground([("base", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        assert "accessible(mechaber,base)" in "".join(atoms).replace(" ", "")

    def test_rema_accessible_to_base(self):
        """rema should be accessible to base."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "rema.lp"))
        ctl.ground([("base", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        assert "accessible(rema,base)" in "".join(atoms).replace(" ", "")
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/engine/test_world_files.py -v`
Expected: FAIL (directory doesn't exist)

**Step 3: Create world definition files**

```bash
mkdir -p mistaber/ontology/worlds
```

```prolog
% mistaber/ontology/worlds/base.lp
% Base world - common halachic ground from Shulchan Aruch

% Declare this world
world(base).

% Base is the root - no parent
% actual_world can be set by user

% Default safek policies (can be overridden by child worlds)
safek_policy(base, d_oraita, l_chumra).   % Biblical doubt -> stringent
safek_policy(base, d_rabanan, l_kula).    % Rabbinic doubt -> lenient

% Show directives for debugging
#show world/1.
#show accessible/2.
#show safek_policy/3.
```

```prolog
% mistaber/ontology/worlds/mechaber.lp
% Mechaber (R' Yosef Karo) - Author of Shulchan Aruch
% Represents Sefardi tradition

% Declare this world
world(mechaber).

% Mechaber inherits from base
accessible(mechaber, base).

% Mechaber-specific rulings can be added here
% Example: Fish with dairy is forbidden (due to sakanah)
% asserts(mechaber, forbidden(mechaber, achiila, fish_dairy, ctx_normal)).

#show world/1.
#show accessible/2.
```

```prolog
% mistaber/ontology/worlds/rema.lp
% Rema (R' Moshe Isserles) - Ashkenazi glosses on Shulchan Aruch
% Represents Ashkenazi tradition

% Declare this world
world(rema).

% Rema inherits from base
accessible(rema, base).

% Rema-specific rulings can be added here
% Example: Fish with dairy is permitted
% asserts(rema, permitted(rema, achiila, fish_dairy, ctx_normal)).

#show world/1.
#show accessible/2.
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/engine/test_world_files.py -v`
Expected: 7 passed

**Step 5: Commit**

```bash
git add mistaber/ontology/worlds/ tests/engine/test_world_files.py
git commit -m "feat(ontology): add base world definition files"
```

---

## Task 4: Basic HsrsEngine Shell

**Files:**
- Create: `mistaber/engine/engine.py`
- Modify: `mistaber/engine/__init__.py`
- Create: `tests/engine/test_engine.py`

**Step 1: Write failing tests for basic engine**

```python
# tests/engine/test_engine.py
"""Tests for HsrsEngine."""

import pytest
from pathlib import Path

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

from mistaber.engine.engine import HsrsEngine


PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "core" / "ontology"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestHsrsEngineInit:
    """Tests for HsrsEngine initialization."""

    def test_engine_creates_with_ontology_path(self):
        """Engine should initialize with ontology path."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        assert engine is not None

    def test_engine_loads_schema(self):
        """Engine should load schema files."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        assert engine.is_loaded

    def test_engine_default_world_is_base(self):
        """Default world should be 'base'."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        assert engine.default_world == "base"

    def test_engine_custom_default_world(self):
        """Can specify custom default world."""
        engine = HsrsEngine(ONTOLOGY_PATH, default_world="ashk_mb")
        assert engine.default_world == "ashk_mb"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestHsrsEngineBasicQuery:
    """Tests for basic query functionality."""

    def test_query_returns_results(self):
        """Basic query should return results."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        results = engine.query("world(X)")
        assert len(results) > 0

    def test_query_finds_base_world(self):
        """Query should find base world."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        results = engine.query("world(X)")
        worlds = [r["X"] for r in results]
        assert "base" in worlds
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/engine/test_engine.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# mistaber/engine/engine.py
"""HsrsEngine - Main interface for halachic reasoning."""

from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import clingo
except ImportError:
    raise ImportError("clingo is required. Install with: pip install clingo")

from mistaber.engine.kripke import WorldManager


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
```

**Step 4: Update engine __init__.py**

```python
# mistaber/engine/__init__.py
"""HSRS Engine package."""

from mistaber.engine.engine import HsrsEngine

__all__ = ["HsrsEngine"]
```

**Step 5: Run tests to verify they pass**

Run: `pytest tests/engine/test_engine.py -v`
Expected: 6 passed

**Step 6: Commit**

```bash
git add mistaber/engine/ tests/engine/test_engine.py
git commit -m "feat(engine): add basic HsrsEngine with query interface"
```

---

## Task 5: Truth Propagation (Inheritance)

**Files:**
- Create: `mistaber/ontology/worlds/kripke_rules.lp`
- Create: `tests/engine/test_inheritance.py`

**Step 1: Write failing tests for inheritance**

```python
# tests/engine/test_inheritance.py
"""Tests for world inheritance (truth propagation)."""

import pytest
from pathlib import Path

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
WORLDS_DIR = PROJECT_ROOT / "core" / "ontology" / "worlds"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestTruthPropagation:
    """Tests for Kripke truth propagation rules."""

    def test_child_inherits_parent_assertion(self):
        """Child world should inherit facts from parent."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "mechaber.lp"))
        ctl.load(str(WORLDS_DIR / "kripke_rules.lp"))

        # Add a fact in base world
        ctl.add("test", [], """
            asserts(base, test_fact(foo)).
        """)

        ctl.ground([("base", []), ("test", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        # mechaber should inherit test_fact(foo)
        output = "".join(atoms).replace(" ", "")
        assert "holds(test_fact(foo),mechaber)" in output

    def test_override_blocks_inheritance(self):
        """Override should block inheritance from parent."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "mechaber.lp"))
        ctl.load(str(WORLDS_DIR / "kripke_rules.lp"))

        ctl.add("test", [], """
            asserts(base, test_fact(bar)).
            override(mechaber, test_fact(bar), negated).
        """)

        ctl.ground([("base", []), ("test", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        output = "".join(atoms).replace(" ", "")
        # mechaber should NOT have holds(test_fact(bar), mechaber)
        assert "holds(test_fact(bar),mechaber)" not in output

    def test_local_assertion_takes_precedence(self):
        """Local assertion in child should exist regardless of parent."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "mechaber.lp"))
        ctl.load(str(WORLDS_DIR / "kripke_rules.lp"))

        ctl.add("test", [], """
            asserts(mechaber, local_fact(baz)).
        """)

        ctl.ground([("base", []), ("test", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        output = "".join(atoms).replace(" ", "")
        assert "holds(local_fact(baz),mechaber)" in output
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/engine/test_inheritance.py -v`
Expected: FAIL (kripke_rules.lp doesn't exist)

**Step 3: Create Kripke rules file**

```prolog
% mistaber/ontology/worlds/kripke_rules.lp
% Kripke semantics rules for truth propagation

% === Truth Propagation ===

% Local assertions hold in their world
holds(Prop, W) :-
    asserts(W, Prop),
    world(W).

% Inherit from accessible (parent) worlds
holds(Prop, W_child) :-
    accessible(W_child, W_parent),
    holds(Prop, W_parent),
    not overridden(Prop, W_child).

% Override mechanism
overridden(Prop, W) :-
    override(W, Prop, _).

% === Transitive Accessibility ===

accessible_transitive(W1, W2) :- accessible(W1, W2).
accessible_transitive(W1, W3) :-
    accessible(W1, W2),
    accessible_transitive(W2, W3).

% === Show Directives ===
#show holds/2.
#show overridden/2.
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/engine/test_inheritance.py -v`
Expected: 3 passed

**Step 5: Commit**

```bash
git add mistaber/ontology/worlds/kripke_rules.lp tests/engine/test_inheritance.py
git commit -m "feat(ontology): add Kripke truth propagation rules"
```

---

## Task 6: Machloket Detection

**Files:**
- Create: `mistaber/engine/machloket/__init__.py`
- Create: `mistaber/engine/machloket/detection.py`
- Create: `tests/engine/test_machloket.py`
- Modify: `mistaber/ontology/worlds/kripke_rules.lp`

**Step 1: Write failing tests for machloket detection**

```python
# tests/engine/test_machloket.py
"""Tests for machloket (dispute) detection."""

import pytest
from pathlib import Path

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "core" / "ontology"

from mistaber.engine.engine import HsrsEngine
from mistaber.engine.machloket.detection import MachloketDetector, Machloket


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestMachloketDetector:
    """Tests for MachloketDetector class."""

    def test_no_machloket_when_worlds_agree(self):
        """No machloket when all worlds have same conclusion."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        detector = MachloketDetector(engine)

        # Add same assertion to both worlds
        engine._ctl.add("test", [], """
            asserts(base, status(item1, permitted)).
        """)
        engine._ctl.ground([("test", [])])

        machloket = detector.find_machloket("status(item1, X)")
        assert len(machloket) == 0

    def test_detects_cross_world_machloket(self):
        """Should detect when mechaber and rema disagree."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        detector = MachloketDetector(engine)

        # mechaber forbids, rema permits
        engine._ctl.add("test", [], """
            asserts(mechaber, status(fish_dairy, forbidden)).
            asserts(rema, status(fish_dairy, permitted)).
        """)
        engine._ctl.ground([("test", [])])

        machloket = detector.find_machloket_between(
            "status(fish_dairy, X)",
            worlds=["mechaber", "rema"]
        )

        assert len(machloket) == 1
        assert machloket[0].topic == "fish_dairy"
        assert "mechaber" in machloket[0].opinions
        assert "rema" in machloket[0].opinions
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/engine/test_machloket.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# mistaber/engine/machloket/__init__.py
"""Machloket (dispute) detection module."""

from mistaber.engine.machloket.detection import MachloketDetector, Machloket

__all__ = ["MachloketDetector", "Machloket"]
```

```python
# mistaber/engine/machloket/detection.py
"""Machloket detection for cross-world disputes."""

from dataclasses import dataclass
from typing import Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from mistaber.engine.engine import HsrsEngine


@dataclass
class Machloket:
    """Represents a halachic dispute between authorities."""

    topic: str
    opinions: Dict[str, str]  # world -> conclusion
    sources: Dict[str, str] = None  # world -> makor

    def __post_init__(self):
        if self.sources is None:
            self.sources = {}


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
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/engine/test_machloket.py -v`
Expected: 2 passed

**Step 5: Commit**

```bash
git add mistaber/engine/machloket/ tests/engine/test_machloket.py
git commit -m "feat(engine): add machloket detection between worlds"
```

---

## Task 7: Safek Policy Module

**Files:**
- Create: `mistaber/engine/safek/__init__.py`
- Create: `mistaber/engine/safek/policy.py`
- Create: `tests/engine/test_safek.py`

**Step 1: Write failing tests for safek policy**

```python
# tests/engine/test_safek.py
"""Tests for safek (doubt) handling."""

import pytest
from mistaber.engine.safek.policy import SafekPolicy, SafekResolution


class TestSafekPolicy:
    """Tests for SafekPolicy class."""

    def test_default_d_oraita_is_chumra(self):
        """D'oraita doubt should default to stringent."""
        policy = SafekPolicy()
        resolution = policy.resolve("d_oraita")
        assert resolution == SafekResolution.L_CHUMRA

    def test_default_d_rabanan_is_kula(self):
        """D'rabanan doubt should default to lenient."""
        policy = SafekPolicy()
        resolution = policy.resolve("d_rabanan")
        assert resolution == SafekResolution.L_KULA

    def test_custom_policy_override(self):
        """Can override default policy."""
        policy = SafekPolicy(overrides={"d_rabanan": SafekResolution.L_CHUMRA})
        resolution = policy.resolve("d_rabanan")
        assert resolution == SafekResolution.L_CHUMRA

    def test_sfek_sfeika_is_kula(self):
        """Double doubt should be lenient."""
        policy = SafekPolicy()
        resolution = policy.resolve("sfek_sfeika")
        assert resolution == SafekResolution.L_KULA

    def test_unknown_madrega_raises(self):
        """Unknown madrega should raise error."""
        policy = SafekPolicy()
        with pytest.raises(ValueError):
            policy.resolve("unknown_madrega")
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/engine/test_safek.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# mistaber/engine/safek/__init__.py
"""Safek (doubt) handling module."""

from mistaber.engine.safek.policy import SafekPolicy, SafekResolution

__all__ = ["SafekPolicy", "SafekResolution"]
```

```python
# mistaber/engine/safek/policy.py
"""Safek policy definitions and resolution."""

from enum import Enum
from typing import Dict, Optional


class SafekResolution(Enum):
    """Resolution strategy for safek."""
    L_CHUMRA = "l_chumra"  # Stringent
    L_KULA = "l_kula"      # Lenient


class SafekPolicy:
    """
    Manages safek resolution policies.

    Default policies:
    - d_oraita: l_chumra (safek d'oraita l'chumra)
    - d_rabanan: l_kula (safek d'rabanan l'kula)
    - sfek_sfeika: l_kula (double doubt is lenient)
    """

    DEFAULT_POLICIES: Dict[str, SafekResolution] = {
        "d_oraita": SafekResolution.L_CHUMRA,
        "d_rabanan": SafekResolution.L_KULA,
        "minhag": SafekResolution.L_KULA,
        "chumra": SafekResolution.L_KULA,
        "sfek_sfeika": SafekResolution.L_KULA,
    }

    def __init__(self, overrides: Optional[Dict[str, SafekResolution]] = None):
        """
        Initialize with optional policy overrides.

        Args:
            overrides: Dict mapping madrega to resolution
        """
        self._policies = self.DEFAULT_POLICIES.copy()
        if overrides:
            self._policies.update(overrides)

    def resolve(self, madrega: str) -> SafekResolution:
        """
        Get resolution strategy for a given madrega.

        Args:
            madrega: Obligation level (d_oraita, d_rabanan, etc.)

        Returns:
            SafekResolution strategy

        Raises:
            ValueError: If madrega is unknown
        """
        if madrega not in self._policies:
            raise ValueError(f"Unknown madrega: {madrega}")
        return self._policies[madrega]

    def set_policy(self, madrega: str, resolution: SafekResolution) -> None:
        """Set policy for a specific madrega."""
        self._policies[madrega] = resolution
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/engine/test_safek.py -v`
Expected: 5 passed

**Step 5: Commit**

```bash
git add mistaber/engine/safek/ tests/engine/test_safek.py
git commit -m "feat(engine): add safek policy module"
```

---

## Task 8: Explanation Derivation Trees

**Files:**
- Create: `mistaber/engine/explain/__init__.py`
- Create: `mistaber/engine/explain/derivation.py`
- Create: `tests/engine/test_explain.py`

**Step 1: Write failing tests for derivation**

```python
# tests/engine/test_explain.py
"""Tests for explanation generation."""

import pytest
from mistaber.engine.explain.derivation import Derivation, DerivationBuilder


class TestDerivation:
    """Tests for Derivation dataclass."""

    def test_derivation_has_conclusion(self):
        """Derivation should have a conclusion."""
        d = Derivation(
            conclusion="forbidden(base, achiila, m1, ctx_normal)",
            rule_id="r_basar_bechalav",
            world="base",
            madrega="d_oraita",
            makor=["sa(YD:87:1)"]
        )
        assert d.conclusion == "forbidden(base, achiila, m1, ctx_normal)"

    def test_derivation_with_premises(self):
        """Derivation can have premise derivations."""
        premise = Derivation(
            conclusion="mixture_is_basar_bechalav(m1)",
            rule_id="r_mixture_classification",
            world="base",
            madrega=None,
            makor=[]
        )
        d = Derivation(
            conclusion="forbidden(base, achiila, m1, ctx_normal)",
            rule_id="r_basar_bechalav",
            world="base",
            madrega="d_oraita",
            makor=["sa(YD:87:1)"],
            premises=[premise]
        )
        assert len(d.premises) == 1
        assert d.premises[0].conclusion == "mixture_is_basar_bechalav(m1)"

    def test_derivation_tracks_inheritance(self):
        """Derivation tracks if conclusion was inherited."""
        d = Derivation(
            conclusion="permitted(ashk_mb, achiila, x, ctx_normal)",
            rule_id="r_example",
            world="ashk_mb",
            madrega="d_rabanan",
            makor=[],
            inherited_from="rema"
        )
        assert d.inherited_from == "rema"


class TestDerivationBuilder:
    """Tests for DerivationBuilder."""

    def test_builder_creates_derivation(self):
        """Builder should create a derivation."""
        builder = DerivationBuilder()
        builder.set_conclusion("test(x)")
        builder.set_rule_id("r_test")
        builder.set_world("base")

        d = builder.build()
        assert d.conclusion == "test(x)"
        assert d.rule_id == "r_test"
        assert d.world == "base"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/engine/test_explain.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# mistaber/engine/explain/__init__.py
"""Explanation generation module."""

from mistaber.engine.explain.derivation import Derivation, DerivationBuilder

__all__ = ["Derivation", "DerivationBuilder"]
```

```python
# mistaber/engine/explain/derivation.py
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
            interpretation=self._interpretation
        )
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/engine/test_explain.py -v`
Expected: 4 passed

**Step 5: Commit**

```bash
git add mistaber/engine/explain/ tests/engine/test_explain.py
git commit -m "feat(engine): add derivation tree structures for explanation"
```

---

## Summary: Remaining Tasks

The following tasks complete the Phase 2 implementation:

| Task | Component | Description |
|------|-----------|-------------|
| 9 | Safek Propagation | Add certainty propagation through derivations |
| 10 | World Safek Policies | Load safek policies from world files |
| 11 | Comparative Query | Add `engine.compare()` method |
| 12 | Push Mode | Add `engine.analyze()` for scenario analysis |
| 13 | Interpretation Layer | Add commentator support |
| 14 | Human-Readable Output | Add formatter for explanations |
| 15 | Integration Tests | End-to-end Phase 2 tests |
| 16 | Documentation | Update architecture docs |

Each task follows the same TDD pattern demonstrated above.

---

## Execution

**Plan complete and saved to:** `docs/plans/2026-01-17-phase2-kripke-implementation.md`

**Two execution options:**

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

**Which approach?**
