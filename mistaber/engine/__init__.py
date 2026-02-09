# mistaber/engine/__init__.py
"""Mistaber Engine package."""

from mistaber.engine.engine import MistaberEngine

# Backward-compat alias (deprecated — use MistaberEngine)
HsrsEngine = MistaberEngine

__all__ = ["MistaberEngine", "HsrsEngine"]
