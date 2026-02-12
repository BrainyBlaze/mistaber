# dashboard/backend/app/graphql/types/ontology.py
"""GraphQL types for ontology entities."""

from enum import Enum
from typing import List, Optional

import strawberry

# =============================================================================
# Existing Types (Predicate Registry)
# =============================================================================


@strawberry.type
class Predicate:
    """Represents a predicate in the halachic ontology."""

    name: str
    arity: int
    domain: str
    signature: str
    description: Optional[str] = None


@strawberry.type
class Rule:
    """Represents a halachic rule in ASP format."""

    id: str
    file: str
    line: int
    head: str
    body: List[str]
    worlds: List[str]


# =============================================================================
# Ontology Graph Types (for Visualizer)
# =============================================================================


@strawberry.enum
class DomainType(Enum):
    """Domain classification for sorts."""

    PHYSICAL = "physical"
    NORMATIVE = "normative"
    CLASSIFICATION = "classification"


@strawberry.enum
class EdgeType(Enum):
    """Type of edge in the ontology graph."""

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
    domain: str
    iri: Optional[str] = None
    description: Optional[str] = None
    parent: Optional[str] = None
    cwa: bool = True
    source_file: Optional[str] = None
    encoding_note: Optional[str] = None


@strawberry.type
class PredicateNodeGQL:
    """A predicate connecting sorts (GraphQL version)."""

    id: str
    name: str
    arity: int
    signature: List[str]
    cwa: bool = True
    is_functional: bool = False
    world_sensitive: bool = False
    description: Optional[str] = None
    hebrew: Optional[str] = None
    mandatory: bool = False
    derived: bool = False
    source_file: Optional[str] = None
    encoding_note: Optional[str] = None

    @strawberry.field
    def domain_sort(self) -> str:
        """First argument sort."""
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
class WorldNodeGQL:
    """A Kripke world in the ontology."""

    id: str
    name: str
    era: Optional[str] = None
    endorsement_mode: Optional[str] = None
    aware_of: List[str] = strawberry.field(default_factory=list)
    encoding_note: Optional[str] = None


@strawberry.type
class ConstraintNode:
    """A constraint in the ontology."""

    id: str
    name: str
    constraint_type: str
    description: Optional[str] = None


@strawberry.type
class ProvenanceEntryGQL:
    """A holding provenance record from enriched Kripke semantics."""

    proposition: str
    world: str
    mode: str  # "asserted", "endorsed", "inherited"
    source_world: Optional[str] = None
    strength: Optional[str] = None


@strawberry.type
class GraphEdge:
    """An edge in the ontology graph."""

    source: str
    target: str
    edge_type: str
    label: Optional[str] = None


@strawberry.type
class OntologyStatistics:
    """Summary statistics for the ontology."""

    sort_count: int
    predicate_count: int
    enum_type_count: int
    enum_value_count: int
    constraint_count: int
    world_count: int = 0
    edge_count: int


@strawberry.type
class OntologyGraph:
    """Complete ontology graph for visualization."""

    sorts: List[SortNode]
    predicates: List[PredicateNodeGQL]
    enums: List[EnumNode]
    worlds: List[WorldNodeGQL]
    constraints: List[ConstraintNode]
    provenance: List[ProvenanceEntryGQL] = strawberry.field(default_factory=list)
    edges: List[GraphEdge]
    viz_hints: strawberry.scalars.JSON
    statistics: OntologyStatistics
    version: str
