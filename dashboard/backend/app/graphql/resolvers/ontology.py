# dashboard/backend/app/graphql/resolvers/ontology.py
"""Resolvers for ontology queries."""

from pathlib import Path
from typing import List, Optional

from app.graphql.types.ontology import Predicate

# Path to the vocabulary registry
VOCABULARY_PATH = Path(__file__).parents[5] / "mistaber" / "dsl" / "vocabulary" / "base.yaml"


def get_predicates(domain: Optional[str] = None, search: Optional[str] = None) -> List[Predicate]:
    """
    Resolve predicates from the vocabulary registry.

    Args:
        domain: Optional filter by domain (first sort in signature)
        search: Optional search term for predicate names

    Returns:
        List of Predicate objects matching the filters
    """
    try:
        from mistaber.dsl.vocabulary.registry import PredicateRegistry

        registry = PredicateRegistry.load(VOCABULARY_PATH)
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
        # Gracefully handle cases where registry is unavailable
        return []


def get_predicate(name: str) -> Optional[Predicate]:
    """
    Resolve a single predicate by name.

    Args:
        name: The predicate name to look up

    Returns:
        Predicate object if found, None otherwise
    """
    try:
        from mistaber.dsl.vocabulary.registry import PredicateRegistry

        registry = PredicateRegistry.load(VOCABULARY_PATH)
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
        return None
