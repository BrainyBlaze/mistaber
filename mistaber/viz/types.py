"""Type definitions for ASP ontology visualization."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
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


@dataclass
class PredicateNode:
    """A predicate connecting sorts."""

    id: str
    name: str
    arity: int
    signature: list[str] = field(default_factory=list)
    cwa: bool = True
    is_functional: bool = False
    world_sensitive: bool = False
    description: Optional[str] = None
    hebrew: Optional[str] = None
    mandatory: bool = False
    derived: bool = False
    source_file: Optional[str] = None
    encoding_note: Optional[str] = None

    @property
    def domain_sort(self) -> str:
        """First argument sort."""
        return self.signature[0] if self.signature else ""

    @property
    def range_sorts(self) -> list[str]:
        """Non-domain argument sorts."""
        return self.signature[1:] if len(self.signature) > 1 else []


@dataclass
class EnumNode:
    """An enumeration type with fixed values."""

    id: str
    name: str
    values: list[str] = field(default_factory=list)
    parent_sort: Optional[str] = None


@dataclass
class WorldNode:
    """A Kripke world in the ontology."""

    id: str
    name: str
    era: Optional[str] = None
    endorsement_mode: Optional[str] = None
    aware_of: list[str] = field(default_factory=list)
    encoding_note: Optional[str] = None


@dataclass
class ProvenanceEntry:
    """A holding provenance record from enriched Kripke semantics."""

    proposition: str
    world: str
    mode: str  # "asserted", "endorsed", "inherited"
    source_world: Optional[str] = None  # For inherited: which parent
    strength: Optional[str] = None  # "strong", "moderate", "weak"


@dataclass
class ConstraintNode:
    """A constraint in the ontology."""

    id: str
    name: str
    constraint_type: str
    description: Optional[str] = None


@dataclass
class GraphEdge:
    """An edge in the ontology graph."""

    source: str
    target: str
    edge_type: str
    label: Optional[str] = None


@dataclass
class OntologyStatistics:
    """Summary statistics for the ontology."""

    sort_count: int = 0
    predicate_count: int = 0
    enum_type_count: int = 0
    enum_value_count: int = 0
    constraint_count: int = 0
    world_count: int = 0
    edge_count: int = 0


@dataclass
class ASPOntologyGraph:
    """Complete ontology graph for visualization."""

    sorts: list[SortNode] = field(default_factory=list)
    predicates: list[PredicateNode] = field(default_factory=list)
    enums: list[EnumNode] = field(default_factory=list)
    worlds: list[WorldNode] = field(default_factory=list)
    constraints: list[ConstraintNode] = field(default_factory=list)
    provenance: list[ProvenanceEntry] = field(default_factory=list)
    edges: list[GraphEdge] = field(default_factory=list)
    viz_hints: dict[str, dict[str, str]] = field(default_factory=dict)
    statistics: OntologyStatistics = field(default_factory=OntologyStatistics)
    version: str = "1.0.0"
