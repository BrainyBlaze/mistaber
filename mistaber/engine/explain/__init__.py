"""Explanation generation module.

This module provides explanation generation for HSRS derivations:
- Derivation/DerivationBuilder: Legacy derivation tree structures
- ExplanationFormatter: Human-readable formatting for derivations
- XclingoExplainer: xclingo2-based explanation generation
- DerivationNode: Node structure for xclingo derivation trees
"""

from core.engine.explain.derivation import Derivation, DerivationBuilder
from core.engine.explain.formatter import ExplanationFormatter
from core.engine.xclingo_explain import XclingoExplainer, DerivationNode

__all__ = [
    "Derivation",
    "DerivationBuilder",
    "ExplanationFormatter",
    "XclingoExplainer",
    "DerivationNode",
]
