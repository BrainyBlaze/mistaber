"""Import-level behavior tests.

These tests ensure Mistaber can be imported in environments where optional
solver dependencies may not be installed. Runtime errors should occur when
initializing/using the engine, not at module import time.
"""

import importlib

import pytest


def test_engine_module_imports_without_clingo() -> None:
    # In this repository, many tests are skip-gated on clingo availability.
    # If the engine raises ImportError at import time, the skip gates never run
    # and the entire suite crashes during collection.
    try:
        importlib.import_module("mistaber.engine.engine")
    except ImportError as e:
        pytest.fail(f"mistaber.engine.engine should import without clingo installed: {e}")

