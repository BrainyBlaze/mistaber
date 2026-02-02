# ASP Ontology Visualizer Design

**Date:** 2026-02-02
**Revised:** 2026-02-02
**Status:** Approved
**Approach:** Native D3.js (Approach D)

## Overview

A WebVOWL-inspired visualization tool for the Mistaber ASP ontology, built with D3.js force-directed graphs and React, integrated with the existing dashboard via GraphQL.

**Related decision:** The existing `@xyflow/react` dependency will be removed from the dashboard. Derivation tree visualization will use [viASP](https://github.com/potassco/viasp) (Potassco's native ASP visualization tool) instead.

## Design Goals

1. **Data-driven extensibility** — Schema generated from `base.yaml`, not hardcoded
2. **WebVOWL UX patterns** — Familiar sidebar layout, visual vocabulary, interactions
3. **GraphQL integration** — Leverage existing Strawberry infrastructure
4. **Single source of truth** — `base.yaml` → generates → `meta.lp`

---

## Section 1: Visual Vocabulary

### Node Types

Based on `base.yaml` domain categories (from YAML comments):

| ASP Concept | Shape | Color | Rationale |
|------------|-------|-------|-----------|
| **Sort** (physical) | Circle | `#aaccff` (light blue) | `food`, `vessel`, `mixture`, `action`, `agent`, `time_point`, `location`, `quantity` |
| **Sort** (normative) | Circle | `#c4e0a5` (light green) | `issue`, `ruling`, `rule_id`, `source_ref`, `posek`, `world`, `policy` |
| **Sort** (classification) | Circle | `#ffc` (yellow) | Enumerated sorts: `food_category`, `action_type`, `madrega_type`, etc. |
| **Enum Value** | Small circle | `#fc9` (orange) | Individual enum values: `basar`, `chalav`, `d_oraita` |
| **Predicate** (relation) | Rhombus | `#69c` (blue) | Binary+ predicates: `food_cat/2`, `bishul/3` |
| **Predicate** (property) | Small rhombus | `#9cf` (lighter blue) | Unary predicates: `is_food/1`, `assur/1` |
| **External/Owl** | Dashed circle | `#eee` (gray) | Future OWL integration points |

### Edge Types

| Relationship | Style | Arrow | Label |
|-------------|-------|-------|-------|
| `subsort` | Solid thick | Triangle | (none) |
| `domain→range` | Solid | Arrow | predicate name |
| `enum membership` | Dotted | None | (none) |
| `ordering` | Dashed | Arrow | `<` |
| `constraint` | Red dotted | None | constraint name |

**Note on subsort edges:**
The current `base.yaml` does not define sort hierarchies. Subsort edges will only appear if:
1. `subsort/2` facts are added to `ontology/schema/sorts.lp`, OR
2. A future `base.yaml` revision adds a `subsorts` section

For now, the visualizer will show a flat sort structure with predicate connections.

---

## Section 2: Source of Truth Architecture

### Data Flow

```
mistaber/dsl/vocabulary/base.yaml   ← CANONICAL SOURCE
            │
            ▼
python -m mistaber.viz.generate_meta
            │
            ▼
mistaber/ontology/meta.lp           ← GENERATED (do not edit)
            │
            ▼
OntologyExtractor (clingo)
            │
            ▼
GraphQL API → React Frontend
```

### Why Generate meta.lp?

- `base.yaml` already defines sorts, predicates, and enumerations
- Generating `meta.lp` prevents drift between YAML and ASP definitions
- The extractor uses Clingo to parse ASP, so meta.lp serves as the bridge

---

## Section 3: Meta-Ontology Generator

```python
# mistaber/viz/generate_meta.py
"""Generate meta.lp from base.yaml — single source of truth."""

from pathlib import Path
from typing import Any

import yaml


# Domain classification based on base.yaml YAML comments
# These sets must be kept in sync with base.yaml section headers
PHYSICAL_SORTS = {"food", "vessel", "mixture", "action", "agent", "time_point", "location", "quantity"}
NORMATIVE_SORTS = {"issue", "ruling", "rule_id", "source_ref", "posek", "world", "policy"}
CLASSIFICATION_SORTS = {
    "food_category", "action_type", "issur_type", "temp_status", "kli_status",
    "context", "madrega_type", "status_type", "stringency_level", "shiur_type",
    "condition", "integer", "policy_type", "policy_value"
}

# Sorts with intrinsic ordering (for ordering_def generation)
ORDERED_SORTS = {"madrega_type", "stringency_level"}


def load_vocabulary(path: Path | None = None) -> dict[str, Any]:
    """Load the canonical vocabulary from base.yaml."""
    if path is None:
        path = Path(__file__).parent.parent / "dsl" / "vocabulary" / "base.yaml"
    with open(path) as f:
        return yaml.safe_load(f)


def generate_meta_lp(vocab: dict[str, Any]) -> str:
    """Generate meta.lp content from vocabulary.

    base.yaml schema:
    - sorts: list[str]
    - predicates: list[dict] with keys: name, arity, signature, english, cwa, etc.
    - enumerations: dict[str, list[str]]
    """
    lines = [
        "%% =============================================================================",
        "%% META-ONTOLOGY: Auto-generated from base.yaml — DO NOT EDIT",
        "%% Regenerate with: python -m mistaber.viz.generate_meta",
        "%% =============================================================================",
        "",
    ]

    # Domain classification for sorts
    lines.append("%% Domain classification")
    lines.append("%% domain(SortName, DomainType)")
    for sort in vocab.get("sorts", []):
        domain = _infer_domain(sort, vocab)
        lines.append(f"domain({sort}, {domain}).")
    lines.append("")

    # Enumeration types (sorts that have enum values)
    lines.append("%% Enumeration types")
    lines.append("%% enum_type(TypeName)")
    for enum_name in vocab.get("enumerations", {}).keys():
        lines.append(f"enum_type({enum_name}).")
    lines.append("")

    # Enumeration values
    lines.append("%% Enumeration values")
    lines.append("%% enum_value(TypeName, Value)")
    for enum_name, values in vocab.get("enumerations", {}).items():
        for value in values:
            lines.append(f"enum_value({enum_name}, {value}).")
    lines.append("")

    # Predicate definitions (from flat list)
    lines.append("%% Predicate definitions")
    lines.append("%% predicate_def(Name, Arity, CWA, Description)")
    for pred in vocab.get("predicates", []):
        name = pred["name"]
        arity = pred["arity"]
        cwa = "true" if pred.get("cwa", True) else "false"
        desc = pred.get("english", "").replace('"', '\\"')
        lines.append(f'predicate_def({name}, {arity}, {cwa}, "{desc}").')
    lines.append("")

    # Predicate argument types (from signature)
    lines.append("%% Predicate argument types")
    lines.append("%% predicate_arg(PredicateName, ArgPosition, SortName)")
    for pred in vocab.get("predicates", []):
        name = pred["name"]
        signature = pred.get("signature", [])
        for i, sort in enumerate(signature, 1):
            lines.append(f"predicate_arg({name}, {i}, {sort}).")
    lines.append("")

    # Ordering definitions (for ordered sorts)
    # Note: OrderingPredicate is a label, not necessarily a real predicate.
    # The visualizer treats this as metadata indicating the sort has intrinsic order.
    lines.append("%% Ordering definitions")
    lines.append("%% ordering_def(SortName, OrderingLabel)")
    for sort in vocab.get("sorts", []):
        if sort in ORDERED_SORTS:
            lines.append(f'ordering_def({sort}, "{sort}_order").')
    lines.append("")

    # Constraint definitions
    # NOTE: Constraints are NOT derived from base.yaml — they're defined in
    # ontology/schema/disjointness.lp and ontology/schema/constraints.lp.
    # This section generates a placeholder; actual constraints are read
    # by the extractor from those ASP files directly.
    lines.append("%% Constraint definitions (manual — see ontology/schema/)")
    lines.append("%% constraint_def/3 facts should be added to ontology/schema/constraints.lp")
    lines.append("")

    # Visualization hints (based on domain)
    lines.append("%% Visualization hints")
    lines.append("%% viz_hint(ElementName, ElementType, Property, Value)")
    domain_colors = {
        "physical": "#aaccff",
        "normative": "#c4e0a5",
        "classification": "#ffc",
    }
    for sort in vocab.get("sorts", []):
        domain = _infer_domain(sort, vocab)
        color = domain_colors.get(domain, "#eee")
        lines.append(f'viz_hint({sort}, sort, color, "{color}").')

    return "\n".join(lines)


def _infer_domain(sort: str, vocab: dict[str, Any]) -> str:
    """Infer domain type from sort name.

    Domain classification follows base.yaml section headers:
    - Physical Domain Sorts
    - Normative Domain Sorts
    - Classification Domain Sorts (Enumerated)
    """
    if sort in PHYSICAL_SORTS:
        return "physical"
    elif sort in NORMATIVE_SORTS:
        return "normative"
    elif sort in CLASSIFICATION_SORTS:
        return "classification"
    elif sort in vocab.get("enumerations", {}):
        return "classification"
    else:
        # Unknown sort — log warning in real implementation
        return "normative"


def write_meta_lp(output_path: Path | None = None) -> Path:
    """Generate and write meta.lp file."""
    if output_path is None:
        output_path = Path(__file__).parent.parent / "ontology" / "meta.lp"

    vocab = load_vocabulary()
    content = generate_meta_lp(vocab)
    output_path.write_text(content)
    return output_path


if __name__ == "__main__":
    path = write_meta_lp()
    print(f"Generated: {path}")
```

---

## Section 4: Python Extractor

```python
# mistaber/viz/extractor.py
"""Extract ontology graph from ASP files using Clingo."""

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import clingo


@dataclass
class SortNode:
    id: str
    name: str
    domain: str
    iri: Optional[str] = None
    description: Optional[str] = None
    parent: Optional[str] = None
    cwa: bool = True


@dataclass
class PredicateNode:
    id: str
    name: str
    arity: int
    signature: list[str] = field(default_factory=list)  # Full [sort1, sort2, ...] from base.yaml
    cwa: bool = True  # Closed World Assumption
    is_functional: bool = False
    world_sensitive: bool = False
    description: Optional[str] = None

    @property
    def domain_sort(self) -> str:
        """First argument sort (convenience accessor)."""
        return self.signature[0] if self.signature else ""

    @property
    def range_sorts(self) -> list[str]:
        """Non-domain argument sorts."""
        return self.signature[1:] if len(self.signature) > 1 else []


@dataclass
class EnumNode:
    id: str
    name: str
    values: list[str] = field(default_factory=list)
    parent_sort: Optional[str] = None


@dataclass
class GraphEdge:
    source: str
    target: str
    edge_type: str  # subsort, predicate, enum_membership, ordering, constraint
    label: Optional[str] = None


@dataclass
class ConstraintNode:
    id: str
    name: str
    constraint_type: str  # disjoint, functional, inverse_functional, cardinality
    description: Optional[str] = None


@dataclass
class OntologyStatistics:
    sort_count: int = 0
    predicate_count: int = 0
    enum_type_count: int = 0
    enum_value_count: int = 0
    constraint_count: int = 0
    edge_count: int = 0


@dataclass
class ASPOntologyGraph:
    sorts: list[SortNode] = field(default_factory=list)
    predicates: list[PredicateNode] = field(default_factory=list)
    enums: list[EnumNode] = field(default_factory=list)
    constraints: list[ConstraintNode] = field(default_factory=list)
    edges: list[GraphEdge] = field(default_factory=list)
    viz_hints: dict[str, dict[str, str]] = field(default_factory=dict)
    statistics: OntologyStatistics = field(default_factory=OntologyStatistics)
    version: str = "1.0.0"


class OntologyExtractor:
    """Extract ontology structure from ASP meta-predicates."""

    def __init__(self, base_path: Optional[Path] = None):
        # mistaber/viz/extractor.py → mistaber/ontology/
        self.base_path = base_path or Path(__file__).parent.parent / "ontology"
        self._cache: Optional[ASPOntologyGraph] = None
        self._cache_mtime: dict[str, float] = {}
        self._asp_files = [
            self.base_path / "meta.lp",
            self.base_path / "schema" / "sorts.lp",
            self.base_path / "schema" / "constraints.lp",
            self.base_path / "schema" / "disjointness.lp",
        ]

    def _files_changed(self) -> bool:
        for path in self._asp_files:
            if path.exists():
                current_mtime = os.path.getmtime(path)
                if self._cache_mtime.get(str(path)) != current_mtime:
                    return True
        return False

    def _update_mtimes(self) -> None:
        for path in self._asp_files:
            if path.exists():
                self._cache_mtime[str(path)] = os.path.getmtime(path)

    def invalidate_cache(self) -> None:
        self._cache = None
        self._cache_mtime.clear()

    def extract(self) -> ASPOntologyGraph:
        if self._cache and not self._files_changed():
            return self._cache

        ctl = clingo.Control()

        # Load ASP files
        for path in self._asp_files:
            if path.exists():
                ctl.load(str(path))

        ctl.ground([("base", [])])

        graph = ASPOntologyGraph()
        sorts_map: dict[str, SortNode] = {}
        predicates_map: dict[str, PredicateNode] = {}
        enums_map: dict[str, EnumNode] = {}
        constraints_map: dict[str, ConstraintNode] = {}

        # Extract from model
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(atoms=True):
                    self._process_atom(
                        atom, graph, sorts_map, predicates_map, enums_map, constraints_map
                    )

        # Populate graph from maps
        graph.sorts = list(sorts_map.values())
        graph.predicates = list(predicates_map.values())
        graph.enums = list(enums_map.values())
        graph.constraints = list(constraints_map.values())

        # Calculate statistics
        graph.statistics = OntologyStatistics(
            sort_count=len(graph.sorts),
            predicate_count=len(graph.predicates),
            enum_type_count=len(graph.enums),
            enum_value_count=sum(len(e.values) for e in graph.enums),
            constraint_count=len(graph.constraints),
            edge_count=len(graph.edges),
        )

        self._cache = graph
        self._update_mtimes()
        return graph

    def _process_atom(
        self,
        atom: clingo.Symbol,
        graph: ASPOntologyGraph,
        sorts_map: dict[str, SortNode],
        predicates_map: dict[str, PredicateNode],
        enums_map: dict[str, EnumNode],
        constraints_map: dict[str, ConstraintNode],
    ) -> None:
        name = atom.name
        args = atom.arguments

        if name == "domain" and len(args) == 2:
            sort_name = str(args[0])
            domain_type = str(args[1])
            if sort_name not in sorts_map:
                sorts_map[sort_name] = SortNode(
                    id=f"sort_{sort_name}",
                    name=sort_name,
                    domain=domain_type,
                )
            else:
                sorts_map[sort_name].domain = domain_type

        elif name == "sort_info" and len(args) == 3:
            sort_name = str(args[0])
            iri = str(args[1]).strip('"')
            desc = str(args[2]).strip('"')
            if sort_name not in sorts_map:
                sorts_map[sort_name] = SortNode(
                    id=f"sort_{sort_name}",
                    name=sort_name,
                    domain="unknown",
                    iri=iri,
                    description=desc,
                )
            else:
                sorts_map[sort_name].iri = iri
                sorts_map[sort_name].description = desc

        elif name == "predicate_def" and len(args) == 4:
            # predicate_def(Name, Arity, CWA, Description)
            pred_name = str(args[0])
            arity = args[1].number
            cwa = str(args[2]) == "true"
            desc = str(args[3]).strip('"')
            predicates_map[pred_name] = PredicateNode(
                id=f"pred_{pred_name}",
                name=pred_name,
                arity=arity,
                signature=[],  # Populated by predicate_arg atoms
                description=desc,
                cwa=cwa,
            )

        elif name == "predicate_arg" and len(args) == 3:
            # predicate_arg(PredicateName, ArgPosition, SortName)
            pred_name = str(args[0])
            arg_pos = args[1].number
            sort_name = str(args[2])
            if pred_name in predicates_map:
                pred = predicates_map[pred_name]
                # Ensure signature list is long enough
                while len(pred.signature) < arg_pos:
                    pred.signature.append("")
                pred.signature[arg_pos - 1] = sort_name
                # Create edges: domain (first arg) or range (subsequent)
                if arg_pos == 1:
                    graph.edges.append(GraphEdge(
                        source=f"sort_{sort_name}",
                        target=f"pred_{pred_name}",
                        edge_type="predicate",
                    ))
                else:
                    graph.edges.append(GraphEdge(
                        source=f"pred_{pred_name}",
                        target=f"sort_{sort_name}",
                        edge_type="predicate",
                        label=pred_name if arg_pos == 2 else None,  # Label only on first range edge
                    ))

        elif name == "enum_type" and len(args) == 1:
            enum_name = str(args[0])
            if enum_name not in enums_map:
                enums_map[enum_name] = EnumNode(
                    id=f"enum_{enum_name}",
                    name=enum_name,
                )

        elif name == "enum_value" and len(args) == 2:
            enum_name = str(args[0])
            value = str(args[1])
            if enum_name not in enums_map:
                enums_map[enum_name] = EnumNode(
                    id=f"enum_{enum_name}",
                    name=enum_name,
                )
            enums_map[enum_name].values.append(value)

        elif name == "subsort" and len(args) == 2:
            child = str(args[0])
            parent = str(args[1])
            if child in sorts_map:
                sorts_map[child].parent = parent
            graph.edges.append(GraphEdge(
                source=f"sort_{child}",
                target=f"sort_{parent}",
                edge_type="subsort",
            ))

        elif name == "world_meta" and len(args) == 3:
            pred_name = str(args[0])
            is_sensitive = str(args[1]) == "true"
            if pred_name in predicates_map:
                predicates_map[pred_name].world_sensitive = is_sensitive

        elif name == "ordering_def" and len(args) == 2:
            # ordering_def(SortName, "OrderingLabel")
            # The label is metadata indicating this sort has intrinsic order.
            # Visualized as a self-loop edge with the ordering label.
            sort_name = str(args[0])
            ordering_label = str(args[1]).strip('"')
            graph.edges.append(GraphEdge(
                source=f"sort_{sort_name}",
                target=f"sort_{sort_name}",  # Self-loop indicates "has ordering"
                edge_type="ordering",
                label=ordering_label,
            ))

        elif name == "constraint_def" and len(args) == 3:
            constraint_name = str(args[0])
            constraint_type = str(args[1])
            desc = str(args[2]).strip('"')
            constraints_map[constraint_name] = ConstraintNode(
                id=f"constraint_{constraint_name}",
                name=constraint_name,
                constraint_type=constraint_type,
                description=desc,
            )
            graph.edges.append(GraphEdge(
                source=f"constraint_{constraint_name}",
                target="",  # constraint applies globally
                edge_type="constraint",
                label=constraint_name,
            ))

        elif name == "viz_hint" and len(args) == 4:
            element_name = str(args[0])
            element_type = str(args[1])
            prop = str(args[2])
            value = str(args[3]).strip('"')
            key = f"{element_type}_{element_name}"
            if key not in graph.viz_hints:
                graph.viz_hints[key] = {}
            graph.viz_hints[key][prop] = value

    def get_sort(self, name: str) -> Optional[SortNode]:
        graph = self.extract()
        for sort in graph.sorts:
            if sort.name == name:
                return sort
        return None

    def get_predicate(self, name: str) -> Optional[PredicateNode]:
        graph = self.extract()
        for pred in graph.predicates:
            if pred.name == name:
                return pred
        return None

    def to_json(self) -> str:
        import dataclasses
        graph = self.extract()
        return json.dumps(dataclasses.asdict(graph), indent=2)


if __name__ == "__main__":
    extractor = OntologyExtractor()
    print(extractor.to_json())
```

---

## Section 5: GraphQL Types

```python
# dashboard/backend/app/graphql/types/ontology.py (extended)
import strawberry
from typing import Optional, List
from enum import Enum

@strawberry.enum
class DomainType(Enum):
    PHYSICAL = "physical"
    NORMATIVE = "normative"
    CLASSIFICATION = "classification"

@strawberry.enum
class EdgeType(Enum):
    SUBSORT = "subsort"
    PREDICATE = "predicate"
    ENUM_MEMBERSHIP = "enum_membership"
    ORDERING = "ordering"
    CONSTRAINT = "constraint"

@strawberry.type
class SortNode:
    """A sort (type) in the ASP ontology."""
    id: str
    name: str
    domain: DomainType
    iri: Optional[str] = None
    description: Optional[str] = None
    parent: Optional[str] = None
    cwa: bool = True

@strawberry.type
class PredicateNode:
    """A predicate connecting sorts."""
    id: str
    name: str
    arity: int
    signature: List[str]  # Full [sort1, sort2, ...] — captures all args for 3+ arity
    cwa: bool = True  # Closed World Assumption
    is_functional: bool = False
    world_sensitive: bool = False
    description: Optional[str] = None

    @strawberry.field
    def domain_sort(self) -> str:
        """First argument sort (convenience accessor)."""
        return self.signature[0] if self.signature else ""

    @strawberry.field
    def range_sorts(self) -> List[str]:
        """Non-domain argument sorts."""
        return self.signature[1:] if len(self.signature) > 1 else []

@strawberry.type
class EnumNode:
    """An enumeration type with fixed values."""
    id: str
    name: str
    values: List[str]
    parent_sort: Optional[str] = None

@strawberry.type
class ConstraintNode:
    """A constraint in the ontology."""
    id: str
    name: str
    constraint_type: str
    description: Optional[str] = None

@strawberry.type
class GraphEdge:
    """An edge in the ontology graph."""
    source: str
    target: str
    edge_type: EdgeType
    label: Optional[str] = None

@strawberry.type
class OntologyStatistics:
    """Summary statistics for the ontology."""
    sort_count: int
    predicate_count: int
    enum_type_count: int
    enum_value_count: int
    constraint_count: int
    edge_count: int

@strawberry.type
class OntologyGraph:
    """Complete ontology graph for visualization."""
    sorts: List[SortNode]
    predicates: List[PredicateNode]
    enums: List[EnumNode]
    constraints: List[ConstraintNode]
    edges: List[GraphEdge]
    viz_hints: strawberry.scalars.JSON
    statistics: OntologyStatistics
    version: str
```

**Wire up in:** `dashboard/backend/app/graphql/schema.py`

**GraphQL Query (add to Query type):**

```graphql
type Query {
  # ... existing queries ...

  """Fetch the full ontology graph for visualization."""
  ontologyGraph: OntologyGraph!

  """Fetch a single sort by name."""
  ontologySort(name: String!): SortNode

  """Fetch a single predicate by name."""
  ontologyPredicate(name: String!): PredicateNode
}
```

**Resolver implementation:**

```python
# dashboard/backend/app/graphql/resolvers/ontology.py (extended)
# Plain functions called by Query class methods
from mistaber.viz.extractor import OntologyExtractor

_extractor = OntologyExtractor()

def get_ontology_graph() -> OntologyGraph:
    """Return the full ontology graph."""
    graph = _extractor.extract()
    return _convert_to_graphql(graph)

def get_ontology_sort(name: str) -> Optional[SortNode]:
    """Return a specific sort by name."""
    sort = _extractor.get_sort(name)
    return _convert_sort(sort) if sort else None

def get_ontology_predicate(name: str) -> Optional[PredicateNode]:
    """Return a specific predicate by name."""
    pred = _extractor.get_predicate(name)
    return _convert_predicate(pred) if pred else None
```

```python
# dashboard/backend/app/graphql/schema.py (add to Query class)
from app.graphql.resolvers.ontology import (
    get_ontology_graph,
    get_ontology_sort,
    get_ontology_predicate,
)

@strawberry.type
class Query:
    # ... existing fields ...

    @strawberry.field
    def ontology_graph(self) -> OntologyGraph:
        return get_ontology_graph()

    @strawberry.field
    def ontology_sort(self, name: str) -> Optional[SortNode]:
        return get_ontology_sort(name)

    @strawberry.field
    def ontology_predicate(self, name: str) -> Optional[PredicateNode]:
        return get_ontology_predicate(name)
```

---

## Section 6: React Component Architecture

```
dashboard/frontend/src/components/ontology-visualizer/
├── index.ts
├── OntologyVisualizer.tsx      # Main container
├── ForceGraph.tsx              # D3.js force-directed graph
├── NodeRenderer.tsx            # Shape/color rendering
├── EdgeRenderer.tsx            # Edge styling
├── Toolbar.tsx                 # Top toolbar
├── Legend.tsx                  # Visual vocabulary legend
├── LeftSidebar/
│   ├── index.tsx
│   ├── OntologyPanel.tsx       # Ontology selection
│   ├── FilterPanel.tsx         # Domain/sort filters
│   ├── OptionsPanel.tsx        # Layout options
│   └── ModesPanel.tsx          # Editing/pick modes
├── RightSidebar/
│   ├── index.tsx
│   ├── SelectionDetails.tsx    # Selected element info
│   └── StatisticsPanel.tsx     # Ontology stats
├── ExportMenu.tsx              # SVG/PNG/JSON export
├── hooks/
│   ├── useOntologyData.ts      # GraphQL data fetching
│   ├── useForceSimulation.ts   # D3 simulation
│   └── useSelection.ts         # Selection state
├── utils/
│   ├── visualVocabulary.ts     # Color/shape mappings
│   ├── layoutStrategies.ts     # Force parameters
│   └── exporters.ts            # Export functions
└── types.ts                    # TypeScript interfaces
```

---

## Section 7: Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│ Toolbar: [⌖ center] [+] [-] [Pause] [Reset] [Export ▼]      │
├──────────────┬──────────────────────────────────────────────┤
│              │                                              │
│  LEFT        │                                              │
│  SIDEBAR     │          FORCE GRAPH CANVAS                  │
│              │                                              │
│  - Ontology  │                                              │
│  - Filter    │                                              │
│  - Options   │                                              │
│  - Modes     │                                              │
│              │                                              │
├──────────────┼──────────────────────────────────────────────┤
│  RIGHT       │                                              │
│  SIDEBAR     │                                              │
│  (collapsible)                                              │
│  - Selected  │                                              │
│    Element   │                                              │
│  - Statistics│                                              │
│  - Metadata  │                                              │
├──────────────┴──────────────────────────────────────────────┤
│ [Legend: ● Sort  ◆ Predicate  ▢ Enum  --- subsort  → rel]   │
└─────────────────────────────────────────────────────────────┘
```

---

## Section 8: Interactions

### Mouse/Touch

| Action | Behavior |
|--------|----------|
| Click node | Select → show details |
| Double-click | Expand/collapse connected |
| Drag node | Pin to position |
| Click background | Deselect all |
| Scroll/pinch | Zoom (0.1x - 4x) |
| Drag background | Pan view |
| Hover node | Highlight neighbors |
| Right-click | Context menu |

### Keyboard

| Key | Action |
|-----|--------|
| `Escape` | Deselect |
| `F` | Fit to viewport |
| `R` | Reset layout |
| `P` | Pause simulation |
| `1-3` | Filter by domain |
| `L` | Toggle legend |
| `/` | Focus search |

---

## Section 9: Test Strategy

### Unit Tests (pytest)

**`tests/viz/test_generate_meta.py`**
- `test_load_vocabulary()` — verifies base.yaml loads correctly
- `test_generate_meta_lp_sorts()` — all sorts from base.yaml appear as `domain/2` facts
- `test_generate_meta_lp_enums()` — all enumerations generate `enum_type/1` and `enum_value/2`
- `test_generate_meta_lp_predicates()` — predicates generate `predicate_def/4` and `predicate_arg/3`
- `test_infer_domain()` — domain inference matches expected categories
- `test_roundtrip()` — generated meta.lp can be loaded by clingo without errors

**`tests/viz/test_extractor.py`**
- `test_extract_sorts()` — extracted sorts match base.yaml
- `test_extract_predicates()` — predicate arity and args correct
- `test_extract_enums()` — enum values match
- `test_extract_edges()` — edges created for domain/range relationships
- `test_extract_constraints()` — constraint_def atoms processed
- `test_extract_viz_hints()` — viz_hint atoms populate viz_hints dict
- `test_cache_invalidation()` — cache invalidates when files change
- `test_to_json()` — JSON serialization works

### Integration Tests (pytest)

**`tests/graphql/test_ontology_resolver.py`**
- `test_ontology_graph_query()` — GraphQL query returns valid OntologyGraph
- `test_ontology_statistics()` — statistics match expected counts
- `test_sort_filtering()` — domain filter works

### Frontend Tests (vitest + testing-library)

**`dashboard/frontend/src/components/ontology-visualizer/__tests__/`**
- `OntologyVisualizer.test.tsx` — renders without crashing, shows loading state
- `ForceGraph.test.tsx` — D3 simulation initializes, nodes rendered
- `useOntologyData.test.ts` — GraphQL query hook works
- `useForceSimulation.test.ts` — simulation starts/stops/resets
- `Legend.test.tsx` — all node types shown
- `Toolbar.test.tsx` — button clicks trigger callbacks

### E2E Tests (Playwright)

**Setup required:** Playwright is not yet configured. Add during Phase 7.

**`dashboard/frontend/e2e/ontology-visualizer.spec.ts`** (proposed location)
- Navigate to ontology view
- Wait for graph to render
- Click a node → right sidebar shows details
- Use filter panel → nodes filter correctly
- Zoom in/out → canvas scales
- Export SVG → file downloads

**Playwright config:** `dashboard/frontend/playwright.config.ts`

---

## Section 10: Implementation Phases

### Phase 1: Meta-Ontology Foundation
- `mistaber/viz/__init__.py`
- `mistaber/viz/generate_meta.py`
- `mistaber/viz/extractor.py`
- `mistaber/viz/types.py`
- `tests/viz/test_generate_meta.py`
- `tests/viz/test_extractor.py`
- Generate initial `mistaber/ontology/meta.lp`

### Phase 2: GraphQL Extension
- Extend `dashboard/backend/app/graphql/types/ontology.py`
- Extend `dashboard/backend/app/graphql/resolvers/ontology.py`
- Wire up in `dashboard/backend/app/graphql/schema.py`
- `tests/graphql/test_ontology_resolver.py`

### Phase 3: Remove @xyflow/react, Add viASP
- Remove `@xyflow/react` from `dashboard/frontend/package.json`
- **DerivationTree.tsx** → Refactor to use viASP (derivation/explanation viz)
- **WorldsView.tsx** → Refactor to use D3.js (Kripke DAG is NOT a derivation tree)
- Add `viasp` to Python dependencies for backend derivation viz

**Note:** viASP is for ASP derivation/explanation visualization (how conclusions are derived).
WorldsView shows Kripke world accessibility (modal logic DAG) — a different concept.
Both will use D3.js; only DerivationTree uses viASP.

### Phase 4: React Component Shell
- Create `dashboard/frontend/src/components/ontology-visualizer/` directory
- Add GraphQL queries
- Wire up routing
- Basic tests

### Phase 5: D3.js Force Graph
- `ForceGraph.tsx` with D3 simulation
- `NodeRenderer.tsx` and `EdgeRenderer.tsx`
- `utils/visualVocabulary.ts`
- Component tests

### Phase 6: Sidebars & Controls
- Left sidebar panels
- Right sidebar details
- Toolbar and legend
- Component tests

### Phase 7: Export & Polish
- Export menu (SVG, PNG, JSON, ASP)
- Keyboard shortcuts
- Accessibility
- E2E tests

---

## Section 11: Migration Notes

### Removing @xyflow/react

Files affected:
- `dashboard/frontend/src/views/WorldsView.tsx`
- `dashboard/frontend/src/components/DerivationTree.tsx`
- `dashboard/frontend/package.json`

**Replacement strategy:**

| Component | Current | Replacement | Rationale |
|-----------|---------|-------------|-----------|
| `DerivationTree.tsx` | @xyflow/react | viASP | viASP is designed for ASP derivation visualization |
| `WorldsView.tsx` | @xyflow/react | D3.js | Kripke DAG is modal logic structure, not derivation |
| `OntologyVisualizer` | (new) | D3.js | WebVOWL-style schema visualization |

**viASP integration options for DerivationTree:**
1. **Iframe embed** — viASP runs as standalone server, frontend embeds via iframe
2. **API integration** — Backend runs viASP, exposes graph data via GraphQL, frontend renders with D3
3. **viASP Python API** — Use `viasp` package programmatically to generate graph JSON

Recommended: Option 2 for consistency with ontology visualizer architecture.

---

## Integration

Maps to **ROADMAP.md v0.4.x milestone**:
```markdown
## v0.4.x — Developer Experience & Tooling
- [ ] ASP Ontology Visualizer (WebVOWL-inspired)
- [ ] viASP integration for derivation visualization
```
