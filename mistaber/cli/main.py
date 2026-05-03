# mistaber/cli/main.py
"""Mistaber Command Line Interface.

Provides a Click-based CLI for querying Mistaber, the formal symbolic reasoning system for computational halacha.

Commands:
    query     - Query for atoms matching a pattern
    compare   - Compare query results across multiple worlds
    analyze   - Analyze a scenario (push mode)
    explain   - Generate an explanation for why an atom holds
    machloket - Find disputes between halachic authorities

Global Options:
    --ontology  Path to ontology directory
    --format    Output format (text or json)

Example Usage:
    mistaber --ontology ./mistaber/ontology query "world(X)"
    mistaber --ontology ./mistaber/ontology compare "status(X, Y)" --worlds "mechaber,rema"
    mistaber --ontology ./mistaber/ontology analyze scenario.lp --world base
    mistaber --ontology ./mistaber/ontology explain "forbidden(item)" --world mechaber
    mistaber --ontology ./mistaber/ontology machloket "status(fish_dairy, X)"
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import click

from mistaber.engine.query_eval import compare_atoms, query_atoms

# Type aliases for clarity
JsonSerializable = Union[Dict[str, Any], List[Any], str, int, float, bool, None]
OutputFormat = str  # "text" or "json"


class CLIContext:
    """Holds shared context for CLI commands.

    This context object is passed through Click's context mechanism to all
    subcommands, providing access to the engine instance and output format.

    Attributes:
        ontology_path: Path to the ontology directory
        format: Output format ("text" or "json")
        engine: Lazily initialized MistaberEngine instance
    """

    def __init__(self, ontology_path: Path, output_format: OutputFormat):
        self.ontology_path = ontology_path
        self.format = output_format
        self._engine: Optional[Any] = None

    @property
    def engine(self) -> Any:
        """Lazily initialize and return the MistaberEngine.

        Returns:
            MistaberEngine instance

        Raises:
            click.ClickException: If engine cannot be initialized
        """
        if self._engine is None:
            self._engine = self._create_engine()
        return self._engine

    def _create_engine(self) -> Any:
        """Create and return a MistaberEngine instance.

        Returns:
            Initialized MistaberEngine

        Raises:
            click.ClickException: If ontology path doesn't exist or engine fails
        """
        if not self.ontology_path.exists():
            raise click.ClickException(f"Ontology path does not exist: {self.ontology_path}")

        try:
            from mistaber.engine import MistaberEngine

            return MistaberEngine(self.ontology_path)
        except ImportError as e:
            raise click.ClickException(
                f"Failed to import MistaberEngine: {e}. Ensure clingo is installed: pip install clingo"
            )
        except Exception as e:
            raise click.ClickException(f"Failed to initialize engine: {e}")


def _output_results(
    ctx: click.Context, results: JsonSerializable, title: Optional[str] = None
) -> None:
    """Format and output results based on context format setting.

    Handles both JSON and human-readable text output formats. For JSON format,
    outputs valid JSON that can be piped to other tools. For text format,
    outputs nicely formatted human-readable text.

    Args:
        ctx: Click context containing CLIContext in obj
        results: Data to output (must be JSON-serializable for json format)
        title: Optional title for text format output
    """
    cli_ctx: CLIContext = ctx.obj

    if cli_ctx.format == "json":
        _output_json(results)
    else:
        _output_text(results, title)


def _output_json(results: JsonSerializable) -> None:
    """Output results as formatted JSON.

    Args:
        results: JSON-serializable data
    """
    click.echo(json.dumps(results, indent=2, ensure_ascii=False, default=str))


def _read_facts_arg(facts: str) -> str:
    """Parse --facts argument.

    Accepts either inline ASP facts or @filename to read from a file.
    """
    facts = (facts or "").strip()
    if not facts:
        return ""
    if facts.startswith("@"):
        return Path(facts[1:]).read_text(encoding="utf-8")
    return facts


def _output_text(results: JsonSerializable, title: Optional[str] = None) -> None:
    """Output results as human-readable text.

    Handles different result types:
    - List of dicts: Table-like output
    - Dict: Key-value pairs
    - String: Direct output
    - Other: String representation

    Args:
        results: Data to format
        title: Optional section title
    """
    if title:
        click.echo(f"\n{title}")
        click.echo("=" * len(title))

    if isinstance(results, list):
        if not results:
            click.echo("No results found.")
            return

        for i, item in enumerate(results, 1):
            if isinstance(item, dict):
                click.echo(f"\n[{i}]")
                for key, value in item.items():
                    # Skip internal keys starting with underscore in text mode
                    if not key.startswith("_"):
                        click.echo(f"  {key}: {value}")
            else:
                click.echo(f"  {item}")

    elif isinstance(results, dict):
        if not results:
            click.echo("No results found.")
            return

        for key, value in results.items():
            if isinstance(value, list):
                click.echo(f"\n{key}:")
                for item in value:
                    if isinstance(item, dict):
                        for k, v in item.items():
                            click.echo(f"    {k}: {v}")
                        click.echo()
                    else:
                        click.echo(f"  - {item}")
            elif isinstance(value, dict):
                click.echo(f"\n{key}:")
                for k, v in value.items():
                    click.echo(f"  {k}: {v}")
            else:
                click.echo(f"{key}: {value}")

    elif isinstance(results, str):
        click.echo(results)

    else:
        click.echo(str(results))


def _format_machloket_results(machloket_list: List[Any]) -> List[Dict[str, Any]]:
    """Format machloket results for output.

    Converts Machloket objects to dictionaries suitable for JSON serialization
    and text display.

    Args:
        machloket_list: List of Machloket objects

    Returns:
        List of dictionaries representing the disputes
    """
    formatted = []
    for m in machloket_list:
        formatted.append(
            {"topic": m.topic, "opinions": m.opinions, "sources": m.sources if m.sources else {}}
        )
    return formatted


def _format_completeness_results(
    result: Dict[str, Any], include_results: bool = True
) -> Dict[str, Any]:
    """Format completeness check results for output.

    Converts MissingFact objects to serializable dictionaries and formats
    the overall completeness result.

    Args:
        result: Result from query_with_completeness
        include_results: Whether to include query results

    Returns:
        Formatted dictionary for output
    """
    formatted: Dict[str, Any] = {
        "complete": result.get("complete", False),
        "world": result.get("world", "unknown"),
        "query": result.get("query", ""),
    }

    # Format missing facts
    missing = result.get("missing", [])
    if missing:
        formatted["missing_facts"] = [
            {"predicate": mf.predicate, "entity": mf.entity, "question": mf.question}
            for mf in missing
        ]
    else:
        formatted["missing_facts"] = []

    # Include results if requested
    if include_results:
        formatted["results"] = result.get("results", [])

    return formatted


# ============================================================================
# Main CLI Group
# ============================================================================


@click.group()
@click.option(
    "--ontology",
    "-o",
    type=click.Path(exists=False, path_type=Path),
    default=None,
    help="Path to ontology directory. Required for most commands.",
)
@click.option(
    "--format",
    "-f",
    "output_format",
    type=click.Choice(["text", "json"], case_sensitive=False),
    default="text",
    help="Output format: 'text' for human-readable, 'json' for machine-parseable.",
)
@click.pass_context
def cli(ctx: click.Context, ontology: Optional[Path], output_format: str) -> None:
    """Mistaber - Computational Halacha Reasoning System CLI.

    A command-line interface for querying and analyzing halachic rulings
    using multi-world Kripke semantics.

    Use --ontology to specify the ontology directory path.
    Use --format to control output format (text or json).

    \b
    Examples:
        mistaber --ontology ./mistaber/ontology query "world(X)"
        mistaber -o ./mistaber/ontology -f json compare "status(X, Y)"
        mistaber -o ./mistaber/ontology machloket "status(fish_dairy, X)"
    """
    # Initialize context object
    # Use a default path if not provided (for help commands)
    if ontology is None:
        # Try to find ontology relative to current directory
        default_ontology = Path("mistaber/ontology")
        if not default_ontology.exists():
            # Also try from project root
            default_ontology = Path(__file__).parent.parent / "ontology"
        ontology = default_ontology

    ctx.obj = CLIContext(ontology, output_format)


# ============================================================================
# Query Command
# ============================================================================


@cli.command()
@click.argument("pattern")
@click.option(
    "--world",
    "-w",
    default=None,
    help="World context for the query (default: engine's default world).",
)
@click.option(
    "--check-completeness",
    is_flag=True,
    default=False,
    help="Check if all required OWA predicates have known values.",
)
@click.option(
    "--require-complete",
    is_flag=True,
    default=False,
    help="Require completeness - return empty results if incomplete.",
)
@click.option(
    "--facts",
    "-F",
    default="",
    help="Additional ASP facts to include in the program (inline or @file).",
)
@click.pass_context
def query(
    ctx: click.Context,
    pattern: str,
    world: Optional[str],
    check_completeness: bool,
    require_complete: bool,
    facts: str,
) -> None:
    """Query for atoms matching a pattern.

    PATTERN is an ASP atom pattern like "world(X)" or "forbidden(W, A, F, C)".
    Variables are uppercase (X, Y, World), constants are lowercase.

    \b
    Examples:
        mistaber query "world(X)"
        mistaber query "holds(status(item, X), World)" --world mechaber
        mistaber query "is_kosher(X)" --check-completeness
        mistaber query "forbidden(food)" --require-complete

    The --check-completeness flag adds completeness checking for Open World
    Assumption (OWA) predicates, indicating if any required facts are missing.

    The --require-complete flag additionally requires completeness - if any
    OWA predicates are missing values, returns empty results instead of
    potentially uncertain answers.
    """
    cli_ctx: CLIContext = ctx.obj
    engine = cli_ctx.engine

    try:
        if check_completeness or require_complete:
            # Use completeness-aware query
            result = engine.query_with_completeness(
                pattern=pattern, world=world, require_complete=require_complete
            )
            formatted = _format_completeness_results(result)
            _output_results(ctx, formatted, f"Query: {pattern}")
        else:
            facts_src = _read_facts_arg(facts)
            if facts_src:
                analysis = engine.analyze(facts_src, world)
                results = query_atoms(pattern, analysis.get("atoms", []))
            else:
                results = engine.query(pattern)
            _output_results(ctx, results, f"Query: {pattern}")

    except Exception as e:
        raise click.ClickException(f"Query failed: {e}")


# ============================================================================
# Compare Command
# ============================================================================


@cli.command()
@click.argument("pattern")
@click.option(
    "--worlds",
    "-w",
    default=None,
    help="Comma-separated list of worlds to compare (default: all worlds).",
)
@click.option(
    "--facts",
    "-F",
    default="",
    help="Additional ASP facts to include in the program (inline or @file).",
)
@click.pass_context
def compare(ctx: click.Context, pattern: str, worlds: Optional[str], facts: str) -> None:
    """Compare query results across multiple worlds.

    PATTERN is an ASP atom pattern to compare across worlds.

    Without --worlds, compares across all available worlds.
    With --worlds, compares only the specified worlds.

    \b
    Examples:
        mistaber compare "status(X, Y)"
        mistaber compare "holds(forbidden(item), W)" --worlds "mechaber,rema"
        mistaber compare "permitted(food)" -w "base,ashk_mb,seph_by"

    Useful for identifying where different halachic authorities agree or
    disagree on specific rulings.
    """
    cli_ctx: CLIContext = ctx.obj
    engine = cli_ctx.engine

    # Parse worlds list
    world_list: Optional[List[str]] = None
    if worlds:
        world_list = [w.strip() for w in worlds.split(",") if w.strip()]

    try:
        facts_src = _read_facts_arg(facts)
        if facts_src:
            analysis = engine.analyze(facts_src, world=None)
            results = compare_atoms(pattern, analysis.get("atoms", []), worlds=world_list)
        else:
            results = engine.compare(pattern, world_list)
        _output_results(ctx, results, f"Comparison: {pattern}")

    except Exception as e:
        raise click.ClickException(f"Compare failed: {e}")


# ============================================================================
# Analyze Command
# ============================================================================


@cli.command()
@click.argument("scenario")
@click.option(
    "--world",
    "-w",
    default=None,
    help="World context for analysis (default: engine's default world).",
)
@click.option(
    "--explain-atom",
    "explain_atoms",
    multiple=True,
    help=(
        "Atom to render derivation trace for (HLL inputs only). Repeatable. "
        "If unset, top-N relevant atoms are auto-selected."
    ),
)
@click.option(
    "--explain-top-n",
    "explain_top_n",
    default=5,
    type=int,
    show_default=True,
    help="When --explain-atom is unset, how many key atoms to trace (HLL inputs only).",
)
@click.option(
    "--no-show-filter",
    "no_show_filter",
    is_flag=True,
    default=False,
    help="Bypass the scenario's @show filter; return all derived atoms (HLL inputs only).",
)
@click.option(
    "--save-compiled",
    "save_compiled",
    default=None,
    type=click.Path(),
    help="Write the compiled .lp sidecar to this path (HLL inputs only).",
)
@click.pass_context
def analyze(
    ctx: click.Context,
    scenario: str,
    world: Optional[str],
    explain_atoms: tuple,
    explain_top_n: int,
    no_show_filter: bool,
    save_compiled: Optional[str],
) -> None:
    """Analyze a scenario (push mode).

    SCENARIO can be either:
    - A file path to an HLL scenario (.hll) — compiled transparently
      via the DSL pipeline, then analyzed; derivation traces are appended.
    - A file path to an ASP/LP file (.lp) — analyzed as-is.
    - Inline ASP code describing the scenario.

    The scenario facts are added to the engine and solved to determine
    all derivable conclusions.

    \b
    Examples:
        mistaber --ontology mistaber/ontology --format text analyze scenario.hll --world mechaber
        mistaber --ontology mistaber/ontology --format json analyze scenario.lp --world base
        mistaber --ontology mistaber/ontology analyze "is_food(chicken). food_cat(chicken, basar)."

    Note: Click global options (--ontology, --format) come BEFORE the
    'analyze' subcommand. HLL-only flags (--explain-atom, --explain-top-n,
    --no-show-filter, --save-compiled) are ignored for .lp inputs.

    This is useful for "what if" analysis - given these facts, what
    conclusions can be derived according to halachic rules?
    """
    cli_ctx: CLIContext = ctx.obj
    engine = cli_ctx.engine

    scenario_path = Path(scenario)
    is_existing_file = scenario_path.exists() and scenario_path.is_file()

    if is_existing_file and scenario_path.suffix == ".hll":
        # Native HLL path — delegates to MistaberEngine.analyze_hll.
        try:
            result = engine.analyze_hll(
                scenario_path,
                world=world,
                explain_atoms=list(explain_atoms) if explain_atoms else None,
                explain_top_n=explain_top_n,
                apply_show_filter=not no_show_filter,
                save_compiled=save_compiled,
            )
        except Exception as e:
            raise click.ClickException(f"HLL analysis failed: {e}")

        if cli_ctx.format == "json":
            _output_json(result)
        else:
            _output_analyze_hll_text(result, scenario_path)
        return

    # Existing .lp / inline path — preserved unchanged.
    if is_existing_file:
        try:
            scenario_content = scenario_path.read_text(encoding="utf-8")
        except Exception as e:
            raise click.ClickException(f"Failed to read scenario file: {e}")
    else:
        scenario_content = scenario

    try:
        result = engine.analyze(scenario_content, world)
        _output_results(ctx, result, "Analysis Results")

    except Exception as e:
        raise click.ClickException(f"Analysis failed: {e}")


def _output_analyze_hll_text(result: Dict[str, Any], scenario_path: Path) -> None:
    """Render an analyze_hll() result dict as a dashboard [TEST]-block-shaped text.

    Mirrors the dashboard resolver's text output (atoms list + scenario echo +
    --- Derivation Traces --- block) so consumers parsing the dashboard's
    output can also parse the CLI's output.
    """
    title = f"[TEST] {scenario_path.name}"
    click.echo(title)
    click.echo("=" * len(title))
    click.echo(f"World: {result.get('world', '')}")
    click.echo(f"Elapsed (ms): {result.get('elapsed_ms', 0)}")
    click.echo(f"Metadata source: {result.get('metadata_source', 'none')}")
    show_predicates = result.get("show_predicates") or []
    if show_predicates:
        click.echo("Show filter: " + ", ".join(show_predicates))
    atoms = result.get("atoms") or []
    click.echo(f"\nAtoms ({len(atoms)}):")
    for atom in atoms:
        click.echo(f"  {atom}")

    scenario_text = result.get("scenario", "")
    if scenario_text:
        click.echo("\nScenario (compiled):")
        for line in scenario_text.splitlines():
            click.echo(f"  {line}")

    traces = result.get("explain_traces") or []
    if traces:
        click.echo("\n--- Derivation Traces ---\n")
        for trace in traces:
            click.echo(f"Atom: {trace.get('atom', '')}")
            tree_text = trace.get("tree_text", "")
            if tree_text:
                click.echo(tree_text)
            click.echo("")

    compiled_lp_path = result.get("compiled_lp_path")
    if compiled_lp_path:
        click.echo(f"Compiled LP written to: {compiled_lp_path}")


# ============================================================================
# Explain Command
# ============================================================================


@cli.command()
@click.argument("atom")
@click.option(
    "--world",
    "-w",
    default=None,
    help="World context for the explanation (default: engine's default world).",
)
@click.option(
    "--facts",
    "-F",
    default="",
    help="Additional ASP facts to include in the program (inline or @file).",
)
@click.pass_context
def explain(ctx: click.Context, atom: str, world: Optional[str], facts: str) -> None:
    """Generate an explanation for why an atom holds.

    ATOM is the atom to explain, like "world(base)" or "forbidden(item)".

    The explanation includes the derivation tree showing the reasoning
    chain that led to the conclusion, including:
    - Rule IDs that fired
    - Supporting facts and intermediate conclusions
    - Source citations (makor) when present

    \b
    Examples:
        mistaber explain "world(base)"
        mistaber explain "forbidden(fish_dairy)" --world mechaber
        mistaber explain "permitted(item)" -w rema --facts "is_food(item)."

    Uses xclingo2 when available for detailed explanations, falling back
    to basic verification when xclingo is not installed.
    """
    cli_ctx: CLIContext = ctx.obj
    engine = cli_ctx.engine

    try:
        facts_src = _read_facts_arg(facts)
        result = engine.explain(atom, world, facts_src)

        # For text output, prefer the tree representation
        if cli_ctx.format == "text":
            output = {
                "atom": result.get("atom", atom),
                "world": result.get("world", "unknown"),
                "using_xclingo": result.get("using_xclingo", False),
            }
            if result.get("tree"):
                output["explanation"] = result["tree"]
            elif result.get("derivation"):
                output["derivation"] = result["derivation"]
            _output_results(ctx, output, f"Explanation: {atom}")
        else:
            # JSON format - include everything
            _output_results(ctx, result)

    except Exception as e:
        raise click.ClickException(f"Explain failed: {e}")


# ============================================================================
# Machloket Command
# ============================================================================


@cli.command()
@click.argument("pattern")
@click.option(
    "--worlds",
    "-w",
    default=None,
    help="Comma-separated list of worlds to check (default: all worlds).",
)
@click.pass_context
def machloket(ctx: click.Context, pattern: str, worlds: Optional[str]) -> None:
    """Find disputes (machloket) between halachic authorities.

    PATTERN is an ASP pattern like "status(X, Y)" to check for disputes.

    A machloket is identified when different worlds (authorities) derive
    different conclusions for the same topic.

    \b
    Examples:
        mistaber machloket "status(X, Y)"
        mistaber machloket "status(fish_dairy, X)" --worlds "mechaber,rema"
        mistaber machloket "permitted(X)" -w "ashk_mb,seph_by"

    The output shows each dispute with:
    - The topic of disagreement
    - Each authority's opinion
    - Sources (makor) where available
    """
    cli_ctx: CLIContext = ctx.obj
    engine = cli_ctx.engine

    # Parse worlds list
    world_list: Optional[List[str]] = None
    if worlds:
        world_list = [w.strip() for w in worlds.split(",") if w.strip()]

    try:
        from mistaber.engine.machloket import MachloketDetector

        detector = MachloketDetector(engine)

        if world_list:
            machloket_list = detector.find_machloket_between(pattern, world_list)
        else:
            machloket_list = detector.find_machloket(pattern)

        formatted = _format_machloket_results(machloket_list)

        if not formatted:
            if cli_ctx.format == "json":
                _output_results(ctx, {"disputes": [], "count": 0})
            else:
                click.echo(f"\nNo disputes found for pattern: {pattern}")
        else:
            if cli_ctx.format == "json":
                _output_results(ctx, {"disputes": formatted, "count": len(formatted)})
            else:
                click.echo(f"\nDisputes Found: {len(formatted)}")
                click.echo("=" * 40)
                for i, dispute in enumerate(formatted, 1):
                    click.echo(f"\n[{i}] Topic: {dispute['topic']}")
                    click.echo("    Opinions:")
                    for authority, opinion in dispute["opinions"].items():
                        click.echo(f"      {authority}: {opinion}")
                    if dispute["sources"]:
                        click.echo("    Sources:")
                        for authority, source in dispute["sources"].items():
                            click.echo(f"      {authority}: {source}")

    except ImportError as e:
        raise click.ClickException(f"Failed to import MachloketDetector: {e}")
    except Exception as e:
        raise click.ClickException(f"Machloket detection failed: {e}")


# ============================================================================
# Build Command
# ============================================================================


@cli.command()
@click.option(
    "--dsl-root",
    type=click.Path(exists=False, path_type=Path),
    default=None,
    help="Root directory for .hll sources (default: auto-detect).",
)
@click.option(
    "--quiet",
    "-q",
    is_flag=True,
    default=False,
    help="Suppress progress messages.",
)
@click.pass_context
def build(ctx: click.Context, dsl_root: Optional[Path], quiet: bool) -> None:
    """Build the ontology from HLL source files.

    Runs the 4-phase build pipeline:
    1. Collect & parse .hll files in dependency order
    2. Merge new declarations into base.yaml
    3. Compile each .hll to .lp
    4. Regenerate meta.lp

    \b
    Examples:
        mistaber build
        mistaber build --dsl-root ./mistaber/dsl
        mistaber build -q
    """
    cli_ctx: CLIContext = ctx.obj

    from mistaber.dsl.build import BuildPipeline, _find_project_root

    project_root = _find_project_root()
    resolved_dsl_root = dsl_root or (project_root / "mistaber" / "dsl")
    ontology_root = cli_ctx.ontology_path

    if not resolved_dsl_root.exists():
        raise click.ClickException(f"DSL root not found: {resolved_dsl_root}")

    pipeline = BuildPipeline(
        dsl_root=resolved_dsl_root,
        ontology_root=ontology_root,
        verbose=not quiet,
    )

    result = pipeline.run()

    if cli_ctx.format == "json":
        _output_results(
            ctx,
            {
                "ok": result.ok,
                "hll_files": len(result.hll_files),
                "lp_files": len(result.lp_files),
                "new_sorts": result.new_sorts,
                "new_predicates": result.new_predicates,
                "new_enum_values": result.new_enum_values,
                "new_worlds": result.new_worlds,
                "new_interpretations": result.new_interpretations,
                "warnings": result.warnings,
                "errors": result.errors,
            },
        )

    if not result.ok:
        raise click.ClickException(f"Build failed with {len(result.errors)} error(s)")


# ============================================================================
# Entry Point
# ============================================================================


def main() -> None:
    """Main entry point for the CLI.

    This function is the entry point configured in setup.py/pyproject.toml
    for the 'hsrs' console script.

    It invokes the Click CLI group which handles argument parsing and
    command dispatch.
    """
    cli(auto_envvar_prefix="HSRS")


if __name__ == "__main__":
    main()
