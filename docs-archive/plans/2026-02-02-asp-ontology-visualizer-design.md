# ASP Ontology Visualizer Design

**Date:** 2026-02-02
**Status:** Approved
**Approach:** Native D3.js (Approach D)

## Overview

A WebVOWL-inspired visualization tool for the Mistaber ASP ontology, built with D3.js force-directed graphs and React, integrated with the existing dashboard via GraphQL.

## Design Goals

1. **Data-driven extensibility** — Schema extracted from ASP meta-predicates, not hardcoded
2. **WebVOWL UX patterns** — Familiar sidebar layout, visual vocabulary, interactions
3. **GraphQL integration** — Leverage existing Strawberry infrastructure
4. **Self-describing ontology** — meta.lp predicates enable automatic schema discovery

---

## Section 1: Visual Vocabulary

### Node Types

| ASP Concept | Shape | Color | Rationale |
|------------|-------|-------|-----------|
| **Sort** (physical) | Circle | `#aaccff` (light blue) | Primary entities like `food`, `vessel` |
| **Sort** (normative) | Circle | `#c4e0a5` (light green) | Status/state like `madrega`, `issur` |
| **Sort** (epistemic) | Circle | `#d4a5e0` (light purple) | World-related: `posek`, `kripke_world` |
| **Enum Type** | Rounded rect | `#ffc` (yellow) | Closed sets: `food_category`, `nat_source` |
| **Enum Value** | Small circle | `#fc9` (orange) | Individual values: `basar`, `chalav` |
| **Predicate** (relation) | Rhombus | `#69c` (blue) | Binary relations between sorts |
| **Predicate** (property) | Small rhombus | `#9cf` (lighter blue) | Unary attributes |
| **External/Owl** | Dashed circle | `#eee` (gray) | Future OWL integration points |

### Edge Types

| Relationship | Style | Arrow | Label |
|-------------|-------|-------|-------|
| `subsort` | Solid thick | Triangle | (none) |
| `domain→range` | Solid | Arrow | predicate name |
| `enum membership` | Dotted | None | (none) |
| `ordering` | Dashed | Arrow | `<` |
| `constraint` | Red dotted | None | constraint name |

---

## Section 2: Meta-Ontology (meta.lp)

Self-describing predicates that enable automatic schema extraction:

```prolog
%% =============================================================================
%% META-ONTOLOGY: Self-describing predicates for schema extraction
%% =============================================================================

%% Domain classification
%% domain(SortName, DomainType) - classifies sorts into domains
domain(food, physical).
domain(vessel, physical).
domain(madrega, normative).
domain(issur, normative).
domain(posek, epistemic).
domain(kripke_world, epistemic).
domain(food_category, classification).

%% Sort metadata
%% sort_info(SortName, IRI, Description)
sort_info(food, "mistaber:food", "Physical food items subject to kashrut laws").
sort_info(vessel, "mistaber:vessel", "Cooking vessels that may absorb taste").
sort_info(madrega, "mistaber:madrega", "Halachic status level of food").

%% Predicate definitions
%% predicate_def(Name, Arity, PredicateType, Description)
%% PredicateType: object | datatype | annotation
predicate_def(has_category, 2, object, "Food belongs to category").
predicate_def(cooks_in, 2, object, "Food cooked in vessel").
predicate_def(nat_source, 2, datatype, "Natural source of food item").

%% Predicate argument types
%% predicate_arg(PredicateName, ArgPosition, SortName, ArgRole)
%% ArgRole: domain | range | value
predicate_arg(has_category, 1, food, domain).
predicate_arg(has_category, 2, food_category, range).
predicate_arg(cooks_in, 1, food, domain).
predicate_arg(cooks_in, 2, vessel, range).

%% Enumeration types
%% enum_type(TypeName) - marks a sort as enumeration
enum_type(food_category).
enum_type(nat_source).
enum_type(cook_method).

%% Enumeration values
%% enum_value(TypeName, Value)
enum_value(food_category, basar).
enum_value(food_category, chalav).
enum_value(food_category, pareve).
enum_value(food_category, dag).

%% Ordering relationships
%% ordering_def(SortName, OrderingPredicate)
ordering_def(madrega, madrega_order).

%% Constraint definitions
%% constraint_def(ConstraintName, ConstraintType, Description)
%% ConstraintType: disjoint | functional | inverse_functional | cardinality
constraint_def(basar_chalav_disjoint, disjoint, "Meat and dairy are mutually exclusive").

%% World-sensitivity metadata
%% world_meta(PredicateName, IsSensitive, DefaultAssumption)
%% DefaultAssumption: cwa | owa
world_meta(has_category, false, cwa).
world_meta(psak, true, owa).
world_meta(holds, true, owa).

%% Visualization hints
%% viz_hint(ElementName, ElementType, Property, Value)
viz_hint(food, sort, color, "#aaccff").
viz_hint(madrega, sort, color, "#c4e0a5").
viz_hint(has_category, predicate, style, "solid").
```

---

## Section 3: Python Extractor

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
    domain_sort: str
    range_sort: Optional[str] = None
    is_functional: bool = False
    world_sensitive: bool = False
    description: Optional[str] = None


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
    edges: list[GraphEdge] = field(default_factory=list)
    statistics: OntologyStatistics = field(default_factory=OntologyStatistics)
    version: str = "1.0.0"


class OntologyExtractor:
    """Extract ontology structure from ASP meta-predicates."""

    def __init__(self, base_path: Optional[Path] = None):
        self.base_path = base_path or Path(__file__).parents[2] / "ontology"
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

        # Extract from model
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(atoms=True):
                    self._process_atom(
                        atom, graph, sorts_map, predicates_map, enums_map
                    )

        # Populate graph from maps
        graph.sorts = list(sorts_map.values())
        graph.predicates = list(predicates_map.values())
        graph.enums = list(enums_map.values())

        # Calculate statistics
        graph.statistics = OntologyStatistics(
            sort_count=len(graph.sorts),
            predicate_count=len(graph.predicates),
            enum_type_count=len(graph.enums),
            enum_value_count=sum(len(e.values) for e in graph.enums),
            constraint_count=len([e for e in graph.edges if e.edge_type == "constraint"]),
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
            pred_name = str(args[0])
            arity = args[1].number
            pred_type = str(args[2])
            desc = str(args[3]).strip('"')
            predicates_map[pred_name] = PredicateNode(
                id=f"pred_{pred_name}",
                name=pred_name,
                arity=arity,
                domain_sort="",
                description=desc,
            )

        elif name == "predicate_arg" and len(args) == 4:
            pred_name = str(args[0])
            sort_name = str(args[2])
            role = str(args[3])
            if pred_name in predicates_map:
                if role == "domain":
                    predicates_map[pred_name].domain_sort = sort_name
                elif role == "range":
                    predicates_map[pred_name].range_sort = sort_name
                # Create edge
                if role in ("domain", "range"):
                    graph.edges.append(GraphEdge(
                        source=f"sort_{sort_name}" if role == "domain" else f"pred_{pred_name}",
                        target=f"pred_{pred_name}" if role == "domain" else f"sort_{sort_name}",
                        edge_type="predicate",
                        label=pred_name if role == "range" else None,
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
            assumption = str(args[2])
            if pred_name in predicates_map:
                predicates_map[pred_name].world_sensitive = is_sensitive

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

## Section 4: GraphQL Types

```python
# dashboard/backend/app/graphql/types/ontology.py (extended)
import strawberry
from typing import Optional, List
from enum import Enum

@strawberry.enum
class DomainType(Enum):
    PHYSICAL = "physical"
    NORMATIVE = "normative"
    EPISTEMIC = "epistemic"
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
    domain_sort: str
    range_sort: Optional[str] = None
    is_functional: bool = False
    world_sensitive: bool = False
    description: Optional[str] = None

@strawberry.type
class EnumNode:
    """An enumeration type with fixed values."""
    id: str
    name: str
    values: List[str]
    parent_sort: Optional[str] = None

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
    edges: List[GraphEdge]
    statistics: OntologyStatistics
    version: str
```

---

## Section 5: React Component Architecture

```
src/components/ontology-visualizer/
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

## Section 6: Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│ Toolbar: [⌖ center] [+] [-] [Pause] [Reset] [Export ▼]      │
├──────────────┬──────────────────────────────┬───────────────┤
│              │                              │               │
│  LEFT        │                              │  RIGHT        │
│  SIDEBAR     │     FORCE GRAPH CANVAS       │  SIDEBAR      │
│              │                              │               │
│  - Ontology  │                              │  - Selected   │
│  - Filter    │                              │    Element    │
│  - Options   │                              │  - Statistics │
│  - Modes     │                              │  - Metadata   │
│              │                              │               │
├──────────────┴──────────────────────────────┴───────────────┤
│ [Legend: ● Sort  ◆ Predicate  ▢ Enum  --- subsort  → rel]   │
└─────────────────────────────────────────────────────────────┘
```

---

## Section 7: Interactions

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

## Section 8: Implementation Phases

### Phase 1: Meta-Ontology Foundation
- `mistaber/ontology/meta.lp`
- `mistaber/viz/__init__.py`
- `mistaber/viz/extractor.py`
- `mistaber/viz/types.py`

### Phase 2: GraphQL Extension
- Extend `dashboard/backend/app/graphql/types/ontology.py`
- Extend `dashboard/backend/app/graphql/resolvers/ontology.py`
- Wire up in `dashboard/backend/app/graphql/types/query.py`

### Phase 3: React Component Shell
- Create component directory structure
- Add GraphQL queries
- Wire up routing

### Phase 4: D3.js Force Graph
- ForceGraph.tsx with D3 simulation
- Node/Edge renderers
- Visual vocabulary utilities

### Phase 5: Sidebars & Controls
- Left sidebar panels
- Right sidebar details
- Toolbar and legend

### Phase 6: Export & Polish
- Export menu (SVG, PNG, JSON, ASP)
- Keyboard shortcuts
- Accessibility

---

## Integration

Maps to **ROADMAP.md v0.4.x milestone**:
```markdown
## v0.4.x — Developer Experience & Tooling
- [ ] ASP Ontology Visualizer (WebVOWL-inspired)
```
