"""
Smoke test for YD 87:6 validation — Phase C checkpoint compatibility.

Exercises the native-HLL path for one generated scenario.
NOT a semantic oracle; does not grade halachic correctness.
"""

import json
import subprocess
import sys
from pathlib import Path

ONTOLOGY = Path("mistaber/ontology")
SCENARIO = Path("mistaber/corpus/yoreh_deah/siman_87/seif_6/tests/scenario_pos_87_6.hll")


def test_yd_87_6_scenario_runs_and_returns_atoms():
    """Native-HLL CLI returns atoms and elapsed_ms for a seif-6 scenario."""
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "mistaber.cli.main",
            "--ontology",
            str(ONTOLOGY),
            "--format",
            "json",
            "analyze",
            str(SCENARIO),
            "--world",
            "mechaber",
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, f"CLI failed: {result.stderr}"
    data = json.loads(result.stdout)
    assert isinstance(data.get("atoms"), list), "Expected atoms list"
    assert len(data["atoms"]) > 0, "Expected non-empty atoms"
    assert "elapsed_ms" in data, "Expected elapsed_ms in output"


def test_yd_87_6_scenario_returns_traces():
    """Native-HLL CLI returns explain_traces for a seif-6 scenario."""
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "mistaber.cli.main",
            "--ontology",
            str(ONTOLOGY),
            "--format",
            "json",
            "analyze",
            str(SCENARIO),
            "--world",
            "mechaber",
            "--explain-atom",
            "is_beheima_chalav_mixture(m_smoked)",
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, f"CLI failed: {result.stderr}"
    data = json.loads(result.stdout)
    assert "explain_traces" in data, "Expected explain_traces in output"
