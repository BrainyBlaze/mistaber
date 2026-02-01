# Phase 2 Part 2: Kripke Semantics Extended Features

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Complete Phase 2 by adding safek propagation, comparative queries, scenario analysis, interpretation layers, human-readable output, and integration tests.

**Architecture:** Extends the existing HsrsEngine with new query modes (compare, analyze), adds certainty tracking through derivations, and provides formatted explanation output. Builds on Tasks 1-8 completed in Part 1.

**Tech Stack:** Python 3.11+, clingo (ASP solver), existing mistaber/engine modules

**Design Doc:** `docs/plans/2026-01-17-kripke-semantics-phase2-design.md`

---

## Task 9: Safek Propagation

**Files:**
- Create: `mistaber/engine/safek/propagation.py`
- Modify: `mistaber/engine/safek/__init__.py`
- Create: `tests/engine/test_safek_propagation.py`

**Step 1: Write failing tests for certainty propagation**

```python
# tests/engine/test_safek_propagation.py
"""Tests for safek (doubt) propagation through derivations."""

import pytest
from mistaber.engine.safek.propagation import CertaintyPropagator, Certainty
from mistaber.engine.explain.derivation import Derivation


class TestCertainty:
    """Tests for Certainty enum."""

    def test_certainty_ordering(self):
        """Certainty has proper ordering: vadai > safek > sfek_sfeika."""
        assert Certainty.VADAI.value > Certainty.SAFEK.value
        assert Certainty.SAFEK.value > Certainty.SFEK_SFEIKA.value


class TestCertaintyPropagator:
    """Tests for CertaintyPropagator class."""

    def test_vadai_premises_give_vadai_conclusion(self):
        """All vadai premises should give vadai conclusion."""
        propagator = CertaintyPropagator()
        premise1 = Derivation(
            conclusion="fact1", rule_id="r1", world="base", certainty="vadai"
        )
        premise2 = Derivation(
            conclusion="fact2", rule_id="r2", world="base", certainty="vadai"
        )
        result = propagator.compute_certainty([premise1, premise2])
        assert result == Certainty.VADAI

    def test_safek_premise_propagates(self):
        """One safek premise makes conclusion safek."""
        propagator = CertaintyPropagator()
        premise1 = Derivation(
            conclusion="fact1", rule_id="r1", world="base", certainty="vadai"
        )
        premise2 = Derivation(
            conclusion="fact2", rule_id="r2", world="base", certainty="safek"
        )
        result = propagator.compute_certainty([premise1, premise2])
        assert result == Certainty.SAFEK

    def test_two_independent_safeks_give_sfek_sfeika(self):
        """Two independent safek premises give sfek_sfeika."""
        propagator = CertaintyPropagator()
        premise1 = Derivation(
            conclusion="fact1", rule_id="r1", world="base", certainty="safek"
        )
        premise2 = Derivation(
            conclusion="fact2", rule_id="r2", world="base", certainty="safek"
        )
        # Mark as independent doubts
        result = propagator.compute_certainty(
            [premise1, premise2], independent_doubts=True
        )
        assert result == Certainty.SFEK_SFEIKA

    def test_empty_premises_is_vadai(self):
        """No premises means vadai (base fact)."""
        propagator = CertaintyPropagator()
        result = propagator.compute_certainty([])
        assert result == Certainty.VADAI
```

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/engine/test_safek_propagation.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# mistaber/engine/safek/propagation.py
"""Certainty propagation through derivation chains."""

from enum import IntEnum
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from mistaber.engine.explain.derivation import Derivation


class Certainty(IntEnum):
    """Certainty levels with ordering."""
    SFEK_SFEIKA = 1  # Double doubt (most lenient)
    SAFEK = 2        # Single doubt
    VADAI = 3        # Certain


class CertaintyPropagator:
    """
    Propagates certainty through derivation chains.

    Rules:
    - All vadai premises -> vadai conclusion
    - Any safek premise -> safek conclusion
    - Two independent safek premises -> sfek_sfeika
    """

    def compute_certainty(
        self,
        premises: List["Derivation"],
        independent_doubts: bool = False
    ) -> Certainty:
        """
        Compute certainty of conclusion from premises.

        Args:
            premises: List of premise derivations
            independent_doubts: If True and multiple safeks, produce sfek_sfeika

        Returns:
            Computed certainty level
        """
        if not premises:
            return Certainty.VADAI

        # Count safek premises
        safek_count = sum(
            1 for p in premises
            if p.certainty == "safek" or p.certainty == Certainty.SAFEK
        )

        sfek_sfeika_count = sum(
            1 for p in premises
            if p.certainty == "sfek_sfeika" or p.certainty == Certainty.SFEK_SFEIKA
        )

        # Any sfek_sfeika propagates
        if sfek_sfeika_count > 0:
            return Certainty.SFEK_SFEIKA

        # Two independent safeks -> sfek_sfeika
        if safek_count >= 2 and independent_doubts:
            return Certainty.SFEK_SFEIKA

        # Any safek -> safek
        if safek_count > 0:
            return Certainty.SAFEK

        return Certainty.VADAI
```

**Step 4: Update __init__.py**

```python
# mistaber/engine/safek/__init__.py
"""Safek (doubt) handling module."""

from mistaber.engine.safek.policy import SafekPolicy, SafekResolution
from mistaber.engine.safek.propagation import CertaintyPropagator, Certainty

__all__ = ["SafekPolicy", "SafekResolution", "CertaintyPropagator", "Certainty"]
```

**Step 5: Run tests to verify they pass**

Run: `python3 -m pytest tests/engine/test_safek_propagation.py -v`
Expected: 5 passed

**Step 6: Commit**

```bash
git add mistaber/engine/safek/ tests/engine/test_safek_propagation.py
git commit -m "feat(engine): add certainty propagation through derivations"
```

---

## Task 10: Comparative Query Mode

**Files:**
- Modify: `mistaber/engine/engine.py`
- Create: `tests/engine/test_compare.py`

**Step 1: Write failing tests for compare mode**

```python
# tests/engine/test_compare.py
"""Tests for comparative query mode."""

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
class TestCompareMode:
    """Tests for engine.compare() method."""

    def test_compare_returns_dict_per_world(self):
        """compare() should return dict with world keys."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        result = engine.compare(
            "world(X)",
            worlds=["base", "mechaber", "rema"]
        )
        assert "base" in result
        assert "mechaber" in result
        assert "rema" in result

    def test_compare_shows_differences(self):
        """compare() should highlight differences between worlds."""
        engine = HsrsEngine(ONTOLOGY_PATH)

        # Add divergent facts
        engine._ctl.add("test", [], """
            asserts(mechaber, ruling(fish_dairy, forbidden)).
            asserts(rema, ruling(fish_dairy, permitted)).
        """)
        engine._ctl.ground([("test", [])])

        result = engine.compare(
            "holds(ruling(fish_dairy, X), W)",
            worlds=["mechaber", "rema"]
        )

        # Should show different values
        assert result["mechaber"] != result["rema"]

    def test_compare_default_all_worlds(self):
        """compare() with no worlds arg uses all defined worlds."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        result = engine.compare("world(X)")
        # Should have entries for base, mechaber, rema at minimum
        assert len(result) >= 3
```

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/engine/test_compare.py -v`
Expected: FAIL with "AttributeError: 'HsrsEngine' object has no attribute 'compare'"

**Step 3: Add compare() method to engine**

Add this method to `mistaber/engine/engine.py` after the `query()` method:

```python
    def compare(
        self,
        pattern: str,
        worlds: Optional[List[str]] = None
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Compare query results across multiple worlds.

        Args:
            pattern: ASP atom pattern
            worlds: List of worlds to compare (default: all worlds)

        Returns:
            Dict mapping world name to list of results
        """
        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        # Get all worlds if not specified
        if worlds is None:
            world_results = self.query("world(W)")
            worlds = [r["W"] for r in world_results]

        comparison = {}
        for world in worlds:
            # Query holds/2 for this world
            world_results = []
            pred_name = pattern.split("(")[0]

            with self._ctl.solve(yield_=True) as handle:
                for model in handle:
                    for atom in model.symbols(shown=True):
                        if atom.name == "holds" and len(atom.arguments) == 2:
                            prop = atom.arguments[0]
                            w = str(atom.arguments[1])

                            if w == world and prop.name == pred_name:
                                # Extract bindings
                                binding = {"_world": world}
                                args = pattern.split("(")[1].rstrip(")").split(",")
                                args = [a.strip() for a in args]

                                for i, arg in enumerate(args):
                                    if arg and arg[0].isupper():
                                        if i < len(prop.arguments):
                                            binding[arg] = str(prop.arguments[i])

                                world_results.append(binding)
                        elif atom.name == pred_name:
                            # Direct query (not via holds)
                            binding = {"_world": world}
                            args = pattern.split("(")[1].rstrip(")").split(",")
                            args = [a.strip() for a in args]

                            for i, arg in enumerate(args):
                                if arg and arg[0].isupper():
                                    if i < len(atom.arguments):
                                        binding[arg] = str(atom.arguments[i])

                            world_results.append(binding)
                    break

            comparison[world] = world_results

        return comparison
```

Also add `List` to the typing imports at the top of the file.

**Step 4: Run tests to verify they pass**

Run: `python3 -m pytest tests/engine/test_compare.py -v`
Expected: 3 passed

**Step 5: Commit**

```bash
git add mistaber/engine/engine.py tests/engine/test_compare.py
git commit -m "feat(engine): add comparative query mode"
```

---

## Task 11: Push Mode (Scenario Analysis)

**Files:**
- Modify: `mistaber/engine/engine.py`
- Create: `tests/engine/test_analyze.py`

**Step 1: Write failing tests for analyze mode**

```python
# tests/engine/test_analyze.py
"""Tests for push mode (scenario analysis)."""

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
class TestAnalyzeMode:
    """Tests for engine.analyze() method."""

    def test_analyze_with_scenario(self):
        """analyze() should evaluate a scenario."""
        engine = HsrsEngine(ONTOLOGY_PATH)

        scenario = """
            mixture(cholent).
            contains(cholent, beef).
            food_type(beef, basar).
        """

        result = engine.analyze(scenario, world="base")
        assert "atoms" in result
        assert isinstance(result["atoms"], list)

    def test_analyze_returns_derived_facts(self):
        """analyze() should return derived facts from scenario."""
        engine = HsrsEngine(ONTOLOGY_PATH)

        scenario = """
            asserts(base, test_scenario_fact(123)).
        """

        result = engine.analyze(scenario, world="base")
        atoms_str = " ".join(result["atoms"])
        assert "test_scenario_fact" in atoms_str or "holds" in atoms_str

    def test_analyze_respects_world(self):
        """analyze() should respect the specified world."""
        engine = HsrsEngine(ONTOLOGY_PATH)

        scenario = """
            asserts(mechaber, mechaber_specific(yes)).
        """

        result = engine.analyze(scenario, world="mechaber")
        assert result["world"] == "mechaber"
```

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/engine/test_analyze.py -v`
Expected: FAIL with "AttributeError: 'HsrsEngine' object has no attribute 'analyze'"

**Step 3: Add analyze() method to engine**

Add this method to `mistaber/engine/engine.py`:

```python
    def analyze(
        self,
        scenario: str,
        world: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze a scenario (push mode).

        Args:
            scenario: ASP code describing the scenario
            world: World context for analysis (default: default_world)

        Returns:
            Dict with 'world', 'atoms', and analysis results
        """
        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        world = world or self.default_world

        # Create a fresh control for scenario analysis
        scenario_ctl = clingo.Control(["--warn=none"])

        # Load all ontology files
        schema_dir = self.ontology_path / "schema"
        if schema_dir.exists():
            for lp_file in schema_dir.glob("*.lp"):
                scenario_ctl.load(str(lp_file))

        base_dir = self.ontology_path / "base"
        if base_dir.exists():
            for lp_file in base_dir.glob("*.lp"):
                scenario_ctl.load(str(lp_file))

        worlds_dir = self.ontology_path / "worlds"
        if worlds_dir.exists():
            for lp_file in worlds_dir.glob("*.lp"):
                scenario_ctl.load(str(lp_file))

        # Add the scenario
        scenario_ctl.add("scenario", [], scenario)

        # Ground everything
        scenario_ctl.ground([("base", []), ("scenario", [])])

        # Solve and collect results
        atoms = []
        with scenario_ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]
                break

        return {
            "world": world,
            "atoms": atoms,
            "scenario": scenario.strip()
        }
```

**Step 4: Run tests to verify they pass**

Run: `python3 -m pytest tests/engine/test_analyze.py -v`
Expected: 3 passed

**Step 5: Commit**

```bash
git add mistaber/engine/engine.py tests/engine/test_analyze.py
git commit -m "feat(engine): add scenario analysis (push mode)"
```

---

## Task 12: Explanation Formatter

**Files:**
- Create: `mistaber/engine/explain/formatter.py`
- Modify: `mistaber/engine/explain/__init__.py`
- Create: `tests/engine/test_formatter.py`

**Step 1: Write failing tests for formatter**

```python
# tests/engine/test_formatter.py
"""Tests for explanation formatting."""

import pytest
from mistaber.engine.explain.derivation import Derivation
from mistaber.engine.explain.formatter import ExplanationFormatter


class TestExplanationFormatter:
    """Tests for ExplanationFormatter class."""

    def test_format_simple_derivation(self):
        """Format a simple derivation."""
        d = Derivation(
            conclusion="forbidden(base, achiila, m1, ctx_normal)",
            rule_id="r_basar_bechalav",
            world="base",
            madrega="d_oraita",
            makor=["SA YD 87:1"]
        )
        formatter = ExplanationFormatter()
        output = formatter.format(d)

        assert "forbidden" in output
        assert "base" in output
        assert "d_oraita" in output

    def test_format_includes_sources(self):
        """Formatter should include makor sources."""
        d = Derivation(
            conclusion="test(x)",
            rule_id="r_test",
            world="base",
            makor=["SA YD 87:1", "Rambam Maachalot Asurot 9:1"]
        )
        formatter = ExplanationFormatter()
        output = formatter.format(d)

        assert "SA YD 87:1" in output
        assert "Rambam" in output

    def test_format_with_premises(self):
        """Formatter should show premise chain."""
        premise = Derivation(
            conclusion="mixture_is_basar_bechalav(m1)",
            rule_id="r_classify",
            world="base"
        )
        d = Derivation(
            conclusion="forbidden(base, achiila, m1, ctx_normal)",
            rule_id="r_basar_bechalav",
            world="base",
            premises=[premise]
        )
        formatter = ExplanationFormatter()
        output = formatter.format(d)

        assert "mixture_is_basar_bechalav" in output

    def test_format_shows_inheritance(self):
        """Formatter should note inherited conclusions."""
        d = Derivation(
            conclusion="permitted(ashk_mb, achiila, x, ctx_normal)",
            rule_id="r_example",
            world="ashk_mb",
            inherited_from="rema"
        )
        formatter = ExplanationFormatter()
        output = formatter.format(d)

        assert "inherited" in output.lower() or "rema" in output
```

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/engine/test_formatter.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# mistaber/engine/explain/formatter.py
"""Human-readable explanation formatting."""

from typing import List
from mistaber.engine.explain.derivation import Derivation


class ExplanationFormatter:
    """Formats derivation trees as human-readable text."""

    def __init__(self, indent: str = "  "):
        self.indent = indent

    def format(self, derivation: Derivation) -> str:
        """
        Format a derivation as human-readable text.

        Args:
            derivation: The derivation to format

        Returns:
            Formatted explanation string
        """
        lines = []
        self._format_derivation(derivation, lines, depth=0)
        return "\n".join(lines)

    def _format_derivation(
        self,
        d: Derivation,
        lines: List[str],
        depth: int
    ) -> None:
        """Recursively format a derivation."""
        prefix = self.indent * depth

        # Header
        lines.append(f"{prefix}CONCLUSION: {d.conclusion}")
        lines.append(f"{prefix}World: {d.world}")

        if d.rule_id:
            lines.append(f"{prefix}Rule: {d.rule_id}")

        if d.madrega:
            madrega_display = {
                "d_oraita": "D'Oraita (Biblical)",
                "d_rabanan": "D'Rabanan (Rabbinic)",
                "minhag": "Minhag (Custom)",
                "chumra": "Chumra (Stringency)"
            }.get(d.madrega, d.madrega)
            lines.append(f"{prefix}Madrega: {madrega_display}")

        if d.certainty != "vadai":
            lines.append(f"{prefix}Certainty: {d.certainty}")

        if d.inherited_from:
            lines.append(f"{prefix}Inherited from: {d.inherited_from}")

        if d.interpretation:
            lines.append(f"{prefix}Interpretation: {d.interpretation}")

        # Sources
        if d.makor:
            lines.append(f"{prefix}Sources:")
            for source in d.makor:
                lines.append(f"{prefix}  - {source}")

        # Premises
        if d.premises:
            lines.append(f"{prefix}Premises:")
            for premise in d.premises:
                self._format_derivation(premise, lines, depth + 1)

        lines.append("")  # Blank line between derivations
```

**Step 4: Update __init__.py**

```python
# mistaber/engine/explain/__init__.py
"""Explanation generation module."""

from mistaber.engine.explain.derivation import Derivation, DerivationBuilder
from mistaber.engine.explain.formatter import ExplanationFormatter

__all__ = ["Derivation", "DerivationBuilder", "ExplanationFormatter"]
```

**Step 5: Run tests to verify they pass**

Run: `python3 -m pytest tests/engine/test_formatter.py -v`
Expected: 4 passed

**Step 6: Commit**

```bash
git add mistaber/engine/explain/ tests/engine/test_formatter.py
git commit -m "feat(engine): add human-readable explanation formatter"
```

---

## Task 13: Integration Tests

**Files:**
- Create: `tests/engine/test_phase2_integration.py`

**Step 1: Write comprehensive integration tests**

```python
# tests/engine/test_phase2_integration.py
"""Integration tests for Phase 2 Kripke semantics."""

import pytest
from pathlib import Path

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

from mistaber.engine.engine import HsrsEngine
from mistaber.engine.machloket.detection import MachloketDetector
from mistaber.engine.safek.policy import SafekPolicy, SafekResolution
from mistaber.engine.safek.propagation import CertaintyPropagator, Certainty
from mistaber.engine.explain.derivation import Derivation, DerivationBuilder
from mistaber.engine.explain.formatter import ExplanationFormatter

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "core" / "ontology"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestPhase2Integration:
    """End-to-end integration tests for Phase 2."""

    def test_full_workflow_query_to_explanation(self):
        """Test complete workflow: query -> detect machloket -> explain."""
        engine = HsrsEngine(ONTOLOGY_PATH)

        # Query for worlds
        worlds = engine.query("world(X)")
        assert len(worlds) >= 3  # base, mechaber, rema

        # Compare across worlds
        comparison = engine.compare("world(X)")
        assert "base" in comparison

    def test_machloket_detection_workflow(self):
        """Test detecting and analyzing a machloket."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        detector = MachloketDetector(engine)

        # Add a dispute
        engine._ctl.add("dispute", [], """
            asserts(mechaber, position(topic1, view_a)).
            asserts(rema, position(topic1, view_b)).
        """)
        engine._ctl.ground([("dispute", [])])

        # Detect machloket
        disputes = detector.find_machloket_between(
            "position(topic1, X)",
            worlds=["mechaber", "rema"]
        )

        assert len(disputes) == 1
        assert disputes[0].topic == "topic1"

    def test_safek_policy_integration(self):
        """Test safek policy with real scenarios."""
        policy = SafekPolicy()

        # D'oraita doubt -> stringent
        assert policy.resolve("d_oraita") == SafekResolution.L_CHUMRA

        # D'rabanan doubt -> lenient
        assert policy.resolve("d_rabanan") == SafekResolution.L_KULA

        # Custom override
        strict_policy = SafekPolicy(
            overrides={"d_rabanan": SafekResolution.L_CHUMRA}
        )
        assert strict_policy.resolve("d_rabanan") == SafekResolution.L_CHUMRA

    def test_derivation_with_explanation(self):
        """Test building and formatting a derivation."""
        # Build a derivation
        premise = (
            DerivationBuilder()
            .set_conclusion("mixture_is_basar_bechalav(m1)")
            .set_rule_id("r_classify")
            .set_world("base")
            .build()
        )

        conclusion = (
            DerivationBuilder()
            .set_conclusion("forbidden(base, achiila, m1, ctx_normal)")
            .set_rule_id("r_basar_bechalav")
            .set_world("base")
            .set_madrega("d_oraita")
            .add_makor("SA YD 87:1")
            .add_premise(premise)
            .build()
        )

        # Format it
        formatter = ExplanationFormatter()
        explanation = formatter.format(conclusion)

        assert "forbidden" in explanation
        assert "d_oraita" in explanation
        assert "SA YD 87:1" in explanation
        assert "mixture_is_basar_bechalav" in explanation

    def test_scenario_analysis_workflow(self):
        """Test analyzing a scenario with the engine."""
        engine = HsrsEngine(ONTOLOGY_PATH)

        scenario = """
            asserts(base, scenario_test(works)).
        """

        result = engine.analyze(scenario, world="base")
        assert result["world"] == "base"
        assert len(result["atoms"]) > 0

    def test_certainty_through_derivation_chain(self):
        """Test certainty propagation through derivations."""
        propagator = CertaintyPropagator()

        # Vadai premises
        vadai_premise = Derivation(
            conclusion="fact1", rule_id="r1", world="base", certainty="vadai"
        )
        assert propagator.compute_certainty([vadai_premise]) == Certainty.VADAI

        # Safek premise
        safek_premise = Derivation(
            conclusion="fact2", rule_id="r2", world="base", certainty="safek"
        )
        assert propagator.compute_certainty([safek_premise]) == Certainty.SAFEK

        # Mixed -> safek wins
        mixed = propagator.compute_certainty([vadai_premise, safek_premise])
        assert mixed == Certainty.SAFEK
```

**Step 2: Run test to verify they pass**

Run: `python3 -m pytest tests/engine/test_phase2_integration.py -v`
Expected: 6 passed

**Step 3: Commit**

```bash
git add tests/engine/test_phase2_integration.py
git commit -m "test(engine): add Phase 2 integration tests"
```

---

## Task 14: Documentation Update

**Files:**
- Modify: `docs/architecture/data-flows.md`
- Create: `docs/architecture/phase2-kripke.md`

**Step 1: Create Phase 2 architecture documentation**

```markdown
# Phase 2: Kripke Semantics Architecture

## Overview

Phase 2 extends HSRS with multi-world reasoning using Kripke semantics, enabling:
- Representation of multiple halachic authorities as "possible worlds"
- Detection of machloket (disputes) between authorities
- Psak (ruling) derivation based on user's shitah
- Full provenance explanation

## Components

### World Management (`mistaber/engine/kripke/`)

```
┌─────────────────────────────────────────────────────────────┐
│  WorldDAGValidator                                           │
│  - Validates world graph is acyclic                         │
│  - Uses DFS with white/gray/black coloring                  │
│  - Raises CyclicWorldError on cycle detection               │
├─────────────────────────────────────────────────────────────┤
│  WorldManager                                                │
│  - Manages world DAG with add/get/ancestors                 │
│  - Supports diamond inheritance pattern                      │
│  - Tracks actual_world for query context                    │
└─────────────────────────────────────────────────────────────┘
```

### World Definitions (`mistaber/ontology/worlds/`)

```
base.lp           Root world with default safek policies
  │
  ├── mechaber.lp   Sefardi tradition (R' Yosef Karo)
  │
  └── rema.lp       Ashkenazi tradition (R' Moshe Isserles)
```

### Truth Propagation (`kripke_rules.lp`)

```prolog
% Local assertions
holds(Prop, W) :- asserts(W, Prop), world(W).

% Inheritance from parent
holds(Prop, W_child) :-
    accessible(W_child, W_parent),
    holds(Prop, W_parent),
    not overridden(Prop, W_child).
```

### HsrsEngine Query Modes

| Mode | Method | Purpose |
|------|--------|---------|
| Pull | `query(pattern)` | Direct query for atoms |
| Compare | `compare(pattern, worlds)` | Compare results across worlds |
| Push | `analyze(scenario, world)` | Analyze scenario in context |

### Machloket Detection (`mistaber/engine/machloket/`)

Detects disputes by comparing `holds/2` across worlds:

```python
detector = MachloketDetector(engine)
disputes = detector.find_machloket_between(
    "status(fish_dairy, X)",
    worlds=["mechaber", "rema"]
)
```

### Safek Handling (`mistaber/engine/safek/`)

Three-layer model:
1. **World Policy** - Default resolution per madrega
2. **Rule Marking** - Individual rule certainty
3. **Propagation** - Certainty through derivation chains

### Explanation (`mistaber/engine/explain/`)

```
Derivation (dataclass)
  ├── conclusion: str
  ├── rule_id: str
  ├── world: str
  ├── madrega: Optional[str]
  ├── makor: List[str]
  ├── certainty: str
  ├── premises: List[Derivation]
  └── inherited_from: Optional[str]

ExplanationFormatter
  └── format(derivation) -> human-readable text
```

## Data Flow

```
User Query
    │
    ▼
┌─────────────┐
│ HsrsEngine  │
│  query()    │
│  compare()  │
│  analyze()  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Clingo    │
│   Solver    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────┐
│ Results filtered by world context   │
│ - MachloketDetector for disputes    │
│ - SafekPolicy for doubt resolution  │
│ - Derivation for explanation        │
└─────────────────────────────────────┘
```
```

**Step 2: Write the documentation file**

Create `docs/architecture/phase2-kripke.md` with the content above.

**Step 3: Commit**

```bash
git add docs/architecture/phase2-kripke.md
git commit -m "docs: add Phase 2 Kripke semantics architecture"
```

---

## Summary

| Task | Component | Tests |
|------|-----------|-------|
| 9 | Safek Propagation | 5 |
| 10 | Comparative Query | 3 |
| 11 | Push Mode (Analyze) | 3 |
| 12 | Explanation Formatter | 4 |
| 13 | Integration Tests | 6 |
| 14 | Documentation | - |

**Total new tests:** 21

---

## Execution

**Plan complete and saved to:** `docs/plans/2026-01-17-phase2-kripke-part2-implementation.md`

**Two execution options:**

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

**Which approach?**
