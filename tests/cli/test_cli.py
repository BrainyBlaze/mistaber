# tests/cli/test_cli.py
"""Tests for the HSRS CLI interface."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"


class TestCLIModuleExists:
    """Tests that CLI module exists and can be imported."""

    def test_cli_module_exists(self):
        """CLI module should exist and be importable."""
        from mistaber.cli import cli

        assert cli is not None

    def test_cli_main_module_exists(self):
        """CLI main module should exist."""
        from mistaber.cli.main import cli

        assert cli is not None

    def test_cli_is_click_group(self):
        """CLI should be a click group."""
        import click

        from mistaber.cli.main import cli

        assert isinstance(cli, click.core.Group)


class TestCLIHelp:
    """Tests for CLI help output."""

    def test_cli_help(self):
        """CLI should display help text."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "HSRS" in result.output or "halachic" in result.output.lower()

    def test_cli_has_query_command(self):
        """CLI should have query command in help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert "query" in result.output

    def test_cli_has_compare_command(self):
        """CLI should have compare command in help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert "compare" in result.output

    def test_cli_has_analyze_command(self):
        """CLI should have analyze command in help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert "analyze" in result.output

    def test_cli_has_explain_command(self):
        """CLI should have explain command in help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert "explain" in result.output

    def test_cli_has_machloket_command(self):
        """CLI should have machloket command in help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert "machloket" in result.output


class TestCLIQueryCommand:
    """Tests for the query command."""

    def test_cli_query_command_help(self):
        """Query command should display help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["query", "--help"])
        assert result.exit_code == 0
        assert "pattern" in result.output.lower() or "PATTERN" in result.output

    def test_cli_query_requires_pattern(self):
        """Query command should require a pattern argument."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["query"])
        # Should fail when pattern is missing
        assert result.exit_code != 0

    def test_cli_query_has_facts_option(self):
        """Query command should support --facts injection."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["query", "--help"])
        assert "--facts" in result.output

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_query_command(self):
        """Query command should execute and return results."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--ontology", str(ONTOLOGY_PATH), "query", "world(X)"])
        assert result.exit_code == 0
        # Output should contain result indication
        assert "base" in result.output or "result" in result.output.lower()

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_query_json_format(self):
        """Query command should support JSON output format."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli, ["--ontology", str(ONTOLOGY_PATH), "--format", "json", "query", "world(X)"]
        )
        assert result.exit_code == 0
        # Output should be valid JSON
        try:
            data = json.loads(result.output)
            assert isinstance(data, (list, dict))
        except json.JSONDecodeError:
            pytest.fail("Output is not valid JSON")


class TestCLIQueryWithWorld:
    """Tests for query command with world option."""

    def test_cli_query_world_option_help(self):
        """Query command should show --world option in help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["query", "--help"])
        assert "--world" in result.output

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_query_with_world(self):
        """Query command should accept --world option."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli, ["--ontology", str(ONTOLOGY_PATH), "query", "world(X)", "--world", "base"]
        )
        assert result.exit_code == 0


class TestCLICompareCommand:
    """Tests for the compare command."""

    def test_cli_compare_command_help(self):
        """Compare command should display help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["compare", "--help"])
        assert result.exit_code == 0

    def test_cli_compare_requires_pattern(self):
        """Compare command should require a pattern."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["compare"])
        assert result.exit_code != 0

    def test_cli_compare_has_worlds_option(self):
        """Compare command should have --worlds option."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["compare", "--help"])
        assert "--worlds" in result.output

    def test_cli_compare_has_facts_option(self):
        """Compare command should support --facts injection."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["compare", "--help"])
        assert "--facts" in result.output

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_compare_command(self):
        """Compare command should execute and return results."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--ontology", str(ONTOLOGY_PATH), "compare", "world(X)"])
        assert result.exit_code == 0

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_compare_with_specific_worlds(self):
        """Compare command should accept specific worlds."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli,
            ["--ontology", str(ONTOLOGY_PATH), "compare", "world(X)", "--worlds", "base,mechaber"],
        )
        assert result.exit_code == 0


class TestCLIAnalyzeCommand:
    """Tests for the analyze command."""

    def test_cli_analyze_command_help(self):
        """Analyze command should display help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["analyze", "--help"])
        assert result.exit_code == 0

    def test_cli_analyze_has_world_option(self):
        """Analyze command should have --world option."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["analyze", "--help"])
        assert "--world" in result.output

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_analyze_command_with_inline_scenario(self):
        """Analyze command should accept inline scenario."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli, ["--ontology", str(ONTOLOGY_PATH), "analyze", "is_food(chicken)."]
        )
        assert result.exit_code == 0

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_analyze_command_with_file(self, tmp_path):
        """Analyze command should accept scenario file."""
        from mistaber.cli.main import cli

        # Create a temporary scenario file
        scenario_file = tmp_path / "test_scenario.lp"
        scenario_file.write_text("is_food(test_item).")

        runner = CliRunner()
        result = runner.invoke(
            cli, ["--ontology", str(ONTOLOGY_PATH), "analyze", str(scenario_file)]
        )
        assert result.exit_code == 0

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_analyze_with_world(self):
        """Analyze command should accept --world option."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli,
            ["--ontology", str(ONTOLOGY_PATH), "analyze", "is_food(chicken).", "--world", "base"],
        )
        assert result.exit_code == 0


class TestCLIExplainCommand:
    """Tests for the explain command."""

    def test_cli_explain_command_help(self):
        """Explain command should display help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["explain", "--help"])
        assert result.exit_code == 0

    def test_cli_explain_requires_atom(self):
        """Explain command should require an atom."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["explain"])
        assert result.exit_code != 0

    def test_cli_explain_has_world_option(self):
        """Explain command should have --world option."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["explain", "--help"])
        assert "--world" in result.output

    def test_cli_explain_has_facts_option(self):
        """Explain command should support --facts injection (using -F short flag)."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["explain", "--help"])
        assert "--facts" in result.output
        assert " -F," in result.output or "-F" in result.output

    def test_cli_explain_reads_facts_from_at_file(self, tmp_path, monkeypatch):
        """Explain should support --facts @file and pass file contents to the engine."""
        from mistaber.cli.main import CLIContext, cli

        facts_file = tmp_path / "facts.lp"
        facts_file.write_text("is_food(chicken).\n", encoding="utf-8")

        observed = {}

        class FakeEngine:
            def explain(self, atom, world, additional_facts=""):
                observed["atom"] = atom
                observed["world"] = world
                observed["facts"] = additional_facts
                return {
                    "atom": atom,
                    "world": world or "base",
                    "using_xclingo": False,
                    "tree": "",
                }

        monkeypatch.setattr(CLIContext, "_create_engine", lambda self: FakeEngine())

        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "--ontology",
                str(tmp_path),
                "explain",
                "world(base)",
                "--facts",
                f"@{facts_file}",
            ],
        )
        assert result.exit_code == 0, result.output
        assert observed["facts"] == "is_food(chicken).\n"

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_explain_command(self):
        """Explain command should execute and return explanation."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--ontology", str(ONTOLOGY_PATH), "explain", "world(base)"])
        assert result.exit_code == 0

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_explain_with_world(self):
        """Explain command should accept --world option."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli, ["--ontology", str(ONTOLOGY_PATH), "explain", "world(base)", "--world", "base"]
        )
        assert result.exit_code == 0


class TestCLICompletenessCheckFlag:
    """Tests for completeness checking flags."""

    def test_cli_query_has_check_completeness_flag(self):
        """Query command should have --check-completeness flag."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["query", "--help"])
        assert "--check-completeness" in result.output

    def test_cli_query_has_require_complete_flag(self):
        """Query command should have --require-complete flag."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["query", "--help"])
        assert "--require-complete" in result.output

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_query_with_check_completeness(self):
        """Query command should run with --check-completeness flag."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli, ["--ontology", str(ONTOLOGY_PATH), "query", "world(X)", "--check-completeness"]
        )
        assert result.exit_code == 0

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_query_with_require_complete(self):
        """Query command should run with --require-complete flag."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli, ["--ontology", str(ONTOLOGY_PATH), "query", "world(X)", "--require-complete"]
        )
        assert result.exit_code == 0


class TestCLIMachloketCommand:
    """Tests for the machloket command."""

    def test_cli_machloket_command_help(self):
        """Machloket command should display help."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["machloket", "--help"])
        assert result.exit_code == 0

    def test_cli_machloket_requires_pattern(self):
        """Machloket command should require a pattern."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["machloket"])
        assert result.exit_code != 0

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_machloket_command(self):
        """Machloket command should execute and return disputes."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--ontology", str(ONTOLOGY_PATH), "machloket", "status(X, Y)"])
        assert result.exit_code == 0


class TestCLIGlobalOptions:
    """Tests for global CLI options."""

    def test_cli_has_ontology_option(self):
        """CLI should have --ontology option."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert "--ontology" in result.output

    def test_cli_has_format_option(self):
        """CLI should have --format option."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert "--format" in result.output

    def test_cli_format_accepts_json(self):
        """CLI --format option should accept 'json'."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        # Just verify the option is recognized
        result = runner.invoke(cli, ["--format", "json", "--help"])
        assert result.exit_code == 0

    def test_cli_format_accepts_text(self):
        """CLI --format option should accept 'text'."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--format", "text", "--help"])
        assert result.exit_code == 0


class TestCLIMainEntrypoint:
    """Tests for CLI main entry point."""

    def test_main_function_exists(self):
        """main() entry point should exist."""
        from mistaber.cli.main import main

        assert callable(main)


class TestCLIOutputFormatting:
    """Tests for output formatting helpers."""

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_text_output_readable(self):
        """Text output should be human-readable."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli, ["--ontology", str(ONTOLOGY_PATH), "--format", "text", "query", "world(X)"]
        )
        assert result.exit_code == 0
        # Should have some formatted output
        assert len(result.output.strip()) > 0

    @pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
    def test_cli_json_output_parseable(self):
        """JSON output should be parseable."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(
            cli, ["--ontology", str(ONTOLOGY_PATH), "--format", "json", "query", "world(X)"]
        )
        assert result.exit_code == 0
        # Should parse as valid JSON
        parsed = json.loads(result.output)
        assert parsed is not None


class TestCLIErrorHandling:
    """Tests for CLI error handling."""

    def test_cli_invalid_ontology_path(self):
        """CLI should handle invalid ontology path gracefully."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        result = runner.invoke(cli, ["--ontology", "/nonexistent/path", "query", "world(X)"])
        # Should exit with error
        assert result.exit_code != 0
        # Should have error message
        assert (
            "error" in result.output.lower()
            or "not found" in result.output.lower()
            or "does not exist" in result.output.lower()
        )

    def test_cli_invalid_format(self):
        """CLI should reject invalid format option."""
        from mistaber.cli.main import cli

        runner = CliRunner()
        # Use a command that will trigger format validation
        result = runner.invoke(cli, ["--format", "invalid_format", "query", "world(X)"])
        # Click should reject invalid choice before command runs
        assert result.exit_code != 0
        # Error message should mention invalid choice
        assert "invalid" in result.output.lower() or "invalid_format" in result.output
