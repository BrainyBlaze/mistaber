# dashboard/backend/app/graphql/resolvers/ontology.py
"""Resolvers for ontology queries."""

import logging
from pathlib import Path
from typing import Any, List, Optional, cast

from app.graphql.types.ontology import (
    ConstraintNode,
    EnumNode,
    GraphEdge,
    OntologyGraph,
    OntologyStatistics,
    Predicate,
    PredicateNodeGQL,
    ProvenanceEntryGQL,
    SortNode,
    WorldNodeGQL,
)

logger = logging.getLogger(__name__)

# Path to the vocabulary registry
VOCABULARY_PATH = Path(__file__).parents[5] / "mistaber" / "dsl" / "vocabulary" / "base.yaml"


def get_predicates(
    domain: Optional[str] = None,
    search: Optional[str] = None,
    worktree_path: Optional[str] = None,
) -> List[Predicate]:
    """
    Resolve predicates from the vocabulary registry.

    Args:
        domain: Optional filter by domain (first sort in signature)
        search: Optional search term for predicate names
        worktree_path: Optional worktree path for session-aware lookups

    Returns:
        List of Predicate objects matching the filters
    """
    try:
        from mistaber.dsl.vocabulary.registry import PredicateRegistry

        vocab_path = (
            Path(worktree_path) / "mistaber" / "dsl" / "vocabulary" / "base.yaml"
            if worktree_path
            else VOCABULARY_PATH
        )
        registry = PredicateRegistry.load(vocab_path)
        predicates = []

        for name, pred in registry._predicates.items():
            # Extract domain from first sort in signature
            pred_domain = pred.signature[0] if pred.signature else "unknown"
            signature_str = ", ".join(pred.signature)

            predicate = Predicate(
                name=pred.name,
                arity=pred.arity,
                domain=pred_domain,
                signature=signature_str,
                description=pred.english,
            )

            # Apply domain filter
            if domain and predicate.domain != domain:
                continue

            # Apply search filter
            if search and search.lower() not in predicate.name.lower():
                continue

            predicates.append(predicate)

        # Sort by name for consistent ordering
        predicates.sort(key=lambda p: p.name)
        return predicates

    except Exception:
        logger.exception("Failed to load predicates from vocabulary registry")
        return []


def get_predicate(name: str, worktree_path: Optional[str] = None) -> Optional[Predicate]:
    """
    Resolve a single predicate by name.

    Args:
        name: The predicate name to look up
        worktree_path: Optional worktree path for session-aware lookups

    Returns:
        Predicate object if found, None otherwise
    """
    try:
        from mistaber.dsl.vocabulary.registry import PredicateRegistry

        vocab_path = (
            Path(worktree_path) / "mistaber" / "dsl" / "vocabulary" / "base.yaml"
            if worktree_path
            else VOCABULARY_PATH
        )
        registry = PredicateRegistry.load(vocab_path)
        pred = registry.get_predicate(name)

        if pred is None:
            return None

        pred_domain = pred.signature[0] if pred.signature else "unknown"
        signature_str = ", ".join(pred.signature)

        return Predicate(
            name=pred.name,
            arity=pred.arity,
            domain=pred_domain,
            signature=signature_str,
            description=pred.english,
        )

    except Exception:
        logger.exception("Failed to get predicate: %s", name)
        return None


# =============================================================================
# Ontology Graph Resolvers (for Visualizer)
# =============================================================================


def get_ontology_graph(worktree_path: Optional[str] = None) -> OntologyGraph:
    """
    Get the complete ontology graph for visualization.

    Args:
        worktree_path: Optional worktree path for session-aware lookups

    Returns:
        OntologyGraph with all sorts, predicates, enums, constraints, and edges.
    """
    try:
        from mistaber.viz.extractor import OntologyExtractor

        extractor = (
            OntologyExtractor(base_path=Path(worktree_path) / "mistaber" / "ontology")
            if worktree_path
            else OntologyExtractor()
        )
        graph = extractor.extract()

        # Convert to GraphQL types
        sorts = [
            SortNode(
                id=s.id,
                name=s.name,
                domain=s.domain,
                iri=s.iri,
                description=s.description,
                parent=s.parent,
                cwa=s.cwa,
                source_file=s.source_file,
                encoding_note=s.encoding_note,
            )
            for s in graph.sorts
        ]

        predicates = [
            PredicateNodeGQL(
                id=p.id,
                name=p.name,
                arity=p.arity,
                signature=p.signature,
                cwa=p.cwa,
                is_functional=p.is_functional,
                world_sensitive=p.world_sensitive,
                description=p.description,
                hebrew=p.hebrew,
                mandatory=p.mandatory,
                derived=p.derived,
                source_file=p.source_file,
                encoding_note=p.encoding_note,
            )
            for p in graph.predicates
        ]

        enums = [
            EnumNode(
                id=e.id,
                name=e.name,
                values=e.values,
                parent_sort=e.parent_sort,
            )
            for e in graph.enums
        ]

        worlds = [
            WorldNodeGQL(
                id=w.id,
                name=w.name,
                era=w.era,
                endorsement_mode=w.endorsement_mode,
                aware_of=w.aware_of,
                encoding_note=w.encoding_note,
            )
            for w in graph.worlds
        ]

        constraints = [
            ConstraintNode(
                id=c.id,
                name=c.name,
                constraint_type=c.constraint_type,
                description=c.description,
            )
            for c in graph.constraints
        ]

        provenance = [
            ProvenanceEntryGQL(
                proposition=p.proposition,
                world=p.world,
                mode=p.mode,
                source_world=p.source_world,
                strength=p.strength,
            )
            for p in graph.provenance
        ]

        edges = [
            GraphEdge(
                source=e.source,
                target=e.target,
                edge_type=e.edge_type,
                label=e.label,
            )
            for e in graph.edges
        ]

        statistics = OntologyStatistics(
            sort_count=graph.statistics.sort_count,
            predicate_count=graph.statistics.predicate_count,
            enum_type_count=graph.statistics.enum_type_count,
            enum_value_count=graph.statistics.enum_value_count,
            constraint_count=graph.statistics.constraint_count,
            world_count=graph.statistics.world_count,
            edge_count=graph.statistics.edge_count,
        )

        return OntologyGraph(
            sorts=sorts,
            predicates=predicates,
            enums=enums,
            worlds=worlds,
            constraints=constraints,
            provenance=provenance,
            edges=edges,
            viz_hints=cast(Any, graph.viz_hints),
            statistics=statistics,
            version=graph.version,
        )

    except Exception:
        logger.exception("Failed to extract ontology graph (worktree=%s)", worktree_path)
        return OntologyGraph(
            sorts=[],
            predicates=[],
            enums=[],
            worlds=[],
            constraints=[],
            provenance=[],
            edges=[],
            viz_hints={},  # type: ignore[arg-type]
            statistics=OntologyStatistics(
                sort_count=0,
                predicate_count=0,
                enum_type_count=0,
                enum_value_count=0,
                constraint_count=0,
                world_count=0,
                edge_count=0,
            ),
            version="1.0.0",
        )


def get_ontology_sort(name: str, worktree_path: Optional[str] = None) -> Optional[SortNode]:
    """
    Get a single sort by name.

    Args:
        name: The sort name to look up.
        worktree_path: Optional worktree path for session-aware lookups

    Returns:
        SortNode if found, None otherwise.
    """
    try:
        from mistaber.viz.extractor import OntologyExtractor

        extractor = (
            OntologyExtractor(base_path=Path(worktree_path) / "mistaber" / "ontology")
            if worktree_path
            else OntologyExtractor()
        )
        sort = extractor.get_sort(name)

        if sort is None:
            return None

        return SortNode(
            id=sort.id,
            name=sort.name,
            domain=sort.domain,
            iri=sort.iri,
            description=sort.description,
            parent=sort.parent,
            cwa=sort.cwa,
            source_file=sort.source_file,
            encoding_note=sort.encoding_note,
        )

    except Exception:
        logger.exception("Failed to get sort: %s", name)
        return None


def get_ontology_predicate_node(
    name: str, worktree_path: Optional[str] = None
) -> Optional[PredicateNodeGQL]:
    """
    Get a single predicate node by name (for graph visualization).

    Args:
        name: The predicate name to look up.
        worktree_path: Optional worktree path for session-aware lookups

    Returns:
        PredicateNodeGQL if found, None otherwise.
    """
    try:
        from mistaber.viz.extractor import OntologyExtractor

        extractor = (
            OntologyExtractor(base_path=Path(worktree_path) / "mistaber" / "ontology")
            if worktree_path
            else OntologyExtractor()
        )
        pred = extractor.get_predicate(name)

        if pred is None:
            return None

        return PredicateNodeGQL(
            id=pred.id,
            name=pred.name,
            arity=pred.arity,
            signature=pred.signature,
            cwa=pred.cwa,
            is_functional=pred.is_functional,
            world_sensitive=pred.world_sensitive,
            description=pred.description,
            hebrew=pred.hebrew,
            mandatory=pred.mandatory,
            derived=pred.derived,
            source_file=pred.source_file,
            encoding_note=pred.encoding_note,
        )

    except Exception:
        logger.exception("Failed to get predicate node: %s", name)
        return None
