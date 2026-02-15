# dashboard/backend/app/graphql/resolvers/query.py
"""Resolvers for query execution mutations."""

import re
import time
from pathlib import Path
from typing import Optional

from app.graphql.types.query import Atom, ExplainResult, QueryResult

_MAX_PATTERN_LEN = 500
_MAX_VARIABLES = 10
_BLOCKED_DIRECTIVES = re.compile(r"#(include|script|program)\b", re.IGNORECASE)

# Default ontology path for the engine
DEFAULT_ONTOLOGY_PATH = (
    Path(__file__).parent.parent.parent.parent.parent.parent / "mistaber" / "ontology"
)


def execute_query(pattern: str, world: Optional[str] = None) -> QueryResult:
    """
    Execute a Clingo query pattern.

    Args:
        pattern: ASP atom pattern like "world(X)" or "waiting_hours(W, H)"
        world: Optional world context for the query

    Returns:
        QueryResult with atoms, timing, and any warnings
    """
    warnings = []

    # Input validation
    if len(pattern) > _MAX_PATTERN_LEN:
        warnings.append(f"Pattern too long ({len(pattern)} chars, max {_MAX_PATTERN_LEN})")
        return QueryResult(atoms=[], grounding_time=0.0, solve_time=0.0, warnings=warnings)

    if _BLOCKED_DIRECTIVES.search(pattern):
        warnings.append("Meta-directives (#include, #script, #program) are not allowed")
        return QueryResult(atoms=[], grounding_time=0.0, solve_time=0.0, warnings=warnings)

    # Count variables (uppercase words)
    variables = set(re.findall(r"\b[A-Z][A-Za-z0-9_]*\b", pattern))
    if len(variables) > _MAX_VARIABLES:
        warnings.append(f"Too many variables ({len(variables)}, max {_MAX_VARIABLES})")
        return QueryResult(atoms=[], grounding_time=0.0, solve_time=0.0, warnings=warnings)

    atoms = []
    grounding_time = 0.0
    solve_time = 0.0

    try:
        from mistaber.engine.engine import MistaberEngine

        ontology_path = DEFAULT_ONTOLOGY_PATH
        if not ontology_path.exists():
            warnings.append(f"Ontology path not found: {ontology_path}")
            return QueryResult(
                atoms=[],
                grounding_time=0.0,
                solve_time=0.0,
                warnings=warnings,
            )

        start_grounding = time.time()
        engine = MistaberEngine(ontology_path=ontology_path, default_world=world or "base")
        grounding_time = time.time() - start_grounding

        start_solve = time.time()
        # MistaberEngine.query() returns List[Dict[str, Any]] with variable bindings
        raw_results = engine.query(pattern)
        solve_time = time.time() - start_solve

        # Convert raw results to Atom objects
        # Extract predicate name from pattern
        pred_name = pattern.split("(")[0] if "(" in pattern else pattern

        # Extract variable names from pattern to preserve order
        if "(" in pattern:
            args_str = pattern.split("(")[1].rstrip(")")
            var_names = [a.strip() for a in args_str.split(",")]
        else:
            var_names = []

        for binding in raw_results:
            # Build arguments list from bindings in pattern order
            arguments = []
            for var in var_names:
                if var in binding:
                    arguments.append(str(binding[var]))
                elif var and var[0].isupper():
                    # It's an unbound variable, skip
                    arguments.append("")
                else:
                    # It's a constant in the pattern
                    arguments.append(var)

            atoms.append(
                Atom(
                    predicate=pred_name,
                    arguments=arguments,
                    world=world,
                )
            )

    except ImportError as e:
        warnings.append(f"Failed to import engine: {e}")
    except Exception as e:
        warnings.append(f"Query execution error: {e}")

    return QueryResult(
        atoms=atoms,
        grounding_time=grounding_time,
        solve_time=solve_time,
        warnings=warnings,
    )


def explain_atom(
    atom: str,
    world: Optional[str] = None,
    worktree_path: Optional[str] = None,
) -> ExplainResult:
    """
    Explain why an atom holds using xclingo derivation traces.

    Args:
        atom: The atom to explain (e.g., "holds(issur(achiila,X),mechaber)")
        world: World context (defaults to "base")
        worktree_path: Optional worktree path for session-aware ontology

    Returns:
        ExplainResult with derivation tree, text representation, and metadata
    """
    world = world or "base"

    try:
        from mistaber.engine.engine import MistaberEngine

        ontology_path = (
            Path(worktree_path) / "mistaber" / "ontology"
            if worktree_path
            else DEFAULT_ONTOLOGY_PATH
        )
        if not ontology_path.exists():
            return ExplainResult(
                atom=atom,
                world=world,
                holds=False,
                using_xclingo=False,
                method="error",
                error=f"Ontology path not found: {ontology_path}",
            )

        engine = MistaberEngine(ontology_path=ontology_path, default_world=world)
        result = engine.explain(atom, world=world)

        return ExplainResult(
            atom=atom,
            world=result.get("world", world),
            holds=result.get("holds", False)
            if "holds" in result
            else bool(result.get("derivation")),
            using_xclingo=result.get("using_xclingo", False),
            tree=result.get("derivation"),
            text_tree=result.get("tree"),
            method="xclingo" if result.get("using_xclingo") else "fallback",
        )

    except ImportError as e:
        return ExplainResult(
            atom=atom,
            world=world,
            holds=False,
            using_xclingo=False,
            method="error",
            error=f"Failed to import engine: {e}",
        )
    except Exception as e:
        return ExplainResult(
            atom=atom,
            world=world,
            holds=False,
            using_xclingo=False,
            method="error",
            error=str(e),
        )


def execute_file(path: str) -> QueryResult:
    """
    Execute queries from a .lp file.

    Args:
        path: Path to the .lp file to execute

    Returns:
        QueryResult with atoms from file execution
    """
    warnings = []
    atoms = []
    grounding_time = 0.0
    solve_time = 0.0

    try:
        file_path = Path(path)
        if not file_path.exists():
            warnings.append(f"File not found: {path}")
            return QueryResult(
                atoms=[],
                grounding_time=0.0,
                solve_time=0.0,
                warnings=warnings,
            )

        from mistaber.engine.engine import MistaberEngine

        ontology_path = DEFAULT_ONTOLOGY_PATH
        if not ontology_path.exists():
            warnings.append(f"Ontology path not found: {ontology_path}")
            return QueryResult(
                atoms=[],
                grounding_time=0.0,
                solve_time=0.0,
                warnings=warnings,
            )

        # Read file content
        file_content = file_path.read_text()

        start_grounding = time.time()
        engine = MistaberEngine(ontology_path=ontology_path, default_world="base")
        grounding_time = time.time() - start_grounding

        start_solve = time.time()
        # Use analyze() to execute the file content as a scenario
        result = engine.analyze(file_content)
        solve_time = time.time() - start_solve

        # Convert atoms from analyze result
        for atom_str in result.get("atoms", []):
            # Parse atom string to extract predicate and arguments
            if "(" in atom_str:
                pred_name = atom_str.split("(")[0]
                args_str = atom_str.split("(")[1].rstrip(")")
                arguments = [a.strip() for a in args_str.split(",")]
            else:
                pred_name = atom_str
                arguments = []

            atoms.append(
                Atom(
                    predicate=pred_name,
                    arguments=arguments,
                    world=result.get("world"),
                )
            )

    except ImportError as e:
        warnings.append(f"Failed to import engine: {e}")
    except Exception as e:
        warnings.append(f"File execution error: {e}")

    return QueryResult(
        atoms=atoms,
        grounding_time=grounding_time,
        solve_time=solve_time,
        warnings=warnings,
    )
