"""
Smoke test for YD 87:5 validate-phase checkpoint compatibility.

Exercises the native-HLL path (MistaberEngine.analyze_hll) on one generated
scenario and asserts the run returns atoms and traces.

This file is NOT a semantic oracle — halachic correctness is graded in the
QA review loop (qa-review-YD-87-5.yaml), not here.
"""

from pathlib import Path

import pytest

ONTOLOGY = Path("mistaber/ontology")
SCENARIO = Path("mistaber/corpus/yoreh_deah/siman_87/seif_5/tests/scenario_q001_87_5.hll")


@pytest.fixture(scope="module")
def engine():
    from mistaber.engine import MistaberEngine

    return MistaberEngine(ONTOLOGY, default_world="base")


def test_analyze_hll_returns_atoms_and_traces(engine):
    """Native-HLL path returns a non-empty atoms list and explain_traces."""
    result = engine.analyze_hll(
        SCENARIO,
        world="mechaber",
        explain_atoms=["asserts(mechaber,heter(achiila,m1))"],
    )
    assert isinstance(result, dict), "analyze_hll must return a dict"
    atoms = result.get("atoms", [])
    assert len(atoms) > 0, "analyze_hll must return at least one atom"
    assert any("heter" in a for a in atoms), "Expected heter atom for gmurah egg + dairy scenario"
    traces = result.get("explain_traces", [])
    assert len(traces) > 0, "analyze_hll must return at least one explain_trace"
    tree_texts = [t.get("tree_text", "") for t in traces]
    assert any(tt for tt in tree_texts), "At least one trace must have non-empty tree_text"
