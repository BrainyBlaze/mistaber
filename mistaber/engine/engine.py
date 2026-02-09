# mistaber/engine/engine.py
"""MistaberEngine - Main interface for halachic reasoning."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

try:
    import clingo
except ImportError:
    clingo = None  # type: ignore[assignment]

from mistaber.engine.completeness import CompletenessChecker, MissingFact
from mistaber.engine.config import EngineConfig
from mistaber.engine.kripke import WorldManager
from mistaber.engine.query_eval import compare_atoms, query_atoms


class MistaberEngine:
    """
    Main engine for halachic symbolic reasoning.

    Provides query interface for multi-world reasoning using
    Kripke semantics.
    """

    def __init__(self, ontology_path: Path, default_world: str = "base"):
        """
        Initialize the engine.

        Args:
            ontology_path: Path to ontology directory
            default_world: Default world for queries
        """
        if clingo is None:
            raise ImportError(
                "clingo is required to use MistaberEngine. Install with: pip install clingo"
            )

        self.ontology_path = Path(ontology_path)
        self.default_world = default_world
        self._world_manager = WorldManager()
        self._ctl: Optional[clingo.Control] = None
        self._is_loaded = False
        self._completeness_checker: Optional[CompletenessChecker] = None
        self._config = EngineConfig(world=default_world)

        self._load_ontology()

    @property
    def is_loaded(self) -> bool:
        """Return True if ontology is loaded."""
        return self._is_loaded

    def _load_ontology(self) -> None:
        """Load all ontology files."""
        self._ctl = self._build_control(config=self._config)
        self._is_loaded = True

    def _build_control(self, *, config: EngineConfig, extra_facts: str = "") -> "clingo.Control":
        """Build a fresh clingo control with ontology + engine modules + runtime config.

        `extra_facts` are injected as an additional program part named "scenario".
        """
        assert clingo is not None
        ctl = clingo.Control(["--warn=none"])

        # Load ontology files (schema/base/worlds)
        for lp_dir in ("schema", "base", "worlds"):
            dir_path = self.ontology_path / lp_dir
            if dir_path.exists():
                for lp_file in sorted(dir_path.glob("*.lp")):
                    ctl.load(str(lp_file))

        # Load engine rules (must be clingo-compatible)
        engine_dir = self.ontology_path.parent / "engine"
        for name in ("safek.lp", "priorities.lp", "interpretations.lp", "policy.lp"):
            path = engine_dir / name
            if path.exists():
                ctl.load(str(path))

        # Load individual commentator interpretations
        interpretations_dir = self.ontology_path / "interpretations"
        if interpretations_dir.exists():
            for lp_file in sorted(interpretations_dir.glob("*.lp")):
                ctl.load(str(lp_file))

        # Inject runtime configuration facts into the base program.
        ctl.add("base", [], config.to_asp_facts())

        if extra_facts.strip():
            ctl.add("scenario", [], extra_facts)
            ctl.ground([("base", []), ("scenario", [])])
        else:
            ctl.ground([("base", [])])

        return ctl

    def configure(
        self,
        world: Optional[str] = None,
        interpretation_precedence: Optional[List[str]] = None,
        safek_resolution: Optional[str] = None,
        context: Optional[str] = None,
        policy: Optional[Dict[str, str]] = None,
    ) -> "MistaberEngine":
        """
        Configure engine runtime settings.

        Args:
            world: Default world for queries
            interpretation_precedence: Ordered list of commentators
            safek_resolution: How to resolve doubt ("chumra", "kula", "madrega")
            context: Normative context ("lechatchila", "bediavad")
            policy: Policy overrides dict

        Returns:
            self (for method chaining)
        """
        if world is not None:
            self._config.world = world
        if interpretation_precedence is not None:
            self._config.interpretation_precedence = interpretation_precedence
        if safek_resolution is not None:
            self._config.safek_resolution = safek_resolution
        if context is not None:
            self._config.context = context
        if policy is not None:
            self._config.policy.update(policy)
        # Apply new runtime config to the solver.
        self._load_ontology()
        return self

    def ask(self, atom: str, world: Optional[str] = None) -> bool:
        """
        Boolean query - does this atom hold?

        Args:
            atom: Ground atom like "world(base)" or "forbidden(W, achiila, m1, ctx)"
            world: Optional world context (for future use with world-scoped queries)

        Returns:
            True if atom holds in any model, False otherwise
        """
        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        # World-aware queries are handled at the ASP level via holds/2.
        # At the engine level, ask() is a boolean existence check for a pattern.
        _ = world  # reserved for future world-scoped query sugar
        return len(self.query(atom)) > 0

    def _asprin_show_for_pattern(self, pattern: str) -> str:
        """Return a `#show` directive to minimize asprin output for a given pattern.

        asprin (like clingo) prints only shown atoms. For preferred queries we
        only need atoms of the predicate being matched. This keeps I/O bounded
        for large ontologies.
        """
        pattern = pattern.strip()
        if pattern == "_":
            return "#show.\n"

        from mistaber.engine.asp_pattern import parse_term

        term = parse_term(pattern)
        if term.kind == "fun":
            return f"#show {term.name}/{len(term.args)}.\n"
        if term.kind == "const":
            return f"#show {term.name}/0.\n"
        # Variables / wildcards match anything; show all atoms.
        return "#show.\n"

    def query(self, pattern: str, policy: Optional[Dict[str, str]] = None) -> List[Dict[str, Any]]:
        """
        Query for atoms matching a pattern.

        Args:
            pattern: ASP atom pattern like "world(X)" or "forbidden(W, A, F, C)"
            policy: Optional policy overrides dict (merges with config policy)

        Returns:
            List of dicts with variable bindings
        """
        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        import copy

        # If policy overrides are provided, evaluate against a temporary control
        # with the merged config injected as facts.
        ctl = self._ctl
        if policy:
            cfg = copy.deepcopy(self._config)
            cfg.policy.update(policy)
            ctl = self._build_control(config=cfg)

        assert ctl is not None
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(atoms=True)]
                return query_atoms(pattern, atoms)
        return []

    def atoms(self) -> List[str]:
        """Return all atoms from the first stable model as strings."""
        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        assert self._ctl is not None
        with self._ctl.solve(yield_=True) as handle:
            for model in handle:
                return [str(a) for a in model.symbols(atoms=True)]
        return []

    def compare(
        self,
        pattern: str,
        worlds: Optional[List[str]] = None,
        policy: Optional[Dict[str, str]] = None,
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Compare query results across multiple worlds.

        Args:
            pattern: ASP atom pattern
            worlds: List of worlds to compare (default: all worlds)
            policy: Optional policy overrides dict (merges with config policy)

        Returns:
            Dict mapping world name to list of results
        """
        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        import copy

        ctl = self._ctl
        if policy:
            cfg = copy.deepcopy(self._config)
            cfg.policy.update(policy)
            ctl = self._build_control(config=cfg)

        assert ctl is not None
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(atoms=True)]
                return compare_atoms(pattern, atoms, worlds=worlds)
        return {}

    def analyze(
        self, scenario: str, world: Optional[str] = None, policy: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Analyze a scenario (push mode).

        Args:
            scenario: ASP code describing the scenario
            world: World context for analysis (default: default_world)
            policy: Optional policy overrides dict (merges with config policy)

        Returns:
            Dict with 'world', 'atoms', and analysis results
        """
        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        import copy

        world = world or self.default_world

        cfg = copy.deepcopy(self._config)
        cfg.world = world
        if policy:
            cfg.policy.update(policy)

        scenario_ctl = self._build_control(config=cfg, extra_facts=scenario)

        with scenario_ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(atoms=True)]
                break
            else:
                atoms = []

        return {"world": world, "atoms": atoms, "scenario": scenario.strip()}

    def query_preferred(self, pattern: str, world: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Query with asprin preference optimization.

        Returns only the preferred (optimal) outcomes based on the preference
        ordering defined in preferences.lp:
        1. madrega strength (d_oraita > d_rabanan > minhag > chumra)
        2. safek handling (stringent for biblical, lenient for rabbinic)
        3. world priority (explicit priority declarations)
        4. rule specificity (more conditions = more specific = preferred)

        If asprin is not available, falls back to regular query.

        Args:
            pattern: ASP atom pattern like "world(X)" or "derives(W, Conclusion)"
            world: Optional world context for the query

        Returns:
            List of optimal results according to preference ordering.
            Each result is a dict with variable bindings from the pattern.
        """
        import copy
        import os
        import subprocess
        import tempfile

        from mistaber.engine.external_tools import find_tool

        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        world = world or self.default_world

        asprin_bin = find_tool("asprin")
        if asprin_bin is None:
            return self.query(pattern)

        cfg = copy.deepcopy(self._config)
        cfg.world = world

        # Build the file list using real paths to preserve #include resolution.
        schema_files = sorted((self.ontology_path / "schema").glob("*.lp"))
        base_files = sorted((self.ontology_path / "base").glob("*.lp"))
        world_files = sorted((self.ontology_path / "worlds").glob("*.lp"))

        engine_dir = self.ontology_path.parent / "engine"
        engine_files = [
            engine_dir / "safek.lp",
            engine_dir / "priorities.lp",
            engine_dir / "interpretations.lp",
            engine_dir / "policy.lp",
            engine_dir / "preferences.lp",
        ]

        interp_dir = self.ontology_path / "interpretations"
        interp_files = sorted(interp_dir.glob("*.lp")) if interp_dir.exists() else []

        # Inject runtime config and force showing all atoms so pattern matching
        # does not depend on existing #show directives in the ontology.
        with tempfile.NamedTemporaryFile(mode="w", suffix=".lp", delete=False) as f:
            f.write(cfg.to_asp_facts())
            f.write("\n")
            f.write(self._asprin_show_for_pattern(pattern))
            temp_path = f.name

        try:
            # Run asprin with optimization
            result = subprocess.run(
                [
                    asprin_bin,
                    "-q",
                    "1",  # print only optimal models
                    "-n",
                    "1",
                    *map(str, schema_files + base_files + world_files),
                    *[str(p) for p in engine_files if p.exists()],
                    *map(str, interp_files),
                    temp_path,
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode not in [0, 10, 20, 30]:
                # asprin failed unexpectedly, fall back to regular query
                return self.query(pattern)

            # Parse asprin output
            return self._parse_asprin_output(result.stdout, pattern)

        except (subprocess.TimeoutExpired, FileNotFoundError):
            # Fall back to regular query if asprin fails
            return self.query(pattern)
        finally:
            try:
                os.unlink(temp_path)
            except (OSError, NameError):
                pass

    def _check_asprin_available(self) -> bool:
        """Check if asprin is available on the system.

        Returns:
            True if asprin can be executed, False otherwise.
        """
        import subprocess

        from mistaber.engine.external_tools import find_tool

        asprin_bin = find_tool("asprin")
        if asprin_bin is None:
            return False

        try:
            result = subprocess.run(
                [asprin_bin, "--version"], capture_output=True, text=True, timeout=5
            )
            return result.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False

    def _parse_asprin_output(self, output: str, pattern: str) -> List[Dict[str, Any]]:
        """Parse asprin output and extract matching atoms.

        asprin output format includes "Answer: N" lines followed by atom lists,
        and potentially "OPTIMUM FOUND" markers for optimal solutions.

        Args:
            output: Raw stdout from asprin
            pattern: ASP atom pattern to match

        Returns:
            List of dicts with variable bindings for matching atoms.
        """
        # Track which answer sets we've seen. asprin outputs one or more
        # improving models; the last "Answer:" block corresponds to the final
        # (optimal) model when using `-q 1`.
        answer_atoms: list[str] = []
        current_answer: list[str] = []
        in_answer = False

        for line in output.split("\n"):
            line = line.strip()
            if not line or line.startswith("%"):
                continue

            if line.startswith("Answer:"):
                if current_answer:
                    answer_atoms = current_answer
                current_answer = []
                in_answer = True
                continue

            # End markers.
            if line.startswith("OPTIMUM") or line.startswith("SATISFIABLE"):
                if current_answer:
                    answer_atoms = current_answer
                continue

            if in_answer:
                comment_pos = line.find("%")
                if comment_pos >= 0:
                    line = line[:comment_pos].strip()
                if line:
                    for tok in line.split():
                        # clingo/asprin can print solver statistics after the model.
                        # Answer-set atoms always start with a lowercase predicate name.
                        if tok and (tok[0].islower() or tok[0] == "_"):
                            current_answer.append(tok)

        if current_answer:
            answer_atoms = current_answer

        # Reuse the engine's clingo-free matcher for robust nested-term unification.
        return query_atoms(pattern, answer_atoms)

    def _parse_atom_args(self, args_str: str) -> List[str]:
        """Parse atom arguments, handling nested terms.

        Args:
            args_str: String of comma-separated arguments, e.g., "foo,bar(x,y),baz"

        Returns:
            List of argument strings.
        """
        args = []
        current = []
        paren_depth = 0

        for char in args_str:
            if char == "(":
                paren_depth += 1
                current.append(char)
            elif char == ")":
                paren_depth -= 1
                current.append(char)
            elif char == "," and paren_depth == 0:
                args.append("".join(current).strip())
                current = []
            else:
                current.append(char)

        # Don't forget the last argument
        if current:
            args.append("".join(current).strip())

        return args

    def explain(
        self, atom: str, world: Optional[str] = None, additional_facts: str = ""
    ) -> Dict[str, Any]:
        """
        Generate an explanation for why an atom holds using xclingo2.

        This method provides derivation tree explanations showing the reasoning
        chain that led to a conclusion. It uses xclingo2 when available, falling
        back to basic verification when xclingo is not installed.

        The explanation includes:
        - The derivation tree structure
        - Rule IDs that fired
        - Supporting facts and intermediate conclusions
        - Source citations (makor) when present in trace annotations

        Args:
            atom: The atom to explain (e.g., "world(base)", "forbidden(W,A,S,C)")
            world: World context for the explanation (default: default_world)
            additional_facts: Additional ASP facts to include in the program

        Returns:
            Dictionary containing:
            - atom: The queried atom
            - world: The world context
            - using_xclingo: Whether xclingo was used for the explanation
            - derivation: Dictionary representation of the derivation tree
            - tree: Human-readable text representation
            - raw_output: Raw xclingo output (if xclingo was used)

        Example:
            >>> engine = MistaberEngine(ontology_path)
            >>> result = engine.explain("world(base)", world="base")
            >>> print(result["tree"])
        """
        from mistaber.engine.xclingo_explain import XclingoExplainer

        world = world or self.default_world
        explainer = XclingoExplainer(self.ontology_path)
        return explainer.explain(atom, world, additional_facts)

    def _get_completeness_checker(self) -> CompletenessChecker:
        """Get or create the completeness checker instance.

        Lazily initializes the CompletenessChecker on first use to avoid
        circular import issues during engine initialization.

        Returns:
            CompletenessChecker instance
        """
        if self._completeness_checker is None:
            self._completeness_checker = CompletenessChecker(self)
        return self._completeness_checker

    def check_completeness(
        self, query: str, facts: Union[Set[str], List[str]]
    ) -> Tuple[bool, List[MissingFact]]:
        """Check if all required OWA predicates have known values for the query.

        In Open World Assumption (OWA), missing facts are unknown (not false).
        Before querying, this method verifies that all required OWA predicates
        have values for the relevant entities. If not, the query result would
        be uncertain (safek).

        This is essential for halachic reasoning where absence of information
        should lead to questions rather than assumptions.

        Args:
            query: ASP atom pattern (e.g., "is_kosher(chicken)")
            facts: Set or list of fact strings representing known facts
                (e.g., {"is_food(chicken).", "is_kosher(chicken)."})

        Returns:
            Tuple of (is_complete, missing_facts):
            - is_complete: True if all required OWA predicates have known values
            - missing_facts: List of MissingFact objects for unknown predicates

        Example:
            >>> engine = MistaberEngine(ontology_path)
            >>> facts = {"is_food(chicken).", "food_cat(chicken, basar)."}
            >>> is_complete, missing = engine.check_completeness(
            ...     "is_kosher(chicken)", facts
            ... )
            >>> if not is_complete:
            ...     for mf in missing:
            ...         print(f"Need to know: {mf.question}")
        """
        checker = self._get_completeness_checker()
        return checker.check_completeness(query, facts)

    def query_with_completeness(
        self,
        pattern: str,
        world: Optional[str] = None,
        require_complete: bool = False,
        additional_facts: Optional[Union[Set[str], List[str]]] = None,
    ) -> Dict[str, Any]:
        """Query with completeness checking for OWA predicates.

        Combines completeness checking with query execution. Before running
        the query, checks if all required OWA predicates have known values.
        Depending on require_complete, either proceeds with uncertain results
        or returns empty results with missing fact information.

        This method is the recommended way to query when dealing with OWA
        predicates, as it makes uncertainty explicit rather than hidden.

        Args:
            pattern: ASP atom pattern like "is_kosher(X)" or "forbidden(food)"
            world: World context for the query (default: default_world)
            require_complete: If True, return empty results when incomplete.
                If False, run query anyway but mark as incomplete.
            additional_facts: Optional set/list of additional facts to include
                in both completeness checking and the query itself.

        Returns:
            Dict containing:
            - complete: bool indicating if all OWA predicates have values
            - results: List of query results (empty if require_complete=True
                and incomplete)
            - missing: List of MissingFact objects for unknown predicates

        Example:
            >>> engine = MistaberEngine(ontology_path)
            >>> result = engine.query_with_completeness(
            ...     pattern="is_kosher(X)",
            ...     world="base",
            ...     require_complete=True,
            ...     additional_facts={"is_food(chicken).", "is_kosher(chicken)."}
            ... )
            >>> if result["complete"]:
            ...     print("Results:", result["results"])
            ... else:
            ...     print("Missing facts:")
            ...     for mf in result["missing"]:
            ...         print(f"  - {mf.question}")
        """
        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        world = world or self.default_world
        checker = self._get_completeness_checker()

        # Prepare facts for completeness check
        facts: Set[str] = set()
        if additional_facts:
            facts = (
                set(additional_facts) if not isinstance(additional_facts, set) else additional_facts
            )

        # Also extract known facts from the engine's current state
        engine_facts = checker._extract_known_facts()
        facts = facts.union(engine_facts)

        # Check completeness
        is_complete, missing = checker.check_completeness(pattern, facts)

        # If require_complete and not complete, return early without querying
        if require_complete and not is_complete:
            return {
                "complete": False,
                "results": [],
                "missing": missing,
                "world": world,
                "query": pattern,
            }

        # Run the query
        if additional_facts:
            # Create a scenario with the additional facts
            scenario = "\n".join(additional_facts)
            analysis = self.analyze(scenario, world)
            # Filter results from atoms to match pattern
            results = self._extract_pattern_matches(pattern, analysis["atoms"])
        else:
            # Use regular query
            results = self.query(pattern)

        return {
            "complete": is_complete,
            "results": results,
            "missing": missing,
            "world": world,
            "query": pattern,
        }

    def _extract_pattern_matches(self, pattern: str, atoms: List[str]) -> List[Dict[str, Any]]:
        """Extract variable bindings from atoms matching a pattern.

        Helper method for query_with_completeness when analyzing scenarios.

        Args:
            pattern: ASP atom pattern with variables (e.g., "is_kosher(X)")
            atoms: List of atom strings from solver

        Returns:
            List of dicts with variable bindings
        """
        if "(" not in pattern:
            return []

        pred_name = pattern.split("(")[0]
        args_str = pattern.split("(")[1].rstrip(")")
        pattern_args = [a.strip() for a in args_str.split(",")]

        results = []
        for atom_str in atoms:
            if atom_str.startswith(pred_name + "("):
                # Extract arguments from atom
                try:
                    atom_args_str = atom_str.split("(")[1].rstrip(")")
                    atom_args = self._parse_atom_args(atom_args_str)

                    binding = {}
                    for i, parg in enumerate(pattern_args):
                        if parg and parg[0].isupper() and i < len(atom_args):
                            binding[parg] = atom_args[i]

                    if binding:
                        results.append(binding)
                except (IndexError, ValueError):
                    continue

        return results
