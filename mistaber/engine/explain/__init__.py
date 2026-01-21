"""Explanation generation module.

This module provides explanation generation for HSRS derivations:
- Derivation/DerivationBuilder: Legacy derivation tree structures
- ExplanationFormatter: Human-readable formatting for derivations
- XclingoExplainer: xclingo2-based explanation generation
- DerivationNode: Node structure for xclingo derivation trees
"""

from mistaber.engine.explain.derivation import Derivation, DerivationBuilder
from mistaber.engine.explain.formatter import ExplanationFormatter
from mistaber.engine.xclingo_explain import XclingoExplainer, DerivationNode

__all__ = [
    "Derivation",
    "DerivationBuilder",
    "ExplanationFormatter",
    "XclingoExplainer",
    "DerivationNode",
]
