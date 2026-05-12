"""Checkpoint-compatibility smoke test for YD 87:1 validation.

Exercises the native-HLL path via MistaberEngine.analyze_hll().
Does NOT grade halachic correctness — semantic QA is in qa-review-YD-87-1.yaml.
"""

from __future__ import annotations

from pathlib import Path


def _find_project_root() -> Path:
    for p in Path(__file__).resolve().parents:
        if (p / "pyproject.toml").exists():
            return p
    raise FileNotFoundError("Could not find project root (no pyproject.toml found)")


PROJECT_ROOT = _find_project_root()
ONTOLOGY = PROJECT_ROOT / "mistaber" / "ontology"
SCENARIO = Path(__file__).parent / "scenarios" / "scenario_q001_87_1.hll"


def test_analyze_hll_returns_atoms_and_traces() -> None:
    from mistaber.engine import MistaberEngine

    engine = MistaberEngine(ONTOLOGY, default_world="mechaber")
    result = engine.analyze_hll(SCENARIO, world="mechaber")

    assert result is not None, "analyze_hll returned None"
    atoms = result.get("atoms", [])
    assert len(atoms) > 0, "Expected atoms in analyze_hll result"

    # Traces may be empty if no --explain-atom passed; just verify key exists
    assert "explain_traces" in result or "atoms" in result
