"""Smoke test for YD 87:2 — checkpoint compatibility.

Exercises the native-HLL analyze path on one scenario.
Does NOT grade semantic correctness — that is the QA exam's job.
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = next(
    p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists()
)
ONTOLOGY = PROJECT_ROOT / "mistaber" / "ontology"
SCENARIO = Path(__file__).parent / "scenario_q011_87_2.hll"


def test_smoke_analyze_hll_returns_atoms_and_traces() -> None:
    """Engine can analyze a seif_2 scenario and returns atoms + traces."""
    from mistaber.engine import MistaberEngine

    engine = MistaberEngine(ONTOLOGY, default_world="mechaber")
    result = engine.analyze_hll(SCENARIO, world="mechaber")

    atoms = result.get("atoms", [])
    assert atoms, "Engine returned no atoms for beheima+chalav category-only scenario"

    atom_strs = [str(a) for a in atoms]
    assert any("is_beheima_chalav_mixture" in a for a in atom_strs), (
        "Expected is_beheima_chalav_mixture atom for beheima+chalav scenario"
    )
    assert any("d_oraita" in a for a in atom_strs), (
        "Expected d_oraita madrega atom for beheima+chalav scenario"
    )
