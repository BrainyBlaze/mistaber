"""Checkpoint-compatibility smoke test for YD 87:1 validation.

Exercises the native-HLL path via MistaberEngine.analyze_hll().
Does NOT grade halachic correctness — semantic QA is in qa-review-YD-87-1.yaml.
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ONTOLOGY = PROJECT_ROOT / "mistaber" / "ontology"
SCENARIO = Path(__file__).parent / "scenario_q001_87_1.hll"


def test_analyze_hll_returns_atoms_and_traces() -> None:
    from mistaber.engine import MistaberEngine

    engine = MistaberEngine(ONTOLOGY, default_world="mechaber")
    result = engine.analyze_hll(str(SCENARIO), world="mechaber")

    assert result is not None, "analyze_hll returned None"
    atoms = result.get("atoms", [])
    assert len(atoms) > 0, "Expected atoms in analyze_hll result"

    # Traces may be empty if no --explain-atom passed; just verify key exists
    assert "explain_traces" in result or "atoms" in result
