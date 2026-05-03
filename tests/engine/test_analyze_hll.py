# tests/engine/test_analyze_hll.py
"""Tests for MistaberEngine.analyze_hll() + the CLI's native .hll branch.

Per spec docs/superpowers/specs/2026-05-03-validate-stage-improvements.md §4.2
+ §4.3 + §10.1 + final constraints F1 (compiled_lp_path defaults to None) and
F2 (Click global options come BEFORE the subcommand).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

import pytest

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

from click.testing import CliRunner

from mistaber.cli.main import cli as cli_group
from mistaber.engine.engine import MistaberEngine
from mistaber.engine.external_tools import find_tool

XCLINGO_AVAILABLE = find_tool("xclingo") is not None
requires_xclingo = pytest.mark.skipif(
    not XCLINGO_AVAILABLE,
    reason="xclingo binary not on PATH; cannot verify metadata_source=xclingo_output",
)

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"
FIXTURE_PATH = PROJECT_ROOT / "tests" / "engine" / "fixtures" / "scenario_canonical.hll"


pytestmark = pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")


@pytest.fixture(scope="module")
def engine() -> MistaberEngine:
    return MistaberEngine(ONTOLOGY_PATH, default_world="base")


@pytest.fixture(scope="module")
def fixture_text() -> str:
    return FIXTURE_PATH.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def hll_result(engine: MistaberEngine) -> dict:
    """Module-scoped analyze_hll result on the canonical fixture (mechaber world).

    Cached so the expensive compile-then-analyze-then-explain pipeline only
    runs once per test session.
    """
    return engine.analyze_hll(FIXTURE_PATH, world="mechaber", explain_top_n=2)


# ---------------------------------------------------------------------------
# F1 — compiled_lp_path default contract
# ---------------------------------------------------------------------------


class TestAnalyzeHllSignature:
    """API contract: signature, return-dict shape, F1 default."""

    def test_compiled_lp_path_default_none(self, hll_result: dict) -> None:
        """F1: compiled_lp_path is None unless save_compiled is explicitly set."""
        assert hll_result["compiled_lp_path"] is None

    def test_compiled_lp_path_populated_when_save_compiled_set(
        self, engine: MistaberEngine, tmp_path: Path
    ) -> None:
        """F1: compiled_lp_path equals str(resolve(save_compiled)) when set,
        and the file is actually written."""
        target = tmp_path / "compiled.lp"
        result = engine.analyze_hll(
            FIXTURE_PATH, world="mechaber", explain_top_n=1, save_compiled=target
        )
        assert result["compiled_lp_path"] == str(target.resolve())
        assert target.exists()
        # Sidecar contents are the compiled ASP, which equals scenario echo.
        assert target.read_text(encoding="utf-8") == result["scenario"]

    def test_return_dict_keys_present(self, hll_result: dict) -> None:
        expected_keys = {
            "world",
            "atoms",
            "scenario",
            "show_predicates",
            "explain_traces",
            "compiled_lp_path",
            "metadata_source",
            "elapsed_ms",
        }
        assert set(hll_result.keys()) == expected_keys

    def test_world_defaults_to_engine_default(self, engine: MistaberEngine) -> None:
        """When world=None, the result echoes engine.default_world."""
        result = engine.analyze_hll(FIXTURE_PATH, explain_top_n=0)
        assert result["world"] == engine.default_world


# ---------------------------------------------------------------------------
# Input resolution
# ---------------------------------------------------------------------------


class TestAnalyzeHllInputResolution:
    """Path vs str-with-suffix vs raw-text source detection."""

    def test_path_input_reads_file(self, engine: MistaberEngine) -> None:
        result = engine.analyze_hll(FIXTURE_PATH, world="mechaber", explain_top_n=0)
        # Compiled ASP echo should reflect the fixture's content.
        assert "food(beef)" in result["scenario"]

    def test_str_with_hll_suffix_pointing_at_file_reads_file(self, engine: MistaberEngine) -> None:
        """A str ending in .hll that points at a real file is treated as a path."""
        result = engine.analyze_hll(str(FIXTURE_PATH), world="mechaber", explain_top_n=0)
        assert "food(beef)" in result["scenario"]

    def test_str_without_hll_suffix_treated_as_raw_text(self, engine: MistaberEngine) -> None:
        """Plain HLL text (no .hll suffix) is compiled directly."""
        raw = (
            "food(beef). food_type(beef, beheima).\n"
            "food(milk). food_type(milk, chalav).\n"
            "mixture(m1). contains(m1, beef). contains(m1, milk).\n"
            "@show(holds/2)\n"
            "@show(asserts/2)\n"
        )
        result = engine.analyze_hll(raw, world="mechaber", explain_top_n=0)
        assert "food(beef)" in result["scenario"]
        # show_predicates extracted via parse_hll's clean side-channel.
        assert "holds/2" in result["show_predicates"]
        assert "asserts/2" in result["show_predicates"]


# ---------------------------------------------------------------------------
# Pipeline correctness
# ---------------------------------------------------------------------------


class TestAnalyzeHllPipeline:
    """End-to-end: compile_hll → analyze → explain (M14-enriched)."""

    def test_atoms_non_empty_for_canonical_fixture(self, hll_result: dict) -> None:
        atoms: List[str] = hll_result["atoms"]
        assert atoms, "Canonical fixture should produce a non-empty atoms list"

    def test_show_filter_restricts_atoms_to_show_predicates(self, hll_result: dict) -> None:
        """When apply_show_filter is True (default), every atom matches a
        @show predicate/arity declaration in the source."""
        atoms: List[str] = hll_result["atoms"]
        allowed_preds = {
            "holds",
            "asserts",
            "holds_via",
            "holds_via_rule",
            "is_beheima_chalav_mixture",
        }
        for atom in atoms:
            head = atom.split("(", 1)[0]
            assert head in allowed_preds, (
                f"@show filter should have excluded atom with head {head!r}: {atom}"
            )

    def test_no_show_filter_returns_more_atoms(self, engine: MistaberEngine) -> None:
        """Disabling the filter strictly broadens the atom set."""
        unfiltered = engine.analyze_hll(
            FIXTURE_PATH,
            world="mechaber",
            explain_top_n=0,
            apply_show_filter=False,
        )
        filtered = engine.analyze_hll(
            FIXTURE_PATH,
            world="mechaber",
            explain_top_n=0,
            apply_show_filter=True,
        )
        assert len(unfiltered["atoms"]) > len(filtered["atoms"])

    @requires_xclingo
    def test_metadata_source_is_xclingo_output(self, hll_result: dict) -> None:
        """M14 enrichment: traces come from xclingo's --print-models, not fallback.

        Skipped when xclingo binary is not on PATH (clingo-only environments
        return metadata_source='none' by design)."""
        assert hll_result["metadata_source"] == "xclingo_output"

    @requires_xclingo
    def test_explain_traces_have_m14_metadata(self, hll_result: dict) -> None:
        """Every trace entry should carry the M14-enriched metadata fields."""
        traces = hll_result["explain_traces"]
        assert traces, "Auto-selected target atoms should produce traces"
        # At least one trace should have populated metadata (some atoms may be
        # purely structural and lack rule provenance).
        enriched = [
            t
            for t in traces
            if t["immediate_rule"] and t["source_rule"] and t["madrega"] and t["makor"]
        ]
        assert enriched, (
            "Expected at least one trace with M14 metadata "
            "(immediate_rule/source_rule/madrega/makor)"
        )
        # Trace dict shape contract.
        for trace in traces:
            assert set(trace.keys()) == {
                "atom",
                "tree_text",
                "world",
                "immediate_rule",
                "source_rule",
                "madrega",
                "makor",
            }
            assert isinstance(trace["makor"], list)

    def test_explicit_explain_atoms_overrides_auto_pick(self, engine: MistaberEngine) -> None:
        atom = "asserts(mechaber,issur(achiila,m1,d_oraita))"
        result = engine.analyze_hll(
            FIXTURE_PATH,
            world="mechaber",
            explain_atoms=[atom],
            explain_top_n=99,  # ignored when explain_atoms is set
        )
        assert [t["atom"] for t in result["explain_traces"]] == [atom]

    def test_explain_top_n_zero_yields_no_traces(self, engine: MistaberEngine) -> None:
        result = engine.analyze_hll(FIXTURE_PATH, world="mechaber", explain_top_n=0)
        assert result["explain_traces"] == []

    def test_show_predicates_populated_from_directives(self, hll_result: dict) -> None:
        assert hll_result["show_predicates"] == [
            "holds/2",
            "asserts/2",
            "holds_via/3",
            "holds_via_rule/5",
            "is_beheima_chalav_mixture/1",
        ]


# ---------------------------------------------------------------------------
# CLI integration (Click)
# ---------------------------------------------------------------------------


class TestAnalyzeHllCLI:
    """CLI integration tests via click.testing.CliRunner."""

    def _invoke_canonical(self, runner: CliRunner, fmt: str, *extra: str):
        """Canonical placement (F2): --ontology and --format BEFORE the subcommand."""
        return runner.invoke(
            cli_group,
            [
                "--ontology",
                str(ONTOLOGY_PATH),
                "--format",
                fmt,
                "analyze",
                str(FIXTURE_PATH),
                "--world",
                "mechaber",
                *extra,
            ],
            catch_exceptions=False,
        )

    def test_cli_canonical_option_placement_works(self) -> None:
        """F2: Click global options BEFORE the subcommand parses cleanly."""
        runner = CliRunner()
        result = self._invoke_canonical(runner, "json", "--explain-top-n", "1")
        assert result.exit_code == 0, result.output

    def test_cli_json_output_serializes_return_dict(self) -> None:
        runner = CliRunner()
        result = self._invoke_canonical(runner, "json", "--explain-top-n", "1")
        assert result.exit_code == 0, result.output
        data = json.loads(result.output)
        assert set(data.keys()) >= {
            "world",
            "atoms",
            "scenario",
            "show_predicates",
            "explain_traces",
            "compiled_lp_path",
            "metadata_source",
            "elapsed_ms",
        }
        assert data["world"] == "mechaber"
        assert data["compiled_lp_path"] is None

    def test_cli_text_output_matches_dashboard_block_shape(self) -> None:
        """text format mirrors the dashboard [TEST] block shape."""
        runner = CliRunner()
        result = self._invoke_canonical(runner, "text", "--explain-top-n", "1")
        assert result.exit_code == 0, result.output
        out = result.output
        assert out.startswith("[TEST] scenario_canonical.hll")
        assert "World: mechaber" in out
        assert "Show filter:" in out
        assert "Atoms (" in out
        assert "Scenario (compiled):" in out
        assert "--- Derivation Traces ---" in out

    def test_cli_wrong_option_placement_fails_fast(self) -> None:
        """F2: Click rejects --format AFTER the subcommand with a clear error."""
        runner = CliRunner()
        result = runner.invoke(
            cli_group,
            [
                "--ontology",
                str(ONTOLOGY_PATH),
                "analyze",
                str(FIXTURE_PATH),
                "--format",
                "json",  # WRONG: --format is a global option, not analyze's
                "--world",
                "mechaber",
            ],
            catch_exceptions=False,
        )
        assert result.exit_code != 0
        assert "no such option" in result.output.lower()

    def test_cli_save_compiled_writes_sidecar(self, tmp_path: Path) -> None:
        runner = CliRunner()
        target = tmp_path / "compiled.lp"
        result = runner.invoke(
            cli_group,
            [
                "--ontology",
                str(ONTOLOGY_PATH),
                "--format",
                "json",
                "analyze",
                str(FIXTURE_PATH),
                "--world",
                "mechaber",
                "--explain-top-n",
                "0",
                "--save-compiled",
                str(target),
            ],
            catch_exceptions=False,
        )
        assert result.exit_code == 0, result.output
        data = json.loads(result.output)
        assert data["compiled_lp_path"] == str(target.resolve())
        assert target.exists()

    def test_cli_lp_path_unchanged(self, tmp_path: Path) -> None:
        """Regression: existing .lp behavior is preserved (no HLL flags applied)."""
        # Minimal .lp scenario — no #show, no @ directives.
        lp_file = tmp_path / "scenario.lp"
        lp_file.write_text(
            "food(beef). food_type(beef, beheima).\n"
            "food(milk). food_type(milk, chalav).\n"
            "mixture(m1). contains(m1, beef). contains(m1, milk).\n",
            encoding="utf-8",
        )
        runner = CliRunner()
        result = runner.invoke(
            cli_group,
            [
                "--ontology",
                str(ONTOLOGY_PATH),
                "--format",
                "json",
                "analyze",
                str(lp_file),
                "--world",
                "mechaber",
            ],
            catch_exceptions=False,
        )
        assert result.exit_code == 0, result.output
        data = json.loads(result.output)
        # The legacy .lp path returns the engine.analyze() shape
        # ({"world", "atoms", "scenario"}), NOT the analyze_hll() shape.
        assert data["world"] == "mechaber"
        assert "atoms" in data
        assert "explain_traces" not in data
        assert "compiled_lp_path" not in data
