# tests/engine/test_policy_asp.py
"""Tests for the ASP-level policy layer (policy_override/config_policy -> policy).

These are clingo-level tests that exercise the *solver* semantics directly.
They are intentionally independent of the Python engine wrapper so they can
fail fast when ASP constraints/derivations drift.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Set

import pytest

try:
    import clingo

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_DIR = PROJECT_ROOT / "mistaber" / "ontology"
ENGINE_DIR = PROJECT_ROOT / "mistaber" / "engine"


def _create_control_with_policy() -> "clingo.Control":
    ctl = clingo.Control(["--warn=none"])

    # Only load schema sorts (policy_type/1, policy_value/2, etc.).
    ctl.load(str(ONTOLOGY_DIR / "schema" / "sorts.lp"))

    # Policy layer under test.
    ctl.load(str(ENGINE_DIR / "policy.lp"))

    return ctl


def _solve_atoms(ctl: "clingo.Control") -> Optional[Set[str]]:
    ctl.ground([("base", []), ("test", [])])

    with ctl.solve(yield_=True) as handle:
        for model in handle:
            return {str(a) for a in model.symbols(atoms=True)}

    return None


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo (python) not installed")
class TestPolicyLayer:
    def test_default_fill_across_worlds(self) -> None:
        ctl = _create_control_with_policy()
        ctl.add(
            "test",
            [],
            """
            world(base).
            world(rema).

            config_policy(shiur_system, chazon_ish).
            config_policy(safek_issur, strict).
            """,
        )

        atoms = _solve_atoms(ctl)
        assert atoms is not None, "Program should be satisfiable"

        assert "policy(base,safek_issur,strict)" in atoms
        assert "policy(rema,safek_issur,strict)" in atoms

        # Global-in-solve policy: must exist for every world and be uniform.
        assert "policy(base,shiur_system,chazon_ish)" in atoms
        assert "policy(rema,shiur_system,chazon_ish)" in atoms

        # Bitul threshold derived from shiur_system.
        assert "bitul_threshold(57)" in atoms
        assert "bitul_threshold(60)" not in atoms

    def test_override_precedence(self) -> None:
        ctl = _create_control_with_policy()
        ctl.add(
            "test",
            [],
            """
            world(base).
            world(rema).

            config_policy(shiur_system, chazon_ish).
            config_policy(safek_issur, strict).

            policy_override(base, safek_issur, lenient).
            """,
        )

        atoms = _solve_atoms(ctl)
        assert atoms is not None, "Program should be satisfiable"

        assert "policy(base,safek_issur,lenient)" in atoms
        assert "policy(rema,safek_issur,strict)" in atoms
        assert "policy(base,safek_issur,strict)" not in atoms

    def test_global_type_override_is_forbidden(self) -> None:
        ctl = _create_control_with_policy()
        ctl.add(
            "test",
            [],
            """
            world(base).
            world(rema).

            config_policy(shiur_system, chazon_ish).

            % Forbidden: global policy types cannot be overridden per-world.
            policy_override(base, shiur_system, rav_chaim_naeh).
            """,
        )

        atoms = _solve_atoms(ctl)
        assert atoms is None, "Program must be UNSAT when overriding global policy types"

    def test_direct_policy_injection_is_rejected(self) -> None:
        ctl = _create_control_with_policy()
        ctl.add(
            "test",
            [],
            """
            world(base).
            world(rema).

            config_policy(shiur_system, chazon_ish).

            % Forbidden: policy/3 must be derived, not asserted directly.
            policy(base, safek_issur, strict).
            """,
        )

        atoms = _solve_atoms(ctl)
        assert atoms is None, "Program must be UNSAT when policy/3 is injected directly"

    def test_duplicate_config_policy_is_rejected(self) -> None:
        ctl = _create_control_with_policy()
        ctl.add(
            "test",
            [],
            """
            world(base).

            config_policy(shiur_system, chazon_ish).
            config_policy(shiur_system, rav_chaim_naeh).
            """,
        )

        atoms = _solve_atoms(ctl)
        assert atoms is None, "Program must be UNSAT when config_policy/2 has two values"
